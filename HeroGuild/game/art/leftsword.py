"""The sword the swordsman leaves behind when she steps back: it falls, stands in the ground, light climbs its blade, and it bursts. Steel and gold of her own sword, the blues of her own cuts."""
import math
import numpy as np
from PIL import Image
from sprites import hx,strip
INK=hx('000000');DEEP=hx('1c3f86');BLUE=hx('54a5f4');PALE=hx('add8ef');WHITE=hx('ffffff')
W,H,G,CX=37,64,56,18          # a cell, the ground in it, the middle of the blade
TOP=G-35                      # the pommel
STEEL=[hx(c) for c in('f2f8fc','b4ccd8','587890','8caabc','64849a')];LIT=[WHITE,WHITE,PALE,WHITE,PALE]
GOLD=[hx(c) for c in('fff0a8','e8b040','b0702c','74421c')];GRIP=[hx(c) for c in('a8683c','7c4428','522a1c')]
def sword(lit=0.,lean=0,tip=False,pulse=False):
    """lit: how far up the blade the light has come, 0..1; lean: pixels the pommel is off to a side; tip: in the air, the whole point shows"""
    c={};y0=TOP;put=lambda x,y,k:c.__setitem__((x,y),k)
    for y,r in((0,1),(1,2),(2,1)):                                                                            # pommel
        for x in range(-r,r+1): put(x,y0+y,GOLD[0] if x<0 and y<2 else GOLD[2] if x>0 else GOLD[1])
    for y in range(3,9):                                                                                      # grip, bound with leather
        for x in(-1,0,1): put(x,y0+y,GRIP[min(2,x+1+(y%2))])
    for y,r in((9,7),(10,8),(11,6)):                                                                          # guard, its ends drawn down
        for x in range(-r,r+1): put(x,y0+y,GOLD[0] if y==9 else GOLD[1] if y==10 and x<3 else GOLD[2])
    for s in(-1,1):
        for x,y in((8,11),(7,12),(8,12)): put(s*x,y0+y,GOLD[1] if s<0 else GOLD[2])
    for x,y in((0,8),(-1,9),(0,9),(1,9),(-1,10),(0,10),(1,10),(0,11)): put(x,y0+y,WHITE if (x,y)==(-1,9) or pulse else PALE if (x,y) in((0,8),(0,9)) else BLUE)
    b0=y0+12;n=30 if tip else G-b0+1;glow=set()
    for j in range(n):
        y=b0+j;r=3 if j<3 else 2;r=r if not tip or j<n-6 else max(0,2-(j-(n-6))//2);on=lit>0 and (G-y)<=lit*(G-b0)+.01;edge=on and (G-y)>lit*(G-b0)-1.5 and lit<1
        for x in range(-r,r+1): put(x,y,WHITE if edge or pulse and on else (LIT if on else STEEL)[min(4,max(0,x+2))])
        if on: glow.add(y)
    o=np.zeros((H,W,4),np.uint8);sx=lambda y:round((G-y)/(G-TOP)*lean)
    P={(CX+x+sx(y),y):k for (x,y),k in c.items()}
    for (x,y) in P:
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+a,y+b)
            if q not in P and 0<=q[0]<W and 0<=q[1]<H: o[q[1],q[0]]=BLUE if y in glow and (pulse or lit>=1) else DEEP if y in glow else INK
    for (x,y),k in P.items():
        if 0<=x<W and 0<=y<H: o[y,x]=k
    if not tip: o[G+1:]=0
    return o
def broken(o,spread=1.,light=False):
    """the earth it has thrown up on both sides"""
    A,B,C=(hx(c) for c in('c8b49c','94806c','5c4c44'))
    for x,w,h in((-6,3,5),(-10,2,3),(6,3,4),(10,2,2)):
        x=round(x*spread)
        for j in range(-1,h+1):
            r=round(w*(1-max(j,0)/h)) if j<h else 0;y=G-j
            for i in range(-r-1,r+2):
                X=CX+x+i
                if 0<=X<W and y<=G: o[y,X]=INK if abs(i)>r or j>=h else A if i<0 else B if i==0 else C
    if light:
        for i in range(-4,5): o[G,CX+i]=WHITE if abs(i)<3 else BLUE
    return o
