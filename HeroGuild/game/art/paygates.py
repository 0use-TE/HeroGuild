"""The gates between rooms: spirits, trinkets, gold, the lord, the merchant. One old stone arch for all; what tells them apart is the colour of the fires, the light they throw on the stone,
and what lies heaped at the foot and hangs on the frame. gate_<kind>: 11 frames of 116x84 (shut, two as the fires catch, eight burning), floor on row 80, middle on column 58"""
import numpy as np
from film import Flat
from PIL import Image
W_,H_,c,b=116,84,58,80;top=b-42
FIRE=dict(stone=("16305c","2c78c8","58b8f8","b4ecff","ffffff"),gear=("3c1458","8c34c0","c868f0","f0b4ff","ffffff"),gold=("6c1c10","d85018","fc9428","fcd85c","fffbe4"),
 boss=("38060e","980c1c","ec2834","ff8c74","fff0dc"),shop=("0a2c26","128460","34d890","b4ffcc","ffffff"))
TINT=dict(stone=(.62,1.0,1.6),gear=(1.25,.78,1.6),gold=(1.5,1.02,.62),boss=(1.65,.66,.62),shop=(.74,1.42,.92))
def flame(p,x,y,t,cols,h=26,w=7.2,ph=0):
    X,Y=p.X,p.Y;T=t+ph;v=(y-Y)/float(h);ok=(v>=0)&(v<=1.05);vv=np.clip(v,0,1)
    sway=np.sin(vv*4.2-T*6.283)*vv*2.6;prof=np.minimum(1,.62+vv*2.2)*(1-vv)**.85
    for i,(col,s,hh) in enumerate(zip(cols,(1.12,.98,.74,.5,.27),(1,.97,.76,.55,.34))):
        q=np.clip(v/hh,0,1);k=ok&(v<=hh)&(abs(X-x-sway*(.6+.4*hh))<=w*s*np.minimum(1,.62+q*2.2)*(1-q)**.85+.15)
        p.glow(k,col)
    e=(T%1);r=2.6*(1-e);ex=x+np.sin(e*5+ph*6)*2;ey=y-h-1-e*7
    if e<.8: p.glow(p.ell(ex,ey,r+.4,r+.8),cols[1]);p.glow(p.ell(ex,ey,max(.2,r-.6),max(.2,r-.2)),cols[3])
def brazier(p,x,on,t,cols,ph):
    X,Y=p.X,p.Y
    for s in(-1,1): k=p.line([(x+s*4,b-10),(x-s*4,b-1)],2);p.edge(k);p.put(k,'steel',3)
    if on: flame(p,x,b-15,t,cols,ph=ph)
    k=p.poly([(x-8,b-16),(x+8,b-16),(x+6,b-10),(x-6,b-10)]);p.edge(k&(Y>=b-16));p.put(k,'steel',3.4);p.add(k&(X<x-3),1);p.add(k&(X>x+4),-1);p.slab(x-9,b-17,19,3,'steel',4.6)
    if on: p.glow(p.box(x-6,b-18,13,1),cols[2]);p.glow(p.box(x-3,b-18,7,1),cols[4])
def helm(p,x,y,f=1,gold=False):
    X,Y=p.X,p.Y;k=(p.ell(x,y-6,5.4,5.4)&(Y<=y-6))|p.poly([(x-5,y-6),(x+5,y-6),(x+4,y),(x-4,y)]);p.edge(k);p.put(k,'steel',4.8);p.add(k&(X<x-2),1.2);p.add(k&(X>x+2),-1.2);p.add(k&(Y==y),-1)
    p.put(k&(X==x+f),'gold',5);p.put(p.box(x+f-3,y-6,3,2)|p.box(x+f+1,y-6,3,2),'dark',.2);p.put(p.box(x+f-2,y-2,1,1)|p.box(x+f+2,y-2,1,1),'dark',.4)
