"""Second chapter: the old mine, the sleeping tomb, the bone centipede, the bone giant and the way up. Rooms come from data/tomb.json, so the picture and the walls cannot drift apart."""
import json,os
import numpy as np
from PIL import Image
import tombkit as K
from tombkit import Pic,BONE,GOLD,WOOD,ROCK,TOMB,IRON,INK,SOUL,ramp,hx,ell,box,cap,poly,curve,grow,blur,sheet,size,shape
HERE=os.path.dirname(os.path.abspath(__file__))
DIM=BONE*np.array([.62,.58,.74]);MID=BONE*np.array([.84,.81,.92]);BACK,FRONT=64,172
gem=lambda c:np.array([hx(c)*k for k in(.45,.75,1,1.45)]).clip(0,255)
# ---- small things, all standing on (x,y)
def lamp(p,x,y,top=None):
    """a miner's lamp on its hook; top: the height its chain hangs from"""
    if top is not None:
        for j in range(top,y-6):p.r(x-1,j,3,1,'0e0a14');p.r(x,j,1,1,'8c7078' if j%3 else '3a2a38')
    p.r(x-1,y-7,3,2,INK);p.r(x-4,y-5,9,11,INK);p.r(x-3,y-4,7,2,'c98a30');p.r(x-3,y-4,7,1,'eebe4c');p.r(x-3,y+3,7,2,'8c5024');p.r(x-2,y-2,5,5,'ffb23c');p.r(x-1,y-1,3,4,'fff4b8');p.r(x-3,y-2,1,5,'c98a30');p.r(x+3,y-2,1,5,'8c5024')
