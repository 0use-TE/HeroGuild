"""The brush for the second chapter: shapes rounded with a few hard tones and a black outline, one dot of the art to one of the picture. size() sets the sheet everything is painted on."""
import numpy as np
from PIL import Image,ImageDraw

INK=(14,10,20);W=H=0;X=Y=None
def size(w,h):
    global W,H,X,Y
    W,H=w,h;Y,X=np.mgrid[0:h,0:w]
size(320,180)
def rim(m,fat):
    """how far every dot of a shape is from its edge, no further than `fat`"""
    big=(fat+1)**2;q=np.pad(m,fat+1,mode='edge');g=np.where(q,big,0).astype(float)
    for axis in(0,1):
        o=g.copy()
        for i in range(1,fat+1):
            for s in(i,-i): o=np.minimum(o,np.roll(g,s,axis)+i*i)
        g=o
    return np.minimum(np.sqrt(g),fat)[fat+1:-fat-1,fat+1:-fat-1]
hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
ramp=lambda s:np.array([hx(c) for c in s.split()])
BONE=ramp('3a3340 6a6068 948b8a b9b0a8 d9d1c2 f3eddc')
GOLD=ramp('4a2618 8c5024 c98a30 eebe4c fff0a8')
WOOD=ramp('2c1822 4c2a2c 74402f 9c5f3c c48850')
ROCK=ramp('241b2a 3a2a38 543c46 74535a 987070')
TOMB=ramp('1c1a30 2c2a48 413e62 5c5a80 8482a4')
IRON=ramp('1e1c2c 3a3a4c 5e6274 8c94a4 c4ccd4')
SOUL=('4a1c86','8a3ce0','c48cff','fbeeff');FIRE=('8c2a1a','e0601e','ffb23c','fff4b8')
def poly(p): return shape(p)
def ell(x,y,a,b): return ((X-x)/a)**2+((Y-y)/b)**2<.985  # a hair under one: no single dot sticking out at the poles
def box(x,y,w,h): return (X>=x)&(X<x+w)&(Y>=y)&(Y<y+h)
def cap(x0,y0,x1,y1,r0,r1=None):
    r1=r0 if r1 is None else r1;dx,dy=x1-x0,y1-y0;t=np.clip(((X-x0)*dx+(Y-y0)*dy)/max(dx*dx+dy*dy,1e-6),0,1);return np.hypot(X-x0-t*dx,Y-y0-t*dy)<r0+(r1-r0)*t-.03
def grow(m,diag=False):
    o=m.copy();o[1:]|=m[:-1];o[:-1]|=m[1:];o[:,1:]|=m[:,:-1];o[:,:-1]|=m[:,1:]
    if diag:o[1:,1:]|=m[:-1,:-1];o[:-1,:-1]|=m[1:,1:];o[1:,:-1]|=m[:-1,1:];o[:-1,1:]|=m[1:,:-1]
    return o
