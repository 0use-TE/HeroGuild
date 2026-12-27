"""The interface, painted at twice the density of the world (640x360): iron, gold and parchment."""
import math,json
from PIL import Image,ImageDraw,ImageFont
hx=lambda s:tuple(int(s.lstrip('#')[i:i+2],16) for i in(0,2,4))+(255,)
INK='0e0a14';GOLD=('fff2b8','f0c860','c8923c','7a4c24','3e2414');IRON=('8c86a4','5c5474','3c3452','282138','1a1526')
STEEL=('ffffff','d4e0ea','94a8bc','56687e','2e3a4c');WOOD=('c8925c','9c643c','74462c','4c2c20','301a16');BLUE=('ffffff','c4e8ff','6cb4f4','3070c0','183c78');RED=('ffc8b8','f07060','c83c44','8a2438','4c1428');GREEN=('e8ffc0','a4d85c','5c9c44','34683c','1c3c2c');FIRE=('fff8c8','ffd060','f08c38','b84428','601c1c');VIO=('f4e0ff','c89cf4','8c5cd0','54348c','2c1c50')
class Ic:
    """icon painter: parts are drawn big, snapped to pixels, then lit from the upper left"""
    def __init__(s,n,h=None,k=1,off=0): s.off=off;s.n=n;s.h=h or n;s.k=k;s.im=Image.new("RGBA",(n,s.h));s.all=set()
    def part(s,fn,ramp,out=True,flat=False):
        z=8;m=Image.new("L",(s.n*z,s.h*z));fn(ImageDraw.Draw(m),z*s.k);m=(m.transform(m.size,Image.AFFINE,(1,0,-s.off*z,0,1,-s.off*z)) if s.off else m).resize((s.n,s.h),Image.BOX);M={(x,y) for x in range(s.n) for y in range(s.h) if m.getpixel((x,y))>118};q=s.im.load()
        if not M: return s
        if out:
            for x,y in M:
                for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                    k=(x+a,y+b)
                    if k not in M and 0<=k[0]<s.n and 0<=k[1]<s.h: q[k]=hx(INK)
        y0=min(y for _,y in M);y1=max(y for _,y in M)
        for x,y in M:
            tl=(x-1,y) not in M or (x,y-1) not in M;br=(x+1,y) not in M or (x,y+1) not in M;t=(y-y0)/max(1,y1-y0)
            i=2 if flat else 0 if tl and not br else 3 if br and not tl else 1 if t<.4 else 2
            if tl and br: i=1
            q[x,y]=hx(ramp[i])
        return s
def poly(*p): return lambda d,z:d.polygon([(x*z,y*z) for x,y in p],fill=255)
def line(p,w): return lambda d,z:d.line([(x*z,y*z) for x,y in p],fill=255,width=int(w*z),joint="curve")
def disc(x,y,r,k=0,ry=None):
    def f(d,z):
        q=ry or r;d.ellipse(((x-r)*z,(y-q)*z,(x+r)*z,(y+q)*z),fill=255)
        if k: d.ellipse(((x-r+k)*z,(y-q+k)*z,(x+r-k)*z,(y+q-k)*z),fill=0)
    return f
def arc(x,y,r,a,b,w): return lambda d,z:d.arc(((x-r)*z,(y-r)*z,(x+r)*z,(y+r)*z),a,b,fill=255,width=int(w*z))
def moon(x,y,r,dx,r2):
    def f(d,z): d.ellipse(((x-r)*z,(y-r)*z,(x+r)*z,(y+r)*z),fill=255);d.ellipse(((x+dx-r2)*z,(y-r2)*z,(x+dx+r2)*z,(y+r2)*z),fill=0)
    return f
def backdrop(n,c0,c1):
    im=Image.new("RGBA",(n,n));a,b=hx(c0),hx(c1);B=((0,8,2,10),(12,4,14,6),(3,11,1,9),(15,7,13,5))
    for y in range(n):
        for x in range(n): k=min(1,math.hypot(x-n/2,y-n*.55)/(n*.72));k=(int(k*5+B[y%4][x%4]/16))/5;k=min(1,k);im.putpixel((x,y),tuple(round(a[i]+(b[i]-a[i])*k) for i in range(3))+(255,))
    return im
def arrow(I,x0,y0,x1,y1,w=1.6,head=4,ramp=STEEL,fl=True):
    L=math.hypot(x1-x0,y1-y0);u,v=(x1-x0)/L,(y1-y0)/L
    I.part(line([(x0,y0),(x1-u*2,y1-v*2)],w),WOOD)
    if fl: I.part(poly((x0+u*4,y0+v*4),(x0-v*2.4,y0+u*2.4),(x0+u*1.5,y0+v*1.5),(x0+v*2.4,y0-u*2.4)),RED)
    I.part(poly((x1,y1),(x1-u*head-v*head*.7,y1-v*head+u*head*.7),(x1-u*head+v*head*.7,y1-v*head-u*head*.7)),ramp)
def plate():
    """the iron plate everything lies on (look.css)"""
    O={};ink=hx(INK)
    n=24;im=Image.new("RGBA",(n,n));d=ImageDraw.Draw(im);d.rectangle((1,0,n-2,n-1),fill=ink);d.rectangle((0,1,n-1,n-2),fill=ink)
    d.rectangle((1,1,n-2,n-2),fill=hx('8a5c34'));d.line((1,1,n-2,1),fill=hx('f0c860'));d.line((1,1,1,n-2),fill=hx('c8923c'));d.rectangle((2,2,n-3,n-3),fill=ink);d.rectangle((3,3,n-4,n-4),fill=hx('4a4260'));d.rectangle((4,4,n-4,n-4),fill=hx('161224'));d.rectangle((4,4,n-5,n-5),fill=hx('221c34'))
    for x,y in((0,0),(n-5,0),(0,n-5),(n-5,n-5)): d.rectangle((x,y,x+4,y+4),fill=ink);d.rectangle((x+1,y+1,x+3,y+3),fill=hx('c8923c'));d.point((x+1,y+1),fill=hx('fff2b8'));d.point((x+3,y+3),fill=hx('8a5c34'))
    O["ui_plate"]=im
    return O
