"""The opening's six places, painted by the rules of the character pack: one pixel here is one pixel of a character, black line round
every thing you could touch, a handful of hard-edged tones per material, no grain, no dithering. What is far away has no black line, so people stand out.
Each set says where its unit 0 is; units are the numbers used in film/scenes.js."""
import io,re,json,base64,math
import numpy as np
from PIL import Image,ImageDraw
from paint import noise
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
RAMP={k:np.array([hx(c) for c in v.split()],float) for k,v in dict(                                                     # dark to light, tones taken from the pack
 steel="1b1f2c 2a3648 3d5264 56707f 748a98 97aab5 bccbd3 e8f1f4",stone="211d28 35323e 4b4854 645f6b 807a83 9f979a c0b8b5 e2dcd4",
 wood ="24140f 3c211a 562f25 734234 90593f ae7850 cb9a6a e6c394",dark ="170e10 271718 3a2220 4e2f28 644033 7c5441 956b52 b08668",
 green="141e1c 22332c 2f4a37 3f6540 5a8244 7d9f4b a6c05c d2dd8c",pine ="0e1a20 162a2c 20403c 2e5848 44744e 66904e 8cae5c b8cc7c",
 red  ="210c10 3e1418 611d20 86292a a93d38 c65c4c dc8a6c f0bc98",blue ="141428 22244a 303870 414f96 5a70b4 7c98cc a6c2e0 d8e8f2",
 gold ="2e1a0c 553010 7f4c18 ac7628 d09c3c e6bf5c f4dc8c fdf3c8",plast="3a2c30 5c4844 80665a a28671 c0a689 d8c4a4 eadcc0 f8f0dc",
 cob  ="2a2428 423a3e 5c5254 786c6a 968a84 b2a69c ccc2b4 e6dece",violet="140e20 241a38 382a54 503c74 6c5492 8c74ac b09cc8 d8cce4",
 earth="1c1014 301a1c 472724 603830 7c4e3c 9a6a4c b88a62 d6b088").items()}
MAT=list(RAMP);TAB=np.stack([RAMP[k] for k in MAT])
BACK=.8
def recede(c,solid,ink=None,k=1.):
    """push a picture behind the people: its line becomes a darker shade of what it borders instead of black, colours calm down, tones move closer together"""
    c=np.array(c,float)
    if ink is not None:
        know=solid&~ink
        for _ in range(4):
            todo=solid&~know
            if not todo.any(): break
            S=np.zeros_like(c);N=np.zeros(know.shape)
            for ax,d in((0,1),(0,-1),(1,1),(1,-1)):
                n=np.roll(know,d,ax);v=np.roll(c,d,ax)
                if ax: n[:,0 if d>0 else -1]=False
                else: n[0 if d>0 else -1]=False
                S+=v*n[...,None];N+=n
            go=todo&(N>0);c[go]=S[go]/N[go][:,None]*(.74 if _==0 else 1);know=know|go
    y=(c*(.3,.59,.11)).sum(2,keepdims=True);m=y[solid].mean() if solid.any() else 0
    c=y+(c-y)*(1-.26*k);return c+(m-y)*.24*k
