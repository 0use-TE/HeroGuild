"""Green Leaf Plains, the three rooms before the slime king: the farm in the late afternoon, the mill as the sun goes down, the old battlefield under a red sky.
A room is not one picture. It is laid together from pieces (data/rooms.json) whose ground is the same height at both ends, so any piece fits beside any other, turned either way.
Painted like field.py: big calm shapes far away, black lines only on what stands in the light."""
import json,os
import numpy as np
from PIL import Image
import things
from things import beam,rope
from film import Flat,bands,cloud,hx
from keep import out,tone,loop
from field import sword,goo
AIR=dict(farm=(1.04,1.0,.90),mill=(1.05,.92,.82),war=(1.0,.80,.86))
WARM=(1.2,1.0,.8)
# ================================================================ far away
def disc(c,x,y,rs):
    Y,X=np.mgrid[0:180,0:320]
    for r,k in rs: c[np.hypot(X-x,Y-y)<r]=hx(k)
def sky(t):
    if t=="farm":
        c=bands(320,180,"4c86b4 6a9ec0 8cb6c8 b0cac4 d2d8b8 ecdca8 f6e4b4",150,(250,96,.4,190),5,5);disc(c,250,74,((19,"f6e4a8"),(14,"fdf3c8")))
        cloud(c,70,48,120,("a8c0c4","ccd4c4","eee6cc"),3);cloud(c,196,66,90,("b4c4bc","d6d8bc","f2e8c8"),8);cloud(c,300,40,80,("a8c0c4","ccd4c4","eee6cc"),5);cloud(c,120,98,130,("c4c8ac","e0d8ac","f4e6bc"),12)
    elif t=="mill":
        c=bands(320,180,"44508c 5e629a 80749e a4869c c89a92 e4b084 f4cc8c",150,(92,112,.5,190),7,5);disc(c,92,106,((27,"f4c480"),(21,"f8dc98"),(15,"fdf3c8")))
        cloud(c,220,44,130,("5c5c90","80709a","a4889c"),3);cloud(c,60,62,100,("80709a","a88498","cc9c90"),8);cloud(c,170,88,140,("a07c94","c49490","e0ac8c"),5);cloud(c,290,102,90,("b0848c","d09c88","e8b484"),12)
    else:
        c=bands(320,180,"2c2450 44305e 643a66 884868 ac5866 cc6c5c e48c5c f0b070",150,(160,130,.5,190),11,5);disc(c,160,126,((32,"ec9c64"),(25,"f4b87c"),(18,"fce0a0")))
        cloud(c,60,54,140,("4a3060","683c68","8a4c6c"),3);cloud(c,262,42,110,("402c5c","5c3866","7c4468"),8);cloud(c,230,86,150,("7c4468","a4566a","c46c64"),5);cloud(c,80,98,120,("8a4c68","b05e66","d07a62"),12)
    return out(c)
FAR=dict(farm=("6a92a0","84a69c","a2b896"),mill=("5c5684","766a8c","968092"),war=("4c3058","623c60","7e4a64"))
MID=dict(farm=("5a7850","78924e","9cac56","c0c068"),mill=("4c4c60","6a5e62","907464","b48e68"),war=("3a2648","502e4c","6c3c50","8c5054"))
NEAR=dict(farm=("34543c","426444","56784a","6e8c50"),mill=("3a2e44","503c4a","6c4e4c","84624e"),war=("241832","322040","442a48","58344c"))
def far(t):
    p=Flat(420,180,6);X,Y=p.X,p.Y;p.put(Y>108+10*np.sin(X/39.)+5*np.sin(X/14.+1),'violet',4);p.put(Y>124+7*np.sin(X/29.+2)+3*np.sin(X/11.),'violet',3)
    if t=="farm":                                                                            # the town they came from, small on its hill
        for x,h in((90,12),(101,18),(112,11),(122,15),(134,10)): y=int(116+4*np.sin(x/20.));p.r(x,y-h,9,h+12,'violet',2.3);p.put(p.poly([(x-1,y-h),(x+4,y-h-7),(x+10,y-h)]),'violet',2)
        p.r(110,84,6,34,'violet',2.3);p.put(p.poly([(108,84),(113,72),(118,84)]),'violet',2)
    if t=="mill":
        for x,s in((70,1),(250,.75),(330,.6)): mill_far(p,x,int(122-4*s),s)
    if t=="war":
        for x in(120,140): p.put(p.line([(x,134),(x+(4 if x<130 else -4),84)],3),'violet',2.2)
        for y in(94,106,118): p.put(p.line([(122,y),(139,y+(3 if y==106 else 0))],2),'violet',2.2)
        for x,h in((250,30),(262,42),(288,26),(310,36)): p.r(x,130-h,13,h,'violet',2.3);[p.r(x+a,127-h,3,4,'violet',2.3) for a in(0,5,10)]
    return loop(tone(p.bake(),FAR[t]))