def sword(p,x,y,h,lean):
    X,Y=p.X,p.Y;x2=x+lean;k=p.line([(x,y),(x2,y-h)],3);p.edge(k);p.put(k,'steel',6);u=x+(y-Y)*lean/h;p.add(k&(X>u),-1.8);p.add(k&(X<u-.6),.8)
    g=p.line([(x2-5,y-h+1),(x2+5,y-h-1)],2);p.edge(g);p.put(g,'gold',4.8);k=p.line([(x2,y-h-2),(x2+lean*.18,y-h-7)],2);p.edge(k);p.put(k,'wood',3.4);m=p.ell(x2+lean*.2,y-h-9,1.6,1.6);p.edge(m);p.put(m,'gold',5.6)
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
    X,Y=p.X,p.Y;y=top-24;u=(Y-y)/12.;half=20+np.clip(u,0,1)*8;hem=12+np.round(np.sin(X*.35-t*6.283)*.6)
    i=((X-c)/(half+.01)*4.5+20.5).astype(int);k=(abs(X-c)<=half)&(Y>=y)&(Y<y+hem);sc=(abs(X-c)<=27)&(Y>=y+hem)&(Y<y+hem+3+((X-c+60)%6<4)*1);k|=sc
    p.edge(k);p.put(k,'plast',6);p.put(k&(i%2==0),'red',4.4);p.add(k&(Y<y+3),.8);p.add(k&(Y>=y+10),-1);p.add(sc,-.6);p.slab(c-21,y-3,43,3,'wood',4.4)
