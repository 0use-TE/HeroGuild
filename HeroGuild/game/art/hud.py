"""The interface, painted at twice the density of the world (640x360): iron, gold and parchment."""
import math,json
from PIL import Image,ImageDraw,ImageFont
hx=lambda s:tuple(int(s.lstrip('#')[i:i+2],16) for i in(0,2,4))+(255,)
INK='0e0a14';GOLD=('fff2b8','f0c860','c8923c','7a4c24','3e2414');IRON=('8c86a4','5c5474','3c3452','282138','1a1526')
STEEL=('ffffff','d4e0ea','94a8bc','56687e','2e3a4c');WOOD=('c8925c','9c643c','74462c','4c2c20','301a16');BLUE=('ffffff','c4e8ff','6cb4f4','3070c0','183c78');RED=('ffc8b8','f07060','c83c44','8a2438','4c1428');GREEN=('e8ffc0','a4d85c','5c9c44','34683c','1c3c2c');FIRE=('fff8c8','ffd060','f08c38','b84428','601c1c');VIO=('f4e0ff','c89cf4','8c5cd0','54348c','2c1c50')
class Ic:
    """icon painter: parts are drawn big, snapped to pixels, then lit from the upper left"""
    def __init__(s,n,h=None,k=1): s.n=n;s.h=h or n;s.k=k;s.im=Image.new("RGBA",(n,s.h));s.all=set()
    def part(s,fn,ramp,out=True,flat=False):
        z=8;m=Image.new("L",(s.n*z,s.h*z));fn(ImageDraw.Draw(m),z*s.k);m=m.resize((s.n,s.h),Image.BOX);M={(x,y) for x in range(s.n) for y in range(s.h) if m.getpixel((x,y))>118};q=s.im.load()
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
def skills():
    N=26;O={}
    def mk(k,c0,c1,fn): I=Ic(N);fn(I);b=backdrop(N,c0,c1);b.alpha_composite(I.im);O["sk_"+k]=b
    def f(I):
        for y,a,b in((9,2,9),(14,1,8),(19,3,9)): I.part(line([(a,y),(b,y)],1.2),BLUE,False)
        I.part(moon(12,13,11,-5,9.5),BLUE)
    mk("crescent",'2c60a8','0e1838',f)
    def f(I):
        I.part(poly((4,4),(20,4),(20,13),(12,23),(4,13)),GOLD);I.part(poly((6.5,6.5),(17.5,6.5),(17.5,12.5),(12,19.5),(6.5,12.5)),BLUE);I.part(poly((11,7),(13,7),(13,18),(11,18)),STEEL,False)
        I.part(poly((20,0),(21.4,4.2),(26,6),(21.4,7.6),(20,12),(18.6,7.6),(14,6),(18.6,4.2)),STEEL)
    mk("counter",'54709c','121a30',f)
    def f(I):
        for y,x in((6,9),(13,3),(20,8)): I.part(line([(x-8,y),(x+3,y)],1.3),BLUE,False);I.part(poly((x+2,y-2),(x+11,y-1.6),(x+16,y),(x+11,y+1.6),(x+2,y+2)),STEEL);I.part(poly((x+1,y-3.4),(x+3,y-3.4),(x+3,y+3.4),(x+1,y+3.4)),GOLD,False)
    mk("thrusts",'2c60a8','0e1838',f)
    def f(I): I.part(moon(9,13,13,-6,11.5),BLUE);I.part(poly((1,24),(3,22),(20,7),(25,1),(20,9),(4,25)),STEEL)
    mk("break",'a04a34','240e14',f)
    def f(I): I.part(poly((1,23),(17,8),(25,2),(18,11)),VIO);I.part(poly((2,4),(9,8),(24,23),(14,16)),BLUE);I.part(disc(13,13,3),('ffffff',)*5,False)
    mk("flash",'5c34a0','140c2c',f)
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
    def f(I): I.part(disc(14,13,10.5,2.6),BLUE);I.part(disc(14,13,5.4,1.2),VIO,False);arrow(I,1,13,26,13,1.8,6,BLUE,False)
    mk("moon",'3454a4','0c1030',f)
    def f(I):
        for x,y in((6,10),(13,18),(20,12)): arrow(I,x-3,y-10,x,y+3,1.4,5)
        for x in(3,9,17,23): I.part(line([(x,24),(x+1,21)],1),GREEN,False)
        I.part(line([(1,24.6),(25,24.6)],1.2),GREEN,False)
    mk("rain",'4c7c94','0e1c2c',f);return O