# ---- skills: like the tools beside them, one big solid thing on the plain dark of the plate. Every skill of a hero has a colour and a pose of its own, and the lower right corner is left to the key
AIR=('ffffff','c4e8ff','6cb4f4','3070c0','183c78');WIND=('ffffff','d0fff0','70d8c0','2c8c88','144c54');HEAT=('fff8d0','ffd860','f49038','c04c28','601c1c')
def solid(I,P):
    """P: {(x,y): colour}, with a line of ink round it"""
    q=I.im.load();ok=lambda x,y:0<=x<I.n and 0<=y<I.h
    for x,y in P:
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if (x+a,y+b) not in P and ok(x+a,y+b): q[x+a,y+b]=hx(INK)
    for k,c in P.items():
        if ok(*k): q[k]=hx(c)
def sword(I,x,y,L,way='right'):
    """the soldier's straight, thick sword, a pixel at a time. (x,y) is where the blade meets the guard; way: right, up, or slant (corner to corner)"""
    if way=='slant':
        P={}
        for i in range(L): P.update({(x+i,y-i-1):'ffffff',(x+i,y-i):'e4ecf2',(x+i+1,y-i):'a8b8c8',(x+i+1,y-i-1):'e4ecf2',(x+i+2,y-i):'8498ac'})
        P[x+L+1,y-L]='ffffff';solid(I,P);P={}
        for i in range(-3,4): P[x+i,y+i+1]='ffd870' if i<0 else 'e0a040' if i<2 else 'a86830';P[x+i-1,y+i+1]='f0c060' if i<1 else 'b87838'
        solid(I,P);P={}
        for i in range(1,5): P[x-i-1,y+i+1]='a86c40';P[x-i,y+i+1]='6c4028'
        return solid(I,P)
    at=(lambda u,v:(x+u,y+v)) if way=='right' else (lambda u,v:(x+v,y-u))
    solid(I,{at(i,j):c for i in range(L) for j,c in enumerate(('ffffff','d8e4ec','94a8bc')) if i<L-1 or j==1})
    solid(I,{at(-k,j):('ffd870' if j<1 else 'e0a040' if j<3 else 'a86830') for k in(1,2) for j in range(-2,5)})
    solid(I,{at(-k,j):('a86c40' if j<1 else '6c4028') for k in(3,4,5) for j in(0,1,2)})
def streak(I,x,y,l,c): solid(I,{(x+i+j,y-i):c[3] if i<l*.3 else c[2] if i<l*.6 else c[1] for i in range(l) for j in(0,1)})
def sweep(cx,cy,rx,ry,a0,a1,w,p):
    """a cut: thin where it began, thick where the blade is"""
    def f(d,z):
        A=[];B=[]
        for i in range(61):
            u=i/60;a=math.radians(a0+(a1-a0)*u);k=w*u**p*min(1,(1-u)*7+.12);A.append(((cx+rx*math.cos(a))*z,(cy+ry*math.sin(a))*z));B.append(((cx+(rx-k)*math.cos(a))*z,(cy+(ry-k*ry/rx)*math.sin(a))*z))
        d.polygon(A+B[::-1],fill=255)
    return f
