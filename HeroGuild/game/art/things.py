"""Things that stand about in the rooms, drawn with the care the figures get: a light side, a dark side, an edge that catches the light, and something that tells what happened to them.
p is a Flat, x the middle and b the floor. Leaning things are sheared, not turned, so their edges stay clean pixels."""
import numpy as np
def lean(p,x,b,a): V=b-p.Y;return p.X-x-np.round(a*V),V
def beam(p,u,v,w,mat='wood',t=3):
    """a timber from u to v: lit along the top, dark below, a crack or two in the grain"""
    k=p.line([u,v],w);p.edge(k);p.put(k,mat,t);up=np.zeros_like(k);up[1:]=k[:-1];dn=np.zeros_like(k);dn[:-1]=k[1:];p.add(k&~up,1.3);p.add(k&~dn,-1.1)
    for i in np.linspace(.2,.8,3): x,y=u[0]+(v[0]-u[0])*i,u[1]+(v[1]-u[1])*i;p.add(k&p.box(int(x),int(y),4,1),-.9)
def rope(p,x,y,w,h): p.r(x,y,w,h,'plast',4,True);p.add(p.box(x,y,w,h)&((p.X+p.Y)%3==0),-1.6)
def sword(p,x,b,h,a,t=5):
    """a soldier's sword in the ground"""
    U,V=lean(p,x,b,a);k=(U>=-1)&(U<=1)&(V>=0)&(V<=h);p.edge(k);p.put(k,'steel',t-.4);p.add(k&(U==-1),1.4);p.add(k&(U==1),-1.6);p.add(k&(V<h*.35)&((p.X*3+p.Y*5)%7==0),-1.5)
    W=V+np.round(a*U*.8);k=(abs(U)<=4)&(W>=h)&(W<=h+1);p.edge(k);p.put(k,'gold',3.4);p.add(k&(W==h+1),1.4);p.put((abs(U)==4)&(W==h-1),'gold',2.6)
    k=(U>=-1)&(U<=0)&(V>h+1)&(V<=h+6);p.edge(k);p.put(k,'wood',2.6);p.add(k&(V%2==0),1.3);k=(U>=-1)&(U<=1)&(V>h+6)&(V<=h+8);p.edge(k);p.put(k,'gold',4.4);p.add(k&(U==1),-1.4)
