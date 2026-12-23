"""What the slime king throws about: the wave that runs along the ground, the splash of his landing, the spout that comes out of the floor, the crests of the ring, and his crown, spinning.
Goo is a heap of round drops. Every pixel takes its light from the drop it belongs to, so it looks round and wet; the greens are those of his body, the line is black."""
import math
import numpy as np
from PIL import Image
from sprites import hx
from slimeking import CROWN,CP,grow
K,D,M,L,B,S=(hx(c) for c in('000000','2f5854','3b7d4f','63ab3f','a0c537','d8f088'))
def blur(a,n):
    for _ in range(n):
        for x in(0,1): q=np.pad(a,1,mode="edge");a=(q[1:-1,1:-1]*2+(q[:-2,1:-1]+q[2:,1:-1] if x else q[1:-1,:-2]+q[1:-1,2:]))/4
    return a
def goo(w,h,drops,cut=(),floor=None,soft=7,pal=None):
    """soft: over how many pixels the light bends; one body, however many drops it is made of"""
    Y,X=np.mgrid[0:h,0:w].astype(float);m=np.zeros((h,w),bool)
    for x,y,r in drops:
        if r>=.8: m|=np.hypot(X-x,Y-y)<=r
    for x,y,r in cut: m&=np.hypot(X-x,Y-y)>r
    if floor is not None: m&=Y<=floor
    a=np.pad(m.astype(float),6);
    if floor is not None: a[floor+7:]=a[floor+6]
    f=blur(a,soft);gy,gx=np.gradient(f);lit=(gy*.95+gx*.3)[6:-6,6:-6]*4.2
    if floor is not None: lit=lit-.16*np.clip(1-(floor-Y)/9,0,1)
    ink,*T=[hx(c) for c in pal] if pal else (K,D,M,L,B,S);o=np.zeros((h,w,4),np.uint8);o[grow(m)]=ink
    if floor is not None: o[floor+1:]=0
    for lo,c in zip((-9,-.2,.03,.2,.4),T): o[m&(lit>lo)]=c
    return Image.fromarray(o)
def strip(F): o=Image.new("RGBA",(F[0].width*len(F),F[0].height));[o.paste(f,(i*F[0].width,0)) for i,f in enumerate(F)];return o
TAU=2*math.pi
def surge(n=6):
    """a breaker of goo running to the right; the foot of its front stands at (46,38) of a 66x42 cell"""
    F=[]
    for i in range(n):
        t=i/n;w=lambda k,a=1.: a*math.sin(TAU*(t+k));P=[]
        for x in range(3,47):
            u=x/46;top=38-2-25*u**1.55-w(-u*2,1.5)*u*(1-u)*3
            for y in range(int(top)+3,39,3): P.append((x,y,3))
        P+=[(44+k*1.7,13.5+k*k*.32+w(k*.05,.8),4.6-k*.5) for k in range(7)]                                   # the lip, hanging over
        P+=[(55+w(.1),24+((t*2)%1)*9,1.9*(1-(t*2)%1)+.4),(49+w(.5),37,3),(53+w(.8),38,2.2)]                    # it drips, and pushes a little ahead of it
        for k in range(4): v=(t+k/4)%1;P.append((40-v*30,11-math.sin(v*math.pi)*8+v*13,2.3*(1-v)+.4))
        f=goo(66,42,P,cut=[(56,27+w(.3,.7),9.4)],floor=38).copy();p=f.load()
        for k in range(5):                                                                                   # light running up its back
            v=(t+k/5)%1;n=int(5+9*math.sin(v*math.pi))
            for q in range(n):
                x=int(8+v*32+q*.8);y=int(37-(3+k*3.1%9)*(x/46)-20*(x/46)**1.8*(.35+.5*(k*.37%1)))
                if p[x,y][:3] in(M[:3],L[:3]): p[x,y]=L if p[x,y][:3]==M[:3] else B
        F.append(f)
    return strip(F)