def blur(h,n):
    for _ in range(n):
        p=np.pad(h,1,mode='edge');h=(p[1:-1,1:-1]*2+p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/6
    return h
def curve(p,n=60):
    """a smooth line through the points"""
    p=[p[0]]+list(p)+[p[-1]];o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=[np.array(q,float) for q in p[i-1:i+3]]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
class Pic:
    def __init__(s,bg='0c0a14',seed=1): s.a=np.zeros((H,W,3))+hx(bg or '000000');s.k=np.full((H,W),bool(bg));s.q=np.random.default_rng(seed)
    def fill(s,m,c): s.k=s.k|m;s.a[m]=hx(c) if isinstance(c,str) else c
    def r(s,x,y,w,h,c): s.fill(box(x,y,w,h),c)
    def solid(s,m,R,fat=9,out=True,lift=0,speck=.03):
        """round a flat shape: height from the rim inward, light from the upper left, a few hard tones, black outline"""
        if not m.any(): return
        d=rim(m,fat);h=np.sqrt(np.maximum(0,fat*fat-(fat-d)**2));h=blur(h,3 if fat>5 else 1);gy,gx=np.gradient(h);n=np.sqrt(gx*gx+gy*gy+1);t=(gx*.55+gy*.75+.62)/n+lift
        t=t+(s.q.random((H,W))<speck)*-.14;k=np.clip((t*len(R)*.92).astype(int),0,len(R)-1)
        if out: s.fill(grow(m)&~m,INK)
        s.a[m]=R[k][m];s.k=s.k|m
    def rocks(s,m,R,size=13,flat=.8,lift=0,joint=.55):
        """broken stone: every lump has a lit upper edge, a few flat tones and a thin dark joint"""
        q=s.q;gw,gh=size*1.05,size*flat*1.05;cs,rs=int(W/gw)+3,int(H/gh)+3;px=((np.arange(cs*rs)%cs)-.5+q.uniform(-.44,.44,cs*rs))*gw;py=((np.arange(cs*rs)//cs)-.5+q.uniform(-.44,.44,cs*rs))*gh
        n=cs*rs;a=np.full((H,W),1e9);b=a.copy();i=np.zeros((H,W),int);o=i.copy();far=int(size*3);v=q.uniform(-.09,.09,n)
        # every lump only looks at its own neighbourhood: all distances at once would need gigabytes
        for k in range(n):
            u,e,c,f=max(0,int(px[k])-far),min(W,int(px[k])+far),max(0,int(py[k])-far),min(H,int(py[k])+far)
            if u>=e or c>=f: continue
            w=np.s_[c:f,u:e];d=np.hypot(X[w]-px[k],(Y[w]-py[k])/flat);A,B=a[w],b[w];near=d<A;sec=~near&(d<B);o[w]=np.where(near,i[w],np.where(sec,k,o[w]));b[w]=np.where(near,A,np.where(sec,d,B));i[w]=np.where(near,k,i[w]);a[w]=np.where(near,d,A)
        edge=(b*b-a*a)/(2*np.maximum(np.hypot(px[i]-px[o],(py[i]-py[o])/flat),1));up=(X-px[i])*.5+(Y-py[i])
        t=.5-((X-px[i])*.45+(Y-py[i])*.8)/size*.5+v[i]+lift+np.where((edge<2.3)&(up<-size*.16),.17,0)-np.where((edge<2.3)&(up>size*.16),.1,0);k=np.clip((t*len(R)).astype(int),0,len(R)-1);c=R[k];c[edge<.8]=R[0]*joint;s.a[m]=c[m];s.k=s.k|m
    def bricks(s,m,R,w=22,h=11,base=.45,var=.1,top=True):
        r=Y//h;ox=(r%2)*(w//2)+(r*7%5);c=(X+ox)//w;q=np.random.default_rng(int(s.q.integers(9999))).random((40,40));v=base+(q[r%40,c%40]-.5)*2*var;u=(X+ox)%w;y=Y%h
        t=np.where(y==0,v+.2,v);t=np.where(u==1,v+.1,t);t=np.where(y==h-2,v-.12,t);t+=((s.q.random((H,W))<.035)*-.16);k=np.clip((t*len(R)).astype(int),0,len(R)-1);C=R[k];C[(y==h-1)|(u==0)]=R[0]*.55;s.a[m]=C[m];s.k=s.k|m
    def crack(s,x,y,n,c,dx=1,dy=1):
        for _ in range(n):
            if 0<=int(x)<W and 0<=int(y)<H:s.a[int(y),int(x)]=hx(c) if isinstance(c,str) else c
            x+=dx*s.q.random()*1.3+s.q.uniform(-.7,.7);y+=dy*s.q.random()*1.3+s.q.uniform(-.5,.5)
    def light(s,amb,L,steps=6):
        """pools of light in a few hard steps. Lamps of one colour melt together before they are cut into steps, and the edges are uneven, so no rings show"""
        n=blur(np.random.default_rng(5).random((H,W)),9);n=(n-n.mean())/max(n.std(),1e-6)*.035;l=np.zeros((H,W,3))+np.array(amb,float)
        for c in dict.fromkeys(z[4] for z in L):
            G=[z for z in L if z[4]==c];top=max(z[5] for z in G);f=sum(np.clip(1-np.hypot((X-x)/rx,(Y-y)/ry)+n,0,1)*k for x,y,rx,ry,_,k in G);f=top*np.tanh(f/top*1.15)
            l+=(np.ceil(f/top*steps)/steps*top*(f>.02))[...,None]*hx(c)/255
        s.a=np.clip(s.a*l,0,255)
    def tube(s,x0,y0,x1,y1,r,R,waist=.72,lift=0):
        """a long bone: thin in the middle, thick at both ends, clean bands of light along it"""
        dx,dy=x1-x0,y1-y0;t=np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy),0,1);w=r*(waist+(1-waist)*np.abs(2*t-1)**3);u,v=(X-x0-t*dx)/w,(Y-y0-t*dy)/w;d=u*u+v*v;m=d<.985
        k=np.clip(((.62*np.sqrt(np.clip(1-d,0,1))-u*.55-v*.75+lift)*len(R)*.92).astype(int),0,len(R)-1);s.fill(grow(m)&~m,INK);s.a[m]=R[k][m];s.k=s.k|m
    def shadow(s,x,y,a=8,b=3,k=.5): m=ell(x,y,a,b);s.a[m]*=k
    def tint(s,m,c,k): s.a[m]=s.a[m]*(1-k)+hx(c)*k
    def flame(s,x,y,z=1,pal=SOUL,seed=0):
        """a tongue that bends as it burns, one side tongue, a thin dark edge"""
        def tongue(x,g,tall,ph):
            m=np.zeros((H,W),bool);h=17*z*g*tall
            for v in range(int(h)):
                u=v/h;w=6*z*g*np.sqrt(max(0,1-u))*(.72+.5*np.sin(np.pi*min(1,u*1.5)))*(1-.35*u);o=np.sin(u*4.4+ph)*u*3.4*z;a,b=round(x+o-w),round(x+o+w);m|=box(a,y-v,max(1,b-a),1)
            return m
        side=x+(4.4 if np.sin(seed)>0 else -4.4)*z;M=[tongue(x,g,1+.08*np.sin(seed*2),seed)|(tongue(side,g*.5,.95+.3*np.cos(seed),seed+2) if g>.6 else False) for g in(1,.68,.38)]
        s.fill(grow(M[0])&~M[0],'120818')
        for m,c in zip(M,pal[1:]):s.fill(m,c)
        for i in range(4):
            a=s.q.uniform(-6,6)*z;b=round(y-s.q.uniform(17,27)*z);s.r(round(x+a),b,1,2,pal[2] if i%2 else pal[1])
    def hand(s,x,y,a,size,pose='flat',R=BONE,flip=1,fat=5):
        """a wrist, five long fingers; a is where the fingers point, in degrees"""
        spread={'flat':(-52,-24,-4,16,38),'claw':(-60,-30,-6,18,44)}[pose];bend={'flat':3,'claw':24}[pose];le=(.62,.9,1,.94,.74)
        joints=[]
        for i,(g,l) in enumerate(zip(spread,le)):
            t=np.radians(a+flip*g);px,py=x+np.cos(t)*size*.2,y+np.sin(t)*size*.2;p=[(px,py)]
            for j,f in enumerate((.36,.27,.2,.13)):
                tt=t-np.radians(flip*bend*j*(1 if i else -.6));px+=np.cos(tt)*size*l*f;py+=np.sin(tt)*size*l*f*(1 if pose=='claw' else .92);p.append((px,py))
            joints.append(p)
        for p in joints:
            for j in range(4):
                (x0,y0),(x1,y1)=p[j],p[j+1];r=size*(.075-.011*j);m=cap(x0,y0,x1,y1,max(r*.72,.8));m|=ell(x0,y0,max(r*1.12,1),max(r*1.12,1))
                if j==3:m=cap(x0,y0,x1,y1,max(r*1.1,1.1),.4)
                s.solid(m,R,fat)
        s.solid(ell(x,y,size*.2,size*.17),R,fat)
    def image(s): return Image.fromarray(np.dstack([np.clip(s.a,0,255),np.where(s.k,255,0)]).astype(np.uint8),"RGBA")
def sheet(w,h,n,draw,cols=8,bg=None):
    """n pictures of w by h in rows of `cols`"""
    o=Image.new("RGBA",(w*min(n,cols),h*((n+cols-1)//cols)));was=(W,H)
    for i in range(n):
        size(w,h);p=Pic(bg,i+3);draw(p,i);o.paste(p.image(),(i%cols*w,i//cols*h))
    size(*was);return o
def shape(p):
    i=Image.new('1',(W,H));ImageDraw.Draw(i).polygon([(float(a),float(b)) for a,b in p],fill=1);return np.array(i)
