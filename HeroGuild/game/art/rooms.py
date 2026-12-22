"""Plains backdrops and rooms, painted from data/rooms.json with the same toolkit and person-height ruler as the opening."""
import os,sys,json,math
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE+"/../../src")
from kit import *
import sets,kit
from film import recede
THEME={"day":((1.0,.96,.92),('4a86c0','7ab4d8','b8dce4','eef0d4')),"dusk":((.92,.80,.84),('4a4a8c','8a6ca8','e09a98','ffd09a')),"fire":((.50,.44,.66),('12122e','2a2250','5a3462','a84e50'))}
KEY=(255,0,255)
def calm(im,k=1.,only=None):
    """scenery steps back behind the fighters; `only` limits it to those pixels"""
    a=np.array(im.convert('RGBA'));m=a[...,3]>0
    if only is not None: m&=only
    b=recede(a[...,:3],m,None,k);a[m,:3]=np.clip(b[m],0,255);return Image.fromarray(a)
def cutout(s,amb,lights=()):
    a=np.array(s.im);m=(a[...,1]==0)&(a[...,0]==a[...,2])&(a[...,0]>60);b=np.array(s.bake(amb,lights,steps=14).convert("RGBA"));b[m]=0;return Image.fromarray(b)
def sky(t):
    amb,cols=THEME[t];s=Set(320,180,seed=71);s.grad(0,150,cols);s.r(0,150,320,30,cols[-1])
    if t=="day":
        for x,y,w in((60,34,60),(180,22,70),(280,50,50),(120,64,40)): sets.cloud(s,x,y,w)
    elif t=="dusk":
        s.d.ellipse((222,84,256,118),fill=hx('fff0c0'))
        for x,y,w in((70,40,70),(210,56,60),(290,30,50)): sets.cloud(s,x,y,w,('ffd0b0','e08c94','a8709c'))
    else:
        for _ in range(60): s.p(s.q.randrange(320),s.q.randrange(90),'c8c8f0')
        s.d.ellipse((40,18,66,44),fill=hx('f0d8c0'));s.d.ellipse((46,22,53,29),fill=hx('d8b8a8'))
        for x,y,w in((130,46,70),(250,30,60)): sets.cloud(s,x,y,w,('5a3a68','44305c','30244c'))
    return s.im
def loop(s):
    """make the layer tile by following it with its own mirror image"""
    o=Image.new("RGBA",(s.width*2,s.height));o.paste(s,(0,0));o.paste(s.transpose(Image.FLIP_LEFT_RIGHT),(s.width,0));return o
def far(t):
    s=Set(400,180,'ff00ff',72);c={'day':('7a9ab8','f0f6fa','6a94a0'),'dusk':('8a7aa4','f8d8cc','74708c'),'fire':('4a3c68','9a6a80','3a3458')}[t]
    sets.mountains(s,140,64,c[0],c[1],(44,80));s.r(0,138,400,42,c[2]);s.leaves(200,142,430,16,c[2],1100,1.15);return loop(cutout(s,(1,1,1)))