def items(tags):
    O={};N=24
    for t,v in tags.items():
        c=v["color"];R=('ffffff',c[0],c[1],c[2],c[2])
        def mk(k,fn): I=Ic(N);fn(I);O[f"it_{k}_{t}"]=I.im
        mk("sword",lambda I:(I.part(poly((22,2),(22,6),(10,18),(6,14),(18,2)),R),I.part(line([(20.5,3.5),(9,15)],.9),('ffffff',)*5,False),I.part(line([(4,11),(13,20)],3),GOLD),I.part(line([(7,17),(3,21)],2.6),WOOD),I.part(disc(3,21,1.8),GOLD)))
        mk("ring",lambda I:(I.part(disc(12,15,7.6,2.8),GOLD),I.part(poly((12,1),(17,5),(15,10),(9,10),(7,5)),R)))
        mk("amulet",lambda I:(I.part(arc(12,5,8,10,170,1.6),GOLD),I.part(disc(12,15.5,6.8),GOLD),I.part(poly((12,10),(16.4,15),(12,21),(7.6,15)),R)))
        mk("boot",lambda I:(I.part(poly((6,2),(14,2),(14,12),(21,15),(22,20),(5,20),(6,12)),R),I.part(poly((5,2),(15,2),(15,6),(5,6)),GOLD),I.part(poly((4,20),(22,20),(22,22.4),(4,22.4)),WOOD)))
        mk("shield",lambda I:(I.part(poly((3,3),(12,1.5),(21,3),(21,12),(12,22.5),(3,12)),GOLD),I.part(poly((5.6,5.4),(12,4.4),(18.4,5.4),(18.4,11.4),(12,18.8),(5.6,11.4)),R),I.part(line([(12,5),(12,18)],1.6),GOLD,False),I.part(line([(6,9.5),(18,9.5)],1.6),GOLD,False)))
        mk("book",lambda I:(I.part(poly((3,3),(18,2),(20,19),(5,21)),R),I.part(poly((5,19),(20,17.4),(20.6,20.4),(6,22.4)),('ffffff','f4ecd8','dccfb4','b8a888','8a7a60')),I.part(poly((11,6),(14.4,10.6),(11.6,15.4),(8,11)),GOLD)))
        mk("feather",lambda I:(I.part(poly((21,1),(22,8),(15,17),(8,19),(6,17),(8,9),(15,3)),R),I.part(line([(19,4),(3,22)],1.2),WOOD,False)))
        mk("staff",lambda I:(I.part(line([(4,22),(14,10)],2.6),WOOD),I.part(disc(16,7.4,5.8),R),I.part(arc(16,7.4,6.8,60,220,1.6),GOLD)))
        def both(k,fn): mk(k,fn);I=Ic(12,k=.5);fn(I);O[f"ic_{k}_{t}"]=I.im            # the small one for the world comes from the same drawing
        both("cup",lambda I:(I.part(poly((4,3),(20,3),(18,11),(14,14),(10,14),(6,11)),GOLD),I.part(poly((10.6,13),(13.4,13),(13.4,19),(10.6,19)),GOLD),I.part(poly((6,19),(18,19),(19,22),(5,22)),GOLD),I.part(poly((8.5,6),(15.5,6),(14.4,10),(9.6,10)),R)))
        both("coin",lambda I:(I.part(disc(12,12,9.6),GOLD),I.part(disc(12,12,6),R),I.part(poly((10.8,8),(13.2,8),(13.2,16),(10.8,16)),GOLD)))
        both("fang",lambda I:(I.part(arc(12,4,8,5,175,1.8),WOOD),I.part(poly((8,9),(16,9),(15.4,16),(11,23),(9,17)),R)))
        both("mask",lambda I:(I.part(poly((2,6),(12,3),(22,6),(21,14),(16,20),(12,17),(8,20),(3,14)),R),I.part(poly((5.6,9),(10,11),(9,13.6),(6,12.4)),('0e0a14',)*5,False),I.part(poly((18.4,9),(14,11),(15,13.6),(18,12.4)),('0e0a14',)*5,False)))
        both("hammer",lambda I:(I.part(line([(4,22),(14,10)],2.8),WOOD),I.part(poly((8,3),(12,1),(22,11),(19,16),(15,14)),R)))
        both("glove",lambda I:(I.part(poly((5,15),(17,15),(18,22.4),(4,22.4)),GOLD),I.part(poly((5,6),(8,3),(17,3),(19,7),(21,10),(19,13),(17,15),(5,15)),R),I.part(line([(9,4),(9,9)],1),GOLD,False),I.part(line([(13,4),(13,9)],1),GOLD,False)))
        both("clock",lambda I:(I.part(poly((10,1),(14,1),(14,5),(10,5)),GOLD),I.part(disc(12,13.6,9),GOLD),I.part(disc(12,13.6,6.4),R),I.part(line([(12,14),(12,9.6)],1.4),('0e0a14',)*5,False),I.part(line([(12,14),(15.4,15)],1.4),('0e0a14',)*5,False)))
    return O
