"""The second half of the chapter: the outer wall of the old keep, its great hall, the goblins' camp in the courtyard, the seat of their king, and the two places where the merchant waits.
Laid from pieces like plains.py; night like keep.py: cold moon behind, warm fire in front."""
import json,os
import numpy as np
from PIL import Image
from film import Flat,bands,cloud,hx
from keep import out,tone,loop,ring,COLD,NIGHT
import keep
from field import sword
from plains import sack,stakes,flag,wheel,cart
WARM=(1.32,1.0,.72)
AIR=dict(rampart=(.70,.78,1.04),feast=(.72,.78,1.04),den=(.80,.68,.82))
BACK=dict(rampart=(.58,.66,1.0),feast=NIGHT,den=(.72,.56,.80))
TURF=dict(rampart=('cob','green'),feast=('cob','green'),den=('earth','gold'))
# ================================================================ far away
def wall_far():
    p=Flat(420,180,16);X,Y=p.X,p.Y;p.put(Y>104+12*np.sin(X/41.)+6*np.sin(X/15.+1),'steel',2.2);p.put(Y>124+7*np.sin(X/29.+2)+4*np.sin(X/12.),'steel',1.6)
    for x,h,w in((60,70,22),(88,92,16),(110,60,34),(300,84,18),(322,62,40)):
        p.r(x,150-h,w,h+30,'steel',2.8);[p.r(a,146-h,4,5,'steel',2.8) for a in range(x-1,x+w,7)];p.add(p.box(x,150-h,3,h),1);p.put(p.box(x+w//2-1,160-h,3,7),'steel',1)
    return loop(tone(p.bake(),("1c2750","26345f","313f70","3c4b80")))
def wall_mid():
    """the curtain wall going on into the dark, with the hole the demon king's army left"""
    p=Flat(520,180,17);q=p.q
    for x,w,h in((0,150,62),(214,120,56),(392,128,66)):
        k=p.box(x,170-h,w,h+10)&(p.Y>170-h+(14*np.clip((p.X-x-w+26)/26,0,1)+5*abs(np.sin(p.X/5.)))*(p.X>x+w-26));p.bricks(k,'stone',2.4,8,13,.4)
        for a in range(x+2,x+w-28,14): p.r(a,163-h,8,8,'stone',2.6)
    for x,h in((150,104),(334,92)): p.bricks(p.box(x,172-h,34,h+8),'stone',2.8,8,12,.4);[p.r(x-2+i*13,164-h,9,9,'stone',3) for i in range(3)];p.r(x+14,184-h,6,12,'stone',.8)
    p.bricks(p.Y>158+5*np.sin(p.X/21)+3*np.sin(p.X/7),'stone',1.9,7,13);return loop(tone(p.bake(),("121a38","19234a","232f5c","2e3c6b","3a4a7a")))
def wall_near():
    p=Flat(640,180,23);q=p.q
    for x,h in((70,104),(300,82),(540,118)):
        p.put(p.poly([(x-6,180),(x-3,176-h*.5),(x-1,176-h),(x+2,176-h*.5),(x+7,180)]),'dark',2)
        for i in range(9): a=q.uniform(-1.2,1.2);y=176-h*q.uniform(.4,.98);l=h*q.uniform(.18,.4);ex=x+np.sin(a)*l*1.3;ey=y-abs(np.cos(a))*l;p.put(p.line([(x,y),(ex,ey)],2),'dark',2);p.put(p.line([(ex,ey),(ex+np.sign(a)*l*.35,ey-l*.4)],1),'dark',2)
    for x in range(0,640,32): p.bush(x+int(q.integers(0,20)),177,int(q.integers(14,26)),int(q.integers(7,15)),'pine',1.8,False)
    return loop(tone(p.bake(),("0e1430","141c3e","1b264c","24325a")))
def den_sky():
    c=bands(320,180,"120c24 20122e 341a3a 4e2542 6e3444 904844 b06444",168,(160,150,.6,190),13,6);Y,X=np.mgrid[0:180,0:320];q=np.random.default_rng(8)
    for _ in range(40): c[q.integers(70),q.integers(320)]=hx("7c6484" if q.random()<.6 else "d8c0c8")
    for r,k in((15,"5c4458"),(12,"dccaba")): c[np.hypot(X-66,Y-38)<r]=hx(k)
    c[np.hypot(X-60,Y-35)<10]=hx("20122e")
    cloud(c,110,58,130,("2a1632","3c1f3c","522a42"),3);cloud(c,250,44,120,("28142e","381c38","4c2640"),8);cloud(c,200,92,160,("3c1f3a","5a2e42","7a4044"),5);return out(c)
def den_mid():
    """tents and palings all round, and little fires between them"""
    p=Flat(520,180,18);q=p.q
    for x in range(0,520,9): h=int(28+q.integers(0,9));p.put(p.poly([(x,180),(x,166-h),(x+4,160-h),(x+8,166-h),(x+8,180)]),'dark',2.4)
    for x,h,w in((40,58,30),(150,70,36),(262,52,28),(360,66,34),(460,56,30)):
        p.put(p.poly([(x-w,176),(x,176-h),(x+w,176)]),'dark',3.4);p.put(p.poly([(x,176-h),(x+w,176),(x+w*.3,176)]),'dark',2.8);p.put(p.line([(x-5,170-h),(x+3,180-h)],2),'dark',3);p.put(p.line([(x+5,170-h),(x-3,180-h)],2),'dark',3);p.put(p.poly([(x-7,176),(x,176-h*.5),(x+7,176)]),'dark',1)
    p.put(p.Y>166+2*np.sin(p.X/17),'dark',2);im=tone(p.bake(),("1c1024","2c1830","40223a","563040"));a=np.array(im)
    for x,y in((96,158),(208,154),(312,160),(412,156)):
        Y,X=np.mgrid[0:180,0:520]
        for r,k in((11,"7a3c3c"),(6,"c8703c"),(3,"ffd070")): m=(np.hypot(X-x,(Y-y)*1.1)<r);a[m]=hx(k)+(255,)
    return loop(Image.fromarray(a))
def den_near():
    p=Flat(640,180,24);q=p.q
    for x in(50,250,420,590):
        for i in range(5): a=x+i*8;h=int(q.integers(34,58));p.put(p.line([(a,180),(a+12,180-h)],3),'dark',2)
    for x in(150,340,520): p.put(p.line([(x,180),(x,86)],3),'dark',2);p.put(p.poly([(x+2,88),(x+28,94),(x+20,104),(x+26,118),(x+2,112)]),'dark',2.6)
    for x in range(0,640,30): p.bush(x+int(q.integers(0,20)),179,int(q.integers(14,24)),int(q.integers(6,11)),'dark',1.8,False)
    return loop(tone(p.bake(),("150b1c","1f1024","2b1630","3a1f38")))
# ================================================================ things
def torch(p,x,y,b): p.r(x-1,y+5,3,b-y-5,'dark',3,True);p.slab(x-4,y+3,9,3,'steel',3.4)
def merlon(p,x,b,w,h,n=0):
    """a length of wall with its teeth; n is how far it has crumbled on the right"""
    k=p.box(x,b-h,w,h)&(p.Y>b-h+n*np.clip((p.X-x-w*.45)/(w*.55),0,1)+(n>0)*4*abs(np.sin(p.X/4.)));t=np.zeros_like(k)
    for a in range(x,x+w-7,15): t|=p.box(a,b-h-8,9,8)&(p.X<x+w*(.45 if n else 1))
    k|=t;p.edge(k);p.bricks(k,'stone',2.7,8,14,.45)
def helm(p,x,b): sword(p,x,b+1,17,0,4);p.put(p.ell(x,b-21,4,3.6),'steel',3.6,True);p.r(x-3,b-21,7,1,'steel',1)
def rubble(p,x,b,n,r=4):
    for i in range(n): p.put(p.ell(x+i*r*1.5+p.q.uniform(-1,1),b-1,p.q.uniform(.5,1)*r,p.q.uniform(.45,.9)*r)&(p.Y<b+1),'stone',3.2+p.q.uniform(-.5,.7),True)
def pillar(p,x,b,top,ivy=True):
    p.post(x,top,18,b-top,'stone',2.6,True);p.bricks(p.box(x+1,top+1,16,b-top-1),'stone',2.6,11,17,.35);p.add(p.box(x,top,4,b-top),.9);p.add(p.box(x+13,top,5,b-top),-.9);p.slab(x-4,top,26,6,'stone',3.4);p.slab(x-3,b-7,24,7,'stone',3)
    if ivy: [p.put(p.ell(x+4+p.q.integers(0,9),top+10+i*6,p.q.integers(3,6),3.2),'pine',2.6+(i%2)*.7) for i in range(6)]
def tent(p,x,b,w,h,mat='dark'):
    k=p.poly([(x-w,b),(x,b-h),(x+w,b)]);p.edge(k);p.put(k,mat,3.6);p.add(k&(p.X>x+(p.Y-b+h)*w/h*.25),-1);p.add(k&((p.X-x+(p.Y-b)*.4).astype(int)%13==0),-.9);p.put(p.poly([(x-9,b),(x-1,b-h*.6),(x+8,b)]),'dark',.4)
    for s in(-1,1): p.put(p.line([(x+s*7,b-h-9),(x-s*3,b-h+5)],2),'wood',3,True)
    for i in range(3): p.r(x+w*.35+i*6,b-h*.32+i*4,4,4,'red',3+i%2)
def skull(p,x,y): p.put(p.ell(x,y,4,3.6),'plast',5.4,True);p.r(x-2,y+3,5,2,'plast',4.6,True);p.r(x-2,y,2,2,'dark',.3);p.r(x+1,y,2,2,'dark',.3)
def crate(p,x,b,s=14): p.slab(x,b-s,s,s,'wood',3);p.r(x+2,b-s+2,s-4,s-4,'wood',2.4);p.put(p.line([(x+2,b-s+2),(x+s-3,b-3)],2),'wood',3.8)
def barrel(p,x,b): p.post(x,b-20,13,20,'dark',2.9);p.r(x,b-15,13,2,'steel',4);p.r(x,b-6,13,2,'steel',4);p.put(p.ell(x+6,b-20,6,1.6),'dark',2)
def logs(p,x,b):
    for a,c in((-9,8),(9,-8),(-5,-6)): p.put(p.line([(x+a,b-1),(x+c,b-6)],3),'dark',3,True)
    for a in(-14,-8,9,15): p.put(p.ell(x+a,b-1,3,2.4),'stone',3,True)
def grain(p,x,b,n):
    for r in range(n):
        for i in range(n-r): sack(p,x+i*12+r*6,b-r*9)
# ================================================================ the pieces: p stands back in the dark, f in the light
def rampart_gate(p,f,b):
    """what is left of the gate: the portcullis bent outwards, both torches lit by somebody"""
    for x in(38,150): p.bricks(p.box(x,b-96,32,96),'stone',2.7,9,14,.45);p.edge(p.box(x,b-96,32,96));[p.bricks(p.box(x-2+i*13,b-104,10,9),'stone',3,8,10,.3) for i in range(3)];p.r(x+13,b-76,5,14,'dark',.4,True)
    k=p.box(70,b-92,80,92)&~p.arch(110,30,b-62,b);p.edge(k);p.bricks(k,'stone',2.5,9,14,.45)
    for i,x in enumerate(range(84,140,9)): p.put(p.line([(x,b-58),(x+(0 if i<2 else (i-1)*2),b-26-(i%3)*7)],2),'steel',3,True)
    p.put(p.box(82,b-46,56,2)&p.arch(110,29,b-62,b),'steel',3);p.cloth(46,b-58,16,34,'red',3.2,lambda a,c:p.shield(a,c,3,'steel'));f.shield(96,b-9,5,'blue');rubble(f,122,b,4)
def rampart_wall(p,f,b): merlon(p,6,b,208,66);[p.r(x,b-46,4,13,'dark',.4,True) for x in(34,176)];p.cloth(98,b-56,20,42,'blue',3,lambda a,c:p.shield(a,c,4,'steel'));barrel(f,148,b);stakes(f,24,b,3)
def rampart_breach(p,f,b): merlon(p,0,b,74,70,46);p.bricks(p.box(166,b-54,54,54)&(p.Y>b-54+26*np.clip((192-p.X)/26,0,1)),'stone',2.6,8,14,.45);rubble(f,52,b,3,5);rubble(f,70,154,9,5);rubble(f,162,b,4,4);sword(f,118,156,24,.24);f.shield(100,145,5,'red')
def rampart_tower(p,f,b):
    k=p.box(76,b-118,68,118);p.edge(k);p.bricks(k,'stone',2.8,9,14,.45);p.t-=k*np.clip((p.X-112)/18,0,1.4);[p.bricks(p.box(73+i*15,b-128,11,11),'stone',3.1,8,10,.3) for i in range(5)];p.slab(72,b-116,76,5,'stone',3.4);p.r(106,b-92,7,16,'dark',.4,True)
    p.put(p.arch(110,11,b-32,b),'dark',.5,True);[p.put(p.ell(80+p.q.integers(0,10),b-104+i*7,5,3.4),'pine',2.6+(i%2)*.7) for i in range(9)];crate(f,172,b);crate(f,186,b);crate(f,179,b-15,13)
def rampart_grave(p,f,b):
    """the watch that never came home, each under his own helmet"""
    for x in(52,84,136,168): f.put(f.ell(x,b,13,4)&(f.Y<b+1),'earth',3,True);helm(f,x,b)
    p.put(p.poly([(104,b),(107,b-40),(109,b-66),(112,b-40),(116,b)]),'dark',2.6,True)
    for a in((109,b-60,86,b-76),(109,b-52,134,b-72),(108,b-44,90,b-52),(110,b-64,122,b-84)): p.put(p.line([a[:2],a[2:]],2),'dark',2.8,True)
    f.shield(110,b-9,5,'blue')
def feast_arch(p,f,b):
    ring(p,110,44,b-106,b,2.6,8);pillar(p,32,b,18);pillar(p,170,b,46);p.cloth(33,b-104,16,42,'red',3.4,lambda a,c:p.shield(a,c,3,'steel'));p.cloth(171,b-96,16,42,'red',3.4,lambda a,c:p.shield(a,c,3,'steel'));barrel(f,76,b);rubble(f,140,b,4)
def feast_feast(p,f,b):
    """the supper they were called away from"""
    p.bricks(p.box(0,b-70,220,70)&(p.Y>b-66+8*abs(np.sin(p.X/23.))),'stone',2.1,9,15,.4);p.window(30,b-60,14,30,False,True,'stone');p.window(176,b-60,14,30,False,True,'stone')
    f.slab(66,b-13,88,4,'wood',3);[f.r(x,b-9,3,9,'wood',2.6,True) for x in(72,108,146)];[f.r(x,b-17,4,4,'gold',4,True) for x in(80,122)];f.put(f.ell(98,b-14,6,2),'steel',4.6,True);f.put(f.ell(138,b-14,5,2),'steel',4.6,True);f.slab(56,b-7,8,2,'wood',3);f.put(f.line([(164,b-2),(172,b-14)],3),'wood',3,True);skull(f,150,b-17)
def feast_stair(p,f,b): pillar(p,14,b,30);pillar(p,188,b,60);[p.cloth(x,54,16,46,m,3.4,lambda a,c:p.shield(a,c,3,'steel')) for x,m in((86,'blue'),(118,'blue'))];[f.slab(x,y,8,b-y,'cob',3.4) for x,y in((44,164),(52,158),(160,158),(168,164))];helm(f,76,152);helm(f,142,152)
def feast_rack(p,f,b):
    p.bricks(p.box(16,b-78,188,78),'stone',2.2,9,15,.4);p.edge(p.box(16,b-78,188,78));p.slab(12,b-82,196,5,'stone',3.2)
    for i,x in enumerate(range(40,186,18)): p.put(p.line([(x,b-20),(x+2,b-60)],2),'wood',3,True);p.put(p.poly([(x-1,b-60),(x+2,b-70),(x+5,b-60)]),'steel',4.4,True)
    p.slab(34,b-44,156,3,'dark',3);[p.shield(x,b-24,5,m) for x,m in((58,'red'),(110,'blue'),(162,'red'))];crate(f,20,b);[f.put(f.line([(186+i*6,b),(191+i*6,b-17)],1),'steel',5-(i%2),True) for i in range(3)]
def feast_roll(p,f,b):
    """where the watch hung their shields when they came off duty. Two rows of them, and one empty hook"""
    pillar(p,6,b,24);pillar(p,196,b,24,False);p.bricks(p.box(30,b-92,160,92),'stone',2.3,9,15,.4);p.edge(p.box(30,b-92,160,92));p.slab(26,b-96,168,5,'stone',3.4)
    for j,y in enumerate((b-74,b-50)):
        p.slab(42,y-9,136,2,'dark',3.4)
        for i in range(7):
            x=52+i*19
            if (j,i)==(1,4): p.r(x,y-7,1,5,'steel',5,True);continue
            p.shield(x,y,5,('blue','red')[(i+j)%2])
    f.slab(94,b-10,32,10,'cob',3.6);[f.r(x,b-15,2,5,'plast',6,True) for x in(99,110,119)]
def palings(p,x0,x1,b,h=40):
    for x in range(x0,x1,9): d=int(p.q.integers(0,8));k=p.poly([(x,b),(x,b-h-d),(x+4,b-h-d-8),(x+8,b-h-d),(x+8,b)]);p.edge(k);p.put(k,'dark',3+p.q.uniform(-.4,.5));p.add(k&(p.X<x+2),.9)
    p.slab(x0,b-h+8,x1-x0,3,'dark',3.6)
def den_tents(p,f,b): palings(p,0,220,b,30);tent(p,58,b,38,58,'wood');tent(p,164,b,34,50);barrel(f,102,b);skull(f,122,b-5);stakes(f,196,b,3)
def den_loot(p,f,b):
    """so this is where the grain went"""
    palings(p,0,60,b,38);palings(p,164,220,b,38);grain(f,68,b,6);cart(f,8,b,None);sack(f,20,b-16);sack(f,33,b-16);crate(f,150,b);crate(f,165,b,12);crate(f,155,b-15,12);[f.put(f.ell(146+i*3,b-1,2,1.3),'gold',5.2-(i%3)*.5) for i in range(18)]
def den_fire(p,f,b): palings(p,10,210,b,26);flag(p,34,b,62,'red',.04);flag(p,182,b,62,'red',-.04);logs(f,110,b);f.put(f.line([(92,b),(108,b-32)],2),'dark',3,True);f.put(f.line([(128,b),(112,b-32)],2),'dark',3,True);f.r(110,b-32,1,9,'steel',4);f.slab(76,b-7,10,7,'wood',3);f.slab(136,b-7,10,7,'wood',3)
def den_watch(p,f,b):
    for x in(82,132): p.post(x,b-104,5,104,'dark',3)
    for y in(b-30,b-66): p.put(p.line([(85,y),(134,y-22)],2),'dark',2.8,True)
    p.put(p.poly([(70,b-102),(110,b-126),(150,b-102)]),'wood',3,True);palings(p,0,70,b,34);palings(p,152,220,b,34);[skull(p,x,b-46) for x in(24,186)];barrel(f,166,b);rubble(f,28,b,3)
def den_cage(p,f,b):
    palings(p,0,220,b,28);f.slab(60,b-46,46,4,'dark',3.4);f.slab(60,b-5,46,5,'dark',3.4);[f.r(x,b-42,2,37,'dark',4,True) for x in range(62,106,8)];f.put(f.line([(106,b-5),(126,b-34)],3),'dark',3.4,True)      # broken open from inside
    tent(p,172,b,34,54,'red');[f.put(f.line([(x,b-1),(x+7,b-4)],1),'plast',5.6,True) for x in(126,138)];skull(f,148,b-5)
PIECE={k:v for k,v in globals().items() if k.split('_')[0] in AIR and callable(v)}
# ================================================================ laying them down
def planks(back,W,H,P,gy,L,air,hung):
    for x,y,w in P["platforms"]:
        s=Flat(W,H,x+y)
        if hung:
            for a in(x+6,x+w-8):
                for b in range(0,y,4): s.r(a+(b//4)%2,b,1,3,'steel',3.4)
            s.slab(x,y,w,6,'dark',3.3);[s.add(s.box(a,y+1,1,5),-1.8) for a in range(x+9,x+w,11)];s.r(x+5,y-1,2,8,'steel',4.4);s.r(x+w-9,y-1,2,8,'steel',4.4)
        else:
            for a in(x+5,x+w-8): s.post(a,y+4,4,gy(a)-y-4,'dark',2.8);s.put(s.line([(a+2,y+18),(a+(12 if a<x+w/2 else -8),y+6)],2),'dark',2.6,True)
            s.slab(x,y,w,6,'wood',2.9);[s.add(s.box(a,y+1,1,5),-1.4) for a in range(x+9,x+w,11)]
        back.alpha_composite(s.bake(L,-.35,air,WARM,4))
def floor(f,W,H,G,t,q):
    mat,grow=TURF[t];gy=lambda x:next((g[2] for g in G if g[0]<=x<g[1]),G[-1][2])
    for x0,x1,y in G:
        k=f.box(x0,y,x1-x0,H-y);f.edge(k)
        if t=="den":
            f.put(k,'earth',2.9);f.t-=k*np.clip((f.Y-y-6)/9,0,1.8)
            for _ in range((x1-x0)//5): x=int(q.integers(x0,x1-5));f.add(f.box(x,int(q.integers(y+6,H-1)),int(q.integers(2,6)),1)&k,q.choice([-.9,.9]))
            for x in range(x0,x1): n=2+int(q.integers(0,3));f.r(x,y,1,n,'dark',4.2+q.uniform(-.5,.5));f.r(x,y,1,1,'gold',3.2+q.uniform(-.5,.6))
            for x in range(x0+9,x1-9,31): f.put(f.ell(x+int(q.integers(0,9)),y+int(q.integers(10,18)),q.uniform(2,4),1.8),'stone',2.8,True)
        else: f.bricks(k,'stone',3.1,10,19,.5);f.t-=k*np.clip((f.Y-y-6)/7,0,2.4);f.slab(x0,y,x1-x0,4,mat,4.6,False);[f.add(f.box(x,y,1,4),-2.2) for x in range(x0+8,x1-6,21)]
        for _ in range((x1-x0)//(22 if t!="den" else 16)):
            x=int(q.integers(x0,max(x0+1,x1-14)));w=int(q.integers(5,17))
            for a in range(x,min(x+w,x1)): d=2+int(q.integers(0,3));f.r(a,y,1,d,grow,3.5);f.r(a,y,1,1,grow,4.8);(f.r(a,y-int(q.integers(1,4)),1,3,grow,4.2) if q.random()<.3 else None)
    return gy
def piece(name,P,W,H):
    t=name.split('_')[0];G=P["ground"];b=G[0][2];sd=sum(map(ord,name));L=[(x,y,(70,120)[len(o)>0],1.25,1) for x,y,*o in P.get("lights",[])];p=Flat(W,H,sd);f=Flat(W,H,sd+1);PIECE[name](p,f,b);gy=floor(f,W,H,G,t,f.q)
    for x,y,*o in P.get("lights",[]): o or torch(f,x,y,gy(x))
    back=p.bake([(x,y,r,k*.9,w) for x,y,r,k,w in L],-.8,BACK[t],(1.35,.92,.62),4,back=.5);planks(back,W,H,P,gy,L,AIR[t],t=="feast");back.alpha_composite(f.bake(L,-.35,AIR[t],WARM,4));return back
def seat(R):
    """the goblin king's own yard: everything they carried off, heaped up, and a chair on top of it"""
    W,H=R["w"],R["h"];g=R["ground"][0][2];L=[(x,y,(80,130)[len(o)>0],1.25,1) for x,y,*o in R["lights"]];p=Flat(W,H,61);f=Flat(W,H,62);c=W//2;palings(p,0,W,g,40)
    for x in(16,W-52): k=p.box(x,g-104,36,104);p.edge(k);p.bricks(k,'stone',2.6,9,14,.45);[p.bricks(p.box(x-2+i*14,g-112,11,9),'stone',3,8,10,.3) for i in range(3)]
    tent(p,104,g,36,54,'wood');tent(p,W-104,g,36,54,'wood')
    for i,n in enumerate((8,6,4)):                                                          # the heap
        for j in range(n): (sack if (i+j)%3 else lambda q,x,b:crate(q,x-6,b,12))(p,c-n*7+j*14+7,g-i*11)
    p.slab(c-30,g-38,60,5,'wood',3.4);k=p.poly([(c-15,g-38),(c-17,g-80),(c-8,g-88),(c,g-94),(c+8,g-88),(c+17,g-80),(c+15,g-38)]);p.edge(k);p.put(k,'red',2.8);p.add(k&(p.X<c-9),.8);p.add(k&(p.X>c+8),-.9)
    for s in(-1,1): p.post(c+s*16-2,g-82,4,46,'gold',3);p.put(p.ell(c+s*16,g-84,3.4,3.4),'gold',4,True);p.slab(c+s*17-6,g-54,12,4,'gold',3.4)
    skull(p,c,g-90);[p.put(p.ell(c+x,g-41-abs(x)%3,2.4,1.6),'gold',5.4,True) for x in(-24,-20,21,25)];p.cloth(c-70,g-92,18,46,'red',3.2);p.cloth(c+52,g-92,18,46,'red',3.2)
    gy=floor(f,W,H,R["ground"],"den",f.q)
    for x,y,*o in R["lights"]: logs(f,x,g) if o else torch(f,x,y,g)
    for x in(40,W-48): skull(f,x,g-5)
    back=p.bake([(x,y,r,k*.9,w) for x,y,r,k,w in L],-.7,BACK["den"],(1.35,.92,.62),4,back=.4);planks(back,W,H,R,gy,L,AIR["den"],False);back.alpha_composite(f.bake(L,-.3,AIR["den"],WARM,4));return back
def market(R,night):
    """the merchant's wagon, unhitched for the night, everything he has on the tailboard"""
    W,H=R["w"],R["h"];g=R["ground"][0][2];L=[(x,y,(74,120)[len(o)>0],1.3,1) for x,y,*o in R["lights"]];p=Flat(W,H,71+night);f=Flat(W,H,73+night);t="rampart" if night else "den"
    if night: merlon(p,0,g,150,72,40);merlon(p,280,g,120,64)
    else: p.tree(26,g,74,'gold',2.4);p.tree(372,g,84,'gold',2.4);[p.post(x,g-14,3,14,'wood',2.6) for x in range(250,360,14)];p.slab(250,g-11,102,2,'wood',3)
    k=p.poly([(36,g-24),(36,g-58),(46,g-68),(100,g-68),(110,g-58),(110,g-24)]);p.edge(k);p.put(k,'plast',4.4);p.add(k&(p.X>96),-1);[p.add(k&(p.X==x),-1.2) for x in(54,73,92)];p.put(k&(p.Y>g-34),'red',3.4);p.slab(32,g-26,84,9,'wood',3);wheel(p,50,g-9,9);wheel(p,96,g-9,9)
    f.slab(112,g-4,140,4,'wood',2.8);[f.add(f.box(x,g-4,1,4),-1.3) for x in range(122,250,12)];barrel(f,18,g);crate(f,264,g);sack(f,288,g);sack(f,300,g)
    p.post(118,g-66,3,66,'wood',2.8);p.post(246,g-66,3,66,'wood',2.8)
    for i,x in enumerate(range(112,256,12)): k=p.box(x,g-74,12,12+(x//12%2)*0)|p.ell(x+6,g-62,6,4);p.put(k,'red' if i%2 else 'plast',3.4 if i%2 else 4.8);p.edge(k&(p.Y>g-62))
    gy=floor(f,W,H,R["ground"],t,f.q)
    for x,y,*o in R["lights"]:
        if o: logs(f,x,g)
        else: p.r(x,g-66,1,y-g+62,'steel',3);p.r(x-2,y-3,5,7,'steel',2,True);p.r(x-3,y-4,7,2,'steel',3.4)
    air=AIR["rampart"] if night else (1.0,.80,.92);back=p.bake(L,-.5,BACK["rampart"] if night else (.98,.76,.86),WARM,4,back=.35);back.alpha_composite(f.bake(L,-.35,air,WARM,4));return back
def front(t):
    p=Flat(1100,180,54+len(t));q=p.q
    for x in range(1100):
        d=.5+.5*np.sin(x/54.+len(t));h=(3+15*max(0,d-.45))*q.uniform(.5,1)
        if q.random()<.4: p.put(p.line([(x,180),(x+q.uniform(-3,3),180-h)],1),'steel',1)
    for x in(230,820):
        if t=="den": [p.put(p.line([(x+i*9,180),(x+i*9+12,152-i%2*5)],3),'steel',1) for i in range(5)]
        else: [p.put(p.ell(x+i*9,181,9,q.uniform(6,13)),'steel',1) for i in range(5)]
    a=np.array(p.bake());m=a[...,3]>0;a[m,:3]=hx(dict(rampart="090b1a",den="120812")[t]);return Image.fromarray(a)
def everything():
    D=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/../data/rooms.json"));O=dict(bg_rampart_0=keep.sky(),bg_rampart_1=wall_far(),bg_rampart_2=wall_mid(),bg_rampart_3=wall_near(),bg_den_0=den_sky(),bg_den_1=loop(tone(keep.far().crop((0,0,420,180)),("20122e","2c1836","3a2040","4a2a48"))),bg_den_2=den_mid(),bg_den_3=den_near(),fg_rampart=front("rampart"),fg_den=front("den"))
    for t in AIR:
        for k,P in D[t]["pieces"].items(): O[f"pc_{t}_{k}"]=piece(f"{t}_{k}",P,D[t]["piece"],D[t]["h"])
    O["room_goblin"]=seat(D["goblin"]);O["room_shop"]=market(D["shop"],0);O["room_rest"]=market(D["rest"],1);return O