def standing():
    """0 falling, 1-3 it strikes and shivers, 4-10 the light climbs, 11-12 full"""
    F=[sword(tip=True),broken(sword(lean=2),.7),broken(sword(lean=-1)),broken(sword())]
    F+=[broken(sword(lit=i/7),light=True) for i in range(1,8)]+[broken(sword(lit=1.,pulse=p),light=True) for p in(True,False)]
    return strip([Image.fromarray(o) for o in F])
def burst():
    """8 frames of 116x88, the ground at y=78: rays of light out of the blade, as far as it hurts; they come loose, thin out and are gone"""
    w,h,g=116,88,78;cx,cy=58,g-12;Y,X=np.mgrid[0:h,0:w].astype(float);F=[]
    RAY=[(90,56,5.5),(4,49,5),(176,49,5),(38,41,4.2),(142,41,4.2),(64,36,3.2),(116,36,3.2),(20,33,3),(160,33,3)]
    for i,(s,e,k,heart) in enumerate(((0,.42,1.25,9),(0,.88,1.35,13),(0,1,1.1,10),(.2,1,.95,0),(.42,1.02,.75,0),(.62,1.04,.55,0),(.8,1.05,.38,0),(.92,1.05,.25,0))):
        o=np.zeros((h,w,4),np.uint8);L=[np.zeros((h,w),bool) for _ in range(4)]
        for n,(a,l,q) in enumerate(RAY):
            if i>5 and n%2: continue
            A=math.radians(a);u=(X-cx)*math.cos(A)-(Y-cy)*math.sin(A);v=np.abs((X-cx)*math.sin(A)+(Y-cy)*math.cos(A));S,E=s*l,e*l
            for j,z in enumerate((1.,.72,.42)):
                m=S+(E-S)*(1-z)*.12;M=m+(E-S)*.24;Z=E-(E-S)*(1-z)*.45;r=q*k*z
                L[j]|=(u>=m)&(u<=Z)&(v<=np.where(u<M,.35+r*(u-m)/max(M-m,.1) if s else r,r*(Z-u)/max(Z-M,.1)))
        d=np.hypot(X-cx,(Y-cy)*1.05)
        if heart:
            for j,z in enumerate((1.,.78,.52)): L[j]|=d<=heart*z
        B=L[0];p=np.pad(B,1);edge=(p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])&~B
        o[edge]=DEEP;o[L[0]]=BLUE;o[L[1]]=PALE;o[L[2]]=WHITE
        R=(16,31,42,47,50,0,0,0)[i]                                                                          # a ring runs out over the ground
        if R:
            t=np.arctan2((Y-g+2)*4.5,X-cx);r=np.hypot(X-cx,(Y-g+2)*4.5);m=(np.abs(r-R)<(3.4,3.2,2.6,2,1.4)[i])&(Y>g-8);m&=(np.sin(t*9+i)>(-2,-2,-.6,0,.5)[i]);o[m]=PALE if i<3 else BLUE
        q=np.random.default_rng(7);f=(i+.6)/8                                                                # splinters of the steel
        for n in range(11):
            a=math.radians(q.uniform(12,168));v=q.uniform(34,58);x=round(cx+math.cos(a)*v*f**.7);y=round(cy-math.sin(a)*v*f**.7+26*f*f);z=2 if i>4 else 3 if n%3 else 4;s=1 if (n+i)%2 else -1
            if i<3 or i>6 or not(8<x<w-8 and 8<y<g-8): continue
            for j in range(z): o[y+j,x+s*j]=WHITE if j<z-1 else STEEL[3];o[y+j,x+s*j+1]=STEEL[4]
        o[g+1:]=0;F.append(Image.fromarray(o))
    return strip(F)
def everything(): return dict(fx_left=standing(),fx_leftburst=burst())
if __name__=="__main__":
    import sys
    O=everything();b=Image.new("RGBA",(max(o.width for o in O.values()),sum(o.height+4 for o in O.values())),(96,72,84,255));y=0
    for o in O.values(): b.alpha_composite(o,(0,y));y+=o.height+4
    b.resize((b.width*2,b.height*2),0).save(sys.argv[1])