def relic(p,x,b,a=.1):
    """the sword nobody has moved in a hundred years: taller than a man, notched, rust in the hollow, a strip of somebody's banner still tied to it"""
    q=np.random.default_rng(7);U,V=lean(p,x,b,a);top=37;W=V+np.round(a*U)
    edge=9-(V>28)*1+0*U;notch=((U<0)&(abs(V-25)+(U+9)<2))|((U>0)&(abs(V-17)+(9-U)<3.5))|((U>0)&(abs(V-31)+(8-U)<1.5))
    k=(abs(U)<=edge)&(V>=-2)&(V<=top)&~notch;p.edge(k);p.put(k,'steel',4.2)
    p.add(k&(U<-1),.7);p.add(k&(U<=-edge+2),1.2);p.add(k&(U>1),-.7);p.add(k&(U>=edge-2),-1.1)
    f=k&(abs(U)<=2)&(V>5);p.put(f,'steel',2.4);p.add(f&(U==-2),-1);p.add(f&(U==2),1.5)                             # the hollow down the middle
    for v,s in((31,((0,2),(-1,1),(1,1),(0,0),(0,-1))),(23,((-1,2),(1,2),(0,1),(0,0),(-1,-1),(1,-1))),(15,((0,2),(0,1),(-1,0),(1,0),(0,-1)))): [p.put((U==i)&(V==v+j),'blue',6) for i,j in s]    # letters, still faintly blue
    for _ in range(26):
        u,v=int(q.integers(-8,9)),int(q.integers(0,17));m=k&(U>=u)&(U<=u+q.integers(0,3))&(V==v);p.put(m,'wood',3.2+q.uniform(-.6,1.2))                              # rust, more of it near the ground
    for u0,v0,n in((-6,34,9),(5,27,7)): [p.add(k&(U==u0+i//3)&(V==v0-i),-1.3) for i in range(n)]                        # scratches
    k=(abs(U)<=19)&(W>=top+abs(U)//9)&(W<=top+5+abs(U)//9);p.edge(k);p.put(k,'gold',3.2);p.add(k&(W>=top+4+abs(U)//9),1.5);p.add(k&(W<=top+abs(U)//9),-1.3);p.add(k&(abs(U)%6==0)&(abs(U)>3),-1)
    for s in(-1,1): k=((U-s*20)**2+(W-top-5)**2)<=11;p.edge(k);p.put(k,'gold',3.6);p.add(k&(U-s*20<0)&(W>top+5),1.5);p.add(k&(U-s*20>1),-1)
    k=(U**2*1.2+(W-top-3)**2)<=17;p.edge(k);p.put(k,'gold',4);k=(U**2+(W-top-3)**2)<=6;p.put(k,'red',3.4);p.put((U==-1)&(W==top+4),'red',6.4)                               # a stone set in the guard
    k=(abs(U)<=2)&(V>top+6)&(V<=top+22);p.edge(k);p.put(k,'wood',2.8);p.add(k&((V+U)%4<2),1.1);p.add(k&(U==2),-1)
    k=(U**2+(V-top-26)**2)<=22;p.edge(k);p.put(k,'gold',3.6);p.add(k&(U<0)&(V>top+26),1.4);p.add(k&(U>1)&(V<top+27),-1.2);p.put((U**2+(V-top-26)**2)<=3,'gold',1.8)
    X=x+int(a*(top+15));k=np.zeros((p.h,p.w),bool);D=k.copy()                                                              # a strip of somebody's banner, thin, up and away on the wind
    for d in range(30):
        y=b-top-17-d*.28+2.2*np.sin(d/4.2);w=3 if d<22 else 2-(d>26);m=(p.X==X+3+d)&(p.Y>=round(y))&(p.Y<round(y)+w);k|=m;D|=m&(np.cos(d/4.2)<-.2)
    for d in range(11): m=(p.X>=X+3+d//3)&(p.X<X+6+d//3-(d>8))&(p.Y==b-top-13+d);k|=m;D|=m&(p.X==X+3+d//3)
    p.edge(k);p.put(k,'red',4);p.add(k&D,-1.4);rope(p,X-3,b-top-17,6,3)
    k=(p.ell(x,b+1,19,6)|p.ell(x+7,b,9,7))&(p.Y<=b);p.edge(k);p.put(k,'earth',3.4);p.add(k&(p.Y<b-3),1.2);p.add(k&(p.Y>b-2),-.9)                               # the earth it threw up
    for u,r in((-15,3),(17,3.6),(12,2.4)): p.put(p.ell(x+u,b-1,r,r*.8)&(p.Y<=b),'stone',3.8,True);p.add(p.ell(x+u-1,b-2,r*.6,r*.4),1.2)
    for u in(-19,-12,-7,9,15,21): [p.put(p.line([(x+u,b),(x+u+d,b-h)],1),'green',t) for d,h,t in((-2,4,3),(0,7,4.4),(2,5,3.6))]
    for u in(-22,-16,24): p.r(x+u,b-7,1,6,'green',3.4);p.r(x+u-1,b-9,3,3,'plast',6);p.r(x+u,b-8,1,1,'gold',5)                                       # somebody left flowers once
def helm(p,x,b,mat='red'):
    """a grave: a sword, and hung over it the open helmet of whoever carried it, a little crooked"""
    sword(p,x,b+1,17,0,4);y=b-20;R=p.Y+np.round((p.X-x)*.2)
    k=(p.ell(x,y,5.4,6))&(R<=y);p.edge(k);p.put(k,'steel',3.4);p.add(k&(p.X<x),1);p.add(k&(p.X<x-2)&(p.Y<y-2),1);p.add(k&(p.X>x+2),-1.2);p.put(k&(p.X==x),'gold',4.2)
    k=(abs(p.X-x)<=7)&(R>=y+1)&(R<=y+2);p.edge(k);p.put(k,'steel',4.6);p.add(k&(R==y+2),-2);p.add(k&(p.X>x+3),-.9);p.r(x-6,y+2,1,1,'steel',7)
    p.put(p.line([(x+5,y+3),(x+4,y+8)],1),'wood',3.6);p.put(p.line([(x-6,y+4),(x-4,y+9)],1),'wood',3)                 # the chin strap, undone
def barrel(p,x,b,h=20,w=14):
    c=x+w/2-.5;k=np.zeros((p.h,p.w),bool)
    for i in range(h): r=w/2-1.4+1.6*np.sin(np.pi*(i+.5)/h);k|=(abs(p.X-c)<=r)&(p.Y==b-1-i)
    p.edge(k);p.put(k,'wood',3.2);u=(p.X-x);p.add(k&(u<w*.3),.9);p.add(k&(u>w*.68),-1.1);p.add(k&(u%4==0),-1)
    for y in(b-h+3,b-5): m=k&(p.Y>=y)&(p.Y<y+2);p.put(m,'steel',3.6);p.add(m&(u<w*.35),1.6);p.add(m&(u>w*.7),-1.2);p.put(m&(u==w//2),'steel',6)
    k=p.ell(c,b-h,w/2-1.6,1.8);p.edge(k);p.put(k,'dark',2.8);p.r(int(c),b-h//2-1,2,2,'dark',1.4)
def torch(p,x,y,b):
    """a pole with an iron basket, the coals showing between the bars. The flame itself is alive and drawn by the game"""
    k=p.box(x-1,y+7,3,b-y-7);p.edge(k);p.put(k,'wood',3);p.add(k&(p.X==x-1),1.2);p.add(k&(p.X==x+1),-1.1);p.r(x-1,b-9,3,2,'steel',3);p.r(x-3,b-2,7,2,'stone',3,True)
    k=p.poly([(x-5,y+1),(x+5,y+1),(x+3,y+7),(x-3,y+7)]);p.edge(k);p.put(k,'steel',2.6);p.glow(k&(p.Y>y+2)&(p.Y<y+6)&((p.X-x)%3!=0),'e8742c');p.glow(k&(p.Y>y+2)&(p.Y<y+4)&((p.X-x)%3!=0),'ffc060')
    k=p.box(x-5,y+1,11,2);p.edge(k);p.put(k,'steel',4.4);p.add(k&(p.Y==y+2),-1.4)
def tent(p,x,b,w,h,mat='dark',t=3.6,patch='red'):
    """hide stretched over poles: it sags between them, and has been mended more than once"""
    sag=lambda X:h*np.maximum(0,1-abs(X-x)/w)**1.18;k=(abs(p.X-x)<w)&(b-p.Y<=np.where(abs(p.X-x)<w,sag(p.X),0))&(p.Y<b)&~((p.Y>=b-2)&((p.X-x)%7==0));p.edge(k)
    p.put(k,mat,t);p.add(k&(p.X>x+(p.Y-b+h)*w/h*.2),-1.1);r=(p.X-x)/np.maximum(1,p.Y-b+h+4)*h/w;p.add(k&(abs(r*5-np.round(r*5))<.09),-1);p.add(k&(abs(r*5-np.round(r*5)-.16)<.07),.8);p.add(k&(p.Y>=b-4),-.7)
    top=np.zeros_like(k);top[1:]=k[:-1];p.add(k&~top&(p.X<x),1)
    o=p.poly([(x-10,b),(x-1,b-int(h*.62)),(x+9,b)]);p.put(o&(p.Y<b),'dark',.4);f=p.poly([(x-10,b-1),(x-1,b-int(h*.62)),(x-4,b-int(h*.3)),(x-16,b-4)]);p.edge(f&k);p.put(f&k,mat,t+1);p.r(x-12,b-int(h*.26),6,1,'plast',4.4)       # one flap tied back
    for s in(-1,1): beam(p,(x+s*7,b-h-10),(x-s*3,b-h+5),2,'wood',3.2)
    rope(p,x-2,b-h-3,5,3)
    for i,(u,v,z) in enumerate(((.42,.3,5),(.3,.5,4),(-.5,.24,5))): X,Y=int(x+w*u),int(b-h*v);m=p.box(X,Y,z,z);p.put(m,patch if i%2 else 'plast',3.6-i*.3);p.add(m&((p.X==X)|(p.Y==Y))&((p.X+p.Y)%2==0),1.6);p.add(m&((p.X==X+z-1)|(p.Y==Y+z-1)),-1)
    for s in(-1,1): X=x+s*(w+7);p.put(p.line([(x+s*int(w*.72),b-int(sag(x+w*.72))),(X,b-2)],1),'plast',3);p.r(X-1,b-4,2,4,'wood',3.4,True)
def dead_tree(p,x,b,h,mat='dark',t=2.6,seed=3):
    q=np.random.default_rng(seed);k=np.zeros((p.h,p.w),bool);hi=k.copy()
    def limb(x0,y0,an,l,w,n):
        nonlocal k,hi
        x1,y1=x0+np.sin(an)*l,y0-np.cos(an)*l*.9;m=p.line([(x0,y0),(x1,y1)],max(1,int(w)));k|=m
        if w>=2: hi|=p.line([(x0-w/2+.5,y0),(x1-w/2+.5,y1)],1)
        if n: [limb(x1,y1,an+s*q.uniform(.3,.75),l*q.uniform(.55,.78),w*.6,n-1) for s in(-1,1)]
    limb(x,b,.06,h*.34,7,4);k|=p.poly([(x-8,b),(x-3,b-10),(x+4,b-10),(x+9,b)]);k&=p.Y<=b;p.edge(k);p.put(k,mat,t);p.add(k&hi,1.3);p.add(k&(p.X>x+1)&(p.Y>b-h*.36),-.8);m=p.ell(x+1,b-16,1.8,3);p.put(m&k,'dark',.4);[p.add(k&p.box(x-3+i*3,b-12-i*4,1,5),-1) for i in range(3)]
def engine(p,x,b):
    """a siege engine that threw its last stone and was left where it stood; x is its middle"""
    beam(p,(x-34,b-8),(x+42,b-8),5,'wood',2.8)
    from plains import wheel
    beam(p,(x-22,b-10),(x-2,b-48),4,'wood',3);beam(p,(x+22,b-10),(x-2,b-48),4,'wood',2.6);beam(p,(x-13,b-26),(x+10,b-26),3,'wood',2.8)
    beam(p,(x-26,b-22),(x+64,b-76),4,'wood',3.4);[rope(p,int(x-26+90*u)-2,int(b-22-54*u)-3,5,6) for u in(.3,.62,.94)]
    p.put(p.line([(x+63,b-74),(x+68,b-56)],1),'plast',4.6);p.put(p.line([(x+65,b-75),(x+72,b-58)],1),'plast',3.4);k=p.poly([(x+66,b-57),(x+74,b-59),(x+72,b-53),(x+68,b-52)]);p.edge(k);p.put(k,'wood',4.2)                # an empty sling
    k=p.poly([(x-36,b-28),(x-17,b-28),(x-14,b-13),(x-39,b-13)]);p.edge(k);p.bricks(k,'stone',2.8,5,8,.5);p.slab(x-38,b-30,23,3,'steel',2.8);[p.r(x-34+i*7,b-29,1,1,'steel',5.6) for i in range(3)]                       # the counterweight, in an iron strap
    k=(p.X-x+2)**2+(p.Y-b+46)**2<=16;p.edge(k);p.put(k,'steel',3.4);p.r(x-3,b-47,2,2,'steel',6)
    for X in(x-26,x+32): wheel(p,X,b-6,7)
    for u,d in((30,3),(34,-2)): p.put(p.line([(x+u-22,b-12),(x+u-22+d,b-18)],1),'plast',5);p.r(x+u-23+d,b-20,2,2,'red',4)                     # arrows that found the frame
    p.r(x+14,b-5,8,5,'green',2.8);[p.r(x+13+i*2,b-8+i%2*2,1,5,'green',3.6+i%3*.5) for i in range(6)]
def thatch(p,k,t=2.6):
    p.edge(k);p.put(k,'gold',t);y0=np.nonzero(k)[0].min();p.add(k&((p.Y-y0)%7==6),-1.4);p.add(k&((p.Y-y0)%7==0),.8);p.add(k&((p.X*5+((p.Y-y0)//7)*3)%7==0),-.8);p.add(k&((p.X*3+p.Y)%11==0),.7)
def binding(p,x,y): rope(p,x-1,y,6,3)

def tall(back,front,W,H,up,P,gy,deck,bake,hung=False,top=None):
    """a room one storey and a half high: what is behind, the scaffolds (highest first, each standing on whatever is under it), what is in front. deck: the wood of the planks; top(s,x,y,w): what grows on them"""
    from film import Flat
    from PIL import Image
    im=Image.new("RGBA",(W,H+up));im.alpha_composite(back,(0,up));L=sorted(P["platforms"],key=lambda p:p[1])
    for x,y,w,*o in L:
        if o: continue                                                    # a roof or a wall top: painted already
        s=Flat(W,H+up,x+y);y0=y+up;rest=lambda a:min([q[1]+up for q in L if q[1]>y and q[0]<=a<=q[0]+q[2]]+[gy(a)+up]);n=max(2,round(w/62)+1);at=[round(x+5+i*(w-13)/(n-1)) for i in range(n)]
        if hung:
            for a in at:
                for b in range(0,y0,4): s.r(a+(b//4)%2,b,1,3,'steel',3.2)
            s.slab(x,y0,w,6,'dark',3.3);[s.add(s.box(a,y0+1,1,5),-1.8) for a in range(x+9,x+w,11)];[s.r(a-1,y0-1,2,8,'steel',4.4) for a in at]
        else:
            for a,b in zip(at,at[1:]):                                    # long legs are tied crosswise
                l=min(rest(a),rest(b+3))-y0
                for c in range(y0+22,y0+l-26,34): s.put(s.line([(a+2,c),(b+2,c+26)],2),'dark',2.2,True);s.put(s.line([(b+2,c),(a+2,c+26)],2),'dark',2.4,True)
            for i,a in enumerate(at): s.post(a,y0+4,4,rest(a+2)-y0-4,'dark',2.8);d=8 if i==len(at)-1 else -12;s.put(s.line([(a+2,y0+18),(a-d if d<0 else a-8,y0+6)],2),'dark',2.6,True)
            s.slab(x,y0,w,6,'wood',deck);[s.add(s.box(a,y0+1,1,5),-1.4) for a in range(x+9,x+w,11)];[binding(s,a,y0+7) for a in at]
            if top: top(s,x,y0,w)
        im.alpha_composite(bake(s))
    im.alpha_composite(front,(0,up));return im
