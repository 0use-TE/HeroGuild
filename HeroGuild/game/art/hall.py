"""The guild hall, 640x360. Wall, floor in true perspective, and free-standing furniture as separate pictures.
Depth: a row on screen is y (224 at the wall .. 360 at the lens) and everything on it is scaled by scale(y)."""
import numpy as np
from PIL import Image
from paint import Paint,noise,rgb,NAMES
W=1200;WALL=224;S0=.84;S1=1.14;scale=lambda y:S0+(S1-S0)*(y-WALL)/136
WX=lambda wx:(wx-556)/S0+W/2                                                               # wall pixel -> world
def crest(p,cx,cy,r=1.):
    k=p.box(cx-8,cy-9,17,10)|(((p.X-cx)/8.4)**2+((p.Y-cy-1)/10)**2<=1)&(p.Y>=cy);p.put(k,'gold',.62);i=p.box(cx-6,cy-7,13,8)|(((p.X-cx)/6.4)**2+((p.Y-cy-1)/8)**2<=1)&(p.Y>=cy);p.put(i,'blue',.5+(p.X<cx)*.1)
    p.r(cx,cy-6,1,12,'iron',.95);p.r(cx-3,cy+2,7,1,'gold',.8);p.r(cx,cy+6,1,2,'gold',.7)
def lantern(p,x,y,L,s=1):
    p.r(x,y-10,1,6,'iron',.3);p.r(x-4,y-4,9,2,'iron',.45);p.glow(p.box(x-3,y-2,7,8),'ffb84c');p.glow(p.box(x-2,y-1,5,6),'ffdc80');p.glow(p.box(x-1,y+1,3,3),'fffbe0');p.r(x-3,y-2,1,8,'iron',.3);p.r(x+3,y-2,1,8,'iron',.3);p.r(x-4,y+6,9,2,'iron',.4);L.append((x,y+2,92,78,.62*s,1.));L.append((x,y+2,26,24,.4*s,1.))
def bottle(p,x,y,h,mat,t): p.r(x,y-h,4,h,mat,t);p.r(x,y-h,1,h,mat,t+.28);p.r(x+3,y-h,1,h,mat,t-.18);p.r(x+1,y-h-3,2,3,mat,t-.05);p.r(x+1,y-h-4,2,1,'leath',.6);p.r(x+1,y-h+3,2,2,'paper',.6)
def shelves(p,x,y,w,h,rows):
    q=p.q;p.planks(p.box(x,y,w,h),'dark',9,.34);p.shade(p.box(x,y,w,h),.8);step=h//rows
    for r in range(rows):
        b=y+step*(r+1)-3;a=x+4
        while a<x+w-9:
            v=q.random()
            if v<.5: bottle(p,a,b,int(q.integers(8,13)),q.choice(['green','blue','red','gold','leath']),q.uniform(.4,.6));a+=6
            elif v<.7:
                for _ in range(int(q.integers(3,6))):
                    if a>x+w-7: break
                    hh=int(q.integers(9,14));m=q.choice(['red','blue','green','leath']);p.r(a,b-hh,3,hh,m,.46);p.r(a,b-hh,1,hh,m,.66);p.r(a,b-hh+2,3,1,'gold',.6);a+=3
                a+=2
            elif v<.88: p.turned(a,b-9,8,9,'leath' if q.random()<.5 else 'iron',.55);p.r(a,b-10,8,1,'bone',.8);p.r(a+8,b-7,2,1,'iron',.5);p.r(a+9,b-7,1,4,'iron',.5);a+=13
            else: p.turned(a,b-8,10,8,'paper',.45);p.r(a+1,b-10,8,2,'leath',.5);a+=13
        p.shade(p.box(x,b-step+3,w,5),.55);p.beam(x-1,b,w+2,3,'wood',.58,False);p.shade(p.box(x,b+3,w,2),.6)
    p.beam(x-5,y-2,5,h+2);p.beam(x+w,y-2,5,h+2);p.beam(x-8,y-8,w+16,7,'wood',.6);p.r(x-8,y-9,w+16,1,'gold',.45)
