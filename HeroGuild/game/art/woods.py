"""The Misty Forest, chapter two: a path in the morning fog, a lumber camp nobody came back to, and the roots of the old trees where it never gets light; then the wolves' ledge under the moon and the bear's own hollow.
Built like plains.py: rooms of pieces, backdrops of plain shapes without a black line. Trees go up out of the picture, so the layers behind are 40 pixels taller than the screen and hang from the top."""
import json,os
import numpy as np
from PIL import Image
import things
from film import Flat,bands,cloud,hx
from keep import out,tone,loop
from plains import cart,sack,fence,house,feet,disc
from ruins import logs,crate,skull,wagon,torch
UP=40
AIR=dict(grove=(.94,1.0,.95),lumber=(1.02,.97,.88),root=(.66,.86,.94),moon=(.72,.80,1.06))
WARM=(1.22,1.02,.76)
# ================================================================ far away
def sky(t):
    if t=="grove": c=bands(320,180,"7fa6a4 92b6ac a6c4b2 bcd0b8 d0dcc0 e2e6cc",150,(210,70,.5,200),5,5);disc(c,210,70,((22,"dfe6cc"),(15,"f2f2dc")))
    elif t=="lumber": c=bands(320,180,"94998c a8a894 bcb69a d0c4a2 e0d2ae ecdfbe",150,(96,84,.5,200),7,5);disc(c,96,84,((24,"ecdcb4"),(17,"f8eed0")))
    elif t=="moon":
        c=bands(320,180,"121a3c 1a264e 243462 324676 445c8a 5c769c",150,(222,56,.45,200),9,5);disc(c,222,56,((36,"6c86aa"),(29,"c4d4d8"),(26,"eef2e0")))
        Y,X=np.mgrid[0:180,0:320]
        for x,y,r in((214,50,5),(228,62,7),(219,68,3),(233,47,3)): c[np.hypot(X-x,Y-y)<r]=hx("d4dcd0")
        for x,y in((30,22),(66,40),(104,16),(140,52),(168,28),(280,18),(302,60),(52,74),(12,58)): c[y,x]=hx("e8eef0")
        cloud(c,120,92,150,("2c3c68","3c5078","546c90"),4);cloud(c,290,104,110,("2c3c68","3c5078","546c90"),9)
    else: c=bands(320,180,"0e2430 123040 173e4c 1e4e58 2a6064 3a7470",150,(160,120,.5,190),3,5)
    return out(c)
