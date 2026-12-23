"""The slime king's field: a flattened wheat field on an old battleground, at the last light. Violet hills and amber sky, so the green of him is the only green there is."""
import json,os
import numpy as np
from PIL import Image
from film import Flat,bands,cloud,hx
from keep import out,tone,loop
DUSK=(1.0,.80,.92)
def sky():
    c=bands(320,180,"2c2450 40305e 5c3c6c 7e4a74 a25c74 c67870 e09c74 f0c088",150,(214,124,.55,190),9,5);Y,X=np.mgrid[0:180,0:320]
    for r,k in((30,"e8a878"),(24,"f4c890"),(18,"fdf0c8")): c[np.hypot(X-214,Y-122)<r]=hx(k)
    cloud(c,70,46,120,("4a3464","64446e","7e5476"),3);cloud(c,250,64,130,("6a4468","8a5870","aa6c70"),8);cloud(c,150,92,150,("8a5870","ac6c70","cc8a78"),5);cloud(c,30,104,90,("7c4e6c","9c6270","b87870"),12);return out(c)
def far():
    """hills, one behind the other, a mill that has lost a sail and the ribs of a siege tower"""
    p=Flat(420,180,6);X,Y=p.X,p.Y
    p.put(Y>112+9*np.sin(X/37.)+5*np.sin(X/13.+1),'violet',4);p.put(Y>126+7*np.sin(X/29.+2)+3*np.sin(X/11.),'violet',3)
    p.put(p.poly([(96,130),(100,96),(116,96),(120,130)]),'violet',2.4);p.put(p.poly([(97,97),(108,86),(119,97)]),'violet',2)
    for a in((0,-1),(1,.12),(-.9,.5)): p.put(p.line([(108,97),(108+a[0]*24,97+a[1]*24)],3),'violet',2)
    for x in(300,322): p.put(p.line([(x,134),(x+(4 if x<310 else -4),84)],3),'violet',2.2)
    for y in(94,106,118): p.put(p.line([(303,y),(320,y+(3 if y==106 else 0))],2),'violet',2.2)
    return loop(tone(p.bake(),("4a3260","5a3c68","6e4870")))
def mid():
    """standing wheat in long rows, and what is left of an army in it"""
    p=Flat(520,180,12);X,Y=p.X,p.Y;q=p.q;h=134+6*np.sin(X/47.)+3*np.sin(X/19.+1);p.put(Y>h,'gold',2.4);rows=np.sin((Y-h)*.9+X*.03)>.35;p.add((Y>h)&rows,.9);p.add((Y>h)&(Y<h+2),1.2)
    for x in range(0,520,2): y=int(134+6*np.sin(x/47.)+3*np.sin(x/19.+1));p.r(x,y-int(q.integers(1,5)),1,5,'gold',3.4 if x%6 else 2.6)
    for x,l,a in((60,34,.18),(74,26,-.1),(210,38,-.16),(330,30,.22),(346,40,.05),(450,32,-.2)):
        y=int(140+6*np.sin(x/47.));p.put(p.line([(x,y),(x+l*a,y-l)],2),'violet',1.6);p.put(p.poly([(x+l*a-3,y-l),(x+l*a,y-l-8),(x+l*a+3,y-l)]),'violet',2.2)
    y=136;p.put(p.poly([(210-6,y-34),(210+14,y-30),(210+10,y-22),(210+15,y-14),(210-3,y-18)]),'red',2)
    return loop(tone(p.bake(),("3a2850","523456","6c4458","8a5858")))
def near():
    p=Flat(640,180,21);q=p.q
    for x,h in((60,70),(280,92),(520,78)):                                                    # bare, burnt trees
        p.put(p.poly([(x-5,180),(x-3,176-h*.5),(x-1,176-h),(x+2,176-h*.5),(x+6,180)]),'dark',2)
        for i in range(7): a=q.uniform(-1.2,1.2);y=176-h*q.uniform(.45,.98);l=h*q.uniform(.18,.4);ex=x+np.sin(a)*l*1.3;ey=y-abs(np.cos(a))*l;p.put(p.line([(x,y),(ex,ey)],2),'dark',2);p.put(p.line([(ex,ey),(ex+np.sign(a)*l*.3,ey-l*.4)],1),'dark',2)
    for x in range(0,640,30): p.bush(x+int(q.integers(0,20)),176,int(q.integers(14,26)),int(q.integers(7,15)),'dark',1.8,False)
    return loop(tone(p.bake(),("221a34","2e2240","3c2a48","4c3450")))
