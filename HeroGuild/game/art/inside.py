"""Rooms you can walk into from the street, the training yard, and the things that stand in them. 720 px of world each."""
import numpy as np
from PIL import Image
from paint import Paint,noise,rgb,NAMES
from street import window,lamp,lit,crest,shingles,tree,bush,awning,scale,WALL
from furniture import new,done,mug,bottle,candle,barrel
W=720;TW=712;wx=lambda u:int(round((2*u-360)*.84+356))
def ground(kind,seed,lamps,amb=.44,rug=None,cool=(.80,.86,1.10)):
    w,h=744,136;p=Paint(w,h,seed);Yy=p.Y+WALL;s=scale(Yy+.5);X=(p.X-w/2+.5)/s+W/2;Z=1/s;zz=(Z.max()-Z)/(Z.max()-Z.min());r=np.random.default_rng(seed)
    if kind=='planks':
        bw=30;I=np.floor(X/bw).astype(int)+9;u=X-np.floor(X/bw)*bw;n=I.max()+2;of=r.uniform(-.06,.06,(n,9));sh=r.uniform(0,1,n);J=np.floor(zz*3.2+sh[I]*3).astype(int);jn=J!=np.roll(J,1,0);jn[0]=False
        gr=noise(700,n*bw+60,60,2.2,seed+1);t=.52+of[I,np.clip(J,0,8)]+(np.floor(gr[np.clip((zz*600).astype(int),0,699),np.clip((X+9*bw).astype(int),0,gr.shape[1]-1)]*4)/3-.5)*.12;t=np.where(u<1.3/s,.18,np.where(u<2.6/s,t+.12,t));t=np.where(jn,.2,t);t=np.where(np.roll(jn,1,0),t+.1,t);p.put(p.m==0,'wood',t)
    else:
        z=zz*7.;J=np.floor(z).astype(int);v=z-J;cw=62.;q=(X+(J%2)*31)/cw;I=np.floor(q).astype(int);u=q-I;hs=((I*7385609)^(J*1934966))%1000/1000.;e=np.minimum(u,1-u)*cw;ev=np.minimum(v,1-v)*19.;d=np.minimum(e,ev);n=noise(h,w,7,14,seed+2)
        t=.5+(hs-.5)*.14+(n>.7)*.05-(n<.26)*.06;t=np.where(d<1.3,.2,np.where((ev<3)&(v<.5)|(e<2.8)&(u<.5),t+.12,np.where(d<2.8,t-.1,t)));p.put(p.m==0,'stone',t)
    if rug:
        cx,cy,R,m=rug;q=np.hypot(X-cx,(zz-cy)*330);k=q<R;an=np.degrees(np.arctan2((zz-cy)*330,X-cx))+360;p.put(k,m,.42+(noise(h,w,3,5,9)-.5)*.1);p.put(k&(q>R-9)&(q<R-4),'gold',.56);p.put(k&(q>R-26)&(q<R-23),'gold',.5);p.put(k&(q>R*.42)&(q<R*.42+4),'gold',.5);p.put(k&(q>R*.45)&(q<R-28)&(an%30<3),'gold',.46)
        tri=lambda n,o=0:np.abs(((an+o)/(360/n))%1-.5)*2;st=k&((q<R*.40*(.30+.70*tri(4)**1.8))|(q<R*.30*(.40+.60*tri(4,45)**1.8)));p.put(st,'gold',.66);p.put(st&(((an/45)%1)<.5),'paper',.66);p.put(k&(q<R*.07),m,.5)
    p.ao*=np.clip(.55+(Yy-WALL)/14,0,1);A=np.full((h,w),amb);H=np.zeros((h,w))
    for u_,y,rx,ry,q_,wm in lamps: f=np.clip(1-np.hypot((X-2*u_)/rx,(Yy-y)/ry),0,1)**1.4*q_;A+=f;H+=f*wm
    A*=np.clip(1.12-(Yy-300)/150,.6,1);return p.bake(A,H,cool=cool)
def exit_door(p,L):
    from street import door
    door(p,wx(36),44,62,L)
def posts(p,xs,mat='wood',top=20):
    for a in xs: p.shade(p.box(a+20,0,6,WALL),.66);p.beam(a,0,20,WALL,mat,.56);p.stones(p.box(a-4,200,28,24),'stone',12,16,.6);p.r(a-6,197,32,4,'stone',.76)
    for y in(top,): p.beam(0,y,TW,12,mat,.6);p.shade(p.box(0,y+12,TW,8),.6)