def trunk(p,x,w,t,mat='pine',b=180,limbs=2):
    """a tree that goes up out of the picture"""
    q=p.q;H=p.h;k=p.poly([(x-w*.9,b),(x-w*.55,b-14),(x-w*.5,0),(x+w*.5,0),(x+w*.6,b-14),(x+w*1.1,b)]);p.put(k,mat,t);p.add(k&(p.X<x-w*.2),.9);p.add(k&(p.X>x+w*.25),-.9)
    for i in range(int(limbs)):
        y=int(q.integers(H//6,H//2+20));s=1 if (i+int(x))%2 else -1;l=w*q.uniform(1.6,3);p.put(p.line([(x+s*w*.4,y),(x+s*l,y-l*.55)],max(1,int(w*.25))),mat,t-.4)
def canopy(p,y,t,mat='pine',r=22,step=26):
    for x in range(-10,p.w+20,step): p.bush(x+int(p.q.integers(-6,7)),y+int(p.q.integers(-8,9)),r+int(p.q.integers(-4,6)),int(r*.6),mat,t,False)
def fern(p,x,b,s,mat='pine',t=3):
    for a in(-1.15,-.75,-.35,.05,.45,.85,1.2): X=x+np.sin(a)*s*1.2;Y=b-np.cos(a)*s;p.put(p.line([(x,b),((x+X)/2+np.sin(a)*2,(b+Y)/2-2),(X,Y+abs(a)*s*.25)],1 if s<10 else 2),mat,t+(.8 if a<0 else -.4))
FAR=dict(grove=("a0bcae","b0c8b6","bcd0bc"),lumber=("c0b698","ccc2a4","d6ccae"),root=("1c4450","235058","2c5e60"),moon=("2a3c64","33486e","3e567a"))
MID=dict(grove=("769a8a","86a892","98b69a","a8c2a0"),lumber=("968e72","a69c7c","b6ac88","c4ba94"),root=("16363e","1c444a","245454","2f6660"),moon=("1f2e52","283a60","32486c","3e587a"))
NEAR=dict(grove=("4c7064","5c806c","6e9074","82a07c"),lumber=("6c664e","7c7458","8c8462","9c946e"),root=("0e262e","133238","1a4044","225250"),moon=("16213e","1d2c4c","26395a","304868"))
def far(t):
    p=Flat(420,180+UP,6);q=p.q
    if t=="moon":                                                            # from the ledge one looks out over the tops of the trees
        for x in range(0,420,13): p.fir(x+int(q.integers(-4,5)),182+UP,int(q.integers(48,84)),'pine',2.6)
        for x in range(4,420,17): p.fir(x+int(q.integers(-4,5)),192+UP,int(q.integers(40,64)),'pine',1.6)
    else:
        for x in range(8,420,27): trunk(p,x+int(q.integers(-7,8)),int(q.integers(4,8)),2.8,b=150+UP,limbs=2)
        p.put(p.Y>142+UP+4*np.sin(p.X/21.),'pine',2.4);canopy(p,16,3.2,r=20)
    return loop(tone(p.bake(),FAR[t]))
def mid(t):
    p=Flat(520,180+UP,12);q=p.q
    if t=="moon":
        for x in range(0,520,31): p.fir(x+int(q.integers(-8,9)),190+UP,int(q.integers(60,108)),'pine',2.4)
    else:
        for x in range(16,520,58):
            x+=int(q.integers(-14,15))
            if t=="lumber" and (x//58)%3==1: h=int(q.integers(8,14));p.put(p.poly([(x-9,154+UP),(x-6,150+UP-h),(x+6,149+UP-h),(x+9,154+UP)]),'pine',2.6);p.put(p.ell(x,150+UP-h,6,2),'pine',4.6)
            else: trunk(p,x,int(q.integers(8,13)),2.6,b=156+UP,limbs=3)
        p.put(p.Y>146+UP+4*np.sin(p.X/27.)+2*np.sin(p.X/9.),'pine',2.6);canopy(p,12,3,r=26,step=31)
        for x in range(0,520,23): p.bush(x+int(q.integers(-6,7)),150+UP,int(q.integers(7,14)),int(q.integers(5,9)),'pine',2.6,False)
        if t=="root":
            for x in(70,190,330,452): y=138+UP;p.put(p.box(x-1,y,3,12),'pine',5);p.put(p.ell(x,y,8,5)&(p.Y<=y),'pine',7)
    return loop(tone(p.bake(),MID[t]))
def near(t):
    p=Flat(640,180+UP,21);q=p.q
    if t=="moon":
        for x,h in((40,96),(74,66),(250,120),(292,74),(470,104),(560,82)): p.fir(x,186+UP,h,'pine',2.2)
    else:
        for x,w in((44,17),(196,13),(330,20),(508,15)): trunk(p,x,w,2.4,b=178+UP,limbs=3)
        canopy(p,2,2.8,r=32,step=44)
    for x in range(0,640,34): fern(p,x+int(q.integers(0,20)),181+UP,int(q.integers(11,20)),'pine',2.6)
    for x in range(10,640,52): p.bush(x+int(q.integers(0,20)),178+UP,int(q.integers(12,22)),int(q.integers(6,11)),'pine',2,False)
    return loop(tone(p.bake(),NEAR[t]))
def mist(t):
    """a bank of fog, twice as long as the screen and joining up with itself: flat slabs with round ends, three thicknesses"""
    W,H=640,52;a=np.zeros((H,W));Y,X=np.mgrid[0:H,0:W];q=np.random.default_rng(len(t)+5)
    for i in range(30):
        y=int(H*.5+q.normal(0,9));w=q.integers(40,120);h=q.integers(3,8);x=q.integers(0,W);d=np.abs((X-x+W/2)%W-W/2);k=(np.clip(d-w/2,0,None)/h)**2+((Y-y)/h)**2<1;a[k]=np.minimum(3,a[k]+1)
    c=np.array(hx(dict(grove="e6eedd",lumber="f2e8cc",root="7cc0b8",moon="9cb4d0")[t]));o=np.zeros((H,W,4),np.uint8);o[...,:3]=c;o[...,3]=np.array([0,34,62,88])[a.astype(int)];return Image.fromarray(o,"RGBA")
# ================================================================ things
def tree(p,x,b,w,seed=0,knot=True,mat='dark',t=3):
    """one of the big ones, near enough to touch: bark in long plates, roots that hold the ground"""
    q=np.random.default_rng(seed+7);k=p.poly([(x-w*.5,-80),(x-w*.52,b-w*.9),(x-w*.8,b-w*.25),(x-w*1.35,b),(x+w*1.35,b),(x+w*.8,b-w*.25),(x+w*.52,b-w*.9),(x+w*.5,-80)]);p.edge(k);p.put(k,mat,t);p.add(k&(p.X<x-w*.25),.9);p.add(k&(p.X>x+w*.22),-1)
    for i in range(int(w*1.6)): a=x+q.uniform(-.5,.5)*w;y=q.uniform(0,b-6);l=q.uniform(8,22);p.add(p.line([(a,y),(a+q.uniform(-1,1),y+l)],1)&k,-1.1);p.add(p.line([(a+1,y+1),(a+1,y+l-2)],1)&k,.5)
    if knot: y=b-w*1.9;p.put(p.ell(x+w*.05,y,w*.17,w*.24),mat,.5);p.put(p.ell(x+w*.05,y,w*.25,w*.33)&~p.ell(x+w*.05,y,w*.17,w*.24),mat,t+1)
    for a in range(int(x-w),int(x+w),3):
        if q.random()<.6: p.r(a,b-int(q.integers(1,4)),2,4,'green',3+q.uniform(-.4,.8))
def moss(p,k,x0,x1,y,d=3):
    for a in range(int(x0),int(x1)):
        if p.q.random()<.8: h=1+int(p.q.integers(0,d));p.put(p.box(a,y,1,h)&k,'green',3.4+p.q.uniform(-.4,1))
def cap(p,x,b,h,r,mat='red',lit=False):
    """a mushroom"""
    p.r(x-max(1,r//5),b-h,max(2,r//2.5),h,'plast',4.6,True);k=p.ell(x,b-h,r,r*.72)&(p.Y<=b-h);p.edge(k);p.put(k,mat,3.8);p.add(k&(p.Y<b-h-r*.38),1);p.add(k&(p.Y>b-h-2),-1.2)
    if r>4: [p.put(p.ell(x+a*r,b-h-r*c,max(1,r*.13),max(1,r*.1))&k,'plast',7) for a,c in((-.5,.28),(.05,.5),(.5,.24))]
def stump(p,x,b,w=16,h=12,axe=False):
    k=p.poly([(x-w*.75,b),(x-w*.5,b-h),(x+w*.5,b-h),(x+w*.8,b)]);p.edge(k);p.put(k,'dark',3.4);p.add(k&(p.X<x-w*.2),.8);p.add(k&(p.X>x+w*.25),-1);e=p.ell(x,b-h,w*.5,2.6);p.edge(e);p.put(e,'wood',5.6);p.put(p.ell(x,b-h,w*.3,1.4)&~p.ell(x,b-h,w*.18,.8),'wood',4)
    if axe: p.put(p.line([(x+2,b-h-1),(x+13,b-h-15)],2),'wood',4.4,True);k=p.poly([(x-4,b-h-6),(x+2,b-h-8),(x+4,b-h),(x-3,b-h+1)]);p.edge(k);p.put(k,'steel',5);p.add(k&(p.X<x-1),1.4)
def lying(p,x,b,l,r=7,mat='dark'):
    """a felled trunk, its rings towards us"""
    k=p.box(x,b-2*r,l,2*r)|p.ell(x+l,b-r,r*.6,r);p.edge(k);p.put(k,mat,3.4);p.add(k&(p.Y<b-1.5*r),1);p.add(k&(p.Y>b-.6*r),-1.1);[p.add(p.box(x+int(p.q.integers(3,max(4,l-12))),b-2*r+int(p.q.integers(3,2*r-2)),int(p.q.integers(5,12)),1)&k,-.9) for _ in range(l//9)]
    e=p.ell(x,b-r,r*.62,r);p.edge(e);p.put(e,'wood',5.4);p.put(p.ell(x,b-r,r*.4,r*.64)&~p.ell(x,b-r,r*.26,r*.42),'wood',4);p.put(p.ell(x,b-r,1,1.2),'wood',3.6)
def stackd(p,x,b,n,r=6):
    for i in range(n):
        for j in range(n-i): lying_end(p,x+j*r*2+i*r,b-r-i*r*1.72,r)
def lying_end(p,x,y,r): e=p.ell(x,y,r,r);p.edge(e);p.put(e,'dark',3);e=p.ell(x,y,r-1.4,r-1.4);p.put(e,'wood',5.2);p.add(e&(p.X+p.Y>x+y+r*.5),-.8);p.put(p.ell(x,y,r*.5,r*.5)&~p.ell(x,y,r*.28,r*.28),'wood',4)
def root(p,x0,y0,x1,y1,h,w=9,mat='dark',t=3.2):
    """one root in a long arch"""
    P=[(x0+(x1-x0)*u,y0+(y1-y0)*u-np.sin(u*np.pi)*h) for u in np.linspace(0,1,24)];k=np.zeros((p.h,p.w),bool)
    for i,(a,b) in enumerate(P): r=w*.5*(1.25-.5*np.sin(i/23*np.pi));k|=p.ell(a,b,r,r)
    for u,v in zip(P,P[1:]): k|=p.line([u,v],max(2,int(w*.75)))
    p.edge(k);p.put(k,mat,t);up_=np.roll(k,3,0);p.add(k&~up_,1);dn=np.roll(k,-3,0);p.add(k&~dn,-1.1);return k
def stone_(p,x,b,w,h,seed=0):
    k=p.poly([(x-w*.5,b),(x-w*.55,b-h*.6),(x-w*.2,b-h),(x+w*.25,b-h*.96),(x+w*.52,b-h*.5),(x+w*.5,b)]);p.edge(k);p.put(k,'cob',3.6);p.add(k&(p.X<x-w*.15),.9);p.add(k&(p.X>x+w*.25),-1);p.put(k&(p.Y<b-h+4)&(p.X<x+w*.1),'green',4)
def claws(p,x,y): [p.put(p.line([(x+i*4,y),(x+i*4+5,y+17)],1),'plast',5.4) for i in range(3)]
# ================================================================ the pieces
def grove_oak(p,f,b): tree(p,104,b,34,3);fern(f,40,b,11,'green',3.6);fern(f,176,b,13,'green',3.4);cap(f,142,b,5,5);cap(f,150,b,3,3)
def grove_log(p,f,b): tree(p,30,b,22,5,False);tree(p,204,b,18,9,False);lying(f,62,b,66,8);k=f.box(60,b-17,72,5);moss(f,k,66,126,b-16,3);cap(f,112,b-15,4,4);cap(f,120,b-15,3,3);fern(f,150,b,12,'green',3.4)
def grove_hill(p,f,b): tree(p,188,b,24,4,False);stump(f,34,b,16,11);fern(f,84,152,10,'green',3.6);cap(f,132,152,7,7);cap(f,143,152,4,4);cap(f,124,152,3,3)
def grove_brook(p,f,b):
    tree(p,24,b,20,8,False);tree(p,198,b,22,2,False);k=f.box(70,184,80,4);f.put(k,'blue',4.4);[f.put(f.box(int(f.q.integers(72,140)),int(f.q.integers(184,188)),int(f.q.integers(4,9)),1),'blue',6.6) for _ in range(8)]
    for x in(72,150): fern(f,x,186,12,'green',3.4)
    [f.put(f.ell(x,184,5,2.6)&(f.Y<186),'cob',4.4,True) for x in(96,112,127)]
def grove_tent(p,f,b): tree(p,196,b,24,6,False);things.tent(p,50,b,34,40,'plast',2.8,'green');logs(f,104,b);sack(f,86,b);f.post(156,b-26,3,26,'wood',3);f.slab(145,b-28,25,9,'wood',3.6);f.r(149,b-24,12,1,'dark',1.4);f.put(f.poly([(168,b-26),(173,b-23),(168,b-20)]),'dark',1.4)
def lumber_saw(p,f,b):
    tree(p,196,b,18,4,False,t=3.2)
    for x in(76,118): f.put(f.line([(x-7,b),(x+7,b-20)],2),'wood',3,True);f.put(f.line([(x+7,b),(x-7,b-20)],2),'wood',3.4,True)
    lying(f,60,b-14,78,6);f.put(f.box(96,b-36,2,20),'steel',5.6,True);f.r(92,b-39,10,3,'wood',4,True);f.put(f.ell(98,b-1,16,2)&(f.Y<b),'gold',4.6);stump(f,162,b,15,10,True)
def lumber_pile(p,f,b): stackd(p,50,b,6,6.6);[p.post(x,b-44,3,44,'wood',2.8) for x in(42,120)];stump(f,178,b,17,11);f.put(f.ell(146,b-1,12,2)&(f.Y<b),'gold',4.4);sack(f,152,b)
def lumber_cabin(p,f,b):
    x=30;k=p.box(x,b-38,62,38);p.edge(k);p.put(k,'dark',3.6);[p.add(p.box(x,y,62,1),-1.6) for y in range(b-38,b,6)];[p.add(p.box(x,y+1,62,1),.8) for y in range(b-38,b,6)];r=p.poly([(x-7,b-37),(x+8,b-59),(x+54,b-59),(x+69,b-37)]);p.edge(r);p.tiles(r,'green',2.8,5,8);p.r(x+36,b-24,14,24,'wood',2.4,True);p.window(x+10,b-28,10,9,False);claws(p,x+38,b-22)
    stump(f,122,b,18,12,True);stackd(f,158,b,3,5);f.put(f.ell(120,b-1,18,2)&(f.Y<b),'gold',4.4)
def lumber_stumps(p,f,b): stump(p,46,b,22,16);stump(f,96,b,17,10,True);stump(p,150,b,24,18);stump(f,192,b,14,9);feet(f,112,b,4)
def lumber_bank(p,f,b): stump(f,30,b,18,12);cart(f,84,154,None);[lying_end(f,x,154-20-y,5) for x,y in((96,0),(106,0),(116,0),(101,8),(111,8))];stump(f,196,b,16,11);tree(p,206,b,16,3,False)
def root_trunk(p,f,b):
    tree(p,110,b,62,11,False,t=2.8);k=p.arch(108,15,b-46,b);p.put(k&(p.Y<b),'dark',.4,True);p.add(p.arch(108,18,b-50,b)&~k,-1)
    for x,y in((102,b-22),(112,b-22)): p.glow(p.box(x,y,3,2),'ffd860')
    cap(f,60,b,8,7,'blue');cap(f,50,b,4,4,'blue');cap(f,166,b,6,6,'blue');fern(f,186,b,12,'pine',3.6)
def root_arch(p,f,b):
    k=root(p,8,b+4,210,b+4,78,15);moss(p,k,40,180,b-83,5);root(p,30,b+4,120,b+4,40,8,t=2.6);[p.r(x,b-70,1,l,'green',3.6) for x,l in((78,16),(92,24),(110,18),(128,28),(141,14))];cap(f,152,b,9,8,'blue');cap(f,164,b,5,5,'blue');fern(f,40,b,12,'pine',3.6)
def root_caps(p,f,b):
    """mushrooms as tall as houses: one can stand on them"""
    cap(p,54,b,40,30,'blue');cap(p,162,b,60,32,'blue');cap(f,108,b,10,9,'blue');cap(f,120,b,6,6,'blue');fern(f,20,b,12,'pine',3.6);fern(f,200,b,10,'pine',3.6)
def root_dip(p,f,b): root(p,0,b+6,90,190,30,10,t=2.8);root(p,220,b+6,130,190,30,10,t=2.8);cap(f,110,186,9,8,'blue');cap(f,98,186,5,5,'blue');skull(f,128,181);fern(f,36,b,12,'pine',3.6);fern(f,188,b,11,'pine',3.6)
def root_hang(p,f,b):
    tree(p,26,b,28,13,False,t=2.8);tree(p,196,b,30,17,False,t=2.8)
    for x,l in((62,54),(84,80),(110,66),(136,86),(158,50)): [p.r(x+int(np.sin(y*.3)*1.4),y,1,1,'green',3.2) for y in range(-70+70,l)]
    lying(f,74,b,58,7);cap(f,100,b-14,5,5,'blue');cap(f,110,b-14,3,3,'blue')
PIECE={k:v for k,v in globals().items() if k.split('_')[0] in AIR and callable(v)}
def ground(f,G,H,W,t):
    """black earth under moss, with roots and stones in the cut"""
    q=f.q;gy=lambda x:next((g[2] for g in G if g[0]<=x<g[1]),G[-1][2]);b=min(g[2] for g in G);k=np.zeros((H,W),bool)
    for x0,x1,y in G: k|=f.box(x0,y,x1-x0,H-y)
    top=np.array([gy(x) for x in range(W)])[None,:];d=f.Y-top;f.edge(k);f.put(k,'earth',2.9);f.t-=k*np.clip((d-6)/9,0,1.7)
    for _ in range(W//5): x=int(q.integers(0,W-6));y=int(q.integers(gy(x)+6,max(gy(x)+7,H-1)));f.add(f.box(x,y,int(q.integers(2,6)),1)&k,q.choice([-.9,.9]))
    for x in range(12,W-20,44): x0=x+int(q.integers(0,16));y=gy(x0)+7;f.put(f.line([(x0,y),(x0+7,y+5),(x0+15,y+6),(x0+21,y+12)],2)&k,'dark',3.4)
    for x in range(30,W-9,52): x0=x+int(q.integers(0,12));y=gy(x0)+int(q.integers(11,18));(f.put(f.ell(x0,y,q.uniform(2,4),1.8),'stone',3,True) if y<H-3 and gy(x0-5)==gy(x0+5) else None)
    mat,tn=('green',3.5) if t!='root' else ('pine',4)
    for x in range(W):
        y=gy(x);n=2+int(q.integers(0,4))+(x%9==0)*2;f.r(x,y,1,n,mat,tn+q.uniform(-.5,.5));f.r(x,y,1,1,mat,tn+1.3+q.uniform(-.4,.4))
        if q.random()<.2: f.r(x,y-int(q.integers(1,4)),1,3,mat,tn+.7)
        if q.random()<.04: f.r(x,y-1,2,1,'gold' if t!='root' else 'blue',4.6)
    return gy
def piece(name,P,W,H,up=0):
    t=name.split('_')[0];G=P["ground"];b=G[0][2];sd=sum(map(ord,name));p=Flat(W,H,sd);f=Flat(W,H,sd+1);PIECE[name](p,f,b);gy=ground(f,G,H,W,t)
    if name in("grove_brook","root_dip"): PIECE[name](Flat(W,H,1),f,b)
    L=[] if t!="root" else [(x,b-14,56,.8,0) for x in((60,166) if name=="root_trunk" else (150,) if name=="root_arch" else (54,162) if name=="root_caps" else (110,))]
    def turf(s,x,y,w):
        for a in range(x-1,x+w+1):
            if s.q.random()<.8: s.r(a,y-1,1,int(s.q.integers(2,6)),'green' if t!='root' else 'pine',3.6+s.q.uniform(-.5,1))
    back=p.bake(L,-.3,AIR[t],WARM,4,back=.5);a=np.array(back);above=np.zeros((up,W,4),np.uint8)     # trunks do not end where the painting did: their bark goes on, mirrored
    for x in range(W):
        if a[0,x,3]: above[:,x]=a[1:up+1,x][::-1];above[above[:,x,3]==0,x]=a[0,x]
    im=things.tall(back,f.bake(L,-.1,AIR[t],WARM,4),W,H,up,P,gy,2.7,lambda s:s.bake((),-.15,AIR[t],WARM,4),top=turf);o=Image.fromarray(np.vstack([above,np.zeros((H,W,4),np.uint8)]),"RGBA");o.alpha_composite(im);return o
# ================================================================ rooms painted whole
def glade(R):
    """old stones in a ring; the fog has never left this place"""
    W,H=R["w"],R["h"];g=R["ground"][0][2];p=Flat(W,H,41);f=Flat(W,H,42);tree(p,36,g,34,3);tree(p,446,g,38,5)
    for i,(x,w,h) in enumerate(((112,20,40),(158,16,54),(212,22,62),(270,20,58),(322,17,46),(366,20,36))): stone_(p,x,g,w,h,i)
    p.slab(150,g-64,70,8,'cob',3.6);[fern(f,x,g,11,'green',3.4) for x in(84,404)];ground(f,R["ground"],H,W,'grove');im=p.bake((),-.3,AIR["grove"],WARM,4,back=.5);im.alpha_composite(f.bake((),-.1,AIR["grove"],WARM,4));return im
def trail(R):
    """the wolves' own path: bones, and the marks of claws at the height of a man's head"""
    W,H=R["w"],R["h"];g=R["ground"][0][2];p=Flat(W,H,43);f=Flat(W,H,44)
    for x,w,s in((30,38,3),(150,30,6),(330,34,9),(456,36,12)): tree(p,x,g,w,s,False,t=2.8)
    claws(p,142,g-52);claws(p,322,g-60);k=root(p,176,g+4,300,g+4,36,10);moss(p,k,196,280,g-40,4);[cap(f,x,g,h,r,'blue') for x,h,r in((92,8,7),(102,4,4),(396,9,8),(384,5,5))];skull(f,240,g-5);skull(f,206,g-5);f.put(f.line([(220,g-2),(232,g-3)],2),'plast',5,True)
    ground(f,R["ground"],H,W,'root');L=[(96,g-10,70,.8,0),(392,g-10,70,.8,0)];im=p.bake(L,-.3,AIR["root"],WARM,4,back=.5);im.alpha_composite(f.bake(L,-.1,AIR["root"],WARM,4));return im
def hollow(R):
    """the oldest tree. He sleeps inside it; what he has gathered stands about: honey, mostly"""
    W,H=R["w"],R["h"];g=R["ground"][0][2];p=Flat(W,H,45);f=Flat(W,H,46);c=W//2;tree(p,c,g,150,21,False,t=2.8);tree(p,20,g,34,8,False,t=2.6);tree(p,462,g,34,4,False,t=2.6)
    k=p.arch(c,40,g-96,g);p.edge(k);p.put(k,'dark',.6);e=p.arch(c,45,g-102,g)&~k;p.put(e&(p.Y<g),'dark',4.2);p.put(p.arch(c,30,g-80,g)&(p.Y<g),'gold',1.2);p.put(p.ell(c,g,30,9)&(p.Y<g),'gold',3.2);[p.put(p.line([(c+int(p.q.integers(-28,28)),g-int(p.q.integers(1,7))),(c+int(p.q.integers(-28,28)),g-int(p.q.integers(1,7)))],1),'gold',4.4) for _ in range(14)]
    for x0,x1,h in((60,176,42),(306,424,44)): q_=root(p,x0,g+4,x1,g+4,h,13);moss(p,q_,x0+20,x1-20,g-h-4,4)
    for x,s in((150,1),(162,.8),(330,1),(318,.75)):                                         # honey pots
        r=8*s;q_=f.ell(x,g-r,r,r)&(f.Y<g);f.edge(q_);f.put(q_,'wood',4);f.add(q_&(f.X<x-r*.3),1);f.add(q_&(f.X>x+r*.4),-1);f.r(x-r*.7,g-2*r-1,r*1.5,3,'plast',5,True);f.r(x-r*.4,g-2*r+2,2,r,'gold',5.8);f.r(x+r*.3,g-2*r+2,1,r*.7,'gold',5)
    [cap(f,x,g,h,r,'blue') for x,h,r in((112,11,10),(98,6,6),(372,10,9),(386,6,6),(28,8,7))];ground(f,R["ground"],H,W,'root');L=[(x,y,80,.9,0) for x,y in R["glow"]];im=p.bake(L,-.3,AIR["root"],WARM,4,back=.42);im.alpha_composite(f.bake(L,-.1,AIR["root"],WARM,4));return im
def ledge(R):
    """bare rock above the trees, where they sing"""
    W,H=R["w"],R["h"];g=R["ground"][0][2];p=Flat(W,H,47);f=Flat(W,H,48);q=f.q;p.fir(20,g+2,96,'pine',2.4,True);p.fir(440,g+2,110,'pine',2.4,True);p.fir(60,g+2,62,'pine',2.2,True)
    k=p.poly([(168,g),(176,g-20),(196,g-28),(206,g-50),(240,g-62),(292,g-58),(300,g-44),(270,g-38),(284,g-16),(296,g)]);p.edge(k);p.put(k,'stone',3.2);p.add(k&(p.Y<g-46),1);p.add(k&(p.X>262),-.9);[p.add(p.line([(a,g-y),(a+14,g-y+9)],1)&k,-1.2) for a,y in((186,20),(212,40),(236,30),(250,52),(222,14),(262,24))]
    claws(p,214,g-36);skull(f,150,g-5);skull(f,316,g-5);f.put(f.line([(326,g-2),(340,g-3)],2),'plast',5,True);k=f.box(0,g,W,H-g);f.bricks(k,'stone',3,9,26,.4);f.t-=k*np.clip((f.Y-g-6)/8,0,2);f.edge(k)
    for x in range(W): f.r(x,g,1,1+int(q.integers(0,2)),'stone',5+q.uniform(-.5,.5));(f.r(x,g-1,1,int(q.integers(2,5)),'green',2.8+q.uniform(-.4,.8)) if (x//19)%3==0 else None)
    L=[(222,40,260,.4,0)];im=p.bake(L,-.3,AIR["moon"],(1.05,1.05,1.1),4,back=.4);return things.tall(im,f.bake(L,-.1,AIR["moon"],(1.05,1.05,1.1),4),W,H,0,R,lambda x:g,2.6,lambda s:s.bake(L,-.1,AIR["moon"],(1.05,1.05,1.1),4))
def stall(R,t):
    """the merchant again: he knows a way round"""
    W,H=R["w"],R["h"];g=R["ground"][0][2];L=[(x,y,(74,120)[len(o)>0],1.2,1) for x,y,*o in R["lights"]];p=Flat(W,H,81);f=Flat(W,H,83)
    if t=="grove": tree(p,16,g,24,3,False);tree(p,384,g,26,6,False);fence(p,270,350,g,(3,))
    else: lumber_cabin(p,f,g) if False else tree(p,378,g,40,6,False,t=2.8);root(p,250,g+4,360,g+4,34,9)
    wagon(p,f,g);ground(f,R["ground"],H,W,t)
    for x,y,*o in R["lights"]:
        if o: logs(f,x,g)
        else: p.r(x,g-66,1,y-g+62,'steel',3);p.r(x-2,y-3,5,7,'steel',2,True);p.r(x-3,y-4,7,2,'steel',3.4)
    im=p.bake(L,-.4,AIR[t],WARM,4,back=.35);im.alpha_composite(f.bake(L,-.2,AIR[t],WARM,4));return im
def floor(t,W,kind):
    """the ground seen from above: moss, leaves, roots running to the back"""
    W+=60;H=92;p=Flat(W,H,sum(map(ord,kind)));X,Y=p.X,p.Y;q=p.q;c=W//2;S=1+(Y-32)*.0035;U=(X-c)/S;p.put(p.box(0,0,W,H),'earth',3.1 if t=='grove' else 2.7);p.t+=np.sin(U/31.+np.sin(Y/9.)*.9)*.4-np.clip((Y-60)/30.,0,1)*.7;mat,tn=('green',3.5) if t=='grove' else ('pine',3.9)
    for i in range(46 if t=='grove' else 38):                                                 # moss in flat islands, larger near the lens
        x,y=int(q.integers(0,W)),int(q.integers(0,H));s=.6+y/70;w=q.uniform(12,40)*s;h=q.uniform(2.4,5.5)*s
        if abs(y-36)<12 and abs(x-c)<110 and q.random()<.7: continue
        k=p.ell(x,y,w,h);p.put(k,mat,tn-.9);p.put(p.ell(x-1,y-1,w*.92,h*.8)&k,mat,tn);p.put(p.ell(x-w*.2,y-h*.3,w*.5,h*.35)&k,mat,tn+.8)
    for i in range(7):                                                                        # roots
        x=q.uniform(20,W-20);y=q.uniform(4,70);P=[(x,y)]
        for j in range(5): x+=q.uniform(8,20)*(1 if i%2 else -1);y+=q.uniform(-3,4);P.append((x,y))
        for u,v in zip(P,P[1:]): p.put(p.line([(u[0],u[1]+2),(v[0],v[1]+2)],1),'dark',1);p.put(p.line([u,v],2),'dark',3.6);p.put(p.line([(u[0],u[1]-1),(v[0],v[1]-1)],1),'dark',5)
    for _ in range(170): x,y=int(q.integers(0,W)),int(q.integers(1,H-1));w=1+int(y/34)+int(q.integers(0,2));p.r(x,y,w,1,q.choice(['gold','red','wood'] if t=='grove' else ['blue','pine','dark']),3.6+q.uniform(-.8,1))
    for _ in range(18): x,y=int(q.integers(0,W)),int(q.integers(5,H-5));p.put(p.ell(x,y,1.8+y/30,1+y/55),'cob',3.6,True)
    if kind=="hollow":
        k=p.ell(c,8,52,17);p.put(k,'gold',2.4);[p.put(p.line([(a,b),(a+int(q.integers(-6,7)),b+int(q.integers(-1,2)))],1),'gold',3.4+q.uniform(-.8,1)) for a,b in((int(c+q.uniform(-50,50)),int(q.uniform(0,22))) for _ in range(90))]
    for x in range(W): d=1+int(q.integers(0,3));p.r(x,0,1,d,mat,tn+q.uniform(-.4,1.1))
    L=[] if t=='grove' else [(c-120,20,120,.7,0),(c+130,24,120,.7,0)];return p.bake(L,-.1,AIR[t],WARM,4)
def slab(W):
    """the wolves' ledge from above: bare rock in broad plates, worn pale where they stand, with cracks between and a little moss in them"""
    W+=60;H=92;p=Flat(W,H,97);X,Y=p.X,p.Y;q=p.q;c=W//2;p.put(p.box(0,0,W,H),'stone',3.5);p.t+=np.sin(X/37.+np.sin(Y/11.)*.8)*.3-np.clip((Y-62)/30.,0,1)*.8;y=0
    for h in(9,12,15,19,24,30):                                                                # the plates get larger towards the lens
        x=-int(q.integers(0,40))
        while x<W:
            w=int(q.integers(26,54)*(.7+y/70));k=p.box(x,y,w,h);p.add(k,q.uniform(-.35,.4));L=[(x+w,y)]
            for j in(.35,.7,1): L.append((x+w+int(q.integers(-4,5)),y+int(h*j)))
            for u,v in zip(L,L[1:]): p.put(p.line([u,v],1),'stone',1.5);p.put(p.line([(u[0]+1,u[1]),(v[0]+1,v[1])],1),'stone',4.6)
            x+=w
        L=[(x,y+h+int(q.integers(-1,2))) for x in range(0,W+20,18)]
        for u,v in zip(L,L[1:]): p.put(p.line([u,v],1),'stone',1.4);p.put(p.line([(u[0],u[1]+1),(v[0],v[1]+1)],1),'stone',4.8)
        y+=h
    for _ in range(26): x,y=int(q.integers(0,W)),int(q.integers(3,H-3));p.put(p.ell(x,y,q.uniform(3,10)*(.7+y/80),1+y/45),'green',2.7+q.uniform(-.4,.7))
    for x0,y0,s in((c-96,22,1),(c+40,50,-1),(c+128,18,1),(c-30,70,-1)): [p.put(p.line([(x0+i*6,y0),(x0+i*6+13*s,y0+9)],1),'stone',1.3) for i in range(3)]      # where they sharpen their claws
    for _ in range(60): x,y=int(q.integers(0,W)),int(q.integers(2,H-1));p.r(x,y,2+int(y/40),1,'stone',5+q.uniform(-.6,.6))
    return p.bake([(c-20,20,190,.45,0)],-.1,AIR["moon"],(1.05,1.05,1.1),4)
def front(t):
    """close to the lens: ferns and a hanging bough, only their shape"""
    p=Flat(1100,180,64+len(t));q=p.q
    for x in range(0,1100,9):
        d=.5+.5*np.sin(x/70.+len(t))
        if q.random()<.35+.4*d: fern(p,x+int(q.integers(0,8)),182,int(6+15*max(0,d-.3)),'steel',1)
    if t!="moon":
        for x in range(30,1100,210):
            for i in range(9): a=x+i*8+int(q.integers(-3,4));p.put(p.line([(a,0),(a+int(q.integers(-4,5)),int(q.integers(5,19)))],2),'steel',1)
    a=np.array(p.bake());m=a[...,3]>0;a[m,:3]=hx(dict(grove="1c3430",lumber="332e22",root="06141a",moon="0a1024")[t]);return Image.fromarray(a)
def everything():
    D=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/../data/rooms.json"));O={}
    for t in AIR: O.update({f"bg_{t}_0":sky(t),f"bg_{t}_1":far(t),f"bg_{t}_2":mid(t),f"bg_{t}_3":near(t),"fg_"+t:front(t),"mist_"+t:mist(t)})
    for t in("grove","lumber","root"):
        for k,P in D[t]["pieces"].items(): O[f"pc_{t}_{k}"]=piece(f"{t}_{k}",P,D[t]["piece"],D[t]["h"]-D[t]["up"],D[t]["up"])
    O.update(room_glade=glade(D["glade"]),room_trail=trail(D["trail"]),room_hollow=hollow(D["hollow"]),room_ledge=ledge(D["ledge"]),room_edge=stall(D["edge"],"grove"),room_lodge=stall(D["lodge"],"root"))
    O.update(floor_glade=floor("grove",480,"glade"),floor_trail=floor("root",480,"trail"),floor_hollow=floor("root",480,"hollow"),floor_ledge=slab(460));return O
def view(O,D,room,seed=0):
    """what it will look like, without the game"""
    R=D[room];t=R["theme"];W=R["w"];im=Image.new("RGBA",(W,R["h"]))
    for i in range(4): a=O[f"bg_{t}_{i}"];[im.alpha_composite(a,(x,R["h"]-180-(a.height-180) if R["h"]-180-(a.height-180)>=0 else 0),(0,max(0,(a.height-180)-(R["h"]-180)))) for x in range(0,W,a.width) if x<W] if a.width<=W else im.alpha_composite(a.crop((0,max(0,a.height-R["h"]),W,a.height)),(0,max(0,R["h"]-a.height)))
    if "pieces" in R:
        K=list(R["pieces"]);K=K[seed:]+K[:seed]
        for i in(0,1): im.alpha_composite(O[f"pc_{room}_{K[i]}"],(i*220,0))
    else: im.alpha_composite(O["room_"+room])
    return im
if __name__=="__main__":
    import sys;D=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/../data/rooms.json"));O=everything();V=[view(O,D,r,s) for r,s in(("grove",0),("grove",2),("lumber",0),("lumber",2),("root",0),("root",2),("root",3),("lumber",3),("glade",0),("trail",0),("hollow",0),("ledge",0),("edge",0),("lodge",0))]+[O["floor_glade"],O["floor_hollow"]]
    o=Image.new("RGB",(1470,sum(max(v.height for v in V[i:i+3])+4 for i in range(0,len(V),3))));y=0
    for i in range(0,len(V),3):
        for j,v in enumerate(V[i:i+3]): o.paste(v.convert("RGB"),(j*490,y))
        y+=max(v.height for v in V[i:i+3])+4
    o.save(sys.argv[1]);print(o.size)
