"""A painter that thinks in materials and light. Each pixel stores a material and a surface tone; colour is only chosen
at the very end, from that material's own ramp (violet in shadow, warm in light). A person is 36 px tall here."""
import numpy as np
from PIL import Image,ImageDraw
rgb=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
RAMPS=dict(
 wood ="150d1c 24152a 381f33 512d38 6e3f3c 8c5642 aa724c c8935c e2b878 f6dca4",
 dark ="120b19 1c1124 2a1930 3b233a 4f3040 654046 7e534c 9a6b55 b88862 d4a878",
 stone="17121f 252032 373048 4c445c 645b70 7e7484 9a9098 b8aeac d4cabc eee4d0",
 plast="1c1424 2e2036 45304a 60445a 7c5c68 98776f b5947c d0b28e e6cda6 f6e6c4",
 iron ="0e0c16 191825 262737 383b4d 4e5467 687184 8893a2 acb8c0 d0dadc f4faf6",
 gold ="22121e 40201f 663423 8c5024 b47428 d69a34 eebe4c fadc78 fff0a8 fffcdc",
 red  ="1c0a1a 340f22 52152a 741d2f 962a34 b83e3c d45c4a e8805e f4a87c fcd0a4",
 blue ="100e24 171a3c 1f2a58 284076 325a96 4078b0 5a9ac6 82bcd8 b0dae6 dcf2f2",
 green="0e141e 14242a 1c3834 284f3c 386844 4e834c 6c9e54 92b862 bcd07c e2e8a4",
 paper="33202c 543a3c 7a5a4e 9c7c62 b89a76 d0b68e e2cea8 f0e2c2 f8f0da fffcf0",
 bone ="24182a 42303c 645050 867064 a69078 c2ae8c d8c8a4 e8dcbe f4ecd6 fffaf0",
 plum ="140c20 221436 361e50 4e2c6c 6a3f86 88589e a478b2 c29cc8 dcc4dc f6ecf4",
 violet="140c20 221436 361e50 4e2c6c 6a3f86 88589e a478b2 c29cc8 dcc4dc f6ecf4",
 cob  ="1e1626 342838 4c3c4a 685460 847074 a08c84 b8a494 cebca4 e2d2b8 f4e8d0",
 leath="180e18 2c1820 442628 5e3830 7a4c38 966444 b28054 cc9e6a e2bc88 f2d8ac")
NAMES=[None]+list(RAMPS);TAB=np.zeros((len(NAMES),10,3))
for i,n in enumerate(NAMES[1:],1): TAB[i]=[rgb(c) for c in RAMPS[n].split()]
def noise(h,w,cy,cx,seed):
    """smooth value noise, cell size cy by cx"""
    r=np.random.default_rng(seed);gh,gw=int(h/cy)+3,int(w/cx)+3;G=r.random((gh,gw));y=np.arange(h)/cy;x=np.arange(w)/cx;yi,xi=y.astype(int),x.astype(int);fy,fx=y-yi,x-xi;fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx)
    a=G[yi][:,xi];b=G[yi][:,xi+1];c=G[yi+1][:,xi];d=G[yi+1][:,xi+1];fy=fy[:,None];return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy
