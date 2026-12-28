"""Foamfish-sky-Realms. Local voxel tools. Coordinates are x,y,z."""
import math, random
from math import sin, cos, pi, hypot, sqrt, atan2
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
random.seed(2612)
R=576
V=np.zeros((1152,R*2,R*2),np.uint8) # y+64,z+R,x+R
palette=[]
def block(name,colour):
    palette.append((name,colour))
    return len(palette)-1
A=block('air','000000')
water=block('water','3199ac')
bed=block('bedrock','242438')
rock=block('deepslate','464457')
basalt=block('polished_basalt','59596b')
stone=block('stone_bricks','92929b')
grey=block('polished_andesite','adb0b2')
dark=block('deepslate_tiles','343549')
slate=block('polished_deepslate','494957')
marble=block('calcite','e8e4da')
white=block('smooth_quartz','f6f0e6')
pillar=block('quartz_pillar','eee8de')
tile=block('quartz_bricks','d8d6ce')
bone=block('bone_block','ded4b2')
brass=block('yellow_terracotta','bb7826')
gold=block('gold_block','f8c449')
lamp=block('sea_lantern','c6fff1')
light=block('ochre_froglight','fff2b2')
navy=block('blue_terracotta','494468')
teal=block('dark_prismarine','285852')
jade=block('prismarine_bricks','64afa1')
mint=block('waxed_oxidized_cut_copper','43a994')
cyan=block('cyan_concrete','167e90')
blue=block('blue_concrete','303e91')
azure=block('light_blue_concrete','46afdc')
glass=block('cyan_stained_glass','20778b')
red=block('red_concrete','b62d25')
wine=block('red_nether_bricks','641c25')
orange=block('orange_concrete','ec6819')
wood=block('dark_oak_wood','422f32')
grass=block('moss_block','5e803c')
leaf=block('spruce_leaves[persistent=true]','275545')
bud=block('flowering_azalea_leaves[persistent=true]','63934b')
cherry=block('cherry_leaves[persistent=true]','f393ae')
carpet=block('crimson_planks','812945')
sand=block('sandstone','dbca93')
aqua=block('diamond_block','51e3df')
gilt=block('cut_sandstone','e6d295')
step=block('smooth_quartz_stairs[facing=north]','f5ebdb')
def b(x,y,z,X,Y,Z,c):
    if x<=X and z<=Z and y<=Y:
        assert -R<=x<=X<R and -R<=z<=Z<R and -59<=y<=Y<1088,(x,y,z,X,Y,Z)
        V[y+64:Y+65,z+R:Z+R+1,x+R:X+R+1]=c
def p(x,y,z,c):
    assert -R<=x<R and -R<=z<R and -59<=y<1088,(x,y,z)
    V[y+64,z+R,x+R]=c
def post(x,y,z,h,c,w=0):b(x-w,y,z-w,x+w,h,z+w,c)
def disk(x,y,z,r,c,h=None,inner=-1,octag=False):
    for j in range(-r,r+1):
        q=min(r,int(r*1.42)-abs(j)) if octag else int(sqrt((r+.36)**2-j*j))
        v=(min(inner,int(inner*1.42)-abs(j)) if octag else int(sqrt((inner+.36)**2-j*j))) if abs(j)<=inner else -1
        for l,t in ((-q,-v-1),(v+1,q)) if v>=0 else ((-q,q),):
            b(x+l,y,z+j,x+t,h if h!=None else y,z+j,c)
def line(a,d,c,w=0):
    n=max(1,*[abs(i-j) for i,j in zip(a,d)])
    for k in range(n+1):
        x,y,z=[round(i+(j-i)*k/n) for i,j in zip(a,d)]
        b(x-w,y-w,z-w,x+w,y+w,z+w,c)
def frame(x,z,y,rad,depth,c,side=False):
    # pointed archivolt with vertical jambs
    for u in range(-rad,rad+1):
        k=round(sqrt(4*rad*rad-(abs(u)+rad)**2)*.97)
        j=round(sqrt(max(0,4*rad*rad-(abs(u)+rad+1)**2))*.97)
        low=y+j if abs(u)!=rad else y-depth
        if side:b(x,low,z+u,x,y+k,z+u,c)
        else:b(x+u,low,z,x+u,y+k,z,c)
