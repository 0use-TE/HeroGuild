"""Drawing tools for the fighters: every pixel is one screen pixel at 640x360. A Rig is one frame; parts carry their own dark edge, limbs bend by two-bone joints.
Coordinates: x right, y down, (0,0) = between the feet on the ground."""
import math
import numpy as np
from PIL import Image,ImageDraw
from kids import RAMP,c
import folk                                                                                 # adds the metal and cloth ramps
RAMP.update(crimson=('4e1430','982440','d84850','ff947c'),rose=('6a3458','b06a88','e8b0b4','fff0e4'),slate=('222a48','3c4c74','6480a4','a4c4d8'),forest=('1c3034','2e5444','4c8450','98bc60'),mail=('2c2e40','4e5268','848ca0','c4ccd4'),bone=('6a5458','a89080','e0d0ac','fffbe8'),
 goblin=('24403c','3e7444','74ac44','bcdc60'),moss=('2a3a2c','4a5c34','7c8440','b4b860'),rust=('4c2028','843c30','bc6438','ec9c58'),iron=('26283a','4a4e62','7c8496','bcc8d0'),night=('1c1428','382848','5c4474','9070a4'),royal=('481444','842464','c0408c','f088b8'),jelly=('1c5450','2e8c54','74c43c','d0f05c'),fur=('2c2030','503850','7c5870','b08c9c'),pale=('6c6484','a49cb4','dcd4e0','ffffff'))
INK=(26,16,32,255);DARK=c('1c1022')
def ik(a,b,l1,l2,bend):
    """the joint between a and b; bend +1 / -1 picks the side"""
    dx,dy=b[0]-a[0],b[1]-a[1];d=max(.01,min(math.hypot(dx,dy),l1+l2-.01));u=(dx/max(.01,math.hypot(dx,dy)),dy/max(.01,math.hypot(dx,dy)));k=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-k*k))
    return (a[0]+u[0]*k-u[1]*h*bend,a[1]+u[1]*k+u[0]*h*bend),(a[0]+u[0]*d,a[1]+u[1]*d)