def tools():
    """what hangs on his belt: a big one for the panel (tb_), a small one for the world (tl_)"""
    O={}
    def mk(k,fn): I=Ic(24);fn(I);O["tb_"+k]=I.im;I=Ic(12,k=.5);fn(I);O["tl_"+k]=I.im
    mk("flask",lambda I:(I.part(poly((10,1),(14,1),(14,6),(10,6)),WOOD),I.part(poly((8,6),(16,6),(21,12),(20,20),(15,23),(9,23),(4,20),(3,12)),RED),I.part(poly((4,13),(20,13),(20,16),(4,16)),GOLD)))
    mk("bomb",lambda I:(I.part(disc(11,14,8.6),IRON),I.part(poly((13,3),(18,6),(16,9),(11,6)),STEEL),I.part(line([(16,5),(20,2)],1.8),WOOD),I.part(disc(21,2.4,2.4),FIRE,False)))
    axe=lambda I:(I.part(line([(5,22),(16,6)],2.8),WOOD),I.part(poly((11,2),(20,3),(23,12),(18,13),(15,9),(10,8)),STEEL))
    mk("axe",axe);O["tl_axe2"]=O["tl_axe"].transpose(Image.ROTATE_90)
    mk("scroll",lambda I:(I.part(poly((5,4),(19,4),(19,20),(5,20)),('fffaf0','f4e4c0','dcc090','a88858','5c4028')),I.part(poly((3,2),(21,2),(21,6),(3,6)),GOLD),I.part(poly((3,18),(21,18),(21,22),(3,22)),GOLD),I.part(poly((12,7),(15.6,12),(14,17),(10,17),(8.4,12)),FIRE,False)))
    mk("frost",lambda I:(I.part(poly((10,1),(14,1),(14,6),(10,6)),WOOD),I.part(poly((9,6),(15,6),(21,20),(19,23),(5,23),(3,20)),BLUE),I.part(line([(12,11),(12,21)],1.2),('ffffff',)*5,False),I.part(line([(8,16),(16,16)],1.2),('ffffff',)*5,False)))
    mk("drum",lambda I:(I.part(poly((3,8),(21,8),(19,21),(5,21)),RED),I.part(disc(12,8,9.4,0,3.6),('fffaf0','f4e4c0','dcc090','a88858','5c4028')),I.part(line([(5,19.6),(19,19.6)],2),GOLD),I.part(line([(15,8),(22,1)],1.8),WOOD)))
    mk("clock",lambda I:(I.part(poly((6,4),(18,4),(13,12),(18,20),(6,20),(11,12)),BLUE),I.part(poly((8.4,17),(12,14),(15.6,17),(16,19.6),(8,19.6)),FIRE,False),I.part(poly((4,1.4),(20,1.4),(20,4.8),(4,4.8)),GOLD),I.part(poly((4,19.4),(20,19.4),(20,22.8),(4,22.8)),GOLD)))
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
    # ---- portrait sockets
    def socket(n,horn):
        I=Ic(n+16,n+16);o=8;c=o+n/2;k=n*.27;oc=lambda q:poly((o+k,o+q),(o+n-k,o+q),(o+n-q,o+k),(o+n-q,o+n-k),(o+n-k,o+n-q),(o+k,o+n-q),(o+q,o+n-k),(o+q,o+k))
        if horn:
            for s in(-1,1): I.part(poly((c+s*8,o+3),(c+s*(n/2-1),o-1),(c+s*(n/2+4),o-7.4),(c+s*(n/2+6),o+2),(c+s*(n/2),o+11)),GOLD)
            for s in(-1,1): I.part(poly((c+s*(n/2-7),o+n-4),(c+s*(n/2+5),o+n+5),(c+s*(n/2-1),o+n-12)),GOLD)
            I.part(poly((c-7,o+3),(c-4,o-5),(c,o-1.6),(c+4,o-5),(c+7,o+3)),GOLD)
        I.part(oc(0),GOLD);I.part(oc(2.2),IRON);I.part(oc(4),(INK,)*5,False)
        im=I.im;q=im.load()
        for x in range(im.width):                                                          # cut the window through
            for y in range(im.height):
                if q[x,y]==hx(INK) and abs(x-c+.5)<n/2-3.5 and abs(y-c+.5)<n/2-3.5: q[x,y]=(0,0,0,0)
        return im
    O["ui_socket"]=socket(46,True);O["ui_socket2"]=socket(28,False)
    # ---- skill slot 34, window 26
    I=Ic(34);I.part(poly((3,1),(31,1),(33,3),(33,31),(31,33),(3,33),(1,31),(1,3)),GOLD);I.part(poly((3,3),(31,3),(31,31),(3,31)),IRON,False)
    for x,y in((4,4),(30,4),(4,30),(30,30)): I.part(poly((x-3,y),(x,y-3),(x+3,y),(x,y+3)),GOLD)
    im=I.im
    for x in range(4,30):
        for y in range(4,30):
            if not ((x<6 or x>27) and (y<6 or y>27)): im.putpixel((x,y),(0,0,0,0))
    O["ui_slot"]=im
    # ---- bars
    def trough(w,h,ends=True):
        I=Ic(w,h);I.part(poly((5,1),(w-5,1),(w-1,h/2),(w-5,h-1),(5,h-1),(1,h/2)),GOLD);I.part(poly((7,3),(w-7,3),(w-4,h/2),(w-7,h-3),(7,h-3),(4,h/2)),(INK,)*5,False)
        for x in range(8,w-8):
            for y in range(4,h-4): I.im.putpixel((x,y),hx('2c1420' if y<h/2 else '3a1a28'))
        return I.im
    O["ui_hp"]=trough(136,18)
    b=Image.new("RGBA",(312,34));b.paste(trough(300,18),(6,12));I=Ic(312,34);c=156
    for s in(-1,1): I.part(poly((c+s*4,9),(c+s*20,7),(c+s*30,1),(c+s*27,11),(c+s*14,15),(c+s*4,15)),GOLD);I.part(poly((c+s*146,21),(c+s*152,13),(c+s*155,21),(c+s*152,29)),RED)
    skull(I,1.15,c-8,1);b.alpha_composite(I.im);O["ui_boss"]=b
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
    # ---- divider, banner ribbon, dash pips, path nodes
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
    mk("dash",14,lambda I:I.part(poly((4,1),(13,1),(10,6),(1,6)),BLUE) and 0,7);mk("dash_off",14,lambda I:I.part(poly((4,1),(13,1),(10,6),(1,6)),IRON) and 0,7)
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
    corner("unfull",lambda I:[I.part(L(14+u*2,14+v*2,u,v),CR) for u in(-1,1) for v in(-1,1)])
    return O
def everything(here):
    O={};O.update(skills());O.update(items(json.load(open(here+"/../data/items.json",encoding="utf8"))["tags"]));O.update(small());O.update(tools());O.update(touch());O["ui_logo"]=logo();return O
