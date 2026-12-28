"""Independent reader for the written NBT, region indices and full block comparison."""
from pathlib import Path
from io import BytesIO
import struct, gzip, zlib, json
import numpy as np
D=Path(__file__).resolve().parent
world=D.parent/'Vespera'
def read(data):
    stream=BytesIO(data)
    def num(f):return struct.unpack('>'+f,stream.read(struct.calcsize('>'+f)))[0]
    def utf():return stream.read(num('H')).decode('utf8')
    def get(k):
        if k in range(1,7):return num('bhiqfd'[k-1])
        if k==8:return utf()
        if k==9:
            t=num('b')
            return [get(t) for _ in range(num('i'))]
        if k==10:
            m={}
            while (t:=num('b')):
                key=utf()
                assert key not in m
                m[key]=get(t)
            return m
        if k in [7,11,12]:
            size={7:1,11:4,12:8}[k]
            return np.frombuffer(stream.read(num('i')*size),dtype=f'>u{size}')
        raise ValueError(k)
    assert num('b')==10 and not utf()
    result=get(10)
    assert stream.read()==b''
    return result
def dat(f):return read(gzip.decompress((world/f).read_bytes()))
level=dat('level.dat')['Data']
assert level['DataVersion']==4903 and level['GameType']==1 and level['spawn']['pos'].tolist()==[0,257,355]
assert 'file/VesperaSky' in level['DataPacks']['Enabled']
assert json.loads((world/'datapacks/VesperaSky/data/minecraft/dimension_type/overworld.json').read_text())['height']==1152
gen=dat('data/minecraft/world_gen_settings.dat')['data']
assert sum(l['height'] for l in gen['dimensions']['minecraft:overworld']['generator']['settings']['layers'])==5
rules=dat('data/minecraft/game_rules.dat')['data']
assert rules['minecraft:respawn_radius']==0
names=[l.split()[0] for l in (D/'colors.txt').read_text().splitlines()]
def block_id(block):
    s=block['Name'].split(':')[1]
    if 'Properties' in block:s+='['+','.join(k+'='+str(v) for k,v in block['Properties'].items())+']'
    return names.index(s)
def unpack(longs,width,count):
    n=64//width
    assert len(longs)==(count+n-1)//n
    return ((longs[:,None].astype('uint64')>>np.arange(n,dtype='uint64').reshape(1,-1)*width)&((1<<width)-1)).flatten()[:count]
a=np.zeros((1152,1152,1152),np.uint8)
seen=set()
for f in (world/'dimensions/minecraft/overworld/region').glob('*.mca'):
    _,rx,rz,_=f.name.split('.')
    raw=f.read_bytes()
    used={0,1}
    for i,loc in enumerate(np.frombuffer(raw[:4096],'>u4').tolist()):
        if not loc:continue
        off=loc>>8
        sec=loc&255
        for j in range(off,off+sec):
            assert j not in used
            used.add(j)
        n,code=struct.unpack_from('>IB',raw,off*4096)
        assert code==2 and n+4<=4096*sec
        chunk=read(zlib.decompress(raw[off*4096+5:off*4096+4+n]))
        x,z=chunk['xPos'],chunk['zPos']
        assert (x,z)==(int(rx)*32+i%32,int(rz)*32+i//32) and (x,z) not in seen
        seen.add((x,z))
        assert chunk['DataVersion']==4903 and chunk['Status']=='minecraft:full'
        col=a[:,576+16*z:592+16*z,576+16*x:592+16*x]
        for section in chunk['sections']:
            start=16*(section['Y']+4)
            states=section['block_states']
            ids=np.array([block_id(b) for b in states['palette']],np.uint8)
            if len(ids)==1:col[start:start+16]=ids[0]
            else:
                vals=unpack(states['data'],max(4,(len(ids)-1).bit_length()),4096)
                col[start:start+16]=ids[vals].reshape(16,16,16)
        assert np.array_equal(unpack(chunk['Heightmaps']['WORLD_SURFACE'],11,256).reshape(16,16),1152-np.argmax(col[::-1]!=0,axis=0))
assert len(seen)==5184 and np.array_equal(a.ravel(),np.fromfile(D/'model.bin',np.uint8))

def walk(route,y):
    for x,z in route:
        c=a[:,576+z,576+x]
        candidates=[h for h in (y,y-1,y+1) if c[64+h]>1 and not c[65+h:67+h].any()]
        if not candidates:raise ValueError((x,z,y,[(h,names[c[64+h]]) for h in range(y-1,y+4)]))
        y=candidates[0]
    return y
for x in range(-3,4):
    assert walk([(x,z) for z in range(355,-69,-1)],256)==352
for z in range(345,366):
    for x in range(-10,11):
        assert a[320,z+576,x+576]>1 and not a[321:324,z+576,x+576].any()
counts=np.bincount(a[5:].ravel(),minlength=len(names))
z,x=np.nonzero((a[5:]!=0).any(axis=0))
yh=np.where(a[5:].any(axis=(1,2)))[0]
stats=dict(chunks=len(seen),above_ocean=int(counts[1:].sum()),bounds=[[int(x.min()-576),int(yh.min()-59),int(z.min()-576)],[int(x.max()-576),int(yh.max()-59),int(z.max()-576)]],end_rods=sum(int(counts[i]) for i,n in enumerate(names) if n.startswith('end_rod')),glass=sum(int(counts[i]) for i,n in enumerate(names) if 'glass' in n))
stats['size']=[hi-lo+1 for lo,hi in zip(*stats['bounds'])]
assert all(v>b for v,b in zip(stats['size'],[1000,700,547])) and stats['above_ocean']>5540013,stats
print(stats)
stats['blocks']={names[i]:int(n) for i,n in enumerate(counts) if n and i}
(D/'stats.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
a.tofile(D/'verified.bin')