def gate(kind,o,t=0):
    """o: 0 shut and dark, 1 ajar as the fires catch, 2 open"""
    p=Flat(W_,H_,9);X,Y=p.X,p.Y;cols=FIRE[kind];on=o>0
    hole=(p.ell(c,top,12.6,12.6)&(Y<=top))|((abs(X-c)<=12)&(Y>top)&(Y<b-5))
    # ---- what stands behind the pillars
    if kind=='stone':
        for s,h in((-1,50),(1,56)):
            x=c+s*44;p.post(x,b-h,2,h,'wood',3.6);k=p.poly([(x-1,b-h-7),(x+3,b-h),(x-2,b-h)]);k|=(abs(X-x-.5)<=2.5-(b-h-Y)*.35)&(Y<b-h)&(Y>b-h-8);p.edge(k);p.put(k,'steel',6);p.add(k&(X>x),-1.6)
            q=(X-x)*(-s);w=13;k=(q>=(1 if s>0 else 0)+0)&(q<=w)&(Y>=b-h+4)&(Y<b-h+25-((q*5)%7)*.9-abs(q-w/2)*.3);
            wob=np.round(np.sin(q*.55-t*6.283)*.8*(q/w));k=(q>=1)&(q<=w)&(Y-wob>=b-h+4)&(Y-wob<b-h+24-((q.astype(int)*5)%7)*.8);p.edge(k);p.put(k,'blue',3.8);p.add(k&(np.sin(q*.55-t*6.283)>.4),.9);p.add(k&(np.sin(q*.55-t*6.283)<-.5),-.8);m=k&((abs(q-6.5)<1)&(Y>b-h+7)&(Y<b-h+18)|(abs(q-6.5)<3.5)&(abs(Y-(b-h+11))<1));p.put(m,'gold',5)
    if kind=='gear':
        for s in(-1,1):
            crystal(p,c+s*37,b-8,34,4,s*7);crystal(p,c+s*30,b-8,42,3.4,s*4);crystal(p,c+s*44,b-6,22,3.4,s*7)
    if kind=='gold':
        p.post(c-46,b-24,13,24,'wood',3.8);[p.slab(c-47,y,15,2,'steel',3.8) for y in(b-22,b-13)];q=np.random.default_rng(4);k=p.ell(c-40,b-25,6.5,4)&(Y<b-24);p.edge(k);p.put(k,'gold',4.6);[p.put(p.box(c-45+q.integers(0,10),b-28+q.integers(0,4),2,1)&k,'gold',6.6) for _ in range(9)]
    if kind=='boss':
        for s in(-1,1):
            for i,(d,h) in enumerate(((30,40),(36,50),(42,38),(48,45),(54,30))): stake(p,c+s*d-2-(s<0),h+(3 if s>0 and i%2 else 0),5,3.4+(i%2)*.5)
            for y in(b-24,b-12): k=p.box(min(c+s*28,c+s*57),y,29,2);p.edge(k);p.put(k,'plast',3.4);p.add(k&(X%4==0),-1.6)
        skull(p,c-37,b-49,5,1,cols[3] if on else None);skull(p,c+36,b-52,5,-1,cols[3] if on else None)
    if kind=='shop':
        crate(p,c-55,b-1,18,14);crate(p,c-51,b-16,14,11);flask(p,c-47,b-28,'red');flask(p,c-41,b-28,'blue',2)
        p.post(c+48,b-52,3,52,'wood',3.8);p.slab(c+34,b-50,21,3,'wood',4.4)
        for x in(c+36,c+44): p.put(p.box(x,b-47,1,4),'steel',5)
        k=p.box(c+32,b-43,17,15);p.edge(k);p.put(k,'wood',4.6);p.add(k&((X==c+32)|(Y==b-43)),1.2);p.add(k&((X==c+48)|(Y==b-29)),-1.4);flask(p,c+40,b-30,'green',3)
    # ---- the old stone arch, as it was
    for s in(-1,1):
        x=c+s*17-4;k=p.box(x,top+3,9,b-6-top-3);p.edge(k);p.put(k,'stone',3.6)
        for i,y in enumerate(range(top+3,b-6,7)): p.add(k&(Y==y),1);p.add(k&(Y==y+6),-1.5);p.add(k&(X==x+(3 if i%2 else 6))&(Y>=y)&(Y<y+7),-1.3)
        p.add(k&(X==x),1.2);p.add(k&(X>=x+7),-1.1);k=p.box(x,top+8+s*4,3,2)|p.box(x+4,b-18-s*3,3,1);p.add(k,-1.1);p.slab(x-2,b-10,13,5,'stone',4);p.slab(x-2,top,13,4,'stone',4.8)
    a=np.degrees(np.arctan2(top-Y,X-c));r=np.hypot(X-c,Y-top);k=(r<=21.6)&(r>12.4)&(Y<top);p.edge(k);w=np.floor((a+10)/20.);p.put(k,'stone',3.7+np.where(w%2==0,.5,-.1));f=((a+10)%20.);p.add(k&(f*r/57.3<1.05),-1.7);p.add(k&(r>20.3),1.1);p.add(k&(r<13.6),-1.2);p.add(k&(X>c+9),-.7)
    k=p.poly([(c-5,top-25),(c+5,top-25),(c+4,top-12),(c-4,top-12)]);p.edge(k);p.put(k,'stone',5);p.add(k&(X<c-2),1);p.add(k&(X>c+2),-1.2)
    p.slab(c-24,b-5,49,3,'stone',4.6);p.slab(c-28,b-2,57,3,'stone',4)
    # ---- the doorway: black, with the leaves folded back
    p.edge(hole);p.put(hole,'dark',0)
    if o:
        for s in(-1,1):
            w=4 if o==2 else 8;k=hole&((X-c)*s>12-w);p.put(k,'wood',1.8);p.add(k&((X-c)*s==12-w+1),1.2)
            for y in(top-1,b-19): p.put(k&(Y>=y)&(Y<y+3),'steel',2.4)
        i=hole&(abs(X-c)<(9 if o==2 else 5));p.glow(i,'08060c');p.glow(i&(Y>=b-8),cols[0]);p.glow(i&(Y>=b-6),cols[1])
    else:
        k=hole;p.planks(k,'wood',3,5);p.add(k&(X<c-7),.5);p.add(k&(X>c+6),-.7);p.add(k&(Y<top-8),-1);p.put(k&(X==c),'dark',0)
        for y in(top-1,b-19): m=k&(Y>=y)&(Y<y+4);p.put(m,'steel',3.2);p.add(m&(Y==y),1.6);p.add(m&(Y==y+3),-1.4);[p.r(x,y+1,1,1,'steel',7) for x in(c-10,c-6,c-3,c+3,c+6,c+10)];p.put(m&(X==c),'dark',0)
        for s in(-1,1): m=p.ell(c+s*4,b-26,2.4,2.8)&~p.ell(c+s*4,b-26.4,1.1,1.5);p.edge(m&(Y>b-26));p.put(m,'gold',4.6)
    # ---- ivy, now over the arch as well
    for x,y,n in((c-24,top-13,16),(c-18,top-18,8),(c+15,top-12,9),(c+22,top-5,13)):
        for i in range(n): xx=x+int(round(np.sin(i*.9+x)*1.6));m=p.box(xx,y+i*2,2+(i%2),2);p.edge(m&(i%2==0));p.put(m,'green',3+(i*7%5)*.55)
    for i in range(12): an=np.radians(62+i*6);m=p.box(int(c+22*np.cos(an)),int(top-22*np.sin(an))-(i%2),3,2);p.edge(m&(i%3!=0));p.put(m,'green',3+(i*7%5)*.55)
    # ---- what hangs on the frame and lies at its feet, fires in among it
    if kind=='stone': helm(p,c-19,top-1,1);sword(p,c-47,b-1,24,-3);sword(p,c+37,b-1,30,4)
    if kind=='gear': necklace(p,c-24,c-13,top+3,7,'red');necklace(p,c+13,c+24,top+3,9,'green');chest(p,c+38,b-1,17,10,False)
    if kind=='gold': sack(p,c+44,b-1,8);coins(p,c-57,c-30,7,2,-4)
    if kind=='boss':
        rag(p,c-23,top+5,8,24,t,0);rag(p,c+15,top+5,8,24,t,2)
        for s in(-1,1): k=p.poly([(c+s*5,16),(c+s*13,15),(c+s*20,4),(c+s*21,12),(c+s*15,21),(c+s*6,22)]);p.edge(k);p.put(k,'plast',4.6);p.add(k&(Y>16),-1.3);p.add(k&(Y<9),1)
        k=p.ell(c,15,8.4,7.4)|p.box(c-5,19,11,7);p.edge(k);p.put(k,'plast',5.8);p.add(k&(X>c+3),-1.2);p.add(k&(Y<11),.8);p.add(k&(Y>22),-.7)
        for s in(-1,1): m=p.ell(c+s*3.6,16.4,2.2,2.3);p.put(m,'dark',0);[p.glow(p.box(c+s*4-1,16,2,2),cols[2]),p.glow(p.box(c+s*4-(s>0),16,1,1),cols[4])] if on else None
        p.put(p.box(c,19,1,2),'dark',.6);[p.put(p.box(x,23,1,3),'dark',.6) for x in(c-3,c-1,c+1,c+3)]
    if kind=='shop': awning(p,t);barrel=p.box(c+42,b-18,13,17);p.edge(barrel);p.planks(barrel,'wood',4,4);p.add(barrel&(X>c+51),-1);[p.slab(c+41,y,15,2,'steel',4) for y in(b-16,b-6)]
    for s in(-1,1): brazier(p,c+s*31,on,t,cols,0 if s<0 else .45)
    if kind=='stone':
        helm(p,c-42,b-1,1);helm(p,c-20,b-1,-1);helm(p,c+45,b-1,-1)
        k=p.ell(c+21,b-8,6.6,7.6);p.edge(k);p.put(k,'gold',4.8);i=p.ell(c+21,b-8,5,6);p.put(i,'blue',4.2);p.add(i&(X<c+19),1);p.add(i&(X>c+23),-1);p.put(i&((X==c+21)|(Y==b-9)),'steel',6.4)
    if kind=='gear':
        chest(p,c-55,b-1,19,9,True);gem(p,c-20,b-3,3.4,'red');gem(p,c-26,b-2,2.4,'blue');gem(p,c+20,b-3,3.4,'green');gem(p,c+27,b-2,2.6,'violet')
        m=p.ell(c+47,b-22,4.4,4.4)&~p.ell(c+47,b-22,2.4,2.4);p.edge(p.ell(c+47,b-22,4.4,4.4)&(Y<b-17));p.put(m,'gold',5.4);p.put(p.ell(c+47,b-22,2.4,2.4),'dark',.5);gem(p,c+47,b-28,3,'red')
    if kind=='gold':
        coins(p,c+22,c+50,6,3,2);stack(p,c-23,5);stack(p,c+18,7);stack(p,c+25,3);sack(p,c-50,b-1,6)
    if kind=='boss':
        skull(p,c-47,b-1,5,1);skull(p,c-55,b-1,4,1);skull(p,c-51,b-9,4,1);skull(p,c-21,b-1,4,1);bone(p,c-42,b-2,9)
        skull(p,c+20,b-1,4,-1);skull(p,c+45,b-1,5,-1);skull(p,c+53,b-1,4,-1);bone(p,c+24,b-2,7);sword(p,c+39,b-1,20,3)
    if kind=='shop':
        flask(p,c-22,b-1,'red');flask(p,c-29,b-1,'green',2);sack(p,c-39,b-1,5);flask(p,c+20,b-1,'blue');flask(p,c+27,b-1,'gold',2);sack(p,c+38,b-1,5);stack(p,c+22,1)
    L=[(c+s*31,b-24,40,.62,1.25) for s in(-1,1)] if on else ()
    im=p.bake(L,-.25 if on else 0,(.86,.86,.95),TINT[kind],4);return im
def everything():
    O={}
    for k in FIRE:
        F=[gate(k,0)]+[gate(k,1,i/8) for i in(0,1)]+[gate(k,2,i/8) for i in range(8)];s=Image.new("RGBA",(W_*len(F),H_))
        for i,f in enumerate(F): s.paste(f,(i*W_,0))
        O["gate_"+k]=s
    return O