def splash(big,n=7):
    """goo thrown up on both sides of where he comes down; the middle of the ground at (w/2,h-4)"""
    w,h,R,V=(190,84,34,1.) if big else (124,50,28,.62);F=[]
    for i in range(n):
        a=(i+.7)/n;P=[]
        for s in(-1,1):
            for an,v,r in((20,62,3.4),(36,88,4.6),(50,70,3.6),(63,98,4.4),(78,74,3.2)):                        # five tongues, each with a round head
                an=math.radians(an+s*3);v*=V*(1+.08*s);last=1-max(0,a-.35)*1.35
                for j in range(41):
                    u=j/40
                    if a>.55 and u<=.93 and j%14: continue
                    if u<(a-.32)*1.7: continue                                                                # the stems let go from below
                    X=R*(.55+.45*math.cos(an))+math.cos(an)*v*a*1.35*u;Y=(math.sin(an)*v*a*2.1-88*V*a*a*1.25)*u
                    if Y>-2: P.append((w/2+s*X,h-4-Y,(r if u>.93 else r*(.42+.25*(1-u)))*last*(1 if big else .74)))
            for j in range(12): P.append((w/2+s*(R*.35+j*(3+5*a)*(1 if big else .7)),h-3,(7.5-j*.45)*(1-a)**.8*(1 if big else .7)))
        F.append(goo(w,h,P,floor=h-4,soft=5))
    return strip(F)
def spout():
    """8 frames of 44x92, the ground at y=88: it breaks out, stands, and falls back"""
    F=[]
    for i,(H,W) in enumerate(((16,1.),(50,1.05),(74,1.),(78,.95),(70,.9),(48,.75),(24,.6),(8,.45))):
        P=[];t=i*.21
        for j in range(int(H/4)+1): u=j*4/max(H,1);P.append((22+math.sin(u*5-i*1.3)*2.2*u,88-j*4,(7.6-3*math.sin(min(1,u)*math.pi*.8))*W))
        if i<6:
            y=88-H;P+=[(22+math.sin(5-i*1.3)*2,y,8.6*W),(15,y+4+i,5*W),(29,y+5+i,4.6*W),(11-i*.6,y+10+i*3,3*W),(33+i*.6,y+12+i*3,2.8*W)]
        for s in(-1,1):
            for j in range(3): P.append((22+s*(7+j*3.4),88-j*(1.5 if i>4 else 0)-max(0,2-j)*2,(5.4-j*1.2)*(1 if i<5 else .7)))
            u=i/7;P.append((22+s*(6+15*u),88-H*.5-20*u+46*u*u,2.4*(1-u)+.6))
        F.append(goo(44,92,P,floor=88))
    return strip(F)
def boil(n=6):
    """the ground before the spout: a puddle that bubbles, 40x16, ground at y=12"""
    F=[]
    for i in range(n):
        t=i/n;P=[(20+j*3.6,13.5,3.4-abs(j)*.45) for j in range(-4,5)]
        for k,(x,r) in enumerate(((12,3.),(21,3.8),(28,2.8))): u=(t+k*.37)%1;P.append((x,12-u*4,r*math.sin(u*math.pi)))
        F.append(goo(40,16,P,floor=13))
    return strip(F)
def crest(n=6):
    """one tooth of the ring that runs out over the floor, 18x18, ground at y=15"""
    F=[]
    for i in range(n): s=math.sin(TAU*i/n);F.append(goo(18,18,[(4,15,3.6),(9,14,5),(14,15,3.6),(9+s,9-s,3.6),(9+s*1.6,5.5-s*1.6,2.1)],floor=16))
    return strip(F)
def stones():
    """a blow that runs through the ground: three slabs break out and sink again. 5 frames of 26x32, ground at y=28"""
    INK,E1,E2,E3,E4=(hx(c) for c in('000000','4a2c28','7c4a34','b07848','e8bc80'));F=[]
    for i,up in enumerate((.5,1.,.94,.6,.25)):
        o=np.zeros((32,26,4),np.uint8);Y,X=np.mgrid[0:32,0:26].astype(float);A=np.zeros((32,26),bool);S=[]
        for x,w,h,l in((7,4.6,13,-3.2),(18.5,4.4,11,3.6),(12.5,5.6,23,1.2)):
            h*=up;t=np.clip((28-Y)/max(h,1),0,1.2);c=x+l*t;r=w*(1-t**1.5*.82);m=(Y<=28)&(t<=1)&(np.abs(X-c)<=r);S.append((m,c,r,t));A|=m
        o[grow(A)]=INK
        for m,c,r,t in S:
            e=grow(m)&~m&A;o[e]=INK;o[m]=E2;o[m&(X<c-r*.05)]=E3;o[m&(X<c-r*.55)]=E4;o[m&(X>c+r*.5)]=E1;o[m&(((X*2+Y*3)%17)<1.2)]=E1
        o[29:]=0
        for k in range(7):                                                                                    # clods
            a=math.radians(25+k*21);v=(9+k*5%7)*(1+i*.35);x=int(13+math.cos(a)*v);y=int(26-math.sin(a)*v*1.1+i*i*1.3)
            if 1<x<24 and 1<y<28 and i<4: o[y:y+2,x:x+2]=E2;o[y,x]=E4
        F.append(Image.fromarray(o))
    return strip(F)
