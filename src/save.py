"""Write a self-contained vanilla 26.2 Anvil world, with no player data."""
import gzip, time, zlib, struct, pathlib, sys
from struct import pack
from kit import root,V,palette,R,water,cherry,leaf,bud
import numpy as np
DV=4903
WORLD=root.parent/'Vespera'
REG=WORLD/'dimensions/minecraft/overworld/region'
DATA=WORLD/'data/minecraft'
def utf(s):
    v=s.encode('utf8')
    return pack('>H',len(v))+v
def byte(n):return (1,pack('>b',n))
def long(n):return (4,pack('>q',n))
def real(n):return (5,pack('>f',n))
def ints(*l):return (11,pack('>i',len(l))+np.array(l,dtype='>i4').tobytes())
def bits(values,w):
    n=64//w
    v=np.asarray(values,dtype=np.uint64).ravel()
    out=np.zeros((len(v)+n-1)//n*n,dtype=np.uint64)
    out[:len(v)]=v
    data=(out.reshape(-1,n)<<np.arange(0,w*n,w,dtype=np.uint64)).sum(1).astype('>u8')
    return (12,pack('>i',len(data))+data.tobytes())
def tag(v):
    if isinstance(v,tuple):return v
    if isinstance(v,str):return 8,utf(v)
    if isinstance(v,int):return 3,pack('>i',v)
    if isinstance(v,list):
        r=[tag(i) for i in v]
        return 9,pack('>bi',r[0][0] if r else 0,len(r))+b''.join(a[1] for a in r)
    if isinstance(v,dict):
        return 10,b''.join(bytes([t])+utf(k)+d for k,(t,d) in ((k,tag(e)) for k,e in v.items()))+b'\0'
    raise TypeError(v)
def nbt(data):return b'\x0a\0\0'+tag(data)[1]
def mc(k):return 'minecraft:'+k
def desc(label):
    n,_,args=label.partition('[')
    d={'Name':mc(n)}
    if args:d['Properties']=dict(pair.split('=') for pair in args.strip(']').split(','))
    return d
names=[desc(v) for v,c in palette]
def settings():
    REG.mkdir(parents=True,exist_ok=True)
    DATA.mkdir(parents=True,exist_ok=True)
    import json
    folder=WORLD/'datapacks'/'VesperaSky'
    data=folder/'data/minecraft/dimension_type'
    data.mkdir(exist_ok=True,parents=True)
    (data/'overworld.json').write_bytes((root/'sky.json').read_bytes())
    (folder/'pack.mcmeta').write_text(json.dumps({'pack':{'min_format':[107,1],'max_format':[107,1],'description':'Vespera | 1152 block sky'}}),encoding='utf8')
    spawn=dict(dimension=mc('overworld'),pos=ints(0,257,355),yaw=real(180),pitch=real(-26))
    level=dict(DataVersion=DV,Version=dict(Name='26.2',Id=DV,Snapshot=byte(0),Series='main'),
       version=19133,LevelName='灼夏冥庭  |  Vespera',GameType=1,allowCommands=byte(1),
       initialized=byte(1),spawn=spawn,LastPlayed=long(int(time.time()*1000)),Time=long(3000),
       difficulty_settings=dict(difficulty='peaceful',locked=byte(0),hardcore=byte(0)),
       WasModded=byte(0),ServerBrands=['vanilla'],DataPacks=dict(Enabled=['vanilla','file/VesperaSky'],Disabled=[]),
       enabled_features=[mc('vanilla')])
    (WORLD/'level.dat').write_bytes(gzip.compress(nbt({'Data':level})))
    layers=[dict(block=mc(name),height=h) for name,h in [('bedrock',1),('water',4)]]
    flat=dict(biome=mc('plains'),layers=layers,structure_overrides=[],features=byte(0),lakes=byte(0))
    dims={mc('overworld'):dict(type=mc('overworld'),generator=dict(type=mc('flat'),settings=flat))}
    for dim,preset,source in [('the_nether','nether',dict(type=mc('multi_noise'),preset=mc('nether'))),('the_end','end',dict(type=mc('the_end')))]:
        dims[mc(dim)]=dict(type=mc(dim),generator=dict(type=mc('noise'),settings=mc(preset),biome_source=source))
    gen=dict(seed=long(26020724),generate_structures=byte(0),bonus_chest=byte(0),dimensions=dims)
    rules={mc(k):v for k,v in dict(respawn_radius=0,spawn_mobs=byte(0),advance_weather=byte(0),random_tick_speed=0).items()}
    for name,payload in [('world_gen_settings',gen),('game_rules',rules)]:
        (DATA/(name+'.dat')).write_bytes(gzip.compress(nbt(dict(DataVersion=DV,data=payload))))
def section(j,arr):
    if arr.min()==arr.max():
        bs={'palette':[names[arr.flat[0]]]}
    else:
        ids,inv=np.unique(arr,return_inverse=True)
        bs=dict(palette=[names[k] for k in ids],data=bits(inv,max(4,(len(ids)-1).bit_length())))
    return dict(Y=byte(j-4),block_states=bs,biomes=dict(palette=[mc('plains')]))
def chunk(x,z,blocks):
    sections=[section(i,blocks[16*i:16*i+16]) for i in range(72) if i<1 or blocks[16*i:16*i+16].any()]
    def heights(mask):return bits(mask.shape[0]-np.argmax(mask[::-1],axis=0),11)
    surface=heights(blocks!=0)
    floor=heights((blocks!=0)&(blocks!=water))
    bare=heights((blocks!=0)&(blocks!=leaf)&(blocks!=cherry)&(blocks!=bud))
    ch=dict(DataVersion=DV,xPos=x,yPos=-4,zPos=z,Status=mc('full'),LastUpdate=long(0),InhabitedTime=long(0),
            sections=sections,Heightmaps=dict(WORLD_SURFACE=surface,OCEAN_FLOOR=floor,MOTION_BLOCKING=surface,MOTION_BLOCKING_NO_LEAVES=bare),
            block_entities=[],fluid_ticks=[],block_ticks=[],structures={'starts':{},'References':{}},isLightOn=byte(0))
    return zlib.compress(nbt(ch),6)
def save():
    settings()
    for rx in [-2,-1,0,1]:
        for rz in [-2,-1,0,1]:
            region=bytearray(8192)
            for z in range(max(-36,rz*32),min(36,rz*32+32)):
                for x in range(max(-36,rx*32),min(36,rx*32+32)):
                    i=4*((x&31)+32*(z&31))
                    data=chunk(x,z,V[:,z*16+R:z*16+R+16,x*16+R:x*16+R+16])
                    size=(len(data)+5+4095)//4096
                    struct.pack_into('>I',region,i,(len(region)//4096)*256+size)
                    struct.pack_into('>I',region,4096+i,int(time.time()))
                    region.extend(pack('>IB',len(data)+1,2)+data+bytes(size*4096-len(data)-5))
            (REG/f'r.{rx}.{rz}.mca').write_bytes(region)
            print(rx,rz,len(region))
if __name__=='__main__':
    V[:]=np.fromfile(root/'model.bin',np.uint8).reshape(V.shape)
    save()