def polar(p,deg,r): return (p[0]+math.cos(math.radians(deg))*r,p[1]-math.sin(math.radians(deg))*r)
class Rig:
    def __init__(s,w=200,h=200,cx=100,cy=112):
        s.w,s.h,s.cx,s.cy=w,h,cx,cy;s.a=np.zeros((h,w,4));y,x=np.mgrid[0:h,0:w];s.X=x+.5-cx;s.Y=y+.5-cy
    # ---- shapes give masks
    def seg(s,p,q,w0,w1=None):
        w1=w0 if w1 is None else w1;dx,dy=q[0]-p[0],q[1]-p[1];n=dx*dx+dy*dy or 1e-6;t=np.clip(((s.X-p[0])*dx+(s.Y-p[1])*dy)/n,0,1);nx,ny=s.X-p[0]-t*dx,s.Y-p[1]-t*dy;r=(w0+(w1-w0)*t)/2;return np.hypot(nx,ny)<=r,nx/r,ny/r
    def ell(s,x,y,rx,ry,rot=0):
        a=math.radians(rot);u=(s.X-x)*math.cos(a)-(s.Y-y)*math.sin(a);v=(s.X-x)*math.sin(a)+(s.Y-y)*math.cos(a);return (u/rx)**2+(v/ry)**2<=1
    def poly(s,pts):
        im=Image.new("1",(s.w,s.h));ImageDraw.Draw(im).polygon([(round(x+s.cx-.5),round(y+s.cy-.5)) for x,y in pts],fill=1,outline=1);return np.array(im)
    # ---- paint
    def ring(s,m):
        e=np.zeros_like(m);e[1:]|=m[:-1];e[:-1]|=m[1:];e[:,1:]|=m[:,:-1];e[:,:-1]|=m[:,1:];return e&~m
    def part(s,m,mat,tone=2.,edge=True):
        t=np.clip(np.round(tone),0,3).astype(int) if isinstance(tone,np.ndarray) else np.full(m.shape,int(round(tone)));R=np.array([c(x) for x in RAMP[mat]])
        if edge: e=s.ring(m)&(s.a[...,3]>0);s.a[e,:3]=R[0]*.55+DARK*.45
        s.a[m,:3]=R[t][m];s.a[m,3]=255;return m
    def ball(s,x,y,rx,ry,mat,base=1.8,mask=None,edge=True): m=s.ell(x,y,rx,ry) if mask is None else mask;return s.part(m,mat,base-(s.X-x)/rx*.75-(s.Y-y)/ry*.95,edge)
    def limb(s,pts,w,mat,base=2.,edge=True):
        """a chain of rounded pieces lit from the upper left; w = one width or one per joint"""
        W=w if isinstance(w,(tuple,list)) else [w]*len(pts);M=np.zeros((s.h,s.w),bool);T=np.zeros((s.h,s.w))
        for i in range(len(pts)-1): m,nx,ny=s.seg(pts[i],pts[i+1],W[i],W[i+1]);t=base-nx*.75-ny*.55;T=np.where(m&(~M|(t>T)),t,T);M|=m
        return s.part(M,mat,T,edge)
    def line(s,p,q,col,w=1):
        n=int(max(abs(p[0]-q[0]),abs(p[1]-q[1]))*2)+1;K=c(col) if isinstance(col,str) else np.array(col,float)
        for i in range(n+1):
            x,y=p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n
            for a in range(w): s.dot(x,y+a,K)
    def dot(s,x,y,col):
        i,j=int(math.floor(x+s.cx)),int(math.floor(y+s.cy))
        if 0<=i<s.w and 0<=j<s.h: s.a[j,i,:3]=c(col) if isinstance(col,str) else col;s.a[j,i,3]=255
    def art(s,rows,x,y,key,tilt=0,edge=True):
        """a hand-set picture, one letter per pixel; tilt slides the upper rows forward"""
        m=np.zeros((s.h,s.w),bool);C=np.zeros((s.h,s.w,3));H=len(rows)
        for j,r in enumerate(rows):
            for i,ch in enumerate(r):
                if ch not in '. ':
                    X,Y=int(math.floor(x+s.cx+.5))+i+int(math.floor((H-j)*tilt+.5)),int(math.floor(y+s.cy+.5))+j
                    if 0<=X<s.w and 0<=Y<s.h: m[Y,X]=True;C[Y,X]=c(key[ch])
        if edge: e=s.ring(m)&(s.a[...,3]>0);s.a[e,:3]=c('2c1826')
        s.a[m,:3]=C[m];s.a[m,3]=255;return m
    def blade(s,p,deg,n,w=3.4,mat='steel',grip=5,guard=4,gold='gold',curve=0):
        """a sword held at p: two facets, a pointed tip, guard, wrapped grip and pommel"""
        a=math.radians(deg);u=(s.X-p[0])*math.cos(a)-(s.Y-p[1])*math.sin(a);v=(s.X-p[0])*math.sin(a)+(s.Y-p[1])*math.cos(a);v=v+curve*(u/n)**2
        s.part((u>-grip)&(u<2.2)&(np.abs(v)<=1.05),'leather',np.where((np.floor(u)%2)==0,2,3.));s.part((np.hypot(u+grip,v)<=1.5),gold,2)
        h=np.minimum(w/2,np.maximum(0,(n+2-u))*.42);m=(u>=2)&(u<=n+2)&(np.abs(v)<=h);up=math.cos(a)>0;L=(v<0) if up else (v>0);s.part(m,mat,np.where(np.abs(v)<.55,2,np.where(L,3,1.6))+(u>n*.72)*.4)
        s.part((u>=1.2)&(u<=2.9)&(np.abs(v)<=guard),gold,np.where(L,3,2));return m
    def done(s,ink=True):
        if ink: m=s.a[...,3]>0;s.a[s.ring(m)]=INK
        return s
    def image(s): return Image.fromarray(s.a.astype(np.uint8))
    # ---- light and speed: these go on after the outline (under=True: only where nothing is drawn yet)
    def glow(s,m,col,under=False): m=m&(s.a[...,3]==0) if under else m;s.a[m,:3]=c(col);s.a[m,3]=255
    def arc(s,x,y,rx,ry,a0,a1,w,pal=('ffffff','bfe6fa','74b4ea'),rot=0,under=False,wear=0.,head=5.):
        """the path of a blade from angle a0 to a1 (degrees, counter-clockwise positive): thin tail, fat bright head"""
        r=math.radians(rot);U=(s.X-x)*math.cos(r)-(s.Y-y)*math.sin(r);V=(s.X-x)*math.sin(r)+(s.Y-y)*math.cos(r);X,Y=U/rx,-V/ry;q=np.hypot(X,Y);an=np.degrees(np.arctan2(Y,X));sg=1 if a1>a0 else -1;t=((an-a0)*sg%360)/abs(a1-a0);R=(rx+ry)/2
        k=w*np.clip(t,0,1)**.85*np.minimum(1,(1-t)*head);d=(1-q)*R;m=(t>=0)&(t<=1)&(d>=0)&(d<=k)
        if wear: band=np.floor(d*.9+3*np.sin(t*9))%3;m&=(t>wear)|(band==0);m&=~((d>k*(1-wear))&(band!=1))
        f=d/np.maximum(k,.01);col=np.where((f<.55)&(t>.25),0,np.where(f<.8,1,2));col=np.where(t<.16,2,np.where((t<.3)&(col==0),1,col))
        for i,p in enumerate(pal): s.glow(m&(col==i),p,under)
    def ray(s,x,y,deg,n,w,pal=('ffffff','bfe6fa'),under=False,back=0.):
        a=math.radians(deg);u=(s.X-x)*math.cos(a)-(s.Y-y)*math.sin(a);v=np.abs((s.X-x)*math.sin(a)+(s.Y-y)*math.cos(a));b=back or .01;h=np.where(u>=0,w/2*(1-u/n),w/2*(1+u/b));m=(u<=n)&(u>=-b)&(v<=np.maximum(h,.51*(h>0)));s.glow(m,pal[1],under);s.glow(m&(v<=h*.62),pal[0],under)
    def star(s,x,y,r,pal=('ffffff','bfe6fa'),diag=.4):
        for d in(0,90,180,270): s.ray(x,y,d,r,max(1.6,r*.28),pal)
        if diag:
            for d in(45,135,225,315): s.ray(x,y,d,r*diag,1.6,pal)
        if r>5: s.glow(s.ell(x,y,r*.17+.6,r*.17+.6),pal[0])
    def motes(s,x,y,r0,r1,n,seed,cols=('ffffff','bfe6fa','74b4ea'),under=False):
        g=np.random.RandomState(seed)
        for i in range(n):
            a,r=g.rand()*6.283,r0+(r1-r0)*g.rand();z=1+(g.rand()<.35);k=c(cols[g.randint(len(cols))])
            for j in range(z): 
                if not under or s.free(x+math.cos(a)*r+j,y+math.sin(a)*r): s.dot(x+math.cos(a)*r+j,y+math.sin(a)*r,k)
    def free(s,x,y): i,j=int(x+s.cx),int(y+s.cy);return 0<=i<s.w and 0<=j<s.h and s.a[j,i,3]==0
    def wind(s,x,y0,y1,n,seed,cols=('ffffff','bfe6fa','74b4ea')):
        """speed lines ending at x"""
        g=np.random.RandomState(seed)
        for i in range(7):
            y=y0+(y1-y0)*(i+.3*g.rand())/6.5;e=x-g.randint(0,9);l=int(n*(.45+.55*g.rand()))
            for j in range(l):
                X=e-j
                if s.free(X,y): s.dot(X,y,cols[0 if j<l*.3 else 1 if j<l*.65 else 2])
    def dust(s,x,d,z=1.):
        """a kicked-up cloud, d = which way it drifts"""
        for a,b,r in((0,-2,3),(4,-3.4,2.4),(8,-1.6,1.8),(-3,-1.4,1.8)): m=s.ell(x+a*d*z,b*z,r*z,r*z)&(s.Y<0)&(s.a[...,3]==0);s.glow(m,'c8bcb8');s.glow(m&s.ell(x+a*d*z-.6,b*z-.8,r*z*.8,r*z*.8),'f4ece0')
    def ghost(s,src,dx,dy,col,step=2):
        """a tinted after-image behind what is already there"""
        m=np.roll(np.roll(src,dx,1),dy,0);k=((s.X+s.Y).astype(int)%step==0)&m&(s.a[...,3]==0);s.a[k,:3]=c(col);s.a[k,3]=255
def strip(F):
    o=Image.new("RGBA",(sum(f.width for f in F),F[0].height));x=0
    for f in F: o.paste(f,(x,0));x+=f.width
    return o
