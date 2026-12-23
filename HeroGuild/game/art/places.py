"""The menu, the town, the guild hall, the shops and all that stands in them, by the same rules as the opening (film.py): one pixel here is one pixel of a character.
Everything is painted at 320x180 scale and handed over doubled, because the game counts these places in half pixels. Sizes and landmarks are fixed by data/places.json and systems/hall.js."""
import math,critters
import numpy as np
from PIL import Image
from paint import noise
from film import Flat,MAT,hx,bands,cloud,peaks,out,firs,tower,timber,chimney,door,ground
F=112
def up(im): return im.resize((im.width*2,im.height*2),0)
def hole(p,k): p.edge(k);p.m[k]=-1;p.ink[k]=False
def rot(p,c,r,n,w=1,a0=0): return np.any([p.line([(c[0],c[1]),(c[0]+math.cos(a0+i*math.pi*2/n)*r,c[1]+math.sin(a0+i*math.pi*2/n)*r)],w) for i in range(n)],0)
def battlement(p,x,w,y,t=3.8): k=p.box(x,y,w,F-y);p.edge(k);p.bricks(k,'stone',t);[p.slab(a,y-6,5,6,'stone',t+.8) for a in range(x,x+w-3,9)];p.slab(x,y,w,2,'stone',t+1)
def finial(p,x,y): p.post(x,y-6,1,6,'gold',5);p.put(p.box(x-1,y-7,3,2),'gold',6,True)
def dormer(p,cx,y,r,mat,on=True):
    k=p.poly([(cx-r,y),(cx,y-r*1.35),(cx+r,y)]);p.put(k,mat,5,True);p.put(p.poly([(cx-r+3,y),(cx,y-r*1.35+4),(cx+r-3,y)]),'plast',5.2);p.window(cx-3,y-9,7,8,on,arch=True);finial(p,cx,int(y-r*1.35))
def roof(p,x,y,w,h,mat,ins=.4,t=4): k=p.poly([(x,y),(x+h*ins,y-h),(x+w-1-h*ins,y-h),(x+w-1,y)]);p.edge(k);p.tiles(k,mat,t);p.slab(int(x+h*ins)-1,y-h-1,int(w-2*h*ins)+2,2,mat,5.4);p.slab(x,y-1,w,3,'wood',3.2)
def ivy(p,x,y,w,h,n=16):
    for _ in range(n): p.bush(x+p.q.uniform(0,w),y+p.q.uniform(0,h),2.6,2.2,'green',3.4,False)
