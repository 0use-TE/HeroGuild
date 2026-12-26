"""The gates between rooms: spirits, trinkets, gold, the lord, the merchant. One old stone arch for all; what tells them apart is the colour of the fires, the light they throw on the stone,
and what lies heaped at the foot and hangs on the frame. gate_<kind>: 11 frames of 88x66 (shut, two as the fires catch, eight burning), floor on row 62, middle on column 44"""
import numpy as np
from film import Flat
from PIL import Image
W_,H_,c,b=88,66,44,62;top=b-31
FIRE=dict(stone=("16305c","2c78c8","58b8f8","b4ecff","ffffff"),gear=("3c1458","8c34c0","c868f0","f0b4ff","ffffff"),gold=("6c1c10","d85018","fc9428","fcd85c","fffbe4"),
 boss=("38060e","980c1c","ec2834","ff8c74","fff0dc"),shop=("0a2c26","128460","34d890","b4ffcc","ffffff"))
TINT=dict(stone=(.62,1.0,1.6),gear=(1.25,.78,1.6),gold=(1.5,1.02,.62),boss=(1.65,.66,.62),shop=(.74,1.42,.92))
def flame(p,x,y,t,cols,h=19,w=5.4,ph=0):
    X,Y=p.X,p.Y;T=t+ph;v=(y-Y)/float(h);ok=(v>=0)&(v<=1.05);vv=np.clip(v,0,1)
    sway=np.sin(vv*4.2-T*6.283)*vv*2;prof=np.minimum(1,.62+vv*2.2)*(1-vv)**.85
    for i,(col,s,hh) in enumerate(zip(cols,(1.12,.98,.74,.5,.27),(1,.97,.76,.55,.34))):
        q=np.clip(v/hh,0,1);k=ok&(v<=hh)&(abs(X-x-sway*(.6+.4*hh))<=w*s*np.minimum(1,.62+q*2.2)*(1-q)**.85+.15)
        p.glow(k,col)
    e=(T%1);r=2*(1-e);ex=x+np.sin(e*5+ph*6)*2;ey=y-h-1-e*7
    if e<.8: p.glow(p.ell(ex,ey,r+.4,r+.8),cols[1]);p.glow(p.ell(ex,ey,max(.2,r-.6),max(.2,r-.2)),cols[3])
def brazier(p,x,on,t,cols,ph):
    X,Y=p.X,p.Y
    for s in(-1,1): k=p.poly([(x+s*2,b-8),(x+s*3,b-8),(x+s*5,b-1),(x+s*4,b-1)]);p.edge(k);p.put(k,'steel',3.6)
    if on: flame(p,x,b-12,t,cols,ph=ph)
    k=p.poly([(x-6,b-12),(x+6,b-12),(x+4,b-8),(x-4,b-8)]);p.edge(k&(Y>=b-12));p.put(k,'steel',3.4);p.add(k&(X<x-2),1);p.add(k&(X>x+3),-1);p.slab(x-7,b-13,15,2,'steel',4.6)
    if on: p.glow(p.box(x-5,b-14,11,1),cols[2]);p.glow(p.box(x-2,b-14,5,1),cols[4])
def helm(p,x,y,f=1):
    X,Y=p.X,p.Y;k=(p.ell(x,y-5,4.4,4.4)&(Y<=y-5))|p.poly([(x-4,y-5),(x+4,y-5),(x+3,y),(x-3,y)]);p.edge(k);p.put(k,'steel',4.8);p.add(k&(X<x-1),1.2);p.add(k&(X>x+2),-1.2);p.add(k&(Y==y),-1)
    p.put(k&(X==x+f),'gold',5);p.put(p.box(x+f-2,y-5,2,2)|p.box(x+f+1,y-5,2,2),'dark',.2)
