"""When a lord goes down, light breaks out of him until he bursts."""
import math
import numpy as np
from PIL import Image
from sprites import hx,strip
WHITE=hx('ffffff')
PAL=dict(sking=[hx(c) for c in('1e4420','63ab3f','d8f088')],gking=[hx(c) for c in('38145c','b45cf0','f0c0ff')],wking=[hx(c) for c in('16265c','7cb4ec','e4f6ff')])
def grid(w,h): Y,X=np.mgrid[0:h,0:w].astype(float);return X,Y
def lay(shape,L,P):
    """three nested shapes, dark rim around the widest"""
    o=np.zeros(shape+(4,),np.uint8);B=L[0]|L[1]|L[2];p=np.pad(B,1);o[(p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])&~B]=P[0]
    for m,c in zip(L,(P[1],P[2],WHITE)): o[m]=c
    return o
def ray(L,X,Y,cx,cy,a,s,e,r):
    """a splinter of light from s to e out of the middle, widest near its foot"""
    A=math.radians(a);u=(X-cx)*math.cos(A)-(Y-cy)*math.sin(A);v=np.abs((X-cx)*math.sin(A)+(Y-cy)*math.cos(A))
    for j,z in enumerate((1.,.66,.34)):
        E=s+(e-s)*(.55+.45*z);M=s+(E-s)*.2;L[j]|=(u>=s)&(u<=E)&(v<=np.where(u<M,.4+r*z*(u-s)/max(M-s,.1),r*z*(E-u)/max(E-M,.1)))