def beam(p,x,y,w,h):
    """squared timber: lit edge, dark edge, grain, iron-shod ends"""
    p.r(x-1,y-1,w+2,h+2,INK);p.r(x,y,w,h,WOOD[2]);q=np.random.default_rng(x*7+y)
    if h>w:
        p.r(x,y,2,h,WOOD[3]);p.r(x+w-2,y,2,h,WOOD[1])
        for i in range(y+4,y+h-6,8):p.r(x+3+int(q.integers(0,max(1,w-5))),i,1,int(q.integers(3,6)),WOOD[1])
        p.r(x-1,y+h-4,w+2,5,INK);p.r(x,y+h-3,w,3,ROCK[3]);p.r(x,y+h-3,w,1,ROCK[4])
    else:
        p.r(x,y,w,2,WOOD[4]);p.r(x,y+h-1,w,1,WOOD[1])
        for i in range(x+6,x+w-10,13):p.r(i,y+3+int(q.integers(0,max(1,h-4))),int(q.integers(4,8)),1,WOOD[1])
        for a in(x,x+w-3):p.r(a,y,3,h,IRON[2]);p.r(a,y,3,1,IRON[3]);p.r(a+1,y+h//2,1,1,INK)
def brace(p,x0,y0,x1,y1):
    m=cap(x0,y0,x1,y1,2.1);p.fill(grow(m),INK);p.fill(m,WOOD[2]);p.fill(cap(x0,y0-1,x1,y1-1,.8)&m,WOOD[3])
def frame(p,x,y=19,h=43,w=58,t=6):
    """a pit prop: post, cap beam, two braces"""
    for s in(-1,1):brace(p,x+s*3,y+17,x+s*17,y+3)
    beam(p,x-3,y,8,h);beam(p,x-w//2+1,y-4,w,t)
def crystals(p,x,y,c,k=1):
    """a cluster of shards, every one with a lit and a shaded side"""
    G=gem(c)*k
    for a,h,l in((-8,7,-3),(9,8,3),(-4,13,-2),(5,11,2),(0,17,0)):
        m=poly([(x+a-2,y),(x+a+l-2,y-h+4),(x+a+l,y-h),(x+a+l+2,y-h+4),(x+a+2,y)]);p.fill(grow(m)&(K.Y<=y),INK);p.fill(m,G[1]);p.fill(m&(K.X<x+a+l*(y-K.Y)/h),G[2]);p.fill(m&(K.X<=x+a+l*(y-K.Y)/h-1)&(K.Y<y-h*.45),G[3])
def skull(p,x,y):
    p.solid(ell(x,y-.5,5.6,4.8)|box(x-3,y+2,7,4),BONE,4,speck=0)
    for a in(-3,1):p.r(x+a,y,3,2,INK);p.r(x+a,y+2,2,1,INK)
    p.r(x,y+3,1,1,INK);p.r(x-1,y+5,1,1,BONE[0]);p.r(x+1,y+5,1,1,BONE[0])
def bones(p,x,y,n=6):
    for i in range(n):
        a=p.q.uniform(0,3.1);u,v=x+p.q.uniform(-9,9),y+p.q.uniform(-3,3);p.solid(cap(u-4*np.cos(a),v-2*np.sin(a),u+4*np.cos(a),v+2*np.sin(a),1.2),BONE,2)
def cart(p,x,y):
    for a in(-9,9):p.fill(ell(x+a,y-1,5.2,5.2),INK);p.fill(ell(x+a,y-1,4.2,4.2),IRON[3]);p.fill(ell(x+a,y-1,2.9,2.9),IRON[0]);p.r(x+a-2,y-1,5,1,IRON[2]);p.r(x+a,y-3,1,5,IRON[2]);p.r(x+a,y-1,1,1,IRON[4])
    m=ell(x,y-19,14,7)|ell(x-5,y-22,7,5)|ell(x+6,y-21,6,5);p.fill(grow(m),INK);p.rocks(m,ramp('3a2030 6a3a52 a05a78 d88aa0'),7,.85,.12)
    p.solid(poly([(x-17,y-19),(x+17,y-19),(x+12,y-5),(x-12,y-5)]),IRON,5,speck=0);p.r(x-18,y-20,37,4,INK);p.r(x-17,y-19,35,2,IRON[4]);p.r(x-17,y-17,35,1,IRON[2])
    for a in(-10,0,10):p.r(x+a,y-15,1,9,IRON[0]);p.r(x+a+1,y-15,1,9,IRON[3])
    for a in(-13,-5,5,13):p.r(x+a,y-14,1,1,IRON[4])
    p.r(x-9,y-9,5,2,'8c5024');p.r(x+5,y-12,3,1,'8c5024')
def rocks(p,x,y):
    m=poly([(x-18,y+2),(x-17,y-5),(x-12,y-10),(x-7,y-11),(x-4,y-18),(x+4,y-20),(x+9,y-14),(x+14,y-10),(x+17,y-3),(x+17,y+2)]);p.fill(grow(m),INK);p.rocks(m,ROCK*1.22,10,.8,.12,.75);p.fill(m&(K.Y>y),ROCK[0])
def pillar(p,x,y,h=48):
    """a round drum column, chipped, on a square foot"""
    p.solid(box(x-12,y-6,25,8),TOMB,4,speck=0);m=box(x-9,y-h,19,h-5);p.fill(grow(m)&(K.Y<y-6),INK);u=(K.X-x)/9.5;t=.62*np.sqrt(np.clip(1-u*u,0,1))-u*.5+.12;p.a[m]=TOMB[np.clip((t*4.8).astype(int),0,4)][m];p.k|=m
    for j in range(y-h+12,y-8,11):p.r(x-9,j,19,1,TOMB[0]);p.r(x-9,j+1,12,1,TOMB[4])
    for a in(-5,0,5):p.r(x+a,y-h+6,1,h-13,TOMB[1] if a>=0 else TOMB[2])
    for a,b,w,k in((-9,20,3,2),(6,31,4,3),(1,9,3,2),(-4,33,2,2)):p.r(x+a,y-h+b,w,k,TOMB[0]);p.r(x+a,y-h+b+k,w,1,TOMB[3])
    p.solid(box(x-12,y-h-7,25,7),TOMB,4,lift=.12,speck=0);p.r(x-10,y-h,21,4,INK);p.r(x-9,y-h+1,19,2,GOLD[2]);p.r(x-9,y-h+1,12,1,GOLD[3])
def brazier(p,x,y,z=1):
    p.solid(box(x-8,y-2,17,4),TOMB,3,speck=0);p.solid(poly([(x-3,y-9),(x+3,y-9),(x+5,y-2),(x-5,y-2)]),TOMB,3,speck=0)
    p.solid(poly([(x-11,y-15),(x+11,y-15),(x+7,y-8),(x-7,y-8)]),GOLD,4,speck=0);p.r(x-11,y-17,23,4,INK);p.r(x-10,y-16,21,2,GOLD[3]);p.r(x-10,y-16,14,1,GOLD[4])
    for a in(-5,0,5):p.r(x+a,y-12,1,3,GOLD[0])
def dead(p,x,y):
    """someone who lay down here long ago: skull, ribs, a leg bone"""
    p.tube(x-5,y-2,x+8,y-2,1.9,BONE,.7)
    for i in range(4):
        k=x-3+i*3;m=cap(k,y-9+i,k+2,y-5+i*.6,.9)|cap(k+2,y-5+i*.6,k,y+1,.9);p.fill(grow(m),INK);p.fill(m,BONE[4]);p.fill(m&(K.Y>y-3),BONE[2])
    p.tube(x+7,y-6,x+14,y,1.9,BONE,.45);skull(p,x-10,y-5)
def coffin(p,x,y,c,o=0):
    """upright on the floor, seen from above: lid with a stone, or the lid pushed aside"""
    p.solid(poly([(x-9,y-34),(x+9,y-34),(x+13,y-25),(x+9,y),(x-9,y),(x-13,y-25)]),TOMB,5)
    if o:
        p.fill(poly([(x-6,y-31),(x+6,y-31),(x+9,y-24),(x+6,y-5),(x-6,y-5),(x-9,y-24)]),'0c0a18');skull(p,x,y-24);p.solid(cap(x,y-17,x,y-9,1.6),BONE,2)
        for a in(-15,-12):p.solid(cap(x-3,y+a,x+3,y+a,1),BONE,2)
        x+=9;y+=3
    p.solid(poly([(x-6,y-31),(x+6,y-31),(x+9,y-24),(x+6,y-5),(x-6,y-5),(x-9,y-24)]),TOMB,3,lift=.18);p.r(x-1,y-28,3,17,GOLD[2]);p.r(x-5,y-23,11,3,GOLD[3]);p.solid(ell(x,y-21.5,2.8,2.8),gem(c),2)
def candles(p,x,y,n=3):
    for i in range(n):
        a=x+(i-n//2)*5;h=[5,8,4][i%3];p.r(a-2,y-h-1,4,h+2,INK);p.r(a-1,y-h,2,h,'d9d1c2');p.r(a,y-h,1,h,'948b8a');p.r(a-1,y-h-4,2,3,'ffb23c');p.r(a-1,y-h-3,1,2,'fff4b8')
def banner(p,x,y,h=34):
    """a torn cloth with the sign of the house"""
    p.r(x-10,y-2,21,4,INK);p.r(x-9,y-1,19,2,GOLD[2]);p.r(x-9,y-1,19,1,GOLD[3]);m=box(x-8,y+1,17,h)&(K.Y<y+h-3+3*np.sin(K.X*1.3+x)-abs(K.X-x)*.35+3);p.fill(grow(m)&(K.Y>y),INK);p.fill(m,'5a2048');p.fill(m&((K.X-x)%6==2),'44183a');p.fill(m&(K.X<x-6),'7a3060');p.fill(m&(abs(abs(K.X-x)-6)<.5),'a8743d');p.fill(ell(x,y+14,4,3.6)|box(x-2,y+16,5,3),'c98a30')
    for a in(-2,1):p.r(x+a,y+14,2,2,'44183a')
def casket(p,x,y):
    """what the procession is carrying"""
    p.solid(poly([(x-24,y-14),(x+24,y-14),(x+28,y-4),(x-28,y-4)]),WOOD,5);p.solid(box(x-27,y-5,55,5),WOOD,3);p.r(x-24,y-14,49,2,GOLD[3])
    for a in(-16,0,16):p.r(x+a-1,y-12,2,9,GOLD[2])
    p.solid(ell(x,y-9,3.3,3.3),gem('b45cf0'),2)
PROPS=dict(cart=(44,40,cart),rocks=(40,28,rocks),pillar=(30,62,pillar),brazier=(26,22,brazier),dead=(34,20,dead),casket=(64,24,casket))
# ---- rooms
def floor_mine(p):
    q=p.q;F=ramp('3a2630 4a303a 5a3c42 6c4a4a 805a52');n=blur(q.random((K.H,K.W)),14);n=(n-n.min())/(n.max()-n.min());p.a[:]=F[np.clip((n*3.4).astype(int),1,3)];w=K.W
    # the lit lip of every step in the ground
    k=np.clip((n*3.4).astype(int),1,3);lip=np.zeros_like(k,bool);lip[1:]=k[1:]>k[:-1];p.a[lip]=F[np.minimum(k+1,4)][lip]
    for _ in range(w*4//10):p.r(int(q.integers(16,w-16)),int(q.integers(66,170)),int(q.integers(1,4)),1,F[0] if q.random()<.6 else F[4])
    for _ in range(w//40):
        x,y=q.uniform(30,w-30),q.uniform(74,166)
        for _ in range(int(q.integers(3,6))):p.solid(ell(x+q.uniform(-9,9),y+q.uniform(-3,3),q.uniform(1.6,3.8),q.uniform(1.2,2.6)),ROCK*1.1,3)
def rails(p,pts):
    A=curve(pts,400);ln=0;D=np.gradient(A,axis=0);D/=np.maximum(np.hypot(D[:,0],D[:,1]),1e-6)[:,None]
    for i in range(1,len(A)):
        ln+=np.hypot(*(A[i]-A[i-1]))
        if ln>9:
            ln-=9;x,y=A[i];nx,ny=-D[i,1],D[i,0]
            if abs(ny)>.97:a,b=round(x),round(y);p.r(a-2,b-10,5,21,INK);p.r(a-1,b-9,3,19,WOOD[2]);p.r(a-1,b-9,1,19,WOOD[3]);p.r(a+1,b-9,1,19,WOOD[1])
            else:p.solid(cap(x-nx*11,y-ny*8,x+nx*11,y+ny*8,1.8),WOOD,2,speck=0)
    for s in(-1,1):
        x=np.round(A[:,0]-D[:,1]*7*s);y=np.round(A[:,1]+D[:,0]*5*s)
        for dy,c in((1,INK),(2,INK),(0,hx('8c94a4')),(-1,hx('c4ccd4'))):
            for a,b in zip(x,y):
                if 0<=a<K.W and 0<=b+dy<K.H:p.a[int(b+dy),int(a)]=c
def floor_tomb(p,r):
    """big worn flags: chipped corners, a few sunk or missing, a ring let into the middle of the floor"""
    T=ramp('201d34 2e2b48 3c395a 4c496e 64618a');q=p.q;X,Y=K.X,K.Y;w,h=26,15;R=(Y-64)//h;c=(X+(R%2)*13)//w;V=q.random((40,40));v=V[R%40,c%40];u=(X+(R%2)*13)%w;y=(Y-64)%h
    t=.42+(v-.5)*.24;t=np.where(y==0,t+.17,t);t=np.where((u==1),t+.09,t);t=np.where(y==h-2,t-.1,t)
    cx=r['doors'].get('n',{}).get('at',K.W//2);rug=r.get('king') or r['name']=='王墓前厅'
    if not rug:
        d=np.hypot((X-K.W//2)/1.9,Y-120);ring=(abs(d-30)<1.1)|(abs(d-24)<.7);star=(d<23)&((abs((X-K.W//2)/1.9)+abs(Y-120)<18)^(d<9));t=np.where(ring,t+.2,np.where(star,t+.1,t))
    t=np.where((y==h-1)|(u==0),0,t);sunk=(v>.95);t=np.where(sunk&(u>0)&(y<h-1),np.where((y<2)|(u<3),.05,t-.16),t)
    chip=(V[(R+7)%40,(c+3)%40]>.84)&(u+y*1.4<6+3*v);t=np.where(chip&(u>0),.12,t);p.a[:]=T[np.clip((t*5).astype(int),0,4)]
    n=q.random((K.H,K.W));p.a[(n<.012)]=T[1]
    if rug:
        x=cx;k=(abs(X-x)<17)&(Y>62);p.fill(k,'4a1a34');dia=(abs(X-x)+abs((Y%24)-12));p.fill(k&(dia<9),'5e2440');p.fill(k&(abs(dia-9)<1),'7a3060');p.fill(k&(dia<3),'a8743d');p.fill((abs(abs(X-x)-14)<1)&(Y>62),'a8743d');p.fill((abs(abs(X-x)-17)<1)&(Y>62),INK)
        for a,b in((-16,88),(12,131),(-15,150)):p.r(x+a,b,4,3,T[2])
    for _ in range(K.W//60):
        a,b=q.uniform(24,K.W-24),q.uniform(76,150);z=q.bit_generator.state;p.crack(a,b,20,T[0],1,.7);q.bit_generator.state=z;p.crack(a,b+1,20,T[3],1,.7);q.bit_generator.state=z;p.crack(a,b,20,T[0],1,.7)
    for _ in range(K.W//110):x,y=q.uniform(30,K.W-30),q.uniform(84,164);p.tube(x-4,y,x+4,y+q.uniform(-3,3),1.7,DIM,.55)
def king(p,x):
    m=ell(x,30,35,29)|box(x-35,30,71,36);p.solid(m,TOMB,6,lift=.1);m=ell(x,32,27,22)|box(x-27,32,55,33);p.fill(grow(m),INK);p.bricks(m,ramp('1e1626 34263a 4e3a4e 6a5262 8c7078'),14,40,.5,.04);p.r(x,11,1,54,INK)
    for s in(-1,1):
        for yy in(24,52):p.r(x+(4 if s>0 else -22),yy,19,3,GOLD[2]);p.r(x+(4 if s>0 else -22),yy,19,1,GOLD[4])
        p.solid(ell(x+s*6,42,3.3,3.3),GOLD,3);p.r(x+s*6,42,1,1,INK)
    for dx,yy in((-21,12),(0,5),(21,12)):p.solid(ell(x+dx,yy,5.4,5.4),GOLD,4);p.fill(ell(x+dx,yy,3.4,3.4),INK);p.fill(ell(x+dx,yy,2.4,2.4),'4a2c6e')
    p.fill(ell(x,70,34,4),'201d34');p.solid(box(x-38,63,77,4),TOMB,3,lift=.1)
def room(id,r):
    w=r['w'];size(w,180);X,Y=K.X,K.Y;p=Pic(seed=r['seed']);q=p.q;D=r['doors'];mine=r['map']=='mine';d=lambda k:D[k]['at'] if k in D else None;L=[]
    gap=np.zeros((180,w),bool)
    if 'w' in D:gap|=box(0,d('w')-24,30,48)
    if 'e' in D:gap|=box(w-30,d('e')-24,30,48)
    if 's' in D:gap|=box(d('s')-23,156,47,30)
    if mine:
        floor_mine(p)
        if r.get('rails'):rails(p,r['rails'])
        face=Y<58+3*np.sin(X/13)+2*np.sin(X/5);p.rocks(face,ROCK,15,.8);roof=Y<17+4*np.sin(X/17)+2*np.sin(X/6)
        side=((X<17+4*np.sin(Y/9))|(X>w-17+4*np.sin(Y/11))|(Y>172+1.5*np.sin(X/12)))&~gap;e=grow(grow(side))&~side&~face;p.fill(e,INK);p.rocks(side|roof,ROCK*.62,11,.8);p.fill(grow(roof)&~roof&~side,INK)
        p.tint((Y>=58)&(Y<66)&~side,'0e0a14',.45)
        # the deeper, the more of the tomb comes through
        if r['bones']:
            x0=w-104 if r['bones']<3 else w*.36;m=face&~roof&(X>x0+6*np.sin(Y/4))&(X<w-16);p.bricks(m,TOMB,17,9,.55);p.fill(grow(m)&face&~m&~roof&(X<x0+9),INK)
            for x in range(int(x0)+16,w-24,31):
                y=33+x%3*5
                if any(abs(x-a)<15 for a,_ in r['lamps']) or 'n' in D and abs(x-d('n'))<42:continue
                p.fill(ell(x,y,9,9),TOMB[4]);p.fill(ell(x,y+1,8,8),'0c0a18');skull(p,x,y)
        if 'n' in D:
            x=d('n');p.fill(poly([(x-21,60),(x-21,28),(x-14,22),(x+14,22),(x+21,28),(x+21,60)]),'08060e');p.r(x-14,56,28,6,'2a1c26')
            for i in range(5):p.r(x-15+i,60-i*3,30-i*2,2,np.array(hx('5a3c42'))*(1-.16*i))
            beam(p,x-27,22,8,40);beam(p,x+19,22,8,40);beam(p,x-33,16,66,9)
        for x,z in r['frames']:
            if 'n' in D and abs(x-d('n'))<48:continue
            frame(p,x)
        q2=np.random.default_rng(r['seed']);foot=np.zeros((180,w),bool)
        for x in range(24,w-24,5):
            if ('n' not in D or abs(x-d('n'))>30) and q2.random()<.42:foot|=ell(x,63,q2.uniform(3,6),q2.uniform(2,4.6))
        foot&=Y<66;p.fill(grow(foot)&~foot,INK);p.rocks(foot,ROCK*1.05,6,.8,.1,.7)
        for x,y in r['lamps']:L.append((x,y,82,62,'ffa050',1.05))
        amb=(.50,.44,.58)
    else:
        floor_tomb(p,r);wall=Y<64;p.bricks(wall,TOMB,24,11,.44);p.r(0,58,w,6,TOMB[3]);p.r(0,58,w,1,TOMB[4]);p.r(0,63,w,1,INK);p.r(0,0,w,10,TOMB[0]);p.r(0,10,w,2,GOLD[1]);p.r(0,12,w,1,INK);p.tint(box(0,64,w,7),'0e0a14',.5)
        q2=np.random.default_rng(r['seed']+1);busy=[(a,16) for a in r['niches']]+([(d('n'),46 if r.get('king') else 32)] if 'n' in D else []);hang=[];wax=[]
        for x in range(28,w-27,4):
            if all(abs(x-a)>=b+13 for a,b in busy):
                n=len(hang)+len(wax);busy.append((x,16));(wax if n%2 else hang).append(x)
        # bricks that have come out, then the cloths over them
        for _ in range(w//45):
            a=int(q2.integers(1,w//24))*24;b=int(q2.integers(2,5))*11;m=box(a,b,23,10)&wall&(Y>13);p.fill(m,'16142a');p.fill(m&(Y==b),INK);p.fill(m&(Y==b+9),TOMB[3])
        for x in hang:banner(p,x,19)
        for x in r['niches']:
            m=ell(x,34,11.4,13)|box(x-11,34,23,24);b=grow(grow(m,1),1)&(Y<58);p.fill(grow(b)&(Y<58),INK);p.fill(b,TOMB[3]);p.fill(b&(((X-x)*3+Y*2)%11<1)&~m,TOMB[1]);p.fill(grow(m)&~m&(X<x+3)&(Y<58),TOMB[4]);p.fill(m,'0c0a18');skull(p,x,35);p.solid(box(x-5,43,11,14),ramp('2a2438 403850 5c5270'),4)
            for a in(-4,0,4):p.r(x+a,45,1,10,'1c1828')
            L.append((x,34,40,38,'50c0b0',.45))
        if r.get('king'):king(p,d('n'));L.append((d('n'),60,80,44,'8090ff',.45))
        elif 'n' in D:
            x=d('n');m=ell(x,30,20,15)|box(x-20,30,41,34);o=grow(grow(grow(grow(m),1)),1)&(Y<64);p.solid(o,TOMB,4,lift=.12,speck=0);p.fill(o&(((np.degrees(np.arctan2(Y-34,X-x))%20)<2.4)&(Y<34)|((Y-34)%10==0)&(Y>=34)),TOMB[0]);p.fill(grow(m),INK);p.fill(m,'08060e');p.solid(poly([(x-4,8),(x+4,8),(x+3,17),(x-3,17)]),GOLD,2,speck=0)
            for i in range(4):p.r(x-17+i,60-i*4,35-i*2,2,TOMB[2]*(1-.18*i))
        side=((X<15)|(X>w-16)|(Y>172))&~gap;p.bricks(side,TOMB*.55,20,12,.5);p.fill(grow(side)&~side&(Y>64),INK)
        for k in('w','e'):
            if k in D:
                x=0 if k=='w' else w-16;y=d(k);p.r(x,y-25,16,5,TOMB[3]);p.r(x,y-25,16,1,TOMB[4]);p.r(x,y+20,16,3,TOMB[2])
        for x in range(40,w-20,120):L.append((x,120,90,60,'7078b0',.3))
        for x in wax:L.append((x,56,56,46,'ffa050',.62))
        amb=(.54,.52,.70)
    for k in('w','e'):
        if k in D:m=box(0 if k=='w' else w-9,d(k)-20,9,40);p.fill(m,'08060e')
    if 's' in D:p.fill(box(d('s')-20,174,41,6),'08060e')
    p.light(amb,L)
    if mine:
        for x,c in r['ore']:crystals(p,x,56,c,.8)
        for x,y in r['lamps']:lamp(p,x,y,21 if any(abs(x-a)<4 for a,_ in r['frames']) else 16)
    else:
        for x in wax:candles(p,x,59)
    return p.image()
def gates():
    O={}
    def n(p,i):
        for x in range(4,41,6):p.solid(box(x,2,3,38),IRON,2)
        for y in(9,26):p.solid(box(1,y,42,3),IRON,2)
    def e(p,i):
        for y in range(3,46,7):p.solid(box(1,y,8,4),IRON,2)
        for x in(2,6):p.solid(box(x,1,2,46),IRON,2)
    def s(p,i):
        for x in range(3,42,6):p.solid(box(x,1,3,11),IRON,2)
        p.solid(box(1,4,43,3),IRON,2)
    O['tb_gn']=sheet(44,42,1,n,bg=None);O['tb_ge']=sheet(10,48,1,e,bg=None);O['tb_gs']=sheet(45,13,1,s,bg=None);return O
def flames():
    def f(p,i):p.flame(16,38,1.05,SOUL,seed=i*1.05)
    def big(p,i):p.flame(22,52,1.6,SOUL,seed=i*1.05)
    def pool(p,i):
        r=np.hypot((K.X-79.5)/79,(K.Y-37)/37);p.k=r<1
        p.a[:]=hx('8a3ce0')
    def axe(p,i):
        x,y=26,8
        X,Y=K.X,K.Y;m=(np.hypot(X-x,Y-6)<26.5)&(np.hypot((X-x)/1.02,Y+9)>27)&(Y>4);p.fill(grow(m),INK);d=np.hypot(X-x,Y-6);p.fill(m,IRON[2]);p.fill(m&(d>18),IRON[1]);p.fill(m&(d>20),IRON[3]);p.fill(m&(d>23.4),IRON[4]);p.fill(m&(d>25.4),'fff4e0');p.fill(m&grow(~m)&(d<25),GOLD[2])
        p.solid(poly([(x-9,14),(x+9,14),(x+6,24),(x-6,24)]),IRON,3,speck=0)
        p.solid(box(x-4,0,8,24),WOOD,3);p.solid(ell(x,20,7,7),GOLD,5);p.solid(ell(x,20,3.4,3.4),gem('ff402b'),3)
    return dict(tb_flame=sheet(32,42,6,f,bg=None),tb_flame2=sheet(44,58,6,big,bg=None),tb_axe=sheet(53,40,1,axe,bg=None))
# ---- the bone centipede: every joint is drawn anew at each of 24 turns, so no dot is ever turned
N=24
def carpals(p,x,y,a,z,R,sq=1):
    """the small bones of the wrist, in two rows across it"""
    c,n=np.cos(np.radians(a)),np.sin(np.radians(a));p.fill(ell(x,y,z*.2,z*.17),INK)
    for f,L in((-.08,(-.1,.08)),(.07,(-.15,0,.15))):
        for o in L:u,v=x+(c*f-n*o)*z,y+(n*f+c*o)*z*sq;p.solid(ell(u,v,z*.1,z*.09),R,4,speck=0)
def centi():
    def at(a,c,flip):
        ux,uy=np.cos(a),np.sin(a);s=-1 if (ux<-1e-6 or abs(ux)<=1e-6 and flip) else 1;vx,vy=(uy*s,-ux*s)
        return lambda f,u:(c+ux*f+vx*u,c+uy*f+vy*u)
    def leg(p,a,s,step,R):
        c=24;P=lambda f,b:(c+np.cos(a+s*b)*f,c+np.sin(a+s*b)*f);w=.12*(1 if step else -1);k=curve([P(4,1.5),P(12,1.25+w),P(18,.92+w),P(22,.5+w)],8);m=np.zeros((K.H,K.W),bool)
        for j in range(len(k)-1):m|=cap(*k[j],*k[j+1],2.2*(1-j/len(k))+.5)
        p.solid(m,R,3)
    def seg(p,i):
        a=i%N*2*np.pi/N;leg(p,a,-1,i>=N,DIM);leg(p,a,1,i>=N,BONE);T=at(a,24,False);u=np.cos(a);bx,by=T(-3,0);p.solid(cap(*T(-3.5,-6),*T(-3.5,6),4),BONE*.86,5,speck=0);p.solid(cap(*T(2,-3),*T(2,3),6.3),BONE,7,speck=0)
        p.fill(cap(*T(-1.5,-5),*T(-1.5,5),.7),BONE[1]);p.r(*[round(q) for q in T(3,-4)],2,2,BONE[1])
        if abs(u)>.3:p.solid(cap(*T(0,5),*T(-5,7+8*abs(u)),2.4,.5),BONE,3,speck=0)
        else:p.fill(cap(*T(-4,0),*T(5,0),1.5),BONE[2]);p.fill(cap(*T(-4,.8),*T(5,.8),.8),BONE[5])
    def head(p,i):
        a=i%N*2*np.pi/N;T=at(a,44,True);o=[0,5][i//N]
        for z,R in((-1,DIM),(1,BONE)):
            k=curve([T(8,-7-o*.6-z),T(23,-15-o-z*2),T(36,-9-o-z*3),T(38,1-o*.4-z*4)],9);m=np.zeros((K.H,K.W),bool)
            for j in range(len(k)-1):m|=cap(*k[j],*k[j+1],3.6*(1-j/len(k))+.6)
            p.solid(m,R,4)
        cran=[T(-2+19*np.cos(t),15*np.sin(t)) for t in np.linspace(0,6.283,40)];p.solid(shape(cran)|shape([T(24,-1),T(6,13),T(-6,-13),T(20,-11)]),BONE,12)
        for f,u,k in((-13,6,0),(-9,9,1),(-15,-1,1)):p.fill(cap(*T(f,u),*T(f+5,u-2-k),.6),BONE[2])
        p.fill(shape([T(2,-3),T(-6,-6),T(-3,-9),T(5,-7)]),BONE[1]);p.fill(shape([T(1,-4),T(-4,-6),T(-2,-8),T(4,-7)]),INK)
        for j in range(5):p.solid(shape([T(22-j*5,-9),T(18-j*5,-9),T(20-j*5,-15)]),BONE,2,lift=.2)
        x,y=T(7,1);p.fill(ell(x,y,5.4,5.2),INK);p.fill(ell(x,y,4.4,4.2),'0e0716');p.fill(ell(x,y+1,2,2),'8a3ce0');p.fill(ell(x,y+1,1.1,1.1),'f0dcff')
        p.solid(cap(*T(0,8),*T(14,5.5),2.2,1.4),BONE,3,lift=.15,speck=0)
        p.fill(shape([T(20,-4),T(17,-1),T(16,-5)]),INK)
        for b in(-3,3):p.solid(cap(*T(-7+b,13),*T(-15+b*2,24),2.4,.5),BONE,3)
    def mound(p,i):
        """the floor heaving up before he comes through"""
        q=p.q;m=poly([(3,27),(8,20-i),(15,21),(22,13+i),(30,9-i),(37,14),(44,15+i),(51,21),(57,27)]);p.fill(grow(m),INK);p.rocks(m,ROCK*1.2,9,.8,.12,.7);k=curve([(29,10),(26,15+i),(32,20),(29,27)],8)
        for a,b in zip(k,k[1:]):p.fill(cap(*a,*b,1.3)&m,INK)
        for a,b in((8,14),(47,8+i*3),(17,6-i*2),(40,5+i*2)):p.solid(ell(a,b,2.6,2.2),ROCK*1.2,3)
    def wall(p,i):
        """the end wall of the gallery: whole, cracked, badly cracked, and open"""
        X,Y=K.X,K.Y;m=(X>14+5*np.sin(Y/7)+3*np.sin(Y/3));p.fill(grow(grow(m)),INK);p.bricks(m,TOMB,21,12,.56);p.light((.62,.56,.80),[(60,84,60,80,'a860ff',.5+.2*i)])
        if i<3:
            L=(((40,60),(34,44),(38,30)),((60,58),(68,40),(64,26)),((38,88),(28,98),(32,112)),((62,92),(70,108),(66,130)),((50,96),(46,112),(52,128)))
            for l in L[:[0,3,5][i]]:
                for (a,b),(c,d) in zip(l,l[1:]):p.fill(cap(a,b,c,d,1.2),INK);p.fill(cap(a,b,c,d,.5),'a860ff')
            if i:
                r=[0,11,21][i];h=np.zeros((K.H,K.W),bool)
                for b in range(7,13):
                    e=r*np.sqrt(max(0,1-((b-9.3)*12/(r*1.5))**2))
                    if e>3:h|=box(round(51-e+(b*5%4)),b*12-24,round(e*2-(b*7%5)),12)
                p.fill(grow(grow(h)),INK);p.fill(h,'2c1450');o=np.hypot((X-51)/r,(Y-88)/(r*1.5));p.fill(h&(o<.8),'5a1b8c');p.fill(h&(o<.55),'8a3ce0');p.fill(h&(o<.28),'c48cff');p.fill(grow(~h)&h&(X<51),'c48cff')
        else:
            h=ell(52,104,25,36)|box(28,108,50,33);o=h.copy()
            for _ in range(3):o=grow(o,1)
            p.fill(grow(o,1),INK);p.bricks(o,TOMB*1.12,40,9,.66);p.fill(o&(np.degrees(np.arctan2(Y-106,X-52))%24<3)&(Y<106),TOMB[0]);p.fill(grow(h),INK);p.fill(h,'120a1e')
            for j in range(5):p.r(32+j*2,137-j*6,40-j*4,6,TOMB[2]*(1-.17*j));p.r(32+j*2,137-j*6,40-j*4,1,TOMB[4]*(1-.17*j))
            p.tint(h&(np.hypot((X-52)/20,(Y-96)/28)<1),'8a3ce0',.28);p.solid(box(47,102,11,3),GOLD,2,speck=0);p.flame(52,101,.75,SOUL,1.2)
            for a,b,r in((24,138,6),(33,140,4),(18,140,4),(79,138,5)):m=ell(a,b,r,r*.8);p.fill(grow(m),INK);p.rocks(m,TOMB*1.1,6,.8,.1,.7)
    O=dict(ce_seg=sheet(48,48,N*2,seg,bg=None),ce_head=sheet(88,88,N*2,head,bg=None),ce_mound=sheet(60,30,2,mound,bg=None),ce_wall=sheet(84,142,4,wall,4,bg=None))
    size(400,180);X,Y=K.X,K.Y;p=Pic(seed=5);p.rocks(np.ones((180,400),bool),ROCK*.8,17,.8,-.03);m=ell(200,100,190,70)&(Y<141);p.fill(grow(grow(m)),INK);p.rocks(m,ramp('1c1526 261c30 32253e 3e2f4a 4c3a56'),17,.8,.02,.75)
    for x in(26,136,246):
        for z in(-1,1):brace(p,x+4+z*3,66,x+4+z*20,48)
        beam(p,x,44,9,96)
    beam(p,12,38,262,8);foot=np.zeros((180,400),bool)
    for x in range(40,330,6):
        if p.q.random()<.4 and min(abs(x-a) for a in(30,140,250))>9:foot|=ell(x,141,p.q.uniform(3,8),p.q.uniform(2,5.5))
    foot&=Y<141;p.fill(grow(foot)&~foot&(Y<141),INK);p.rocks(foot,ROCK*.95,7,.8,.08,.7);g=Y>=140;p.rocks(g,ROCK*.72,15,.8,-.04,.7);F=ramp('3a2630 4a303a 5a3c42 6c4a4a 8c6660');e=149+2*np.sin(X/9)+1.5*np.sin(X/4);d=g&(Y<e);p.fill(grow(d)&g,INK);p.fill(d,F[2]);p.fill(d&(Y>146),F[1])
    for _ in range(90):p.r(int(p.q.integers(0,398)),int(p.q.integers(143,149)),int(p.q.integers(1,4)),1,F[1] if p.q.random()<.5 else F[3])
    p.r(0,140,400,2,F[4]);p.r(0,139,400,1,INK);p.light((.46,.42,.56),[(80,58,110,96,'ffa050',1),(190,58,110,96,'ffa050',1),(360,90,70,80,'a860ff',.8)])
    for x in(80,190):lamp(p,x,60,46)
    O['ce_room']=p.image();return O
# ---- the giant
UP,LOW=66,56;TURN=48
def giant():
    O={}
    def bone(p,i,ln,two):
        a=i*2*np.pi/TURN;c=K.W/2;u,v=np.cos(a),np.sin(a)
        if two:
            for s,r in((-4.6,4.4),(3.6,6.4)):p.tube(c-v*s,c+u*s,c+u*ln-v*s,c+v*ln+u*s,r,BONE,.68)
            for s in(-5,5):p.solid(ell(c-v*s,c+u*s,7.6,7.4),BONE,6,speck=0)
            p.fill(cap(c-v*3,c+u*3,c+v*3,c-u*3,.8),BONE[1])
        else:
            for s in(-3.6,3.6):p.solid(ell(c+u*ln-v*s,c+v*ln+u*s,6.4,6.2),MID,5,speck=0)
            p.tube(c,c,c+u*ln,c+v*ln,10,MID,.62)
            for s in(-5,5):p.solid(ell(c-v*s,c+u*s,8.6,8.2),MID,7,speck=0)
            p.fill(cap(c+u*3,c+v*3,c+u*9,c+v*9,1),MID[2])
    O['gi_up']=sheet(156,156,TURN,lambda p,i:bone(p,i,UP,0),bg=None);O['gi_low']=sheet(140,140,TURN,lambda p,i:bone(p,i,LOW,1),bg=None)
    def fingers(p,x,y,a,z,spread,bend,le=(.62,.9,1,.94,.74),R=BONE,sq=1):
        J=[]
        for i,(g,l) in enumerate(zip(spread,le)):
            t=np.radians(a+g);px,py=x+np.cos(t)*z*.2,y+np.sin(t)*z*.2*sq;P=[(px,py)]
            for j,f in enumerate((.36,.27,.2,.13)):tt=t-np.radians(bend*j*(1 if i else -.6));px+=np.cos(tt)*z*l*f;py+=np.sin(tt)*z*l*f*sq;P.append((px,py))
            J.append(P)
        for P in J:
            for j in range(4):
                (x0,y0),(x1,y1)=P[j],P[j+1];r=z*(.078-.011*j);m=cap(x0,y0,x1,y1,max(r*.72,.8))|ell(x0,y0,max(r*1.12,1),max(r*1.12,1))
                if j==3:m=cap(x0,y0,x1,y1,max(r*1.1,1.1),.4)
                p.solid(m,R,5)
        carpals(p,x,y,a,z,R,sq)
    # the left hand: open above the floor, coming down, flat on it, dragged along it, hanging loose
    H=[(60,40,78,54,(-52,-26,-2,22,46),14,1),(56,36,60,58,(-56,-28,-4,20,44),6,.95),(46,30,18,66,(-50,-24,-2,20,42),2,.72),(44,40,8,60,(-34,-16,0,16,34),12,.9),(56,30,84,50,(-34,-16,0,14,30),24,1)]
    def hand(p,i):x,y,a,z,s,b,q=H[i];fingers(p,x,y,a,z,s,b,sq=q)
    O['gi_hand']=sheet(120,104,5,hand,5,bg=None)
    def cuff(p,i):
        """the shackle: gold while his fire burns, dead iron after"""
        R=GOLD if i==0 else IRON;p.solid(box(2,4,24,9),R,3,speck=0);p.r(3,8,22,1,R[1]);p.r(3,9,22,1,R[3])
        for x in(6,20):p.r(x,5,2,2,R[4]);p.r(x+1,6,1,1,R[1]);p.r(x,10,2,2,R[1])
        p.solid(ell(14,8,4,4),R,3,speck=0);p.fill(ell(14,8,2.4,2.4),INK);p.fill(ell(14,8,1.5,1.5),'b45cf0' if i==0 else '3a3a4c')
    O['gi_cuff']=sheet(28,16,2,cuff,bg=None)
    def ribs(p,i):
        cx=80;p.solid(ell(cx,56,38,30),ramp('0e0a18 140e22 1a122c'),14)
        for j in range(3):p.solid(ell(cx,8+j*8,10,5.5),DIM,5)
        for s in(-1,1):p.tube(cx+s*8,25,cx+s*60,18,7,MID,.6)
        for j in range(5):
            for s in(-1,1):
                k=curve([(cx+s*4,29+j*8),(cx+s*(27+j*2),27+j*8),(cx+s*(38+j),39+j*9),(cx+s*(24-j),50+j*7)],12);m=np.zeros((K.H,K.W),bool)
                for t in range(len(k)-1):m|=cap(*k[t],*k[t+1],3.4-1.3*t/len(k))
                p.solid(m,MID,4)
        p.solid(cap(cx,28,cx,60,4.5,3.5),MID,4)
    O['gi_ribs']=sheet(160,94,1,ribs,bg=None)
    def head(p,i):
        """0 quiet, 1 jaw open, 2 wide open, 3 dazed, 4 without the crown and asleep"""
        cx,o=56,[0,6,13,4,0][i];Y0=9;p.solid(poly([(cx-21,Y0+83+o),(cx+21,Y0+83+o),(cx+16,Y0+97+o),(cx+8,Y0+101+o),(cx-8,Y0+101+o),(cx-16,Y0+97+o)]),BONE,8);S=ell(cx,Y0+43,41,33)|poly([(cx-36,Y0+52),(cx+36,Y0+52),(cx+28,Y0+76),(cx+17,Y0+82),(cx-17,Y0+82),(cx-28,Y0+76)])
        if o:p.fill(box(cx-19,Y0+80,38,o+5),'0c0716')
        p.solid(S,BONE,15,speck=.015,lift=.05)
        for s in(-1,1):p.solid(cap(cx+s*15,Y0+64,cx+s*33,Y0+60,4,4.6),BONE,5,out=False,lift=.06)
        if not o:p.r(cx-19,Y0+79,38,9,INK)
        for j in range(7):p.solid(box(cx-17+j*5,Y0+77,4,6),BONE,2,lift=.22);p.solid(box(cx-17+j*5,Y0+86+o,4,5),BONE,2,lift=.05)
        for s in(-1,1):
            m=poly([(cx+s*8,Y0+49),(cx+s*13,Y0+41),(cx+s*28,Y0+38),(cx+s*33,Y0+47),(cx+s*28,Y0+59),(cx+s*14,Y0+60)]);p.fill(grow(m,1),BONE[0]);p.fill(m,'0c0716');z=[1,1,1.25,.45,0][i]
            if z:p.fill(ell(cx+s*20,Y0+51,6*z,5*z),'4a1c86');p.fill(ell(cx+s*20,Y0+51,4*z,3.4*z),'a860ff');p.fill(ell(cx+s*20,Y0+51,2*z,1.8*z),'fbeeff')
            p.fill(poly([(cx+s,Y0+72),(cx+s*5,Y0+71),(cx+s*3,Y0+60),(cx+s,Y0+63)]),INK);p.solid(cap(cx+s*9,Y0+39,cx+s*34,Y0+(33 if i!=3 else 41),3,2.4),BONE,3,out=False,lift=.12)
        p.crack(cx+22,Y0+20,20,BONE[0],-.2,1.1)
        if i==4:return
        c=[(cx-37,28),(cx-42,8),(cx-29,16),(cx-22,1),(cx-11,13),(cx,-6),(cx+11,13),(cx+22,1),(cx+29,16),(cx+42,8),(cx+37,28)];m=poly([(a,b+Y0) for a,b in c])&(K.Y<Y0+29);p.solid(m,GOLD,6);p.solid(box(cx-38,Y0+22,77,8),GOLD,4,lift=.08)
        for x in(-26,26):p.solid(ell(cx+x,Y0+26,2.6,2.6),ramp('3c0c1c 8c2030 e05050'),2)
        p.fill(ell(cx,Y0+20,7,8),INK);p.fill(ell(cx,Y0+20,5,6),'2c1450');p.fill(ell(cx-1,Y0+18,2,2.4),'b45cf0')
    O['gi_head']=sheet(112,126,5,head,5,bg=None)
    def fog(p,i):
        """rolling smoke: every puff has its own lit top"""
        q=np.random.default_rng(4);P=[(28+np.cos(j/8*6.283+i*.4)*14,21+np.sin(j/8*6.283+i*.4)*7,q.uniform(6,9.5)+np.sin(i*1.6+j),j) for j in range(8)]+[(28,20,11,9)];P.sort(key=lambda o:o[1]);m=np.zeros((K.H,K.W),bool)
        for x,y,r,_ in P:m|=ell(x,y,r,r*.82)
        p.fill(grow(m),'5a1b8c')
        for x,y,r,_ in P:p.fill(ell(x,y,r,r*.82),'1a0c2e');p.fill(ell(x,y,r,r*.82)&ell(x-1,y-1.6,r*.9,r*.62),'2c1450');p.fill(ell(x-r*.25,y-r*.36,r*.45,r*.24),'44206e')
    O['gi_fog']=sheet(56,40,4,fog,bg=None)
    # the pit behind, and the broken shelf in front of it
    size(320,180);X,Y=K.X,K.Y;p=Pic('0d0a18',9);q=p.q
    # a hall going back and back: two rows of arches, great columns, and the dead heaped between them
    def arcade(x0,step,wide,top,c,lit,joint):
        m=np.ones((180,320),bool)
        for x in range(x0,330,step):m&=~(ell(x+step/2,top+(step-wide)*.5,(step-wide)/2,(step-wide)*.5)|box(x+wide/2,top+(step-wide)*.5,step-wide,180))
        p.fill(m,c);p.fill(m&(((Y%12==0)|((X+Y//12%2*9)%18==0)))&(Y<top+30),joint);p.fill(m&grow(~m)&(Y>4),lit)
    arcade(-20,46,14,22,'151024','1e1732','110d1e');arcade(-34,78,24,10,'1c1531','2a2046','171129')
    def heap(b,c,lit,dark,n,r):
        e=b+5*np.sin(X/23+b)+3*np.sin(X/9+b*2);m=Y>e;p.fill(m,c);p.fill(m&(Y<e+1),lit)
        for x in range(-6,330,n):
            x+=int(q.integers(-4,5));y=int(b+5*np.sin(x/23+b)+3*np.sin(x/9+b*2)+q.integers(1,5));k=q.random()
            if k<.55:
                p.fill(ell(x,y,r,r*.85)|box(x-r*.5,y+r*.4,r*1.1,r*.7),lit);p.fill(ell(x+1,y+1,r*.8,r*.7),c)
                for a in(-r*.55,r*.15):p.r(round(x+a),y,max(1,r//3+1),max(1,r//3+1),dark)
            else:p.fill(cap(x-r,y+q.integers(-3,3),x+r,y-1,1),lit)
    heap(78,'1a1330','2a2048','0f0b1c',13,3)
    for x in(40,130,196,286):
        w=13;m=(abs(X-x)<w)&(Y<130);p.fill(m,'241a40');p.fill(m&(X<x-w+4),'35285a');p.fill(m&(X>x+w-6),'1a1230')
        for a in(-4,2):p.r(x+a,20,1,90,'1c1434')
        p.r(x-w-3,12,2*w+5,6,'2c2050');p.r(x-w-3,12,2*w+5,1,'46366e');p.r(x-w-3,17,2*w+5,1,'150f26')
    heap(104,'20173a','34285a','130e22',15,4)
    for x,h in((14,44),(306,56),(228,26),(92,20)):
        for i in range(0,h,7):
            if i//7%2:p.r(x+1,i-1,2,8,'46366e');p.r(x+2,i-1,1,8,'2a2048')
            else:p.fill(box(x-1,i,6,6)&~box(x+1,i+2,2,2),'46366e');p.r(x+4,i,1,6,'2a2048')
        p.r(x-2,h,8,2,'46366e');p.r(x-2,h+2,2,4,'46366e');p.r(x+4,h+2,2,4,'2a2048')
    O['gi_pit']=p.image()
    p=Pic(None,9);edge=119+2*np.sin(X/9)+1.5*np.sin(X/4);F=Y>=edge;T=ramp('241f3a 332d4e 433b62 554c78 6e6592');r=(Y-119)//13;w=30;u=(X+(r%2)*15)%w;y=(Y-119)%13;v=p.q.random((20,20))[r%20,((X+(r%2)*15)//w)%20];t=.44+(v-.5)*.24+(y==0)*.18;t=np.where((y==12)|(u==0),0,t);C=T[np.clip((t*5).astype(int),0,4)];p.a[F]=C[F];p.k=F.copy();p.fill(grow(F)&~F,INK);p.fill(F&(Y<edge+2),T[4])
    for x,y in((40,160),(140,134),(206,166),(286,130)):p.crack(x,y,16,T[0],1,.5)
    p.a[F&(p.q.random((180,320))<.012)]=T[1]
    for x in range(8,320,23):
        y=int(119+2*np.sin(x/9)+1.5*np.sin(x/4));p.r(x,y+2,int(p.q.integers(3,8)),int(p.q.integers(1,4)),T[1])
    k=p.k.copy();p.light((.74,.70,.92),[(160,120,120,50,'a860ff',.45)]);p.k=k;O['gi_floor']=p.image()
    # once he has crawled nearer: the ends of the shelf are gone, and there are blocks where they were
    m=(X<40+3*np.sin(Y/5))|(X>280+3*np.sin(Y/6));p=Pic(None,4);e=np.random.default_rng(8).integers(0,4,40)[(X//10)%40]*6;e=np.where((X>=30)&(X<290),18,e);b=m&(Y>102+e);p.bricks(b,TOMB*.78,19,11,.5);p.fill(grow(b)&~b,INK);p.fill(b&(Y<104+e),TOMB[4]*.8);O['gi_shut']=p.image()
    return O
# ---- the way up, three sheets one above the other: tomb, broken wall, old shaft
def climb():
    O={};H=640
    for n in range(3):
        size(320,H);X,Y=K.X,K.Y;p=Pic('0a0812',30+n);q=p.q
        if n<2:
            p.bricks(np.ones((H,320),bool),TOMB*.62,26,13,.42)
            if n==1:
                # whole bricks have dropped out in patches, and the living rock looks through
                r=Y//13;c=(X+(r%2)*13+(r*7%5))//26;z=blur(q.random((60,20)),2);z=(z-z.mean())/z.std();m=z[r%60,c%20]>.75;m&=(X>40)&(X<280);p.fill(grow(m),INK);p.rocks(m,ROCK*.52,12,.8,0,.7);p.fill(m&~np.roll(m,2,0),INK);p.fill(m&~np.roll(m,-1,0),TOMB[3]*.62)
        else:
            R=ROCK*.6;p.rocks(np.ones((H,320),bool),R*.55+R.mean(0)*.36,17,.8,0,.85)
            # only uprights: a beam lying across would look like something to stand on
            for x in(70,242):
                p.r(x-1,0,10,H,INK);p.r(x,0,8,H,WOOD[1]*.72);p.r(x,0,2,H,WOOD[2]*.62);p.r(x+6,0,2,H,WOOD[0])
                for y in range(18,H,64):p.r(x-1,y,10,6,INK);p.r(x,y+1,8,4,IRON[1]*.8);p.r(x+1,y+2,1,1,IRON[3]);p.r(x+6,y+2,1,1,IRON[2])
                for _ in range(H//14):p.r(x+int(q.integers(2,6)),int(q.integers(0,H)),1,int(q.integers(4,11)),WOOD[0])
        if n==0:
            for k,y in enumerate(range(70,H,150)):
                for x in(104,216):
                    m=ell(x,y,13.4,15)|box(x-13,y,27,32);o=grow(grow(m,1),1);p.fill(grow(o),INK);p.fill(o,TOMB[2]);p.fill(o&(X<x)&~grow(m),TOMB[3]*.9);p.fill(grow(m),INK);p.fill(m,'0a0814');p.r(x-14,y+31,29,3,TOMB[3]*.85)
                    if (k+x)%3==0:p.solid(poly([(x-7,y-2),(x+7,y-2),(x+10,y+6),(x+7,y+30),(x-7,y+30),(x-10,y+6)]),TOMB*.8,3)
                    else:skull(p,x,y+10);p.solid(box(x-6,y+19,13,12),TOMB*.7,3)
                a=160;banner(p,a,y-10,46)
                for a in(66,254):
                    for j in range(y-40,y+50,6):p.r(a,j,3,5,IRON[1]);p.r(a+1,j+1,1,3,INK);p.r(a,j,1,4,IRON[2])
        L=[]
        for f,s in((X<34+6*np.sin(Y/11+n)+3*np.sin(Y/4),1),(X>285+6*np.sin(Y/13+n)+3*np.sin(Y/5),1)):
            p.fill(grow(grow(f)),INK)
            if n<2:p.bricks(f,TOMB*.9,20,12,.5)
            else:p.rocks(f,ROCK,14,.8)
        if n:
            for y in range(60,H,[1,170,110][n]):
                s=(y//10)%2;x=44 if s else 276;L.append((x,y+18,70,54,'ffa050',.8))
        p.light([(.54,.52,.72),(.52,.48,.66),(.56,.50,.60)][n],L+([(160,0,190,260,'a8d8ff',.9)] if n==2 else []))
        for x,y,*_ in L:
            p.r(x-3,y-13,7,4,INK);p.r(x-2,y-12,5,2,IRON[2]);lamp(p,x,y,y-10)
        O[f'cl_{n}']=p.image()
    def slab(p,i):
        m=box(1,1,46,9)
        for j in range(0,46,4):
            if p.q.random()<.5:m&=~box(1+j,9-int(p.q.integers(0,2)),4,4)
        if i<2:
            p.fill(grow(m)&~m,INK);p.bricks(m,TOMB*1.12,17,60,.55);p.r(1,1,46,2,TOMB[4]*1.2);p.r(1,3,46,1,TOMB[2])
            if i==1:
                for x in(9,22,36):p.crack(x,2,8,INK,.2,1.2)
        else:beam(p,1,1,46,7)
    O['cl_slab']=sheet(48,12,3,slab,3,bg=None)
    def out(p,i):
        """the mouth of the shaft: early light over a forest, with mist lying in it"""
        X,Y=K.X,K.Y;t=np.arctan2(Y-20,X-160);k=1+.05*np.sin(t*7)+.035*np.sin(t*13+1)+.02*np.sin(t*29);r=np.hypot((X-160)/96,(Y-20)/62)/k;m=r<1;o=(r<1.09)&~m;p.fill(grow(r<1.09),INK);p.rocks(o,ROCK*1.15,9,.8,.12,.7);p.k|=o;p.fill(grow(m)&~m,INK)
        S=ramp('5a86b4 74a0c4 92bcd6 b8d8e4 e4eed8 ffe8b8');h=(Y+20*np.exp(-((X-196)/60.)**2)*.6);p.a[m]=S[np.clip((h/9.5).astype(int),0,5)][m];p.k|=m
        for a,z,c in((19,19,'e4eed8'),(14.4,14.4,'fff4d0'),(11.4,11.4,'fffdf0')):p.fill(ell(196,34,a,z)&m,c)
        for x,y,w in((110,14,17),(138,24,12),(226,16,14),(84,30,9)):
            b=(ell(x,y,w,2.6)|ell(x-w*.3,y-2,w*.42,3)|ell(x+w*.25,y-2.4,w*.36,3.6))&m;p.fill(b,'f4f6ec');p.fill(b&(Y>y),'c4dce4')
        for b,c,st,hh in((49,'86aeb4',7,9),(58,'4c7c80',9,13),(70,'24484c',11,17)):
            f=Y>b+2*np.sin(X/14+b)
            for x in range(58,264,st):
                g=hh*(.7+.5*abs(np.sin(x*1.7+b)));f|=(abs(X-x)<(Y-(b-g))*.34)&(Y>b-g)&(Y<=b+3)
            p.fill(f&m,c)
            if b<70:p.fill((abs(Y-b-5-1.5*np.sin(X/17+b))<2)&m&(X%37>4),'b8d8e4' if b<50 else '86aeb4')
        p.fill(m&(r>.955)&(Y>30),'fff0c0')
        for x,h in((88,30),(97,17),(110,16),(222,20),(231,13),(240,34)):p.solid(poly([(x-6,-2),(x+6,-2),(x+1,h)]),ROCK,4)
    O['cl_out']=sheet(320,100,1,out,1,bg=None)
    def smoke(p,i):
        q=p.q
        for j,(b,c,o) in enumerate(((14,'2a1048','8a3ce0'),(30,'180a2c','8a3ce0'),(44,'0a0612','5a1b8c'))):
            m=K.Y>b+6
            for x in range(-10,335,17):
                for w in(-320,0,320):m|=ell(x+w+q.uniform(-4,4)*0,b+4*np.sin(x/320*6.283*3+j*2)+3,12+3*np.sin(x*1.7+j),11+2*np.cos(x*2.3+j))
            p.fill(grow(m)&~m,o);p.fill(m,c)
    O['cl_smoke']=sheet(320,120,1,smoke,1,bg=None)
    F=((-60,-30,-6,18,44),(.62,.9,1,.94,.74))
    def claw(p,i):
        x,y,z=36,58,42;a=-90;b=[8,17,27][i];J=[];p.tube(x-2.6,120,x-2.6,y,3.4,BONE,.8);p.tube(x+3,120,x+3,y,4,BONE,.8)
        for k,(g,l) in enumerate(zip(*F)):
            t=np.radians(a+g);px,py=x+np.cos(t)*z*.2,y+np.sin(t)*z*.2;P=[(px,py)]
            for j,f in enumerate((.36,.27,.2,.13)):tt=t+np.radians((.12 if g==-6 else 1 if g<0 else -.75)*b*j*.8);px+=np.cos(tt)*z*l*f;py+=np.sin(tt)*z*l*f;P.append((px,py))
            for j in range(4):
                (x0,y0),(x1,y1)=P[j],P[j+1];r=z*(.075-.011*j);m=cap(x0,y0,x1,y1,max(r*.72,.8))|ell(x0,y0,max(r*1.1,1),max(r*1.1,1))
                if j==3:m=cap(x0,y0,x1,y1,1.2,.4)
                p.solid(m,BONE,4)
        carpals(p,x,y,a,z*1.05,BONE)
    O['cl_claw']=sheet(72,96,3,claw,3,bg=None);return O
def beasts(ROOT):
    """the two heavier dead, and the plain one crawling up out of the floor"""
    from sprites import load
    B=ROOT+"/BaseAsset/Characters(100x100 split)/";O={}
    for k,n in(("aske","Armored Skeleton"),("gske","Greatsword Skeleton")):
        for a in("Idle","Walk","Hurt","Death","Attack01","Attack02"):O[f"{k}_{a.lower()}"]=load(f"{B}{n}/{n}/{n}_{a}.png")
    O["skel_rise"]=load(B+"Skeleton/Skeleton/Skeleton_Summon.png");return O
def everything(ROOT):
    O=beasts(ROOT);R=json.load(open(HERE+"/../data/tomb.json",encoding="utf8"))["rooms"]
    for k,r in R.items():O['tb_'+k]=room(k,r)
    for k,(w,h,f) in PROPS.items():O['tp_'+k]=sheet(w,h,1,lambda p,i:f(p,w//2,h-4),bg=None)
    for i,c in enumerate(('ff626f','7dffb9','83bfff')):O[f'tp_coffin{i}']=sheet(48,42,2,lambda p,j:coffin(p,18,h_-5,c,j),2,bg=None)
    O.update(gates());O.update(flames());O.update(centi());O.update(giant());O.update(climb());size(320,180);return O
h_=42
if __name__=="__main__":
    import sys,time;t=time.time();O=everything(os.path.abspath(HERE+"/../../.."));out=sys.argv[1];os.makedirs(out,exist_ok=True)
    for k,v in O.items():v.save(f"{out}/{k}.png")
    print(len(O),'pictures',round(time.time()-t,1),'s',sum(os.path.getsize(f"{out}/{k}.png") for k in O)//1024,'KB')