from things import sword
def goo(p,x,y,w,q):
    """a puddle he left: bright, thick at the edge"""
    k=p.ell(x,y+1,w,3.2)&(p.Y>=y-1);p.put(k,'green',3.4,True);p.put(p.ell(x-w*.1,y,w*.75,1.8)&(p.Y>=y-1),'green',5.4);[p.put(p.ell(x+q.integers(-w,w),y-1,2,1.4),'green',6) for _ in range(3)]
def room(R):
    W,H=R["w"],R["h"];g=R["ground"][0][2];L=[(210,120,190,.5,1)]
    # ---- behind: wheat still standing at the edges, bent towards where he came from
    p=Flat(W,H,31);q=p.q
    for x in range(0,W):
        d=abs(x-210)/210;h=int((8+30*max(0,d-.45)*1.7)*q.uniform(.7,1.1));s=1 if x<210 else -1;b=g+1
        if q.random()<.75: p.put(p.line([(x,b),(x-s*h*.12,b-h)],1),'gold',2.2+q.uniform(-.4,1.1));(p.put(p.box(int(x-s*h*.12)-1,b-h-3,2,4),'gold',3.8+q.uniform(-.5,.8)) if h>12 else None)
    # a hay wagon on its side, a mantlet full of arrows
    p.slab(150,g-20,38,12,'dark',3);[p.add(p.box(150+i*8,g-20,1,12),-1.4) for i in range(5)];w=p.ell(156,g-6,9,9)&~p.ell(156,g-6,6,6);p.put(w,'dark',3.4,True)
    for a in range(4): p.put(p.line([(156-7*np.cos(a*.785),g-6-7*np.sin(a*.785)),(156+7*np.cos(a*.785),g-6+7*np.sin(a*.785))],1),'dark',3)
    k=p.poly([(256,g),(262,g-30),(284,g-30),(290,g)]);p.edge(k);p.planks(k,'dark',2.8,6);p.r(258,g-22,30,2,'steel',2.6);p.r(260,g-9,29,2,'steel',2.6)
    for x,y in((266,g-26),(274,g-17),(281,g-24),(270,g-12)): p.put(p.line([(x,y),(x-9,y-5)],1),'wood',4);p.put(p.box(x-11,y-7,3,3),'red',4)
    back=p.bake(L,-.5,DUSK,(1.22,.96,.76),4,back=.5)
    p=Flat(W,H,32);q=p.q
    # turf scaffolds stand on posts
    for x,y,w in R["platforms"]:
        for a in(x+5,x+w-8): p.post(a,y+4,4,g-y-4,'dark',2.8);p.put(p.line([(a+2,y+18),(a+(12 if a<x+w/2 else -8),y+6)],2),'dark',2.6,True)
        p.slab(x,y,w,6,'wood',2.8);[p.add(p.box(a,y+1,1,5),-1.4) for a in range(x+9,x+w,11)]
        for a in range(x-1,x+w+1):
            if q.random()<.7: d=int(q.integers(1,5));p.r(a,y-1,1,d+1,'gold',3+q.uniform(-.5,1))
    for x,h,a in((34,24,.2),(118,30,-.25),(196,18,.34),(238,26,-.12),(318,28,.24),(392,22,-.3)): sword(p,x,g+2,h,a)
    p.shield(222,g-9,5,'red');p.shield(346,g-9,5,'blue')
    # the ground: trodden earth under broken straw
    k=p.box(0,g,W,H-g);p.edge(k);p.put(k,'earth',3.2);p.t-=k*np.clip((p.Y-g-5)/9,0,1.8)
    for _ in range(60): x,y=int(q.integers(0,W)),int(q.integers(g+6,H-2));p.add(p.box(x,y,int(q.integers(2,6)),1),q.choice([-.9,.9]))
    for x in range(8,W,34): x0=x+int(q.integers(0,18));y=g+int(q.integers(9,20));p.put(p.ell(x0,y,q.uniform(2,4),1.8),'stone',2.8,True)
    for x in range(W): d=2+int(q.integers(0,3))+(x%7==0);p.r(x,g,1,d,'gold',3.5+q.uniform(-.7,.7));p.r(x,g,1,1,'gold',4.8+q.uniform(-.5,.5));(p.r(x,g-int(q.integers(1,3)),int(q.integers(1,5)),1,'gold',4.4) if q.random()<.16 else None)
    for x,y in R["glow"]: goo(p,x,g,int(15+x%5),q)
    im=p.bake(L,-.45,DUSK,(1.22,1.0,.78),4);back.alpha_composite(im);return back