class Flat:
    def __init__(s,w,h,seed=1): s.w,s.h=w,h;s.m=np.full((h,w),-1);s.t=np.zeros((h,w));s.e=np.zeros((h,w,3));s.ink=np.zeros((h,w),bool);s.sh=np.zeros((h,w));s.Y,s.X=np.mgrid[0:h,0:w];s.q=np.random.default_rng(seed)
    def box(s,x,y,w,h): return (s.X>=x)&(s.X<x+w)&(s.Y>=y)&(s.Y<y+h)
    def ell(s,cx,cy,rx,ry): return ((s.X-cx)/rx)**2+((s.Y-cy)/ry)**2<=1
    def poly(s,p): im=Image.new("1",(s.w,s.h));ImageDraw.Draw(im).polygon([tuple(a) for a in p],fill=1);return np.array(im)
    def line(s,p,w=1): im=Image.new("1",(s.w,s.h));ImageDraw.Draw(im).line([tuple(a) for a in p],fill=1,width=w);return np.array(im)
    def arch(s,cx,hw,top,bot): return s.ell(cx,top+hw,hw+.4,hw+.4)&(s.Y<=top+hw)|s.box(cx-hw,top+hw,2*hw+1,bot-top-hw)
    def put(s,k,mat,t,line=False):
        """tone 0..7; line draws the black edge just outside"""
        if line: s.edge(k)
        s.m[k]=MAT.index(mat);s.t[k]=t[k] if isinstance(t,np.ndarray) else t;s.ink[k]=False;s.sh[k]=0
    def edge(s,k):
        o=np.zeros_like(k);o[1:]|=k[:-1];o[:-1]|=k[1:];o[:,1:]|=k[:,:-1];o[:,:-1]|=k[:,1:];o&=~k;s.m[o]=0;s.t[o]=0;s.ink[o]=True;s.sh[o]=0
    def glow(s,k,c,line=False):
        if line: s.edge(k)
        s.m[k]=99;s.e[k]=c[k] if isinstance(c,np.ndarray) else hx(c);s.ink[k]=False
    def add(s,k,d): s.t[k]+=d
    def r(s,x,y,w,h,mat,t,line=False): s.put(s.box(x,y,w,h),mat,t,line)
    # ---- things built from planes
    def slab(s,x,y,w,h,mat,t,line=True): s.r(x,y,w,h,mat,t,line);s.add(s.box(x,y,w,1),1.3);s.add(s.box(x,y+h-1,w,1),-1)
    def post(s,x,y,w,h,mat,t,line=True):
        s.r(x,y,w,h,mat,t,line)
        if w>2: s.add(s.box(x,y,max(1,w//4),h),1.2);s.add(s.box(x+w-max(1,w//3),y,max(1,w//3),h),-1)
    def planks(s,k,mat,t,bw=6,vert=True,j=.35):
        U=s.X if vert else s.Y;I=U//bw;of=s.q.uniform(-j,j,400);s.put(k,mat,t+np.round(of[I]*2)/2-(U%bw==0)*1.4+(U%bw==1)*.5)
        for _ in range(int(k.sum())//150):
            ys,xs=np.nonzero(k);i=s.q.integers(len(ys));s.add((s.line([(xs[i],ys[i]),(xs[i],ys[i]+4) if vert else (xs[i]+5,ys[i])]))&k,-.7)
    def bricks(s,k,mat,t,bh=7,bw=13,j=.5):
        ys,xs=np.nonzero(k);y=ys.min();x0,x1=xs.min(),xs.max();T=np.full((s.h,s.w),float(t));n=0
        while y<=ys.max():
            x=x0-int(s.q.integers(0,bw))
            while x<=x1:
                w=bw+int(s.q.integers(-3,4));a,b,c,d=max(x,0),min(x+w,s.w),max(y,0),min(y+bh,s.h)
                if b>a and d>c: T[c:d,a:b]=t+np.round(s.q.uniform(-j,j)*2)/2;T[c,a:b]+=.9;T[d-1,a:b]=t-1.6;T[c:d,b-1]=t-1.6
                x+=w
            y+=bh
        s.put(k,mat,T)
    def tiles(s,k,mat,t,rh=4,tw=6):
        R=s.Y//rh;u=(s.X+(R%2)*(tw//2))%tw;I=(s.X+(R%2)*(tw//2))//tw;h=((I*7919+R*104729)%7);s.put(k,mat,t+(h==0)*.8-(h==3)*.7+(s.Y%rh==0)*.7-(s.Y%rh==rh-1)*1.2-(u==0)*.9)
    def cloth(s,x,y,w,h,mat,t=4,mark=None):
        c=x+w//2;k=s.box(x,y,w,h)&(s.Y<y+h-4+abs(s.X-c)*.7);s.put(k,mat,t+np.where((s.X-x)%5<1,-.9,0)+(s.X-x==1)*.8,True);s.add(k&(s.Y>=y+h-6+abs(s.X-c)*.7),0);s.slab(x-2,y-2,w+4,2,'gold',4)
        if mark: mark(c,y+h//2-3)
    def shield(s,cx,cy,r=4,mat='blue'):
        k=s.box(cx-r,cy-r,2*r+1,r)|(s.ell(cx,cy,r+.4,r*1.5)&(s.Y>=cy));s.put(k,'gold',5,True);i=s.box(cx-r+1,cy-r+1,2*r-1,r)|(s.ell(cx,cy,r-.6,r*1.5-1)&(s.Y>=cy));s.put(i,mat,4-(s.X>cx)*.8);s.put(i&((s.X==cx)|(s.Y==cy-1)),'steel',7)
    def window(s,x,y,w,h,on=True,arch=False,frame='wood',box=False,shut=None):
        if shut: [s.put(s.box(a,y,4,h),shut,3.6-(s.Y%3==0)*1.1,True) for a in(x-5,x+w+1)]
        k=s.arch(x+w//2,w//2,y,y+h) if arch else s.box(x,y,w,h);s.put(k,frame,3,True);i=k&~(s.X==x)&~(s.X==x+w-(0 if arch and w%2==0 else 1))&~(s.Y==y)&~(s.Y==y+h-1)
        if on: s.glow(i,'f0c060');s.glow(i&(s.Y<y+h*.55),'f8dc88');s.glow(i&(s.X<x+w*.45)&(s.Y<y+h*.5),'fdf3c8')
        else: s.put(i,'blue',4-(s.Y-y)/h*1.6);s.put(i&(abs((s.X-x)+(s.Y-y)-w*.7)<1.2),'blue',6.4)
        s.put(i&((s.X==x+w//2)|(s.Y==y+h//2)),frame,2.2)
        if box:
            s.slab(x-2,y+h+1,w+4,3,'wood',3)
            for a in range(x-2,x+w+2): s.put(s.box(a,y+h-1+(a%3==0),1,2),'green' if a%2 else s.q.choice(['red','gold','green','plast']),5)
    def bush(s,cx,cy,rx,ry,mat='green',t=3.2,line=True):
        P=[(cx+s.q.uniform(-.8,.8)*rx,cy+s.q.uniform(-.5,.4)*ry,s.q.uniform(.32,.5)*min(rx,ry*1.4)) for _ in range(int(6+rx*.5))]+[(cx,cy,ry*.8)];k=np.zeros((s.h,s.w),bool)
        for x,y,r in P: k|=s.ell(x,y,r*1.15,r)
        s.put(k,mat,t-.9,line)
        for x,y,r in P: s.put(k&s.ell(x-r*.15,y-r*.2,r*.95,r*.78),mat,t)
        for x,y,r in P: s.put(k&s.ell(x-r*.35,y-r*.45,r*.55,r*.42),mat,t+1.1)
        for x,y,r in P[::2]: s.put(k&s.ell(x-r*.5,y-r*.62,r*.24,r*.18),mat,t+2)
    def tree(s,x,y,h,mat='green',t=3.2): s.put(s.poly([(x-3,y),(x-2,y-h*.5),(x+2,y-h*.5),(x+4,y)]),'dark',3.4+(s.X<x)*1.,True);s.bush(x,y-h*.66,h*.40,h*.30,mat,t)
    def fir(s,x,y,h,mat='pine',t=2.6,line=False):
        k=np.zeros((s.h,s.w),bool);n=max(3,h//9)
        for i in range(n): a=y-h+h*i/n;b=a+h/n*1.55;w=h*.09+h*.17*(i+1)/n;k|=s.poly([(x,a),(x-w,min(b,y)),(x+w,min(b,y))])
        s.put(k,mat,t+np.where(s.X<x-1,.9,np.where(s.X>x+1,-.8,0)),line)
        for i in range(1,n): a=y-h+h*i/n;s.add(k&(s.Y>=a)&(s.Y<a+2),-.8)
    def lamp(s,x,y,L,r=30,k=1.): s.r(x-1,y-3,3,1,'steel',2,True);s.glow(s.box(x-1,y-2,3,4),'f4b850',True);s.glow(s.box(x,y-1,1,2),'fdf3c8');L.append((x,y,r,k,1))
    # ---- light falls in steps, like the shading inside a sprite
    def bake(s,L=(),amb=0.,night=(1,1,1),warm=(1.16,1.0,.80),steps=3,shafts=None,back=0):
        g=np.full((s.h,s.w),float(amb));wob=(noise(s.h,s.w,5,11,77)-.5)*.16;W=np.zeros((s.h,s.w))
        for x,y,r,k,w in L: v=np.ceil(np.clip(1-np.hypot(s.X-x,(s.Y-y)*1.5)/r+wob,0,1)*steps*1.5)/(steps*1.5)*k;g+=v*1.7;W=np.maximum(W,v*w)
        if shafts is not None: g+=shafts*1.5;W=np.maximum(W,shafts*.8)
        i=np.clip(np.floor(s.t+g+s.sh+.5),0,7).astype(int);em=s.m==99;m=np.where((s.m<0)|em,0,s.m);W=np.clip(W,0,1)[...,None];c=TAB[m,i]*(np.array(night)*(1-W)+np.array(warm)*W)
        c[em]=s.e[em];c[s.ink]=0
        if back: c=recede(np.clip(c,0,255),s.m>=0,s.ink,back)
        return Image.fromarray(np.dstack([np.clip(c,0,255),np.where(s.m<0,0,255)]).astype(np.uint8),"RGBA")
# ---------------------------------------------------------------- skies and distances: plain shapes, no line
def bands(w,h,cols,y1,sun=None,seed=3,wob=5):
    """a sky in clean steps, bowed round the sun"""
    Y,X=np.mgrid[0:h,0:w].astype(float);P=np.array([hx(c) for c in cols.split()],float);v=Y/y1
    if sun: x,y,k,R=sun;v=v*(1-k*.5)+np.clip(1-np.hypot((X-x)*.8,Y-y)/R,0,1)*k
    v+=(noise(h,w,14,60,seed)-.5)*wob/100;return P[np.clip((v*len(P)).astype(int),0,len(P)-1)]
def cloud(c,x,y,w,cols,seed,under=False):
    """a heap of round puffs with a flat foot; three tones"""
    h_,w_=c.shape[:2];Y,X=np.mgrid[0:h_,0:w_];q=np.random.default_rng(seed);n=max(4,int(w/7));P=[]
    for i in range(n): u=(i+.5)/n*2-1;r=w*.13*(1.15-u*u)*q.uniform(.7,1.15)+1.5;P.append((x+u*w*.45,y-r*.35,r))
    a=np.zeros((h_,w_),bool)
    for px,py,r in P: a|=np.hypot((X-px)*.86,Y-py)<r
    a&=Y<=y;c[a]=hx(cols[0]);s=1 if under else -1
    for i,(o,f) in enumerate(((.18,.86),(.42,.55))):
        b=np.zeros((h_,w_),bool)
        for px,py,r in P: b|=np.hypot((X-px+r*.15)*.86,Y-py-s*r*o)<r*f
        c[a&b]=hx(cols[1+i])
def peaks(c,base,h,step,cols,seed,snow=None,a=None):
    """mountains as facets: a lit side, a dark side, and a few hard creases"""
    H,W=c.shape[:2];q=np.random.default_rng(seed);Y,X=np.mgrid[0:H,0:W];L=[];x=-step
    while x<W+step: L.append((x,q.uniform(.45,1)*h));x+=step*q.uniform(.55,1.05)
    for px,ph in sorted(L,key=lambda p:-p[1]):
        top=base-ph;sl=q.uniform(.85,1.2);d=Y-top;wd=np.floor(d*sl+1.6*np.sin(Y*.9+px)+1.2*np.sin(Y*.37+px*3));k=(abs(X-px)<wd)&(d>=0)&(Y<=base+60);mid=px+3*np.sin(Y*.35+px)+d*.12
        c[k]=hx(cols[0]);l=k&(X<mid);c[l]=hx(cols[1]);cr=k&(X<mid-d*.42+3*np.sin(Y*.4+px*2));c[cr]=hx(cols[2]);r=k&(X>mid+d*.5+3*np.sin(Y*.33));c[r]=hx(cols[3])
        if a is not None: a[k]=True
        if snow: z=k&(d<ph*.30+3*np.sin(X*.9+px));c[z&(X<mid)]=hx(snow[0]);c[z&(X>=mid)]=hx(snow[1])
def out(c,a=None): return Image.fromarray(np.dstack([np.clip(c,0,255),np.full(c.shape[:2],255) if a is None else np.where(a,255,0)]).astype(np.uint8),"RGBA")
def paste(im,o,x=0,y=0): im.alpha_composite(o,(x,y));return im
def firs(p,xs,y,hs,**k):
    for x in xs: p.fir(int(x),int(y+p.q.integers(-2,4)),int(p.q.integers(*hs)),**k)
# ================================================================ 1  the war. 344x180, unit 0 = (52,24); the ground starts at 130
def war():
    w,h=344,180;c=bands(w,h,"1a0f22 2a1530 431b38 63223a 87303a ad4638 cf6a3c e8954c f4bf6c",150,(222,112,.75,170));Y,X=np.mgrid[0:h,0:w];k=np.hypot(X-222,Y-104)<20;c[k]=hx("f9dc94");k=np.hypot(X-220,Y-102)<15;c[k]=hx("fdf0c0")
    for x,y,W,s in((50,26,96,1),(150,14,80,2),(262,30,110,3),(330,60,70,4),(12,62,70,5),(120,54,64,6),(196,40,46,7)): cloud(c,x,y,W,("2c1630","5a2038","a03c38"),s,True)
    for x,y,W,s in((90,82,54,8),(300,88,60,9),(168,78,36,10)): cloud(c,x,y,W,("5c2038","963438","d8703c"),s,True)
    peaks(c,130,66,34,("5e2338","7c2e3c","94403e","4a1c34"),4);peaks(c,132,34,24,("3c1832","521f38","66283a","2e132c"),5)
    im=out(c);p=Flat(w,h,3);q=p.q
    for x,W,H,b in((18,15,50,1),(36,24,24,0),(286,16,46,1),(303,26,28,0),(330,13,56,1)):                                    # burning keeps, black against the sky
        k=p.box(x,130-H,W,H);k&=~((p.Y<130-H+4)&((p.X-x)%5>2));k&=~(p.poly([(x+W*.5,130-H-1),(x+W,130-H-1),(x+W,130-H+12),(x+W*.7,130-H+6)]) if b else p.box(0,0,0,0));p.put(k,'violet',.6);p.add(k&(p.X==x),.9)
        for yy in range(130-H+9,124,9): p.glow(p.box(x+W//2-1,yy,2,4),'f0a040');p.glow(p.box(x+W//2-1,yy+3,2,1),'c8502c')
    host=p.Y>=127-noise(3,w,9,34,8)[0]*5;p.put(host&(p.Y<134),'violet',.4)                                                   # the demon host: spears and torn flags
    for x in range(1,w,7):
        t=int(125-noise(3,w,9,34,8)[0][x]*5);H=int(q.integers(5,12));p.put(p.box(x,t-H,1,H+4),'violet',.4);p.put(p.box(x-1,t-2,3,4),'violet',.4)
        if q.random()<.5: p.glow(p.box(x,t-H-1,1,2),'d8703c')
        if q.random()<.13: p.put(p.box(x,t-19,1,20),'violet',.4);p.put(p.poly([(x+1,t-19),(x+9,t-17),(x+6,t-14),(x+9,t-11),(x+1,t-12)]),'red',2.6)
        if q.random()<.22: p.glow(p.box(x,t-1,1,1),'f05038')
    G=p.Y>=130+np.round(noise(3,w,9,30,9)[0]*2);z=(p.Y-130)/50.;p.put(G,'earth',2.6)
    for i in range(70):                                                                                                       # trampled ground: flat patches, bigger near us
        yy=130+50*q.random()**.75;s=.5+(yy-130)/32;x=q.uniform(-10,w+10);d=q.choice([-.9,-.7,.8]);k=p.ell(x,yy,q.uniform(8,20)*s,q.uniform(1.4,3)*s)&G;p.t[k]=2.6+d
    for _ in range(34): yy=134+44*q.random();r=1+(yy-130)/26;x=q.uniform(0,w);k=p.ell(x,yy,r*1.2,r*.8);p.put(k,'stone',2.6,r>1.9);p.add(k&(p.Y<yy-r*.2),1.4)
    L=[(222,128,150,.55,.7)]
    for x,yy in((20,150),(96,166),(150,142),(210,172),(262,152),(300,170),(326,143)):                                         # cracks that still glow
        P_=[(x,yy)]
        for _ in range(4): P_.append((P_[-1][0]+q.uniform(6,14),P_[-1][1]+q.uniform(-3,3)))
        p.put(p.line(P_,3)&G,'earth',.3);p.glow(p.line(P_,1)&G,'f08838')
    def sword(x,y,l,t):
        s=math.sin(math.radians(t));X1,Y1=x+s*l,y-l;p.put(p.ell(x,y,4,1),'earth',.6);k=p.line([(x,y),(X1,Y1)],2);p.put(k,'steel',4.6,True);p.put(p.line([(x,y),(X1,Y1)],1),'steel',6.6);p.put(p.line([(X1-3,Y1),(X1+3,Y1)],1),'gold',4.6,True);p.put(p.line([(X1,Y1-1),(X1+s*3,Y1-4)],1),'dark',4,True)
    def shield(x,y,r,m): k=p.ell(x,y,r,r*.55);p.put(k,'steel',4,True);p.put(p.ell(x,y,r-1.6,r*.55-1.2),m,3.4);p.put(p.ell(x-1,y-.6,r*.35,r*.2),m,5);p.put(p.ell(x,y,1,1),'gold',5)
    def helm(x,y): p.put(p.ell(x,y,4.4,4)&(p.Y<=y+2),'steel',4,True);p.put(p.ell(x-1,y-2,2,1.4),'steel',6.4);p.put(p.box(x-3,y,7,1),'steel',.2);p.put(p.box(x,y-5,1,4),'red',4)
    def flag(x,y,H,m,s): p.put(p.line([(x,y),(x+s,y-H)],2),'dark',3.6,True);k=p.poly([(x+s+1,y-H+1),(x+s+17,y-H+4),(x+s+12,y-H+9),(x+s+18,y-H+15),(x+s+1,y-H+16)]);p.put(k,m,3.6-((p.X//4)%2)*.8,True)
    for a in((16,152,12,-14),(62,172,17,12),(112,146,11,18),(176,150,11,-10),(246,172,17,14),(282,150,12,-16),(318,176,18,8)): sword(*a)
    for a in((36,164,7,'blue'),(134,172,8,'red'),(206,154,6,'blue'),(268,166,7,'green'),(332,160,6,'red')): shield(*a)
    for a in((84,156),(190,170),(300,158)): helm(*a)
    flag(8,174,38,'blue',3);flag(98,142,26,'red',-3);flag(308,146,28,'blue',4);A=(1.0,.80,.86);return paste(im,p.bake(L,-.35,A,(1.22,.88,.66),4,back=BACK))
# ================================================================ 2  the cathedral. 340x180, unit 0 = (38,14); altar at 168; floor from 114
STAT=(12,37,62,108,228,274,299,324)
def church(st,mode):
    w,h=340,180;p=Flat(w,h,5);C=168;F=114;X,Y=p.X,p.Y;L=[];red=mode=="red";p.bricks(p.box(0,0,w,F),'stone',2.2,7,14)
    P=[hx(c) for c in(("1c2c6c 2c4c9c 4470c0 6c9cdc a4ccf0" if not red else "3c0c1c 6c1620 a02a2c cc4c3c f08c60").split())];acc=[hx(c) for c in(("c65c4c","e6bf5c","5a9a7c") if not red else ("f4bf6c","e8954c","611d20"))]
    def glass(cx,hw,top,bot,seed):
        p.put(p.arch(cx,hw+4,top-4,bot+1),'stone',4.6,True);p.add(p.arch(cx,hw+4,top-4,bot+1)&(X>cx),-1);k=p.arch(cx,hw,top,bot);p.edge(k);r=np.random.default_rng(seed).integers(0,100,(60,60));i,j=(X-cx+Y)//5,(X-cx-Y)//5;v=r[i%60,j%60];c=np.zeros((h,w,3))
        for n in range(5): c[(v%10>=n*2)]=P[n]
        for n in range(3): c[(v>=88+n*4)]=acc[n]
        p.glow(k,c);lead=k&(((X-cx+Y)%5==0)|((X-cx-Y)%5==0));p.glow(lead,'141830' if not red else '240810');p.slab(cx-hw-5,bot+1,2*hw+11,3,'stone',5);return k
    for i,(x,hw,t,b) in enumerate(((C-52,12,26,74),(C+52,12,26,74),(C-95,10,32,72),(C+95,10,32,72),(C-139,10,34,70),(C+139,10,34,70))): glass(x,hw,t,b,20+i);L.append((x,56,34,.35,0 if not red else .6))
    k=glass(C,26,8,80,3);G=lambda m,c:p.glow(m&k,c);mo=("f8f0d0","ecd898","d0ae68") if not red else ("f09070","d05a44","a03030");d=np.hypot(X-C,Y-36);G(d<20,'141830' if not red else '240810');G(d<19,mo[2]);G(d<17.5,mo[1]);G(np.hypot(X-C+3,Y-33)<13,mo[0]);[G(np.hypot(X-C-a,Y-36-b)<r,mo[1]) for a,b,r in((-8,-5,3),(6,-9,2.4),(8,7,3))]
    H=lambda pts,c:G(p.poly([(C+a,b) for a,b in pts]),c);ink='141830' if not red else '240810';body=p.poly([(C+a,b) for a,b in((-5,38),(6,38),(7,52),(12,78),(-14,78),(-8,52))]);p.glow(k&(body|p.ell(C,34,5,5)|p.box(C+4,12,5,28)),ink)      # the old hero, sword raised before the moon
    H([(-5,42),(-7,54),(-12,77),(5,77),(4,48)],'a93d38' if not red else '611d20');H([(-3,40),(4,40),(5,54),(4,77),(2,77),(1,60),(0,60),(-1,77),(-3,77),(-4,54)],'748a98' if not red else 'a0504c');H([(-3,40),(4,40),(4,50),(-3,50)],'414f96' if not red else '4a1424');G(p.box(C+5,28,2,14),'748a98' if not red else 'a0504c');G(p.ell(C,35,3.4,3.4),'e8c0a4' if not red else 'e08a70');G((p.ell(C,33,4,3.4))&(Y<34),'e6bf5c' if not red else 'c8683c');G(p.box(C+5,13,2,13),'e8f1f4' if not red else 'f8d0b0');G(p.box(C+3,26,6,1),'e6bf5c')
    L.append((C,40,92,.55,.05 if not red else .8))
    Bx=(-8,46,82,C-32,C+32,254,290,w+8)
    for a,b in zip((-34,)+Bx[1:],Bx[1:]+(w+34,)):
        m=(a+b)/2;hw=(b-a)/2;e=np.hypot((X-m)/hw,(Y-24)/24.);k=(e<1)&(e>1-3.4/min(hw,24))&(Y<24);p.put(k,'stone',4.4,True)
    for x in Bx[1:-1]:
        q=5 if x in(C-32,C+32) else 4;p.post(x-q,18,2*q+1,F-18,'stone',4.2);p.put(p.box(x,24,1,F-32),'stone',2.6)
        for y,b,H_ in((14,3,3),(17,2,2),(F-7,2,3),(F-4,3,4)): p.slab(x-q-b,y,2*(q+b)+1,H_,'stone',5)
        if q==4: p.cloth(x-4,40,9,32,'red',3.6,lambda a,b:p.put(p.poly([(a,b-3),(a+2,b),(a,b+3),(a-2,b)]),'steel',6.5))
    for i,x in enumerate(STAT):                                                                                                 # the eight, carved: the pack's own figures in grey stone
        p.put(p.arch(x,10,84,F),'stone',.5,True);p.slab(x-8,F-9,17,3,'stone',5);p.r(x-7,F-6,15,6,'stone',3.4,True);a=np.array(st[i])
        if x>C: a=a[:,::-1]
        H_,W_=a.shape[:2];yy,xx=np.nonzero(a[...,3]);y2,x2=F-9-H_+yy,x-W_//2+xx;o=(y2>=0)&(x2>=0)&(x2<w);yy,xx,y2,x2=yy[o],xx[o],y2[o],x2[o];lum=a[yy,xx,:3].mean(1);p.m[y2,x2]=MAT.index('stone');p.t[y2,x2]=1.6+lum/255*5;p.sh[y2,x2]=0;p.ink[y2,x2]=lum<6
    fl=Y>=F;s=.84+.3*(Y-F)/66.;U=(X-C)/s;V=np.log((np.maximum(Y,F)-F+13)/13.)*6;p.put(fl,'stone',np.where((np.floor(U/19)+np.floor(V)).astype(int)%2==0,3.6,2.4));vl=V-np.roll(np.floor(V),1,0);p.add(fl&((np.floor(V)!=np.roll(np.floor(V),1,0))|(np.floor(U/19)!=np.roll(np.floor(U/19),1,1))),-1)
    for hw,y,t in((34,F-4,3.6),(28,F-8,4.2),(22,F-12,4.8)): p.slab(C-hw,y,2*hw+1,4+(y<F-4),'stone',t)
    cw=11+(Y-102)*.36;k=(abs(X-C)<=cw)&(Y>=F-12);p.edge(k);p.put(k,'red',3.4-((Y<F)&((Y-102)%4==3))*1.2);e=k&(abs(X-C)>cw-3)&(abs(X-C)<=cw-1.6);p.put(e,'gold',4.6)
    for y in range(F+8,180,13): r=2+(y-F)*.03;p.put(p.poly([(C,y-r-1),(C+r+2,y),(C,y+r+1),(C-r-2,y)]),'gold',4);p.put(p.ell(C,y,1,.6),'red',1.6)
    p.slab(C-10,F-21,21,9,'stone',4.4);p.slab(C-13,F-23,27,3,'stone',6);p.r(C-6,F-20,13,7,'red',3.6,True);p.put(p.box(C-1,F-18,3,3),'gold',5)
    for y,o in((130,62),(150,70),(173,80)):                                                                                       # pews: big plain shapes
        H_=12+(y-130)//8
        for sg in(-1,1):
            a=C+o if sg>0 else -4;W_=w-a+4 if sg>0 else C-o+4;p.r(a-2,y,W_+4,3,'stone',1.2);p.planks(p.box(a,y-H_,W_,H_),'dark',3,11);p.edge(p.box(a,y-H_,W_,H_));p.slab(a,y-H_,W_,3,'wood',4);p.slab(a,y-5,W_,3,'wood',3.4);x=a if sg>0 else a+W_-5;p.post(x,y-H_-4,5,H_+4,'wood',3.8);p.put(p.box(x+1,y-H_-6,3,2),'gold',4.6,True)
    for ux in(84,101,159,176):
        x=38+ux;p.post(x,F-11,1,14,'gold',4.4);p.r(x-3,F+3,7,1,'gold',4,True);p.r(x-4,F-11,9,1,'gold',5,True);[p.r(x+o,F-14-(o==0)*2,1,3+(o==0)*2,'plast',7,True) for o in(-3,0,3)]
    for ux,uy in((110,91),(113,88),(116,88),(144,88),(147,88),(150,91),(107,94),(153,94)): p.r(38+ux,14+uy+1,1,4,'plast',6.6,True)
    if mode=="lit": L+=[(38+u,F-14,54,.62,1) for u in(84,101,159,176)]+[(C,F-8,70,.35,1)]
    if red: L+=[(206,124,90,.6,1)]
    sh=np.zeros((h,w))
    for a,b,y0,a1,b1 in((C-22,C+22,74,C-50,C+62),(C-60,C-44,68,C-112,C-62),(C+44,C+60,68,C+34,C+92)): sh=np.maximum(sh,p.poly([(a,y0),(b,y0),(b1,180),(a1,180)])*.42)
    if red: return p.bake(L,-1.0,(.98,.62,.74),(1.30,.52,.50),4,sh,back=BACK)
    n=p.bake([],0,(1,1,1));return p.bake(L,-1.0,(.66,.74,1.16),(1.16,.98,.78),4,back=BACK) if mode=="lit" else p.bake(L,-1.1,(.62,.72,1.16),(1.1,.95,.8),4,back=BACK)
# ================================================================ 3  the falling star. unit 0 = (40,22)
def star():
    O={}
    for t in "nd":
        n=t=="n";w,h=320,180
        c=bands(w,h,"0a0c20 0f1430 161e44 1f2c58 2c3e70 3f5688 5a749c 7c94b0",190) if n else bands(w,h,"40609c 5a80b4 7ca0c4 a4bccc ccccc0 e8d0ac f4d898 fae8b4",170,(234,128,.6,190))
        for x,y,W,s in((40,58,60,1),(150,30,72,2),(250,52,86,3),(110,86,58,4),(300,90,70,5),(214,104,48,6)): cloud(c,x,y,W,("1a244c","26356a","3a4e86") if n else ("c49a9c","ecc0a4","fdf0d0"),s,not n)
        if n:
            Y,X=np.mgrid[0:h,0:w];d=np.hypot(X-64,Y-46);k=(d<19)&(d>=16);c[k]=c[k]*.8+np.array(hx("c8d4f0"))*.2;c[d<14]=hx("d8cfae");c[np.hypot(X-62.6,Y-44.6)<12.2]=hx("f4ecc8");[c.__setitem__((np.hypot(X-64-a,Y-46-b)<r,),hx("d8cfae")) for a,b,r in((-5,-3,2.6),(4,-6,1.8),(4,4,3),(-3,6,1.8))]
        O["fm_sky"+t]=out(c)
        w=420;c=np.zeros((h,w,3));a=np.zeros((h,w),bool);peaks(c,150,74,46,("22305e","34487c","4c6498","182248") if n else ("7c88a8","a0a4b8","c8bcb8","606c94"),11,("a8bce0","6880b4") if n else ("fbf0dc","b8b4c8"),a);O["fm_m1"+t]=out(c,a)
        w=545;p=Flat(w,h,7);top=150-noise(3,w,9,70,4)[0]*16;hill=p.Y>=top;p.put(hill,'pine',2.6);p.add(hill&(p.Y<top+3),1);X0=350
        for x,W,H,R in((X0-20,8,20,9),(X0-10,10,34,12),(X0+1,18,18,0),(X0+4,8,46,15),(X0+20,8,28,11)):                       # the king's castle above the roofs
            y=144;p.put(p.box(x,y-H,W,H),'stone',4.2);p.add(p.box(x+W*2//3,y-H,W-W*2//3,H),-1.2)
            if R: k=p.poly([(x-2,y-H),(x+W//2,y-H-R),(x+W+1,y-H)]);p.put(k,'blue',3.6);p.add(k&(p.X>x+W//2),-1)
            [p.glow(p.box(x+W//2-1,yy,2,2),'f0c060' if n else 'fdf3c8') for yy in range(y-H+4,y-4,8)]
        for i in range(22):
            x=int(X0-66+i*6.6+p.q.integers(-2,3));y=int(top[x])+6+int(p.q.integers(0,8));W=int(p.q.integers(9,14));H=int(p.q.integers(6,9));p.put(p.box(x,y-H,W,H),'plast',3.4);p.add(p.box(x+W-3,y-H,3,H),-1);k=p.poly([(x-2,y-H),(x+2,y-H-6),(x+W-2,y-H-6),(x+W+1,y-H)]);p.put(k,p.q.choice(['red','blue','red']),3.4)
            if p.q.random()<(.8 if n else .3): p.glow(p.box(x+3,y-H+2,2,2),'f8dc88')
        firs(p,range(-4,X0-70,7),162,(16,30),t=2.2);firs(p,range(X0+92,w,7),162,(16,30),t=2.2);firs(p,range(0,w,8),174,(12,20),t=1.8);O["fm_m2"+t]=p.bake([],-.8 if n else .6,(.52,.64,1.10) if n else (1.12,1.0,.88))
        w=825;p=Flat(w,h,8);firs(p,range(-6,w+8,13),186,(38,56),t=2.2,line=not n);firs(p,range(0,w+8,21),198,(46,70),t=1.5,line=not n);O["fm_m3"+t]=p.bake([],-.7 if n else .5,(.42,.56,.98) if n else (1.02,1.0,.92))
    return O
# ---------------------------------------------------------------- buildings shared by the town and the gate
def tower(p,x,y,w,base,mat='stone',t=4):
    k=p.box(x,y,w,base-y);p.edge(k);p.bricks(k,mat,t);p.add(p.box(x+w-w//4,y,w//4,base-y),-1.2);p.add(p.box(x,y,2,base-y),.8);p.slab(x-3,y-3,w+6,5,mat,t+.6)
    for a in range(x-3,x+w+1,7): p.slab(a,y-8,4,5,mat,t+.6)
def gate(p,x,base,L,inside=None):
    """two round towers and a portcullis"""
    k=p.box(x+22,base-72,54,72);p.edge(k);p.bricks(k,'stone',3.8);[p.slab(a,base-78,5,6,'stone',4.6) for a in range(x+24,x+74,9)];p.slab(x+22,base-72,54,3,'stone',5)
    for a in(x,x+70): tower(p,a,base-92,24,base);p.put(p.box(a+11,base-82,2,8),'stone',.2,True);p.cloth(a+6,base-68,12,32,'blue',4,lambda c,y:p.shield(c,y,3));p.lamp(a+12,base-24,L)
    cx=x+49;p.put(p.arch(cx,20,base-50,base),'stone',5.2,True);k=p.arch(cx,16,base-46,base);p.edge(k);p.put(k,'dark',.6)
    if inside: inside(k)
    for a in range(cx-14,cx+16,5): p.put(p.box(a,base-46,1,14)&k,'steel',2.4)
    p.put(k&((p.Y==base-39)|(p.Y==base-34)),'steel',2.4);p.slab(cx-10,base-66,21,9,'wood',4);p.shield(cx,base-62,2);return cx
def timber(p,x,y,w,h,roof,rh,t=5.4,win=(),over=3):
    """a half-timbered floor under a tiled roof"""
    k=p.box(x,y,w,h);p.put(k,'plast',t,True);p.add(p.box(x+w-3,y,3,h),-1.2);p.add(p.box(x,y,w,2),-1.6)
    for a in list(range(x,x+w-4,13))+[x+w-2]: p.put(p.box(a,y,2,h),'wood',2.6)
    p.put(p.box(x,y+h-2,w,2),'wood',2.8);[p.window(a,y+4,8,8,o,shut=sh) for a,o,sh in win];k=p.poly([(x-over,y),(x+rh*.45,y-rh),(x+w-rh*.45-1,y-rh),(x+w+over-1,y)]);p.edge(k);p.tiles(k,roof,4);p.slab(x+int(rh*.45)-1,y-rh-1,w-int(rh*.9)+2,2,roof,5);p.slab(x-over,y-1,w+2*over,2,'wood',2.6)
def chimney(p,x,y,h): p.edge(p.box(x,y,8,h));p.bricks(p.box(x,y,8,h),'stone',3.4,4,5);p.slab(x-1,y-2,10,3,'stone',4.6)
def door(p,cx,hw,base,h,mat='wood'):
    p.put(p.arch(cx,hw+2,base-h-2,base),'stone',4.8,True);k=p.arch(cx,hw,base-h,base);p.edge(k);p.planks(k,mat,3.6,4);p.put(k&((p.Y==base-h+7)|(p.Y==base-6)),'steel',2.6);p.put(p.box(cx+hw-3,base-h//2,2,2),'gold',5);p.slab(cx-hw-3,base-1,2*hw+7,2,'stone',5)
def ground(p,F,mat,t=4,step=17,seed=8):
    """paving in perspective: flat stones with one dark joint"""
    X,Y=p.X,p.Y;C=p.w/2;s=.84+.3*(Y-F)/66.;V=np.log((np.maximum(Y,F)-F+14)/14.)*8;J=np.floor(V).astype(int);U=(X-C)/s+J*7.3;I=np.floor(U/step).astype(int);h=((I*7919+J*104729)%11);k=Y>=F;p.put(k,mat,t+(h==0)*.9-(h==4)*.9-(h==7)*.5);j=(J!=np.roll(J,1,0))|(I!=np.roll(I,1,1));p.add(k&j&(Y>F),-1.5);return k
# ================================================================ 4  the town at dawn. 470x180, unit 0 = (40,12); street from 112
def town():
    w,h=470,180;c=bands(w,h,"4c78b0 6894c0 8cb0cc b4c8cc d8d4bc f0d8a8 f8e4b0",130,(330,104,.35,220));F=112
    for x,y,W,s in((44,30,60,1),(150,18,76,2),(262,34,58,3),(372,20,84,4),(452,46,50,5),(210,56,40,6)): cloud(c,x,y,W,("c8b0b4","ecdccc","fffaec"),s)
    peaks(c,112,58,44,("8898b0","a8b0bc","c8c4c0","7484a4"),6,("f4ece0","bcc0cc"));im=out(c);p=Flat(w,h,9);q=p.q;L=[]
    k=p.Y>=100-noise(3,w,9,60,4)[0]*12;p.put(k&(p.Y<F),'pine',4.4)
    for x in range(-4,w,9): p.bush(x,104,8,7,'pine',4.2,False)
    for x,W,H,R in((226,9,30,11),(236,12,46,15),(250,24,24,0),(256,10,60,18),(275,9,38,13)):
        p.put(p.box(x,96-H,W,H),'stone',5);p.add(p.box(x+W*2//3,96-H,W-W*2//3,H),-1)
        if R: k=p.poly([(x-2,96-H),(x+W//2,96-H-R),(x+W+1,96-H)]);p.put(k,'blue',4.6);p.add(k&(p.X>x+W//2),-1)
        [p.put(p.box(x+W//2,yy,1,3),'stone',1.6) for yy in range(100-H,90,9)]
    def store(x,W,g,u,rf,rh,mat,wins,seed): p.edge(p.box(x+2,F-g,W-4,g));p.bricks(p.box(x+2,F-g,W-4,g),'stone',4,5,9);timber(p,x,F-g-u,W,u,rf,rh,win=wins)
    # ---- west to east: a cottage, the bakery, the inn, the smithy, the grocer, the alchemist
    store(-14,62,26,22,'red',22,None,((-4,1,'green'),(16,0,'green')),1);chimney(p,30,F-82,16);door(p,32,7,F,20);p.window(6,F-20,11,11,True,box=True)
    x=58;store(x,58,26,22,'blue',22,None,((x+8,1,'red'),(x+38,0,'red')),2);chimney(p,x+10,F-86,18);door(p,x+40,7,F,20);p.window(x+9,F-20,13,11,True,box=True)
    x=124;store(x,70,26,24,'green',26,None,((x+8,1,'red'),(x+30,1,'red'),(x+52,0,'red')),3);chimney(p,x+52,F-90,18);door(p,x+20,8,F,21);p.window(x+42,F-20,15,12,True,box=True);p.r(x+68,F-40,11,1,'steel',2,True);p.put(p.box(x+71,F-38,9,8),'wood',4.6,True);p.put(p.box(x+73,F-36,4,4),'gold',5.4)
    x=204;p.edge(p.box(x,F-34,66,34));p.bricks(p.box(x,F-34,66,34),'stone',3.4,6,12);k=p.poly([(x-5,F-34),(x+9,F-62),(x+57,F-62),(x+71,F-34)]);p.edge(k);p.tiles(k,'steel',2.6);p.slab(x+8,F-63,50,2,'steel',3.6);p.slab(x-5,F-35,76,3,'wood',2.8);p.edge(p.box(x+22,F-92,18,34));p.bricks(p.box(x+22,F-92,18,34),'stone',3,5,8);p.slab(x+20,F-94,22,4,'stone',4.4)
    k=p.box(x+8,F-27,36,27);p.put(k,'dark',.8,True);p.put(p.arch(x+27,10,F-24,F),'stone',3,True);k=p.arch(x+27,7,F-21,F);p.edge(k);p.glow(k,'6a1c18');p.glow(k&(p.Y>F-10),'c8502c');L.append((x+27,F-10,56,.55,1));[p.put(p.box(a,F-24,1,12),'steel',5.6) for a in(x+11,x+14)];p.put(p.box(x+10,F-13,2,2),'gold',5);p.window(x+50,F-24,10,12,True)
    p.put(p.poly([(x+58,F-2),(x+58,F+3),(x+61,F+3),(x+61,F-2)]),'dark',3,True);p.slab(x+53,F-7,15,4,'steel',4.4);p.put(p.poly([(x+49,F-7),(x+53,F-7),(x+53,F-4)]),'steel',5,True);p.put(p.box(x+57,F-3,7,2),'steel',3)
    x=286;store(x,76,26,24,'blue',26,None,((x+8,0,'green'),(x+33,1,'green'),(x+58,1,'green')),5);chimney(p,x+10,F-92,20);door(p,x+64,7,F,20)
    for i in range(0,54,6): p.put(p.poly([(x+i,F-27),(x+i+6,F-27),(x+i+6,F-17),(x+i,F-17)]),'red' if (i//6)%2 else 'plast',4.4 if (i//6)%2 else 6.4)
    p.edge(p.box(x,F-27,54,10));p.slab(x-1,F-28,56,2,'wood',3.6);[p.post(a,F-17,2,17,'wood',3.4) for a in(x+1,x+51)];p.planks(p.box(x,F-9,54,11),'wood',3.8,7);p.edge(p.box(x,F-9,54,11));p.slab(x-1,F-10,56,2,'wood',5.4)
    for i in range(16): a=x+3+i*3;m=('red','gold','green','red')[i//4];p.put(p.ell(a+.5,F-12,1.6,1.6),m,4.6,True);p.put(p.box(a,F-13,1,1),m,6.6)
    x=372;store(x,56,26,24,'violet',30,None,((x+8,1,None),(x+36,1,None)),6);door(p,x+16,7,F,20);p.window(x+33,F-21,14,13,True,arch=True);tower(p,x+58,F-70,24,F,'stone',4);k=p.poly([(x+52,F-73),(x+70,F-104),(x+88,F-73)]);p.edge(k);p.tiles(k,'violet',4);p.window(x+66,F-58,8,12,True,arch=True);p.lamp(x+5,F-16,L,22)
    k=ground(p,F,'cob',4.6);p.put(p.box(0,F,w,2),'cob',2.2)
    for x in(0,50,120,198,276,366,434): p.bush(x,F,8,5)
    for x in(52,196,280,364): p.post(x,F-34,2,36,'steel',2);p.slab(x-3,F-1,8,3,'steel',2.6);p.slab(x-4,F-42,10,2,'steel',2.4);p.glow(p.box(x-2,F-40,6,6),'f4c860',True);p.glow(p.box(x-1,F-39,2,3),'fdf3c8')
    for x0,x1,y in((54,197,F-38),(197,281,F-36),(281,365,F-38)):                                                              # bunting for the market day
        P_=[(x0+(x1-x0)*i/12,y+math.sin(i/12*math.pi)*9) for i in range(13)];p.put(p.line(P_),'dark',1)
        for i,(a,b) in enumerate(P_[1:-1]): k=p.poly([(a-2,b+1),(a+2,b+1),(a,b+6)]);p.put(k,('red','gold','blue','green')[i%4],4.6,True)
    for x,y in((274,F+4),(268,F+7)): p.post(x-4,y-11,9,11,'wood',3.8);p.put(p.box(x-4,y-9,9,1)|p.box(x-4,y-3,9,1),'steel',3)
    return paste(im,p.bake(L,.15,(1.02,.98,.98),(1.18,1.0,.82),back=BACK))
# ================================================================ 5  the guild. 400x180, unit 0 = (40,14); floor from 112
def guild(st):
    w,h=400,180;p=Flat(w,h,11);F=112;X,Y=p.X,p.Y;L=[];q=p.q;p.planks(p.box(0,0,w,F),'dark',2.6,8)
    def gallery(x0,x1,who):
        p.planks(p.box(x0,0,x1-x0,60),'dark',1.8,7)
        for a in range(x0+8,x1-20,46): p.put(p.arch(a+7,7,24,58),'dark',.8,True);p.planks(p.arch(a+7,5,27,58),'wood',2.4,4);p.put(p.box(a+10,43,1,2),'gold',5);p.slab(a+24,28,13,11,'gold',3.4);p.put(p.box(a+25,30,11,7),'blue',4);p.put(p.poly([(a+25,37),(a+29,32),(a+32,35),(a+34,33),(a+36,37)]),'green',4);p.lamp(a+19,34,L,26,.6)
        for i,x in who:
            a=np.array(st[i]);H_,W_=a.shape[:2];yy,xx=np.nonzero(a[...,3]);y2,x2=58-H_+yy,x-W_//2+xx;o=(x2>=0)&(x2<w);lum=a[yy[o],xx[o],:3].mean(1);p.m[y2[o],x2[o]]=MAT.index('earth');p.t[y2[o],x2[o]]=.8+lum/255*4.4;p.ink[y2[o],x2[o]]=False
        for a in range(x0+2,x1,5): p.post(a,50,2,11,'wood',3.4)
        p.slab(x0,48,x1-x0,3,'wood',4.6);p.slab(x0,60,x1-x0,6,'wood',3.8);p.add(p.box(x0,67,x1-x0,6),-1.2)
    gallery(0,86,((3,20),(1,64)));gallery(252,400,((6,276),(2,322),(4,360)))
    # the great bay: stone, the rose window, banners
    k=p.box(152,0,100,F);p.bricks(k,'stone',3,7,13);cx=205;p.put(p.arch(cx,31,4,64),'stone',5,True);p.add(p.arch(cx,31,4,64)&(X>cx),-1);k=p.arch(cx,27,8,62);p.edge(k);d=np.hypot(X-cx,Y-35);an=(np.degrees(np.arctan2(Y-35,X-cx))+375)%30;p.glow(k,'f4dc8c');p.glow(k&(Y>50),'e6bf5c')
    for r0,r1,A,B in((18,24,'5a9cc0','346a9c'),(11,17,'e6a04c','c4663c'),(5,10,'8cc8d0','4a8cb4')): z=(d>r0)&(d<=r1)&k;p.glow(z&(an<15),A);p.glow(z&(an>=15),B)
    p.glow(k&(d<=4),'fdf3c8');lead=k&((abs(d-4.6)<.6)|(abs(d-10.6)<.6)|(abs(d-17.6)<.6)|(abs(d-24.6)<.6)|((an<2.4)&(d>5)&(d<25))|((Y>=60-2)&((X-cx)%9==0))|(Y==58)|(abs(X-cx)==15)&(Y>50));p.glow(lead,'2e1c24');p.slab(cx-33,63,67,3,'stone',5.4)
    for x,m in((159,'red'),(238,'blue')): p.cloth(x,22,13,42,m,3.8,lambda a,b:p.shield(a,b,3))
    p.slab(178,69,54,26,'wood',3.4);p.r(180,71,50,22,'earth',4.4);p.shield(cx,69,3)                                                # the commission board
    for i in range(22): a,b=int(q.integers(181,223)),int(q.integers(71,86));W_,H_=int(q.integers(5,8)),int(q.integers(5,8));H_=min(H_,92-b);p.put(p.box(a,b,W_,H_),'plast',5.4+q.choice([0,1,1.4]),True);[p.put(p.box(a+1,y,W_-2-int(q.integers(0,2)),1),'plast',3) for y in range(b+2,b+H_-1,2)];p.put(p.box(a+W_//2,b,1,1),'red',4.6)
    def armour(x):
        p.slab(x-8,F-4,17,5,'stone',4);p.put(p.poly([(x-6,F-28),(x+6,F-28),(x+8,F-5),(x-8,F-5)]),'red',3,True)
        for a in(-4,1): p.post(x+a,F-16,4,12,'steel',4.6)
        p.put(p.box(x-5,F-29,11,13),'steel',4.6,True);p.add(p.box(x-4,F-28,3,9),1.4);p.add(p.box(x+3,F-29,3,13),-1.2);[p.put(p.ell(x+s*7,F-26,2.6,3),'steel',5.4,True) or p.post(x+s*7-1,F-23,3,9,'steel',4) for s in(-1,1)];p.shield(x,F-23,2);p.put(p.ell(x,F-34,4,4.6),'steel',5,True);p.put(p.box(x-3,F-34,7,1),'steel',.2);p.add(p.box(x-3,F-38,2,3),1.4);p.put(p.poly([(x,F-39),(x+5,F-43),(x+8,F-38),(x+4,F-37)]),'red',4.4,True)
    armour(167);armour(243)
    # the hearth with the dragon's skull. fire burns at units 53..67
    cx=100;p.edge(p.box(cx-22,0,45,70));p.bricks(p.box(cx-22,0,45,70),'stone',3.4,6,11);p.edge(p.box(cx-26,72,53,40));p.bricks(p.box(cx-26,72,53,40),'stone',4,6,11);p.slab(cx-30,68,61,5,'wood',4.4);k=p.arch(cx,14,80,F);p.edge(p.arch(cx,17,77,F));p.put(p.arch(cx,17,77,F),'stone',5.2-((np.degrees(np.arctan2(Y-94,X-cx))%22<3)&(Y<94))*2);p.edge(k);p.put(k,'dark',.6);p.glow(k&(Y>F-8),'6a1c18');[p.post(a,F-5,9,4,'dark',3) for a in(cx-11,cx+1)];L+=[(cx,F-10,84,.8,1),(cx,F-6,40,.4,1)]
    for a in(cx-25,cx+22): p.put(p.box(a,58,3,2),'gold',5,True);p.put(p.box(a+1,52,1,6),'plast',7,True);L.append((a,50,22,.4,1))
    for s in(-1,1): p.put(p.poly([(cx+s*7,30),(cx+s*15,24),(cx+s*21,12),(cx+s*19,4),(cx+s*15,14),(cx+s*6,22)]),'plast',5.4,True)
    p.put(p.poly([(cx-10,26),(cx-7,20),(cx+7,20),(cx+10,26),(cx+8,38),(cx+5,54),(cx-5,54),(cx-8,38)]),'plast',5.8,True);p.add(p.poly([(cx+2,20),(cx+8,20),(cx+10,26),(cx+5,54),(cx+2,54)]),-1.2);[p.put(p.poly([(cx+s*2,31),(cx+s*8,28),(cx+s*7,36),(cx+s*3,36)]),'dark',.2) for s in(-1,1)];[p.put(p.box(cx+a,45,1,3),'dark',.2) for a in(-2,2)];[p.put(p.box(cx+a,55,1,3),'plast',6.4,True) for a in(-4,-1,2,4)]
    # the way in, on the left. scenes.js opens it over units 9..31
    x=48;p.put(p.box(x-3,F-32,30,32),'stone',4.8,True);p.planks(p.box(x+1,F-29,22,29),'wood',4,4);p.edge(p.box(x+1,F-29,22,29));p.put(p.box(x+12,F-29,1,29),'dark',.2);[p.put(p.box(x+1,y,22,2),'steel',3) for y in(F-24,F-8)];[p.put(p.box(x+a,F-15,2,2),'gold',5.4) for a in(9,14)];p.lamp(x-9,F-24,L,26,.7)
    for a,b in((8,F),(22,F),(15,F-12)): p.put(p.ell(a,b-6,6.6,6),'wood',3.6,True);p.put(p.ell(a,b-6,4.4,4),'wood',4.8);p.put(p.box(a-1,b-7,2,2),'gold',5)
    # behind the counter: shelves; beyond them kegs and the stairs
    for x,W_ in((256,36),(298,36)):
        p.put(p.box(x,70,W_,F-70),'dark',1,True)
        for y in(83,96,109):
            a=x+2
            while a<x+W_-4:
                v=q.random();H_=int(q.integers(6,10));m=q.choice(['red','blue','green','earth','violet'])
                if v<.66: p.put(p.box(a,y-H_,2,H_),m,4);p.put(p.box(a,y-H_+2,2,1),'gold',4.6);p.add(p.box(a,y-H_,1,H_),1);a+=2+(v<.1)*2
                elif v<.86: p.put(p.box(a+1,y-7,4,7),m,4.4,True);p.put(p.box(a+2,y-9,2,2),'plast',5);p.put(p.box(a+1,y-6,1,4),m,6.6);a+=7
                else: p.put(p.box(a,y-4,7,4),'plast',5.4);p.put(p.box(a,y-3,7,1),'plast',3.4);a+=8
            p.slab(x,y,W_,2,'wood',4)
        p.slab(x-2,67,W_+4,4,'wood',4.6)
    for a,b in((348,F),(362,F),(355,F-12)): p.put(p.ell(a,b-6,6.6,6),'wood',3.6,True);p.put(p.ell(a,b-6,4.4,4),'wood',4.8);p.put(p.box(a-1,b-7,2,2),'gold',5)
    for i in range(8): p.slab(370+i*4,F-6-i*6,34,6,'wood',3.6)
    p.put(p.line([(371,F-22),(400,F-65)],2),'wood',5,True)
    for x in(82,148,248,340): p.post(x,0,8,F,'wood',3.4);p.slab(x-2,F-8,12,9,'stone',4);p.slab(x-1,64,10,4,'wood',4.4)
    p.slab(0,0,w,4,'wood',2.8)
    k=Y>=F;s=.84+.3*(Y-F)/66.;V=np.log((np.maximum(Y,F)-F+14)/14.)*7;J=np.floor(V).astype(int);U=(X-200)/s+J*17;I=np.floor(U/46).astype(int);hh=(I*7919+J*104729)%7;p.put(k,'wood',3-(hh==0)*.7+(hh==3)*.6);p.add(k&((J!=np.roll(J,1,0))|(I!=np.roll(I,1,1)))&(Y>F),-1.5);p.put(p.box(0,F,w,1),'dark',.6)
    a=lambda y:(176-(y-118)*.32,234+(y-118)*.32);k=p.poly([(a(118)[0],118),(a(118)[1],118),(a(166)[1],166),(a(166)[0],166)]);p.edge(k);p.put(k,'red',3.4);i=p.poly([(a(121)[0]+3,121),(a(121)[1]-3,121),(a(163)[1]-4,163),(a(163)[0]+4,163)]);p.put(i,'gold',4.6);p.put(p.poly([(a(122)[0]+4,122),(a(122)[1]-4,122),(a(162)[1]-5,162),(a(162)[0]+5,162)]),'red',4)
    for y,xs in((130,(188,205,222)),(142,(196,214)),(154,(184,205,226))): [p.put(p.poly([(x,y-2),(x+3,y),(x,y+2),(x-3,y)]),'gold',4.4) for x in xs]
    sh=np.zeros((h,w))
    for A_,B_,C_,D_ in((184,204,160,206),(208,226,214,262)): sh=np.maximum(sh,p.poly([(A_,60),(B_,60),(D_,180),(C_,180)])*.34)
    L+=[(205,36,80,.5,.5)];return p.bake(L,-.55,(.90,.86,1.04),(1.20,.98,.76),4,sh,back=BACK)
def counter():
    p=Flat(74,18,2);p.planks(p.box(2,8,70,9),'wood',3.6,14);p.edge(p.box(2,8,70,9))
    for a in range(5,68,13): p.put(p.box(a,10,10,5),'wood',4.4,True);p.put(p.poly([(a+5,10),(a+8,12),(a+5,14),(a+2,12)]),'blue',5)
    p.slab(1,5,72,3,'wood',5.6);return p.bake([],0)
def table(k):
    p=Flat(36,18,k);[p.post(a,9,3,8,'wood',3) for a in(4,29)];p.slab(1,6,34,3,'wood',5)
    p.post(6,2,3,4,'wood',5.4);p.put(p.box(6,1,3,1),'plast',7)
    if k: p.put(p.box(14,4,13,2),'plast',6,True);p.put(p.box(16,4,3,1),'red',4)
    else: p.put(p.box(14,5,8,1),'steel',6,True);p.put(p.ell(18,3,2.4,1.6),'wood',5,True);p.post(26,2,3,4,'wood',5.4);p.put(p.box(26,1,3,1),'plast',7)
    return p.bake([],0)
def chandelier():
    p=Flat(48,30,3);p.put(p.box(23,0,2,9),'steel',2);[p.put(p.line([(24,9),(x,20)]),'steel',2) for x in(4,44)];e=np.hypot((p.X-24)/21.,(p.Y-21)/5.);p.put((e<1.05)&(e>.80),'gold',3.6,True);p.add((e<1.05)&(e>.8)&(p.Y>21),1);[p.put(p.box(x-1,y-4,2,4),'plast',7,True) for x,y in((4,20),(12,24),(24,26),(36,24),(44,20))];return p.bake([],0)
# ================================================================ 6  outside the gate at sunset. 360x180, unit 0 = (36,14); ground from 112
def field():
    w,h=360,180;F=112;c=bands(w,h,"3a3a70 544480 7c5488 a86888 d08080 eca07c f6c484 fbe0a0",140,(236,102,.65,190));Y,X=np.mgrid[0:h,0:w];c[np.hypot(X-236,Y-100)<14]=hx("fdf0c4")
    for x,y,W,s in((150,30,80,1),(250,18,90,2),(334,44,72,3),(190,62,50,4),(290,70,56,5),(60,16,60,6)): cloud(c,x,y,W,("8c5484","d07c7c","f8c088"),s,True)
    peaks(c,114,50,40,("745c88","94748c","b88e8c","5e4c7c"),12,("f4d0b0","a88ca0"));im=out(c);p=Flat(w,h,13);q=p.q;L=[(236,106,150,.45,.8)]
    firs(p,range(134,w+6,8),F+2,(24,40),t=3);firs(p,range(130,w+6,11),F+6,(14,26),t=2.2)
    for x in range(146,236,9): p.post(x,F-12,3,15,'wood',3.8)
    p.slab(142,F-9,96,2,'wood',4.6);p.slab(142,F-3,96,2,'wood',4)
    [p.post(a,F-58,4,60,'wood',3.4) for a in(304,328)];[p.put(p.line([(306,F-52+i*24),(330,F-32+i*24)],2),'wood',3) for i in(0,1)];[p.put(p.line([(330,F-52+i*24),(306,F-32+i*24)],2),'wood',4) for i in(0,1)]
    p.slab(297,F-60,42,4,'wood',4);[p.post(a,F-70,2,10,'wood',4) for a in range(298,339,6)];p.slab(297,F-72,42,2,'wood',4.8);[p.post(a,F-84,2,14,'wood',3.4) for a in(300,335)];k=p.poly([(292,F-83),(301,F-99),(336,F-99),(345,F-83)]);p.edge(k);p.tiles(k,'red',3.8)
    p.tree(146,F+3,38);p.tree(286,F+3,34);p.tree(352,F+4,54);p.bush(170,F+1,11,6);p.bush(276,F,9,5)
    G=Y>=F+np.round(noise(3,w,9,24,9)[0]*2);p.put(G,'green',3.8);p.add(G&(Y<F+3),1);rd=G&(Y>F+7+np.round(noise(3,w,9,28,14)[0]*4))&(Y<170-np.round(noise(3,w,9,30,15)[0]*6));p.put(rd,'earth',4.6);p.add(rd&~np.roll(rd,2,0),-1.2)
    for _ in range(44): yy=q.uniform(F+10,166);s=.6+(yy-F)/50;k=p.ell(q.uniform(0,w),yy,q.uniform(8,18)*s,q.uniform(1.2,2.4)*s)&rd;p.t[k]=4.6+q.choice([-.8,-.8,.8])
    for _ in range(26): yy=q.uniform(F+10,166);r=.9+(yy-F)/34;x=q.uniform(0,w);k=p.ell(x,yy,r*1.2,r*.8);p.put(k,'stone',4,r>1.7);p.add(k&(Y<yy),1.2)
    for _ in range(90):
        x=int(q.uniform(0,w));yy=int(q.choice([q.uniform(F+2,F+8),q.uniform(166,179)]));H_=3+(yy>150)*3;[p.put(p.box(x+o,yy-H_+abs(o),1,H_-abs(o)),'green',5.2-abs(o)*.6) for o in(-2,0,2)]
        if q.random()<.25: p.put(p.box(x,yy-H_-1,2,2),q.choice(['gold','red','plast']),6)
    cx,cy=245,F+5;p.put(p.ell(cx,cy+3,30,3)&rd|p.ell(cx,cy+3,30,3)&G,'earth',2)                                                # the burning cart: flames at units 199..219
    p.planks(p.poly([(cx-23,cy-15),(cx+21,cy-17),(cx+18,cy-3),(cx-19,cy-3)]),'wood',3.8,6);p.edge(p.poly([(cx-23,cy-15),(cx+21,cy-17),(cx+18,cy-3),(cx-19,cy-3)]));p.slab(cx-24,cy-16,47,2,'wood',5);p.put(p.line([(cx+19,cy-5),(cx+36,cy+4)],2),'wood',4,True)
    for a in(cx-13,cx+13): d=np.hypot(X-a,Y-cy+2);p.put(d<8,'wood',3.2,True);p.put(d<5.6,'dark',1);p.put((d<6)&((abs(X-a)<1)|(abs(Y-cy+2)<1)),'wood',4);p.put(d<2,'steel',4)
    p.post(cx-42,cy-3,11,12,'wood',3.8);[p.put(p.box(cx-42,y,11,1),'steel',3) for y in(cy-1,cy+6)];p.planks(p.box(cx+32,cy-2,13,11),'wood',4,5,False);p.edge(p.box(cx+32,cy-2,13,11));p.put(p.line([(cx+33,cy-1),(cx+43,cy+7)],1),'wood',2)
    L+=[(cx,cy-12,72,.7,1),(cx,cy-12,34,.4,1)]
    def inside(k):
        p.put(k,'plast',3);p.put(k&(p.Y>F-6),'cob',3);i=p.box(88,F-26,14,24)&k;p.put(i,'plast',4.4);p.put(k&p.poly([(84,F-26),(95,F-40),(106,F-26)]),'red',3.4);p.glow(k&p.box(92,F-20,5,6),'f8dc88');p.put(k&p.box(74,F-22,9,22),'plast',3.8);p.put(k&p.poly([(70,F-22),(78,F-34),(86,F-22)]),'blue',3.4)
    k=p.box(0,F-54,32,56);p.edge(k);p.bricks(k,'stone',3.6);[p.slab(a,F-60,5,6,'stone',4.4) for a in range(0,30,9)];k=p.box(124,F-44,16,46);p.edge(k);p.bricks(k,'stone',3.4);[p.slab(a,F-50,5,6,'stone',4.2) for a in(125,134)];gate(p,30,F,L,inside);[p.bush(x,F+1,7,5) for x in(4,56,103,132)]
    return paste(im,p.bake(L,-.1,(.98,.88,1.02),(1.20,.94,.78),4,back=BACK))
# ---------------------------------------------------------------- the actors: exactly as they are in the pack
def harvest_cart():
    """Side view in the market. The axle is at row 41 and the road at 48."""
    cart=Image.new('RGBA',(72,49))
    d=ImageDraw.Draw(cart)
    ink='#1c1116'
    def box(x,y,w,h,color):
        d.rectangle((x,y,x+w-1,y+h-1),fill='#'+color)
    def line(coords,color,width=1):
        d.line(coords,fill='#'+color,width=width)

    # Rear stakes and the far rim, visible through the spaces between sacks.
    for x in (21,62):
        box(x,22,4,16,'271718');box(x+1,23,2,12,'90593f')
    box(20,28,46,7,'301a1c')
    box(21,29,44,2,'734234')
    # Gathered linen with a flared neck, a red cord and deep folds at the base.
    sack=(
        '....kk.kkk.....',
        '...khmklmhk....',
        '....klmldk.....',
        '....krrrok.....',
        '....koddkk.....',
        '...klmhlmdk....',
        '..khmlhlmdsk...',
        '.khllhllmmdk...',
        '.khllllllmdsk..',
        'khhllllllmmdk..',
        'khllllllmmmdsk.',
        'kllllllmmmmdsk.',
        'kllmlmmmmdmdsk.',
        'kmlmmdmmddmdsk.',
        'kdmmdmddmddssk.',
        '.ksddddddsssk..',
        '..kkssssskkk...',
        '....kkkkk......')
    def load(x,y,mirror=False,shade=0):
        tones=['68402b','996443','c28c55','dbaf71','f1d094','ffe9b5','fff3ce']
        pal=dict(zip('sdmlh',tones[1+shade:]))
        pal.update(k='301a1c',r='c65c4c',o='86292a')
        for j,row in enumerate(sack):
            for i,c in enumerate(row[::-1] if mirror else row):
                if c!='.':cart.putpixel((x+i,y+j),hx(pal[c])+(255,))
    load(36,1,False,0)
    load(27,9,True,-1);load(44,8,False,0)
    load(21,18,False,0);load(50,17,True,-1);load(35,16,True,1)
    # Sheaf stamp on the front bag.
    line([(42,22),(42,29)],'90552e')
    for j in (23,25,27):
        line([(40,j-1),(41,j)],'ae6f2d');line([(44,j-1),(43,j)],'ae6f2d')
    # Towing shafts, chassis, three planks with lit lips and dark undersides.
    line([(1,42),(28,39)],'24140f',4);line([(2,41),(28,38)],'cb9a6a')
    line([(2,42),(28,39)],'734234');box(8,39,3,4,'3d5264');box(8,39,2,1,'97aab5')
    box(20,36,46,6,'170e10');box(21,37,44,3,'562f25')
    box(18,29,50,11,'24140f')
    for j in range(3):
        y=30+3*j
        box(19,y,48,2,('ae7850','90593f','734234')[j])
        box(19,y,47,1,('e6b373','c38a50','ae7850')[j])
        for x in (25,40,55):
            box(x+j,y+1,4-j,1,'734234' if j==0 else '562f25')
    for x in (19,32,51,64):
        box(x-1,28,5,12,'271718');box(x,29,3,10,'3d5264')
        box(x,29,1,8,'748a98');box(x,29,3,1,'bccbd3')
        for y in (31,36):
            box(x+1,y,2,2,'2a3648');box(x+1,y,1,1,'e6bf5c')
    for x in (21,64):
        box(x,26,3,4,'301a1c');box(x+1,27,1,2,'ae7850')
    # A rope round the load, knotted at each rail.
    for x,dx in ((33,-3),(52,3)):
        line([(x,29),(x+dx,21),(x+2*dx,17)],'562f25',3)
        line([(x,29),(x+dx,21),(x+2*dx,17)],'e6bf78')
        for j in (0,2):
            box(x-2,30+j,5,2,'734234');box(x-2,30+j,4,1,'e6bf78')
    # Six wooden spokes. Eight in-between positions cover one spoke interval.
    wheels=Image.new('RGBA',(15*8,15))
    for i in range(8):
        rim=Image.new('RGBA',(15,15));p=ImageDraw.Draw(rim)
        for j in range(6):
            a=math.pi*(j+i/8)/3
            end=(7+round(6*math.cos(a)),7+round(6*math.sin(a)))
            p.line(((7,7),end),'#3c211a',2);p.line(((7,7),end),'#ae7850')
        for r,col in ((7,ink),(6,'#73503a'),(5,'#3c211a')):
            p.ellipse((7-r,7-r,7+r,7+r),outline=col)
        p.arc((1,1,13,13),155,306,fill='#cb9a6a')
        p.ellipse((5,5,9,9),fill='#748a98',outline=ink)
        p.point((6,6),'#e8f1f4');p.point((7,7),'#271718')
        wheels.paste(rim,(15*i,0))
    return {'fm_graincart':cart,'fm_cartwheel':wheels}

def market_cast(O):
    """The market scene draws one stationary shadow, even during a cheer."""
    result={}
    for actor,actions in [('smith',('idle',)),('merchant',('idle','act')),
                          ('villager',('idle','act')),('woman',('idle','act')),
                          ('sw',('walk','idle')),('guard',('walk','idle'))]:
        for action in actions:
            key=actor+'_'+action
            a=np.array(O['fm_'+key])
            a[(a[...,:3]==(83,69,69)).all(2)]=0
            result['fm_market_'+key]=Image.fromarray(a)
    return result

def people(html):
    S,_=json.JSONDecoder().raw_decode(html[html.index("const SRC=")+10:]);O={}
    for k,v in S.items():
        if not re.match(r"(s\d|sky|m\d|f_|title|counter|lamp|table)",k): O["fm_"+k]=Image.open(io.BytesIO(base64.b64decode(v.split(",")[1]))).convert("RGBA")
    return O
def one(a):
    n,s=a;return dict(war=lambda:{"fm_war":war()},lit=lambda:{"fm_church":church(s,"lit")},dark=lambda:{"fm_churchd":church(s,"dark")},red=lambda:{"fm_churchr":church(s,"red")},star=star,field=lambda:{"fm_field":field()},town=lambda:{"fm_town":town()},guild=lambda:{"fm_guild":guild(s),"fm_counter":counter(),"fm_table0":table(0),"fm_table1":table(1),"fm_lamp":chandelier()})[n]()
def still(im):
    """the first frame without its shadow, cut to size"""
    a=np.array(im.crop((0,0,100,100)));a[(a[...,:3]==(83,69,69)).all(2)]=0;im=Image.fromarray(a);return np.array(im.crop(im.getbbox()))
def everything(html,only=None):
    from concurrent.futures import ProcessPoolExecutor as Ex
    O=people(html)
    O.update(harvest_cart());O.update(market_cast(O))
    S=[Image.fromarray(still(O["fm_"+k+"_idle"])) for k in("soldier","archer","priest","old","wizard","templar","axeman","lancer")]
    with Ex(3) as ex:
        for r in ex.map(one,[(n,S) for n in(only or("star","lit","red","dark","war","field","town","guild"))]): O.update(r)
    return O
if __name__=="__main__":
    import sys;o=sys.argv[1];[v.save(f"{o}/{k}.png") for k,v in everything(open(sys.argv[2],encoding="utf8").read(),sys.argv[3:] or None).items()]
