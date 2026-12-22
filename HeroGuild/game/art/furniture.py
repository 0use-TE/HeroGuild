"""Free-standing things in the hall. Every picture's bottom row is where it touches the floor."""
import numpy as np
from PIL import Image
from paint import Paint,rgb,noise,NAMES
def new(w,h,seed): return Paint(w,h,seed)
def done(p,L=.82,H=.75,lamps=()):
    A,W=p.light(L,lamps);return p.bake(A,W+H*L,outline=True)
def mug(p,x,y,foam=True):
    p.turned(x,y-7,6,7,'wood',.56);p.r(x,y-5,6,1,'iron',.6);p.r(x,y-2,6,1,'iron',.6);p.r(x+6,y-6,2,1,'iron',.6);p.r(x+7,y-5,1,3,'iron',.6);p.r(x+6,y-3,1,1,'iron',.5)
    if foam: p.r(x,y-9,6,2,'paper',.85);p.r(x+1,y-10,3,1,'paper',.95);p.r(x+5,y-7,1,2,'paper',.8)
def plate(p,x,y,kind):
    p.put(p.ell(x+7,y-1.5,7.5,2.6),'iron',.62);p.put(p.ell(x+7,y-2,5.5,1.6),'iron',.8)
    if kind=='meat': p.put(p.ell(x+6,y-5,5.2,3.6),'leath',.58);p.put(p.ell(x+5,y-6.5,3,1.6),'leath',.78);p.r(x+11,y-5,4,1,'bone',.85);p.r(x+14,y-6,2,3,'bone',.9)
    elif kind=='bread': p.put(p.ell(x+7,y-5,6,3.4),'leath',.66);[p.r(x+4+k,y-8,1,3,'paper',.75) for k in(0,3,6)]
    elif kind=='fruit': [p.put(p.ell(x+a,y-b,2.6,2.6),m,.6) for a,b,m in((4,4,'red'),(9,4,'green'),(7,7,'red'))];[p.r(x+a,y-b,1,1,'paper',.9) for a,b in((3,5),(8,5),(6,8))]
    elif kind=='cheese': p.put(p.poly([(x+2,y-3),(x+12,y-3),(x+12,y-8)]),'gold',.7);p.r(x+9,y-5,2,1,'gold',.45);p.r(x+6,y-4,1,1,'gold',.45)
def candle(p,x,y,h=7,lamps=None): p.r(x-2,y-1,6,2,'gold',.6);p.r(x,y-h,2,h-1,'bone',.85);p.r(x+1,y-h,1,h-1,'bone',.6);lamps.append((x,y-h-3,54,44,.35,1))
def table(kind,w=88):
    p=new(w+12,52,kind+3);b=50;x=6;X,Y=p.X,p.Y;la=[];top=p.poly([(x+7,b-27),(x+w-8,b-27),(x+w,b-14),(x-1,b-14)])
    for a in(x+5,x+w-12): p.turned(a,b-12,7,12,'wood',.40);p.r(a-1,b-3,9,3,'wood',.46);p.bevel(a-1,b-3,9,3)
    p.r(x+8,b-7,w-16,3,'wood',.34);p.r(x+8,b-7,w-16,1,'wood',.5);p.shade(p.box(x,b-11,w,5),.55)
    p.planks(top,'wood',5,.62,False,.05);p.r(x-1,b-14,w+2,4,'wood',.48);p.r(x-1,b-14,w+2,1,'wood',.78);p.r(x-1,b-11,w+2,1,'wood',.26)
    for a in(x+4,x+w-6): p.r(a,b-13,2,2,'iron',.6)
    if kind==0: plate(p,x+12,b-18,'meat');candle(p,x+42,b-18,9,la);plate(p,x+55,b-16,'bread');mug(p,x+32,b-15)
    if kind==1:
        k=p.poly([(x+22,b-25),(x+58,b-25),(x+62,b-16),(x+19,b-16)]);p.put(k,'paper',.66);p.put(k&((X*2+Y*5)%23<2),'leath',.45);p.put(p.line([(x+27,b-19),(x+36,b-23),(x+45,b-19),(x+54,b-22)]),'red',.5);p.r(x+53,b-23,3,3,'red',.55);p.r(x+30,b-22,4,2,'green',.55);p.r(x+18,b-18,3,3,'gold',.7);candle(p,x+66,b-18,8,la);bottle(p,x+12,b-17)
    if kind==2: plate(p,x+36,b-19,'fruit');mug(p,x+20,b-15);plate(p,x+58,b-16,'cheese');candle(p,x+30,b-21,7,la);p.put(p.ell(x+13,b-17,4,2),'gold',.7);p.put(p.ell(x+12,b-19,3,1.6),'gold',.85)
    return done(p,lamps=la)