def mill_far(p,x,y,s):
    p.put(p.poly([(x-9*s,y+8),(x-6*s,y-22*s),(x+6*s,y-22*s),(x+9*s,y+8)]),'violet',2.4);p.put(p.poly([(x-8*s,y-21*s),(x,y-31*s),(x+8*s,y-21*s)]),'violet',2)
    for a in(.5,2.07,3.64,5.21): p.put(p.line([(x,y-22*s),(x+np.cos(a)*22*s,y-22*s+np.sin(a)*22*s)],2),'violet',2)
def mid(t):
    p=Flat(520,180,12);X,Y=p.X,p.Y;q=p.q;h=lambda x:132+7*np.sin(x/47.)+3*np.sin(x/19.+1);p.put(Y>h(X),'gold',2.4)
    p.add((Y>h(X))&(np.sin((Y-h(X))*.8+X*.03)>.3),.9);p.add((Y>h(X))&(Y<h(X)+2),1.3)
    if t!="war":
        for x in(40,150,262,390,470):
            for i in range(4): a=x+int(q.integers(-16,18));p.bush(a,int(h(a))+2,int(q.integers(7,12)),int(q.integers(7,11)),'gold',1.8,False)
        for x in(96,330): y=int(h(x));p.r(x,y-9,18,12,'gold',3.2);p.put(p.poly([(x-3,y-8),(x+4,y-17),(x+14,y-17),(x+21,y-8)]),'gold',1.4)
    else:
        for x,l,a in((60,34,.18),(74,26,-.1),(130,30,.1),(210,38,-.16),(330,30,.22),(346,40,.05),(420,28,-.24),(450,32,-.2)):
            y=int(h(x)+6);p.put(p.line([(x,y),(x+l*a,y-l)],2),'gold',1.2);p.put(p.poly([(x+l*a-3,y-l),(x+l*a,y-l-8),(x+l*a+3,y-l)]),'gold',1.6)
        for x in(205,415): p.put(p.poly([(x-6,104),(x+14,108),(x+10,116),(x+15,124),(x-3,120)]),'gold',1.4)
    return loop(tone(p.bake(),MID[t]))