def skills():
    N=26;O={}
    def one(k,fn): I=Ic(N);fn(I);b=Image.new("RGBA",(N,N),hx('221c34'));b.alpha_composite(I.im);O["sk_"+k]=b
    def mk(k,c0,c1,fn): I=Ic(N);fn(I);b=backdrop(N,c0,c1);b.alpha_composite(I.im);O["sk_"+k]=b
    def f(I):
        for y,a,l in((6,2,6),(11,0,7),(16,3,5)): solid(I,{(a+i,y+j):AIR[3] if i<l*.4 else AIR[2] for i in range(l) for j in(0,1)})
        I.part(moon(11.5,12,11.5,-5.5,10.5),AIR)
    one("crescent",f)
    def f(I):
        I.part(poly((4,4),(20,4),(20,13),(12,23),(4,13)),GOLD);I.part(poly((6.5,6.5),(17.5,6.5),(17.5,12.5),(12,19.5),(6.5,12.5)),BLUE);I.part(poly((11,7),(13,7),(13,18),(11,18)),STEEL,False)
        I.part(poly((20,0),(21.4,4.2),(26,6),(21.4,7.6),(20,12),(18.6,7.6),(14,6),(18.6,4.2)),STEEL)
    mk("counter",'54709c','121a30',f)
    def f(I):
        for y,x,l in((3,10,13),(17,4,12)):                     # the thrusts before and after it, in red
            solid(I,{(x+i,y+j):('ffc8b8','f07060','c83c44')[j] for i in range(l) for j in range(3) if i<l-1 or j==1});solid(I,{(x-1-k,y+j):('f07060','c83c44')[k] for k in(0,1) for j in range(-1,4)});solid(I,{(x-3-k,y+1):RED[3] for k in range(3)})
        sword(I,7,10,18)
    one("thrusts",f)
    def f(I): I.part(moon(9,13,13,-6,11.5),BLUE);I.part(poly((1,24),(3,22),(20,7),(25,1),(20,9),(4,25)),STEEL)
    mk("break",'a04a34','240e14',f)
    one("throw",lambda I:(streak(I,1,12,9,AIR),streak(I,5,4,4,AIR),streak(I,15,16,8,AIR),sword(I,8,16,12,"slant")))
    one("whirl",lambda I:(I.part(sweep(12.5,10.5,12,6,182,358,4.2,.5),WIND),sword(I,11,16,15,"up"),I.part(sweep(12.5,11,12,7,2,178,5,.5),WIND)))
    one("cleave",lambda I:(I.part(sweep(11.5,14,13,12.5,172,362,9,.75),HEAT),sword(I,7,13,17)))
    def lens(x0,y0,x1,y1,w):
        mx,my=(x0+x1)/2,(y0+y1)/2;L=math.hypot(x1-x0,y1-y0);u,v=-(y1-y0)/L*w,(x1-x0)/L*w;return poly((x0,y0),(mx+u,my+v),(x1,y1),(mx-u,my-v))
    one("flash",lambda I:(I.part(lens(1,20,24,2,2.7),VIO),I.part(lens(1,3,21,22,2.7),VIO),I.part(poly((11.5,5),(13.2,9.8),(18,11.5),(13.2,13.2),(11.5,18),(9.8,13.2),(5,11.5),(9.8,9.8)),('ffffff','ffffff','f4e0ff','c89cf4','8c5cd0'))))
    def f(I): I.part(arc(8,13,11,-68,68,2.6),WOOD);I.part(line([(12,3.2),(5,13),(12,22.8)],.9),STEEL,False);arrow(I,3,13,25,13,2,6)
    mk("power",'8a5a2c','24140e',f)
    def f(I):
        I.part(poly((11,1),(15,1),(15,14),(13,18),(11,14)),STEEL);I.part(poly((8,3),(18,3),(18,5),(8,5)),GOLD)
        I.part(poly((1,24),(3,17),(6,22),(8,14),(11,22),(13,19),(15,22),(18,14),(20,22),(23,17),(25,24)),FIRE)
    mk("slam",'a04c24','2c100e',f)
    def f(I):
        I.part(poly((2,15),(4,19),(12,18),(20,23),(20,4),(12,11),(4,11)),GOLD);I.part(disc(19.5,13.5,3,0,9.5),WOOD)
        for r in(4.5,8): I.part(arc(17,13.5,r+3,-38,38,1.4),RED,False)
    mk("roar",'a03038','2c0c18',f)
    def f(I):
        for a in(-52,-26,0,26,52): t=math.radians(a);arrow(I,4+math.cos(t)*4,13+math.sin(t)*3,4+math.cos(t)*21,13+math.sin(t)*15,1.2,4.4,STEEL,False)
        I.part(disc(4,13,2.6),GOLD)
    mk("fan",'3c7c50','0c2018',f)
    def f(I):
        for x in (3,13,23): arrow(I,x,2 if x==13 else 5,13+(x-13)*.32,18,1.5,5,AIR)
        I.part(poly((5,21),(10,20),(13,17),(16,20),(21,21),(15,22),(13,25),(11,22)),GOLD)
    mk("gather",'6e42a1','160f36',f)
    def f(I): I.part(disc(14,13,10.5,2.6),BLUE);I.part(disc(14,13,5.4,1.2),VIO,False);arrow(I,1,13,26,13,1.8,6,BLUE,False)
    mk("moon",'3454a4','0c1030',f)
    def f(I):
        for x,y in((6,10),(13,18),(20,12)): arrow(I,x-3,y-10,x,y+3,1.4,5)
        for x in(3,9,17,23): I.part(line([(x,24),(x+1,21)],1),GREEN,False)
        I.part(line([(1,24.6),(25,24.6)],1.2),GREEN,False)
    mk("rain",'4c7c94','0e1c2c',f)
    # The cross on the templar's shield, its edge on the charge, and the
    # crossguard of the weapon coming down through a shaft of light.
    def guard(I):
        I.part(poly((3,6),(12,2),(21,6),(20,15),(17,20),(12,24),(7,20),(4,15)),GOLD)
        I.part(poly((6,8),(12,5),(18,8),(17.5,14),(16,17),(12,21),(8,17),(6.5,14)),RED)
        I.part(poly((10.5,7),(13.5,7),(13.5,10),(16.5,10),(16.5,13),(13.5,13),(13.5,17),(12,19),(10.5,17),(10.5,13),(7.5,13),(7.5,10),(10.5,10)),GOLD,False)
        I.part(poly((20,0),(21.5,4),(26,5),(21.5,6.5),(20,11),(18.5,6.5),(14,5),(18.5,4)),STEEL)
    mk('guard','4c6898','16142c',guard)
    def rush(I):
        for x,y in ((3,5),(0,10),(3,15)):
            I.part(poly((x,y),(16,y),(16,y+3),(x+4,y+2)),AIR)
        I.part(poly((7,3),(15,3),(23,12),(11,22),(4,22),(15,12)),STEEL)
        I.part(poly((11,2),(18,3),(25,12),(13,22),(8,22),(19,12)),GOLD)
        I.part(poly((12,5),(16,5),(21,12),(12,19),(9,19),(16,12)),RED,False)
    mk('rush','356eaa','0e1c38',rush)
    def judgment(I):
        for x in (4,19): I.part(line([(x,1),(x,12)],2),VIO,False)
        I.part(poly((10,0),(14,0),(14,5),(10,5)),WOOD)
        I.part(poly((9,5),(15,5),(15,14),(12,19),(9,14)),STEEL)
        I.part(poly((5,6),(7,4),(17,4),(19,6),(16,7),(8,7)),GOLD)
        I.part(disc(12,5.5,1.5),RED,False)
        I.part(poly((1,21),(9,19),(3,13),(10,17),(12,14),(14,17),(22,13),(16,19),(24,21),(15,21),(12,25),(9,21)),HEAT)
        I.part(disc(12,19,2),('ffffff',)*5,False)
    mk('judgment','9964bc','27103a',judgment)
    # Star magic. The same four-point star marks both the core and its echo.
    cyan=('f3ffff','97ffff','33c6ec','3372c7','1c3065')
    nova=('ffffff','fff4be','ffc65c','ee713a','8c3452')
    amethyst=('fff1ff','eba5ff','bd60ff','6939bb','2c1c50')
    def star(I,x,y,r,ramp,edge=True):
        pts=[]
        for j in range(8):
            angle=j*math.pi/4
            size=r*(.32 if j%2 else 1.)
            pts.append((x+math.cos(angle)*size,y+math.sin(angle)*size*1.13))
        I.part(poly(*pts),ramp,edge)
        I.part(disc(x,y,max(1,r*.23)),('ffffff',)*5,False)
    def orbit(I):
        I.part(disc(12,12,7.6),VIO)
        I.part(disc(12,12,5.5),amethyst,False)
        # Two separated arcs let the ring pass behind the upper rim.
        I.part(line([(5,13),(2,17),(2,19),(6,19),(14,16),(21,11),(24,7),(23,5),(20,5)],2),amethyst)
        star(I,12,11,5,('ffffff','fff2ff','f3dbff','e8a6ff'),False)
        star(I,21,9,3.6,nova)
        star(I,4,5,2.5,cyan,False)
    mk('orbit','6e429c','190e36',orbit)
    def plunge(I):
        for x in (5,19):
            I.part(line([(x,2),(x,10)],2),amethyst,False)
        I.part(poly((9,0),(15,0),(14,12),(12,21),(10,12)),amethyst)
        I.part(line([(2,17),(6,21),(12,22),(18,21),(22,17)],2),cyan)
        star(I,12,14,7,cyan)
        star(I,20,5,2.8,amethyst,False)
    mk('plunge','524696','171239',plunge)
    def mirror(I):
        # The silhouette echoes the bent wizard hat and trailing robe.
        for x,y,p in ((1,7,BLUE),(10,4,cyan)):
            for h in (6,12):
                I.part(line([(x-4,y+h),(x+7,y+h)],1.5),p,False)
            I.part(poly((x+1,y+2),(x+7,y),(x+10,y+4),(x+14,y+6),
                        (x+10,y+6),(x+9,y+9),(x+11,y+14),(x+4,y+13),
                        (x-1,y+15),(x+4,y+9),(x+3,y+7),(x,y+6),(x+4,y+4)),p)
            I.part(line([(x+5,y+6),(x+10,y+6)],1.6),('1c2258',)*4,False)
        star(I,21,6,4,STEEL,False)
    mk('mirror','237b96','121839',mirror)
    def meteor(I):
        I.part(poly((2,16),(5,9),(14,2),(12,8),(25,0),(21,10),(24,8),
                    (17,18),(10,23),(5,22)),FIRE)
        I.part(poly((4,15),(12,9),(10,14),(21,5),(16,14),(10,20)),nova,False)
        I.part(disc(9,16,6),nova)
        I.part(poly((5,17),(7,13),(11,13),(13,16),(11,20),(7,20)),FIRE,False)
        star(I,8,15,3.5,nova,False)
        for x,y in ((3,6),(17,21),(21,16)):
            I.part(line([(x,y),(x+2,y-2)],1.5),nova,False)
    mk('meteor','ac4436','321325',meteor)
    def collapse(I):
        for i in range(3):
            a=i*120
            I.part(sweep(12.6,12.4,12,12,a-155,a+8,5,.86),amethyst)
        I.part(disc(12.5,12.5,6.5),amethyst)
        I.part(disc(12.5,12.5,4.6),('170d2b',)*4,False)
        star(I,12.5,12.5,3.2,amethyst,False)
    mk('collapse','8747b0','1c1033',collapse)
    def twinstar(I):
        for x,y,p in ((8,16,BLUE),(17,8,cyan)):
            I.part(disc(x,y,6.3),p)
            star(I,x,y,6.2,('ffffff','edffff','adffff','67dbff'),False)
        I.part(arc(12,13,11,180,248,2.1),cyan)
        I.part(arc(13,12,11,0,66,2.1),cyan)
    mk('twinstar','274bac','101331',twinstar)
    def apocalypse(I):
        I.part(disc(12.5,12.5,10,2),GOLD)
        for x,y in ((3,3),(3,22),(22,3),(22,22)):
            I.part(lens(12.5,12.5,x,y,2.3),amethyst)
        star(I,12.5,12.5,11,nova)
        I.part(disc(12.5,12.5,4.3),VIO)
        star(I,12.5,12.5,3.6,amethyst,False)
    mk('apocalypse','8c4397','270e36',apocalypse)
    def rift(I):
        I.part(poly((20,0),(9,9),(11,11),(3,18),(7,17),(3,26),
                    (15,18),(14,15),(23,8),(17,9)),amethyst)
        I.part(poly((20,0),(11,9),(13,11),(6,17),(10,15),(3,26),
                    (15,17),(14,14),(21,9),(16,10)),('1b103c',)*4,False)
        I.part(line([(21,9),(15,15),(16,17),(7,24)],2.1),cyan,False)
        star(I,6,7,3.5,cyan,False)
        star(I,20,18,3.6,amethyst,False)
    mk('rift','344c92','170e30',rift)
    # Keep the silhouette when battle spirit fills. A gilded frame and a
    # second, warmer highlight distinguish the three empowered skills.
    jade=('f4ffff','97ffff','38dacc','1686a5','17446d')
    def lancesweep(I,ready):
        light=nova if ready else jade
        I.part(sweep(12,12,12,8,180,349,5,.65),light)
        I.part(line([(2,11),(16,11)],3),STEEL)
        I.part(poly((3,4),(9,5),(14,10),(7,9),(5,7),(7,7)),RED)
        I.part(poly((12,11),(16,7),(25,11),(16,15)),STEEL)
        I.part(poly((13,11),(24,11),(16,15)),light,False)
        I.part(line([(12,9),(12,14)],2),GOLD)
        I.part(sweep(12,12,12,9,-4,170,7,.48),light)
        I.part(sweep(12,12,12,9,21,171,2,.55),STEEL,False)
    def lanceupper(I,ready):
        I.part(sweep(8,8,16,16,109,-13,7 if ready else 6,.75),jade)
        I.part(sweep(8,8,16,16,93,-12,4 if ready else 2,.5),nova if ready else GOLD,False)
        I.part(line([(5,24),(13,10)],3),STEEL)
        I.part(poly((2,11),(7,10),(12,13),(7,14),(8,16),(3,15),(5,13)),RED)
        I.part(poly((10,12),(10,7),(18,1),(17,10),(12,13)),nova if ready else STEEL)
        I.part(poly((12,12),(18,1),(17,10)),GOLD if ready else jade,False)
        I.part(line([(12,12),(17,3)],1),('ffffff',)*5,False)
        I.part(line([(9,11),(14,14)],2),GOLD)
        star(I,5,5,3,nova,False)
    def cavalry(I,ready):
        for x,y in ((3,7),(2,12),(5,17)):
            I.part(poly((x,y),(13,y-2),(13,y+2),(x+3,y+2)),jade)
        I.part(poly((6,11),(11,10),(20,3),(22,15),(12,14),(7,15)),nova if ready else GOLD)
        I.part(poly((10,15),(17,15),(17,23),(14,20),(10,22)),RED)
        I.part(line([(12,16),(12,19)],1),nova,False)
        I.part(disc(21,9,2.5,0,6.5),GOLD)
        I.part(disc(21,9,1.5,0,4.5),FIRE if ready else WOOD,False)
        I.part(line([(6,11),(7,15)],2),STEEL)
        star(I,12,6,3,nova,False)
    for k,bg,paint in (('lancesweep','2366ae',lancesweep),('lanceupper','238d82',lanceupper),('cavalry','a93f53',cavalry)):
        mk(k,bg,'121435',lambda I:paint(I,False))
        mk(k+'_ready','e57532','5a1232',lambda I:paint(I,True))
        d=ImageDraw.Draw(O['sk_'+k+'_ready'])
        d.rounded_rectangle((0,0,25,25),radius=3,outline=hx('ffce55'))
        for x,y in ((1,1),(23,1),(1,23),(23,23)):
            d.rectangle((x,y,x+1,y+1),fill=hx('fff4be'))
    # Rally uses a violet field and a different silhouette for each move.
    # A gold edge still marks an empowered strike with a full meter.
    def fault(I,light):
        I.part(sweep(6,17,14,14,225,350,5,.6),amethyst)
        I.part(line([(2,3),(12,14)],3),STEEL)
        I.part(poly((6,11),(12,6),(15,12),(16,18),(10,15)),light)
        I.part(line([(6,9),(11,5)],2),GOLD)
        for x,y in ((3,14),(10,12),(17,8)):
            I.part(poly((x-1,22),(x+1,y+4),(x+6,y),(x+3,22)),light)
            I.part(poly((x+1,22),(x+6,y),(x+3,22)),VIO,False)
        I.part(line([(1,22),(7,21),(14,22),(23,20)],2),nova,False)
        star(I,19,5,3,nova,False)
    def skyward(I,light):
        I.part(sweep(7,6,16,17,104,-17,6,.52),amethyst)
        I.part(sweep(6,5,13,15,100,-16,3,.7),light,False)
        for x,y in ((3,8),(8,2)):
            I.part(line([(x,y+14),(x+4,y+5)],2),GOLD)
            I.part(poly((x+1,y+7),(x+7,y),(x+6,y+8),(x+3,y+10)),light)
            I.part(line([(x+3,y+10),(x+7,y)],1),('ffffff',)*4,False)
        star(I,21,5,3.5,nova,False)
    def standard(I,light):
        # Leave the centre dark for the six-second countdown.
        for s in (-1,1):
            for i in range(3):
                x,y=13+s*(12-i),5+i*4
                I.part(poly((x,y),(13+s*3,y+3),(13+s*3,y+7),(x-s*2,y+4)),light)
        I.part(poly((7,6),(13,3),(19,6),(19,17),(13,22),(7,17)),GOLD)
        I.part(poly((8,7),(13,5),(18,7),(18,16),(13,20),(8,16)),('271745',)*4,False)
        star(I,13,4,3.5,nova,False)
    for k,paint in (('lancesweep',fault),('lanceupper',skyward),('cavalry',standard)):
        for ready in (False,True):
            name=k+'_rally'+('_ready' if ready else '')
            mk(name,'8847dc','201048',lambda I:paint(I,nova if ready else cyan))
            d=ImageDraw.Draw(O['sk_'+name])
            d.rounded_rectangle((0,0,25,25),radius=3,outline=hx('ffc64b' if ready else 'b68bff'))
            for x in (1,22):
                d.line((x,1,x+2,1),fill=hx('fff5b3' if ready else 'e3d6ff'))
    return O
