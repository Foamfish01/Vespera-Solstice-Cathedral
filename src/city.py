"""Vespera | Summer at the hour of the black sun."""
from kit import *
def thorn(x,z,y,r,h):
    for k in range(h):
        q=round(r*(1-k/h)**1.46)
        disk(x,y+k,z,q,black if k%13 else iron,octag=True)
        if k in (2,9,h//3,2*h//3):disk(x,y+k,z,q+1,magma,octag=True)
        for s in S:
            p(x+s*q,y+k,z,wine if k%12 else fire);p(x,y+k,z+s*q,ruby if k%7 else magma)
    rods(x,y+h,z,6)
def tower(x,z,y,r,h):
    L=int(h*.56)
    disk(x,y,z,r,iron,y+L,octag=True)
    for j in range(8):
        t=j*pi/4;u=x+round(r*cos(t));v=z+round(r*sin(t))
        post(u,y,v,y+L+8,black,2)
        if j%2==1:thorn(u,v,y+L,4,int(h*.21))
        for i in range(3):
            a=y+8+i*(L//3);q=L//3-16
            for k in range(-max(1,r//4),max(1,r//4)+1):
                t1=t+pi/8;X=x+round((r+1)*cos(t1)-k*sin(t1));Z=z+round((r+1)*sin(t1)+k*cos(t1))
                top=a+q-abs(k)*2
                post(X,a,Z,top,blood if k else pitch)
                for m in range(a,top,5):p(X,m,Z,fire if k==0 else ruby)
                p(X,top+1,Z,magma)
    for k in [3,L//3,2*L//3,L-5,L-1]:
        disk(x,y+k,z,r+3,black,y+k+2,octag=True)
        disk(x,y+k+1,z,r+4,rust if k==3 else wine,octag=True)
    thorn(x,z,y+L,r+4,h-L)
def wing(s):
    # Tendons radiate from the thumb. Each membrane is a curved sheet between two bones.
    base=(121,359,-132);elbow=(336,547,-144)
    tips=[(129,252,-112),(239,230,-62),(355,255,-42),(483,306,-18),(555,401,-16)]
    def mirror(a):return (s*a[0],a[1],a[2])
    ribs=[]
    for j,(X,Y,Z) in enumerate(tips):
        rib=list(bez([elbow,(266+j*42,498,-148),(X-58+j*18,Y+85,Z-30),(X,Y,Z)],401))
        ribs.append(rib)
    for j in range(4):
        for i in range(402):
            f=i/401
            l,r=ribs[j][i],ribs[j+1][i]
            steps=max(2,round(math.dist(l,r)*1.7))
            for u in range(steps+1):
                t=u/steps;curve1=4*t*(1-t)
                X,Y,Z=[round(a*(1-t)+b1*t) for a,b1 in zip(l,r)]
                Y+=round(curve1*108*f**4);Z-=round(curve1*25*f)
                c=wine if t<.13 or t>.87 else ruby if f>.6 else iron if f<.25 else wine
                if i%37 in [0,1] and f>.31:c=red
                if u%43==0:c=blood
                if i>397:c=black
                b(s*X,Y-1,Z-2,s*X,Y+1,Z+1,c)
    for j,rib in enumerate(ribs):
        for k,(X,Y,Z) in enumerate(rib):
            q=round(10-8*k/401)
            post(s*X,Y-q,Z,Y+q,obs,q)
            post(s*X,Y-1,Z+q+1,Y+1,magma if k%15 else fire)
        X,Y,Z=rib[-1]
        curve([mirror(v) for v in [(X,Y+10,Z),(X+7,Y-6,Z),(X+5,Y-28,Z),(X-10,Y-43,Z)]],5,0,obs)
    for i in range(3):
        pts=[(77,270-i*5,-107),(113,523-i*20,-125),(258,468-i*30,-142),(336,547-i*17,-144)]
        curve([mirror(v) for v in pts],14-i*2,7,black if i!=1 else magma)
    curve([mirror(v) for v in [elbow,(349,573,-146),(365,617,-137),(357,657,-125)]],12,0,pitch)
    curve([mirror(v) for v in [elbow,(416,532,-115),(536,490,-62),(555,401,-16)]],11,1,black)
    for i in range(4):
        X=136+i*36;Y=452+i*29
        curve([mirror(v) for v in [(X,Y-38,-130),(X-4,Y,-127),(X-15,Y+14,-124),(X-10,Y+46,-120)]],7,0,obs)
def sun():
    z=-204;y=675
    # corona, shadow disk and twelve great flares
    for j in range(-116,117):
        for i in range(-116,117):
            d=hypot(i,j);a=atan2(j,i)
            if d>116:continue
            if d<84:c=pitch
            elif d<87:c=fire
            elif d<93:c=magma
            elif d<96:c=yellow
            elif abs(d-106)<1.3:c=fire
            elif d>98+sin(31*a)*8:continue
            else:c=red
            b(i,y+j,z-2,i,y+j,z+2,c)
    for k in range(32):
        t=k*pi/16;h=156 if k%4==0 else 122 if k%2==0 else 111
        for i in range(91,h):
            a=t+.052*(i-91)/35
            X=round(cos(a)*i);Y=y+round(sin(a)*i)
            q=round(5*(h-i)/(h-91))
            post(X,Y-q,z,Y+q,magma if k%2 else fire,q)
    for s in S:
        for off in range(3):
            curve([(s*64,348,-125),(s*(70+off*12),535,-127),(s*(282-off*12),596,-150),(s*(94+off*6),848-off*18,-181)],15-off*4,0,[iron,black,magma][off])
def rose(x,y,z,r):
    for j in range(-r,r+1):
        for k in range(-r,r+1):
            d=hypot(j,k)/r;t=atan2(j,k)
            if d>1:continue
            c=black if d>.94 or abs(d-.59)<.036 or abs(sin(t*8))*d<.055 else fire if d>.88 or d<.11 else magma if abs(d-.37-.14*cos(8*t))<.07 else blood
            b(x+j,y+k,z-1,x+j,y+k,z+1,c)
            if c==black:p(x+j,y+k,z+2,rust)
def cathedral():
    # Nave, transept windows, lancet tracery, choir and throne.
    tiles(0,-74,160,80,91,black,slate)
    for s in S:
        X=s*64
        box(X,161,-75,3,132,92,black)
        for Z in range(-146,12,26):
            arch(X,Z,174,9,68,blood,True,4)
            for q in S:
                frame(X+q*5,Z,242,10,68,magma,True)
                frame(X+q*6,Z,242,11,68,obs,True)
                for k in [-5,0,5]:
                    post(X+q*4,175,Z+k,246,iron)
                    for i in range(177,245,10):p(X+q*5,i,Z+k,fire)
            col(s*53,Z-12,161,127,3)
            line((s*53,278,Z-12),(0,337,Z-12),slate,2)
            line((s*53,281,Z-12),(0,340,Z-12),magma)
            line((X,281,Z-12),(s*98,182,Z-12),black,3)
            post(s*97,160,Z-12,195,obs,3)
            thorn(s*97,Z-12,192,5,41)
    for X in range(-68,69):
        h=373-round(1.28*abs(X))
        b(X,h-4,-172,X,h,21,iron if X%8 else black)
        for Z in (-167,13):b(X,161,Z-3,X,h-3,Z+3,black)
        for Z in range(-170,22,24):b(X,h,Z,X,h+1,Z+1,wine)
        b(X,h-1,18,X,h+2,22,magma if X%3==0 else rust)
    arch(0,12,161,21,36,A,False,13)
    for j in range(6):frame(0,17+j,197,22+j,36,[magma,black,rust,wine,black,iron][j])
    for s in S:
        for X in [34,53]:
            arch(s*X,17,175,6,81,blood)
            frame(s*X,18,256,7,81,magma)
            post(s*X,175,18,252,rust)
        for X in [28,44,63]:
            col(s*X,21,161,124,2);thorn(s*X,21,283,5,66)
    rose(0,288,19,44);rose(0,275,-162,39)
    for Z in [-26,-82,-133]:
        chandelier(0,240,Z,129,17)
        for s in S:chandelier(37*s,209,Z,91,7)
    box(0,160,-60,11,1,74,wine)
    for s in S:
        b(10*s,160,-137,10*s,160,14,brass)
        for z in range(-111,8,8):
            u,v=sorted([s*18,s*43])
            b(u,161,z,v,161,z+1,stools['south'])
            b(u,161,z+2,v,163,z+2,wood)
            for x in (18,43):post(x*s,161,z+2,164,rust);p(x*s,165,z+2,fire)
            crownlamp(s*13,161,z)
        for i in range(8):
            X=s*(16+4*i);post(X,160,-143,189+4*i,black,1)
            thorn(X,-143,188+4*i,3,51-i*3)
    for k in range(10):
        box(0,161+k,-143,31-k,1,24-k,iron)
        b(-6,161+k,-119-k,6,161+k,-119-k,noir)
    for i in range(-10,11):
        h=214-abs(i)*3
        b(i,171,-151,i,h,-147,wine if i%2 else rust)
        p(i,h+1,-147,fire)
    box(0,171,-143,8,5,5,ruby)
    for s in S:post(9*s,171,-142,181,black,2)

def ambulatory():
    # The two raised aisles share a single oval vault, supported by tapering ribs.
    for i in range(3800):
        t=i*2*pi/3800
        x=round(492*sin(t));z=round(371*cos(t))-16
        y=min(160,64+round(112*(1-cos(t))))
        e=abs(cos(t*32))
        h=9+round(38*e**8)
        post(x,y-7,z,y,black,10)
        post(x,y-1,z,y,wine,7)
        post(x,y,z,y,iron,5)
        for q in S:
            X=x+q*round(11*sin(t));Z=z+q*round(11*cos(t))
            post(X,y-h,Z,y+2,obs,1)
            p(X,y-h-1,Z,magma);p(X,y-4,Z,ruby);p(X,y+3,Z,rust)
            if i%38==0:crownlamp(X,y+3,Z)
            if cos(t)<.75:
                post(X,y+25,Z,y+27,black,1)
                p(X,y+24,Z,magma)
                if i%38==0:post(X,y+1,Z,y+26,black,1)
    for j in range(32):
        t=j*pi/16;x=round(492*sin(t));z=round(371*cos(t))-16
        y=min(160,64+round(112*(1-cos(t))))
        if j%16==0:continue
        for k in range(56):
            disk(x,y-6-k,z,round(12*(1-k/56)**1.4),black if k%11 else wine,octag=True)
        gem(x,y-64,z,3,9)
    # A broken-in-perspective solar armature winds through the wing roots.
    for i in range(3200):
        t=i*pi/1600
        for j in (0,9):
            X=round((530+j)*cos(t));Z=-86+round((293+j)*sin(t));Y=round(303-166*sin(t)+X*.14)
            post(X,Y-1,Z,Y+1,rust if j else magma,1)
            if not i%40:gem(X,Y,Z,2,6)
def annex(s):
    # Two long transepts, each bay gets shallower towards the ring.
    for i in range(80,419):
        x=i*s
        z=round(-84+62*((i-80)/338)**2)
        w=round(39-(i-80)*.066)
        h=round(242-(i-80)*.19)
        b(x,145,z-w-4,x,160,z+w+4,black)
        b(x,159,z-7,x,160,z+7,wine)
        for q in S:
            b(x,161,z+q*w-1,x,h,z+q*w+1,iron)
            p(x,h-2,z+q*(w+2),magma)
        for u in range(-w-3,w+4):
            y=h+round((w+3-abs(u))*1.42)
            b(x,y-1,z+u,x,y+1,z+u,black if i%24 else rust)
        p(x,h+round((w+3)*1.42)+2,z,red)
        for q in S:
            Z=z+q*(w+2)
            k=abs((i-80)%24-12)
            if k<8:
                b(x,165,Z,x,h-6-k*2,Z,blood if k not in [0,7] else black)
                p(x,h-5-k*2,Z,magma)
                if k==3:post(x,166,Z,h-12,fire)
            if k==12:
                col(x,Z,161,h-161,2)
                post(x,109,Z,160,black,2)
                line((x,110,Z),(x,144,z),obs,1)
                if q==1:thorn(x,Z,h,3,22+(440-i)//12)
            b(x,145-abs(12-k),Z,x,154,Z,black)
            p(x,144-abs(12-k),Z,magma)
        if i%30==0:chandelier(x,h-10,z,round((w+3)*1.42)+8,4)
    for x,z,r,h in [(102,-83,13,284),(200,-76,10,211),(319,-53,8,137),(414,-24,6,75)]:
        for q in S:tower(s*x,z+q*(34 if x<300 else 23),160,r,h if q>0 else int(h*.81))
        line((s*x,154,z+15),(s*x,80,z),black,4)
        for k in [-2,0,2]:
            post(s*x+k,19,z+43,152,hot if k else magma)
        line((s*x,19,z),(s*x,19,z+44),rust,3)
        line((s*x,18,z),(s*x,86,z),pitch,3)
    bridge(410*s,-22,491*s,-22,160,160,9,iron,black,wine)
    for i in range(51,496):
        Z=round(-84+62*(max(0,min(338,i-80))/338)**2)
        b(i*s,160,Z-6,i*s,160,Z+6,black)
        b(i*s,161,Z-6,i*s,173,Z+6,A)
        if i%8==0:p(i*s,160,Z,fire)
def build():
    ambulatory()
    # A pointed keel replaces the round island.
    for z in range(-235,106):
        w=min(107,round(116-(abs(z+65)/172)**2*88))
        b(-w,143,z,w,160,z,black)
        for j in range(-w,w+1):
            k=round(20+103*max(0,1-abs(j)/w)**2*(.5+.5*cos((z+60)*pi/192)))
            b(j,144-k,z,j,143,z,iron if abs(j)%14 else obs)
    for s in S:wing(s)
    sun();cathedral()
    for s in S:
        tower(78*s,-15,160,12,335)
        tower(41*s,-141,160,12,303)
        curve([(s*62,286,-10),(s*82,343,-20),(s*105,364,-53),(s*120,419,-130)],5,1,obs)
        for i in range(5):
            X=s*(156+i*27);Y=351-i*14
            for a in range(Y,487+i*7,6):arc(X,a,-128,3,rust,axis=(a//6)%2)
            gem(X,Y,-128,4,13)
        annex(s)
    tower(0,-190,160,18,382)
    axis(0)
    for i in range(24):
        t=i*pi/12;X=round(32*sin(t));Z=355+round(32*cos(t))
        if i not in (0,6,12,18):post(X,65,Z,66+i%3,rust);p(X,67+i%3,Z,fire)
    line((0,65,385),(0,81,370),rust,1)
    for j in range(1151,196,-1):V[j]=V[j-192]
    V[5:197]=0
    crypt()
    finish(0)

def crypt():
    # Three descending orbits encircle an inverted lantern. Each is open towards the viewer.
    for j,(rx,rz,H,z0) in enumerate([(428,319,156,-18),(334,253,68,-35),(218,167,8,-51)]):
        for i in range(3600):
            t=i*pi/1800;X=round(rx*sin(t));Z=z0+round(rz*cos(t))
            y=H-round((43-j*9)*cos(t))+round(sin(t)*(24 if j==1 else -17))
            k=min(i,3600-i)
            if k<105+j*22:continue
            a=round(22*abs(cos((24-4*j)*t))**10)
            post(X,y-6,Z,y,black,7 if j==0 else 4)
            for s in S:
                u=X+round((8-j*2)*s*sin(t));v=Z+round((8-j*2)*s*cos(t))
                post(u,max(-55,y-10-a),v,y+2,iron,1)
                p(u,y,v,ruby);p(u,y-6,v,magma);p(u,max(-55,y-10-a),v,fire)
                if j<2:
                    post(u,y+26-a,v,y+27-a,obs,1)
                    p(u,y+25-a,v,wine)
                    if a>17:post(u,y,v,y+12,slate)
            if i%75==0 and j<2:gem(X,y-23,Z,2,10)
        for s in S:
            X=round(rx*sin((105+j*22)*pi/1800))*s
            Z=z0+round(rz*cos((105+j*22)*pi/1800))
            thorn(X,Z,H-40,5,48)
    for s in S:
        for x,z,h in [(102,-82,260),(200,-75,202),(319,-53,151),(414,-25,77)]:
            curve([(x*s,303,z),(x*s,125,z),(x*s,123,z+90),(0,52,-64)],6,1,black)
            line((s*x,188,z+45),(s*x,h//2,z+45),magma,1)
        for a in (.53,1.05,1.66,2.3,2.9):
            pts=[]
            for rx,rz,y,z in [(492,371,265,-16),(428,319,156,-18),(334,253,68,-35),(218,167,8,-51)]:
                pts.append((s*round(rx*sin(a)),y-round(35*cos(a)),z+round(rz*cos(a))))
            for u,v in zip(pts,pts[1:]):
                line(u,v,obs,3);line((u[0],u[1],u[2]+4),(v[0],v[1],v[2]+4),wine,1)
        for j in range(3):
            curve([(s*(92+j*12),271,1),(s*(194+j*13),199,17),(s*54,44,80),(s*8,-25,-22)],6-j,0,obs if j!=1 else magma)
        # curved flying buttresses from the approach to the high transepts
        for d in [1,-1]:
            curve([(s*18,271,250),(s*89,212,240),(s*260,250,72),(s*315,346,-46)],4,6,black)
            curve([(s*18,276,250),(s*89,217,240),(s*260,255,72),(s*315,351,-46)],1,1,magma)
            break
    for i in range(6):
        t=i*pi/3;X=round(79*sin(t));Z=round(79*cos(t))-53
        curve([(X,223,Z),(X*2,108,Z),(X,25,Z),(0,-30,-53)],5,1,obs)
    gem(0,98,-53,35,112)
    for r,y in [(55,83),(67,116),(59,148)]:
        disk(0,y,-53,r,black,y+3,r-5);disk(0,y+4,-53,r,magma,inner=r-2)
if __name__=='__main__':build()