def near(t):
    p=Flat(640,180,21);q=p.q
    if t=="war":
        for x,h in((60,70),(280,92),(520,78)):
            p.put(p.poly([(x-5,180),(x-3,176-h*.5),(x-1,176-h),(x+2,176-h*.5),(x+6,180)]),'dark',2)
            for i in range(7): a=q.uniform(-1.2,1.2);y=176-h*q.uniform(.45,.98);l=h*q.uniform(.18,.4);ex=x+np.sin(a)*l*1.3;ey=y-abs(np.cos(a))*l;p.put(p.line([(x,y),(ex,ey)],2),'dark',2);p.put(p.line([(ex,ey),(ex+np.sign(a)*l*.3,ey-l*.4)],1),'dark',2)
    else:
        for x,h in((50,52),(86,40),(236,60),(410,46),(446,58),(590,42)): p.r(x-2,176-h//2,4,h//2+4,'green',1);p.bush(x,176-int(h*.68),int(h*.42),int(h*.34),'green',2.6,False)
    for x in range(0,640,30): p.bush(x+int(q.integers(0,20)),177,int(q.integers(14,26)),int(q.integers(7,14)),'green',2,False)
    return loop(tone(p.bake(),NEAR[t]))
# ================================================================ things
def wheat(p,x0,x1,b,h,lean=0,d=.7):
    q=p.q
    for x in range(int(x0),int(x1)):
        if q.random()<d: H=h*q.uniform(.7,1.1);p.put(p.line([(x,b),(x+lean*H,b-H)],1),'gold',2.4+q.uniform(-.4,1));p.put(p.box(int(x+lean*H)-1,int(b-H)-3,2,4),'gold',4+q.uniform(-.5,.8))
def fence(p,x0,x1,b,gap=()):
    for i,x in enumerate(range(x0,x1,13)):
        if i in gap: p.put(p.line([(x,b),(x+7,b-6)],3),'wood',2.8,True)
        else: p.post(x,b-15,3,15,'wood',3)
    for y in(b-12,b-6):
        for i,x in enumerate(range(x0,x1-13,13)):
            if i not in gap: p.slab(x+3,y,10,2,'wood',3.4)
def stack(p,x,b,r=15):
    k=p.ell(x,b,r,r*1.15)&(p.Y<b);p.edge(k);p.put(k,'gold',3.4);p.add(k&(p.X<x-r*.2),.8);p.add(k&(p.X>x+r*.45),-1)
    for _ in range(r*2): a,y=x+p.q.uniform(-r,r),b-p.q.uniform(0,r);p.add(p.line([(a,y),(a+2,y+4)])&k,p.q.choice([-.9,.9]))
def wheel(p,x,y,r=8):
    p.put(p.ell(x,y,r,r)&~p.ell(x,y,r-2.4,r-2.4),'dark',3.6,True)
    for a in range(4): c,s=np.cos(a*.785)*(r-2),np.sin(a*.785)*(r-2);p.put(p.line([(x-c,y-s),(x+c,y+s)],1),'dark',3.2)
def cart(p,x,b,load='gold'):
    if load=='gold': k=p.ell(x+20,b-16,19,11)&(p.Y<b-14);p.edge(k);p.put(k,'gold',3.6);p.add(k&(p.X<x+14),.7)
    p.slab(x,b-16,40,8,'wood',3);[p.add(p.box(x+i*8,b-15,1,7),-1.3) for i in range(1,5)];p.put(p.line([(x+40,b-11),(x+55,b-2)],2),'wood',2.8,True);wheel(p,x+12,b-7,7);wheel(p,x+30,b-7,7)
def sack(p,x,b,open_=False):
    k=p.ell(x,b-5,6,5.6)&(p.Y<b);p.put(k,'plast',3.6,True);p.add(k&(p.X<x-1),.9);p.add(k&(p.X>x+3),-.9);p.r(x-1,b-13,3,3,'plast',3,True)
    if open_: [p.put(p.ell(x+8+i*2.4,b-1,2,1.6),'gold',5.4-(i%2)) for i in range(5)]
def house(p,x,b,w=54,h=30,roof='red'):
    p.edge(p.box(x,b-h,w,h));p.put(p.box(x,b-h,w,h),'plast',4);p.add(p.box(x+w-9,b-h,9,h),-.9);p.r(x,b-5,w,5,'stone',3)
    for a in(x,x+w//2-1,x+w-3): p.r(a,b-h,3,h-4,'dark',3)
    p.r(x,b-h+13,w,2,'dark',3);k=p.poly([(x-6,b-h+1),(x+7,b-h-22),(x+w-7,b-h-22),(x+w+6,b-h+1)]);p.edge(k);p.tiles(k,roof,3.4)
    p.window(x+8,b-h+6,8,9);p.r(x+w-18,b-20,10,20,'wood',2.6,True);[p.add(p.box(x+w-18+i*3,b-20,1,20),-1) for i in(1,2)];p.r(x+w-11,b-10,1,2,'gold',5);p.r(x+11,b-h-28,7,11,'stone',3.4,True)
def crow(p,x,b):
    """a scarecrow in somebody's old coat: sacking head, straw at every opening, a crow that is not impressed"""
    q=p.q;straw=lambda pts:[p.put(p.line([u,v],1),'gold',t) for u,v,t in pts]
    p.post(x-1,b-20,3,21,'wood',3);p.put(p.line([(x-19,b-29),(x+19,b-32)],2),'wood',3.2,True)                     # the pole, and a crossbar that has slipped
    for s_,y in((-1,b-29),(1,b-32)):                                                                             # straw hands
        X=x+s_*17;k=np.zeros((p.h,p.w),bool)
        for d in(-4,-2,0,2,4): k|=p.line([(X,y),(X+s_*(6-abs(d)//2),y+d)],1)
        p.edge(k);straw([((X,y),(X+s_*(6-abs(d)//2),y+d),5.4-(d>0)*1.2) for d in(-4,-2,0,2,4)])
    k=p.poly([(x-5,b-33),(x-17,b-32),(x-18,b-25),(x-7,b-24)])|p.poly([(x+5,b-34),(x+17,b-35),(x+18,b-28),(x+7,b-25)]);p.edge(k);p.put(k,'blue',3.2)   # sleeves
    p.add(k&(p.Y<b-31),1);p.add(k&(p.Y>b-27),-1);[p.add(p.box(a,b-34,1,9)&k,-1.2) for a in(x-13,x+12)]
    hem=b-11+np.array([0,2,3,1,-1,1,3,2,0,-2,0,2])[(p.X-x)%12];c=p.poly([(x-7,b-34),(x+7,b-34),(x+8,b-22),(x+11,b-6),(x-11,b-6),(x-8,b-22)])&(p.Y<hem)     # the coat, torn along the hem
    for i in range(-8,10,3): straw([((x+i,b-12),(x+i+int(q.integers(-1,2)),b-5),3.6+(i%2))])
    p.edge(c);p.put(c,'blue',3.4);p.add(c&(p.X<x-4),.9);p.add(c&(p.X>x+4),-1);[p.add(c&(p.X==x+int(o))&(p.Y>b-20),-1.1) for o in(-6,-2,5)]
    v=p.poly([(x-3,b-34),(x+4,b-34),(x,b-24)]);p.put(v&c,'plast',2.8);p.put(p.line([(x,b-24),(x,b-12)],1)&c,'blue',1.4)                      # shirt, and where it buttons
    [p.r(x+2,y,1,1,'gold',5.6) for y in(b-21,b-17)]
    p.r(x-10,b-21,21,2,'wood',4.6);p.r(x-10,b-20,21,1,'wood',2.6);p.r(x-2,b-22,3,3,'wood',5.4);p.put(p.line([(x-2,b-19),(x-4,b-15)],1),'wood',4.8)          # a rope for a belt
    p.r(x+4,b-17,4,4,'red',3.8);p.r(x+4,b-17,4,1,'red',4.8);[p.r(x+i,j,1,1,'gold',5) for i,j in((3,b-16),(8,b-14),(5,b-13))]                  # a patch with its stitches
    h=p.ell(x,b-40,6.4,6.2);p.edge(h);p.put(h,'plast',4.2);p.add(h&(p.X<x-2),.8);p.add(h&((p.X>x+3)|(p.Y>b-37)),-.9)                              # head
    for d in(-3,-1,1,3): straw([((x+d,b-35),(x+d*1.7,b-31),5-(d>0))])
    p.r(x-5,b-35,11,2,'red',3.6);p.r(x-5,b-34,11,1,'red',2.6);p.put(p.poly([(x+3,b-34),(x+8,b-29),(x+4,b-29)]),'red',3.2,True)                                # scarf
    for i,j in((0,0),(1,1),(1,0),(0,1)): p.r(x-4+i,b-42+j,1,1,'dark',.4)
    p.r(x+2,b-42,2,2,'dark',.4);p.r(x-4,b-42,1,1,'plast',6.6);p.r(x+2,b-42,1,1,'plast',6.6)                                                       # button eyes
    p.r(x-3,b-38,7,1,'dark',1.4);[p.r(x+i,b-39,1,3,'dark',2) for i in(-2,0,2)]                                                                    # a sewn-up smile
    for d in(-1,1): straw([((x+d*6,b-44),(x+d*8,b-38),5.2),((x+d*5,b-44),(x+d*6,b-39),4.2)])
    k=p.poly([(x-12,b-47),(x+12,b-49),(x+11,b-46),(x-11,b-44)]);k|=p.poly([(x-6,b-47),(x-5,b-54),(x-1,b-59),(x+6,b-61),(x+4,b-56),(x+7,b-48)]);p.edge(k);p.put(k,'wood',3.6)   # the hat, bent at the tip
    p.add(k&(p.X<x-1)&(p.Y<b-48),.9);p.add(k&(p.X>x+3),-.9);p.add(k&(p.Y>=b-45),-.9);p.put(k&p.poly([(x-6,b-50),(x+7,b-52),(x+7,b-49),(x-6,b-48)]),'red',3);p.r(x-3,b-54,2,2,'gold',4.4)
    X,Y=x-13,b-37;k=p.ell(X,Y,4.2,2.8)|p.ell(X-3,Y-3,2.4,2.3)|p.poly([(X+2,Y-1),(X+8,Y+2),(X+3,Y+2)]);p.edge(k);p.put(k,'steel',1.4);p.add(k&(p.Y<Y-1),.9)          # the crow
    p.r(X-7,Y-3,2,1,'gold',4.6,True);p.r(X-4,Y-4,1,1,'steel',7);p.r(X-1,Y+3,1,2,'gold',3.6);p.r(X+1,Y+3,1,2,'gold',3.6)
def feet(p,x,b,n=6):
    for i in range(n): p.put(p.ell(x+i*9,b+2+(i%2)*2,2.4,1),'earth',1);p.put(p.box(x+i*9+2,b+1+(i%2)*2,2,1),'earth',1)
def stakes(p,x,b,n=4):
    for i in range(n): p.put(p.line([(x+i*6,b),(x+i*6+8,b-16)],2),'wood',3-(i%2)*.5,True)
def flag(p,x,b,h=44,mat='red',lean=0):
    p.put(p.line([(x,b),(x+lean*h,b-h)],2),'wood',2.8,True);X,y=x+lean*h,b-h;k=p.poly([(X+2,y+1),(X+24,y+4),(X+19,y+9),(X+24,y+15),(X+15,y+14),(X+13,y+20),(X+8,y+15),(X+2,y+17)]);p.put(k,mat,3.4,True);p.add(k&((p.X-int(X))%7<2),-.8)
def wall(p,x,b,w,h,seed=0):
    k=p.box(x,b-h,w,h)&(p.Y>b-h+6*np.sin((p.X+seed)/6.)+7*abs(np.sin((p.X+seed)/17.)));p.edge(k);p.bricks(k,'stone',3,7,13,.5)
# ================================================================ the pieces
def farm_house(p,f,b): house(p,18,b);fence(p,92,206,b,(6,));wheat(p,150,216,b,15,.05);stack(f,128,b,12);sack(f,86,b);sack(f,98,b)
def farm_ring(p,f,b):
    """something heavy and round has sat in the wheat"""
    wheat(p,0,44,b,28,-.35);wheat(p,176,220,b,28,.35)
    for x in range(42,180,2): p.put(p.line([(x,b-1),(x+(9 if x>110 else -9),b-3-p.q.integers(0,3))],1),'gold',3+p.q.uniform(-.6,1.2))
    crow(f,186,b);goo(f,104,b,22,f.q);goo(f,150,b,9,f.q);goo(f,64,b,7,f.q)
def farm_hill(p,f,b): wheat(p,56,164,152,24,.08,.85);fence(p,0,52,b);p.tree(190,b,54,'green',3);stack(f,34,b,11)
def farm_cart(p,f,b): wheat(p,0,70,b,22,.1);fence(p,110,220,b);cart(f,82,b);stack(f,180,b,17);stack(f,156,b,11)
def farm_brook(p,f,b):
    wheat(p,0,56,b,20,.1);wheat(p,166,220,b,20,-.1);k=f.box(70,184,80,4);f.put(k,'blue',4.6);[f.put(f.box(int(f.q.integers(72,140)),int(f.q.integers(184,188)),int(f.q.integers(4,9)),1),'blue',6.4) for _ in range(8)]
    for x in(66,74,146,153): [p.put(p.line([(x+i*2,186),(x+i*2+f.q.integers(-2,3),160+i*4)],1),'green',3.6) for i in range(4)]
def mill_tower(p,f,b):
    x=110;k=p.poly([(x-23,b),(x-15,b-68),(x+15,b-68),(x+23,b)]);p.edge(k);p.put(k,'plast',4);p.t-=k*np.clip((p.X-x-3)/9,0,1.6);p.add(k&(p.Y%11==0),-.5);p.bricks(k&(p.Y>b-12),'stone',3.2,5,9);r=p.poly([(x-20,b-67),(x,b-92),(x+20,b-67)]);p.edge(r);p.tiles(r,'red',3.2)
    p.window(x-4,b-50,8,10);p.r(x-7,b-24,14,24,'wood',2.6,True);[p.add(p.box(x-7+i*4,b-24,1,24),-1) for i in(1,2,3)];p.r(x+4,b-12,1,3,'gold',5);sack(f,146,b);sack(f,158,b);sack(f,152,b-9);fence(p,4,70,b);fence(p,172,216,b)
def mill_store(p,f,b):
    """the granary, forced open: planks on the ground, the grain walking away"""
    x=44;p.edge(p.box(x,b-48,86,48));p.planks(p.box(x,b-48,86,48),'wood',2.9,7);k=p.poly([(x-8,b-47),(x+16,b-76),(x+70,b-76),(x+94,b-47)]);p.edge(k);p.tiles(k,'gold',2.4,5,7)
    for a in(x,x+82): p.post(a,b-48,4,48,'dark',3)
    d=p.poly([(x+28,b),(x+28,b-31),(x+35,b-35),(x+55,b-33),(x+59,b-26),(x+58,b)]);p.put(d,'dark',.6,True)
    for a,y in((x+33,b-7),(x+43,b-6),(x+52,b-8)): p.put(p.ell(a,y+2,7,6)&(p.Y<b),'gold',2.6)
    p.put(p.line([(x+26,b-1),(x+17,b-30)],4),'wood',3.4,True);f.put(f.line([(x+60,b-1),(x+82,b-5)],3),'wood',3.6,True)
    for i in range(26): f.put(f.ell(x+62+i*3.2,b-1,1.8,1.2),'gold',5.2-(i%3)*.5)
    sack(f,x+100,b,True);sack(f,24,b);feet(f,150,b,7)
def mill_hill(p,f,b): wheat(p,60,160,150,16,.1,.6);p.tree(30,b,64,'gold',2.8);fence(p,164,218,b,(2,));sack(f,182,b,True);stack(f,14,b,11)
def mill_cart(p,f,b): fence(p,0,76,b,(3,4));p.tree(186,b,58,'gold',2.6);cart(f,84,b,None);sack(f,98,b-16);sack(f,111,b-16);sack(f,150,b,True);feet(f,166,b,5)
def mill_yard(p,f,b): wheat(p,0,60,b,20,.08);fence(p,60,166,b);wheat(p,166,220,b,20,-.08);stack(f,58,b,14);sack(f,132,b);sack(f,144,b);f.slab(100,b-12,16,12,'wood',3);f.put(f.line([(101,b-11),(114,b-2)],2),'wood',4)
def war_blade(p,f,b):
    """the sword nobody has moved in a hundred years, broken, taller than a man"""
    for a in((46,20,.2),(170,22,-.24)): sword(p,a[0],b+2,a[1],a[2])
    things.relic(f,108,b);f.shield(70,b-9,5,'blue');f.shield(152,b-9,5,'red')
def war_engine(p,f,b):
    things.engine(p,82,b)
    for x,r in((156,6),(168,5),(161,4)): f.put(f.ell(x,b-r+1,r,r)&(f.Y<b),'stone',3.4,True)
    sword(f,24,b+2,24,.2);stakes(f,186,b,4)
def war_trench(p,f,b): flag(p,30,b,48,'red',.06);stakes(p,176,b,5);[p.planks(p.box(74,186-22,72,22),'dark',2.4,8)];sword(f,92,190,22,-.3);f.shield(126,177,5,'red');sword(f,196,b+2,20,.2)
def war_wall(p,f,b): wall(p,10,b,60,52);wall(p,146,b,66,40,9);k=p.arch(36,8,b-32,b);p.put(k&(p.Y<b),'dark',.8,True);sword(f,88,b+2,24,-.2);f.shield(128,b-9,5,'blue');[f.put(f.ell(x,b-2,3.6,3),'stone',3.4,True) for x in(74,80,140)]
def war_camp(p,f,b):
    things.tent(p,56,b,34,42,'plast',2.8,'blue');flag(p,190,b,46,'blue',-.08)
    f.slab(104,b-12,24,3,'wood',3);f.r(108,b-9,2,9,'wood',2.6,True);f.r(122,b-9,2,9,'wood',2.6,True);k=f.ell(116,b-15,4.6,4.6)&(f.Y<b-12);f.edge(k);f.put(k,'steel',3.8);f.add(k&(f.X<115),1.4);f.add(k&(f.X>118),-1.2);f.r(113,b-15,3,1,'dark',.5);f.r(117,b-15,3,1,'dark',.5);sword(f,150,b+2,24,.24);sword(f,162,b+2,18,-.2);f.shield(96,b-9,5,'red')
PIECE={k:v for k,v in globals().items() if k.split('_')[0] in AIR and callable(v)}
TURF=dict(farm=('green',4.2,'gold'),mill=('green',3.4,'gold'),war=('gold',2.8,'dark'))
def piece(name,P,W,H,up=0):
    t=name.split('_')[0];G=P["ground"];b=G[0][2];sd=sum(map(ord,name));mat,tn,dry=TURF[t]
    p=Flat(W,H,sd);f=Flat(W,H,sd+1);q=f.q;PIECE[name](p,f,b);gy=lambda x:next((g[2] for g in G if g[0]<=x<g[1]),b)
    back=p.bake((),-.25,AIR[t],WARM,4,back=.45)
    k=np.zeros((H,W),bool)
    for x0,x1,y in G: k|=f.box(x0,y,x1-x0,H-y)
    top=np.array([gy(x) for x in range(W)])[None,:];d=f.Y-np.maximum(top,b);f.edge(k);f.put(k,'earth',3.4 if t!='war' else 2.9);f.t-=k*np.clip((d-6)/9,0,1.8)
    for _ in range(W//5): x=int(q.integers(0,W-6));y=int(q.integers(gy(x)+6,H-1));f.add(f.box(x,y,int(q.integers(2,6)),1)&k,q.choice([-.9,.9]))
    for x in range(9,W-9,31): x0=x+int(q.integers(0,10));y=gy(x0)+int(q.integers(9,18));(f.put(f.ell(x0,y,q.uniform(2,4),1.8),'stone',3,True) if y<H-3 and gy(x0-5)==gy(x0+5) else None)
    for x in range(W):
        y=gy(x);n=2+int(q.integers(0,3))+(x%7==0);f.r(x,y,1,n,mat,tn+q.uniform(-.5,.5));f.r(x,y,1,1,mat,tn+1.3+q.uniform(-.4,.4))
        if q.random()<.22: f.r(x,y-int(q.integers(1,4)),1,3,mat if q.random()<.7 else dry,tn+.7)
        if t=="farm" and q.random()<.03: f.r(x,y-4,1,4,'green',4);f.r(x-1,y-6,2,2,q.choice(['plast','red','gold']),5.6)
    if name=="farm_brook": farm_brook(Flat(W,H,1),f,b)
    if name=="farm_ring": farm_ring(Flat(W,H,1),f,b)
    def turf(s,x,y,w):
        for a in range(x-1,x+w+1):
            if s.q.random()<.7: s.r(a,y-1,1,int(s.q.integers(2,6)),mat,tn+s.q.uniform(-.5,1))
    return things.tall(back,f.bake((),-.15,AIR[t],WARM,4),W,H,up,P,gy,2.9,lambda s:s.bake((),-.25,AIR[t],WARM,4),top=turf)
def traps():
    """what the unwary find: iron jaws on a chain, a sack of grain on a hoist, stakes that come up through a grating. Moved by systems/traps.js.
    Every picture stands with its floor on its last row but one"""
    O={};put=lambda k,p:O.__setitem__(k,p.bake((),0,(1,1,1),WARM,4))
    def tooth(p,x,y,h,d=0,t=6):
        """a tooth from (x,y) up, three wide at the root"""
        k=p.poly([(x-1,y),(x+d,y-h),(x+1,y)]);p.edge(k);p.put(k,'steel',t);p.add(k&(p.X>x),-1.8)
    def chain(p,x,b):
        for i in range(3): p.r(x+i*3,b-2+(i%2),2,1,'steel',5,True)
        k=p.poly([(x+9,b-6),(x+12,b-6),(x+12,b),(x+10,b+1)]);p.edge(k);p.put(k,'wood',4);p.add(k&(p.X<x+11),1.2);p.r(x+8,b-7,5,2,'wood',5.4,True)
    # ---- jaws, seen from the side: open they lie like a bowl, big teeth all along the rim, a red plate in front
    p=Flat(48,20,1);c,b=17,16;chain(p,c+16,b+1);rim=lambda x:b-3-int(round(4*(abs(x-c)/14)**2))
    for i,x in enumerate(range(c-12,c+13,4)):
        y=rim(x);h=6-(i in(2,3,4))*1
        k=p.poly([(x-1,y+1),(x,y-h),(x+1,y+1)])|p.box(x-1,y-2,3,3);p.edge(k);p.put(k,'steel',5.4);p.add(k&(p.X<x),1.6);p.add(k&(p.X>x),-1.6);p.r(x,y-h,1,2,'steel',7)
    k=np.zeros((20,48),bool)
    for x in range(c-14,c+15): k|=(p.X==x)&(p.Y>=rim(x))&(p.Y<=rim(x)+4)
    p.edge(k);p.put(k,'steel',3.2);u=np.roll(k,1,0);p.add(k&~u,1.8);p.add(k&~np.roll(k,-1,0),-1.2);[p.r(x,rim(x)+2,1,1,'steel',6.4) for x in(c-12,c+12)]
    k=p.box(c-5,b-3,11,3);p.edge(k);p.put(k,'red',4);p.add(k&(p.Y==b-3),1.8);p.add(k&(p.Y==b-1),-1.2);p.r(c-4,b-3,3,1,'red',7)
    put("tr_snap_0",p)
    # ---- shut: two arms standing up against each other, tooth between tooth
    p=Flat(48,28,1);c,b=17,24;chain(p,c+16,b+1)
    A=(p.ell(c,b-6,13,10)|p.box(c-13,b-6,27,6))&(p.Y<b);I=(p.ell(c,b-6,10,7)|p.box(c-10,b-6,21,6))&(p.Y<b);k=A;p.edge(k);p.put(k,'steel',3);p.add(k&(p.X<c),1);p.add(k&(p.X>c+10),-1);p.add(k&(p.X<c-10),1);p.put(I,'dark',0);p.ink[I]=True
    
    for x in range(c-8,c+9,4):                                                                                                            # teeth from above and below, one between two others
        m=I&p.poly([(x-1,b-13),(x+1,b-13),(x,b-5)]);p.put(m,'steel',6 if x<=c else 4.8);p.add(m&(p.X>x),-1.5)
    for x in range(c-10,c+11,4): m=I&p.poly([(x-1,b),(x+1,b),(x,b-7)]);p.put(m,'steel',6.4 if x<=c else 5.2);p.add(m&(p.X>x),-1.5)
    for s in(-1,1): m=p.poly([(c+s*10,b-1),(c+s*15,b-5),(c+s*16,b-1),(c+s*14,b+2),(c+s*10,b+2)]);p.edge(m);p.put(m,'steel',4.4 if s<0 else 3.2);p.add(m&(p.Y<b-1),1.3)
    k=p.box(c-11,b,23,3);p.edge(k);p.put(k,'steel',3.6);p.add(k&(p.Y==b),1.7);p.add(k&(p.Y==b+2),-1.3);[p.r(x,b+1,1,1,'steel',7) for x in(c-9,c,c+9)]
    put("tr_snap_1",p)
    # ---- the hoist: a squared post with its feet in stones, an arm, a brace, an iron wheel for the rope, the rope made fast on a cleat
    p=Flat(52,80,2);b=78
    p.post(5,6,6,b-6,'wood',3.2);[p.add(p.box(6+i%3,14+i*9,1,5),-1.1) for i in range(7)]
    beam(p,(9,26),(26,9),3,'wood',3.2);k=p.box(1,4,42,5);p.edge(k);p.put(k,'wood',3.8);p.add(k&(p.Y==4),1.5);p.add(k&(p.Y==8),-1.4);[p.add(p.box(x,6,5,1),-.9) for x in(12,20,34)]
    for x,y,w,h in((3,3,10,7),(39,3,4,7)): k=p.box(x,y,w,h);p.edge(k);p.put(k,'steel',3.4);p.add(k&(p.Y==y),1.8);p.add(k&(p.Y==y+h-1),-1.2);p.r(x+1,y+3,1,1,'steel',7);p.r(x+w-2,y+3,1,1,'steel',7)
    k=p.ell(30,10.5,4.6,4.6);p.edge(k);p.put(k,'steel',3.6);p.add(k&(p.X+p.Y<39),1.6);p.add(k&(p.X+p.Y>43),-1.2);p.put(p.ell(30,10.5,2,2),'steel',1.6);p.put(p.ell(30,10.5,.8,.8),'gold',6)
    k=p.line([(26,10),(12,44)],1);p.edge(k);p.put(k,'plast',4.6);p.add(k&(p.Y%3==0),-1.6)
    rope(p,4,43,8,5);p.r(3,41,2,2,'steel',5,True);p.r(11,48,2,2,'steel',5,True);p.r(8,48,2,7,'plast',4);p.r(8,55,1,2,'plast',5)
    for x,r in((3,3.4),(14,3.6),(9,4.2)): k=p.ell(x,b,r+.6,r)&(p.Y<b+1);p.edge(k);p.put(k,'stone',3.8);p.add(k&(p.Y<b-r*.45)&(p.X<=x),1.5);p.add(k&(p.X>x+1),-1)
    put("tr_hoist",p)
    # ---- the sack: heavy at the bottom, tied off at the neck, patched, an ear of wheat stencilled on it. Then the same sack, burst
    p=Flat(28,28,3);k=p.ell(13.5,17,11,8.6)|p.poly([(10,7),(17,7),(22,14),(5,14)]);k&=p.Y<26;p.edge(k);p.put(k,'plast',4)
    d=((p.X-9)/11)**2+((p.Y-13)/10)**2;p.add(k&(d<.5),1.1);p.add(k&(d>1.25),-1.1);p.add(k&(d>2),-.9)
    for x,l in((11,4),(14,5),(16,3)): p.add(k&p.box(x,9,1,l),-1.3)
    k=p.poly([(8,2),(11,4),(13,1),(16,4),(19,2),(16,7),(11,7)]);p.edge(k);p.put(k,'plast',5);p.add(k&(p.X>14),-1.4);rope(p,10,7,7,2)
    p.put(p.line([(13,14),(13,22)],1),'gold',2);[p.put(p.line([(13,y),(13+s*3,y-2)],1),'gold',2) for y in(16,18,20) for s in(-1,1)]
    p.r(18,17,4,4,'red',3.6);[p.r(x,y,1,1,'plast',6.6) for x,y in((17,18),(17,20),(19,16),(21,16),(22,18),(19,21),(21,21))]
    put("tr_sack_0",p)
    p=Flat(44,20,3);b=17
    k=np.zeros((20,44),bool)
    for x in range(2,43): k|=(p.X==x)&(p.Y>b-9.5*np.exp(-((x-23)/10.)**2)-1.4*(x%3==0))&(p.Y<=b)
    p.edge(k);p.put(k,'gold',4);p.add(k&(p.X<22),.8);p.add(k&(p.Y>b-1),-1.4);[p.put(k&p.box(int(x),int(y),2,1),'gold',t) for x,y,t in zip(p.q.integers(6,40,46),p.q.integers(8,b+1,46),p.q.choice([2.6,5.8,6.8],46))]
    k=p.poly([(9,14),(11,8),(17,4),(25,3),(32,6),(36,12),(37,16),(33,14),(31,17),(28,11),(25,14),(21,9),(18,13),(15,11),(13,17)]);p.edge(k);p.put(k,'plast',4)                 # the empty cloth, torn open, lying over it
    p.add(k&(p.X<20),1);p.add(k&(p.X>27),-1);p.add(k&((abs(p.X-15-p.Y*.4)<.6)|(abs(p.X-31-p.Y*-.3)<.6)),-1.2);p.r(23,6,4,3,'red',3.6)
    k=p.poly([(35,13),(41,10),(43,13),(41,15),(43,17),(37,17)]);p.edge(k);p.put(k,'plast',4.6);rope(p,35,13,3,4)
    put("tr_sack_1",p)
    # ---- stakes: iron heads on wood, out of a timber frame shod with iron
    for n,h in((0,1),(1,6),(2,16)):
        p=Flat(38,26,4);b=24;k=p.box(4,b-4,30,2);p.edge(k);p.put(k,'dark',.6)
        for i,(x,d) in enumerate(((7,-2),(13,0),(19,1),(25,0),(31,-2))):
            H=max(1,h+(d if n==2 else 0));y=b-3-H
            if n==2: k=p.box(x-1,y+7,3,H-6);p.edge(k);p.put(k,'wood',3.4);p.add(k&(p.X==x-1),1.4);p.add(k&(p.X==x+1),-1.2)
            if n==0: p.r(x-1,b-4,3,1,'steel',5);continue
            L=min(H,8);k=p.poly([(x,y),(x+2,y+L-2),(x+1,y+L),(x-1,y+L),(x-2,y+L-2)]);p.edge(k);p.put(k,'steel',4.4);p.add(k&(p.X<x),1.8);p.add(k&(p.X>x),-1.2);p.r(x,y,1,2,'steel',7)
            if n==2: p.r(x-1,y+L,3,1,'steel',2.6);(p.put(p.box(x,y+3,2,2),'red',3) if i in(1,3) else None)
        k=p.box(2,b-3,34,4);p.edge(k);p.put(k,'wood',3.4);p.add(k&(p.Y==b-3),1.5);p.add(k&(p.Y==b),-1.4);[p.add(p.box(x,b-1,4,1),-1) for x in(9,17,24)]
        for x in(2,31): k=p.box(x,b-3,5,4);p.edge(k);p.put(k,'steel',3.4);p.add(k&(p.Y==b-3),1.8);p.add(k&(p.Y==b),-1.2);p.r(x+2,b-2,1,1,'steel',7)
        put(f"tr_spike_{n}",p)
    return O
def front(t):
    """close to the lens: stalks and a bough, only their shape"""
    p=Flat(1100,180,44+len(t));q=p.q
    for x in range(1100):
        d=.5+.5*np.sin(x/60.+len(t));h=(4+16*max(0,d-.45))*q.uniform(.5,1)
        if q.random()<.45: p.put(p.line([(x,180),(x+q.uniform(-3,3),180-h)],1),'steel',1);(p.put(p.box(int(x)-1,int(180-h)-3,2,5),'steel',1) if h>8 else None)
    a=np.array(p.bake());m=a[...,3]>0;a[m,:3]=hx(dict(farm="1c2c24",mill="1c1c2c",war="180e20")[t]);return Image.fromarray(a)
def everything():
    D=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/../data/rooms.json"));O=traps()
    for t in AIR:
        R=D[t];O.update({f"bg_{t}_0":sky(t),f"bg_{t}_1":far(t),f"bg_{t}_2":mid(t),f"bg_{t}_3":near(t),"fg_"+t:front(t)})
        for k,P in R["pieces"].items(): O[f"pc_{t}_{k}"]=piece(f"{t}_{k}",P,R["piece"],R["h"]-R.get("up",0),R.get("up",0))
    return O