class Paint:
    def __init__(s,w,h,seed=1):
        s.w,s.h=w,h;s.m=np.zeros((h,w),int);s.t=np.zeros((h,w));s.ao=np.ones((h,w));s.e=np.zeros((h,w,3));s.em=np.zeros((h,w),bool);s.Y,s.X=np.mgrid[0:h,0:w];s.q=np.random.default_rng(seed);s.n=seed*97
    def seed(s): s.n+=1;return s.n
    # ---- masks
    def box(s,x,y,w,h): return (s.X>=x)&(s.X<x+w)&(s.Y>=y)&(s.Y<y+h)
    def ell(s,cx,cy,rx,ry): return ((s.X-cx)/rx)**2+((s.Y-cy)/ry)**2<=1
    def poly(s,pts): im=Image.new("1",(s.w,s.h));ImageDraw.Draw(im).polygon([tuple(p) for p in pts],fill=1);return np.array(im)
    def line(s,pts,w=1): im=Image.new("1",(s.w,s.h));ImageDraw.Draw(im).line([tuple(p) for p in pts],fill=1,width=w,joint="curve");return np.array(im)
    # ---- laying down a surface
    def put(s,k,mat,tone):
        s.m[k]=NAMES.index(mat);s.t[k]=tone[k] if isinstance(tone,np.ndarray) else tone;s.em[k]=False
    def dot(s,x,y,rx,ry,mat,t):
        """a small ellipse, touching only its own few pixels"""
        a,b,c,d=max(0,int(x-rx)-1),min(s.w,int(x+rx)+2),max(0,int(y-ry)-1),min(s.h,int(y+ry)+2)
        if a>=b or c>=d: return
        q=((s.X[c:d,a:b]-x)/rx)**2+((s.Y[c:d,a:b]-y)/ry)**2<=1;s.m[c:d,a:b][q]=NAMES.index(mat);s.t[c:d,a:b][q]=t;s.em[c:d,a:b][q]=False
    def spot(s,x,y,w,h,mat,t):
        a,b,c,d=max(0,x),min(s.w,x+w),max(0,y),min(s.h,y+h)
        if a<b and c<d: s.m[c:d,a:b]=NAMES.index(mat);s.t[c:d,a:b]=t;s.em[c:d,a:b]=False
    def over(s,o,L=None):
        """lay another painting of the same size on top"""
        k=o.m>0;s.m[k]=o.m[k];s.t[k]=o.t[k];s.ao[k]=o.ao[k];s.e[k]=o.e[k];s.em[k]=o.em[k]
    def glow(s,k,c): s.em[k]=True;s.e[k]=rgb(c) if isinstance(c,str) else c;s.m[k]=1
    def add(s,k,d): s.t[k]+=d[k] if isinstance(d,np.ndarray) else d
    def shade(s,k,f): s.ao[k]*=f[k] if isinstance(f,np.ndarray) else f
    def r(s,x,y,w,h,mat,t=.5):
        if isinstance(t,np.ndarray): s.put(s.box(x,y,w,h),mat,t)
        else: s.spot(int(np.ceil(x)),int(np.ceil(y)),int(w),int(h),mat,t)
    def bevel(s,x,y,w,h,up=.16,dn=-.2):
        s.add(s.box(x,y,w,1),up);s.add(s.box(x,y,1,h),up*.6);s.add(s.box(x,y+h-1,w,1),dn);s.add(s.box(x+w-1,y,1,h),dn*.7)
    def planks(s,k,mat,bw=11,base=.5,vert=True,j=.07):
        """boards with grain, nail heads and a worn edge"""
        U,V=(s.X,s.Y) if vert else (s.Y,s.X);n=int(U.max())//bw+3;of=s.q.uniform(-j,j,n);ph=s.q.integers(0,bw);I=(U+ph)//bw;u=(U+ph)%bw
        g=noise(s.h,s.w,*((26,1.6) if vert else (1.6,26)),s.seed());g2=noise(s.h,s.w,*((9,3) if vert else (3,9)),s.seed())
        t=base+of[I]+(np.floor(g*4)/3-.5)*.16+(g2>.78)*-.08;t=np.where(u==0,base-.3,np.where(u==1,t+.1,np.where(u==bw-1,t-.08,t)));s.put(k,mat,t)
    def stones(s,k,mat='stone',bh=12,bw=22,base=.5,j=.08):
        """coursed blocks: chipped corners, lit top edge, dark joints"""
        t=np.full((s.h,s.w),base);y=int(s.Y[k].min());y1=int(s.Y[k].max());x0,x1=int(s.X[k].min()),int(s.X[k].max());pat=noise(s.h,s.w,5,7,s.seed())
        while y<=y1:
            h=bh+int(s.q.integers(-2,3));x=x0-int(s.q.integers(0,bw))
            while x<=x1:
                w=bw+int(s.q.integers(-7,9));a,b=max(x,0),min(x+w,s.w);c,d=max(y,0),min(y+h,s.h)
                if b>a and d>c:
                    v=base+s.q.uniform(-j,j);t[c:d,a:b]=v+(pat[c:d,a:b]>.68)*.06-(pat[c:d,a:b]<.3)*.07;t[c,a:b]=v+.13;t[c:d,a]=v+.06 if x>=0 else v
                    if d-1>c: t[d-1,a:b]=base-.3;t[max(c,d-2),a:b]=v-.1
                    t[c:d,b-1]=base-.28
                    for yy,xx in((c,a),(c,b-2),(d-2,a),(d-2,b-2)):
                        if c<=yy<d and a<=xx<b and s.q.random()<.6: t[yy,xx]=base-.24
                x+=w
            y+=h
        s.put(k,mat,t)
    def plaster(s,k,base=.5,mat='plast'):
        a=noise(s.h,s.w,22,34,s.seed());b=noise(s.h,s.w,5,9,s.seed());s.put(k,mat,base+(np.floor(a*4)/3-.5)*.12+(b>.74)*.05-(b<.2)*.06)
    def beam(s,x,y,w,h,mat='wood',base=.56,round_=True):
        k=s.box(x,y,w,h);v=h>w;g=noise(s.h,s.w,*((30,1.7) if v else (1.7,30)),s.seed());f=((s.X-x)/max(1,w-1) if v else (s.Y-y)/max(1,h-1));t=base+(np.floor(g*4)/3-.5)*.15+(.12-f*.34 if round_ else 0);s.put(k,mat,t);s.bevel(x,y,w,h,.12,-.2)
        for _ in range(max(w,h)//26):                                                     # knots and splits
            a,b=x+int(s.q.integers(2,max(3,w-3))),y+int(s.q.integers(2,max(3,h-3)));s.add(s.box(a,b,1 if v else 5,5 if v else 1)&k,-.18)
    def turned(s,x,y,w,h,mat,base=.5,k=None):
        """anything round standing upright: a lit side, a core, a shaded side with bounced light"""
        f=(s.X-x)/max(1,w-1);t=base+np.select([f<.12,f<.36,f<.62,f<.86],[.04,.2,.02,-.16],-.08);s.put(s.box(x,y,w,h) if k is None else k,mat,t)
    def cloth(s,x,y,w,h,mat,trim='gold',tail=True,emblem=None,base=.5):
        """a hanging banner with folds"""
        f=np.sin((s.X-x)/w*np.pi*3.1+.5+(s.Y-y)*.012)*.13+(s.X-x<2)*.1-(s.X-x>w-4)*.12;d=(w//2-abs(s.X-x-(w-1)/2)) if tail else 0*s.X;k=s.box(x,y,w,h+w)&(s.Y<y+h+(w//2-d if tail else 0)*0+(np.minimum(w//2,(abs(s.X-x-(w-1)/2)))*.8 if tail else 0))
        s.put(k,mat,base+f);e=k&~(np.roll(k,-2,0)&np.roll(k,2,1)&np.roll(k,-2,1));s.put(e,trim,.58+f);s.r(x-3,y-3,w+6,3,'gold',.55);s.bevel(x-3,y-3,w+6,3);s.shade(s.box(x,y,w,3),.75)
        if emblem: emblem(s,x+w//2,y+h//2)
    # ---- finishing
    def light(s,amb,lamps,shafts=None):
        """lamps: (x,y,rx,ry,strength,warmth)"""
        L=np.full((s.h,s.w),float(amb));H=np.zeros((s.h,s.w))
        for x,y,rx,ry,k,wm in lamps:
            d=np.sqrt(((s.X-x)/rx)**2+((s.Y-y)/ry)**2);v=np.clip(1-d,0,1)**1.5*k;L+=v;H+=v*wm
        if shafts is not None: L+=shafts;H+=shafts*.7
        return L,H
    def bake(s,L,H,cap=1.25,cool=(.80,.86,1.10),warm=(1.14,1.0,.84),alpha=False,outline=False):
        L=np.minimum(cap,L*s.ao);v=.10+L*.52+(s.t-.5)*(.28+.75*np.minimum(1,L));i=np.clip(np.floor(v*10),0,9).astype(int);c=TAB[s.m,i]
        b=np.clip(np.floor((H*1.15)*5)/5,0,1)[...,None];c=c*(np.array(cool)*(1-b)+np.array(warm)*b);c=np.where(s.em[...,None],s.e,c);a=np.where(s.m>0,255,0)
        if outline:
            k=s.m>0;o=np.zeros_like(k);o[1:]|=k[:-1];o[:-1]|=k[1:];o[:,1:]|=k[:,:-1];o[:,:-1]|=k[:,1:]
            o&=~k;c[o]=(24,16,30);a[o]=255
        return Image.fromarray(np.dstack([np.clip(c,0,255),a]).astype(np.uint8),"RGBA")