# ---- the goblin king: what his axe does to the ground, what his people throw, and what the crown lets him throw
ROCK=dict(own=('000000','3c2224','6c4434','a07048','dca870','ffd070','f08838'),crown=('000000','241440','4c2c78','7c50b0','b890e8','ffffff','c060f8'))
def slabs(k):
    """the ground breaking open in a line: 6 frames of 46x64, ground at y=60, leaning the way the blow runs (right)"""
    ink,e1,e2,e3,e4,g1,g2=(hx(c) for c in ROCK[k]);F=[]
    for i,up in enumerate((.42,.9,1.,.96,.6,.22)):
        o=np.zeros((64,46,4),np.uint8);Y,X=np.mgrid[0:64,0:46].astype(float);A=np.zeros((64,46),bool);S_=[]
        for x,w,h,l in((10,6,25,-5),(35,6.4,29,10),(16,7,41,1),(27,8,50,7)):
            h*=up;t=(60-Y)/max(h,1);c=x+l*np.clip(t,0,1);v=np.clip(t,0,1);r_=w*np.where(v<.62,1-.18*v,.89*(1-(v-.62)/.38));m=(t>=0)&(t<=1)&(X-c<=r_)&(c-X<=r_*(1+.25*(v>.4)*(v<.62)));S_.append((m,c,r_,v,h));A|=m
        o[grow(A)]=ink
        for n,(m,c,r_,v,h) in enumerate(S_):
            o[grow(m)&~m&A]=ink;o[m]=e2;q=(X-c)/np.maximum(r_,.5);o[m&(q<.1)]=e3;o[m&(q<-.45)]=e4;o[m&(q>.55)]=e1
            vein=np.abs(q-.15-.35*np.sin(Y*.45+n*2))<1.3/np.maximum(r_,1);o[m&vein&(v<.72)]=g2 if i in(1,2,3) else e1                                      # it still glows inside
            if i in(1,2): o[m&vein&(v<.34)]=g1
        o[61:]=0
        glow=(np.abs(X-22)<19*(1-i*.12))&(Y>=58-(2 if i<3 else 0)-np.abs(np.sin(X*1.1+i))*3)&(Y<=60)
        if i<4: o[glow]=g2;o[glow&(Y>=59)]=g1
        q=np.random.default_rng(5)
        for _ in range(9):                                                                                    # splinters
            an=math.radians(q.uniform(25,150));v=q.uniform(16,34)*(.45+i*.2);x=round(24+math.cos(an)*v);y=round(48-math.sin(an)*v+i*i*2.2)
            if 1<x<43 and 1<y<58 and i<5: o[y:y+2,x:x+2]=e1;o[y,x:x+2]=e3;o[y,x]=e4
        F.append(Image.fromarray(o))
    return strip(F)
def dust(n=7):
    """where he lands: dust rolling out both ways and stones thrown up, 170x64, ground at y=60"""
    F=[];q=np.random.default_rng(8);C=[(q.uniform(28,152),q.uniform(60,120),int(q.integers(2,5))) for _ in range(16)]
    for i in range(n):
        a=(i+.6)/n;P=[]
        for s in(-1,1):
            for j in range(9): P.append((85+s*(22+(j*5+6)*(.35+a*1.0)),59-(1.5+j%3*3.2)*(1-a*.3)-(j%2)*a*7,(8.5-j*.45)*(1-a)**.75*(.7+.3*min(1,a*4))))
        f=goo(170,64,P,floor=60,soft=5,pal=('5a4238','a88468','cdb08c','e6d2ae','f6ead0','ffffff'));p=f.copy();o=np.array(p)
        for an,v,z in C:
            x=int(85+math.cos(math.radians(an))*v*a*1.05);y=int(58-math.sin(math.radians(an))*v*a*1.5+118*a*a)
            if 2<x<164 and 2<y<59: o[y:y+z,x:x+z]=hx('4a2c28');o[y:y+z-1,x:x+z-1]=hx('7c4a34');o[y,x:x+z-1]=hx('dca870')
        F.append(Image.fromarray(o))
    return strip(F)