def small():
    O={}
    def mk(k,n,fn,h=None): I=Ic(n,h);fn(I);O["ui_"+k]=I.im
    mk("gold",16,lambda I:(I.part(disc(8,8,6.6),GOLD),I.part(disc(8,8,4.2,1),('c8923c',)*5,False),I.part(poly((7,5.6),(9,5.6),(9,10.4),(7,10.4)),('fff2b8',)*5,False)))
    mk("shard",16,lambda I:(I.part(poly((10,1),(14,6),(10,14),(7,7)),BLUE),I.part(poly((4,5),(7,8.4),(5,14.4),(1.6,10)),BLUE)))
    mk("merit",16,lambda I:(I.part(poly((4,8),(8,10),(6,15.4),(2,14)),RED),I.part(poly((12,8),(8,10),(10,15.4),(14,14)),RED),I.part(disc(8,6.4,5.2),GOLD),I.part(poly((8,3),(9.2,5.4),(11.4,5.8),(9.6,7.4),(10,9.8),(8,8.6),(6,9.8),(6.4,7.4),(4.6,5.8),(6.8,5.4)),('fff2b8',)*5,False)))
    mk("lock",16,lambda I:(I.part(arc(8,6.6,4,180,360,1.8),STEEL),I.part(poly((3,7),(13,7),(13,14.4),(3,14.4)),GOLD),I.part(poly((7.2,9),(8.8,9),(8.8,12.4),(7.2,12.4)),(INK,)*5,False)))
    def skull(I,s=1,dx=0,dy=0):
        b=('fffaf0','e8dcc8','c4b49c','8c7c6c','5c4c44');I.part(poly(*[(dx+x*s,dy+y*s) for x,y in((2,3),(5,.6),(9,.6),(12,3),(12.4,8),(10,9.6),(10,12.6),(4,12.6),(4,9.6),(1.6,8))]),b)
        for x in(4.7,9.3): I.part(disc(dx+x*s,dy+6.4*s,1.6*s),(INK,)*5,False)
        for x in(6,8): I.part(line([(dx+x*s,dy+11*s),(dx+x*s,dy+12.8*s)],.8),(INK,)*5,False)
    mk("skull",14,lambda I:skull(I))
    mk("pointer",18,lambda I:(I.part(poly((5,3.4),(13,3.4),(17,5.5),(13,7.6),(5,7.6)),STEEL),I.part(poly((4,.8),(6.2,.8),(6.2,10.2),(4,10.2)),GOLD),I.part(poly((.8,4),(4,4),(4,7),(.8,7)),WOOD)),11)
    # quality gems, bright to dark
    for i,r in enumerate((('ffffff','d8d4e0','a8a4b4','6c687c','3c384c'),BLUE,VIO,GOLD)): mk(f"gem{i}",13,lambda I:I.part(poly((6.5,.8),(12,5),(6.5,12),(1,5)),r).part(poly((6.5,3),(8.4,5),(6.5,7.6),(4.6,5)),('ffffff',)*5,False) and 0)
    # ---- bars
    def trough(w,h,ends=True):
        I=Ic(w,h);I.part(poly((5,1),(w-5,1),(w-1,h/2),(w-5,h-1),(5,h-1),(1,h/2)),GOLD);I.part(poly((7,3),(w-7,3),(w-4,h/2),(w-7,h-3),(7,h-3),(4,h/2)),(INK,)*5,False)
        for x in range(8,w-8):
            for y in range(4,h-4): I.im.putpixel((x,y),hx('2c1420' if y<h/2 else '3a1a28'))
        return I.im
    # a phone has the hero's plate at the top as well, so there it is a shorter one
    for k,w in(("ui_boss",312),("ui_bosst",232)):
        b=Image.new("RGBA",(w,34));b.paste(trough(w-12,18),(6,12));I=Ic(w,34);c=w//2
        for s in(-1,1): I.part(poly((c+s*4,9),(c+s*20,7),(c+s*30,1),(c+s*27,11),(c+s*14,15),(c+s*4,15)),GOLD);I.part(poly((c+s*(c-10),21),(c+s*(c-4),13),(c+s*(c-1),21),(c+s*(c-4),29)),RED)
        skull(I,1.15,c-8,1);b.alpha_composite(I.im);O[k]=b
    def fill(cols):
        im=Image.new("RGBA",(8,10))
        for y in range(10):
            for x in range(8): im.putpixel((x,y),hx(cols[0] if y==0 else cols[1] if y<3 else cols[2] if y<7 or (y==7 and x%2) else cols[3]))
        return im
    O["ui_red"]=fill(('ffa890','e85854','c43444','8c2038'));O["ui_white"]=fill(('ffffff','ffecc0','f8d890','e0b060'))
    # ---- nine-slice panels
    def panel(fillc,grain,corner=True):
        n=48;im=Image.new("RGBA",(n,n));d=ImageDraw.Draw(im);d.rectangle((0,0,n-1,n-1),fill=hx(INK));d.rectangle((1,1,n-2,n-2),fill=hx(GOLD[3]));d.line((1,1,n-2,1),fill=hx(GOLD[1]));d.line((1,1,1,n-2),fill=hx(GOLD[1]));d.rectangle((2,2,n-3,n-3),fill=hx(GOLD[2]));d.rectangle((3,3,n-4,n-4),fill=hx(INK));d.rectangle((4,4,n-5,n-5),fill=hx(fillc));d.rectangle((6,6,n-7,n-7),outline=hx(grain))
        if corner:
            I=Ic(16);I.part(poly((0.5,0.5),(12,0.5),(9,4),(5,5),(4,9),(0.5,12)),GOLD);I.part(poly((7,4),(10,7),(7,10),(4,7)),RED);k=I.im
            for i in range(4): im.alpha_composite(k.rotate(-90*i),((0,0),(n-16,0),(n-16,n-16),(0,n-16))[i])
        return im
    O["ui_panel"]=panel('241c34','3a2e50');O["ui_tip"]=panel('1e172c','30263f',False)
    def button(r,top):
        n=36;I=Ic(n,24);I.part(poly((4,1),(32,1),(35,12),(32,23),(4,23),(1,12)),GOLD);I.part(poly((6,3),(30,3),(32.6,12),(30,21),(6,21),(3.4,12)),(top,r,r,r,r));return I.im
    O["ui_btn"]=button('6c2438','a04456');O["ui_btn_on"]=button('b03c4c','f08078');O["ui_btn_off"]=button('332b40','4a4058')
    def row(c,e):
        n=24;im=Image.new("RGBA",(n,n));d=ImageDraw.Draw(im);d.rectangle((0,0,n-1,n-1),fill=hx(INK));d.rectangle((1,1,n-2,n-2),fill=hx(e));d.rectangle((2,2,n-3,n-3),fill=hx(c));d.line((2,2,n-3,2),fill=hx(e));return im
    O["ui_row"]=row('32284a','564878');O["ui_row_on"]=row('5c3050','f0c860')
    k=Image.new("RGBA",(14,14));d=ImageDraw.Draw(k);d.rectangle((1,0,12,13),fill=hx(INK));d.rectangle((0,1,13,12),fill=hx(INK));d.rectangle((1,1,12,12),fill=hx('a89c90'));d.rectangle((1,1,12,9),fill=hx('f4ecdc'));d.line((2,1,11,1),fill=hx('ffffff'));O["ui_key"]=k
    # ---- divider, banner ribbon, path nodes
    I=Ic(168,11);I.part(poly((4,5.5),(76,4.4),(76,6.6)),GOLD);I.part(poly((164,5.5),(92,4.4),(92,6.6)),GOLD);I.part(poly((84,.8),(89,5.5),(84,10.2),(79,5.5)),RED)
    for s in(-1,1): I.part(disc(84+s*9.5,5.5,1.8),GOLD)
    O["ui_rule"]=I.im
    w,h=440,62;im=Image.new("RGBA",(w,h))
    for x in range(w):
        a=max(0,1-abs(x-w/2)/(w/2));a=min(1,a*1.7);
        for y in range(6,h-6):
            if a>((x*7+y*13)%16)/16*.9+.05: im.putpixel((x,y),hx('1a1228')[:3]+(225,))
        for y in(6,h-7):
            if a>.12: im.putpixel((x,y),hx(GOLD[1] if a>.5 else GOLD[2]))
        for y in(8,h-9):
            if a>.4: im.putpixel((x,y),hx(GOLD[3]))
    I=Ic(w,h)
    for y in(6.5,h-6.5): I.part(poly((w/2,y-5),(w/2+6,y),(w/2,y+5),(w/2-6,y)),RED);[I.part(poly((w/2+s*10,y),(w/2+s*16,y-3),(w/2+s*30,y),(w/2+s*16,y+3)),GOLD) for s in(-1,1)]
    im.alpha_composite(I.im);O["ui_banner"]=im
    dark=('5c5474','4a4260','3c3452','282138','1a1526')
    for nme,r in(("off",dark),("done",GOLD),("here",('ffffff','ffffff','fff2b8','f0c860','c8923c'))): mk("node_"+nme,11,lambda I:I.part(poly((5.5,.8),(10.2,5.5),(5.5,10.2),(.8,5.5)),r) and 0)
    return O