def cracks(P):
    """12 frames of 150x120, middle at (75,64): one more ray every other frame, each of them flickering"""
    X,Y=grid(150,120);F=[];AN=[62,158,17,112,-14,196,84,38,138]
    for i in range(12):
        L=[np.zeros(X.shape,bool) for _ in range(3)]
        for n,a in enumerate(AN[:2+i*7//11]):
            age=i-max(0,(n-1)*11/7);k=min(1,.45+age*.2)*(1 if (i+n)%2 else .84)
            ray(L,X,Y,75,64,a,10,10+(50 if n%3 else 60)*k,3.6 if n%2 else 4.6)
        F.append(Image.fromarray(lay(X.shape,L,P)))
    return strip(F)
def pop(P):
    """6 frames of 44x44: a spark opens to a star, the star to a ring, the ring to crumbs"""
    X,Y=grid(44,44);F=[]
    for i in range(6):
        L=[np.zeros(X.shape,bool) for _ in range(3)];d=np.hypot(X-22,Y-22);t=np.arctan2(Y-22,X-22)
        if i<3:
            R=(6,10,11)[i]
            for j,z in enumerate((1.,.72,.42)): L[j]|=d<=R*z
            for a in range(0,360,45): ray(L,X,Y,22,22,a+i*8,2,(12,20,19)[i]*(1 if a%90 else .8),(2.6,3.2,2)[i])
            if i==2:
                for j in range(3): L[j]&=d>6
        else:
            R=(14,16.5,18)[i-3];w=(2.6,1.9,1.2)[i-3];m=(np.abs(d-R)<w)&(np.sin(t*6+1)>(-.35,.25,.65)[i-3]);L[0]|=m;L[1]|=m&(np.abs(d-R)<w*.5)
        F.append(Image.fromarray(lay(X.shape,L,P)))
    return strip(F)
def moved(m,x,y):
    """the same shape, x and y pixels further on"""
    o=np.zeros_like(m);h,w=m.shape;o[max(0,y):h+min(0,y),max(0,x):w+min(0,x)]=m[max(0,-y):h-max(0,y),max(0,-x):w-max(0,x)];return o
def rim(m): return (moved(m,1,0)|moved(m,-1,0)|moved(m,0,1)|moved(m,0,-1))&~m
def grain(h,w,seed,z=9):
    """soft lumps between 0 and 1; whatever thins out is eaten away along them"""
    q=np.random.default_rng(seed);t=q.random((h//z+3,w//z+3));Y,X=np.mgrid[0:h,0:w]/z;i,j=Y.astype(int),X.astype(int);v,u=Y-i,X-j;v=v*v*(3-2*v);u=u*u*(3-2*u)
    n=(t[i,j]*(1-u)+t[i,j+1]*u)*(1-v)+(t[i+1,j]*(1-u)+t[i+1,j+1]*u)*v;return np.argsort(np.argsort(n.ravel())).reshape(h,w)/(h*w)
def burst(P):
    """10 frames of 220x140, ground at y=122, middle at (110,92): everything at once, then one torn cloud that drifts apart, and a ring over the ground"""
    X,Y=grid(220,140);cx,cy,g=110,92,122;F=[];q=np.random.default_rng(11);N=grain(140,220,5)
    C=[(math.radians(a+q.uniform(-14,14)),q.uniform(.45,1.12),q.uniform(6,17)) for a in list(range(-8,190,13))*2]
    for i in range(10):
        L=[np.zeros(X.shape,bool) for _ in range(3)];f=i/9;out=1-(1-f)**2.4;o=np.zeros(X.shape+(4,),np.uint8)
        if i>=1:
            m=np.zeros(X.shape,bool)
            for a,v,r in C:
                R=r*(.75+.5*out);m|=np.hypot(X-cx-math.cos(a)*v*(18+62*out),(Y-cy+math.sin(a)*v*(12+44*out)+9*f)*1.08)<=R
            if i>=3: m&=N>(i-2.4)/7.2                                                                          # it tears
            m&=Y<=g
            o[rim(m)]=P[0];o[m]=P[1];o[m&~moved(m,-3,-3)]=[int(c*.68) for c in P[1][:3]]+[255];o[m&~moved(m,2,3)]=P[2]
            if i<4: o[m&~moved(m,1,1)]=WHITE
        if i<5:
            s,e=((0,.55),(0,1),(.25,1.1),(.55,1.15),(.85,1.18))[i]
            for n in range(14): ray(L,X,Y,cx,cy,n*360/14+(5 if n%2 else -4),s*70,e*(84 if n%2 else 60),(8,8,6,4,2.4)[i])
        if i<3:
            d=np.hypot(X-cx,Y-cy)
            for j,z in enumerate((1.,.8,.6)): L[j]|=d<=(22,34,24)[i]*z
        k=lay(X.shape,L,P);o[k[...,3]>0]=k[k[...,3]>0]
        if i<8:                                                                                                # the ring on the ground
            R=30+72*out;r=np.hypot(X-cx,(Y-g+4)*5);t=np.arctan2((Y-g+4)*5,X-cx);m=(np.abs(r-R)<4.6-i*.45)&(np.sin(t*11+2)>(-2 if i<3 else -1.1+i*.22));o[m]=P[2] if i<4 else P[1]
        o[g+4:]=0;F.append(Image.fromarray(o))
    return strip(F)
def smoke():
    """what was in the crown gets away: 16 frames of 64x120, the crown at (32,112). A dark rag with a torn tail, violet along its lit side"""
    INK,A,B,Cc=(hx(c) for c in('0c0614','2a1240','5a2a88','a860e8'));X,Y=grid(64,120);F=[];q=np.random.default_rng(3);J=[(q.uniform(-1,1),q.uniform(.6,1.4)) for _ in range(34)]
    for i in range(16):
        m=np.zeros(X.shape,bool);head=min(1.25,(i+1)/11);tail=max(0,(i-6)/9)*1.1;N=grain(120,64,20+i//2,6)
        for n,(j,z) in enumerate(J):
            u=tail+(head-tail)*n/33
            if u>1.02 or head<=tail: continue
            k=n/33;y=112-u*100;x=32+math.sin(u*5.2-i*.32)*(3+10*u)+j*(1+4.5*k);r=(1.4+5.6*k**1.3)*z*(1-.55*max(0,u-.7)/.3);m|=np.hypot(X-x,(Y-y)*.8)<=r
        if i>3: m&=~((N>.8-.022*i)&(Y>112-(tail+(head-tail)*.75)*100))
        o=np.zeros(X.shape+(4,),np.uint8);o[rim(m)]=INK;o[m]=A;o[m&~moved(m,2,2)]=B;o[m&~moved(m,1,1)&(((X+Y)//5+i)%3>0)]=Cc;F.append(Image.fromarray(o))
    return strip(F)
def everything():
    O=dict(fx_smoke=smoke())
    for k in PAL: O.update({'fx_crack_'+k:cracks(PAL[k]),'fx_pop_'+k:pop(PAL[k]),'fx_end_'+k:burst(PAL[k])})
    return O
if __name__=="__main__":
    import sys
    O={k:v for k,v in everything().items() if not k.endswith('sking')};b=Image.new("RGBA",(max(o.width for o in O.values()),sum(o.height+4 for o in O.values())),(60,48,64,255));y=0
    for o in O.values(): b.alpha_composite(o,(0,y));y+=o.height+4
    b.save(sys.argv[1])
