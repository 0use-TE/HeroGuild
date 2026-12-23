"""The gates at the far end of a room: old stone, heavy leaves, shut while anybody is left to fight. What lies behind shows only in the colour of the light and of the stone in the arch,
as in Skul; the lord's gate and the merchant's have a shape of their own. gate_<kind>_<0 shut, 1 half, 2 open>, floor on row 68, middle on column 36"""
import numpy as np
from film import Flat,hx
LIGHT=dict(stone=("16305c","2c68a8","58b0ec","b4e4ff","ffffff"),gear=("30184c","5c3490","9c68d8","d8b4f8","ffffff"),gold=("4c2810","a05c1c","eca838","fce08c","fffbe4"),tool=("12382c","24704c","54b878","b0f0b4","fbfff0"),
 boss=("340c14","7c1820","d83c30","fc9450","ffe8a8"),shop=("4c2810","a05c1c","eca838","fce08c","fffbe4"))
GEM=dict(stone='blue',gear='violet',gold='gold',tool='green',boss='red',shop='gold')
def gate(kind,open_):
    p=Flat(72,70,9);X,Y=p.X,p.Y;b=68;c=36;top=26;boss=kind=='boss';shop=kind=='shop';q=p.q
    hole=(p.ell(c,top,12.6,12.6)&(Y<=top))|((abs(X-c)<=12)&(Y>top)&(Y<b-5))
    # ---- the stone: two pillars on feet, an arch of wedges over them
    for s in(-1,1):
        x=c+s*17-4;k=p.box(x,top+3,9,b-6-top-3);p.edge(k);p.put(k,'stone',3.6)
        for i,y in enumerate(range(top+3,b-6,7)): p.add(k&(Y==y),1);p.add(k&(Y==y+6),-1.5);p.add(k&(X==x+(3 if i%2 else 6))&(Y>=y)&(Y<y+7),-1.3)
        p.add(k&(X==x),1.2);p.add(k&(X>=x+7),-1.1);k=p.box(x,top+8+s*4,3,2)|p.box(x+4,b-18-s*3,3,1);p.add(k,-1.1)
        p.slab(x-2,b-10,13,5,'stone',4);p.slab(x-1,top,11,4,'stone',4.6)
    a=np.degrees(np.arctan2(top-Y,X-c));r=np.hypot(X-c,Y-top);k=(r<=20.6)&(r>12.4)&(Y<top);p.edge(k);w=np.floor((a+10)/20.);p.put(k,'stone',3.7+np.where(w%2==0,.5,-.1));f=((a+10)%20.);p.add(k&(f*r/57.3<1.05),-1.7);p.add(k&(r>19.3),1.1);p.add(k&(r<13.6),-1.2);p.add(k&(X>c+9),-.7)
    p.slab(12,b-5,49,3,'stone',4.6);p.slab(8,b-2,57,3,'stone',4)
    # ---- behind it
    p.edge(hole);p.put(hole,'dark',1)
    if open_:
        L=LIGHT[kind];d=np.hypot((X-c)/15.,(Y-(b-15))/40.);lim=(1.3,1,.76,.52,.28) if open_==2 else (.9,.66,.44,.26,.1)
        for col,m in zip(L,lim): p.glow(hole&(d<=m),col)
        if open_==2:
            for y,h in((b-7,3),(b-10,2)): p.glow(hole&(Y>=y-1)&(Y<y),L[1])                                                                    # two steps leading on
        for s in(-1,1):                                                                                                                     # the leaves, swung inward
            w=4 if open_==2 else 8;k=hole&((X-c)*s>12-w);p.put(k,'wood',2.2);p.add(k&((X-c)*s==12-w+1),1.6);p.edge(k&((X-c)*s==12-w+1)&False);p.put(hole&((X-c)*s==12-w),'dark',0)
            for y in(top-1,b-19): p.put(k&(Y>=y)&(Y<y+3),'steel',3)
    else:
        k=hole;p.planks(k,'wood',3,5);p.add(k&(X<c-7),.5);p.add(k&(X>c+6),-.7);p.add(k&(Y<top-8),-1);p.put(k&(X==c),'dark',0)
        for y in(top-1,b-19):
            m=k&(Y>=y)&(Y<y+4);p.put(m,'steel',3.2);p.add(m&(Y==y),1.6);p.add(m&(Y==y+3),-1.4);[p.r(x,y+1,1,1,'steel',7) for x in(c-10,c-6,c-3,c+3,c+6,c+10)];p.put(m&(X==c),'dark',0)
        for s in(-1,1): m=p.ell(c+s*4,b-26,2.4,2.8)&~p.ell(c+s*4,b-26.4,1.1,1.5);p.edge(m&(Y>b-26));p.put(m,'gold',4.6)
    # ---- what tells one from another
    if boss:
        for s in(-1,1):
            k=p.poly([(c+s*4,8),(c+s*12,7),(c+s*17,1),(c+s*16,10),(c+s*8,14)]);p.edge(k);p.put(k,'plast',5);p.add(k&(Y>9),-1.4)                     # horns
            k=(abs(X-(c+s*27))<=3)&(Y>=top+2)&(Y<top+27-abs(X-(c+s*27)));p.edge(k);p.put(k,'red',3.6);p.add(k&(X<c+s*27),.8);p.put(k&(Y>=top+10)&(Y<top+13)&(abs(X-(c+s*27))<2),'gold',5);p.slab(c+s*27-5,top,11,2,'wood',3.6)
        k=p.ell(c,9,6.6,5.6)|p.box(c-4,12,9,5);p.edge(k);p.put(k,'plast',5.8);p.add(k&(X>c+2),-1.3);p.add(k&(Y<6),.8)
        for s in(-1,1): p.put(p.ell(c+s*2.8,10,1.7,1.9),'dark',0);p.glow(p.box(c+s*3,10,1,1),"fc5a38")
        [p.put(p.box(x,15,1,2),'dark',.5) for x in(c-2,c,c+2)];p.put(p.box(c,12,1,1),'dark',1)
    elif shop:
        k=(Y>=top-13)&(Y<=top-3+((X+1)%8<6)*2)&(abs(X-c)<=13+(Y-top+13)*.75);p.edge(k);p.put(k,'red',4);p.put(k&(((X-c+60)//4)%2==0),'plast',6.2);p.add(k&(Y<top-10),.8);p.add(k&(Y>top-5),-1.1);p.slab(c-14,top-16,29,3,'wood',4)
    else:
        k=p.poly([(c-5,1),(c+5,1),(c+4,13),(c-4,13)]);p.edge(k);p.put(k,'stone',5);p.add(k&(X<c-2),1);p.add(k&(X>c+2),-1.2);m=(abs(X-c)+abs(Y-7)*.8)<=3.4;p.edge(m);p.put(m,GEM[kind],4.8);p.add(m&(X<c)&(Y<7),1.8);p.add(m&(X>c)&(Y>7),-1.2)
    if not boss:                                                                                                                              # ivy down one side
        for x,y,n in((13,12,15),(17,7,10),(51,14,8)):
            for i in range(n): xx=x+int(round(np.sin(i*.9+x)*1.6));m=p.box(xx,y+i*2,2+(i%2),2);p.edge(m&(i%2==0));p.put(m,'green',3+(i*7%5)*.55)
    # ---- a lantern on each pillar, lit when it is open
    if not boss:
        for s in(-1,1):
            x=c+s*17;p.r(x-2,top+11,5,7,'steel',2.6,True);p.r(x-1,top+10,3,1,'steel',5);m=p.box(x-1,top+12,3,5)
            if open_: p.glow(m,LIGHT[kind][2]);p.glow(p.box(x,top+13,1,3),LIGHT[kind][4])
            else: p.put(m,'dark',2.4)
    return p.bake((),0,(.94,.92,.94),(1.1,1.,.92),4)
def plinth():
    """what a find lies on: a squat stone with a worn cloth over it"""
    p=Flat(24,13,3);p.slab(4,5,16,6,'stone',3.6);p.slab(3,10,18,2,'stone',4.2);p.slab(2,2,20,3,'stone',5);k=(abs(p.X-11.5)<5)&(p.Y>=2)&(p.Y<8-((p.X)%3==0));p.edge(k&(p.Y>4));p.put(k,'red',4);p.add(k&(p.Y==2),1.4);p.put(k&(p.Y==6),'gold',4.6)
    return p.bake((),0,(1,1,1),(1.1,1.,.92),4)
def everything():
    O={f"gate_{k}_{i}":gate(k,i) for k in LIGHT for i in(0,1,2)};O["rw_plinth"]=plinth();return O