def logo():
    F=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",58,index=2);w,h=286,92;m=Image.new("L",(w,h));ImageDraw.Draw(m).text((w/2,h/2+4),"勇者协会",font=F,fill=255,anchor="mm",stroke_width=1,stroke_fill=255);M={(x,y) for x in range(w) for y in range(h) if m.getpixel((x,y))>120}
    I=Ic(w,h);I.part(poly((18,42),(250,42),(270,47),(250,52),(18,52)),STEEL);I.part(poly((14,30),(20,30),(20,64),(14,64)),GOLD);I.part(poly((2,43),(14,43),(14,51),(2,51)),WOOD);I.part(disc(3.5,47,3),RED);im=I.im;q=im.load()
    for r,c in((4,INK),(2,'5c1c2c')):
        for x,y in M:
            for a in range(-r,r+1):
                for b in range(-r,r+2):
                    if a*a+b*b<=r*r+1 and 0<=x+a<w and 0<=y+b<h: q[x+a,y+b]=hx(c)
    y0=min(y for _,y in M);y1=max(y for _,y in M)
    for x,y in M:
        t=(y-y0)/(y1-y0);tl=(x,y-1) not in M or (x-1,y) not in M;br=(x,y+1) not in M;d=((x+y)%2)*.05;q[x,y]=hx('ffffff' if tl and t<.75 else '8a5424' if br else 'fff0b0' if t+d<.3 else 'f4cc64' if t+d<.55 else 'd89c40' if t+d<.8 else 'b06c30')
    return im