def floor():
    """the same field seen from above, once its ground has been broken open: rows of flattened straw running to the back, and the hollow he left where he came down"""
    W,H=460,92;p=Flat(W,H,61);X,Y=p.X,p.Y;q=p.q;S=1+(Y-32)*.0035;U=(X-230)/S;p.put(p.box(0,0,W,H),'earth',3.3);p.t+=np.sin(U/23.+np.sin(Y/9.)*.8)*.45-np.clip((Y-56)/30.,0,1)*.9
    p.add(np.abs(((U+3*np.sin(Y/7.))%26)-13)>12.2,-.7)                                       # old furrows, all running to the same point
    for _ in range(1500):                                                                    # straw, short at the back and longer near the lens, thinner in the middle
        x,y=int(q.integers(0,W)),int(q.integers(0,H));d=np.hypot((x-230)/100.,(y-34)/30.)
        if d<.75 and q.random()<.86 or q.random()<.25: continue
        l=int(2+y/18+q.integers(0,3));a=q.uniform(-.35,.35);p.put(p.line([(x,y),(x+l,y+l*a)],1),'gold',3.1+q.uniform(-.9,1.2))
    for i in range(26):                                                                      # clumps still holding together
        x,y=int(q.integers(0,W)),int(q.integers(4,H));d=np.hypot((x-230)/110.,(y-34)/32.)
        if d>1: k=p.ell(x,y,5+y/14,1.6+y/40);p.put(k,'gold',2.7);p.put(p.ell(x-1,y-1,4+y/18,.8+y/60),'gold',4.2)
    c=(230,34);k=p.ell(*c,62,19);p.add(p.ell(c[0],c[1],70,23)&~k,.8);p.put(k,'earth',2.1);p.add(p.ell(c[0],c[1]+3,56,15),-.5);p.add(k&~p.ell(c[0],c[1]-2,60,18),.9)
    for i in range(11):                                                                      # cracks from the middle outwards
        a=i*.571+q.uniform(-.15,.15);x,y=c[0]+np.cos(a)*30,c[1]+np.sin(a)*9;P=[(x,y)]
        for j in range(4): a+=q.uniform(-.28,.28);x+=np.cos(a)*q.uniform(16,30);y+=np.sin(a)*q.uniform(6,11);P.append((x,y))
        for u,v in zip(P,P[1:]): p.put(p.line([u,v],1),'dark',.8);p.put(p.line([(u[0],u[1]+1),(v[0],v[1]+1)],1),'earth',4.3)
    for _ in range(26): x,y=int(q.integers(0,W)),int(q.integers(5,H-4));p.put(p.ell(x,y,1.6+y/34,1+y/60),'stone',2.8,True)
    for x,y,w in((96,20,17),(372,60,22),(330,14,12)): p.put(p.ell(x,y,w,w*.3),'green',3.2,True);p.put(p.ell(x-1,y-1,w*.72,w*.17),'green',5.2)
    for x in range(W): d=1+int(q.integers(0,3));p.r(x,0,1,d,'gold',3.6+q.uniform(-.7,.9))
    return p.bake([(230,40,220,.45,1)],-.45,DUSK,(1.22,1.0,.78),4)
def front():
    p=Flat(700,180,44);q=p.q
    for x in range(0,700):
        d=abs(x-262)/262;h=(5+22*max(0,d-.35))*q.uniform(.5,1)
        if q.random()<.5: p.put(p.line([(x,180),(x+q.uniform(-3,3),180-h)],1),'steel',1);(p.put(p.box(int(x)-1,int(180-h)-3,2,5),'steel',1) if h>10 else None)
    for x,s in((-6,1),(540,-1)):                                                              # a bough at each side
        p.put(p.line([(x,0),(x+s*46,14)],5),'steel',1)
        for i in range(9): a=x+s*q.uniform(4,58);y=q.uniform(2,15);p.put(p.line([(a,y),(a+s*q.uniform(4,13),y+q.uniform(5,15))],1+i%2),'steel',1)
    a=np.array(p.bake());m=a[...,3]>0;a[m,:3]=hx("140e20");return Image.fromarray(a)
def everything():
    R=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/../data/rooms.json"))["slime"]
    return dict(bg_field_0=sky(),bg_field_1=far(),bg_field_2=mid(),bg_field_3=near(),room_slime=room(R),floor_slime=floor(),fg_field=front())