def sword(p,x,y,h,lean):
    X,Y=p.X,p.Y;x2=x+lean;k=p.line([(x,y),(x2,y-h)],2);p.edge(k);p.put(k,'steel',6);u=x+(y-Y)*lean/h;p.add(k&(X>u),-1.8);p.add(k&(X<u-.6),.8)
    g=p.line([(x2-3,y-h+1),(x2+4,y-h)],1);p.edge(g);p.put(g,'gold',4.8);k=p.line([(x2,y-h-2),(x2+lean*.18,y-h-4)],1);p.edge(k);p.put(k,'wood',3.4);m=p.ell(x2+lean*.2,y-h-6,1.2,1.2);p.edge(m);p.put(m,'gold',5.6)
def coins(p,x0,x1,h,seed,skew=0):
    q=np.random.default_rng(seed);X,Y=p.X,p.Y;m=(x0+x1)/2+skew;r=(x1-x0)/2.;k=(X>=x0)&(X<=x1)&(Y>=b-np.round(h*np.clip(1-(abs(X-m)/r)**1.5,0,1)+1))&(Y<b);p.edge(k);p.put(k,'gold',3.6);ys,xs=np.nonzero(k)
    for _ in range(int(k.sum()//4)):
        i=q.integers(len(ys));p.put(p.box(xs[i]-1,ys[i]+1,3,1)&k,'gold',2);p.put(p.box(xs[i]-1,ys[i],3,1)&k,'gold',5.4+q.integers(0,3)*.7)
def stack(p,x,n,y=b-1):
    for i in range(n): o=(i*7%3)-1 if i>1 else 0;p.r(x+o,y-i*2-1,5,2,'gold',4.8,i==0 or True);p.r(x+o,y-i*2-1,5,1,'gold',6.4);p.r(x+o,y-i*2,5,1,'gold',3)
def sack(p,x,y,r,open_=False):
    X,Y=p.X,p.Y;k=p.ell(x,y-r,r+.5,r)|p.box(x-r+1,y-r,2*r-1,r);k&=Y<=y;p.edge(k);p.put(k,'plast',3.6);p.add(k&(X<x-r*.3),.9);p.add(k&(X>x+r*.45),-1.1);p.add(k&(Y>y-2),-.8)
    n=p.box(x-2,y-2*r-1,5,3);p.edge(n);p.put(n,'plast',4);p.slab(x-2,y-2*r+1,5,2,'red',4.4);t=p.poly([(x-4,y-2*r-4),(x+4,y-2*r-4),(x+2,y-2*r-1),(x-2,y-2*r-1)]);p.edge(t);p.put(t,'plast',4.8)
    if r>5: m=p.ell(x,y-r+1,2.9,2.9);p.edge(m);p.put(m,'gold',5.4);p.put(p.box(x,y-r,1,3),'gold',2)
def gem(p,x,y,r,mat):
    X,Y=p.X,p.Y;k=(abs(X-x)+abs(Y-y)*1.1)<=r;p.edge(k);p.put(k,mat,4.6);p.add(k&(X<x)&(Y<=y),1.8);p.add(k&(X>x)&(Y>y),-1.3)
def crystal(p,x,y,h,w,lean,mat='violet'):
    X,Y=p.X,p.Y;k=p.poly([(x-w,y),(x+w,y),(x+w+lean,y-h+w+1),(x+lean,y-h),(x-w+lean,y-h+w+1)]);p.edge(k);p.put(k,mat,4.4);u=x+(y-Y)*lean/h;p.add(k&(X<u-w*.3),1.7);p.add(k&(X>u+w*.4),-1.3)
def chest(p,x,y,w,h,opened):
    X,Y=p.X,p.Y
    if opened:
        k=p.poly([(x,y-h),(x+w-1,y-h),(x+w,y-h-7),(x+w-3,y-h-9),(x+2,y-h-9),(x-1,y-h-7)]);p.edge(k);p.put(k,'red',2.6);p.put(k&(Y<=y-h-8),'gold',5);p.put(k&((X<=x)|(X>=x+w-1)),'gold',4.4)
        for i,m in enumerate(('green','violet','gold','red','blue')): gem(p,x+2+i*(w-4)/4.,y-h-1-(i%2)*2-(i==2),2.6,m)
    else: k=(p.ell(x+w/2-.5,y-h,w/2.,6)&(Y<=y-h));p.edge(k);p.put(k,'wood',4.4);p.add(k&(Y<y-h-3),.8);p.put(k&((abs(X-x-3)<1)|(abs(X-x-w+4)<1)),'gold',5)
    k=p.box(x,y-h,w,h);p.edge(k);p.planks(k,'wood',3.8,4,False);p.put(k&((X<x+2)|(X>=x+w-2)|(Y<y-h+2)),'gold',4.6);p.add(k&(X>=x+w-2),-1);p.r(x+w//2-2,y-h,4,4,'gold',6,True);p.put(p.box(x+w//2,y-h+1,1,2),'dark',.4)
def necklace(p,x0,x1,y,d,mat):
    X,Y=p.X,p.Y
    for x in range(x0,x1+1):
        u=(x-x0)/float(x1-x0)*2-1;yy=int(round(y+d*(1-u*u)));m=p.box(x,yy,1,2);p.edge(m);
    for x in range(x0,x1+1):
        u=(x-x0)/float(x1-x0)*2-1;yy=int(round(y+d*(1-u*u)));p.put(p.box(x,yy,1,2),'gold',6 if x%2 else 4)
    gem(p,(x0+x1)//2,y+d+4,3.4,mat)
def skull(p,x,y,r=4,f=0,lit=None):
    X,Y=p.X,p.Y;j=r-2;k=p.ell(x,y-r-1,r+.4,r-.2)|p.box(x-j,y-3,2*j+1,3);p.edge(k);p.put(k,'plast',5.4);p.add(k&(X>x+r*.5),-1.2);p.add(k&(Y<y-2*r+2),.7);p.add(k&(Y==y-1),-.7)
    for s in(-1,1):
        m=p.box(x+f+(1 if s>0 else -2),y-r-1,2,3 if r>4 else 2);p.put(m,'dark',.1)
        if lit: p.glow(p.box(x+f+(1 if s>0 else -1),y-r,1,1),lit)
    for i in range(-j+1,j+1,2): p.put(p.box(x+i,y-2,1,2),'dark',.8)
def bone(p,x,y,w):
    k=p.box(x,y-1,w,2);e=p.box(x-1,y-2,2,2)|p.box(x-1,y,2,2)|p.box(x+w-1,y-2,2,2)|p.box(x+w-1,y,2,2);p.edge(k|e);p.put(k|e,'plast',5);p.add((k|e)&(p.Y>=y),-1.3)
def stake(p,x,h,w=5,t=3.6):
    X,Y=p.X,p.Y;y=b-h;k=p.box(x,y+5,w,h-5)|((abs(X-x-w//2)<=(Y-y)*.5)&(Y>=y)&(Y<y+5));p.edge(k);p.put(k,'wood',t);p.add(k&(X==x),1.1);p.add(k&(X>=x+w-2),-1);p.put(k&(Y<y+5),'wood',t+1.6);p.add(k&(Y<y+5)&(X>x+w//2),-1)
def rag(p,x,y,w,h,t,ph):
    X,Y=p.X,p.Y;q=X-x;wob=np.round(np.sin(q*.7-t*6.283+ph)*.7*np.clip((Y-y)/h,0,1));k=(q>=0)&(q<w)&(Y>=y)&(Y+wob<y+h-((q.astype(int)*7)%5));p.edge(k);p.put(k,'red',3.8);p.add(k&(q%4==0),-1);p.add(k&(q==1),.9);p.slab(x-1,y-1,w+2,2,'gold',4)
def crate(p,x,y,w,h):
    k=p.box(x,y-h,w,h);p.edge(k);p.planks(k,'wood',4,4,False);f=k&((p.X<x+2)|(p.X>=x+w-2)|(p.Y<y-h+2)|(p.Y>=y-2));p.put(f,'wood',5);p.add(f&((p.X==x+w-1)|(p.Y==y-1)),-1.5)
def flask(p,x,y,mat,r=3):
    X,Y=p.X,p.Y;k=p.ell(x,y-r,r+.3,r)|p.box(x-1,y-2*r-2,3,4);p.edge(k);p.put(k,mat,4.8);p.add(k&(X>x+1),-1.2);p.put(p.box(x-1,y-r-1,1,2),mat,7);p.put(p.box(x-1,y-2*r-1,3,1),'steel',6);p.r(x-1,y-2*r-3,3,2,'wood',5,True)
def awning(p,t):
    """the merchant's red and white cloth over the arch; its hem stirs"""
    X,Y=p.X,p.Y;y=top-19;u=(Y-y)/9.;half=15+np.clip(u,0,1)*7;hem=9+np.round(np.sin(X*.4-t*6.283)*.6)
    i=((X-c)/(half+.01)*4.5+20.5).astype(int);k=(abs(X-c)<=half)&(Y>=y)&(Y<y+hem);sc=(abs(X-c)<=21)&(Y>=y+hem)&(Y<y+hem+2+((X-c+60)%5<3)*1);k|=sc
    p.edge(k);p.put(k,'plast',6);p.put(k&(i%2==0),'red',4.4);p.add(k&(Y<y+2),.8);p.add(k&(Y>=y+8),-1);p.add(sc,-.6);p.slab(c-16,y-2,33,2,'wood',4.4)
def gate(kind,o,t=0):
    """o: 0 shut and dark, 1 ajar as the fires catch, 2 open"""
    p=Flat(W_,H_,9);X,Y=p.X,p.Y;cols=FIRE[kind];on=o>0
    hole=(p.ell(c,top,9.6,9.6)&(Y<=top))|((abs(X-c)<=9)&(Y>top)&(Y<b-4))
    # ---- what stands behind the pillars
    if kind=='stone':
        for s,h in((-1,38),(1,43)):
            x=c+s*33;y=b-h;p.post(x,y,2,h,'wood',3.6);k=(abs(X-x-.5)<=.6+(Y-y+7)*.4)&(Y>=y-7)&(Y<y);p.edge(k);p.put(k,'steel',6);p.add(k&(X>x),-1.6)
            q=(X-x-(s<0))*(-s);w=10;wob=np.round(np.sin(q*.7-t*6.283)*.7*(q/w));k=(q>=1)&(q<=w)&(Y-wob>=y+3)&(Y-wob<y+19-((q.astype(int)*5)%7)*.6);p.edge(k);p.put(k,'blue',3.8);p.add(k&(np.sin(q*.7-t*6.283)>.4),.9);p.add(k&(np.sin(q*.7-t*6.283)<-.5),-.8)
            m=k&((q.astype(int)==5)&(Y>y+5)&(Y<y+14)|(abs(q-5)<2.5)&(Y==y+8));p.put(m,'gold',5)
    if kind=='gear':
        for s in(-1,1): crystal(p,c+s*28,b-6,26,3,s*5);crystal(p,c+s*22,b-6,33,3,s*3);crystal(p,c+s*34,b-5,17,2.6,s*5)
    if kind=='gold':
        p.post(c-36,b-18,11,18,'wood',3.8);[p.slab(c-37,y,13,2,'steel',3.8) for y in(b-17,b-10)];q=np.random.default_rng(4);k=p.ell(c-31,b-19,5.4,3.4)&(Y<b-18);p.edge(k);p.put(k,'gold',4.6);[p.put(p.box(c-35+q.integers(0,8),b-22+q.integers(0,3),2,1)&k,'gold',6.6) for _ in range(6)]
    if kind=='boss':
        for s in(-1,1):
            for i,(e,h) in enumerate(((22,30),(27,37),(32,28),(37,34),(41,22))): stake(p,c+s*e-2+(s>0),h+(2 if s>0 and i%2 else 0),4,3.4+(i%2)*.5)
            for y in(b-18,b-9): k=p.box(min(c+s*20,c+s*42),y,23,2);p.edge(k);p.put(k,'plast',3.4);p.add(k&(X%4==0),-1.6)
        skull(p,c-27,b-36,4,1,cols[3] if on else None);skull(p,c+27,b-38,4,-1,cols[3] if on else None)
    if kind=='shop':
        crate(p,c-42,b-1,14,10);crate(p,c-39,b-12,11,8);flask(p,c-36,b-21,'red',2);flask(p,c-31,b-21,'blue',2)
        p.post(c+37,b-41,2,41,'wood',3.8);p.slab(c+25,b-39,17,2,'wood',4.4)
        for x in(c+27,c+34): p.put(p.box(x,b-37,1,3),'steel',5)
        k=p.box(c+24,b-34,13,12);p.edge(k);p.put(k,'wood',4.6);p.add(k&((X==c+24)|(Y==b-34)),1.2);p.add(k&((X==c+36)|(Y==b-23)),-1.4);flask(p,c+30,b-24,'green',3)
    # ---- the old stone arch
    for s in(-1,1):
        x=c+s*13-3;k=p.box(x,top+3,7,b-5-top-3);p.edge(k);p.put(k,'stone',3.6)
        for i,y in enumerate(range(top+3,b-5,6)): p.add(k&(Y==y),1);p.add(k&(Y==y+5),-1.5);p.add(k&(X==x+(2 if i%2 else 4))&(Y>=y)&(Y<y+6),-1.3)
        p.add(k&(X==x),1.2);p.add(k&(X>=x+5),-1.1);p.slab(x-1,b-8,9,4,'stone',4);p.slab(x-1,top,9,3,'stone',4.8)
    a=np.degrees(np.arctan2(top-Y,X-c));r=np.hypot(X-c,Y-top);k=(r<=16.6)&(r>9.4)&(Y<top);p.edge(k);w=np.floor((a+12)/24.);p.put(k,'stone',3.7+np.where(w%2==0,.5,-.1));f=((a+12)%24.);p.add(k&(f*r/57.3<1.05),-1.7);p.add(k&(r>15.4),1.1);p.add(k&(r<10.6),-1.2);p.add(k&(X>c+7),-.7)
    k=p.poly([(c-4,top-19),(c+4,top-19),(c+3,top-9),(c-3,top-9)]);p.edge(k);p.put(k,'stone',5);p.add(k&(X<c-1),1);p.add(k&(X>c+1),-1.2)
    p.slab(c-18,b-4,37,2,'stone',4.6);p.slab(c-21,b-2,43,3,'stone',4)
    # ---- the doorway: black, with the leaves folded back
    p.edge(hole);p.put(hole,'dark',0)
    if o:
        for s in(-1,1):
            w=3 if o==2 else 6;k=hole&((X-c)*s>9-w);p.put(k,'wood',1.8);p.add(k&((X-c)*s==9-w+1),1.2)
            for y in(top-1,b-15): p.put(k&(Y>=y)&(Y<y+2),'steel',2.6)
        i=hole&(abs(X-c)<(7 if o==2 else 4));p.glow(i,'08060c');p.glow(i&(Y>=b-6),cols[0]);p.glow(i&(Y>=b-5),cols[1])
    else:
        k=hole;p.planks(k,'wood',3,4);p.add(k&(X<c-5),.5);p.add(k&(X>c+5),-.7);p.add(k&(Y<top-6),-1);p.put(k&(X==c),'dark',0)
        for y in(top-1,b-15): m=k&(Y>=y)&(Y<y+3);p.put(m,'steel',3.2);p.add(m&(Y==y),1.6);p.add(m&(Y==y+2),-1.4);[p.r(x,y+1,1,1,'steel',7) for x in(c-7,c-4,c+4,c+7)];p.put(m&(X==c),'dark',0)
        for s in(-1,1): m=p.ell(c+s*3,b-20,1.6,2.2)&~p.box(c+s*3,b-21,1,2);p.put(m,'gold',5)
    # ---- ivy
    for x,y,n in((c-19,top-9,12),(c-14,top-14,6),(c+12,top-9,7),(c+17,top-3,10)):
        for i in range(n): xx=x+int(round(np.sin(i*.9+x)*1.3));m=p.box(xx,y+i*2,2,2);p.edge(m&(i%2==0));p.put(m,'green',3+(i*7%5)*.55)
    for i in range(10): an=np.radians(60+i*7);m=p.box(int(c+17*np.cos(an)),int(top-17*np.sin(an))-(i%2),3,2);p.edge(m&(i%3!=0));p.put(m,'green',3+(i*7%5)*.55)
    # ---- what hangs on the frame and lies at its feet, fires in among it
    if kind=='stone': helm(p,c-14,top-1,1);sword(p,c-38,b-1,17,-2);sword(p,c+29,b-1,22,3)
    if kind=='gear': necklace(p,c-18,c-9,top+3,4,'red');necklace(p,c+9,c+18,top+3,6,'green');chest(p,c+28,b-1,14,8,False)
    if kind=='gold': sack(p,c+34,b-1,6);coins(p,c-43,c-22,5,2,-3)
    if kind=='boss':
        rag(p,c-17,top+4,7,17,t,0);rag(p,c+11,top+4,7,17,t,2);y=13
        for s in(-1,1): k=p.poly([(c+s*4,y),(c+s*10,y-1),(c+s*15,y-10),(c+s*16,y-3),(c+s*12,y+4),(c+s*5,y+5)]);p.edge(k);p.put(k,'plast',4.6);p.add(k&(Y>y),-1.3);p.add(k&(Y<y-6),1)
        k=p.ell(c,y,6.4,5.6)|p.box(c-4,y+3,9,5);p.edge(k);p.put(k,'plast',5.8);p.add(k&(X>c+2),-1.2);p.add(k&(Y<y-3),.8);p.add(k&(Y>y+5),-.7)
        for s in(-1,1):
            m=p.box(c+(2 if s>0 else -4),y,3,3);p.put(m,'dark',0)
            if on: p.glow(p.box(c+(2 if s>0 else -3),y+1,2,1),cols[2]);p.glow(p.box(c+s*2,y+1,1,1),cols[4])
        p.put(p.box(c,y+3,1,2),'dark',.6);[p.put(p.box(x,y+6,1,2),'dark',.6) for x in(c-2,c,c+2)]
    if kind=='shop': awning(p,t);k=p.box(c+32,b-14,10,13);p.edge(k);p.planks(k,'wood',4,4);p.add(k&(X>c+38),-1);[p.slab(c+31,y,12,2,'steel',4) for y in(b-13,b-5)]
    for s in(-1,1): brazier(p,c+s*23,on,t,cols,0 if s<0 else .45)
    if kind=='stone':
        helm(p,c-32,b-1,1);helm(p,c+35,b-1,-1)
        k=p.ell(c+16,b-6,4.8,5.6);p.edge(k);p.put(k,'gold',4.8);i=p.ell(c+16,b-6,3.4,4.2);p.put(i,'blue',4.2);p.add(i&(X<c+15),1);p.add(i&(X>c+17),-1);p.put(i&((X==c+16)|(Y==b-7)),'steel',6.4)
    if kind=='gear': chest(p,c-42,b-1,15,7,True);gem(p,c-15,b-2,2.6,'red');gem(p,c-20,b-2,2,'blue');gem(p,c+15,b-2,2.6,'green');gem(p,c+20,b-2,2,'violet')
    if kind=='gold': coins(p,c+17,c+38,5,3,2);stack(p,c-18,4);stack(p,c+13,5);sack(p,c-37,b-1,5)
    if kind=='boss': skull(p,c-34,b-1,4,1);skull(p,c-40,b-1,3,0);skull(p,c-15,b-1,3,0);skull(p,c+15,b-1,3,0);skull(p,c+35,b-1,4,-1);bone(p,c-30,b-2,6);sword(p,c+30,b-1,15,2)
    if kind=='shop': flask(p,c-16,b-1,'red',2);sack(p,c-30,b-1,4);flask(p,c+15,b-1,'blue',2);flask(p,c+20,b-1,'gold',2);sack(p,c+29,b-1,4)
    L=[(c+s*23,b-18,30,.62,1.25) for s in(-1,1)] if on else ()
    return p.bake(L,-.25 if on else 0,(.86,.86,.95),TINT[kind],4)
def everything():
    O={}
    for k in FIRE:
        F=[gate(k,0)]+[gate(k,1,i/8) for i in(0,1)]+[gate(k,2,i/8) for i in range(8)];s=Image.new("RGBA",(W_*len(F),H_))
        for i,f in enumerate(F): s.paste(f,(i*W_,0))
        O["gate_"+k]=s
    return O