def bottle(p,x,y): p.turned(x,y-9,5,9,'green',.5);p.r(x+1,y-13,3,4,'green',.5);p.r(x+1,y-14,3,1,'leath',.7);p.r(x+1,y-6,3,3,'paper',.7)
def stool():
    p=new(26,20,5);p.put(p.ell(12.5,5,10,3.4),'wood',.66);p.r(3,6,20,3,'wood',.42);[p.beam(a,8,3,11,'wood',.45) for a in(4,11,19)];p.r(5,13,16,1,'wood',.5);return done(p)
def counter():
    w=214;p=new(w+8,62,21);x=4;b=60;la=[];X,Y=p.X,p.Y
    p.planks(p.box(x+4,b-28,w-8,28),'wood',12,.44);p.r(x+4,b-4,w-8,4,'dark',.4);p.bevel(x+4,b-4,w-8,4)
    for a in range(x+8,x+w-32,34):
        p.r(a,b-24,30,18,'wood',.38);p.r(a,b-24,30,1,'dark',.1);p.r(a+2,b-22,26,14,'wood',.56);p.bevel(a+2,b-22,26,14,.16,-.22);k=(abs(X-a-14.5)/9+abs(Y-b+15)/5)<1;p.put(k,'gold',.44);p.put((abs(X-a-14.5)/6+abs(Y-b+15)/3)<1,'blue',.45)
    top=p.poly([(x+6,b-41),(x+w-7,b-41),(x+w,b-32),(x-1,b-32)]);p.planks(top,'wood',4,.72,False,.04);p.r(x-1,b-32,w+2,4,'wood',.58);p.r(x-1,b-32,w+2,1,'wood',.92);p.shade(p.box(x,b-28,w,4),.5);p.r(x-1,b-29,w+2,1,'gold',.45)
    # ledger, bell, scales, bottles, mugs
    k=p.poly([(x+76,b-40),(x+102,b-40),(x+106,b-34),(x+73,b-34)]);p.put(k,'paper',.8);p.r(x+89,b-40,1,6,'leath',.4);[p.r(x+78+13*(i%2),b-39+i//2*2,8,1,'leath',.5) for i in range(6)];p.r(x+104,b-46,1,9,'paper',.95);p.r(x+105,b-47,2,4,'blue',.6);p.r(x+103,b-37,4,3,'dark',.3)
    p.put(p.ell(x+121,b-37,5,4.5)&(Y<b-35),'gold',.72);p.r(x+115,b-35,13,2,'wood',.4);p.r(x+121,b-43,1,2,'gold',.9)
    for a in(12,22): mug(p,x+a,b-33)
    bottle(p,x+38,b-34);bottle(p,x+46,b-36);p.turned(x+176,b-52,16,18,'wood',.55);p.r(x+175,b-49,18,2,'iron',.6);p.r(x+175,b-39,18,2,'iron',.6);p.r(x+182,b-37,3,4,'gold',.8);mug(p,x+162,b-33);candle(p,x+148,b-34,9,la);candle(p,x+60,b-34,8,la)
    return done(p,lamps=la)
def barrel():
    p=new(34,42,31);X,Y=p.X,p.Y;k=(abs(X-16.5)<=13-((Y-22)/18.)**2*3.2)&(Y>5)&(Y<41);f=(X-3)/27;p.put(k,'wood',.52+np.select([f<.14,f<.4,f<.66,f<.88],[.02,.17,.02,-.14],-.05)-((X%5)==0)*.12);p.put(p.ell(16.5,6,10.5,3.6),'wood',.42);p.put(p.ell(16.5,6,8.6,2.6),'wood',.64)
    for y in(12,31): p.put(k&(abs(Y-y-((X-16.5)/13)**2*-1.6)<1.7),'iron',.5+(f<.4)*.2-(f>.7)*.2)
    return done(p)
def crates():
    p=new(52,50,32)
    for x,y,w,h in((3,20,28,28),(30,28,20,20),(9,2,20,18)):
        p.r(x,y,w,h,'wood',.34);p.planks(p.box(x+3,y+3,w-6,h-6),'wood',5,.52,False);p.put(p.line([(x+3,y+h-4),(x+w-4,y+3)],3),'wood',.62);[p.r(a,b,c,d,'wood',.64) for a,b,c,d in((x,y,w,3),(x,y+h-3,w,3),(x,y,3,h),(x+w-3,y,3,h))];p.bevel(x,y,w,h);[p.r(a,b,1,1,'iron',.8) for a in(x+1,x+w-2) for b in(y+1,y+h-2)]
    return done(p,.72)
def armour():
    """a full suit of plate on a stone plinth, both gauntlets resting on a sword that stands point down"""
    p=new(50,92,31);X,Y=p.X,p.Y;c=24
    def plate(k,x0,x1,base=.6):                                                       # rounded steel: bright left of centre, dark right edge, a thin reflected light
        f=(X-x0)/max(1,x1-x0);p.put(k,'iron',base+.26*np.exp(-((f-.30)/.17)**2)-.34*np.clip(f-.45,0,1)-.12*np.clip(.14-f,0,1)*5+.10*(f>.93))
    def seam(k,t=-.26): p.add(k&(p.m==NAMES.index('iron')),t)
    # plinth
    p.stones(p.box(7,80,35,11),'stone',6,12,.5);p.r(5,77,39,4,'stone',.74);p.bevel(5,77,39,4);p.r(8,88,33,3,'stone',.42);p.r(17,82,15,5,'gold',.6);p.bevel(17,82,15,5)
    # red cape behind
    k=p.poly([(13,28),(35,28),(39,74),(33,76),(28,73),(20,73),(15,76),(9,74)]);p.put(k,'red',.36+np.sin(X*.9)*.09);p.shade(k&(X>30),.8)
    # legs: sabatons, greaves, knee cops, cuisses
    for x in(16,27):
        plate(p.poly([(x-1,76),(x-2 if x<20 else x-1,73),(x+1,70),(x+6,70),(x+7 if x<20 else x+8,73),(x+7,76)]),x-2,x+8,.55);seam(p.box(x-2,73,10,1))
        plate(p.poly([(x,60),(x+6,60),(x+5,71),(x+1,71)]),x,x+6,.58);plate(p.poly([(x-1,49),(x+7,49),(x+6,58),(x,58)]),x-1,x+7,.6);plate(p.ell(x+3,58.5,4.2,3.2),x-1,x+7,.72);p.r(x+2,58,2,1,'gold',.8);seam(p.box(x,65,6,1),-.14)
    # mail skirt and tassets
    k=p.poly([(14,45),(34,45),(36,54),(12,54)]);p.put(k,'iron',.34+((X+Y)%2)*.14)
    for x in(12,25): k=p.poly([(x+1,45),(x+10,45),(x+11,52),(x+6,56),(x,52)]);plate(k,x,x+11,.6);seam(p.box(x,48,12,1)&k,-.18);seam(p.box(x,51,12,1)&k,-.18)
    # cuirass with a centre ridge
    k=p.poly([(14,26),(34,26),(35,34),(32,44),(16,44),(13,34)]);plate(k,13,35,.62);p.add(k&(X==c),.24);p.add(k&(X==c+1),-.14);seam(p.line([(14,37),(24,41),(34,37)],1),-.2);p.r(15,44,19,3,'leath',.44);p.r(15,44,19,1,'leath',.62);p.r(21,43,6,5,'gold',.74);p.r(23,45,2,1,'dark',.2)
    k=p.poly([(20,29),(29,29),(29,34),(24,39),(20,34)]);p.put(k,'gold',.62);k=p.poly([(21,30),(28,30),(28,34),(24,37),(21,34)]);p.put(k,'blue',.56);p.r(24,31,1,5,'paper',.9);p.r(23,32,3,1,'paper',.9)
    # arms come down to the sword hilt
    for sg in(-1,1):
        a=c+sg*13;plate(p.poly([(a-3,32),(a+3,32),(c+sg*11+3,42),(c+sg*11-3,42)]),a-4,a+4,.56);k=p.poly([(c+sg*14,39),(c+sg*10,45),(c+sg*3,48),(c+sg*3,43),(c+sg*8,40)]);plate(k,min(c+sg*14,c+sg*3),max(c+sg*14,c+sg*3),.58);plate(p.ell(c+sg*12,41,3,3),c+sg*12-3,c+sg*12+3,.72)
        for q,(rx,ry,dy) in enumerate(((6.4,5.2,0),(5.4,3.6,4))): k=p.ell(c+sg*12.5,28+dy,rx,ry);plate(k,c+sg*12.5-rx,c+sg*12.5+rx,.66-q*.04);seam(k&~np.roll(k,-1,0),-.24)
        p.add(p.ell(c+sg*12.5-2,25.5,2,1.2),.2)
    # sword
    p.r(c-2,50,4,26,'iron',.7);p.r(c-2,50,1,26,'iron',.95);p.r(c,50,1,24,'iron',.5);p.r(c-1,76,2,1,'iron',.8);p.r(c-8,48,16,2,'gold',.72);p.r(c-8,48,16,1,'gold',.9);p.r(c-9,47,2,4,'gold',.66);p.r(c+7,47,2,4,'gold',.6);p.r(c-1,41,3,7,'leath',.4);p.put(p.ell(c,39.5,2.4,2.2),'gold',.8)
    for x,y in((c-4,42),(c-1,44)): k=p.box(x,y,6,4);plate(k,x,x+6,.66);[seam(p.box(x+q,y,1,4),-.2) for q in(1,3,5)]
    # gorget, armet and plume
    plate(p.poly([(18,22),(30,22),(32,27),(16,27)]),16,32,.56);seam(p.box(16,25,17,1),-.2)
    k=p.ell(c,14,7.4,8.4)&(Y<20)|p.poly([(17,14),(31,14),(29,22),(24,25),(19,22)]);plate(k,16,32,.64);k2=p.poly([(17,13),(24,11),(31,13),(30,19),(24,24),(18,19)]);p.add(k2&~np.roll(k2,1,0),.18);p.add(k&(X==c)&(Y>13),.2);p.add(k&(X==c)&(Y<11),.14);p.r(18,13,13,2,'dark',.04);p.r(c,13,1,2,'iron',.7)
    for y in(17,19): [p.r(x,y,1,1,'dark',.08) for x in(20,22,26,28)]
    p.put(p.ell(18,15,1.6,1.6),'gold',.8);p.put(p.ell(30.4,15,1.4,1.4),'gold',.6)
    for a,b,r in((24,5,3),(27,4,3.4),(31,4.5,3.4),(35,7,3.2),(37,11,2.8),(38,15,2)): p.put(p.ell(a,b,r,r),'red',.5)
    [p.put(p.line([(24,5),(28,2.6),(33,3.4),(37,8)],1),'red',.78)];p.add(p.poly([(27,7),(33,7),(36,12),(37,17),(34,12)])&(p.m==NAMES.index('red')),-.16)
    return done(p)
def plant():
    p=new(46,58,34);p.turned(14,40,18,16,'leath',.5);p.r(12,38,22,4,'leath',.66);p.bevel(12,38,22,4)
    r=np.random.default_rng(3)
    for i in range(24):
        a=-np.pi/2+r.uniform(-1.35,1.35);l=r.uniform(14,31);x,y=23+np.cos(a)*l*.72,38+np.sin(a)*l;p.put(p.line([(23,39),(x,y)]),'green',.3)
        t=r.uniform(.4,.72);p.put(p.poly([(x-4,y+1),(x,y-5),(x+4,y),(x,y+4)]),'green',t);p.r(int(x)-1,int(y)-2,1,3,'green',min(.9,t+.2))
    return done(p,.8)
def chandelier():
    p=new(150,64,35);X,Y=p.X,p.Y;cx=75;[p.put(p.line([(cx,0),(a,38)],1),'iron',.55) for a in(12,48,102,138)];p.r(cx-1,0,3,14,'iron',.6)
    ring=lambda dy,m,t: p.put((((X-cx)/66)**2+((Y-42-dy)/12)**2<=1)&~(((X-cx)/61)**2+((Y-41-dy)/8.6)**2<=1),m,t)
    ring(4,'iron',.3);ring(2,'wood',.42);ring(0,'wood',.62);pts=[]
    for a in np.linspace(0,2*np.pi,10,endpoint=False)+.3:
        x,y=int(cx+63*np.cos(a)),int(42+10*np.sin(a));p.r(x-2,y-2,5,3,'gold',.65);p.r(x-1,y-9,3,7,'bone',.85);p.r(x+1,y-9,1,7,'bone',.6);pts.append((x,y-10))
    im=done(p,.95,1);return im,pts
def lens():
    """the near edge: a post, a beam end and a table corner, almost black, so the room has a front"""
    p=new(120,360,36);p.beam(24,0,56,360,'dark',.5);p.stones(p.box(18,306,68,54),'dark',16,30,.46);p.r(14,298,76,8,'dark',.6);p.bevel(14,298,76,8,.16,-.2)
    for y in(58,190): p.r(20,y,64,12,'dark',.62);p.bevel(20,y,64,12,.2,-.25);[p.r(a,y+4,4,4,'gold',.45) for a in(24,76)]
    p.cloth(38,78,28,84,'blue',base=.46);A,H=p.light(.40,[(80,200,60,330,.5,1),(24,200,40,330,.35,1)]);return p.bake(A,H,cool=(.6,.58,.86),warm=(.86,.7,.66))
def cat():
    """asleep by the fire; two frames of breath"""
    o=Image.new("RGBA",(64,18))
    for f in(0,1):
        p=new(32,18,40);p.put(p.ell(16,11.5-f*.5,11,5.6+f*.5),'leath',.58);p.put(p.ell(16,9-f,8,2.6),'leath',.78);p.put(p.ell(7,12,5,4),'leath',.62);p.put(p.poly([(3,9),(4,5),(7,8)]),'leath',.6);p.put(p.poly([(7,8),(10,5),(11,9)]),'leath',.55);p.r(4,12,2,1,'dark',.1);p.r(8,12,2,1,'dark',.1);p.r(6,13,1,1,'red',.7);[p.r(a,7-f,2,3,'leath',.4) for a in(13,18,23)];p.put(p.line([(25,15),(17,16),(10,16)],2),'leath',.5);o.paste(done(p,.95,1),(32*f,0))
    return o
def fire():
    """eight frames of flame, 72x52, painted from a height field so it licks and breaks off"""
    n=8;W,H=72,52;o=Image.new("RGBA",(W*n,H));C=['ffffe0','ffe890','ffc040','ff8a28','e04c20','9a2a28'];Y,X=np.mgrid[0:H,0:W]
    P=H*2;a=noise(P*2+1,W,13,8,77);u=(np.arange(P)/P)[:,None];big=a[:P]*u+a[P:P*2]*(1-u)                         # wraps around
    for f in range(n):
        s=int(f*P/n);v=big[(np.arange(H)+s)%P];w=np.clip(1-((X-35.5)/34)**2,0,1)**.7;h=(H-Y)/H;k=w*1.08-h*1.18+(v-.5)*.95*(.35+h)
        a=np.zeros((H,W,4),np.uint8)
        for c,t in zip(C[::-1],(.06,.17,.32,.52,.76,1.0)): a[k>t]=(*rgb(c),255)
        o.paste(Image.fromarray(a),(f*W,0))
    return o
def glow():
    """dithered pools of lamp light, added on top"""
    R=48;Y,X=np.mgrid[0:96,0:96];d=np.clip(1-np.hypot(X-47.5,Y-47.5)/R,0,1);B=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16,(24,24));l=np.floor(d**1.6*6+B)/6;a=np.zeros((96,96,4),np.uint8);a[...,:3]=(255,176,88);a[...,3]=(l*74).astype(np.uint8);return Image.fromarray(a)
def everything():
    ch,pts=chandelier();everything.lamp=pts;return dict(f_table0=table(0),f_table1=table(1),f_table2=table(2),f_stool=stool(),f_counter=counter(),f_barrel=barrel(),f_crates=crates(),f_armour=armour(),f_plant=plant(),f_lamp=ch,f_lens=lens(),f_cat=cat(),f_fire=fire(),f_glow=glow())