def boom():
    """a goblin's bomb going off: 8 frames of 84x76, ground at y=70"""
    HOT=[('f08838','ffe890','ffffff','ffffff','ffffff','ffffff'),('a83c28','ffb040','ffd870','fff2b8','ffffff','ffffff'),('702028','e0602c','f89038','ffc850','ffe890','fff8d8'),('4a1c24','a83c28','d85c2c','f08838','ffb848','ffe080'),
        ('241820','54303a','8c3c30','c0502c','e88038','ffb848'),('201820','3c2c38','54404a','70545a','9c5c44','d87838'),('201820','3c3440','544a56','70646c','8c8088','a89ca0'),('201820','3c3440','544a56','70646c','8c8088','a89ca0')]
    F=[]
    for i,(R,b,lift) in enumerate(((9,.55,0),(17,.6,1),(23,.62,3),(27,.6,6),(29,.5,10),(31,.4,15),(33,.27,20),(35,.13,25))):
        P=[(42,56-lift,R*.72*(1 if i<5 else 0))]
        for j in range(11): an=j*TAU/11+.3;P.append((42+math.cos(an)*R*.8,56-lift-math.sin(an)*R*.78*(1 if math.sin(an)>0 else .55),R*b*(.8+.35*((j*5)%4)/3)))
        cut=[(42+math.cos(j*2.1)*R*.4,58-lift-math.sin(j*2.1)*R*.4,(i-4)*3.6) for j in range(3)] if i>4 else ()
        f=goo(84,76,P,cut=cut,floor=70,soft=5,pal=HOT[i])
        if 0<i<6:                                                                                             # the fire inside is a moment younger than its rim
            for q,z in((.72,1),(.44,2)):
                if i==5 and z==1: continue
                k=max(0,i-z);R2=R*q;Q=[(42,58-lift,R2*.7)]+[(42+math.cos(j*TAU/8+i*.5)*R2*.75,58-lift-math.sin(j*TAU/8+i*.5)*R2*.7,R2*.42*(.8+.3*(j%3))) for j in range(8)]
                n_=np.array(goo(84,76,Q,cut=cut,floor=70,soft=5,pal=(HOT[k][1],)+HOT[k][1:]));b=np.array(f);t=(n_[...,3]>0)&(b[...,3]>0);b[t]=n_[t];f=Image.fromarray(b)
        F.append(f)
    return strip(F)
def arc(n=4):
    """what flies off the axe: a crescent running to the right, 40x36, its middle at (24,18)"""
    F=[]
    for i in range(n):
        Y,X=np.mgrid[0:36,0:40].astype(float);d=np.hypot((X-15)/1.02,Y-18);m=(d<=16)&(np.hypot(X-(7-(i%2)),Y-18)>15);o=np.zeros((36,40,4),np.uint8);o[grow(m)]=hx('1c0c34')
        o[m]=hx('6c2ca8');o[m&(d>8.5)]=hx('b45cf0');o[m&(d>12)]=hx('f0c0ff');o[m&(d>14)]=hx('ffffff')
        for k in range(5): x=int(12-((i*3+k*5)%13));y=7+k*5;o[y,max(0,x):x+6]=hx(('b45cf0','6c2ca8')[k%2])
        F.append(Image.fromarray(o))
    return strip(F)
def crown():
    c=Image.new("RGBA",(27,27))
    for j,r in enumerate(CROWN):
        for i,ch in enumerate(r):
            if ch!='.': c.putpixel((i+4,j+9),hx(CP[ch]))
    F=[]
    for i in range(8):
        b=c.resize((27*8,27*8),0).rotate(-45*i,0);p=b.load();f=Image.new("RGBA",(27,27))
        for y in range(27):
            for x in range(27):
                q={}
                for v in range(1,8,2):
                    for u in range(1,8,2): k=p[x*8+u,y*8+v];q[k]=q.get(k,0)+1
                k=max(q,key=q.get);f.putpixel((x,y),k if k[3] else (0,0,0,0))
        F.append(f)
    return strip(F)
def everything(): return dict(fx_surge=surge(),fx_splash=splash(True),fx_splat=splash(False),fx_spout=spout(),fx_boil=boil(),fx_crest=crest(),fx_stones=stones(),fx_slab=slabs('own'),fx_slab2=slabs('crown'),fx_dust=dust(),fx_boom=boom(),fx_arc=arc(),fx_crown=crown())
if __name__=="__main__":
    import sys
    O=everything();w=max(o.width for o in O.values());b=Image.new("RGBA",(w,sum(o.height+4 for o in O.values())),(208,120,90,255));y=0
    for o in O.values(): b.alpha_composite(o,(0,y));y+=o.height+4
    b.resize((b.width*2,b.height*2),0).save(sys.argv[1])