def arch(x,z,y,r,h,c,side=False,th=0):
    for u in range(-r,r+1):
        t=y+h+round(sqrt(max(0,4*r*r-(abs(u)+r)**2))*.97)
        if side:b(x-th,y,z+u,x+th,t,z+u,c)
        else:b(x+u,y,z-th,x+u,t,z+th,c)
def fin(x,y,z,n):
    post(x,y,z,y+1,brass,1)
    post(x,y+2,z,y+n,gold)
    p(x,y+n-1,z,light)
    if n>=6:
        b(x-1,y+3,z,x+1,y+3,z,gold)
        b(x,y+3,z-1,x,y+3,z+1,gold)
def lantern(x,y,z):
    for n,c in enumerate([slate,brass,light,light,gold,teal]):p(x,y+n,z,c)

lapis=block('lapis_block','284aa0')
ice=block('packed_ice','8abffe')
crystal=block('blue_ice','6fa7fd')
indigo=block('purple_terracotta','70415d')
violet=block('amethyst_block','9771c9')
pearl=block('pearlescent_froglight','ffdfef')
obs=block('blackstone','302a3d')
mahog=block('mangrove_planks','873f37')
oak=block('oak_planks','bd8b55')
book=block('bookshelf','996743')
table=block('cartography_table','855644')
paper=block('birch_planks','dfca8a')
plank=block('spruce_planks','81563d')
copper=block('waxed_cut_copper','c46c4d')
ivory=block('white_concrete','dfe4eb')
coral=block('pink_concrete','e978a4')
olive=block('green_terracotta','51592c')
tuff=block('tuff','636661')
dirt=block('rooted_dirt','75513a')
north=step
south=block('smooth_quartz_stairs[facing=south]','eee7db')
west=block('smooth_quartz_stairs[facing=west]','eee7db')
east=block('smooth_quartz_stairs[facing=east]','eee7db')
stools={k:block('dark_oak_stairs[facing='+k+']','553525') for k in ('west','east','south','north')}
slab=block('smooth_quartz_slab','eee8dc')
desk=block('spruce_slab[type=top]','825c3c')
candle=block('end_rod','fff9d4')
def arc(x,y,z,r,c,axis=0,tilt=0,w=0):
    for i in range(round(r*9)):
        t=i*2*pi/round(r*9)
        u,v=round(r*cos(t)),round(r*sin(t))
        a,b1,d=[(u,v,round(tilt*v)),(round(tilt*v),v,u),(u,round(tilt*v),v)][axis]
        post(x+a,y+b1-w,z+d,y+b1+w,c,w)
def mosaic(x,y,z,r,main=lapis,base=white):
    Z,X=np.mgrid[-r:r+1,-r:r+1]
    d=np.hypot(Z,X);t=np.arctan2(Z,X)
    a=V[y+64,z+R-r:z+R+r+1,x+R-r:x+R+r+1]
    a[d<=r]=base
    for f,c in [(1,brass),(.967,gold),(.91,main),(.80,light),(.76,bone),(.70,base),(.61,main),(.58,navy)]:
        a[d<=r*f]=c
    for i in range(3):
        m=(abs(np.cos((t-i*.19)*8))**5)*(.28-i*.04)
        a[d<r*(.55+m-i*.084)]=(brass,gold,main)[i]
    a[(d<r*.955)&(d>r*.83)&(np.cos(t*32)>.67)]=lamp
    a[(d<r*.76)&(np.abs(np.sin(t*8))*d<.6)]=gold
    a[d<r*.25]=brass;a[d<r*.2]=lamp
def col(x,z,y,h,r):
    for j,c,a in [(0,navy,2),(1,brass,2),(2,bone,1),(3,white,1),(4,gold,0),(h-5,gold,0),(h-4,bone,1),(h-3,marble,1),(h-2,brass,2),(h-1,white,2),(h,navy,2)]:
        disk(x,y+j,z,r+a,c,octag=True)
    disk(x,y+5,z,r,pillar,y+h-6,octag=True)
    if r>1:
        for u,v in [(r,0),(-r,0),(0,r),(0,-r)]:
            post(x+u,y+5,z+v,y+h-6,white)
            post(x+u,y+7,z+v,y+10,light)