def mid(t):
    s=Set(560,180,'ff00ff',73);h=lambda x:int(124+9*math.sin(x/41)+5*math.sin(x/17+2));c='7aa85a' if t!='fire' else '4c5a4c'
    for x in range(560): s.r(x,h(x),1,180-h(x),sc(c,1.06-.1*((x//4)%2)));s.p(x,h(x),sc(c,1.3))
    for x in range(30,560,90):                                                               # hedged fields
        for k in range(26): s.r(x+k,h(x+k)+8+k//5,1,7,sc('c8b45c' if (x//90)%2 else '8fb860',1-.18*(k%3==0)))
    for x in(96,300,470):
        y=h(x+10)+4
        for k,w in((0,18),(24,14)): s.r(x+k,y-8,w,9,'e0ccaa');s.r(x+k+3,y-5,3,3,'ffdc80',t=="fire");s.r(x+k+w-6,y-6,4,7,'6a4430');sets.roof(s,x+k,y-8,w,8,'b85c48' if k else '5a78a4',2)
    for _ in range(90): x=s.q.randrange(560);s.tree(x,h(x)+s.q.randint(2,14),s.q.randint(10,18),'5a9050')
    return loop(cutout(s,THEME[t][0]))
def near(t):
    s=Set(720,180,'ff00ff',74)
    for _ in range(34): x=s.q.randrange(720);s.tree(x,170+s.q.randint(0,8),s.q.randint(30,52),'4a8046')
    for x in range(0,720,6): s.leaves(x,172,20,18,'3f7044',26)
    a=THEME[t][0];return loop(cutout(s,tuple(v*.92 for v in a)))
def windmill(s,x,b):
    for y in range(46): w=11+y//7;s.r(x-w,b-46+y,w*2,1,sc('e4d8c4',1-.05*(y%7==0)));s.r(x+w-5,b-46+y,5,1,'b8a894')
    s.r(x-18,b-6,36,6,'9a9098');sets.roof(s,x-12,b-46,24,12,'a85444',2);s.r(x-4,b-16,9,16,'6a4430');s.r(x-3,b-15,7,15,'8a5a3c');s.r(x-3,b-34,6,7,'5a80a8');s.r(x-3,b-31,6,1,'6a4430')
def hay(s,x,b): 
    for y in range(12): w=int(13*(1-(1-y/12)**2)**.5)+1;[s.p(x+i,b-12+y,sc('e0b84c',s.q.uniform(.78,1.15))) for i in range(-w,w+1)]
    s.shade(x,b,14)
def fence(s,x0,x1,b):
    for x in range(x0,x1,9): s.r(x,b-11,3,11,'9a7050');s.r(x,b-11,1,11,'c09468');s.p(x+1,b-12,'9a7050')
    for y in(b-9,b-5): s.r(x0-2,y,x1-x0+2,2,'a87c58');s.r(x0-2,y+1,x1-x0+2,1,'6a4834')
def tent(s,x,b,w=34,h=28,c='8a6a4c'):
    for y in range(h):
        k=int(w/2*(y+3)/h);s.r(x-k,b-h+y,2*k,1,sc(c,1-.12*(y%6==0)));s.r(x+k//3,b-h+y,k-k//3,1,sc(c,.75))
    for y in range(h-8): k=int(5*y/(h-8));s.r(x-k,b-h+8+y,2*k,1,'1c1420')
    s.ln((x,b-h),(x-3,b-h-6),'5a3826');s.ln((x,b-h),(x+3,b-h-6),'5a3826')
def spikes(s,x,b,n=4):
    for i in range(n): s.ln((x+i*5,b),(x+i*5+6,b-13),'5a3826');s.ln((x+i*5+1,b),(x+i*5+7,b-13),'a87c58')
def torch(s,x,b): s.r(x,b-20,2,20,'5a3826');s.r(x-1,b-23,4,4,'3a3440');s.r(x-1,b-27,4,4,'ff9a3c',True);s.r(x,b-29,2,3,'ffe08c',True);s.lights.append((x,b-26,64,(1,.55,.25),1.0))
def totem(s,x,b):
    s.r(x-1,b-26,3,26,'6a4834')
    for r,y in(((" ### ","#####","#.#.#","#####"," #.# "),b-32),): 
        for j,l in enumerate(r):
            for i,c in enumerate(l): 
                if c=='#': s.r(x-5+i*2,y+j*2,2,2,'e0d8c4')
                elif c=='.': s.r(x-5+i*2,y+j*2,2,2,'2a1c24')
    s.r(x-8,b-20,17,2,'8a6044');s.r(x-8,b-18,3,8,'a03a34');s.r(x+6,b-18,3,8,'a03a34')
def room(name,R):
    s=Set(R["w"],R["h"],'ff00ff',sum(map(ord,name)));W,H,t,pk=R["w"],R["h"],R["theme"],R["props"];gy=lambda x:next((g[2] for g in R["ground"] if g[0]<=x<g[1]),H);q=s.q
    B=gy(5)
    # ---- behind the walkway
    if pk=="farm": sets.house(s,26,44,'e8d8b8','b85c48',170,seed=1,ivy=True);fence(s,88,186,170);hay(s,160,170);s.tree(262,152,58,'5f9a50');fence(s,340,420,170);hay(s,362,170);sets.house(s,440,40,'d8c8b0','5a78a4',170,seed=2)
    if pk=="mill": windmill(s,286,190);fence(s,20,250,190);fence(s,330,540,190);hay(s,120,190);hay(s,420,190);hay(s,436,190);s.tree(40,190,54,'5f9a50');s.tree(510,190,60,'5f9a50');s.crate(200,190);s.crate(211,190);s.crate(205,181)
    if pk=="ruin":
        for x,h in((200,30),(222,16),(300,22),(330,38)): s.stones(x,180-h,14,h,'948a90',5,(6,9));s.r(x,180-h,14,2,'6a9a50')
        s.tree(60,162,56,'8a8a48');s.tree(470,162,60,'a87c44');fence(s,96,140,162);s.barrel(420,162);spikes(s,360,180)
    if pk=="camp2": s.tree(30,170,58,'8a8a48');tent(s,160,170);torch(s,120,170);spikes(s,196,170);tent(s,310,156,40,32,'7a5c48');s.crate(350,156);torch(s,372,156);tent(s,500,142);totem(s,540,142);spikes(s,404,142)
    if pk=="camp":
        sets.house(s,24,50,'e8d8b8','5a78a4',B,seed=3,ivy=True);fence(s,96,150,B);s.tree(172,B,54,'5f9a50')
        s.r(196,B-42,3,42,'6a4834');s.r(268,B-42,3,42,'6a4834');sets.roof(s,196,B-40,75,12,'b85c48',5);s.r(200,B-10,66,10,'9c643e');s.r(198,B-12,70,2,'c08858');s.r(200,B-2,66,2,'5a3626');[s.r(200+k,B-10,1,8,'6a4430') for k in range(0,66,8)]
        s.banner(228,B-38,10,16,'a83c44');s.tree(330,B,62,'5f9a50');fence(s,352,414,B);s.barrel(284,B);s.crate(296,B)
    if pk=="shop":
        s.tree(24,B,56,'5f9a50');s.tree(380,B,58,'5f9a50');fence(s,40,360,B)
        for x,c in((96,'a83c44'),(226,'3a5c98')):
            s.r(x,B-36,3,36,'6a4834');s.r(x+76,B-36,3,36,'6a4834')
            for k in range(0,83,8): s.r(x-2+k,B-42,8 if k<80 else 3,8,c if (k//8)%2 else 'efe4d0');s.r(x-2+k,B-34,8 if k<80 else 3,2,sc(c,.7) if (k//8)%2 else 'c8bca8')
        s.r(230,B-9,30,2,'5a5a66');s.r(236,B-7,16,7,'3e3e4a');s.barrel(310,B);s.r(172,B-8,14,8,'8a5636')
    if pk=="pond":
        for x,h in((20,58),(402,62),(368,40)): s.tree(x,B,h,'5f9a50')
        for _ in range(60): x=q.randrange(120,300);h=q.randint(5,16);s.r(x,B-h,1,h,q.choice(('6a9a4c','4f7a44')));(s.r(x,B-h-3,1,4,'7a4c34') if h>11 else None)
        for x in(80,330): s.stones(x,B-10,18,10,'8a9088',5,(6,9))
    if pk=="warcamp":
        tent(s,40,B,44,36);tent(s,424,B,44,36);torch(s,92,B);torch(s,368,B);totem(s,120,B);totem(s,340,B);spikes(s,4,B,4);spikes(s,392,B,3)
        s.r(196,B-34,68,34,'5a3a2c');s.boards(198,B-32,64,32,'7a5038',8);s.r(190,B-38,80,5,'8a5a3c');s.banner(202,B-32,12,20,'a83c44');s.banner(246,B-32,12,20,'a83c44');s.r(222,B-24,16,24,'c9a24c');s.r(224,B-22,12,14,'7a2634');s.r(220,B-10,20,4,'c9a24c')
    # ---- the ground itself
    behind=np.array(s.im).copy()
    for x0,x1,y in R["ground"]:
        s.r(x0,y,x1-x0,H-y,'8a5c40')
        for _ in range((x1-x0)*(H-y)//14): a,b=q.randrange(x0,x1),q.randrange(y+4,max(y+5,H));s.r(a,b,min(q.randint(1,3),x1-a),1,sc('8a5c40',q.uniform(.72,1.2)))
        for _ in range((x1-x0)//26): a,b=q.randrange(x0+2,x1-8),q.randrange(y+9,max(y+10,H-3));s.r(a,b,5,3,'a8988c');s.r(a,b,5,1,'c8bcb0');s.r(a+1,b+3,4,1,'5a3a2c')
        for x in range(x0,x1):
            d=3+(math.sin(x*1.7)+math.sin(x*.61)>.5)*2+(x%5==0);s.r(x,y,1,d,'5f9a44');s.r(x,y,1,1,'a4d060');s.r(x,y+1,1,1,'7cb850');s.p(x,y+d,'3f6a38');s.p(x,y+d+1,'5a3a2c')
            if q.random()<.3: s.r(x,y-q.randint(1,3),1,3,q.choice(('7cb850','5f9a44','94c858')))
            if q.random()<.035: s.r(x,y-4,1,4,'5f9a44');s.p(x,y-5,q.choice(('f4e070','f0f0f8','e87a80','b88ae0')));s.p(x+1,y-5,'f4e070')
        for x,n in((x0,gy(x0-1)),(x1-1,gy(x1))):
            if n>y and 0<x<W-1: s.r(x,y+3,1,n-y,'4a2e24')
    s.r(0,H-1,W,1,'4a2e24')
    for x,y,w in R["platforms"]:                                                          # turf on planks
        s.r(x,y+3,w,5,'7a5038');s.r(x,y+7,w,1,'4a2e24');[s.r(x+k,y+3,1,4,'5a3a2c') for k in range(0,w,9)]
        s.r(x+3,y+8,2,5,'5a3a2c');s.r(x+w-5,y+8,2,5,'5a3a2c')
        for a in range(x-1,x+w+1): d=3+(a%4==0)+(a%7==0);s.r(a,y,1,d,'5f9a44');s.r(a,y,1,1,'a4d060');s.p(a,y+d,'3f6a38')
        for _ in range(w//9): a=q.randrange(x,x+w);s.r(a,y-2,1,2,'7cb850')
    return calm(cutout(s,THEME[t][0]),1.15,(np.array(s.im)==behind).all(2))
def everything():
    """tones change in clean steps here: the dot pattern the film kit mixes them with only looks like haze behind small figures"""
    dots=kit.BAY;kit.BAY=np.full((4,4),.5)
    try: return paint_all()
    finally: kit.BAY=dots
def paint_all():
    D=json.load(open(HERE+"/../data/rooms.json"));D={k:v for k,v in D.items() if k[0]!="_" and v["theme"] not in("set","keep","field")};O={"room_"+k:room(k,v) for k,v in D.items()}
    for t in THEME: O["bg_"+t+"_0"]=calm(sky(t),.7);O["bg_"+t+"_1"]=calm(far(t),.8);O["bg_"+t+"_2"]=calm(mid(t),.9);O["bg_"+t+"_3"]=calm(near(t),.9)
    return O