def finish(p,L,amb,**k): p.shade(p.box(0,0,TW,WALL),np.clip(.45+p.Y/60,0,1));p.shade(p.box(0,WALL-4,TW,4),.6);A,H=p.light(amb,L);return p.bake(A,H,**k)
def sword(p,x,y,l,t=.75): p.r(x,y,3,l,'iron',t);p.r(x,y,1,l,'iron',t+.2);p.r(x-3,y+l,9,2,'gold',.6);p.r(x,y+l+2,3,7,'leath',.45);p.r(x,y+l+9,3,2,'gold',.7)
def axe(p,x,y,l): p.r(x,y,3,l,'wood',.56);k=p.poly([(x+3,y+2),(x+13,y-3),(x+15,y+8),(x+12,y+17),(x+3,y+12)]);p.put(k,'iron',.7);p.add(k&(p.X>x+11),.2)
def smithy():
    p=Paint(TW,WALL,201);X,Y=p.X,p.Y;L=[];p.stones(p.box(0,0,TW,WALL),'stone',14,26,.46);p.planks(p.box(0,178,TW,46),'dark',13,.44);p.r(0,175,TW,4,'wood',.56)
    exit_door(p,L)
    cx=wx(150);p.stones(p.box(cx-74,128,148,96),'stone',13,22,.56);k=p.poly([(cx-78,128),(cx-34,30),(cx+34,30),(cx+78,128)]);p.stones(k,'stone',12,20,.5);p.add(k&(X<cx-20),.05);p.shade(k&(X>cx+20),.82);p.stones(p.box(cx-34,0,68,34),'stone',11,18,.46);p.beam(cx-84,124,168,11,'iron',.5);[p.r(a,128,3,3,'iron',.8) for a in range(cx-78,cx+80,14)]
    k=p.box(cx-48,152,96,46)|p.ell(cx-.5,152,48,17)&(Y<=152);ring=(p.box(cx-56,152,112,46)|p.ell(cx-.5,152,56,25)&(Y<=152))&~k;p.put(ring,'stone',.7-((np.degrees(np.arctan2(Y-152,X-cx))%18<2)&(Y<152)|(Y>=152)&(Y%12==0))*.32);p.stones(k,'dark',7,12,.34);[p.glow(k&(((X-cx)/a)**2+((Y-200)/b)**2<1),c) for a,b,c in((50,40,'4a1a1c'),(44,26,'8a2c1c'),(38,15,'d85a20'))]
    for i in range(46): a=cx-42+int(p.q.integers(0,84));b=186+int(p.q.integers(0,13));p.dot(a,b,4,3,'dark',.22) if i%3 else p.glow(p.ell(a,b,3,2.4),p.q.choice(['ff9a30','ffc850','f06a20']))
    p.stones(p.box(cx-62,198,124,26),'stone',9,20,.62);p.r(cx-64,196,128,4,'stone',.78);L+=[(cx,186,250,170,1.0,1),(cx,190,110,80,.6,1)]
    bx=cx+100;p.put(p.poly([(bx-14,168),(bx+26,156),(bx+26,190),(bx-14,178)]),'leath',.5);[p.add(p.box(a,150,2,50)&p.poly([(bx-14,168),(bx+26,156),(bx+26,190),(bx-14,178)]),-.2) for a in range(bx-8,bx+26,7)];p.r(bx-26,171,14,5,'iron',.6);p.beam(bx+24,150,6,72,'wood',.5);p.beam(bx-6,196,6,28,'wood',.45)
    x=wx(222);p.r(x,56,150,84,'dark',.3);p.planks(p.box(x+3,59,144,78),'wood',11,.42,False);p.beam(x-3,52,156,7,'wood',.62);p.beam(x-3,136,156,7,'wood',.6)
    for i in range(4): sword(p,x+14+i*17,66,44-i*5,.62+i*.07)
    axe(p,x+88,68,58);p.put(p.ell(x+128,96,17,20),'iron',.5+(X<x+128)*.14);p.put(p.ell(x+128,96,13,16),'red',.5);p.put(p.ell(x+128,96,4,4),'gold',.8);p.r(x+127,82,3,28,'gold',.6)
    window(p,wx(318),62,36,42,L,True,True,box=False,mull=3);L.append((wx(318)+18,80,150,120,.4,1))
    for r in range(2):
        y=164+r*26;p.beam(x+4,y,146,4,'wood',.62);a=x+10
        while a<x+140:
            q=p.q.random()
            if q<.4: [p.r(a+i*9,y-5,8,5,'gold' if q<.15 else 'iron',.62) or p.r(a+i*9,y-5,8,1,'paper' if q<.15 else 'iron',.9) for i in range(2)];a+=22
            elif q<.7: p.turned(a,y-11,11,11,'iron',.56);p.r(a+2,y-7,7,2,'dark',.05);a+=16
            else: p.turned(a,y-9,9,9,'leath',.5);a+=14
    for a,h in((cx-96,58),(cx-104,48)): p.r(a,224-h,3,h,'wood',.5);p.r(a-3,224-h,9,7,'iron',.7)
    lamp(p,wx(262),42,L,1.2);posts(p,(wx(70),wx(212),wx(352)));return finish(p,L,.42)