milk=block('white_stained_glass','deefff')
mist=block('light_blue_stained_glass','a0d9f6')
plain=block('glass','ecfaff')
rodD=block('end_rod[facing=down]','fffaf5')
rodE=block('end_rod[facing=east]','fffaf5')
rodW=block('end_rod[facing=west]','fffaf5')
rodN=block('end_rod[facing=north]','fffaf5')
rodS=block('end_rod[facing=south]','fffaf5')
snow=block('snow_block','f6fcff')
dior=block('polished_diorite','c5c7c8')
silver=block('iron_block','dbdfe3')
clay=block('light_gray_concrete','94979b')
sky=block('light_blue_terracotta','758095')
linen=block('white_wool','efeff0')
honey=block('end_stone_bricks','e7e2b6')
def rods(x,y,z,n,dn=False):
    if dn:post(x,y-n+1,z,y,rodD)
    else:post(x,y,z,y+n-1,candle)
def gem(x,y,z,r,h,c=aqua):
    for k in range(-h,h+1):
        a=round(r*(1-abs(k)/h))
        disk(x,y+k,z,a,mist if k<0 else milk,octag=True)
        if a>0:
            disk(x,y+k,z,a-1,plain,octag=True)
            if k%4==0 or a==1:p(x,y+k,z,lamp)
            else:p(x,y+k,z,candle)
        if a>=2:
            for s in (-1,1):
                p(x+s*a,y+k,z,silver);p(x,y+k,z+s*a,mist)
    rods(x,y+h+1,z,3)
    rods(x,y-h-1,z,3,True)