def touch():
    """the buttons under the thumbs: round gold rims over dark iron, and on each a thing instead of a word"""
    O={}
    def plate(n,c0,c1,rim=GOLD):
        I=Ic(n);c=n/2;I.part(disc(c,c,c-1),rim);I.part(disc(c,c,c-3.2),IRON,False);I.part(disc(c,c,c-4.6),(INK,)*5,False);b=backdrop(n,c0,c1);q=b.load();w=I.im.load()
        for x in range(n):
            for y in range(n):
                if math.hypot(x+.5-c,y+.5-c)<c-5.4: w[x,y]=q[x,y]
        return I.im
    def mk(k,n,c0,c1,fn,s=1.,rim=GOLD): a=Ic(round(24*s),k=s);fn(a);b=plate(n,c0,c1,rim);b.alpha_composite(a.im,((n-a.n)//2,(n-a.n)//2));O["tc_"+k]=b
    sword=lambda I:(I.part(poly((20.4,.8),(23.2,3.6),(23,5.4),(10.4,17.4),(6.6,13.6),(18.6,1)),STEEL),I.part(line([(19.6,4.4),(9.6,14.4)],1),('6cb4f4',)*5,False),I.part(poly((3.4,11),(5.6,8.8),(15.2,18.4),(13,20.6)),GOLD),I.part(line([(7.4,16.6),(3,21)],3),WOOD),I.part(disc(2.7,21.3,2.2),RED))
    mk("attack",50,'a83c44','3c1024',sword,1.25)
    boot=lambda I:(I.part(poly((8,3),(16,3),(16,12),(22,15.4),(22.6,19.6),(8,19.6)),WOOD),I.part(poly((7,2),(17,2),(17,5.6),(7,5.6)),GOLD),I.part(poly((7.4,18.6),(23,18.6),(23,21.4),(7.4,21.4)),IRON),I.part(poly((9.6,8),(1,5),(3,9),(.8,10.4),(4,12.4),(3.4,14.6),(10,14)),('ffffff','f0f4fa','c4d4e6','8ca4c0','4c6080')))
    mk("jump",40,'4c7c54','14281c',boot,1.05)
    mk("dash",40,'34689c','101c3c',lambda I:(I.part(line([(1,7),(8,7)],1.8),BLUE,False),I.part(line([(0,12),(7,12)],1.8),BLUE,False),I.part(line([(1,17),(8,17)],1.8),BLUE,False),I.part(poly((6.6,3),(10.4,3),(16.4,12),(10.4,21),(6.6,21),(11.6,12)),BLUE),I.part(poly((13.6,3),(17.4,3),(23.4,12),(17.4,21),(13.6,21),(18.6,12)),STEEL)),1.05)
    SKIN=('fff0dc','f4d0ac','dca47c','a86c50','683c34');AM=('c07c34','4a2410')
    mk("hand",40,*AM,lambda I:(I.part(poly((7,10),(7,3.4),(9.6,3.4),(10,9),(10.4,1.6),(13,1.6),(13.2,9),(13.8,2.4),(16.4,2.4),(16.4,9.6),(17.2,5),(19.6,5),(19.6,14),(17.6,18.6),(8.6,18.6),(2.4,12.4),(4,10.4)),SKIN),I.part(poly((7.4,18),(18.6,18),(19.4,23),(6.6,23)),BLUE)),1.05)
    mk("door",40,*AM,lambda I:(I.part(poly((4,23),(4,8),(8,2.4),(16,2.4),(20,8),(20,23)),STEEL),I.part(poly((7,23),(7,9.4),(9.6,5.6),(14.4,5.6),(17,9.4),(17,23)),WOOD),I.part(line([(12,7),(12,22)],.9),('301a16',)*5,False),I.part(disc(14.8,15,1.3),GOLD,False)),1.05)
    mk("talk",40,*AM,lambda I:(I.part(poly((4,3),(20,3),(22.6,5.6),(22.6,14),(20,16.6),(12.6,16.6),(6.6,22.4),(7.4,16.6),(4,16.6),(1.4,14),(1.4,5.6)),('ffffff','fffaf0','ece0cc','c4b49c','6c5c50')),[I.part(disc(x,10,1.5),(INK,)*5,False) for x in(7,12,17)]),1.05)
    mk("warp",40,'3c78b0','10203c',lambda I:(I.part(disc(12,18.4,10.4,0,3.6),STEEL),I.part(disc(12,18,6.6,0,1.9),BLUE,False),I.part(poly((12,.8),(16.6,6.4),(12,14.6),(7.4,6.4)),BLUE)),1.05)
    mk("break",34,'7c4ca0','20103c',lambda I:(I.part(poly((9,6),(15,9),(16,17),(10,23),(3,18),(3,10)),BLUE),I.part(poly((9.6,6),(8,12),(11,15),(8.6,22),(10,22),(12.6,15),(9.8,12)),(INK,)*5,False),I.part(line([(23,17),(15.4,6)],2.2),WOOD),I.part(poly((8.6,4.6),(16.6,.6),(20,6.4),(12,10)),STEEL)),.95)
    # an open rim for what changes: the skills, the thing in the belt, the partner
    for k,n,r in(("rim",38,GOLD),("rim2",32,('d4e0ea','94a8bc','68788c','3c4858','20283a'))):
        I=Ic(n);I.part(disc(n/2,n/2,n/2-1),r);I.part(disc(n/2,n/2,n/2-3.2),IRON,False);I.part(disc(n/2,n/2,n/2-4.4),(INK,)*5,False);w=I.im.load()
        for x in range(n):
            for y in range(n):
                if math.hypot(x+.5-n/2,y+.5-n/2)<n/2-5.4: w[x,y]=(0,0,0,0)
        O["tc_"+k]=I.im
    a=Ic(14);a.part(poly((1,5),(5,1),(5,3.6),(12,3.6),(12,6.2),(1,6.2)),STEEL);a.part(poly((13,9),(9,13),(9,10.4),(2,10.4),(2,7.8),(13,7.8)),GOLD);O["tc_turn"]=a.im
    # the stick: a compass plate with four notches, and a knob to push about
    n=76;I=Ic(n);c=n/2;I.part(disc(c,c,c-1,3.4),GOLD);I.part(disc(c,c,c-4.4,1.6),IRON,False);w=I.im.load();b=backdrop(n,'3c3452','141020').load()
    for x in range(n):
        for y in range(n):
            if math.hypot(x+.5-c,y+.5-c)<c-6: w[x,y]=b[x,y][:3]+(150,)
    for u,v in((0,-1),(1,0),(0,1),(-1,0)): I.part(poly((c+u*29,c+v*29),(c+u*23-v*5,c+v*23+u*5),(c+u*23+v*5,c+v*23-u*5)),GOLD)
    O["tc_stick"]=I.im
    n=34;I=Ic(n);I.part(disc(17,17,16),GOLD);I.part(disc(17,17,13.4),IRON);I.part(poly((17,8),(24,17),(17,26),(10,17)),GOLD);I.part(poly((17,11.6),(21.2,17),(17,22.4),(12.8,17)),BLUE,False);O["tc_knob"]=I.im
    # the two in the corner
    def corner(k,fn):
        n=28;I=Ic(n);I.part(poly((3,1),(25,1),(27,3),(27,25),(25,27),(3,27),(1,25),(1,3)),GOLD);I.part(poly((3.4,3),(24.6,3),(25,24.6),(24.6,25),(3,25)),('3c3452','342c4a','2c2440','241c34','1a1428'),False);fn(I);O["tc_"+k]=I.im
    CR=('ffffff','fff6dc','f0dcac','c49c64','74502c')
    corner("pause",lambda I:[I.part(poly((x,7.6),(x+4,7.6),(x+4,20.4),(x,20.4)),CR) for x in(8,16)])
    L=lambda x,y,u,v:poly((x,y),(x+5.4*u,y),(x+5.4*u,y+2.4*v),(x+2.4*u,y+2.4*v),(x+2.4*u,y+5.4*v),(x,y+5.4*v))
    corner("full",lambda I:[I.part(L(14+u*8,14+v*8,-u,-v),CR) for u in(-1,1) for v in(-1,1)])
    corner("close",lambda I:[I.part(poly((14-u*7.6,8.6),(14-u*5.4,6.4),(14+u*7.6,19.4),(14+u*5.4,21.6)),CR) for u in(-1,1)])
    corner("unfull",lambda I:[I.part(L(14+u*2,14+v*2,u,v),CR) for u in(-1,1) for v in(-1,1)])
    return O
def everything(here):
    O=plate();O.update(skills());O.update(small());O.update(touch());O["ui_logo"]=logo();return O