def paper(p,cx,y): p.put(p.box(cx-6,y,13,7),'plast',6.4,True);p.put(p.box(cx-4,y+2,8,1)|p.box(cx-4,y+4,6,1),'red',4)
# ================================================================ the street: 926x112
def street():
    p=Flat(926,112,21);X,Y=p.X,p.Y;L=[]
    # stable and town wall
    battlement(p,0,50,48);roof(p,-6,74,56,16,'earth',.3,4.4);p.put(p.box(0,76,48,36),'dark',.8,True);p.planks(p.box(0,103,48,9),'wood',3.4,6);p.edge(p.box(0,103,48,9));p.slab(0,102,48,3,'wood',4.6);[p.post(a,75,3,37,'wood',4) for a in(1,22,44)]
    # the gate: the arch stays open, the lands beyond slide past behind it
    k=p.box(66,38,50,74);p.edge(k);p.bricks(k,'stone',4);[p.slab(a,32,5,6,'stone',4.8) for a in range(69,112,9)];p.slab(66,38,50,2,'stone',5.2)
    p.put(p.arch(91,22,53,F),'stone',5.4,True);p.add(p.arch(91,22,53,F)&(X>108),-1);hole(p,p.arch(91,19,56,F))
    for a in range(75,109,6): p.put(p.poly([(a,56),(a+2,56),(a+1,63+(abs(a-91)<12)*0)])&p.arch(91,19,56,F),'steel',3)
    for a in(46,113): tower(p,a,18,22,F);p.put(p.box(a+10,26,2,8),'stone',.2,True);p.cloth(a+5,42,12,32,'blue',4,lambda c,y:p.shield(c,y,3));p.lamp(a+11,88,L,26,.8)
    p.slab(78,47,27,8,'wood',4);p.shield(91,50,3);battlement(p,136,24,64)
    # the training yard behind its palisade
    for x,r in((157,17),(240,19)): p.bush(x,82,r,15)
    def fence(a,b):
        for x in range(a,b,7): k=p.poly([(x,F),(x,86),(x+3,81),(x+6,86),(x+6,F)]);p.put(k,'wood',3.2+((x//7)%3==0)*.6,True);p.add(k&(X==x),1);p.add(k&(X>=x+5),-1)
        p.slab(a,90,b-a,2,'wood',4.4);p.slab(a,104,b-a,2,'wood',4)
    fence(142,176);fence(213,250)
    for x in(158,232): [p.put(p.ell(x,93,r,r),m,t,r==7) for r,m,t in((7,'gold',4),(5.4,'red',4),(3.4,'plast',6.4),(1.4,'red',4))]
    p.r(181,65,27,47,'dark',.8,True);p.planks(p.box(181,74,27,38),'wood',3.2,5);p.edge(p.box(181,74,27,1));p.put(p.box(181,79,27,2)|p.box(181,103,27,2),'steel',3);p.put(p.box(194,74,1,38),'dark',.4)
    [p.post(a,64,5,48,'wood',4.4) for a in(176,208)];p.slab(172,61,45,4,'wood',5);p.slab(183,50,23,11,'dark',3);[p.put(p.line([(190,52),(198,59)][::1] if i else [(198,52),(190,59)],1),'steel',7) for i in(0,1)];[p.put(p.ell(a,58,2,2),'gold',5,True) for a in(178,210)]
    # the shrine: a small temple with a blue light inside
    battlement(p,250,12,98);p.bricks(p.box(264,58,81,50),'stone',4,7,12);p.edge(p.box(264,58,81,50))
    k=p.poly([(260,54),(304,25),(349,54)]);p.edge(k);p.bricks(k,'stone',4.4,6,11);p.put(p.poly([(256,55),(304,24),(353,55),(346,55),(304,29),(263,55)]),'stone',6.4,True);p.slab(258,53,93,5,'stone',5.6);p.put(p.box(258,56,93,1),'gold',4.6)
    p.put(p.poly([(304,33),(308,40),(304,48),(300,40)]),'steel',7,True);p.put(p.poly([(304,33),(308,40),(304,48)]),'blue',6);[p.put(p.ell(a,45,2,2),'blue',5.6,True) for a in(287,321)]
    for a in(266,279,322,335): p.post(a,61,6,47,'stone',5);p.slab(a-1,58,8,3,'stone',5.8);p.slab(a-1,105,8,3,'stone',5.4)
    p.put(p.arch(304,13,62,108),'stone',5.4,True);k=p.arch(304,10,65,108);p.edge(k);p.glow(k,'182448')
    for r,c in((.86,'224a80'),(.64,'346a9c'),(.42,'5a9cc0'),(.20,'c8f0fc')): p.glow(k&(np.hypot((X-304)/10,(Y-110)/46)<r),c)
    p.slab(260,108,89,2,'stone',5);p.slab(256,110,97,2,'stone',5.4);[p.put(p.box(a,92,3,5),'blue',6.4,True) for a in(279,326)];ivy(p,262,66,7,40)
    # the smithy, its open forge and the tall chimney
    p.edge(p.box(358,66,64,46));p.bricks(p.box(358,66,64,46),'stone',4,6,12);p.edge(p.box(428,14,21,40));p.bricks(p.box(428,14,21,40),'stone',3.4,5,9);p.slab(426,11,25,4,'stone',5)
    roof(p,353,67,72,34,'steel',.36,2.8);dormer(p,381,66,14,'steel');p.window(364,82,12,13,True);p.lamp(377,84,L,18,.6);p.lamp(408,84,L,18,.6);door(p,392,9,F,33);p.put(p.box(357,74,11,8),'wood',2,True);p.put(p.poly([(359,76),(366,76),(364,78),(364,80),(361,80),(361,78)]),'steel',6)
    p.put(p.box(422,74,38,38),'dark',.8,True);k=p.arch(442,13,87,F-3);p.edge(k);p.glow(k,'4a1418');p.glow(k&(np.hypot(X-442,Y-108)<13),'861f18');p.glow(k&(np.hypot(X-442,Y-108)<9),'d8602c');p.glow(k&(np.hypot(X-442,Y-108)<5),'f8c860')
    for i,a in enumerate((427,432,437,455)): p.put(p.box(a,79,1,9),'steel',6);p.put(p.box(a-1,87,3,2),'gold',5)
    p.slab(420,107,44,5,'stone',5);roof(p,418,74,49,24,'red',.12);[p.post(a,75,3,37,'wood',4) for a in(420,459)];p.slab(419,75,46,3,'wood',4.6)
    # the grocer, not open yet
    p.edge(p.box(474,80,72,32));p.bricks(p.box(474,80,72,32),'stone',4,6,12);timber(p,474,60,72,22,'blue',1,win=());roof(p,467,61,85,30,'blue',.3);chimney(p,532,20,20);dormer(p,510,60,15,'blue')
    for a in(481,528): p.window(a,66,9,10,False,box=True,shut='green')
    for i in range(0,74,7): p.put(p.poly([(474+i,84),(481+i,84),(481+i,91),(478+i,93),(474+i,91)]),'green' if (i//7)%2 else 'plast',4.4 if (i//7)%2 else 6.2)
    p.edge(p.box(474,84,77,8));p.slab(473,83,79,2,'wood',4)
    door(p,493,9,F,18);[p.put(p.line([(482,a),(504,b)],3),'wood',5,True) for a,b in((97,107),(108,98))];paper(p,493,99);p.window(518,95,18,12,False,box=True)
    # the alchemist: purple tiles, green glass, a round tower
    p.edge(p.box(558,82,52,30));p.bricks(p.box(558,82,52,30),'stone',3.8,6,12);timber(p,557,58,52,24,'violet',1,win=((564,1,'violet'),(586,1,'violet')))
    k=p.poly([(552,57),(568,20),(576,13),(585,13),(594,20),(616,57)]);p.edge(k);p.tiles(k,'violet',4);p.slab(552,56,62,3,'wood',4);chimney(p,588,9,19);[p.put(p.ell(578,37,r,r),m,t,r==6) for r,m,t in((6,'earth',4),(4.4,'green',6))];p.put((p.ell(578,37,4.4,4.4))&((X==578)|(Y==37)),'earth',3)
    door(p,585,8,F,27);p.lamp(570,91,L,20,.7);p.lamp(599,91,L,20,.7);tower(p,610,48,20,F,'stone',4);k=p.poly([(604,47),(619,5),(634,47)]);p.edge(k);p.tiles(k,'violet',4.2);p.add(k&(X>622),-.8);p.slab(604,45,30,3,'gold',4);finial(p,619,6)
    [p.put(p.ell(619,60,r,r),m,t,r==6) for r,m,t in((6,'earth',4),(4.4,'green',6.4))];p.put(p.ell(619,60,4.4,4.4)&((X==619)|(Y==60)),'earth',3);p.window(615,89,9,12,False,arch=True);p.put(p.box(617,95,2,5),'red',5);p.put(p.box(620,94,2,6),'green',6);ivy(p,557,68,14,14,12)
    # chapel, between two trees behind a low wall
    p.tree(648,104,50);p.tree(732,104,50)
    for x,w in((634,36),(712,42)): p.edge(p.box(x,92,w,20));p.bricks(p.box(x,92,w,20),'stone',3.6,6,12);p.slab(x,90,w,3,'stone',5)
    for a in(636,738): p.slab(a,84,9,28,'stone',4.4);p.put(p.ell(a+4,80,3,3),'stone',6,True)
    k=p.poly([(669,F),(669,72),(691,43),(713,72),(713,F)]);p.edge(k);p.bricks(k,'stone',4.4,6,12);p.put(p.poly([(661,70),(691,39),(721,70),(715,71),(691,47),(667,71)]),'blue',4.6,True)
    p.edge(p.box(684,22,14,20));p.bricks(p.box(684,22,14,20),'stone',4.2,5,8);p.put(p.arch(691,3,24,36),'dark',.4,True);p.put(p.ell(691,32,2.4,3),'gold',5.4,True);k=p.poly([(681,22),(691,7),(701,22)]);p.edge(k);p.tiles(k,'blue',4.2);p.slab(681,21,20,2,'gold',4);p.put(p.box(691,1,1,7)|p.box(689,3,5,1),'gold',6,True)
    d=np.hypot(X-691,Y-59);an=(np.degrees(np.arctan2(Y-59,X-691))+360)%360//45;p.put(d<8.4,'plast',6,True);[p.glow((d<6.6)&(an%4==i),c) for i,c in enumerate(("5a9cc0","e6a04c","c65c4c","8c74ac"))];p.put(d<2,'gold',7)
    for a in(673,702): p.window(a,80,7,15,True,arch=True)
    p.lamp(678,98,L,16,.5);p.lamp(704,98,L,16,.5);door(p,691,8,F,26);paper(p,691,94)
    # the guild: biggest house in town
    tower(p,868,10,21,F);p.window(875,22,9,14,True,arch=True);p.edge(p.box(888,94,40,18));p.bricks(p.box(888,94,40,18),'stone',3.6,6,12);[p.bush(x,93,8,5) for x in(892,905,919)]
    p.edge(p.box(753,78,117,34));p.bricks(p.box(753,78,117,34),'stone',4,6,12);timber(p,752,54,118,24,'red',1);roof(p,745,55,132,32,'red',.38);chimney(p,760,12,20)
    k=p.poly([(798,55),(820,18),(842,55)]);p.put(k,'red',4.8,True);k=p.poly([(803,55),(820,25),(837,55)]);p.edge(k);p.bricks(k,'stone',4.6,5,9);finial(p,820,18);p.shield(820,40,6);dormer(p,775,54,13,'red');dormer(p,853,54,13,'red')
    for a in(758,774,857): p.window(a,62,9,11,True,box=True)
    for a in(761,776,843,859): p.window(a,88,9,16,True,arch=True)
    p.slab(752,77,118,3,'wood',4.6);p.put(p.arch(820,17,80,F),'stone',5.4,True);k=p.arch(820,14,83,F);p.edge(k);p.planks(k,'wood',3.8,5);p.put(p.box(820,83,1,29),'dark',.4);p.put(k&((Y==90)|(Y==91)|(Y==105)|(Y==106)),'steel',3);[p.put(p.box(a,98,2,2),'gold',6) for a in(817,822)]
    for a in(788,842): p.cloth(a,60,11,36,'red',4,lambda c,y:p.shield(c,y,3))
    p.lamp(804,92,L,24,.8);p.lamp(837,92,L,24,.8);p.slab(802,110,37,2,'stone',5.6);ivy(p,745,84,12,26,18)
    for x in(2,140,253,352,358,414,467,474,548,632,665,717,742,890,908): p.bush(x,F-2,7,4)
    p.add((Y>108)&(p.m>=0)&(p.m<99),-1);return p.bake(L,.1,(1.02,.98,.98),(1.18,1.0,.82),back=1)
def sky(): return out(bands(320,112,"4c78b0 6894c0 8cb0cc b4c8cc d8d4bc f0d8a8 f8e4b0",120,(236,104,.35,200)))
def far():
    c=np.zeros((112,410,3));a=np.zeros((112,410),bool);peaks(c,112,62,46,("8898b0","a8b0bc","c8c4c0","7484a4"),6,("f4ece0","bcc0cc"),a);return out(c,a)
def mid():
    p=Flat(525,112,9);t=88-noise(3,525,9,60,4)[0]*18;k=p.Y>=t;p.put(k,'pine',4.6);p.add(k&(p.Y<t+3),.9);[p.bush(x,t[min(max(x,0),524)]+3,9,7,'pine',4.6,False) for x in range(-4,530,11)];return haze(p.bake([],.3),.25)
def back():
    """roofs of the next street, plain and without a line"""
    p=Flat(720,112,10);q=p.q;x=-6
    while x<720:
        w=int(q.integers(30,48));h=int(q.integers(24,42));r=int(q.integers(14,24));m=q.choice(['red','blue','earth','violet']);y=112-h;p.put(p.box(x,y,w,h),'plast',4.2);p.add(p.box(x+w-6,y,6,h),-1);k=p.poly([(x-3,y),(x+r*.5,y-r),(x+w-r*.5,y-r),(x+w+2,y)]);p.put(k,m,3.8);p.add(k&(p.Y<y-r+2),1);p.put(p.box(x+w-13,y-r-6,5,10),'stone',3.6);[p.glow(p.box(a,y+6,4,5),'f0d488') for a in range(x+7,x+w-8,12)];x+=w+int(q.integers(2,14))
    for x in range(0,720,34): p.bush(x+int(q.integers(-8,8)),108,13,9,'green',3.6,False)
    return haze(p.bake([],0),.42)
def haze(im,k): a=np.array(im).astype(float);a[...,:3]=a[...,:3]*(1-k)+np.array(hx('b8c8d0'))*k;return Image.fromarray(a.astype(np.uint8))
def clouds():
    O=[]
    for i,(w,h) in enumerate(((95,29),(77,24),(59,20))): c=np.zeros((h,w,3));cloud(c,w//2,h-4,w-14,("c8b0b4","ecdccc","fffaec"),i+4);O.append(out(c,c.any(2)))
    return O
def vista():
    """what lies outside the gate: the road through the green plain, a farm and a mill, woods and blue hills, and far off, under its own cloud, the black castle"""
    w,h=65,56;c=bands(w,h,"5c8cc0 74a4cc 94bcd4 b4ccd0 d4d8c0 f0dcac",30,(6,30,.25,40));cloud(c,12,9,20,("c8b0b4","ecdccc","fffaec"),5);p=Flat(w,h,4);X,Y=p.X,p.Y
    rim=lambda a,b,s,q:np.array([a+b*math.sin(x/s+q)+b*.6*math.sin(x/s*2.3+q*2) for x in range(w)]).round()[None,:]
    p.put(p.poly([(-4,32),(6,20),(11,24),(18,16),(27,27),(35,21),(44,29),(56,19),(70,32)]),'blue',5.2);[p.put(p.poly(k),'blue',6.2) for k in([(6,20),(3,24),(8,24)],[(18,16),(13,22),(17,21),(20,22)],[(35,21),(31,25),(38,25)],[(56,19),(52,23),(59,23)])]
    k=p.box(41,21,11,8)|p.box(42,16,3,6)|p.box(48,18,3,4)|p.box(45,13,3,9)|p.poly([(41,16),(43.5,12),(45,16)])|p.poly([(44,13),(46.5,7),(48,13)])|p.poly([(47,18),(49.5,14),(51,18)])|p.poly([(37,31),(42,26),(51,26),(57,31)]);p.put(k,'violet',2);p.put(k&(X<43),'violet',2.8);[p.glow(p.box(a,b,1,1),'f0a050') for a,b in((46,17),(43,19),(49,21))]
    k=Y>=rim(29,1.2,6,1);p.put(k,'pine',5);k=Y>=rim(32,1.4,8,3);p.put(k,'green',4.4);p.add(k&(Y<rim(33,1.4,8,3)),1)
    firs(p,range(-2,26,5),36,(6,9),t=3.4);firs(p,range(48,68,5),37,(6,10),t=3.4)
    k=Y>=rim(37,1.0,9,0);p.put(k,'green',5);p.add(k&(Y<rim(38,1.0,9,0)),.9);k=Y>=rim(47,1.4,12,2);p.put(k,'green',4.4);p.add(k&(Y<rim(48,1.4,12,2)),1)
    # the road, narrower as it goes, and a small bridge of light on its left side
    road=[(56,33,14),(52,31.5,11),(48,33.5,8.4),(45,37,6.4),(42,39,4.6),(40,37.6,3.4),(38,35.6,2.4),(36,35,1.8)]
    for y in range(36,56):
        for (b,xb,wb),(a,xa,wa) in zip(road,road[1:]):
            if a<=y<b: q=(y-a)/(b-a);x=xa+(xb-xa)*q;v=wa+(wb-wa)*q;p.put(p.box(round(x-v/2),y,max(2,round(v)),1),'plast',5.4);p.put(p.box(round(x-v/2),y,1,1),'plast',4)
    [p.put(p.box(a,b,2,1),'plast',4.2) for a,b in((33,53),(30,50),(35,46))]
    # wheat, the farm, the mill (its sails turn in hall.js)
    p.put(p.poly([(2,46),(15,43),(20,46),(6,50)]),'gold',4.8);[p.put(p.line([(4+i*4,46.5-i*.6),(8+i*4,49-i*.7)],1),'gold',3.8) for i in range(3)]
    p.put(p.box(20,38,7,4),'plast',6);p.put(p.box(23,40,2,2),'wood',3);p.put(p.poly([(19,38),(21,34),(26,34),(28,38)]),'red',4.6);p.put(p.box(21,34,5,1),'red',5.6);p.put(p.box(25,32,1,3),'stone',4)
    p.put(p.poly([(49,46),(50,38),(54,38),(55,46)]),'plast',6);p.put(p.box(53,39,2,7),'plast',4.8);p.put(p.box(51,43,2,3),'wood',3);p.put(p.poly([(49,38),(52,34),(55,38)]),'red',4.4)
    for a,b,m in((9,53,'red'),(14,52,'gold'),(20,54,'plast'),(24,51,'gold'),(44,52,'red'),(49,54,'gold'),(55,51,'plast'),(60,54,'red')): p.put(p.box(a,b,1,1),m,6)
    im=out(c);im.alpha_composite(p.bake([],0))
    # the castle's blight: the land is green at our gate and turns, step by step, to the castle's own black at its foot
    a=np.asarray(im).astype(float);land=Y>=rim(29,1.2,6,1);home=p.poly([(19,38),(21,33),(29,33),(28,42),(19,42)])|p.poly([(48,38),(52,33),(56,38),(56,46),(48,46)]);home&=np.isin(p.m,[MAT.index(m) for m in('plast','red','wood','stone')]);keep=p.box(41,7,11,22)
    d=np.where(land,(Y-29)*1.0+abs(X-46)*.16+1.1*np.sin(X/4.3+1)+.7*np.sin(X/1.9),np.hypot(X-46,(Y-27)*1.3)*.62);f=np.clip(1-d/19,0,1)**.8*np.where(land,.92,.75);f=np.round(f*7)/7
    f=np.where((Y>=14)&~keep,f,0)*np.where(home,.25,1);blue=(~land)&(a[...,2]-a[...,0]<52);f=np.where(blue&(Y<24),0,f)[...,None]
    a[...,:3]=a[...,:3]*(1-f)+np.array([36,24,52])*f;return Image.fromarray(a.round().astype(np.uint8),'RGBA')
# ================================================================ the guild hall: 556x112
def hall(st):
    p=Flat(556,112,31);X,Y=p.X,p.Y;q=p.q;L=[];p.planks(p.box(0,0,556,F),'dark',2.6,8)
    def gallery(x0,x1,step):
        p.planks(p.box(x0,0,x1-x0,60),'dark',1.8,7)
        for a in range(x0+8,x1-24,step): p.put(p.arch(a+7,7,24,58),'dark',.8,True);p.planks(p.arch(a+7,5,27,58),'wood',2.4,4);p.put(p.box(a+10,43,1,2),'gold',5);p.slab(a+22,28,13,11,'gold',3.4);p.put(p.box(a+23,30,11,7),'blue',4);p.put(p.poly([(a+23,37),(a+27,32),(a+30,35),(a+32,33),(a+34,37)]),'green',4);p.lamp(a+18,34,L,26,.6)
        for a,x in st:
            if not x0<x<x1: continue
            H_,W_=a.shape[:2];yy,xx=np.nonzero(a[...,3]);y2,x2=54-H_+yy,x-W_//2+xx;l=a[yy,xx,:3].mean(1);p.m[y2,x2]=MAT.index('earth');p.t[y2,x2]=2+l/255*5;p.ink[y2,x2]=l<6
        for a in range(x0+2,x1,5): p.post(a,50,2,11,'wood',3.4)
        p.slab(x0,48,x1-x0,3,'wood',4.6);p.slab(x0,60,x1-x0,6,'wood',3.8);p.add(p.box(x0,67,x1-x0,6),-1.2)
    gallery(6,94,42);gallery(350,545,46)
    # the great door
    p.put(p.arch(51,19,73,F),'stone',5,True);k=p.arch(51,16,76,F);p.edge(k);p.planks(k,'wood',4,5);p.put(p.box(51,76,1,36),'dark',.4);p.put(k&((Y==84)|(Y==85)|(Y==103)|(Y==104)),'steel',3);[p.put(p.box(a,94,2,3),'gold',6) for a in(47,54)];p.lamp(27,88,L,30,.8);p.lamp(75,88,L,30,.8);p.cloth(10,80,9,20,'green',4)
    # the hearth under the dragon's skull
    c=148;p.edge(p.box(107,0,87,70));p.bricks(p.box(107,0,87,70),'stone',3.2,7,12);p.edge(p.box(110,74,76,38));p.bricks(p.box(110,74,76,38),'stone',4,7,12);p.slab(107,68,82,6,'wood',4.6)
    k=p.arch(c,20,76,F);p.put(p.arch(c,24,73,F)&(Y>=74),'stone',5.2-((np.degrees(np.arctan2(Y-97,X-c))%20<3)&(Y<97))*2);p.edge(k);p.bricks(k,'red',1.6,5,9);p.glow(k&(np.hypot(X-c,(Y-F)*.9)<17),'5a1a18');[p.post(a,F-5,14,4,'dark',3) for a in(c-16,c+2)];L+=[(c,F-10,88,.8,1),(c,F-6,44,.4,1)]
    for a in(117,178): p.put(p.box(a-1,66,3,2),'gold',5,True);p.put(p.box(a,59,1,7),'plast',7,True);p.glow(p.box(a,56,1,2),'f8c860');L.append((a,57,24,.5,1))
    for a,m in((125,'green'),(131,'red'),(167,'blue')): p.put(p.box(a,63,3,5),m,4.4,True)
    for a,m,s in((114,'red',1),(184,'blue',-1)): [p.put(p.line([(a-9,28+i*26),(a+9,54-i*26)],1),'steel',6,True) for i in(0,1)];p.shield(a,41,5,m)
    for s in(-1,1): p.put(p.poly([(c+s*8,32),(c+s*17,27),(c+s*24,15),(c+s*22,8),(c+s*17,18),(c+s*7,25)]),'plast',5.6,True)
    p.put(p.poly([(c-11,30),(c-8,24),(c+8,24),(c+11,30),(c+9,41),(c+5,56),(c-5,56),(c-9,41)]),'plast',6,True);p.add(p.poly([(c+3,24),(c+8,24),(c+11,30),(c+5,56),(c+2,56)]),-1.2);[p.put(p.poly([(c+s*2,35),(c+s*9,31),(c+s*8,40),(c+s*3,40)]),'dark',.2) for s in(-1,1)];[p.put(p.box(c+a,48,1,3),'dark',.2) for a in(-2,2)];[p.put(p.box(c+a,57,1,3),'plast',6.4,True) for a in(-4,-1,2,4)]
    # the great bay: rose window, banners, the board
    p.edge(p.box(207,0,132,F));p.bricks(p.box(207,0,132,F),'stone',3.2,7,13);cx=273;p.put(p.arch(cx,35,4,69),'stone',5,True);p.add(p.arch(cx,35,4,69)&(X>cx),-1);k=p.arch(cx,31,8,67);p.edge(k);d=np.hypot(X-cx,Y-38);an=(np.degrees(np.arctan2(Y-38,X-cx))+375)%30;p.glow(k,'f4dc8c');p.glow(k&(Y>54),'e6bf5c');p.glow(k&(Y>61)&((X-cx)%12<6),'5a9cc0')
    for r0,r1,A,B in((21,28,'5a9cc0','346a9c'),(13,20,'e6a04c','c4663c'),(6,12,'8cc8d0','4a8cb4')): z=(d>r0)&(d<=r1)&k;p.glow(z&(an<15),A);p.glow(z&(an>=15),B)
    p.glow(k&(d<=5),'fdf3c8');p.glow(k&((abs(d-5.6)<.6)|(abs(d-12.6)<.6)|(abs(d-20.6)<.6)|(abs(d-28.6)<.6)|((an<2)&(d>6)&(d<29))|(Y==61)|((abs(X-cx)==15)|(X==cx))&(Y>66-6)),'2e1c24');p.slab(cx-37,68,75,3,'stone',5.4)
    for x,m in((211,'red'),(323,'blue')): p.cloth(x,24,13,44,m,3.8,lambda a,b:p.shield(a,b,3))
    p.slab(236,76,75,30,'wood',3.4);p.r(239,79,69,24,'earth',4.2);p.shield(cx,75,4)
    for i in range(34): a,b=int(q.integers(240,300)),int(q.integers(79,95));W_,H_=int(q.integers(5,9)),int(q.integers(5,9));H_=min(H_,103-b);p.put(p.box(a,b,W_,H_),'plast',5.4+q.choice([0,1,1.4]),True);[p.put(p.box(a+1,y,W_-2-int(q.integers(0,2)),1),'plast',3) for y in range(b+2,b+H_-1,2)];p.put(p.box(a+W_//2,b,1,1),'red',4.6)
    # behind the counter, then kegs and the stair
    for x,W_ in((356,46),(410,46)): shelf(p,x,72,W_,(83,95,107),q)
    p.lamp(406,78,L,30,.8)
    for a,b in((475,F),(491,F),(483,F-14)): p.put(p.ell(a,b-8,8,7.4),'wood',3.6,True);p.put(p.ell(a,b-8,5.8,5.2),'wood',4.8);p.put(p.box(a-1,b-9,2,4),'gold',5)
    for i in range(9): p.slab(504+i*4,F-6-i*6,40-i*4+4,6,'wood',3.4)
    p.put(p.line([(504,F-20),(544,F-78+18)],2),'wood',5,True);p.post(502,F-22,3,22,'wood',4.4);p.put(p.ell(503,F-24,2,2),'gold',5.4,True)
    for x,w in((-3,10),(94,13),(194,13),(339,13),(544,13)): p.post(x,0,w,F,'wood',3.6);p.slab(x-2,F-14,w+4,15,'stone',4);p.slab(x-1,30,w+2,3,'wood',4.6);p.slab(x-1,64,w+2,4,'wood',4.6)
    p.slab(0,0,556,5,'wood',2.8);sh=np.zeros((F,556));L+=[(273,38,88,.45,.5)];return p.bake(L,-.55,(.90,.86,1.04),(1.20,.98,.76),4,back=1)
def shelf(p,x,y0,W_,ys,q,potion=.2,mat='wood'):
    p.put(p.box(x,y0,W_,F-y0),'dark',1,True)
    for y in ys:
        a=x+2
        while a<x+W_-5:
            v=q.random();H_=int(q.integers(6,10));m=q.choice(['red','blue','green','earth','violet'])
            if v<.9-potion: p.put(p.box(a,y-H_,2,H_),m,4);p.put(p.box(a,y-H_+2,2,1),'gold',4.6);p.add(p.box(a,y-H_,1,H_),1);a+=2+(v<.1)*2
            elif v<.94: p.put(p.box(a+1,y-5,4,5),m,5,True);p.put(p.box(a+2,y-8,2,3),'plast',5);p.put(p.box(a+1,y-4,1,3),m,7);a+=7
            else: p.put(p.box(a,y-4,7,4),'plast',5.4);p.put(p.box(a,y-3,7,1),'plast',3.4);a+=8
        p.slab(x,y,W_,2,mat,4)
    p.slab(x-2,y0-4,W_+4,4,mat,4.6);[p.post(a,y0,2,F-y0,mat,3.8) for a in(x-1,x+W_-1)]
# ================================================================ the shops: 356x112
def shopdoor(p,L): door(p,57,11,F,37);p.lamp(40,82,L,30,.8);p.lamp(74,82,L,30,.8)
def smithy():
    p=Flat(356,112,41);X,Y=p.X,p.Y;L=[];p.bricks(p.box(0,0,356,F),'stone',3,7,14);p.planks(p.box(0,90,356,22),'dark',2.8,7);p.slab(0,88,356,3,'wood',3.6);shopdoor(p,L);c=152
    k=p.poly([(110,56),(126,14),(178,14),(194,56)]);p.edge(k);p.bricks(k,'stone',3.6,7,12);p.edge(p.box(114,62,76,50));p.bricks(p.box(114,62,76,50),'stone',4.2,7,12);p.slab(108,57,88,5,'steel',3.4);[p.put(p.box(a,59,1,1),'steel',6.4) for a in range(112,194,8)]
    k=p.arch(c,25,68,100)&(Y<100);p.put(p.arch(c,28,65,100)&(Y>=66),'stone',5.4,True);p.edge(k);p.bricks(k,'red',1.8,5,9);p.glow(k&(np.hypot(X-c,(Y-100)*.9)<21),'5a1a18');p.glow(k&(Y>96),'d8602c');p.slab(110,100,84,5,'stone',5.4);L+=[(c,94,100,.8,1),(c,98,48,.5,1)]
    p.planks(p.box(216,26,73,44),'wood',2.6,7,False);p.edge(p.box(216,26,73,44));p.slab(214,24,77,3,'wood',4.4);p.slab(214,69,77,3,'wood',4)
    for i,(a,H_) in enumerate(((222,28),(230,24),(239,21),(247,18))): p.put(p.box(a,32,2,H_),'steel',5.6,True);p.put(p.box(a,32,1,H_),'steel',7);p.put(p.box(a-2,32+H_,6,1),'gold',5,True);p.put(p.box(a,33+H_,2,3),'dark',4,True)
    p.post(259,31,2,34,'wood',4.4);p.put(p.poly([(261,32),(266,30),(267,41),(261,38)]),'steel',5.6,True);p.put(p.ell(278,48,7,9),'steel',4.4,True);p.put(p.ell(278,48,5.4,7.4),'red',3.8);p.put(p.box(277,41,2,15),'gold',5);p.put(p.ell(278,48,2,2),'gold',6)
    for y in(82,97):
        p.slab(216,y,73,3,'wood',4.4)
        for a in range(219,284,9): m=['steel','gold','steel','earth'][(a//9)%4];p.put(p.box(a,y-4,6,4),m,4.6,True);p.put(p.box(a,y-4,6,1),m,6)
    p.window(294,24,18,28,True,arch=True);L.append((303,38,60,.5,.8));p.lamp(247,20,L,30,.7)
    for x in(85,204,322): p.post(x,0,10,F,'wood',3.8);p.slab(x-2,F-13,14,14,'stone',4)
    p.slab(0,8,356,7,'wood',3.8);p.add(p.box(0,16,356,4),-1);return p.bake(L,-.6,(.86,.86,1.06),(1.22,.96,.74),4,back=1)
def alchemy():
    p=Flat(356,112,42);X,Y=p.X,p.Y;q=p.q;L=[];p.put(p.box(0,0,356,F),'violet',2.6)
    for y in range(26,74,12):
        for x in range((y//12%2)*8,356,16): p.put(p.poly([(x,y-2),(x+2,y),(x,y+2),(x-2,y)]),'violet',3.6)
    p.planks(p.box(0,76,356,36),'dark',2.6,8);p.slab(0,74,356,3,'wood',3.6);shopdoor(p,L);ys=(43,59,75,91,107)
    for x in(98,246): shelf(p,x,30,66,ys,q,.62)
    for x0 in(98,246):
        for a in range(x0+2,x0+64,9): m=q.choice(['green','violet','earth','pine']);H_=int(q.integers(5,10));p.put(p.box(a,17,1,4),'dark',2);p.put(p.poly([(a-2,20),(a+3,20),(a+1,20+H_)]),m,4.4,True)
    d=np.hypot(X-200,Y-41);p.put(d<25,'gold',3.6,True);p.add((d<25)&(X+Y<241),1.4);k=d<22;p.edge(k);[p.glow(k&(Y>=y),c) for y,c in((0,'1f2c58'),(33,'3f4478'),(41,'7c5488'),(49,'a86888'),(56,'d08c80'))];p.glow(k&(np.hypot(X-207,Y-32)<6)&(np.hypot(X-210,Y-30)>5),'fdf3c8');[p.glow(p.box(a,b,1,1),'f4ecc8') for a,b in((188,30),(194,36),(214,42),(192,26),(186,40))];p.put(k&((X==200)|(Y==41)|(abs(d-13)<.6)),'wood',3)
    p.planks(p.box(173,92,54,20),'wood',3.4,13);p.edge(p.box(173,92,54,20));p.slab(171,89,58,3,'wood',5);[p.put(p.box(a,101,3,1),'gold',5) for a in(185,211)];p.put(p.ell(184,83,5,5),'blue',5,True);p.put(p.ell(182,81,1.6,1.6),'blue',7);p.put(p.box(183,76,3,3),'blue',6,True);p.put(p.line([(186,77),(195,73),(205,80)],1),'steel',6,True);p.put(p.ell(206,84,3.4,3.4),'violet',5,True);p.put(p.ell(219,83,3.6,3.4)|p.box(217,85,5,4),'plast',6,True);[p.put(p.box(a,83,1,2),'dark',0) for a in(218,220)]
    p.lamp(89,30,L,36,.8);p.lamp(233,30,L,36,.8);p.lamp(168,30,L,30,.6);L+=[(200,41,60,.4,.1),(200,96,60,.3,.4)]
    for x in(-6,322): p.post(x,0,12,F,'wood',3.4);p.slab(x-2,F-13,16,14,'stone',4)
    p.slab(0,8,356,7,'wood',3.6);return p.bake(L,-.4,(.90,.86,1.06),(1.16,.98,.84),4,back=1)
def shrine(st):
    p=Flat(356,112,43);X,Y=p.X,p.Y;L=[];p.bricks(p.box(0,0,356,F),'stone',3,7,14);shopdoor(p,L);p.slab(0,4,356,5,'stone',4.4)
    p.slab(86,92,76,20,'stone',4);p.slab(226,92,78,20,'stone',4)
    for i,x in enumerate((97,124,151,237,264,291)):
        p.put(p.arch(x,12,33,92),'stone',5,True);p.put(p.arch(x,10,35,92),'stone',.5,True);p.slab(x-8,86,17,6,'stone',5);p.post(x-6,72,13,14,'stone',4.4);p.slab(x-8,69,17,4,'stone',5.4);p.shield(x,78,2);a=st[i]
        if x>193: a=a[:,::-1]
        a=a[:,max(0,a.shape[1]//2-10):a.shape[1]//2+11];H_,W_=a.shape[:2];yy,xx=np.nonzero(a[...,3]);y2,x2=69-H_+yy,x-W_//2+xx;o=(y2>=34)&p.arch(x,10,35,92)[np.clip(y2,0,111),x2];yy,xx,y2,x2=yy[o],xx[o],y2[o],x2[o];l=a[yy,xx,:3].mean(1);p.m[y2,x2]=MAT.index('stone');p.t[y2,x2]=2+l/255*4.8;p.ink[y2,x2]=l<6
        p.glow(p.poly([(x,98),(x+3,102),(x,107),(x-3,102)]),'5a9cc0',True);p.glow(p.box(x,100,1,4),'d8f4ff');L.append((x,102,26,.6,0))
    for x in(107,134,161,221,247,274,301): p.post(x,14,7,94,'stone',4.6);p.slab(x-2,11,11,4,'stone',5.4);p.slab(x-2,106,11,6,'stone',5)
    p.put(p.arch(194,33,10,F),'stone',5.4,True);p.add(p.arch(194,33,10,F)&(X>194),-1);k=p.arch(194,28,15,F);p.edge(k);p.bricks(k,'stone',1.8,6,11);e=np.hypot((X-193)/28,(Y-56)/36.);k=(e<1)&k;p.edge(k);[p.glow(k&(e<r),c) for r,c in((1,'182c54'),(.8,'224a80'),(.58,'346a9c'),(.34,'5a9cc0'),(.16,'c8f0fc'))];a=rot(p,(193,56),46,14);p.glow(a&k&(e>.3),'8cc8e8')
    L+=[(193,56,100,.6,0)];return p.bake(L,-.9,(.72,.82,1.20),(1.16,.98,.8),4,back=1)
def yard():
    p=Flat(400,180,44);X,Y=p.X,p.Y;q=p.q;L=[];G=150
    for x,r in((34,30),(126,26),(254,32),(356,28)): p.bush(x,62,r,22)
    p.edge(p.box(0,84,400,66));p.bricks(p.box(0,84,400,66),'stone',4,7,13);[p.slab(a,78,8,6,'stone',4.8) for a in range(2,400,15)];p.slab(0,84,400,3,'stone',5.2)
    for a,m in((74,'red'),(212,'blue'),(326,'blue')): p.cloth(a,88,14,32,m,4,lambda c,y:p.shield(c,y,3))
    for a in(60,150,240,300,388): p.lamp(a,98,L,34,.7)
    for x in range(0,400,8): k=p.poly([(x,G),(x,119+(x//8)%3),(x+3,114+(x//8)%3),(x+7,119+(x//8)%3),(x+7,G)]);p.put(k,'wood',3.2+((x//8)%4==0)*.6,True);p.add(k&(X==x),1);p.add(k&(X>=x+6),-1)
    p.slab(0,124,400,3,'wood',4.4);p.slab(0,142,400,3,'wood',4)
    p.r(8,112,25,38,'dark',.8,True);door(p,20,10,G,34)
    p.slab(162,128,33,3,'wood',5);[p.post(a,126,3,24,'wood',4.6) for a in(162,192)];p.slab(162,142,33,2,'wood',4.4)
    for i,a in enumerate((168,175,182,188)): p.put(p.box(a,120,2,27),'steel' if i%2 else 'wood',5.4,True);p.put(p.box(a-2,138,6,1),'gold',5,True) if i%2 else p.put(p.poly([(a-1,121),(a+1,115),(a+3,121)]),'steel',6,True)
    for x in(268,130): [p.put(p.ell(x,130,r,r),m,t,r==9) for r,m,t in((9,'gold',4),(7,'red',4),(4.6,'plast',6.4),(2,'red',4))]
    g=Y>=G;p.put(g,'earth',5);p.add(g&(Y<G+2),1);p.put(p.box(0,G,400,1),'earth',2)
    for _ in range(80): yy=q.uniform(G+4,178);k=p.ell(q.uniform(0,400),yy,q.uniform(8,20),q.uniform(1,2.6))&g;p.t[k]=5+q.choice([-1,-1,.8])
    for _ in range(40): yy=q.uniform(G+4,178);k=p.ell(q.uniform(0,400),yy,1.6,1.1);p.put(k,'stone',4.4)
    for x in(2,110,206,292,398): p.bush(x,G,7,4)
    return p.bake(L,0,(1.0,.97,1.0),(1.16,1.0,.82),back=1)
# ================================================================ floors, 68 deep; row by row they slide with the camera
def floor(w,kind,seed,L=(),amb=0.,night=(1,1,1),warm=(1.18,1,.8),rug=None):
    p=Flat(w,180,seed);X,Y=p.X,p.Y;k=Y>=F
    if kind=='wood':
        s=.84+.3*(Y-F)/66.;V=np.log((np.maximum(Y,F)-F+14)/14.)*7;J=np.floor(V).astype(int);U=(X-w/2)/s+J*17;I=np.floor(U/46).astype(int);h=(I*7919+J*104729)%7;p.put(k,'wood',3-(h==0)*.7+(h==3)*.6);p.add(k&((J!=np.roll(J,1,0))|(I!=np.roll(I,1,1)))&(Y>F),-1.5)
    else: ground(p,F,'cob' if kind=='cob' else 'stone',4.6 if kind=='cob' else 3.4,17 if kind=='cob' else 21)
    p.put(p.box(0,F,w,2),'dark' if kind=='wood' else 'cob',.8 if kind=='wood' else 2)
    if rug:
        a=lambda x,y:w/2+x*(.84+.3*(y-F)/66.);x0,x1,y0,y1=rug;P=lambda i,j:p.poly([(a(x0+i,y0+j),y0+j),(a(x1-i,y0+j),y0+j),(a(x1-i,y1-j),y1-j),(a(x0+i,y1-j),y1-j)]);p.edge(P(0,0));p.put(P(0,0),'red',3.2);p.put(P(3,2),'gold',4.6);p.put(P(4,3),'red',4)
        for i,y in enumerate(range(y0+9,y1-5,11)):
            for x in range(x0+16+(i%2)*12,x1-10,24): c=a(x,y);p.put(p.poly([(c,y-2),(c+4,y),(c,y+2),(c-4,y)]),'gold',4.4);p.put(p.box(int(c),y,1,1),'blue',5)
    return p.bake(L,amb,night,warm,4,back=1).crop((0,F,w,180))
# ================================================================ what stands on the floors
def P_(w,h,f,L=()): p=Flat(w,h,3);f(p);return p.bake(L,.1)
def keg(p,x,y,w,h): k=p.box(x,y,w,h)|p.box(x-1,y+3,w+2,h-6);p.put(k,'wood',4,True);p.add(k&(p.X<x+2),1);p.add(k&(p.X>x+w-4),-1.2);p.put(k&((p.X-x)%4==3),'wood',2.8);[p.put(k&(p.Y>=a)&(p.Y<a+2),'steel',4) for a in(y+3,y+h-5)];p.put(p.ell(x+w/2-.5,y+1,w/2,1.6),'wood',5.6,True)
def crate(p,x,y,s): p.planks(p.box(x,y,s,s-1),'wood',4.4,4,False);p.edge(p.box(x,y,s,s-1));p.put(p.line([(x+1,y+s-3),(x+s-2,y+1)],1),'wood',2.8);p.add(p.box(x,y,s,1),1);p.add(p.box(x+s-1,y,1,s),-1)
def candle(p,x,y): p.put(p.box(x,y-4,1,4),'plast',7,True);p.glow(p.box(x,y-6,1,2),'f8c860')
def bottle(p,x,y,m): p.put(p.box(x,y-4,3,4),m,4.6,True);p.put(p.box(x+1,y-7,1,3),m,4,True);p.put(p.box(x,y-4,1,3),m,6.4)
def table(i):
    # a person is 20 high: the top is at the hip, 12 above the floor at the back and 8 at the front
    def f(p):
        [p.post(a,13,4,6,'wood',3) for a in(5,41)];p.slab(8,15,34,2,'wood',2.8);p.slab(1,11,48,2,'wood',4.4);p.planks(p.box(1,8,48,3),'wood',5.4,3,False);p.edge(p.box(1,8,48,3)|p.box(1,11,48,2));p.add(p.box(1,8,48,1),.6)
        if i==1: bottle(p,6,9,'green');p.put(p.poly([(13,10),(15,7),(35,7),(37,10)]),'plast',6.4,True);p.put(p.line([(18,9),(23,8),(30,9)],1),'red',4);p.put(p.box(27,8,2,1),'blue',4);candle(p,42,9)
        else: p.put(p.ell(16,9,5,1.6),'steel',6,True);p.put(p.ell(16,7.6,3,1.8),'wood' if i==0 else 'red',5,True);[p.post(a,5,3,4,'wood',5.4) or p.put(p.box(a,4,3,1),'plast',7) for a in(25,33)];p.put(p.poly([(37,9),(42,6),(44,9)]),'gold',6,True);candle(p,7,9)
    return P_(50,20,f)
def counter(w,h,n,m,alch=False):
    def f(p):
        y=h-14;p.planks(p.box(3,y+4,w-6,9),'wood',3.4,14);p.edge(p.box(3,y+4,w-6,9));s=(w-6)//n
        for i in range(n): a=4+i*s;p.put(p.box(a+1,y+6,s-4,5),'wood',4.4,True);c=a+(s-2)//2;p.put(p.poly([(c-4,y+8),(c,y+6),(c+4,y+8),(c,y+10)]),m,5)
        p.slab(1,y,w-2,4,'wood',5.6)
        if alch: [bottle(p,x,y,c) for x,c in((6,'red'),(15,'gold'),(24,'blue'))];p.put(p.box(53,y-9,1,9)|p.box(47,y-9,13,1)|p.box(50,y-1,7,1),'gold',5,True);[p.put(p.box(a,y-6,4,2),'gold',5.6,True) for a in(45,58)]
        else: [bottle(p,x,y,c) for x,c in((8,'plast'),(19,'green'),(24,'green'))];p.put(p.box(38,y-2,16,2),'plast',6.6,True);p.put(p.box(46,y-2,1,2),'plast',4);p.put(p.line([(56,y-1),(59,y-6)],1),'steel',7,True);candle(p,66,y);candle(p,84,y);keg(p,91,y-8,7,8)
    return P_(w,h,f)
def armour(p):
    p.slab(2,40,21,5,'stone',4.6);p.put(p.box(9,41,7,2),'gold',5);p.put(p.poly([(5,16),(20,16),(23,40),(2,40)]),'red',3.4,True);[p.post(a,28,4,12,'steel',5) for a in(8,13)];p.put(p.box(7,15,11,13),'steel',5,True);p.add(p.box(8,16,3,10),1.4);p.add(p.box(15,15,3,13),-1.2);p.put(p.box(7,24,11,2),'gold',4.4);[p.put(p.ell(12.5+s*7.5,18,3,3.4),'steel',5.6,True) for s in(-1,1)];p.shield(12,18,2)
    p.put(p.box(12,24,1,14),'steel',7,True);p.put(p.box(9,25,7,1),'gold',5.6,True);p.put(p.ell(12.5,10,5,5.6),'steel',5.2,True);p.put(p.box(9,10,8,1)|p.box(12,10,1,4),'steel',.2);p.add(p.box(9,5,2,4),1.4);p.put(p.poly([(9,4),(13,1),(19,1),(23,6),(20,9),(17,4)]),'red',4.6,True)
def fountain(p):
    X,Y=p.X,p.Y;p.put(p.ell(43.5,49,42,14)&(Y>=49)|p.ell(43.5,46,42,12),'stone',4,True);k=(Y>=47)&(p.m==MAT.index('stone'));p.add(k&(Y%6==0),-1.4);p.add(k&((X+(Y//6)%2*5)%10==0),-1.2);p.put(p.ell(43.5,46,41,11),'stone',5.8);p.put(p.ell(43.5,46,36,8.6),'blue',4,True)
    e=np.hypot((X-43.5)/36,(Y-46)/8.6);p.put((e<1)&(abs(e-.72)<.05)|(e<1)&(abs(e-.42)<.07),'blue',6);p.post(39,27,10,20,'stone',5);p.put(p.poly([(25,25),(62,25),(50,33),(37,33)]),'stone',4.8,True);p.put(p.ell(43.5,25,19,4),'stone',6,True);p.put(p.ell(43.5,25,16,2.6),'blue',5.4)
    p.slab(37,21,13,4,'stone',5.4);p.put(p.box(40,23,7,1),'gold',5)
def cart(p):
    p.put(p.line([(34,18),(47,15)],2),'wood',4.6,True);p.post(32,18,2,12,'wood',4);p.planks(p.box(2,12,36,8),'wood',4.2,4,False);p.edge(p.box(2,12,36,8));p.bush(20,8,16,6,'gold',4);p.slab(1,11,38,2,'wood',5.4);d=np.hypot(p.X-12,p.Y-22);p.put(d<7.6,'wood',3.6,True);p.put(d<5.2,'dark',1);p.put((d<6)&rot(p,(12,22),6,6),'wood',5);p.put(d<2,'steel',5)
def post(p):
    p.post(7,14,2,40,'steel',3.6);p.slab(4,52,8,3,'steel',3);p.slab(3,3,10,2,'steel',3.4);p.put(p.poly([(4,3),(8,0),(12,3)]),'steel',4,True);p.glow(p.box(4,6,8,7),'f4c860',True);p.glow(p.box(6,7,3,4),'fdf3c8');p.slab(8,16,8,1,'gold',5);p.put(p.poly([(10,18),(16,18),(16,31),(13,28),(10,31)]),'blue',4.6,True);p.put(p.box(12,21,2,4),'gold',5.4)
def stall(i,back=False):
    """two pictures: the inside, and in front of the keeper the posts, awning, counter and goods"""
    def f(p):
        if back:
            p.put(p.box(4,8,51,38),'dark',2);p.planks(p.box(5,12,49,26),'wood',1.8,7);p.slab(7,21,45,1,'wood',3)
            for n,a in enumerate(range(9,50,6)): p.put(p.box(a,17,3,4),(('gold','earth') if i==0 else ('red','green','blue'))[n%(2+(i>0))],3.4)
            return
        [p.post(a,10,3,39,'wood',4.2) for a in(3,53)]
        for a in range(0,57,7): c=(a//7)%2;p.put(p.poly([(a+3 if a<28 else a+1,1),(a+9 if a<28 else a+7,1),(a+8,10),(a+5,13),(a+1,10)])&p.box(1,1,57,13),('red' if i==0 else 'blue') if c else 'plast',4.4 if c else 6.4,True)
        p.slab(2,1,55,2,'wood',4.6);y=37
        for n,a in enumerate((6,15,39,48)):
            if i==0: m=('red','gold','earth','green')[n];[p.put(p.ell(a+x,y-2+z,1.8,1.8),m,4.8,True) for x,z in((1,0),(5,0),(3,-2))]
            elif n%3==0: [p.put(p.box(a+j*2,y-6,2,6),c,4.4,True) for j,c in enumerate(('red','green','blue'))]
            elif n%3==1: candle(p,a+1,y);candle(p,a+5,y)
            else: bottle(p,a,y,'red');bottle(p,a+4,y,'blue')
        p.slab(1,y,57,3,'wood',5.4);p.planks(p.box(3,y+3,53,9),'wood',3.8,6);p.edge(p.box(3,y+3,53,9))
    return P_(59,50,f)
def tent(p):
    X,Y=p.X,p.Y;k=p.poly([(33,5),(24,20),(9,30),(57,30),(42,20)])|p.poly([(3,31),(63,31),(64,62),(2,62)]);p.edge(k);s=np.floor((X-33)/(np.clip(Y,6,40)*.155+1.2)).astype(int);p.put(k,'violet',4);z=k&(s%2==0);p.put(z,'blue',4.2);p.put(p.poly([(1,32),(33,22),(65,32),(65,35),(33,27),(1,35)]),'gold',5,True);p.put(p.poly([(33,36),(42,62),(24,62)]),'gold',5,True);p.put(p.poly([(33,40),(40,62),(26,62)]),'dark',.4);paper(p,33,50)
    [p.put(p.poly([(a,b-4),(a+1,b),(a,b+4),(a-1,b)])|p.box(a-3,b,7,1),'gold',6.8) for a,b in((13,46),(53,46),(24,24),(42,24))];p.put(p.ell(33,3,2,2),'gold',6.4,True)
def ring(lit):
    """the way to the plain: a worn round step let into the floor, eight marks cut in it, one for each stone. Lit, only the marks are drawn"""
    def f(p):
        o=p.ell(31,12,30,10.5);i=p.ell(31,12,21,7);c=p.ell(31,12,13,4.2);a=np.arctan2((p.Y-12)/10.5,(p.X-31)/30);marks=np.zeros_like(o)
        for j in range(8):
            t=j*np.pi/4+.39;x,y=31+np.cos(t)*25.5,12+np.sin(t)*8.8;marks|=p.box(round(x)-2,round(y)-1,4,1)|p.box(round(x)-1+(j%2)*2,round(y)-1,1,3)|p.box(round(x)+1-(j%3),round(y)+1,2,1)
        inner=(p.ell(31,12,15,5)&~c)
        if lit: p.glow(marks&o,'b4ecff');p.glow(inner,'58b8f8');return
        k=o|p.ell(31,15,30,10.5);p.put(k,'stone',2.4,True);p.edge(k);p.put(o,'stone',3.7);p.add(o&(p.Y<8),.6);p.add(o&(p.X>44),-.6);p.put(o&~i&(np.abs(((a/(np.pi/4))%1)-.5)>.47),'stone',2.6)
        p.put(p.ell(31,12,22,7.6)&~i,'stone',2.6);p.put(i,'stone',2.8);p.put(inner,'blue',3);p.put(c,'stone',3.4);p.put(marks&o,'blue',3)
        for x,y in((9,9),(50,18),(22,20),(40,4)): p.add(p.box(x,y,3,1)&o,-1.2)
    return P_(63,27,f)
def altar(p):
    for i,(r,y) in enumerate(((36,66),(30,62),(23,58))): k=p.ell(37,y,r,6-i*.6)|p.box(37-r,y,2*r+1,4)|p.ell(37,y+4,r,5-i*.6);p.put(k,'stone',4.4,True);p.put(p.ell(37,y,r,6-i*.6),'stone',5.8);p.put(k&(p.Y==y+6),'gold',4.8)
    def cr(x,y,w,h): p.put(p.poly([(x,y-h),(x+w,y-h*.62),(x+w*.6,y),(x-w*.6,y),(x-w,y-h*.62)]),'blue',5.4,True);p.put(p.poly([(x,y-h+1),(x-w+1,y-h*.6),(x-w*.5,y-1),(x-1,y-1)]),'blue',6.6);p.put(p.poly([(x+w*.4,y-h*.6),(x+w,y-h*.62),(x+w*.6,y),(x+w*.3,y)]),'blue',4.2);p.put(p.box(int(x-w*.4),int(y-h*.7),1,int(h*.35)),'blue',7)
    cr(37,55,11,53);[cr(*a) for a in((20,60,4,16),(53,60,4,14),(26,62,3,9),(59,62,3,8))]
def brazier(p): [p.put(p.line([(6,13),(a,25)],1),'steel',3.6,True) for a in(2,6,10)];p.put(p.poly([(1,8),(11,8),(9,13),(3,13)]),'steel',4.4,True);p.glow(p.poly([(6,0),(10,8),(2,8)]),'5a9cc0',True);p.glow(p.poly([(6,3),(8,8),(4,8)]),'d8f4ff')
def cauldron(p):
    [p.put(p.box(a,27,3,5),'steel',2.4,True) for a in(9,30)];p.glow(p.box(13,29,16,3),'d8602c',True);p.glow(p.box(16,29,9,2),'f8c860');k=p.ell(20.5,17,17,12);p.put(k,'steel',3.4,True);p.add(p.ell(14,14,7,7),1.2);p.add(k&(p.X>29),-1.2);p.put(p.ell(20.5,7,18,4.4),'steel',4.6,True);p.put(p.ell(20.5,7,15,3),'green',5.6,True);[p.put(p.ell(a,b,1.4,1),'green',7) for a,b in((13,7),(22,6),(28,8))];[p.put(p.ell(a,13,1.8,2.4),'gold',5,True) for a in(2.5,38.5)]
def anvil(p): keg(p,8,12,11,10);p.put(p.poly([(1,3),(6,2),(24,2),(24,6),(17,8),(17,11),(9,11),(9,8),(5,7)]),'steel',4.6,True);p.put(p.box(6,2,18,1),'steel',7)
def coal(p): k=p.poly([(1,16),(6,7),(13,2),(20,5),(25,16)]);p.put(k,'violet',.9,True);[p.put(p.box(a,b,2,2),'violet',2.6) for a,b in((8,8),(13,5),(17,9),(11,12),(20,13),(5,13))];p.put(p.box(14,10,2,1),'red',5);p.put(p.line([(28,1),(28,10)],1),'wood',4.6,True);p.put(p.poly([(26,9),(31,9),(30,15),(27,15)]),'steel',5,True)
def grind(p): [p.put(p.line([(a,13),(b,23)],2),'wood',4,True) for a,b in((6,3),(18,21))];p.slab(2,17,21,2,'wood',4.4);p.put(p.ell(12,9,8,8),'stone',5,True);p.add(p.ell(12,9,8,8)&(p.X+p.Y>25),-1.2);p.put(p.ell(12,9,1.6,1.6),'steel',3,True);p.put(p.box(20,8,4,2),'wood',5,True)
def books(p): [p.put(p.box(a,b,w,3),m,4.6,True) or p.put(p.box(a+1,b+1,w-3,1),'plast',6.4) for a,b,w,m in((1,11,15,'green'),(2,7,13,'blue'),(1,3,14,'red'),(4,0,9,'gold'))]
def flowers(p):
    p.bush(10,6,8,4)
    for i,(a,b) in enumerate(((3,5),(7,2),(12,3),(16,5),(9,6),(5,8),(14,7))): p.put(p.box(a,b,2,2),('plast','red','gold')[i%3],6)
    p.planks(p.box(2,9,16,6),'wood',4.4,4);p.edge(p.box(2,9,16,6));p.slab(1,9,18,2,'wood',5)
def hay(p): p.put(p.box(1,1,24,15),'gold',4.8,True);p.add(p.box(1,1,24,2),1.2);p.add(p.box(21,1,4,15),-1);[p.put(p.box(int(p.q.integers(2,19)),y,4,1),'gold',3.4) for y in(4,6,8,10,12,14) for _ in(0,1)];p.put(p.box(7,1,1,15)|p.box(17,1,1,15),'wood',3)
def plant(p): p.put(p.poly([(6,19),(17,19),(15,28),(8,28)]),'earth',5,True);p.slab(5,18,13,2,'earth',5.6);p.bush(11,10,9,8)
def bench(p): [p.post(a,2,2,12,'wood',3.4) for a in(4,26)];p.slab(1,2,30,2,'wood',4.6);p.slab(1,8,30,3,'wood',5.2)
def stool(p): [p.post(a,3,2,4,'wood',3.6) for a in(3,8)];p.slab(1,1,11,2,'wood',5.2)
def cat():
    """the guild's ginger tom, asleep by the fire, no longer than a boot: chin on the floor, tail round him. Breathes, and now and then the tail moves"""
    C=dict(k='000000',o='b8741c',l='d89c38',d='7c4418',w='e8d8b8',e='2a1408',p='c06850');o=Image.new("RGBA",(4*17,10))
    H=[".k.....k.","kok...kok","kookkkook","dooooooo"+"k","doeeoeeok","dowwpwwok","dkwwwwwk.","kkkkkkk.."]
    A=["........","........","..kkkkkk",".klldlld","klodlodo","kooooooo","kolllllw",".kkkkkkk"];B=A[:1]+["..kkkkk.",".klldllk","kloldlld"]+A[4:]
    for f,G in enumerate((A,B,B,A[:6]+["kollllwk"]+A[7:])):
        for y in range(8):
            for x,c in enumerate(G[y]+H[y]):
                if c!='.': o.putpixel((f*17+x,y+2),(*hx(C[c]),255))
    return o
def fire(n=8):
    o=Image.new("RGBA",(36*n,26));Y,X=np.mgrid[0:26,0:36]
    for f in range(n):
        a=np.zeros((26,36,4),np.uint8);u=f/n*2*math.pi
        for s,c in((1,"a02a20"),(.84,"d8502c"),(.62,"f08838"),(.40,"f8c860"),(.2,"fdf3c8")):
            H=np.zeros(36)
            for i,(cx,h,w) in enumerate(((7,12,5),(13,19,6),(19,23,7),(25,17,6),(30,11,5))): hh=h*(1+.18*math.sin(u*(1+i%2)+i*2.1));cc=cx+1.4*math.sin(u+i*1.7);H=np.maximum(H,hh*s*np.clip(1-(abs(np.arange(36)-cc)/(w*(.45+.55*s)))**1.5,0,1))
            a[(25-Y)<np.floor(H)]=(*hx(c),255)
        for i in range(3): v=(f/n+i/3)%1;y=int(9-v*9);x=int(10+i*8+math.sin(u+i)*2);a[y:y+2,x:x+1]=(*hx("f08838"),255)
        o.paste(Image.fromarray(a),(f*36,0))
    return o
def lamp():
    p=Flat(75,32,5);X,Y=p.X,p.Y;p.put(p.box(37,0,1,5),'steel',3,True);[p.put(p.line([(37,4),(a,b)],1),'steel',2.6) for a,b in((6,20),(24,16),(50,16),(68,20))];e=np.hypot((X-37)/33.,(Y-22)/7.);k=(e<1.03)&(e>.87);p.put(k,'gold',3.8,True);p.add(k&(Y>22),1);pts=[(5,20),(17,15),(37,13),(57,15),(69,20),(16,25),(37,28),(58,25)]
    for x,y in pts: p.put(p.box(x-1,y-4,2,4),'plast',7,True)
    return p.bake([],0),[[x*2,(y-4)*2] for x,y in pts]
def lens():
    p=Flat(60,180,6);p.post(17,0,26,180,'violet',.9);p.slab(13,96,34,8,'violet',1.4);p.slab(13,30,34,6,'violet',1.4);return p.bake([],0)
def fore():
    p=Flat(130,35,7);[p.bush(x,28+abs(x-65)*.06,17,12,'pine',.8,False) for x in range(10,126,17)];return p.bake([],0,(.6,.7,.9))
def halo():
    d=np.hypot(*(np.mgrid[0:96,0:96]-47.5))/48;a=np.ceil(np.clip(1-d,0,1)*5)/5;o=np.zeros((96,96,4),np.uint8);o[...,:3]=(255,176,92);o[...,3]=(a**1.6*150).astype(np.uint8);return Image.fromarray(o)
# ================================================================ the main menu: a full moon over a valley, a sea of cloud, an empty crag
def tsky():
    c=bands(330,180,"07071a 0c0c28 121238 1a1a4a 26245e 383072 4e3e86 6a5098",175,(244,75,.42,150));Y,X=np.mgrid[0:180,0:330];d=np.hypot(X-244,Y-75)
    for r,k in((62,.07),(56,.14)): c[d<r]=c[d<r]*(1-k)+np.array(hx("f4ecc8"))*k
    c[d<49]=hx("d0ae78");c[np.hypot(X-242,Y-73)<47]=hx("e6cd98");c[np.hypot(X-239,Y-70)<41]=hx("f4e4b8")
    n=noise(180,330,26,30,5)*.7+noise(180,330,9,11,6)*.3;c[(d<46)&(n>.56)]=hx("e2c894");c[(d<44)&(n>.64)]=hx("d4b682")                 # the grey seas, then three small craters
    for a,b,r in((-20,-14,5),(12,24,4),(-6,30,3)): k=np.hypot(X-244-a,Y-75-b)<r;c[k]=hx("d4b682");c[k&(np.hypot(X-245-a,Y-76-b)<r-1.2)]=hx("ead29e")
    return out(c)
def valley():
    w,h=350,180;c=np.zeros((h,w,3));a=np.zeros((h,w),bool);peaks(c,150,68,46,("2c2c62","42427e","6460a0","1c1c48"),14,("c4c4ea","7c7cbc"),a);Y,X=np.mgrid[0:h,0:w];a&=Y>np.where(X>190,88+np.floor((X-190)*1.5+2*np.sin(X*.6)),0);im=out(c,a);p=Flat(w,h,15);t=138-noise(3,w,9,70,16)[0]*14;p.put(p.Y>=t,'violet',1.4);p.add((p.Y>=t)&(p.Y<t+2),1)
    for x,W,H,R in((140,8,22,10),(149,9,38,14),(158,18,18,0),(162,8,50,17),(172,8,30,12),(181,7,20,9)):
        y=140;k=p.box(x,y-H,W,H);p.put(k,'violet',2.6);p.add(k&(p.X>=x+W*2//3),-1)
        if R: k=p.poly([(x-2,y-H),(x+W//2,y-H-R),(x+W+1,y-H)]);p.put(k,'blue',2.4);p.add(k&(p.X>x+W//2),-1)
        [p.glow(p.box(x+W//2-1,yy,2,2),'f8c860') for yy in range(y-H+4,y-4,8)]
    firs(p,range(-4,w,7),158,(14,26),t=1.2);firs(p,range(0,w,9),172,(18,30),t=.6);p.put(p.Y>=166,'pine',.4);im.alpha_composite(p.bake([],0,(.62,.70,1.2)));return im
def crag():
    p=Flat(165,100,16);X,Y=p.X,p.Y;x=np.arange(165);s=np.where(x<106,33.,33-20*(np.clip(x-106,0,99)/57.5)**1.3);s[:10]+=(10-x[:10])*.5;edge=33+np.maximum(0,Y-33)*.75+2.5*np.sin(Y*.7)+1.5*np.sin(Y*.31);k=(Y>=s[None,:])&((X>=edge-33+4));p.put(k,'violet',1.3,True)
    for _ in range(46):
        a,b=p.q.uniform(8,165),p.q.uniform(38,100);r=p.q.uniform(5,12);z=p.poly([(a,b-r),(a+r*.9,b-r*.2),(a+r*.4,b+r*.7),(a-r*.7,b+r*.5),(a-r*.8,b-r*.4)])&k;p.t[z]=1.1;p.t[z&(X+Y<a+b-r*.35)]=2.2
    g=k&(Y<s[None,:]+4+(X*7%5>2));p.put(g,'pine',2.4);p.put(k&(Y<s[None,:]+2),'pine',4.6);return p.bake([],0,(.68,.78,1.15))
def sea(h,seed,rows):
    """a bank of cloud, heap behind heap, that joins up with itself every 480 pixels"""
    q=np.random.default_rng(seed);W=480;Y,X=np.mgrid[0:h,0:W];c=np.zeros((h,W,3));a=np.zeros((h,W),bool);n=len(rows)
    for i,cols in enumerate(rows):
        y=h*(.42+.42*i/max(1,n-1));B=[];x=0
        while x<W: r=q.uniform(.3,1)**1.3*h*(.36 if i else .42)+2;B.append((x,y+q.uniform(-.02,.10)*h,r));x+=r*1.1
        for o,f,col in((0,1,cols[0]),(.16,.86,cols[1]),(.40,.52,cols[2])):
            k=np.zeros((h,W),bool)
            for bx,by,r in B: k|=np.hypot((abs(X-bx+r*o*.6+W/2)%W-W/2)*.86,Y-by+r*o)<r*f
            if o==0: k|=Y>=y;a|=k
            c[k&a]=hx(col)
    return out(c,a)
# ----------------------------------------------------------------
PROPS=dict(barrel=(17,21,lambda p:keg(p,2,1,13,19)),crates=(26,25,lambda p:(crate(p,1,13,12),crate(p,13,13,12),crate(p,5,1,12))),armour=(25,46,armour),plant=(23,29,plant),stool=(13,8,stool),anvil=(26,23,anvil),coal=(32,17,coal),grind=(25,24,grind),cauldron=(42,33,cauldron),altar=(75,75,altar),brazier=(13,27,brazier),books=(17,15,books),fountain=(88,72,lambda p:fountain(p)),cart=(48,31,cart),post=(17,56,post),bench=(32,15,bench),flowers=(20,16,flowers),hay=(26,17,hay),tent=(66,64,tent))
IN=((.86,.86,1.06),(1.22,.96,.74))
def one(a):
    n,s=a
    return dict(st_wall=street,st_mid=mid,st_back=back,hall_wall=lambda:hall(s),in_smithy=smithy,in_alchemy=alchemy,in_shrine=lambda:shrine(s),room_yard=yard,tt_valley=valley,tt_crag=crag,
        st_floor=lambda:floor(1145,'cob',51),hall_floor=lambda:floor(656,'wood',52,[(200,F+4,110,.6,1),(320,F+20,90,.35,.6)],-.4,(.90,.86,1.04),(1.2,.98,.76),(-62,40,118,166)),
        in_smithy_f=lambda:floor(372,'stone',53,[(160,F+2,110,.7,1),(65,F,50,.4,1)],-.6,*IN),in_alchemy_f=lambda:floor(372,'wood',54,[(208,F+24,100,.5,.5),(65,F,50,.4,1)],-.5,(.90,.84,1.10)),in_shrine_f=lambda:floor(372,'stone',55,[(202,F+30,120,.7,0),(65,F,50,.4,1)],-.9,(.72,.82,1.20)),
        tt_cloud0=lambda:sea(32,3,(("3a3876","5a5296","8674b4"),("2e2c66","4a4488","7264a8"))),tt_cloud1=lambda:sea(42,9,(("4a4488","6c60a4","9c88c4"),("38367a","544c94","7c6cb0"),("2c2a62","403c86","5a5098"))))[n]()
def everything(O,stills):
    """O holds the townsfolk already painted; stills are the heroes for the statues"""
    from concurrent.futures import ProcessPoolExecutor as Ex
    guests=[(np.array(O[k].crop((12,18,72,66)))[::2,::2],x) for k,x in(("p_witch",36),("p_traveller",68),("p_farmer",374),("p_elf",420),("p_mage",448),("p_veteran",492))]
    J=[(k,guests if k=='hall_wall' else stills) for k in("st_wall","st_floor","hall_wall","hall_floor","in_smithy","in_alchemy","in_shrine","room_yard","in_smithy_f","in_alchemy_f","in_shrine_f","st_back","st_mid","tt_valley","tt_crag","tt_cloud0","tt_cloud1")]
    with Ex(3) as ex: R=dict(zip([k for k,_ in J],ex.map(one,J)))
    R.update(st_sky=sky(),st_far=far(),st_vista=vista(),tt_sky=tsky(),f_horse0=critters.horse(0),f_horse1=critters.horse(1));R.update({f"st_cloud{i}":c for i,c in enumerate(clouds())});R.update({"f_"+k:P_(*v) for k,v in PROPS.items()})
    im=Image.new("RGBA",(88,90));im.paste(R["f_fountain"].crop((0,0,88,66)),(0,24));s=critters.statue();im.alpha_composite(s,(34,46-s.height));R["f_fountain"]=im
    L,pts=lamp();everything.lamp=pts;R.update(f_ring=ring(False),f_ring_on=ring(True),f_armour=critters.armour(),f_table0=table(0),f_table1=table(1),f_table2=table(2),f_counter=counter(111,25,5,'blue'),f_acounter=counter(67,24,3,'violet',True),f_stall0=stall(0),f_stall1=stall(1),f_stall0b=stall(0,True),f_stall1b=stall(1,True),f_pigeon=critters.pigeon(),f_cat=cat(),f_fire=fire(),f_lamp=L,f_lens=lens(),f_fore=fore())
    R={k:up(v) for k,v in R.items()};R["f_halo"]=halo();return R
if __name__=="__main__":
    import sys,json,base64,io,time;out_=sys.argv[1];P=json.load(open("../.cache/art.json"))["pics"];O={k:Image.open(io.BytesIO(base64.b64decode(v.split(",")[1]))).convert("RGBA") for k,v in P.items()}
    def still(k): a=np.array(O[k].crop((0,0,100,100)));a[(a[...,:3]==(83,69,69)).all(2)]=0;im=Image.fromarray(a);return np.array(im.crop(im.getbbox()))
    R=everything(O,[still("fm_"+k+"_idle") for k in("soldier","archer","priest","wizard","templar","axeman")]);[v.save(f"{out_}/{k}.png") for k,v in R.items()]
    for k,v in R.items():
        if k in P and O[k].size!=v.size: print("SIZE",k,O[k].size,v.size)