def chandelier(x,y,z,h,r):
    post(x,y,z,y+h,brass)
    for level in range(3 if r>=8 else 2):
        a=max(2,r-3*level);Y=y-level*4
        disk(x,Y,z,a,silver,inner=a-1)
        disk(x,Y+1,z,a,plain,inner=a-1)
        count=24 if r>=10 else 10
        for j in range(count):
            u=x+round(a*cos(pi*2*j/count));v=z+round(a*sin(pi*2*j/count))
            if j%2==0:line((x,y+r,z),(u,Y,v),milk)
            p(u,Y,v,pearl if j%3 else gold)
            rods(u,Y-1,v,3+j%3,True)
            rods(u,Y+2,v,2+j%2)
            p(u,Y-4-j%3,v,mist)
    gem(x,y-3,z,max(1,r//4),r//2+1)
def crownlamp(x,y,z,h=9):
    post(x,y,z,y+2,pillar);p(x,y+3,z,silver)
    post(x,y+4,z,y+6,milk);p(x,y+5,z,lamp)
    rods(x,y+7,z,3)
    for i,j,c in [(1,0,rodE),(-1,0,rodW),(0,1,rodS),(0,-1,rodN)]:
        p(x+i,y+3,z+j,c);rods(x+i,y+4,z+j,3)

black=block('polished_blackstone_bricks','292534')
pitch=block('obsidian','181224')
iron=block('nether_bricks','361727')
blood=block('red_stained_glass','a2071a')
ruby=block('red_wool','ac1724')
magma=block('magma_block','bd3710')
fire=block('shroomlight','ff8634')
hot=block('orange_stained_glass','f65a13')
coals=block('crying_obsidian','321745')
ember=block('red_glazed_terracotta','951625')
noir=block('polished_blackstone_brick_stairs[facing=north]','352c38')
redslab=block('polished_blackstone_brick_slab','332735')
rust=block('gilded_blackstone','332a26')
yellow=block('yellow_concrete','ffd119')
pink=block('pink_stained_glass','ffb2c6')
petal=block('pink_wool','f09eb7')
blush=block('cherry_planks','e2acaa')
sakura=block('stripped_cherry_wood','db9da0')
frost=block('light_blue_stained_glass_pane','9ee9ff')
sea=block('prismarine','609794')
periwinkle=block('light_blue_wool','87bee0')
lilac=block('purpur_block','ae86ac')
fence=block('smooth_quartz_slab[type=top]','f4ede1')
V[0]=bed;V[1:5]=water
S=(-1,1)
def box(x,y,z,w,h,d,c):
    b(x-w,y,z-d,x+w,y+h-1,z+d,c)
def oval(x,y,z,w,h,d,c,shell=0):
    for j in range(-h,h+1):
        q=sqrt(max(0,1-(j/(h+.3))**2))
        a=round(w*q);e=round(d*q)
        if a==e:
            disk(x,y+j,z,a,c,inner=a-shell if shell and abs(j)<h-shell else -1)
        else:
            for l in range(-e,e+1):
                t=round(a*sqrt(max(0,1-(l/(e+.3))**2)))
                if shell and t>shell and abs(j)<h-shell and abs(l)<e-shell:
                    for s in S:b(x+s*t-shell//2,y+j,z+l,x+s*t+shell//2,y+j,z+l,c)
                else:b(x-t,y+j,z+l,x+t,y+j,z+l,c)
def bez(pts,n):
    for j in range(n+1):
        t=j/n;u=1-t
        yield tuple(round(sum(a*b for a,b in zip(q,[u**3,3*t*u*u,3*t*t*u,t**3]))) for q in zip(*pts))
def curve(pts,r,R1,c):
    n=round(sum(math.dist(q,t) for q,t in zip(pts,pts[1:]))*1.25)+1
    for i,(x,y,z) in enumerate(bez(pts,n)):
        a=round(r+(R1-r)*i/n)
        post(x,y-a,z,y+a,c,a)
def bridge(x,z,X,Z,y,Y,r,trim,edge,accent):
    dx=int(np.sign(X-x));dz=int(np.sign(Z-z));n=max(abs(x-X),abs(z-Z))
    for i in range(n+1):
        u=x+dx*i;v=z+dz*i;h=y+round((Y-y)*i/n)
        def strip(a,g,k,l,c):
            b(min(u+a*dz,u+g*dz),h+k,min(v+a*dx,v+g*dx),max(u+a*dz,u+g*dz),h+l,max(v+a*dx,v+g*dx),c)
        strip(-r,r,-6,0,tile);strip(-r-1,r+1,-4,-3,edge)
        strip(-r,r,0,0,white);strip(-r+1,r-1,1,5,A)
        strip(-4,4,0,0,trim)
        strip(-3,3,0,0,accent)
        if i%9==0:strip(-1,1,0,0,lamp)
        if i and h>y+round((Y-y)*(i-1)/n):strip(-r+1,r-1,0,0,{(0,-1):north,(1,0):east,(-1,0):west,(0,1):south}[dx,dz])
        for s in S:
            t=s*r;U=u+dz*t;W=v+dx*t
            sag=round(17*(.5+.5*cos(i*pi/20))**3)
            strip(t,t,-7-sag,-6,edge);p(U,h-7-sag,W,trim)
            post(U,h+1,W,h+1,edge);p(U,h+2,W,slab)
            if not i%20:
                post(U,h-6,W,h+1,pillar,1);crownlamp(U,h+2,W)
                gem(U,h-25,W,3,6)
def axis(theme):
    trim,edge,accent=[(brass,black,wine),(bone,silver,mist),(blush,pillar,bone)][theme]
    bridge(0,338,0,291,64,64,14,trim,edge,accent)
    bridge(0,291,0,99,64,160,18,trim,edge,accent)
    bridge(0,99,0,18,160,160,14,trim,edge,accent)
    for i,(z,h,r) in enumerate([(355,64,39),(291,64,22),(99,160,23)]):
        disk(0,h-11,z,r,edge,h-1,octag=True)
        for k in range(58):disk(0,h-12-k,z,max(1,round(r*(1-k/58)**1.6)),trim if k in [1,6,11] else tile,octag=True)
        disk(0,h,z,r,white,octag=True);mosaic(0,h,z,r-2,accent,white)
        for j in range(8):
            if j%4==0:continue
            t=j*pi/4;X=round(r*sin(t));Z=z+round(r*cos(t))
            crownlamp(X,h+1,Z);gem(X,h-16,Z,3,12)
    # Preserve all steps where the first and last landing meet the stair.
    for i in range(193):
        z=291-i;h=64+(i+1)//2
        b(-14,h-1,z,14,h,z,white)
        b(-14,h+1,z,14,max(169 if z>78 else h+6,h+7),z,A)
        if i%2:b(-14,h,z,14,h,z,north)
        else:
            b(-6,h,z,6,h,z,accent)
            for s in S:p(s*7,h,z,trim);p(s*8,h,z,lamp)
    b(-11,65,292,11,81,368,A)
    b(-9,161,7,9,170,99,A)
    b(-9,160,7,9,160,99,white)
    b(-4,160,7,4,160,99,accent)
    for i in range(10,99,6):
        for s in S:p(5*s,160,i,lamp)
def platform(x,z,h,r,deep,side=tile,rib=pillar,trim=silver,n=24):
    for k in range(deep):
        a=max(1,round(r*(1-k/deep)**1.13))
        disk(x,h-k,z,a,side,inner=max(-1,a-7))
        if k<10 or k%19==0:disk(x,h-k,z,a+2,trim if k in (3,8) or k%19==0 else rib,inner=a-3)
        for j in range(n):
            t=2*pi*j/n;u=x+round(a*cos(t));w=z+round(a*sin(t))
            post(u,h-k,w,h-k,rib,2 if a>44 else 1)
    disk(x,h-4,z,r,side,h);disk(x,h,z,r,white)
    for j in range(n):
        t=2*pi*j/n;u=x+round((r-2)*cos(t));w=z+round((r-2)*sin(t))
        length=round(deep*(.28+.14*(j%2)))
        for i in range(length):
            a=round(min(r/9,7)*(1-i/length)**1.55)
            disk(u,h-i,w,a,rib if i%11 else trim,octag=True)
        gem(u,h-length,w,2,7)
    gem(x,h-deep,z,4,9)
def tiles(x,z,y,r,d,base,edge):
    box(x,y,z,r,1,d,base)
    for u in range(-r,r+1,10):b(x+u,y,z-d,x+u,y,z+d,edge)
    for v in range(-d,d+1,10):b(x-r,y,z+v,x+r,y,z+v,edge)
def blossom(x,y,z,r,h,n,petals,top,stem):
    # Articulated flowering branches, hanging pollen lights.
    for j in range(n):
        t=j*2.4;dx=round(r*cos(t));dz=round(r*sin(t));k=h+random.randint(-3,4)
        line((x,y+h//3,z),(x+dx,y+k,z+dz),stem,1)
        a=round(r*.62)
        oval(x+dx,y+k,z+dz,a,max(2,a//2),a,random.choice(petals))
        disk(x+dx,y+k+a//2,z+dz,max(2,a//2),top)
        if j%3==0:rods(x+dx,y+k-a//2-1,z+dz,4,True)
    post(x,y,z,y+h*2//3,stem,1)
def finish(mode):
    if mode==0:
        changes={white:black,snow:iron,marble:dark,pillar:slate,bone:rust,tile:iron,slab:redslab,silver:rust,sky:obs,navy:wine,north:noir,milk:blood,mist:hot,plain:blood,light:fire,pearl:fire,lamp:fire,gold:brass}
    elif mode==1:
        changes={navy:sky,lapis:ivory,brass:bone,gold:gilt,tile:marble}
    else:
        changes={navy:blush,lapis:ivory,brass:bone,gold:gilt,mist:pink,plain:milk,tile:marble}
    trans=np.arange(256,dtype=np.uint8)
    for k,v in changes.items():trans[k]=v
    for y in range(0,len(V),16):V[y:y+16]=trans[V[y:y+16]]
    (root/'colors.txt').write_text(''.join(k+' '+v+'\n' for k,v in palette),encoding='utf8')
    V.tofile(root/'model.bin')
    print('Blocks above sea',np.count_nonzero(V[5:]),flush=True)