def alchemy():
    p=Paint(TW,WALL,202);X,Y=p.X,p.Y;L=[];p.plaster(p.box(0,0,TW,WALL),.44,'plum');p.planks(p.box(0,150,TW,74),'dark',13,.46);p.r(0,146,TW,5,'wood',.6);p.bevel(0,146,TW,5);exit_door(p,L)
    def rack(x,y,w,rows):
        p.planks(p.box(x,y,w,rows*32),'dark',9,.32)
        for r in range(rows):
            b=y+r*32+28;a=x+5
            while a<x+w-12:
                m,c1,c2=[('green','74e08a','c8ffb0'),('blue','5ab8f0','c8f0ff'),('red','f06a58','ffc0a0'),('plum','b878e8','ecc8ff'),('gold','f0b840','fff0a0')][int(p.q.integers(0,5))];h=int(p.q.integers(9,18));ww=int(p.q.integers(8,13));q=p.q.random()
                if q<.75: k=p.ell(a+ww/2,b-h*.42,ww/2,h*.42) if q<.4 else p.box(a,b-h+4,ww,h-4);p.put(k,'iron',.6);kk=k&np.roll(k,1,1)&np.roll(k,-1,1)&(Y>b-h*.62);p.glow(kk,c1);p.glow(kk&(X<a+3)&(X>a),c2);p.r(a+ww//2-1,b-h-2,3,5,'iron',.8);p.r(a+ww//2-1,b-h-4,3,2,'leath',.7);L.append((a+ww/2,b-h/2,20,18,.16,.2))
                else: 
                    for i in range(3): hh=int(p.q.integers(13,20));mm=p.q.choice(['red','blue','green','leath']);p.r(a+i*4,b-hh,4,hh,mm,.46);p.r(a+i*4,b-hh,1,hh,mm,.66);p.r(a+i*4,b-hh+3,4,1,'gold',.6)
                a+=ww+4
            p.shade(p.box(x,b-26,w,5),.6);p.beam(x-2,b,w+4,4,'wood',.6,False)
        p.beam(x-6,y-2,6,rows*32+4);p.beam(x+w,y-2,6,rows*32+4);p.beam(x-9,y-9,w+18,8,'wood',.64);p.r(x-9,y-10,w+18,1,'gold',.5)
    rack(wx(88),62,128,5);rack(wx(262),62,120,5)
    cx=wx(206);k=p.ell(cx,84,46,46);p.put(p.ell(cx,84,52,52),'wood',.46);p.put(p.ell(cx,84,48,48),'gold',.56);p.glow(k,'203a58');rr=np.hypot(X-cx,Y-84)                       # a window full of evening and stars
    c=np.clip((Y-40)/88,0,1)[...,None];sky=np.array(rgb('28386c'))*(1-c)+np.array(rgb('f0a070'))*c;p.e[k]=(np.floor(sky/10)*10)[k];[p.glow(p.box(cx+a,84+b,2,2),'fff8d8') for a,b in((-28,-18),(-12,-30),(10,-22),(24,-26),(30,-6),(-34,0),(2,-36))];p.glow(p.ell(cx+14,72,10,10),'fff0c0');p.e[p.ell(cx+19,69,9,9)]=rgb('34406e')
    for a in(0,): p.put(p.box(cx-1,38,3,92)&k,'wood',.36);p.put(p.box(cx-46,83,92,3)&k,'wood',.36)
    p.put((abs(rr-27)<1.4)&k,'wood',.36);L+=[(cx,84,190,140,.42,.6)]
    x=wx(176);p.beam(x-4,176,110,6,'wood',.66);p.r(x,182,102,42,'dark',.3);p.planks(p.box(x+3,184,96,40),'wood',12,.44);[p.r(a,202,5,3,'gold',.7) for a in(x+24,x+72)]
    p.put(p.ell(x+20,164,11,11),'iron',.62);p.glow(p.ell(x+20,166,8,7),'58c8f0');p.put(p.line([(x+22,154),(x+40,146),(x+60,160)],3),'iron',.75);p.put(p.ell(x+64,168,7,7),'iron',.62);p.glow(p.ell(x+64,170,5,4),'c070f0');p.r(x+17,175,8,2,'gold',.6);p.put(p.ell(x+88,166,8,8),'bone',.72);p.r(x+84,164,3,4,'dark',.1);p.r(x+90,164,3,4,'dark',.1);p.r(x+84,172,8,3,'bone',.6);L.append((x+20,164,50,40,.3,0))
    for a in range(wx(90),wx(345),21):                                                       # bunches of herbs from the beam
        if abs(a-cx)<58: continue
        l=int(p.q.integers(12,26));p.r(a,32,1,8,'leath',.5);m,t=[('green',.5),('leath',.6),('plum',.6),('green',.62)][int(p.q.integers(0,4))];[p.dot(a+p.q.uniform(-5,5)*(i/l+.3),40+i,2.6,2.2,m,t+p.q.uniform(-.1,.1)) for i in range(l)];p.r(a-2,39,5,2,'red',.5)
    lamp(p,wx(74),60,L,1.1);lamp(p,wx(168),60,L);lamp(p,wx(246),60,L);posts(p,(-8,wx(352)));L+=[(wx(230),215,180,90,.4,-.4)];return finish(p,L,.38,cool=(.80,.84,1.06))
def shrine():
    p=Paint(TW,WALL,203);X,Y=p.X,p.Y;L=[];p.stones(p.box(0,0,TW,WALL),'stone',16,32,.5);exit_door(p,L);cx=wx(198)
    k=p.box(cx-62,54,124,170)|p.ell(cx-.5,54,62,48)&(Y<=54);p.put(p.box(cx-70,54,140,170)|p.ell(cx-.5,54,70,56)&(Y<=54),'stone',.76-(((np.degrees(np.arctan2(Y-54,X-cx))%14<1.4)&(Y<54))|((Y>=54)&(Y%16==0)))*.3);p.stones(k,'stone',12,20,.3)
    for r0,c in((58,'14284c'),(46,'1c3e6c'),(34,'2a5c94'),(20,'4a94c8')): p.glow(k&(np.hypot(X-cx,(Y-112)*.8)<r0),c)
    for i in range(16): a=i*np.pi/8;p.glow(k&p.line([(cx+18*np.cos(a),112+20*np.sin(a)),(cx+54*np.cos(a),112+66*np.sin(a))],2),'5ab4e0' if i%2 else '3a80b8')
    L+=[(cx,110,280,190,.75,0),(cx,150,120,90,.4,0)]
    for i,a in enumerate([wx(u) for u in(84,116,148,250,282,314)]+[]):                        # the eight, in stone, each with a flame
        k=p.box(a-19,92,39,92)|p.ell(a+.5,92,19.5,20)&(Y<=92);p.put(p.box(a-23,92,47,92)|p.ell(a+.5,92,23.5,25)&(Y<=92),'stone',.72);p.put(k,'dark',.16)
        b=184;p.put(p.poly([(a-12,b),(a-9,b-44),(a+9,b-44),(a+12,b)]),'stone',.56-(X-a)*.012);p.put(p.ell(a,b-52,8,9),'stone',.68-(X-a)*.02);p.put(p.poly([(a-13,b-38),(a,b-48),(a+13,b-38),(a+10,b-22),(a-10,b-22)]),'stone',.62-(X-a)*.014);p.r(a-1,b-40,3,38,'stone',.86);p.r(a-6,b-34,13,3,'stone',.78);p.r(a-5,b-53,11,2,'stone',.3)
        if i%3==0: p.put(p.poly([(a-9,b-56),(a,b-70),(a+9,b-56)]),'stone',.6)
        elif i%3==1: p.r(a-1,b-68,3,10,'stone',.7);p.r(a-9,b-57,19,3,'stone',.76)
        else: [p.put(p.poly([(a+q*6,b-56),(a+q*13,b-68),(a+q*9,b-54)]),'stone',.7) for q in(-1,1)]
        p.r(a-23,184,47,8,'stone',.78);p.bevel(a-23,184,47,8);p.stones(p.box(a-19,192,39,32),'stone',12,18,.56);p.put(p.poly([(a,196),(a+7,206),(a,217),(a-7,206)]),'blue',.75);p.glow(p.box(a-1,202,3,8),'c8f4ff');L.append((a,200,50,46,.3,0))
    for a in(wx(100),wx(132),wx(266),wx(298),wx(336)):
        p.turned(a-7,28,15,176,'stone',.62);p.r(a-11,22,23,9,'stone',.8);p.bevel(a-11,22,23,9);p.r(a-11,202,23,10,'stone',.76);p.bevel(a-11,202,23,10);p.shade(p.box(a+8,30,5,170),.7)
    p.beam(0,10,TW,13,'stone',.7);p.r(0,18,TW,2,'gold',.55);return finish(p,L,.36,cool=(.78,.90,1.14),warm=(1.1,1.0,.88))
# ---- the training yard is a side-view room, 800x360, floor at 300
def yard():
    w,h=800,360;p=Paint(w,h,204);X,Y=p.X,p.Y;G=300;L=[]
    for t in((70,206,110),(250,196,96),(520,200,120),(720,206,104)): tree(p,*t)
    p.stones(p.box(0,176,w,G-176),'stone',14,28,.5);p.r(0,170,w,8,'stone',.74);p.bevel(0,170,w,8);[p.stones(p.box(a,154,16,18),'stone',9,14,.6) for a in range(4,w,34)]
    for a in range(0,w,16): hh=74+int(p.q.integers(-4,5));p.beam(a,G-hh,15,hh,'wood',.44)
    for y in(G-62,G-22): p.beam(0,y,w,6,'wood',.58)
    for a in(150,424,640): p.cloth(a,182,26,60,p.q.choice(['blue','red']),emblem=lambda p,x,y:crest(p,x,y-8));
    for a in(214,580):
        for r,mm,t in((25,'leath',.5),(22,'gold',.66),(16,'red',.55),(10,'paper',.8),(4,'red',.6)): p.put(p.ell(a,256,r,r),mm,t)
        for b,c in((6,-8),(-5,4)): p.put(p.line([(a+b,256+c),(a+b+20,246+c)],2),'wood',.8);p.r(a+b+18,243+c,5,5,'paper',.9)
        p.beam(a-18,262,5,38,'wood',.5);p.beam(a+14,262,5,38,'wood',.5)
    x=316;p.beam(x,246,84,6,'wood',.62);p.beam(x,284,84,6,'wood',.6);[p.beam(a,240,6,60,'wood',.5) for a in(x-2,x+80)];[sword(p,x+10+i*15,244,36,.66) for i in range(3)];axe(p,x+58,242,50)
    for a in(486,): 
        for bx,by in((a,272),(a+42,272),(a+21,244)): p.r(bx,by,42,28,'gold',.5);[p.r(bx+int(p.q.integers(0,36)),by+int(p.q.integers(1,26)),int(p.q.integers(4,9)),1,'gold',.5+p.q.uniform(-.16,.2)) for _ in range(60)];p.bevel(bx,by,42,28);p.r(bx+12,by,2,28,'leath',.5);p.r(bx+28,by,2,28,'leath',.5)
    for a in(118,468,690): lamp(p,a,206,L,1.4)
    n=noise(h,w,4,11,31);k=p.box(0,G,w,60);p.put(k,'leath',np.where(Y<G+5,.74,np.where(Y<G+9,.62,.5-(Y-G)/60*.22))+(np.floor(n*4)/3-.5)*.12);[p.dot(p.q.uniform(0,w),p.q.uniform(G+10,358),p.q.uniform(2,6),p.q.uniform(1.5,3.4),'stone',p.q.uniform(.2,.4)) for _ in range(90)]
    for a in range(0,w,3):
        if p.q.random()<.3: p.spot(a,G-int(p.q.integers(1,5)),1,5,'green',.55)
    A,H=p.light(.80,L);H+=.6-.4*Y/h;A-=(Y>G+8)*.2;p.shade(p.box(0,G-5,w,5),.75);return p.bake(A,H,cap=1.3,cool=(.84,.84,1.06),warm=(1.15,1.0,.82))
def dummies():
    """straw man at the pack's own size, six poses: still, two sways, wind-up, swing, follow-through"""
    from PIL import ImageDraw
    o=Image.new("RGBA",(700,100))
    for f,(l,a) in enumerate(((0,0),(2,0),(-2,0),(1,0),(-3,-7),(4,8),(2,4))):
        im=Image.new("RGBA",(100,100));d=ImageDraw.Draw(im);K=(0,0,0,255);c=lambda s:rgb(s)+(255,);d.rectangle((45,53,55,56),fill=K);d.rectangle((46,54,54,55),fill=c('6e3f3c'));d.rectangle((48,46,52,54),fill=K);d.rectangle((49,46,51,54),fill=c('8c5642'));m=l//2
        d.rectangle((44+m,38,56+m,50),fill=K);d.rectangle((45+m,39,55+m,49),fill=c('d69a34'));d.rectangle((45+m,39,47+m,49),fill=c('eebe4c'));d.rectangle((53+m,39,55+m,49),fill=c('b47428'));[d.point((45+m+q%11,39+q*7%11),fill=c('8c5024')) for q in range(0,40,3)];d.rectangle((45+m,45,55+m,46),fill=c('8a2c34'))
        d.rectangle((39+m,39+a//4,61+m,43+a//4),fill=K);d.rectangle((40+m,40+a//4,60+m,42+a//4),fill=c('aa724c'));d.line((40+m,40+a//4,60+m,40+a//4),fill=c('c8935c'))
        if a: d.line((58+m,41,68+m,41+a),fill=K,width=4);d.line((59+m,41,67+m,41+a),fill=c('c8d0d8'),width=2)
        d.ellipse((44+l,28,56+l,39),fill=K);d.ellipse((45+l,29,55+l,38),fill=c('e8d0a0'));d.rectangle((45+l,31,46+l,36),fill=c('fff0c8'));d.point((49+l,33),fill=K);d.point((53+l,33),fill=K);d.line((49+l,36,53+l,36),fill=c('8c5642'));d.rectangle((44+l,28,56+l,29),fill=c('7a4a34'));d.rectangle((47+l,26,53+l,28),fill=c('8c5642'));o.paste(im,(f*100,0))
    return o
def anvil():
    p=new(52,46,301);p.turned(14,26,24,19,'wood',.5);p.r(13,30,26,2,'iron',.6);p.r(13,40,26,2,'iron',.6);k=p.poly([(2,8),(12,6),(44,6),(44,14),(34,16),(31,21),(36,25),(16,25),(20,21),(17,16),(10,14)]);p.put(k,'iron',.58);p.add(k&(p.Y<9),.3);p.add(k&(p.Y>20),-.16);p.glow(p.box(24,3,14,3),'ff8a30');p.glow(p.box(26,3,8,2),'ffe080');return done(p,lamps=[(30,4,40,34,.5,1)])
def coal():
    p=new(64,34,302);[p.dot(32+a*26*(1-b*.7),31-b*24,5,4,'dark',p.q.uniform(.2,.5)) for a,b in zip(p.q.uniform(-1,1,150),p.q.random(150))];[p.spot(int(p.q.integers(14,50)),int(p.q.integers(12,30)),2,1,'iron',.75) for _ in range(20)];p.r(50,4,3,26,'wood',.6);p.put(p.poly([(46,20),(58,20),(55,32),(49,32)]),'iron',.65);return done(p)
def grind():
    p=new(50,48,303);p.beam(6,22,5,25,'wood',.5);p.beam(38,22,5,25,'wood',.5);p.beam(4,38,42,5,'wood',.56);k=p.ell(24.5,20,16,16);p.put(k,'stone',.6+((np.hypot(p.X-24.5,p.Y-20)//4)%2)*.05);p.add(p.ell(20,15,9,9),.1);p.put(p.ell(24.5,20,3,3),'iron',.8);p.r(41,18,8,3,'iron',.6);p.r(46,18,3,9,'wood',.6);return done(p)
def cauldron():
    p=new(84,66,304);X,Y=p.X,p.Y
    for a in(22,58): p.put(p.line([(a,56),(a-4 if a<40 else a+4,64)],5),'iron',.4)
    for a,b in((28,60),(42,62),(54,60)): p.turned(a-8,b-4,18,5,'wood',.36)
    [p.glow(p.ell(a,58,3,5),'ff8a30') for a in(32,42,52)];k=p.ell(41.5,36,31,24)&(Y>16);p.put(k,'iron',.4-(X-41)*.006);p.add(k&(((X-30)/9)**2+((Y-34)/11)**2<1),.18);p.put(p.ell(41.5,17,30,8),'iron',.62);p.put(p.ell(41.5,17,26,6),'dark',.1);p.glow(p.ell(41.5,18,25,5),'3fae62');p.glow(p.ell(38,17,17,3),'74e08a');p.glow(p.ell(33,17,6,1.6),'d0ffb8')
    for a in(9,71): p.put(p.ell(a+1.5,26,4,5),'iron',.7)
    return done(p,lamps=[(42,14,70,50,.4,-.5),(42,60,50,30,.4,1)])
def altar():
    p=new(150,150,305);X,Y=p.X,p.Y;c=75
    for i,(w,y) in enumerate(((66,146),(54,136),(42,126))): p.put(p.ell(c,y-6,w,8)|p.box(c-w,y-6,2*w+1,6)|p.ell(c,y,w,8),'stone',.5+i*.04-((X//12)%2)*.03);p.put(p.ell(c,y-6,w,8),'stone',.72+i*.03);p.put(p.ell(c,y-6,w-4,6.4)&~p.ell(c,y-6,w-6,5.4),'gold',.5)
    k=p.poly([(c,4),(c+21,48),(c+15,92),(c,114),(c-15,92),(c-21,48)]);p.put(k,'blue',.6)
    for pts,t in((((c,4),(c-21,48),(c-6,52)),.82),(((c-21,48),(c-6,52),(c-4,96),(c-15,92)),.68),(((c-6,52),(c,4),(c+8,50),(c+5,98),(c-4,96)),.96),(((c+8,50),(c,4),(c+21,48)),.56),(((c-4,96),(c+5,98),(c,114)),.8),(((c+8,50),(c+21,48),(c+15,92),(c+5,98)),.44)): p.put(p.poly(pts)&k,'blue',t)
    for a,b,h in((c-32,118,34),(c+30,120,28),(c-22,124,18),(c+40,126,16)): q=p.poly([(a,b-h),(a+5,b-h*.6),(a+4,b),(a-4,b),(a-5,b-h*.6)]);p.put(q,'blue',.62);p.add(q&(X<a),.22)
    p.put(p.line([(c-3,14),(c-4,60)],2)&k,'paper',.98);return done(p,.9,.1,[(c,60,90,100,.4,0)])
def brazier():
    p=new(26,54,306);[p.put(p.line([(12+a,48),(12,22)],2),'iron',.5) for a in(-9,0,9)];p.put(p.ell(12.5,20,11,5),'iron',.62);p.r(3,14,20,5,'iron',.5);p.bevel(3,14,20,5);p.glow(p.poly([(6,14),(9,4),(12,8),(15,1),(17,9),(20,14)]),'3f98d8');p.glow(p.poly([(9,14),(13,6),(16,14)]),'d8f8ff');return done(p,.8,0,[(12,10,40,36,.4,0)])
def acounter():
    p=new(134,60,307);x=4;w=126;b=58;la=[];p.planks(p.box(x+4,b-28,w-8,28),'wood',12,.42);p.r(x+4,b-4,w-8,4,'dark',.4)
    for a in range(x+9,x+w-34,38): p.r(a,b-23,32,17,'wood',.56);p.bevel(a,b-23,32,17,.16,-.22);p.put(p.ell(a+15.5,b-15,6,6),'plum',.6);p.put(p.ell(a+15.5,b-15,3,3),'green',.75)
    top=p.poly([(x+6,b-40),(x+w-7,b-40),(x+w,b-31),(x-1,b-31)]);p.planks(top,'wood',4,.68,False,.04);p.r(x-1,b-31,w+2,4,'wood',.56);p.r(x-1,b-31,w+2,1,'wood',.9);p.shade(p.box(x,b-27,w,4),.5)
    for a,m,c1,c2 in((16,'red','f06a58','ffd0b0'),(34,'gold','f0a830','fff0a0'),(52,'blue','68c0f8','e0f8ff')): p.put(p.ell(x+a,b-42,7,7),'iron',.66);p.glow(p.ell(x+a,b-41,5.4,5),c1);p.glow(p.ell(x+a-2,b-43,1.6,1.6),c2);p.r(x+a-2,b-53,4,6,'iron',.8);p.r(x+a-2,b-55,4,3,'leath',.7);la.append((x+a,b-42,26,24,.2,.3))
    p.put(p.ell(x+82,b-36,8,2.4),'gold',.66);p.r(x+81,b-52,2,16,'gold',.7);p.r(x+72,b-52,20,1,'gold',.8);[p.put(p.ell(x+a,b-44,4,1.6),'gold',.7) for a in(73,91)];candle(p,x+108,b-33,9,la);return done(p,lamps=la)
def books():
    p=new(34,30,308)
    for i,(w,m) in enumerate(((28,'red'),(25,'blue'),(27,'green'),(20,'plum'))): y=28-i*6;x=3+int(p.q.integers(0,30-w));p.r(x,y-6,w,6,m,.5);p.bevel(x,y-6,w,6);p.r(x+w-3,y-5,2,4,'paper',.8);p.r(x+4,y-6,2,6,'gold',.6)
    return done(p)
# ---- the street
out=lambda p,la=(): done(p,.92,.5,la)
def fountain():
    p=new(176,132,311);X,Y=p.X,p.Y;c=88
    n=noise(132,176,3,6,3);body=(p.ell(c,108,84,20)|p.box(c-84,92,169,16))&~p.ell(c,92,84,20)|p.ell(c,92,84,20);front=Y-92-20*np.sqrt(np.clip(1-((X-c)/84.)**2,0,1))          # height below the rim, following the curve
    ang=np.degrees(np.arcsin(np.clip((X-c)/84.,-1,1)));row=(front//8).astype(int);u=(ang+row*7+200)%14;t=.56-(ang+20)*.0030+(noise(132,176,2,5,4)-.5)*.10+((((ang+row*7+200)//14).astype(int)*7+row*5)%5-2)*.022
    t=np.where((front%8<1.2)|(u<14*.07/np.maximum(.35,np.cos(np.radians(ang)))),t-.2,np.where(front%8<2.4,t+.09,t));p.put(body,'stone',t);p.add(body&(front>13),-.12)
    p.put(p.ell(c,92,84,20),'stone',.78-(X-c)*.0009);lip=p.ell(c,92,84,20)&~p.ell(c,92,76,16.5);an=(np.degrees(np.arctan2((Y-92)*4.2,X-c))+360)%20;p.add(lip&(an<1.6),-.22);p.add(lip&(n>.7),-.07);p.add(p.ell(c,92,84,20)&~p.ell(c,93,84,20),.12);p.put(p.ell(c,92,76,16.5),'stone',.30)
    w=p.ell(c,94,74,14.5);p.glow(w,'245f8c');d=np.hypot((X-c)/74.,(Y-94)/14.5);rp=np.sin(d*26+np.sin(X*.31)*.8+n*3);p.glow(w&(rp>.1),'2f7aac');p.glow(w&(rp>.62)&(d>.22),'4a9cc8');p.glow(w&(rp>.93)&(d>.3),'9adcf0');p.glow(w&(Y<83)&(rp<.4),'1d4c74');p.glow(p.ell(c,95,11,3),'1d4c74')
    [p.put(p.ell(c+a,b,3.4,1.5),'green',.5) or p.spot(c+a-1,int(b)-1,3,1,'green',.72) for a,b in((-52,98),(-46,101),(50,90))];p.dot(c-50,96,1.6,1.2,'red',.8)
    p.turned(c-9,52,19,44,'stone',.6);p.put(p.ell(c,52,38,9)|p.poly([(c-38,52),(c+38,52),(c+12,68),(c-12,68)]),'stone',.54-(X-c)*.003);p.add(p.poly([(c-38,52),(c+38,52),(c+12,68),(c-12,68)])&(np.abs((X-c)/(1+np.maximum(0,68-Y)*.09))%5<1),-.12);p.put(p.ell(c,50,38,8.6),'stone',.78);p.add(p.ell(c,50,38,8.6)&~p.ell(c,51,38,8.6),.1);p.glow(p.ell(c,51,33,6.4),'2f7aac');p.glow(p.ell(c-3,51,26,4.4),'4a9cc4');p.glow(p.ell(c-6,50,20,3),'a8e4f4')
    p.turned(c-5,30,11,20,'stone',.6);p.put(p.poly([(c-9,34),(c-6,14),(c+6,14),(c+9,34)]),'stone',.64-(X-c)*.02);p.put(p.ell(c,10,5.4,6),'stone',.78-(X-c)*.02);p.put(p.line([(c+6,18),(c+16,4)],2),'gold',.74);p.put(p.line([(c-6,20),(c-12,28)],3),'stone',.7);p.put(p.poly([(c-8,8),(c,1),(c+7,8)]),'stone',.7);return out(p)
def stall(k):
    p=new(118,108,320+k);m=('red','blue')[k];[p.beam(a,28,5,78,'wood',.52) for a in(6,106)];p.planks(p.box(6,82,106,24),'wood',11,.5);p.bevel(6,82,106,24);q=p.poly([(8,70),(110,70),(116,82),(2,82)]);p.planks(q,'wood',5,.64,False);p.r(2,82,115,4,'wood',.56);p.r(2,82,115,1,'wood',.86)
    def heap(x,mat,r,rows,t,top=None):                                                    # round things piled up, each lit from the upper left
        for j,n in enumerate(rows):
            for i in range(n):
                a=x+9+(i-(n-1)/2)*(r*2-.4)+p.q.uniform(-.3,.3);b=76-j*(r*1.5);v=t+p.q.uniform(-.05,.05);p.dot(a,b,r+.6,r+.6,mat,v-.26);p.dot(a,b,r,r,mat,v);p.dot(a-r*.35,b-r*.35,r*.45,r*.45,mat,v+.22)
                if top: p.spot(int(a),int(b-r-.5),1,2,top,.45)
    def loaf(x,y,w): p.put(p.ell(x+w/2,y,w/2,3.6)&(Y<=y+2),'leath',.62);p.put(p.ell(x+w/2,y-1,w/2-1,2.4),'gold',.58);[p.put(p.line([(x+a,y-3),(x+a+2,y)],1),'paper',.7) for a in range(3,w-2,4)];p.add(p.box(int(x),int(y+1),w,2)&(p.m>0),-.12)
    Y=p.Y;cr=[11+i*20 for i in range(5)]
    for x in cr: p.r(x,69,18,9,'dark',.16)
    if k==0:
        heap(cr[0],'red',2.5,(4,3,2),.52,'green');loaf(cr[1],76,18);loaf(cr[1]+3,72,13)
        for i in range(5): a=cr[2]+3+i*3;p.put(p.line([(a,77),(a+2-i*.6,63)],3),'leath',.66);p.put(p.line([(a-1,76),(a+1-i*.6,63)],1),'gold',.72);[p.spot(int(a+1),z,2,1,'leath',.42) for z in(66,70,74)]                  # long loaves in a basket
        p.r(cr[2],71,18,7,'wood',.6);[p.spot(cr[2]+a,71+(a//2)%2*2,1,2,'wood',.36) for a in range(1,18,2)]
        for a,b,r in((5,74,4.4),(13,74,4.4),(9,69,4)): p.dot(cr[3]+a,b,r+.5,r+.4,'green',.28);p.dot(cr[3]+a,b,r,r,'green',.52);p.dot(cr[3]+a-1,b-1,r*.6,r*.6,'green',.7);p.put(p.line([(cr[3]+a,b+2),(cr[3]+a,b-2)],1),'green',.84);p.put(p.line([(cr[3]+a-2,b),(cr[3]+a,b+1)],1),'green',.84)
        p.put(p.poly([(cr[4],77),(cr[4],71),(cr[4]+12,68),(cr[4]+17,71),(cr[4]+17,77)]),'gold',.66);p.put(p.poly([(cr[4],71),(cr[4]+12,68),(cr[4]+17,71)]),'gold',.86);[p.dot(cr[4]+a,b,1.3,1.1,'gold',.42) for a,b in((4,74),(10,75),(14,73))]                    # cheese
    else:
        for i,(m,t) in enumerate((('blue',.5),('red',.5),('green',.5))): a=cr[0]+i*6;p.turned(a,64+i%2*2,6,14-i%2*2,m,t+.06);p.r(a,64+i%2*2,6,2,m,.78);p.spot(a+2,64+i%2*2,2,1,m,.3)                                   # rolls of cloth
        for a,h in((1,11),(7,14),(13,9)): p.r(cr[1]+a+1,77-h,2,h-2,'gold',.72);p.r(cr[1]+a,76,4,2,'gold',.56);p.r(cr[1]+a,77-h,4,1,'gold',.9);p.r(cr[1]+a+1,77-h-4,2,4,'paper',.86)                                    # candlesticks
        for a,b in((2,75),(8,75),(5,71),(12,72)): p.r(cr[2]+a-1,b-1,8,4,'paper',.7);p.r(cr[2]+a-1,b-1,8,1,'paper',.92);p.r(cr[2]+a+2,b-1,2,4,'red',.5);p.spot(cr[2]+a-1,b,1,2,'leath',.5)                                    # scrolls
        for i,(g0,g1) in enumerate((('c83848','ff9a90'),('3c8cd8','a8e0ff'),('d89030','fff0a0'))): a=cr[3]+3+i*6;p.put(p.ell(a,73.5,3.2,3.6),'iron',.6);p.glow(p.ell(a,74,2.2,2.4),g0);p.glow(p.box(a-1,72,1,2),g1);p.r(a-1,67,2,4,'iron',.8);p.r(a-1,66,2,1,'leath',.7)
        for i,(m,w) in enumerate((('green',17),('plum',15),('red',13))): y=75-i*4;p.r(cr[4]+(i%2),y,w,3,m,.5);p.r(cr[4]+(i%2),y,w,1,m,.72);p.r(cr[4]+w-2+(i%2),y+1,2,1,'paper',.85);p.r(cr[4]+3,y,1,3,'gold',.7)                    # books
    [p.r(x+3,34,1,4,'iron',.5) or p.turned(x,38,8,7,n,.6) for x,n in((13,'leath'),(97,'gold'))];awning(p,0,8,118,18,('red','blue')[k]);return out(p)
def tent():
    """the fortune teller's: shut until the second batch"""
    p=new(132,128,340);X,Y=p.X,p.Y;c=66;k=p.poly([(c,10),(c+30,52),(c+56,64),(c+60,124),(c-60,124),(c-56,64),(c-30,52)]);an=(X-c)/np.maximum(8,8+(Y-10)*.62);i=np.floor((an+1.2)*5).astype(int);p.put(k,'plum',.44);p.put(k&(i%2==0),'blue',.42);p.add(k,-an*.10);p.add(k&(np.abs((an+1.2)*5%1)<.09),-.2)
    p.put(p.poly([(c-58,62),(c,44),(c+58,62),(c+60,72),(c,56),(c-60,72)]),'gold',.6);[p.put(p.poly([(a,66-abs(abs(a-c)-60)*.17+3),(a+9,66-abs(abs(a+9-c)-60)*.17+3),(a+4,76-abs(abs(a+4-c)-60)*.17+3)]),'plum',.62) for a in range(c-58,c+56,10)]
    q=p.poly([(c,66),(c+17,124),(c-17,124)]);p.put(q,'dark',.10);p.put(p.poly([(c,66),(c+17,124),(c+24,124)]),'gold',.6);p.put(p.poly([(c,66),(c-17,124),(c-24,124)]),'gold',.7);p.r(c-14,96,28,13,'paper',.82);p.bevel(c-14,96,28,13);[p.r(c-11,b,20-j*5,1,'red',.5) for j,b in enumerate((99,102,105))]
    for a,b in((c-38,92),(c+38,92),(c-20,40),(c+16,36)): p.put(p.poly([(a,b-6),(a+2,b-2),(a+6,b),(a+2,b+2),(a,b+6),(a-2,b+2),(a-6,b),(a-2,b-2)]),'gold',.8)
    p.r(c-1,2,3,12,'gold',.7);p.put(p.ell(c,5,5,5)&~p.ell(c+3,4,4,4),'gold',.9);return out(p)
def pots():
    O={}
    for k,(a,b,cc) in dict(heal=('e8485a','ff9a90','ffe0d0'),power=('f09a30','ffd060','fff4b0'),revive=('4a9cf0','90dcff','f0ffff'),haste=('4cb870','a0f0a0','f0ffe0')).items():
        p=Paint(26,26,350);X,Y=p.X,p.Y;q=p.ell(12.5,16,8.6,8);p.put(q,'iron',.55);p.glow(p.ell(12.5,16.5,7,6.4)&(Y>12),a);p.glow(p.ell(11,16.5,4.4,4.6)&(Y>12),b);p.glow(p.ell(9.5,14.8,1.7,1.7),cc);p.r(10,4,6,7,'iron',.75);p.r(9,3,8,2,'iron',.9);p.r(10,0,6,4,'leath',.66)
        if k=='revive': [p.r(x,y,1,1,'paper',.98) for x,y in((14,17),(13,19),(16,15))]
        O["pot_"+k]=done(p,1.,.3)
    return O
def pigeon():
    o=Image.new("RGBA",(80,16))
    for f in range(4):
        p=new(20,16,360);y=10
        if f<2: p.put(p.ell(9,y,6,4),'stone',.62);p.put(p.poly([(1,y-2),(5,y-2),(5,y+2)]),'stone',.4);p.put(p.ell(8,y,4,2.4),'stone',.44);hx,hy=((14,5) if f==0 else (16,11));p.put(p.line([(12,y-1),(hx,hy)],3),'green',.5);p.put(p.ell(hx,hy,2.4,2.4),'blue',.44);p.r(hx+2,hy,2,1,'gold',.7);p.r(8,14,1,2,'red',.6);p.r(11,14,1,2,'red',.6)
        else: p.put(p.ell(9,9,6,2.6),'stone',.62);p.put(p.ell(15,8,2.2,2.2),'blue',.44);p.put(p.poly([(5,8),(12,8),(6,0)] if f==2 else [(5,9),(12,9),(6,15)]),'stone',.74 if f==2 else .44);p.r(17,8,2,1,'gold',.7)
        o.paste(done(p,1.,.4),(f*20,0))
    return o
def fore():
    """dark leaves close to the lens"""
    p=Paint(260,70,370);bush(p,60,60,120,50,420);bush(p,170,66,170,40,420);a=np.array(p.bake(*p.light(.16,[]))).astype(np.uint8);return Image.fromarray(a)
def cart():
    p=new(96,62,330);p.planks(p.box(12,24,66,18),'wood',5,.54,False);p.bevel(12,24,66,18);p.beam(8,20,74,5,'wood',.62);p.beam(76,34,20,4,'wood',.6);[p.dot(14+a,20-b,4,3.4,'gold',.55+c) for a,b,c in zip(p.q.uniform(0,60,130),p.q.random(130)*13,p.q.uniform(-.14,.2,130))]
    for a in(30,): p.put(p.ell(a,46,14,14)&~p.ell(a,46,10.5,10.5),'wood',.6);[p.put(p.line([(a,46),(a+11*np.cos(t),46+11*np.sin(t))],2),'wood',.5) for t in np.arange(0,6.28,.785)];p.put(p.ell(a,46,3,3),'iron',.7)
    p.beam(70,42,4,18,'wood',.5);return out(p)
def post():
    p=new(34,112,331);p.r(15,26,4,82,'iron',.44);p.r(15,26,1,82,'iron',.72);p.put(p.poly([(9,111),(13,100),(21,100),(25,111)]),'iron',.5);p.r(13,60,8,3,'iron',.6);p.r(7,24,20,3,'iron',.6);p.r(9,8,16,16,'iron',.3);p.glow(p.box(11,10,12,13),'ffb84c');p.glow(p.box(13,12,8,9),'ffe08c');p.glow(p.box(15,14,4,5),'fffbe0');p.r(16,10,1,13,'iron',.3);p.put(p.poly([(6,8),(17,0),(28,8)]),'iron',.62);p.cloth(20,34,12,26,'blue',base=.52);return out(p,[(17,16,30,40,.4,1)])
def bench(): p=new(64,30,332);[p.r(a,14,4,15,'iron',.4) for a in(6,54)];p.beam(2,14,60,5,'wood',.62);p.beam(2,3,60,6,'wood',.6);[p.r(a,3,3,12,'iron',.45) for a in(8,52)];return out(p)
def flowers():
    p=new(40,32,333);p.turned(6,16,28,15,'leath',.52);p.r(4,14,32,4,'leath',.68);bush(p,20,11,32,16,46)
    for _ in range(22): p.dot(20+p.q.uniform(-15,15),10+p.q.uniform(-7,5),1.8,1.8,p.q.choice(['red','gold','paper','plum']),.72)
    return out(p)
def hay(): p=new(52,34,334);p.r(2,4,48,28,'gold',.52);[p.spot(int(p.q.integers(2,44)),int(p.q.integers(5,31)),int(p.q.integers(4,9)),1,'gold',.52+p.q.uniform(-.18,.22)) for _ in range(90)];p.bevel(2,4,48,28);[p.r(a,4,2,28,'leath',.5) for a in(14,36)];return out(p)
def laundry():
    p=new(176,40,335);X=p.X;y=3+14*(1-((X-88)/88)**2);p.put(abs(p.Y-y)<.8,'paper',.6)
    for a,w,h,m in((18,18,19,'paper'),(44,14,16,'red'),(66,22,20,'paper'),(98,15,17,'blue'),(120,20,18,'paper'),(146,12,14,'green')): t=3+14*(1-((a+w/2-88)/88)**2);p.put(p.box(a,int(t),w,h),m,.66+np.sin((X-a)*.7)*.08);p.bevel(a,int(t),w,h,.1,-.16)
    return out(p)
def dummy():
    D=dummies();cut=lambda *f:(lambda o:[o.paste(D.crop((i*100,0,i*100+100,100)),(j*100,0)) for j,i in enumerate(f)] and o)(Image.new("RGBA",(100*len(f),100)))
    return dict(dummy_idle=cut(0),dummy_hurt=cut(0,1,2),dummy_attack01=cut(3,4,4,5,6,0))
def everything():
    F=dict(in_smithy=smithy,in_alchemy=alchemy,in_shrine=shrine,room_yard=yard)
    from concurrent.futures import ProcessPoolExecutor as Ex
    J=dict(in_smithy_f=('stone',211,[(150,226,240,80,1.0,1),(150,226,110,40,.5,1),(318,232,120,70,.3,1),(36,232,90,50,.25,1)],.54),in_alchemy_f=('planks',212,[(206,240,210,90,.4,.5),(246,270,130,60,.5,-.6),(74,232,110,60,.3,1),(36,232,90,50,.2,1)],.46,(2*206,.5,120,'plum')),in_shrine_f=('stone',213,[(198,240,260,120,.7,0),(198,240,120,60,.4,0)],.46,(2*198,.42,150,'blue')))
    with Ex(7) as ex: R={k:ex.submit(f) for k,f in F.items()};R.update({k:ex.submit(ground,*a) for k,a in J.items()});O={k:v.result() for k,v in R.items()}
    for k,f in dict(anvil=anvil,coal=coal,grind=grind,cauldron=cauldron,altar=altar,brazier=brazier,acounter=acounter,books=books,fountain=fountain,cart=cart,post=post,bench=bench,flowers=flowers,hay=hay,laundry=laundry).items(): O["f_"+k]=f()
    O["f_stall0"],O["f_stall1"]=stall(0),stall(1);D=dummies();O.update(pots());O["f_tent"]=tent();O["f_pigeon"]=pigeon();O["f_fore"]=fore()
    cut=lambda *f:(lambda o:[o.paste(D.crop((i*100,0,i*100+100,100)),(j*100,0)) for j,i in enumerate(f)] and o)(Image.new("RGBA",(100*len(f),100)))
    O["dummy_idle"]=cut(0);O["dummy_hurt"]=cut(0,1,2);O["dummy_attack01"]=cut(3,4,4,5,6,0);return O