def silhouettes(p,people,y):
    """people up on the gallery, kept in the wall's own colours so they stay in the distance"""
    for im,x in people:
        a=np.array(im);h,w=a.shape[:2];lum=a[...,:3].mean(2)/255
        for yy in range(h):
            for xx in range(w):
                Y,X=y-h+yy,x+xx
                if a[yy,xx,3]>0 and 0<=Y<p.h and 0<=X<p.w: p.m[Y,X]=NAMES.index('plast');p.t[Y,X]=.16+lum[yy,xx]*.62;p.em[Y,X]=False
def wall(people):
    p=Paint(1112,WALL,5);X,Y=p.X,p.Y;L=[];full=p.box(0,0,1112,WALL)
    p.plaster(full,.46);p.planks(p.box(0,150,1112,74),'dark',13,.46)
    # ---- gallery bays, left and right: a second floor with rooms, lamps and people
    for x0,x1 in((0,190),(690,1112)):
        p.planks(p.box(x0,0,x1-x0,124),'dark',12,.42);p.shade(p.box(x0,0,x1-x0,124),.92);p.r(x0,92,x1-x0,2,'wood',.5)
        for a in range(x0+14,x1-40,94):
            k=p.box(a,72,28,50)|p.ell(a+13.5,72,14,12);p.put(k,'dark',.2);k=p.box(a+3,74,22,48)|p.ell(a+13.5,74,11,9);p.planks(k,'wood',7,.46);p.r(a+3,90,22,2,'iron',.4);p.r(a+3,110,22,2,'iron',.4);p.r(a+21,98,2,3,'gold',.8);p.r(a+9,80,9,6,'gold',.5)
            fx=a+48;p.r(fx-2,66,26,22,'wood',.5);p.bevel(fx-2,66,26,22);p.r(fx,68,22,18,'green' if a%4 else 'blue',.42);q=noise(p.h,p.w,4,9,p.seed());p.add(p.box(fx,68,22,18),(np.floor(q*4)/3-.5)*.3);p.put(p.box(fx,68,22,18)&(Y>79+4*np.sin(X*.4)),'leath',.4)   # a landscape in a frame
            lantern(p,a+37,80,L,.75)
    silhouettes(p,people,113)
    for x0,x1 in((0,190),(690,1112)):
        p.shade(p.box(x0,134,x1-x0,30)&full,np.clip(.45+(Y-134)/30*.55,0,1))
        p.beam(x0,122,x1-x0,12,'wood',.6);p.r(x0,133,x1-x0,2,'dark',.15);p.r(x0,126,x1-x0,1,'gold',.42)
        for a in range(x0+4,x1-4,9): p.turned(a,102,4,20,'wood',.5);p.r(a-1,110,6,3,'wood',.62);p.r(a,113,4,1,'wood',.3)
        p.beam(x0,98,x1-x0,5,'wood',.68);p.r(x0,103,x1-x0,1,'dark',.15)
        for a in range(x0+20,x1-10,46): p.put(p.poly([(a,135),(a+9,135),(a+4,146),(a,150)]),'wood',.5)
    # ---- the middle bay: dressed stone and the great window
    p.stones(p.box(400,0,290,WALL),'stone',13,25,.50);cx=545
    for r,mat,t in((74,'stone',.68),(67,'stone',.36),(63,'iron',.30)): k=(((X-cx)/r)**2+((Y-66)/(r*.94))**2<=1)&(Y<=66)|p.box(cx-r,66,2*r+1,72);p.put(k,mat,t)
    for a in range(12):                                                                    # cut stones round the arch
        an=np.pi*a/11;c,s_=np.cos(an),np.sin(an);p.add(p.line([(cx-66*c,66-62*s_),(cx-76*c,66-72*s_)]),-.3)
    for y in range(70,138,13): p.add(p.box(cx-74,y,8,1),-.28);p.add(p.box(cx+67,y,8,1),-.28)
    G=(((X-cx)/60)**2+((Y-66)/56)**2<=1)&(Y<=66)|p.box(cx-60,66,121,70);q=noise(p.h,p.w,9,9,3);sky=np.floor(q*3)/3
    base=np.array(rgb('f8d890'))[None,None]*(.86+.16*sky[...,None]);p.em[G]=True;p.m[G]=1;p.e[G]=np.clip(base,0,255)[G]
    col=lambda k,c: p.glow(k&G,c)
    rr=np.hypot(X-cx,Y-64);an=(np.degrees(np.arctan2(Y-64,X-cx))+360)%30                    # rose of coloured glass
    for r0,r1,A,B in((44,54,'4e9ac0','2f6aa4'),(30,42,'f0b048','d4703c'),(14,28,'7cc4d0','3f86b4')): k=(rr>r0)&(rr<=r1);col(k&(an<15),A);col(k&(an>=15),B)
    col(rr<=12,'fff4c0');col((rr>r1-0)&(rr<0),'ffffff')
    k=G&(Y>112);col(k&((X//10+Y//12)%2==0),'f4c468');col(k&((X//10+Y//12)%3==0),'5fa8c4')
    sw=(abs(X-cx)<=1)&(Y>36)&(Y<96)|(Y>=78)&(Y<=80)&(abs(X-cx)<9);col(sw,'2c4a80');col((abs(X-cx)<=0)&(Y>36)&(Y<96),'e8fbff')
    lead=G&((abs(rr-13)<.7)|(abs(rr-29)<.7)|(abs(rr-43)<.7)|(abs(rr-55)<.7)|((an<1.6)&(rr>13)&(rr<55))|((Y>112)&(((X-cx)%20==0)|(Y%12==0))));col(lead,'4a2c3a')
    for a in(-31,31): col(p.box(cx+a-1,0,3,WALL),'3a2432')
    col(p.box(cx-60,110,121,2),'3a2432');p.shade(p.box(cx-76,138,153,9),1);p.r(cx-78,137,157,6,'stone',.74);p.bevel(cx-78,137,157,6);p.r(cx-74,143,149,2,'stone',.2)
    L+=[(cx,76,230,170,.78,.75),(cx,76,110,100,.35,.8)]
    # ---- the commission board under the window
    x,w=478,134;p.shade(p.box(x-6,150,w+14,70),.8);p.beam(x-6,150,w+12,64,'wood',.56,False);p.beam(x-9,146,w+18,8,'wood',.68);p.r(x-9,145,w+18,1,'gold',.6);p.r(x,157,w,51,'leath',.52);k=p.box(x,157,w,51);p.add(k,(noise(p.h,p.w,2,2,8)-.5)*.2);p.shade(p.box(x,157,w,3),.6)
    for i in range(40):
        a,b=int(p.q.integers(x+2,x+w-16)),int(p.q.integers(158,192));ww,hh=int(p.q.integers(9,15)),int(p.q.integers(10,16));hh=min(hh,207-b);v=p.q.uniform(.55,.8);p.shade(p.box(a+1,b+1,ww+1,hh+1),.72);p.r(a,b,ww,hh,'paper',v);p.ao[b:b+hh,a:a+ww]=1;p.r(a,b,ww,1,'paper',v+.15)
        for c in range(b+4,b+hh-2,3): p.r(a+2,c,ww-4-int(p.q.integers(0,3)),1,'paper',.28)
        p.r(a+ww//2,b,2,2,'red',.62)
        if i%7==0: p.put(p.ell(a+ww-3,b+hh-3,2.4,2.4),'red',.55)
    for a in(x-2,x+w-3): p.r(a,214,5,10,'wood',.4)
    crest(p,cx,140)
    for a,m in((412,'red'),(650,'blue')): p.cloth(a,44,28,84,m,emblem=crest)
    # ---- the great hearth, with a dragon's skull over it
    cx=295;p.stones(p.box(200,0,190,WALL),'stone',12,22,.42);p.stones(p.box(cx-52,0,104,150),'stone',11,20,.55);p.shade(p.box(cx+52,0,9,150),.6);p.shade(p.box(cx-56,0,4,150),.8)
    p.stones(p.box(cx-70,146,140,78),'stone',13,20,.60);p.shade(p.box(cx+70,150,8,74),.6)
    p.beam(cx-78,138,156,10,'wood',.70);p.r(cx-78,137,156,1,'gold',.7);p.shade(p.box(cx-72,148,144,5),.55)
    k=p.box(cx-38,176,77,48)|p.ell(cx,176,38.5,18);ring=(p.ell(cx,176,46,26)&(Y<=176)|p.box(cx-46,176,93,48))&~k;p.put(ring,'stone',.72+(((np.degrees(np.arctan2(Y-176,X-cx))+360)%20<2)&(Y<=176))*-.35-((Y>176)&(Y%12==0))*.35);p.stones(k,'stone',7,12,.40);p.shade(k,np.clip(.55+abs(X-cx)/80,0,1))
    p.glow(k&(((X-cx)/33)**2+((Y-224)/34)**2<1),'5c1c22')
    for a,b in((cx-26,216),(cx-8,218),(cx+6,215)): p.turned(a,b,22,7,'dark',.4);p.r(a,b,22,2,'wood',.4);p.glow(p.box(a+4,b+5,12,1),'ff7a30')
    for a in(cx-64,cx+56): p.turned(a,122,6,15,'gold',.55);p.r(a-1,134,8,3,'gold',.65);p.r(a+2,116,2,6,'bone',.9);p.glow(p.box(a+2,112,2,4),'ffd878');L.append((a+3,114,46,42,.4,1))
    for a in(cx-44,cx-20,cx+14,cx+34): p.turned(a,128,9,9,('leath','iron','red','green')[a%4],.5)
    L+=[(cx,206,190,120,1.0,1.),(cx,206,80,64,.6,1.)]
    bx,by=cx,84                                                                            # skull: horns, brow, sockets, teeth
    for sg in(-1,1):
        pts=[(bx+sg*18,by-14),(bx+sg*34,by-24),(bx+sg*46,by-40),(bx+sg*44,by-56),(bx+sg*39,by-42),(bx+sg*28,by-32),(bx+sg*12,by-24)];p.put(p.poly(pts),'bone',.42+(sg<0)*.12);p.add(p.line([(bx+sg*30,by-26),(bx+sg*44,by-44)],1),.18)
        for d in(22,30,38): p.add(p.line([(bx+sg*d,by-34),(bx+sg*(d+3),by-20)]),-.16)
    k=p.poly([(bx-22,by-22),(bx-12,by-29),(bx+12,by-29),(bx+22,by-22),(bx+24,by-8),(bx+15,by+4),(bx+11,by+24),(bx+4,by+30),(bx-4,by+30),(bx-11,by+24),(bx-15,by+4),(bx-24,by-8)]);p.shade(np.roll(np.roll(k,4,0),4,1)&~k,.55);p.put(k,'bone',.66-(X-bx)*.006-(Y-by)*.003)
    for sg in(-1,1): p.put(p.poly([(bx+sg*6,by-12),(bx+sg*18,by-16),(bx+sg*17,by-6),(bx+sg*9,by-3)]),'bone',-.1);p.put(p.poly([(bx+sg*2,by+15),(bx+sg*6,by+12),(bx+sg*5,by+20)]),'bone',0.);p.add(p.line([(bx+sg*5,by-16),(bx+sg*20,by-21)],2),.18)
    p.add(p.line([(bx,by-26),(bx,by+8)]),-.14);p.add(p.line([(bx-7,by-2),(bx-4,by+14)]),-.12);p.add(p.line([(bx+7,by-2),(bx+4,by+14)]),-.14)
    for a in range(-10,11,4): p.put(p.poly([(bx+a-1,by+27),(bx+a+2,by+27),(bx+a,by+34)]),'bone',.8)
    for a,sg in((226,1),(364,-1)):                                                         # crossed blades either side
        p.put(p.ell(a,84,15,17),'wood',.45);p.put(p.ell(a,84,13,15),'red' if sg>0 else 'blue',.48+(X<a)*.1);p.put(p.ell(a,84,4,4),'gold',.7);p.put(p.line([(a-22,58),(a+20,112)],3),'iron',.72);p.put(p.line([(a+22,58),(a-20,112)],3),'iron',.6)
        for q_ in(-1,1): p.put(p.line([(a+q_*11,104),(a+q_*20,98)],3),'gold',.6)
    # ---- the way out
    cx=100;k=p.box(cx-38,166,77,58)|p.ell(cx,168,38.5,30);p.put(k,'stone',.62+((np.degrees(np.arctan2(Y-168,X-cx))%18<2)&(Y<168))*-.3-((Y>=168)&(Y%13==0))*.3)
    k=p.box(cx-29,168,59,56)|p.ell(cx,169,29.5,24);p.put(k,'dark',.1);k=p.box(cx-27,170,55,54)|p.ell(cx,171,27.5,22);p.planks(k,'wood',8,.56);p.r(cx,148,1,76,'dark',.1)
    for y in(172,206):
        p.put(p.box(cx-27,y,55,4)&k,'iron',.45);p.add(p.box(cx-27,y,55,1)&k,.2)
        for a in range(cx-24,cx+27,7): p.r(a,y+1,2,2,'iron',.8)
    for a in(cx-6,cx+4): p.put(p.ell(a+1,192,3.4,3.4),'gold',.6);p.put(p.ell(a+1,192,1.6,1.6),'dark',.2)
    p.put(p.box(cx-34,140,69,1),'gold',.1);p.r(cx-24,138,49,9,'wood',.66);p.bevel(cx-24,138,49,9);[p.r(cx-18+a,141,5,3,'gold',.8) for a in range(0,36,8)]
    lantern(p,cx-50,170,L);lantern(p,cx+51,170,L)
    p.r(20,164,22,3,'wood',.6)
    for a,m in((22,'leath'),(30,'green'),(37,'blue')): p.put(p.poly([(a-1,167),(a+5,167),(a+7,194),(a-3,196)]),m,.42+(X-a)*-.02)   # cloaks on pegs
    # ---- the bar: bottle shelves, kegs, stairs to the rooms
    shelves(p,716,150,84,62,3);shelves(p,826,150,84,62,3);lantern(p,808,158,L,1.1)
    for a,b in((936,186),(970,186),(953,158)):
        for r,m,t in((16,'iron',.35),(15,'wood',.40),(13,'wood',.60)): p.put(p.ell(a+16,b+16,r,r),m,t+(Y<b+12)*.06)
        for c in range(-10,12,5): p.add(p.box(a+16+c,b+4,1,24)&p.ell(a+16,b+16,13,13),-.16)
        p.put(p.ell(a+16,b+16,14,14)&~p.ell(a+16,b+16,12.4,12.4),'iron',.5);p.r(a+15,b+20,3,5,'gold',.7);p.r(a+13,b+19,7,1,'gold',.85)
    for i in range(12):                                                                    # stairs
        a,b=1006+i*9,215-i*8;p.stones(p.box(a,b,1112-a,WALL-b),'dark',9,22,.44) if i==0 else p.r(a,b,1112-a,WALL-b,'dark',.40-i*.005);p.r(a-2,b,1112-a+2,3,'wood',.72);p.r(a,b+3,1112-a,2,'dark',.15)
    for i in range(0,12,2): p.turned(1010+i*9,191-i*8,4,24,'wood',.52)
    p.put(p.poly([(1004,190),(1104,102),(1104,97),(1004,185)]),'wood',.7);p.turned(1002,180,8,42,'wood',.6);p.put(p.ell(1006,177,5,5),'gold',.65)
    # ---- the frame of the hall: posts with stone feet, curved braces, tie beams, dark roof
    P=[(-10,26),(188,24),(388,26),(678,26),(904,18),(1092,30)];dark=np.zeros_like(full)
    for (a,w),(b,_) in zip(P,P[1:]):
        x0,x1=a+w,b;c=(x0+x1)/2;rx=(x1-x0)/2;ry=62 if rx<130 else 58;o=(((X-c)/rx)**2+((Y-66)/ry)**2>1)&(Y<66)&(X>=x0)&(X<x1);i=(((X-c)/(rx-11))**2+((Y-66)/(ry-11))**2>1)&(Y<66)&(X>=x0)&(X<x1)&~o
        g=noise(p.h,p.w,7,7,p.seed());p.shade(np.roll(o|i,7,0)&~(o|i),.6);p.put(o,'dark',.16+(np.floor(g*3)/3)*.05);p.put(i,'wood',.52+(np.floor(g*4)/3-.5)*.12);e=i&np.roll(~(o|i),-1,0);p.add(e,-.2);e=i&np.roll(o,1,0);p.add(e,.2)
        if a!=388: p.beam(x0,20,x1-x0,9,'wood',.5)
    for a,w in P:
        if a==904: p.beam(a,132,w,WALL-132);continue
        p.shade(p.box(a+w,0,7,WALL),.62);p.shade(p.box(a-4,0,4,WALL),.8);p.beam(a,0,w,WALL,'wood',.60);p.r(a+w//2,30,1,170,'wood',.3)
        for y in(60,128): p.r(a-3,y,w+6,7,'wood',.72);p.bevel(a-3,y,w+6,7,.14,-.3);p.r(a-1,y+8,w+2,1,'dark',.1);[p.r(a+k,y+2,2,2,'gold',.7) for k in(2,w-4)]
        p.stones(p.box(a-5,198,w+10,26),'stone',13,18,.62);p.r(a-7,195,w+14,4,'stone',.78);p.bevel(a-7,195,w+14,4)
    for a in(224,): lantern(p,a,40,L,.5)
    L+=[(870,196,250,110,.42,1),(1010,180,150,120,.40,1),(100,196,150,90,.3,1),(295,90,150,130,.30,1),(870,60,300,110,.22,1)]
    p.shade(p.box(0,WALL-4,1112,4),.6);p.shade(full,np.clip(.42+Y/70,0,1))
    A,H=p.light(.36,L);return p.bake(A,H)
def floor():
    w,h=1312,136;p=Paint(w,h,9);Yy=p.Y+WALL;s=scale(Yy+.5);X=(p.X-w/2+.5)/s+W/2;Z=1/s;L=[]
    bw=30;I=np.floor(X/bw).astype(int)+20;u=X-np.floor(X/bw)*bw;r=np.random.default_rng(4);n=I.max()+2;of=r.uniform(-.06,.06,(n,9));sh=r.uniform(0,1,n)
    zz=(Z-Z.min())/(Z.max()-Z.min());J=np.floor(zz*3.2+sh[I]*3).astype(int);jn=J!=np.roll(J,1,0);jn[0]=False                    # board ends, staggered
    grain=noise(700,n*bw+60,60,2.2,21);gx=np.clip((X+20*bw).astype(int),0,grain.shape[1]-1);gy=np.clip((zz*600).astype(int),0,699);t=.52+of[I,np.clip(J,0,8)]+(np.floor(grain[gy,gx]*4)/3-.5)*.12
    blot=noise(h,w,14,60,33);t+=(blot>.72)*.05-(blot<.24)*.06;t=np.where(u<1.3/s,.18,np.where(u<2.6/s,t+.12,t));t=np.where(jn,.2,t);t=np.where(np.roll(jn,1,0),t+.1,t);p.put(p.m==0,'wood',t)
    nail=np.roll(jn,2,0)&((abs(u-5)<.8)|(abs(u-bw+5)<.8));p.put(nail,'iron',.3)
    # a long carpet from the board to the lens, worn in the middle
    cx=WX(545);d=abs(X-cx);k=(d<84)&(Yy>234)&(Yy<340);v=noise(h,w,3,5,44);p.put(k,'red',.41+(v>.76)*.05-(v<.2)*.05)
    e=k&((d>74)&(d<79)|(Yy<239)&(Yy>236)|(Yy>333)&(Yy<336));p.put(e,'gold',.55+((X//5+Yy//3)%2)*.12);dm=(abs(((X-cx+13)%26)-13)/13+abs(((zz*8)%1)-.5)*2);m=k&(d<62)&(dm<.36)&(((X-cx+13)//26+zz*8//1)%2==0);p.put(m,'gold',.46);p.put(m&(dm<.2),'blue',.5)
    fr=(d<84)&((Yy>=340)&(Yy<343)|(Yy>231)&(Yy<=234))&((X%5)<2.5);p.put(fr,'gold',.5)
    p.ao*=np.clip(.55+(Yy-WALL)/14,0,1)
    A=np.full((h,w),.44);H=np.zeros((h,w))
    for wx,y,rx,ry,q,wm in((295,226,250,74,.95,1),(295,226,110,34,.45,1),(545,262,270,150,.42,.7),(100,232,150,50,.3,1),(808,232,230,90,.5,1),(1030,250,180,100,.32,1),(295,330,260,60,.12,1)):
        q_=np.clip(1-np.sqrt(((X-WX(wx))/rx)**2+((Yy-y)/ry)**2),0,1)**1.4*q;A+=q_;H+=q_*wm
    for off,ww,q in((-58,34,.22),(4,34,.26),(66,34,.22)):                                    # window light falling across the boards
        c=cx+off*1.25+(Yy-WALL)*.5;b=np.clip((ww-abs(X-c))/14,0,1)*(Yy>250)*(Yy<344)*q;A+=b;H+=b*.8
    A*=np.clip(1.12-(Yy-300)/150,.6,1);return p.bake(A,H)
def everything(people): return dict(hall_wall=wall(people),hall_floor=floor())
