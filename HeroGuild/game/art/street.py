"""The town street at 640x360, late golden afternoon. Facades stand on the wall line (y 224); sky, mountains and back roofs
are separate layers that slide more slowly. u = world unit (0 at the west gate .. 1040 at the guild)."""
import numpy as np
from PIL import Image
from paint import Paint,noise,rgb,NAMES
from hall import crest
W=2080;WALL=224;TW=1852;S0,S1=.84,1.14;scale=lambda y:S0+(S1-S0)*(y-WALL)/136
wx=lambda u:int(round((2*u-1040)*.84+926))
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
# ---- building parts
def shingles(p,k,mat,base=.5,rh=8,tw=9):
    r=p.q.integers(0,1<<30);Yr=(p.Y)//rh;off=(Yr%2)*(tw//2)+((Yr*7919)%3);I=(p.X+off)//tw;u=(p.X+off)%tw;v=p.Y%rh;h=((I*374761+Yr*668265+r)%1000)/1000.;t=base+(h-.5)*.17+(noise(p.h,p.w,18,30,p.seed())>.66)*-.07
    t=np.where(v==0,t-.24,np.where(v==1,t-.1,np.where(v>=rh-2,t+.1,t)));t=np.where((u==0)&(v>1),t-.2,t);t=np.where(((u==1)|(u==tw-1))&(v==rh-1),t-.24,t);p.put(k,mat,t)
def lit(p,k,seed=0):
    f=noise(p.h,p.w,5,6,90+seed);c=np.array([rgb('ffb850'),rgb('ffd070'),rgb('ffe8a0')]);i=np.clip((f*3).astype(int),0,2);p.em[k]=True;p.m[k]=1;p.e[k]=c[i][k]
def window(p,x,y,w,h,L,on=True,arch=False,shutter=None,box=True,mull=2,frame='wood'):
    k=p.box(x-2,y-2,w+4,h+4)|(p.ell(x+w/2-.5,y,w/2+2,w/2+2)&(p.Y<=y) if arch else False);p.put(k,frame,.34);g=p.box(x,y,w,h)|(p.ell(x+w/2-.5,y,w/2,w/2)&(p.Y<=y) if arch else False)
    if on: lit(p,g,x);L.append((x+w/2,y+h/2,34,30,.28,1))
    else: p.put(g,'blue',.42+((p.X-x)+(p.Y-y)<w*.7)*.2+(abs((p.X-x)+(p.Y-y)-w)<2)*.22)
    for a in range(1,mull): p.put(p.box(x+a*w//mull,y-w,1,h+w)&g,frame,.3)
    for b in range(y+h//2-(3 if arch else 0),y+h,max(8,h//2)): p.put(p.box(x,b,w,1)&g,frame,.3)
    p.r(x-3,y+h+1,w+6,3,frame,.6);p.bevel(x-3,y+h+1,w+6,3)
    if shutter:
        for a in(x-10,x+w+3): p.r(a,y-1,7,h+2,shutter,.48);p.bevel(a,y-1,7,h+2,.16,-.2);[p.r(a+1,b,5,1,shutter,.34) for b in range(y+2,y+h,3)]
    if box:
        b=y+h+3;p.r(x-3,b,w+6,5,'leath',.5);p.bevel(x-3,b,w+6,5)
        for a in range(x-4,x+w+4): 
            q=p.q.random();p.r(a,b-2-int(q*3),1,3+int(q*3),'green',.45+q*.25)
            if q>.62: p.r(a,b-3-int(q*2),2,2,p.q.choice(['red','gold','paper','red']),.68)
def door(p,cx,w,h,L,mat='wood',arch=True,base=WALL,surround='stone',lampy=True):
    x=cx-w//2
    if arch:
        k=p.box(x-6,base-h,w+12,h)|p.ell(cx-.5,base-h,w/2+6,w/2+4)&(p.Y<=base-h);p.put(k,surround,.62);an=(np.degrees(np.arctan2(p.Y-base+h,p.X-cx))%22<2)&(p.Y<base-h)|(p.Y>=base-h)&((p.Y-base)%11==0);p.add(k&an,-.28);p.put(p.box(x-1,base-h,w+2,h)|p.ell(cx-.5,base-h,w/2+1,w/2)&(p.Y<=base-h),'dark',.1);d=p.box(x+1,base-h+1,w-2,h-1)|p.ell(cx-.5,base-h+1,w/2-1,w/2-2)&(p.Y<=base-h+1)
    else: p.r(x-4,base-h-4,w+8,h+4,'wood',.36);p.bevel(x-4,base-h-4,w+8,h+4);d=p.box(x,base-h,w,h)
    p.planks(d,mat,7,.5);
    for y in(base-h+5,base-14): p.put(p.box(x,y,w,3)&d,'iron',.45);p.add(p.box(x,y,w,1)&d,.2)
    p.put(p.ell(x+w-6,base-h//2+2,2.2,2.2),'gold',.75);p.r(x-8,base-4,w+16,4,'stone',.66);p.bevel(x-8,base-4,w+16,4)
    if lampy:
        for a in(x-12,x+w+11): lamp(p,a,base-h-2,L)
def lamp(p,x,y,L,s=1.):
    p.r(x,y-7,1,4,'iron',.3);p.r(x-3,y-3,7,2,'iron',.45);lit(p,p.box(x-2,y-1,5,7));p.glow(p.box(x-1,y+1,3,3),'fff6d0');p.r(x-3,y+6,7,2,'iron',.4);p.r(x-3,y-1,1,7,'iron',.35);p.r(x+3,y-1,1,7,'iron',.35);L.append((x,y+2,54,48,.42*s,1))
def frame(p,x,y,w,h,step=26,diag=True):
    """timber framing over plaster"""
    p.plaster(p.box(x,y,w,h),.66)
    n=max(1,round(w/step));xs=[x+round(i*(w-5)/n) for i in range(n+1)]
    if diag:
        for i,(a,b) in enumerate(zip(xs,xs[1:])):
            if i in(0,n-1): 
                q=[(a+3,y+h-4),(b+2,y+5)] if i==0 else [(a+3,y+5),(b+2,y+h-4)];p.put(p.line(q,4)&p.box(x,y,w,h),'wood',.46);p.add(p.line([(c,d-2) for c,d in q],1)&p.box(x,y,w,h),.12)
    for a in xs: p.beam(a,y,5,h,'wood',.5)
    p.beam(x-2,y,w+4,5,'wood',.54);p.beam(x-2,y+h-5,w+4,5,'wood',.54);p.shade(p.box(x,y+5,w,5),.72)
def slope(p,x0,x1,y0,y1,inset,mat,base=.5,trim=True):
    """a roof side seen from the front, with eaves and the shadow it throws"""
    k=p.poly([(x0+inset,y0),(x1-inset,y0),(x1,y1),(x0,y1)]);shingles(p,k,mat,base);p.add(k&(p.X<x0+(x1-x0)*.3),.05);p.shade(k,np.clip(1.12-(p.Y-y0)/max(1,y1-y0)*.18,0,2));p.r(x0+inset-2,y0-3,x1-x0-2*inset+4,4,mat,.66);p.bevel(x0+inset-2,y0-3,x1-x0-2*inset+4,4)
    if trim: p.r(x0-2,y1,x1-x0+4,4,'wood',.5);p.bevel(x0-2,y1,x1-x0+4,4);p.shade(p.box(x0+4,y1+4,x1-x0-8,9)&(p.m>0),.58)
def gable(p,cx,hw,y,h,mat,L,win=True,face='plast'):
    k=p.poly([(cx-hw+4,y),(cx,y-h+5),(cx+hw-4,y)]);p.plaster(k,.64) if face=='plast' else p.stones(k,'stone',9,16,.6)
    for sg in(-1,1):
        q=p.poly([(cx,y-h-4),(cx+sg*(hw+5),y+3),(cx+sg*(hw-4),y+3),(cx,y-h+8)]);p.put(q,mat,.56 if sg<0 else .42);p.add(q&~np.roll(q,1,0),.2);p.shade(np.roll(q,5,0)&k&~q,.66)
    p.beam(cx-hw+6,y-3,2*hw-12,5,'wood',.5);p.r(cx-1,y-h-9,3,8,'gold',.6)
    if win: window(p,cx-6,y-h//2,12,h//2-9,L,True,True,box=False)
def chimney(p,x,y,w,h,mat='stone'): p.stones(p.box(x,y,w,h),mat,7,11,.52);p.shade(p.box(x+w*2//3,y,w,h),.8);p.r(x-2,y-4,w+4,5,mat,.68);p.bevel(x-2,y-4,w+4,5);p.r(x+2,y-7,w-4,3,'dark',.2)
def ivy(p,x,y,w,h,n=70):
    for _ in range(n):
        a=x+p.q.random()**1.6*w;b=y+h-p.q.random()*h*(1-(a-x)/w*.7);t=p.q.uniform(.34,.66);p.dot(a,b,3,2.4,'green',t);p.spot(int(a)-1,int(b)-1,2,1,'green',t+.18)
def sign(p,x,y,icon,side=1):
    a=x if side>0 else x-26;p.r(a,y,26,2,'iron',.4);p.put(p.line([(x,y+9),(x+side*9,y+1)],1),'iron',.4);bx=a+(4 if side>0 else 0);[p.r(q,y+2,1,4,'iron',.5) for q in(bx+4,bx+17)];p.r(bx,y+6,22,20,'wood',.6);p.bevel(bx,y+6,22,20,.18,-.24);p.r(bx+2,y+8,18,16,'dark',.36);icon(p,bx+11,y+16)
def i_anvil(p,x,y): p.r(x-7,y-4,14,4,'iron',.75);p.r(x-9,y-4,3,2,'iron',.75);p.r(x-3,y,6,3,'iron',.5);p.r(x-5,y+3,10,3,'iron',.6)
def i_flask(p,x,y): p.r(x-1,y-7,3,5,'iron',.85);p.put(p.ell(x,y+1,5.5,5),'iron',.75);p.put(p.ell(x,y+2,4.3,3.6),'green',.7);p.r(x-2,y,2,2,'paper',.9);p.r(x-2,y-8,5,1,'leath',.7)
def i_star(p,x,y): p.put(p.poly([(x,y-7),(x+2,y-2),(x+7,y),(x+2,y+2),(x,y+7),(x-2,y+2),(x-7,y),(x-2,y-2)]),'blue',.78);p.r(x-1,y-1,3,3,'paper',.95)
def i_sack(p,x,y): p.put(p.ell(x,y+2,6,5),'leath',.72);p.r(x-2,y-5,5,3,'leath',.8);p.r(x-3,y-3,7,1,'red',.6);p.r(x-1,y+1,3,3,'gold',.8)
def i_swords(p,x,y): [p.put(p.line([(x-s*6,y-6),(x+s*6,y+6)],2),'iron',.85) for s in(1,-1)];[p.r(x+s*4-1,y+3,3,2,'gold',.7) for s in(1,-1)]
def awning(p,x,y,w,h,mat):
    for i in range(0,w,9):
        k=p.poly([(x+4+i*(w-8)/w,y),(x+4+(i+9)*(w-8)/w,y),(x+min(w,i+9),y+h),(x+i,y+h)])|(p.ell(x+i+4,y+h,4.5,4)&(p.Y>=y+h));p.put(k,mat if (i//9)%2 else 'paper',.6-(p.Y-y)/h*.12)
    p.r(x+2,y-2,w-4,3,'wood',.6);p.shade(p.box(x+3,y+h+4,w-6,9)&(p.m>0),.62)
def bush(p,x,y,w,h,n=None):
    for _ in range(n or w*h//9):
        a,b=p.q.uniform(-1,1),p.q.uniform(-1,1)
        if a*a+b*b<1: t=.44-b*.2+p.q.uniform(-.07,.07);p.dot(x+a*w/2,y+b*h/2,3.4,2.6,'green',t);p.spot(int(x+a*w/2)-1,int(y+b*h/2)-2,2,1,'green',t+.16)
def tree(p,x,y,h):
    p.turned(x-5,y-h//2,10,h//2,'leath',.46);p.put(p.poly([(x-9,y),(x-4,y-9),(x+4,y-9),(x+9,y)]),'leath',.42)
    for a,b,w in((0,.62,.9),(-.3,.52,.5),(.32,.54,.5),(0,.86,.6)): p.put(p.ell(x+a*h,y-b*h,w*h/2,w*h*.33),'green',.26)
    for a,b,w in((-.3,.5,.5),(.32,.52,.5),(0,.62,.9),(0,.84,.62)): bush(p,x+a*h,y-b*h,int(w*h),int(w*h*.66),int(w*h*w*h*.11))
# ---- the buildings, west to east
def gate(p,L):
    x=wx(24);p.stones(p.box(0,96,x+8,128),'stone',12,22,.5);p.stones(p.box(x+170,120,60,104),'stone',12,22,.48)
    for a in range(0,x+8,18): p.stones(p.box(a,84,11,14),'stone',7,12,.58)
    for a in range(x+170,x+228,18): p.stones(p.box(a,108,11,14),'stone',7,12,.56)
    p.stones(p.box(x+36,74,104,150),'stone',12,24,.54);p.r(x+36,88,104,4,'stone',.72);p.bevel(x+36,88,104,4)
    for a in range(x+38,x+138,18): p.stones(p.box(a,60,11,15),'stone',7,12,.6)
    for a in(x,x+134):
        p.stones(p.box(a,34,44,190),'stone',12,20,.56);f=(p.X-a)/43;p.shade(p.box(a,34,44,190),np.clip(1.16-.5*np.clip(f,0,1)**1.6,0,2));p.stones(p.box(a-5,24,54,16),'stone',8,16,.64);p.r(a-5,40,54,3,'stone',.36);[p.stones(p.box(a-5+i*15,12,9,13),'stone',7,10,.66) for i in range(4)]
        p.r(a+20,54,4,16,'dark',.05);p.r(a+19,53,6,1,'stone',.8);p.cloth(a+11,84,22,60,'blue',emblem=lambda p,x,y:crest(p,x,y-6));lamp(p,a+22,170,L,1.2)
    # the opening is a real hole: art "st_vista" slides behind it (systems/hall.js)
    cx=x+88;k=p.box(cx-38,150,77,74)|p.ell(cx,150,38.5,36);p.put((p.box(cx-45,150,91,74)|p.ell(cx,150,45.5,43)&(p.Y<=150))&~k,'stone',.7+((np.degrees(np.arctan2(p.Y-150,p.X-cx))%14<2)&(p.Y<150))*-.3-((p.Y>=150)&(p.Y%13==0))*.3)
    p.m[k]=0;p.em[k]=False
    for a in range(cx-34,cx+36,11): p.put(p.box(a,112,3,9)&k,'iron',.36);p.put(p.poly([(a-1,121),(a+3,121),(a+1,126)])&k,'iron',.55)
    p.put(p.box(cx-38,117,77,2)&k,'iron',.4)
    p.r(cx-26,96,52,15,'wood',.6);p.bevel(cx-26,96,52,15);crest(p,cx,103)
def yard(p,L):
    x0,x1=wx(137),wx(266);p.r(x0,222,x1-x0,2,'green',.4)
    for t in((x0+26,200,64),(x1-20,204,70),(x0+120,196,52)): tree(p,*t)
    for a in range(x0,x1,11): h=52+int(p.q.integers(-4,5));p.beam(a,WALL-h,10,h,'wood',.46);p.put(p.poly([(a,WALL-h),(a+9,WALL-h),(a+4,WALL-h-8)]),'wood',.58)
    for y in(182,208): p.beam(x0,y,x1-x0,5,'wood',.6)
    cx=wx(200)
    for a in(cx-36,cx+28): p.beam(a,118,9,106,'wood',.6);p.stones(p.box(a-3,212,15,12),'stone',6,10,.6);p.put(p.ell(a+4,116,5,5),'gold',.6)
    p.put(p.box(cx-27,128,55,96),'dark',.12);p.planks(p.box(cx-26,150,53,74),'wood',9,.5);[p.r(cx-26,y,53,4,'iron',.45) for y in(158,206)];p.r(cx,150,1,74,'dark',.1);p.stones(p.box(cx-26,146,53,4),'dark',4,9,.3)
    p.beam(cx-44,122,90,10,'wood',.66);p.r(cx-22,100,46,24,'wood',.6);p.bevel(cx-22,100,46,24,.18,-.24);p.r(cx-19,103,40,18,'dark',.34);i_swords(p,cx,112);p.r(cx-18,110,6,2,'gold',.6);p.r(cx+13,110,6,2,'gold',.6)
    for a,m in((x0+34,'red'),(x1-36,'red')):                                               # straw targets on the fence
        for r,mm,t in((15,'leath',.5),(13,'gold',.66),(9,'red',.55),(5,'paper',.8),(2,'red',.6)): p.put(p.ell(a,186,r,r),mm,t)
        p.put(p.line([(a+3,184),(a+16,176)],1),'wood',.8);p.r(a+15,174,3,3,'paper',.9)
def shrine(p,L):
    x0,x1=wx(277),wx(384);cx=wx(330);p.stones(p.box(x0+10,108,x1-x0-20,116),'stone',13,24,.6)
    p.put(p.poly([(x0-2,104),(cx,48),(x1+2,104)]),'stone',.74);k=p.poly([(x0+14,99),(cx,58),(x1-14,99)]);p.stones(k,'stone',9,20,.5);p.shade(k,.86);p.r(x0-4,102,x1-x0+8,9,'stone',.78);p.bevel(x0-4,102,x1-x0+8,9);p.shade(p.box(x0+6,111,x1-x0-12,9),.62);p.r(x0-2,107,x1-x0+4,1,'gold',.6)
    p.put(p.poly([(cx,66),(cx+9,80),(cx,96),(cx-9,80)]),'blue',.7);p.put(p.poly([(cx,66),(cx,96),(cx-9,80)]),'blue',.9);L.append((cx,82,60,50,.5,0))
    for a in(cx-34,cx+34): p.put(p.ell(a,90,4,4),'blue',.72)
    dx=cx;k=p.box(dx-20,150,41,74)|p.ell(dx,150,20.5,22);p.put(p.box(dx-25,150,51,74)|p.ell(dx,150,25.5,28)&(p.Y<=150),'stone',.8);p.glow(k,'16243c');[p.glow(k&(((p.X-dx)/a)**2+((p.Y-200)/b)**2<1),c) for a,b,c in((19,54,'1f3f66'),(14,42,'2f6a9c'),(8,28,'5ab0dc'),(3,18,'c8f4ff'))]
    for i,a in enumerate((x0+8,x0+36,x1-50,x1-22)):
        p.turned(a,120,14,92,'stone',.62);[p.add(p.box(a+q,122,1,88),-.14) for q in(4,9)];p.r(a-3,112,20,8,'stone',.8);p.bevel(a-3,112,20,8);p.r(a-3,210,20,8,'stone',.74);p.bevel(a-3,210,20,8);p.shade(p.box(a+14,120,6,92),.72)
    for i in range(3): p.r(x0-2-i*4+8,214+i*4-2,x1-x0-12+i*8,4,'stone',.8-i*.05);p.bevel(x0-2-i*4+8,214+i*4-2,x1-x0-12+i*8,4)
    ivy(p,x0+4,120,40,100,60)
    for a in(cx-48,cx+48): p.turned(a-4,196,9,18,'stone',.6);p.r(a-7,193,15,4,'iron',.5);p.glow(p.ell(a,189,4,5),'4aa8e0');p.glow(p.ell(a,190,2,3),'d8f8ff');L.append((a,190,50,44,.4,0))
def smithy(p,L):
    x0,x1=wx(397),wx(520);m=wx(462);chimney(p,m+28,22,40,110);p.stones(p.box(x0,128,x1-x0,96),'stone',13,24,.5)
    slope(p,x0-10,m+22,66,132,24,'stone',.40);p.stones(p.box(m+18,96,x1-m-18,128),'stone',12,22,.46);slope(p,m+10,x1+8,104,140,8,'red',.36)
    cx=wx(436);door(p,cx,38,56,L);sign(p,x0+22,140,i_anvil,-1);window(p,x0+12,166,18,22,L,box=False)
    fx=wx(492);k=p.box(fx-34,156,69,68);p.r(fx-38,150,77,74,'wood',.4);p.bevel(fx-38,150,77,74);p.put(k,'dark',.14);[p.glow(k&(((p.X-fx-8)/a)**2+((p.Y-212)/b)**2<1),c) for a,b,c in((34,40,'3a1a20'),(24,28,'6a2a22'),(15,17,'b8481c'),(9,10,'ff9a30'),(4,5,'ffe890'))]
    p.beam(fx-40,148,81,8,'wood',.62);[p.r(fx-28+i*11,160,2,18,'iron',.65+i%2*.15) for i in range(4)];[p.r(fx-30+i*11,176,6,3,'gold',.55) for i in range(4)];p.stones(p.box(fx-34,214,69,10),'stone',5,14,.55);L+=[(fx+6,206,110,80,.8,1)]
    gable(p,x0+44,26,122,40,'stone',L);p.barrelish(x1-10,WALL) if hasattr(p,'barrelish') else None
    for a in(x0+4,x1-14): bush(p,a,218,26,14)
def grocery(p,L):
    x0,x1=wx(531),wx(620);frame(p,x0+4,118,x1-x0-8,46,24);p.stones(p.box(x0+6,164,x1-x0-12,60),'stone',12,20,.58);slope(p,x0-8,x1+8,62,116,18,'blue',.46);gable(p,(x0+x1)//2,24,114,44,'blue',L);chimney(p,x1-30,40,16,34)
    window(p,x0+18,132,16,16,L,False,shutter='green');window(p,x1-36,132,16,16,L,False,shutter='green');awning(p,x0+2,164,x1-x0-4,14,'green');cx=wx(556);door(p,cx,30,38,L,arch=False,lampy=False)
    for q in(((cx-20,192),(cx+20,214)),((cx-20,212),(cx+20,194))): p.put(p.line(q,5),'wood',.66);p.add(p.line([(a,b-2) for a,b in q],1),.16)
    k=p.box(cx-13,197,27,12);p.put(k,'paper',.8);p.bevel(cx-13,197,27,12);[p.r(cx-10,b,20-i*5,1,'red',.5) for i,b in enumerate((200,203,206))];window(p,x1-58,190,34,20,L,False,mull=3)
def alchemy(p,L):
    x0,x1=wx(632),wx(719);w=x1-x0;p.stones(p.box(x0+8,160,w-16,64),'stone',12,20,.46);frame(p,x0,108,w-24,54,22);p.r(x0-2,160,w-20,5,'wood',.5);p.bevel(x0-2,160,w-20,5);p.shade(p.box(x0+8,165,w-20,8),.6);k=p.poly([(x0-10,108),(x0+34,30),(x0+48,22),(x0+66,34),(x1-14,108)]);shingles(p,k,'plum',.46);p.r(x0-12,107,w,5,'wood',.5);p.bevel(x0-12,107,w,5);p.shade(p.box(x0,112,w-24,7),.62)
    t=x1-44;p.stones(p.box(t,88,42,136),'stone',11,18,.54);f=(p.X-t)/41;p.shade(p.box(t,88,42,136),np.clip(1.14-.5*np.clip(f,0,1)**1.6,0,2));q=p.poly([(t-7,90),(t+18,16),(t+24,16),(t+48,90)]);shingles(p,q,'plum',.5);p.shade(q&(p.X>t+24),.76);p.r(t-8,89,58,4,'gold',.44);p.r(t+20,6,2,12,'gold',.7);p.put(p.ell(t+21,8,3,3),'green',.8)
    for a,b,r in((t+21,116,9),(x0+42,72,9)): p.put(p.ell(a,b,r+3,r+3),'wood',.4);k=p.ell(a,b,r,r);p.glow(k,'58c078');p.glow(p.ell(a-2,b+2,r*.6,r*.6),'a8f0a0');p.put(p.box(a,b-r,1,2*r)&k,'wood',.3);p.put(p.box(a-r,b,2*r,1)&k,'wood',.3);L.append((a,b,40,36,.3,.2))
    window(p,x0+14,126,18,18,L,shutter='violet');window(p,x0+58,126,18,18,L,shutter='violet');cx=wx(666);door(p,cx,34,46,L,'wood');sign(p,x0+10,172,i_flask,-1);p.put(p.box(t+12,178,18,22)|p.ell(t+20.5,178,9,9)&(p.Y<179),'wood',.36);p.glow(p.box(t+14,180,14,18)|p.ell(t+20.5,180,7,7),'74d890')
    for i,(m,h) in enumerate((('red',7),('blue',9),('gold',6))): p.r(t+15+i*4,198-h,3,h,m,.62)
    ivy(p,x0+2,112,34,50,40);chimney(p,x0+62,20,13,34)
def plaza(p,L):
    """garden wall, two trees, and the little chapel that has not opened yet"""
    x0,x1=wx(725),wx(858);cx=(x0+x1)//2;p.stones(p.box(x0,184,x1-x0,40),'stone',10,20,.56);p.r(x0-2,180,x1-x0+4,6,'stone',.74);p.bevel(x0-2,180,x1-x0+4,6)
    for a in(x0+26,x1-28): tree(p,a,192,80)
    for a in(x0+4,x1-18): p.stones(p.box(a,170,15,54),'stone',11,16,.64);p.r(a-3,166,21,5,'stone',.78);p.bevel(a-3,166,21,5);p.put(p.ell(a+7,160,6,6),'stone',.7)
    p.stones(p.box(cx-45,130,90,94),'stone',11,20,.6);k=p.poly([(cx-54,134),(cx,72),(cx+54,134)]);p.stones(k,'stone',10,18,.56)                                       # nave
    for sg in(-1,1): q=p.poly([(cx,64),(cx+sg*60,136),(cx+sg*50,138),(cx,78)]);p.put(q,'blue',.56 if sg<0 else .42);p.add(q&~np.roll(q,1,0),.2);p.shade(np.roll(q,5,0)&k&~q,.66)
    p.stones(p.box(cx-14,40,28,40),'stone',9,14,.62);p.shade(p.box(cx+5,40,9,40),.78);k=p.box(cx-7,50,14,20)|p.ell(cx-.5,50,7,7)&(p.Y<=50);p.put(k,'dark',.08);p.put(p.ell(cx-.5,62,5,5)&(p.Y<64)|p.box(cx-7,63,13,2),'gold',.7);p.r(cx-1,65,2,3,'gold',.5);q=p.poly([(cx-19,42),(cx,6),(cx+18,42)]);shingles(p,q,'blue',.46);p.shade(q&(p.X>cx+4),.78);p.r(cx-19,41,38,4,'gold',.5);p.r(cx-1,-2,3,12,'gold',.8);p.r(cx-4,2,9,3,'gold',.8)
    rr=np.hypot(p.X-cx,p.Y-112);p.put(rr<17,'stone',.76);k=rr<13.5;a=(np.degrees(np.arctan2(p.Y-112,p.X-cx))+360)//45;C=[rgb(c) for c in('e86a5a','f0b850','6ab8e8','a878d8')];p.em[k]=True;p.m[k]=1
    for i in range(4): p.e[k&(a%4==i)]=C[i]
    p.e[k&(rr<5)]=rgb('fff0b8');p.put(k&((abs(rr-5.5)<.9)|((np.degrees(np.arctan2(p.Y-112,p.X-cx))%45<4)&(rr>5))),'iron',.3);L.append((cx,112,50,44,.3,.7))
    for a in(cx-34,cx+26): window(p,a,158,9,26,L,True,True,box=False)
    door(p,cx,32,44,L,'wood');p.r(cx-13,186,26,14,'paper',.8);p.bevel(cx-13,186,26,14);[p.r(cx-10,b,20-i*5,1,'red',.5) for i,b in enumerate((189,192,195))]
    for a in list(range(x0+20,cx-50,16))+list(range(cx+54,x1-14,16)): bush(p,a,218,24,13)
def stable(p,L):
    """a lean-to for horses against the town wall; empty of customers for now"""
    p.planks(p.box(4,150,84,74),'wood',9,.34);p.put(p.box(10,152,72,72),'dark',.14);p.beam(2,146,7,78,'wood',.56);p.beam(42,150,6,74,'wood',.5);p.beam(82,146,7,78,'wood',.56);slope(p,-6,98,118,146,10,'leath',.46)
    [p.put(p.line([(x,163),(x+3,176)],1),'gold',.5) for x in range(12,80,5)] and None;p.shade(p.box(10,158,72,12),.6)
    for x in(9,48): p.planks(p.box(x,198,34,26),'wood',8,.5);p.beam(x-1,196,36,4,'wood',.62);p.put(p.line([(x+2,221),(x+31,202)],3),'wood',.62)
    p.put(p.ell(91,196,6,7)&~p.box(86,199,10,8),'iron',.7);p.put(p.ell(91,196,3.4,4.4)&~p.box(86,199,10,8),'wood',.4)
def guild(p,L):
    x0,x1=wx(862),wx(1030);cx=wx(945);p.stones(p.box(x1-60,20,56,204),'stone',12,20,.56);f=(p.X-x1+60)/55;p.shade(p.box(x1-60,20,56,204),np.clip(1.14-.5*np.clip(f,0,1)**1.6,0,2));p.stones(p.box(x1-65,12,66,12),'stone',7,14,.66);[p.stones(p.box(x1-65+i*14,1,9,12),'stone',6,9,.68) for i in range(5)];window(p,x1-39,44,14,22,L,True,True,box=False)
    a1=x1-46;p.stones(p.box(x0+4,152,a1-x0-4,72),'stone',13,24,.56);frame(p,x0-2,102,a1-x0+8,52,30);p.r(x0-4,152,a1-x0+12,5,'wood',.56);p.bevel(x0-4,152,a1-x0+12,5);p.shade(p.box(x0+4,157,a1-x0-4,8),.6);slope(p,x0-14,a1+18,42,100,26,'red',.44)
    for a in(x0+46,a1-34): gable(p,a,25,98,46,'red',L)
    gable(p,cx,40,112,74,'red',L,False,'stone');crest(p,cx,84);crest_big(p,cx,84)
    for a in(x0+12,x0+44,a1-58,a1-26): window(p,a,118,16,20,L,shutter=None)
    for a in(x0+18,x0+50,a1-60,a1-28): window(p,a,176,18,26,L,True,True)
    door(p,cx,56,58,L);p.beam(cx-46,146,92,9,'wood',.66)
    for a in(cx-60,cx+42): p.cloth(a,118,18,66,'red',emblem=lambda p,x,y:crest(p,x,y-8))
    for i in range(2): p.r(cx-42-i*6,216+i*4,84+i*12,4,'stone',.8-i*.06);p.bevel(cx-42-i*6,216+i*4,84+i*12,4)
    chimney(p,x0+18,24,18,34);ivy(p,x0+4,150,46,74,80);[bush(p,a,219,30,14) for a in(x0+30,x1-20)]
def crest_big(p,cx,cy):
    k=p.box(cx-13,cy-14,27,16)|((((p.X-cx)/13.4)**2+((p.Y-cy-1)/17)**2<=1)&(p.Y>=cy));p.put(k,'gold',.66);i=p.box(cx-11,cy-12,23,14)|((((p.X-cx)/11.4)**2+((p.Y-cy-1)/15)**2<=1)&(p.Y>=cy));p.put(i,'blue',.5+(p.X<cx)*.12);p.r(cx-1,cy-10,3,20,'iron',.92);p.r(cx-5,cy+4,11,2,'gold',.85);p.r(cx-1,cy+10,3,3,'gold',.75)
def west(p,L): gate(p,L);stable(p,L)
def one(i): p=Paint(TW,WALL,11+i);L=[];(west,yard,shrine,smithy,grocery,alchemy,plaza,guild)[i](p,L);p.X=p.Y=None;return p,L
def facades():
    from concurrent.futures import ProcessPoolExecutor as Ex
    p=Paint(TW,WALL,11);L=[]
    with Ex(8) as ex:
        for o,l in ex.map(one,range(8)): p.over(o);L+=l
    # low garden walls fill the gaps between houses
    for u0,u1 in((264,279),(383,398),(519,533),(619,634),(717,727),(856,864),(1028,1100)):
        a,b=max(0,wx(u0)),min(TW,wx(u1));k=p.box(a,190,b-a,34)&(p.m==0);p.stones(k,'stone',9,16,.48);p.put(p.box(a,187,b-a,4)&(p.m==0),'stone',.7);[bush(p,x,188,20,12) for x in range(a,b,14)]
    Y=p.Y;A,H=p.light(.80,L);A+=np.clip(.16-(Y/224)*.12,0,1);H+=np.clip(.86-Y/224*.42,0,1);A*=1-np.clip((Y-150)/74,0,1)*.17;H-=np.clip((Y-150)/74,0,1)*.16;p.shade(p.box(0,WALL-3,TW,3),.6);return p.bake(A,H,cap=1.3,cool=(.84,.84,1.06),warm=(1.15,1.0,.82))
# ---- far layers
def quant(a,n=1): return a
def sky():
    H,Wd=224,640;Y,X=np.mgrid[0:H,0:Wd];C=np.array([rgb(c) for c in('3f6aa8','5f92c4','92b8cc','d8cdb4','f8d49c','ffc890')],float);t=Y/H*5.2;i=np.clip(t.astype(int),0,4);f=np.clip(np.floor((t-i)*4+B4[Y%4,X%4])/4,0,1)[...,None];a=C[i]*(1-f)+C[i+1]*f;return Image.fromarray(a.astype(np.uint8))
def cloud(w,h,seed):
    r=np.random.default_rng(seed);Y,X=np.mgrid[0:h,0:w];o=np.zeros((h,w,4),np.uint8);D=np.full((h,w),-9.);S=np.zeros((h,w))
    for _ in range(34):
        x=r.uniform(.06,.94)*w;b=r.uniform(.05,.13)*w*(1.15-abs(x/w-.5)*1.5);y=h*.74-b*r.uniform(-.1,1.0)*(1.3-abs(x/w-.5)*2);d=1-np.hypot((X-x)/b,(Y-y)/(b*.72));s=(y-Y)/(b*.72)+(x-X)/b*.6;m=d>D;D=np.where(m,d,D);S=np.where(m&(d>0),s,S)
    k=(D>0)&(Y<h*.8);t=np.clip(np.floor((S+.7)*2.2+(B4[Y%4,X%4]-.5)*.35),0,3).astype(int);C=np.array([rgb(c) for c in('c89ca4','e8bca8','fcdcb8','fff4dc')]);o[k,:3]=C[t][k];o[k,3]=255;return Image.fromarray(o)
def ridge(w,h,lay,seed):
    """mountains or hills as flat, hazy bands with lit and shaded faces"""
    X=np.arange(w);Y,_=np.mgrid[0:h,0:w];o=np.zeros((h,w,4),np.uint8)
    for amp,base,cell,cl,cd,snow,s in lay:
        n=noise(2,w,1,cell,seed+s)[0]*.7+noise(2,w,1,cell/3.2,seed+s+1)[0]*.22+noise(2,w,1,max(3,cell/11),seed+s+2)[0]*.08;top=base-n*amp;g=np.gradient(n);k=Y>=top;f=noise(h,w,11,7,seed+s+3);side=(np.roll(g,2)[None,:]+(f-.5)*.02)>0;o[k&side]=(*rgb(cl),255);o[k&~side]=(*rgb(cd),255)
        if snow: q=k&(Y<top+9+f*14)&(top<base-amp*.52);o[q&side]=(*rgb('fff0dc'),255);o[q&~side]=(*rgb('c8b8cc'),255)
    return o
def far():
    a=ridge(820,224,[(110,196,120,'b8b0bc','98a0b8',1,0),(60,204,90,'c0b0a4','a49ca4',0,7)],3);im=Image.fromarray(a);p=Paint(150,150,61);X,Y=p.X,p.Y      # the king's castle on its hill
    for x,w,h,r in((20,16,46,16),(44,22,70,24),(72,16,52,18),(94,24,84,28),(124,14,44,15)):
        p.stones(p.box(x,140-h,w,h),'stone',6,10,.6);p.shade(p.box(x+w*2//3,140-h,w,h),.8);k=p.poly([(x-3,140-h),(x+w//2,140-h-r),(x+w+2,140-h)]);p.put(k,'blue',.6-(X>x+w//2)*.14);[p.glow(p.box(x+w//2-1,140-h+q,2,4),'ffe0a0') for q in range(8,h-20,14)]
    p.stones(p.box(14,112,126,30),'stone',6,10,.56);[p.r(a,108,5,5,'stone',.62) for a in range(14,138,9)];A,H=p.light(.8,[]);c=np.array(p.bake(A,H+.5)).astype(float);c[...,:3]=c[...,:3]*.5+np.array(rgb('d8c0b4'))*.5;im.alpha_composite(Image.fromarray(c.astype(np.uint8)),(500,44));b=Image.fromarray(ridge(820,224,[(34,206,70,'a8b088','8c9c84',0,31)],9));im.alpha_composite(b);return im
def mid():
    im=Image.fromarray(ridge(1050,224,[(40,196,130,'8ca870','708c68',0,50),(26,212,80,'7a9a60','5e7e58',0,60)],17));p=Paint(1050,224,71)
    for x in list(range(20,1040,46)): 
        if p.q.random()<.75: tree(p,x+int(p.q.integers(-12,12)),200+int(p.q.integers(0,14)),int(p.q.integers(26,44)))
    A,H=p.light(.72,[]);c=np.array(p.bake(A,H+.4)).astype(float);c[...,:3]=c[...,:3]*.52+np.array(rgb('d4c49c'))*.48;im.alpha_composite(Image.fromarray(c.astype(np.uint8)));return im
def back():
    """roofs of the streets behind"""
    p=Paint(1440,224,81);L=[];x=250
    while x<1400:
        w=int(p.q.integers(64,104));h=int(p.q.integers(74,112));m=p.q.choice(['red','blue','stone','green']);y=224-h
        if p.q.random()<.8: frame(p,x+6,y+34,w-12,h-34,20,False);slope(p,x,x+w,y,y+36,14,m,.44);[window(p,x+14+i*22,y+48,10,12,L,p.q.random()<.6,box=False) for i in range((w-20)//22)];chimney(p,x+w-26,y-14,10,20)
        x+=w-4 if p.q.random()<.7 else w+26
    A,H=p.light(.66,L);c=np.array(p.bake(A,H+.35)).astype(float);c[...,:3]=c[...,:3]*.50+np.array(rgb('d0b4ac'))*.50;return Image.fromarray(c.astype(np.uint8))
# ---- the ground
def ground():
    w,h=2290,136;p=Paint(w,h,19);Yy=p.Y+WALL;s=scale(Yy+.5);X=(p.X-w/2+.5)/s+W/2;Z=1/s;zz=(Z.max()-Z)/(Z.max()-Z.min());z=zz*15.0;J=np.floor(z).astype(int);v=z-J
    r=np.random.default_rng(8);off=r.uniform(0,40,40);cw=30.;q=(X+off[J]+J*13)/cw;I=np.floor(q).astype(int);u=q-I;hs=((I*73856093)^(J*19349663))%1000/1000.
    q2=q+(hs-.5)*0;t=.585+(hs-.5)*.10;e=np.minimum(u,1-u)*cw;ev=np.minimum(v,1-v)*9.;d=np.minimum(e,ev*1.0);corner=(e<4)&(ev<2.4)&(e+ev*1.6<5);t=np.where((e<1.2)|(ev<.95)|corner,.37,t);t=np.where(corner&(e>=1.2)&(ev>=.95),.44,t);t=np.where((d>=1.2)&(v<.32)&(e>1.2),t+.1,t);t=np.where((v>.74)&(d>=1),t-.07,t);sp=noise(h,w,4,7,5);t+=(sp>.80)*.04-(sp<.16)*.045;p.put(p.m==0,'cob',t)
    g=noise(h,w,16,80,6);moss=(d<1.4)&(g>.6);p.put(moss&(d<.9)&(noise(h,w,3,9,61)>.5),'green',.36)
    # a ring of dressed stone round the fountain, worn dirt by the gate
    R=np.hypot((X-2*795)/1.0,(zz-.40)*330);k=(R<150)&(R>84);a=(np.degrees(np.arctan2((zz-.40)*330,X-2*795))+360)%15;b=((R-84)//22).astype(int);p.put(k,'cob',.68+(b%2)*.05+(((a//1).astype(int)*7+b)%5-2)*.0);p.add(k&((a<.9)|(((R-84)%22)<2)),-.3);p.add(k&(((R-84)%22)>18),.08)
    dirt=(X<2*118+noise(h,w,20,60,7)*50)&(noise(h,w,6,12,12)>.42);p.add(dirt&(d>1),.05)
    # grass creeping along the house fronts
    tuft=noise(2,w,1,5,14)[0]*7+noise(2,w,1,60,15)[0]*6;gk=(Yy-WALL)<np.where((abs(X-2*945)<70)|(abs(X-2*75)<46)|(abs(X-2*330)<44)|(abs(X-2*436)<30)|(abs(X-2*666)<30)|(abs(X-2*200)<36),0,tuft-2);p.put(gk,'green',.44+noise(h,w,2,3,16)*.2)
    A=np.full((h,w),.86);H=np.full((h,w),.72);sh=np.zeros((h,w))
    for u0,u1 in((20,132),(274,386),(395,522),(528,622),(630,722),(860,1032)):             # long shadows of the houses, leaning east
        c0,c1=2*u0+(Yy-WALL)*.9,2*u1+(Yy-WALL)*.9;sh=np.maximum(sh,((X>c0)&(X<c1)&(Yy<WALL+44+noise(2,w,1,90,int(u0))[0]*10)).astype(float))
    A-=sh*.20;H-=sh*.5
    for u,y,rx,rr,q_,wm in((492,226,110,40,.6,1),(330,228,90,34,.3,0),(945,228,130,44,.35,1),(75,228,90,34,.25,1),(666,228,70,30,.2,.3)): f=np.clip(1-np.hypot((X-2*u)/rx,(Yy-y)/rr),0,1)*q_;A+=f;H+=f*wm
    p.ao*=np.clip(.62+(Yy-WALL)/14,0,1);A*=np.clip(1.1-(Yy-310)/190,.7,1);return p.bake(A,H,cool=(.82,.82,1.08),warm=(1.12,1.0,.84))
def horse(m,base,mane,sock,flip,seed):
    """a horse looking out over its half door: 4 frames (still, blink, ear back, chewing), 44x54"""
    from furniture import done
    o=Image.new("RGBA",(176,54))
    for f in range(4):
        p=Paint(44,54,seed);X,Y=p.X,p.Y;d=1 if f==3 else 0;q=lambda *a:p.poly([(x+4,y+5) for x,y in a])
        n=q((14,50),(15,30),(17,18),(23,9),(28,10),(33,22),(35,50));p.put(n,m,base-.10+(X-20)*-.006+np.clip((40-Y)/60,-.2,.1));p.shade(n&(X>31),.8)                       # neck
        p.put(q((26,10),(29,3) if f!=2 else (33,6),(31,13)),m,base-.14)                                                                                       # far ear
        h=q((24,8),(18,10),(12,18),(6,28+d),(3,33+d),(3,38+d),(7,41+d),(12,40+d),(16,35+d),(22,31),(28,25),(30,15));p.put(h,m,base);xx,yy=X-4,Y-5
        p.add(h&(yy<34-1.25*xx+4),.14);p.add(h&(yy>47-1.0*xx),-.12);k=p.ell(27,27,6,6.5)&h;p.put(k,m,base+.05);p.add(k&~p.ell(26,26,5,5.6),-.16)                             # lit bridge, dark jaw, round cheek
        z=q((8,25+d),(3,33+d),(3,38+d),(7,41+d),(12,40+d),(14,34+d))&h;p.put(z,*sock);p.add(z&(yy>37+d),-.12)                                                         # muzzle
        p.put(p.ell(9.4,39+d,1.4,1.1),'dark',.05);p.put(p.line([(9,44+d),(15,42+d)],1)&h,'dark',.12)
        if seed==1: p.put(p.line([(19,17),(12,30)],2)&h,'paper',.86)                                                                                          # blaze
        else: [p.dot(4+a,5+b,1.2,.9,m,base+.05-(b-30)*.012) for a,b in((25,33),(29,39),(21,40),(26,46),(31,31),(19,47))]                                                        # dapples
        if f==1: p.r(20,23,4,1,'dark',.1)
        else: p.put(p.ell(21.5,23,2.3,1.9),'dark',.04);p.r(20,22,1,1,'paper',.98);p.put(p.line([(19,21),(23,20)],1),m,base-.2)
        p.put(q((22,10),(23,1),(27,9)) if f!=2 else q((22,10),(28,3),(28,11)),m,base+.06);p.put(q((23,9),(23,4),(25,9)) if f!=2 else q((24,9),(27,5),(27,10)),'red',.36)        # near ear
        g=q((25,6),(20,8),(17,15),(21,13),(24,12),(28,17),(30,28),(31,50),(39,50),(38,30),(34,14),(29,7));p.put(g,*mane);p.add(g&(((X*2+Y)//3)%3==0),.13);p.add(g&(((X*2+Y)//3)%5==1),-.10)
        for a in(((15,32+d),(19,39+d)),((18,38+d),(29,17)),((15,32+d),(20,30))): p.put(p.line([(x+(0),y) for x,y in a],2)&(h|n),'red',.48);p.add(p.line(a,1)&(h|n),.12)               # halter
        p.r(17,37+d,3,3,'gold',.75);im=done(p,.92,.5);o.paste(im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im,(f*44,0))
    return o
def vista():
    """what lies beyond the gate, 130x112: the road runs through the five lands to the demon king's castle"""
    w,h=130,112;r=np.random.default_rng(5);Y,X=np.mgrid[0:h,0:w];C=np.zeros((h,w,3));col=lambda s:np.array(rgb(s),float)
    def fill(k,s): C[k]=col(s)
    line=lambda base,amp,cell,sd:base-noise(2,w,1,cell,sd)[0]*amp
    # sky: a storm sits on the castle and the evening light stops short of it
    G=[col(s) for s in('140c1e','2a1430','56203c','8c3440','c8603c','f09c50')];t=np.clip((np.hypot((X-83)*.72,(Y-26)*1.15))/62*5+(B4[Y%4,X%4]-.5)*.9,0,5);C[:]=np.array(G)[np.round(t).astype(int)]
    for i in range(9):                                                               # cloud bands curling round the towers
        a=noise(h,w,3,26,20+i);k=(np.abs(Y-(3+i*4)-np.sin(X*.07+i)*2.5)<2.2)&(a>.52);C[k]=C[k]*.55+col('1a1026')*.45;C[k&~np.roll(k,1,0)]=C[k&~np.roll(k,1,0)]*.7+col('d06048')*.3
    # 5 the demon king's castle, black on a crag
    for x in range(48,119): fill((X==x)&(Y>=int(50+abs(x-83)*.36+noise(2,w,1,5,40)[0][x]*5-2)),'1c1226')
    k=(X>=48)&(X<119)&(Y>50)&((X+Y*2+(noise(h,w,3,4,41)*6).astype(int))%9<2)&(Y<66);C[k&(C.sum(2)<90)]=col('342038')
    def spire(x,ww,top,base): 
        fill((X>=x)&(X<x+ww)&(Y>=top)&(Y<base),'120a1a');fill((X==x)&(Y>=top)&(Y<base),'5a2c44');m=x+ww/2-.5
        q=np.abs(X-m)<=(Y-(top-ww*1.5))*.36;fill(q&(Y>=top-ww*1.5)&(Y<top),'1a0e24');fill(q&(Y>=top-ww*1.5)&(Y<top)&(X<=m-(Y-(top-ww*1.5))*.36+1),'743448')
    for a in((66,5,40,54),(72,5,31,54),(79,9,22,56),(90,5,29,54),(97,5,38,54),(60,4,46,56),(104,4,45,56)): spire(*a)
    fill((X>=62)&(X<107)&(Y>=45)&(Y<54),'120a1a');[fill((X>=x)&(X<x+2)&(Y==44),'120a1a') for x in range(62,107,4)];[fill((X==x)&(Y>=45)&(Y<46),'5a2c44') for x in range(62,107)]
    for x in(76,92): 
        for i in range(5): fill((X==x+(-i if x<83 else i)*1)&(np.abs(Y-(24-i*2))<1),'120a1a')                                  # horns on the keep
    for x,y in((68,43),(74,35),(82,27),(85,27),(83,34),(92,34),(99,42),(83,40)): fill((X==x)&(Y>=y)&(Y<y+2),'ff5038')
    fill((X>=81)&(X<86)&(Y>=48)&(Y<54),'e83c2c');fill((X>=82)&(X<85)&(Y>=50)&(Y<54),'ffb050')
    L=line(62,4,14,50);fill(Y>=L,'3c2434');fill((Y>=L)&(Y<L+1),'7c4448')                                                         # burnt land in front of it
    # 4 the orc fort on the left, stakes, hide tents and fires
    L=line(70,5,30,51)+np.maximum(0,(np.arange(w)-74))*.10;fill(Y>=L,'6a4438');fill((Y>=L)&(Y<L+1),'b87850');k=(Y>=L)&(noise(h,w,2,6,52)>.68);fill(k,'7c5440')
    for x in range(40,73,3): z=int(r.integers(0,2));fill((X>=x)&(X<x+2)&(Y>=60-z)&(Y<70),'4a2c28');fill((X==x)&(Y>=60-z)&(Y<70),'8a5a40');fill((X==x)&(Y==59-z),'c89060')
    for x,t0 in((46,51),(62,49)): 
        fill((X>=x)&(X<x+6)&(Y>=t0)&(Y<69),'3e2426');fill((X==x)&(Y>=t0)&(Y<69),'946048');fill((X>=x-1)&(X<x+7)&(Y>=t0-2)&(Y<t0),'6a3c30');fill((X==x+2)&(Y>=t0-9)&(Y<t0-2),'2a1820');fill((X>x+2)&(X<x+8-(np.abs(Y-(t0-7))))&(Y>=t0-9)&(Y<t0-4),'d83c34')
    q=np.abs(X-56)<(Y-54)*.55;fill(q&(Y>=54)&(Y<69),'a87048');fill(q&(Y>=54)&(Y<69)&(X>57),'704630');fill((np.abs(X-56)<2)&(Y>=62)&(Y<69),'ffa040')
    # 3 the tombs on the right, a pale green light under dead trees
    x0=np.arange(w);L=76-7*np.exp(-((x0-104)/17.)**2)-noise(2,w,1,9,53)[0]*2;fill((Y>=L),'4c5458');fill((Y>=L)&(Y<L+1),'94a494');fill((Y>=L)&(noise(h,w,2,5,54)>.66),'5c6664')
    fill((X>=97)&(X<112)&(Y>=60)&(Y<71),'78828a');fill((X>=108)&(X<112)&(Y>=60)&(Y<71),'525a68');q=np.abs(X-104)<(Y-54)*1.6;fill(q&(Y>=54)&(Y<60),'9ca4a4');fill(q&(Y>=54)&(Y<60)&(X>105),'687078');[fill((X==x)&(Y>=61)&(Y<70),'a8b0ac') for x in(98,101)];fill((X>=103)&(X<107)&(Y>=63)&(Y<71),'183428');fill((X>=104)&(X<106)&(Y>=65)&(Y<71),'70f0a0')
    for x,y in((90,72),(94,74),(115,72),(119,75),(110,76),(99,76)): fill((X>=x)&(X<x+3)&(Y>=y-3)&(Y<y+1),'8c969a');fill((X==x+2)&(Y>=y-3)&(Y<y+1),'5a6270');fill((X==x+1)&(Y==y-4),'a4aeac')
    for x,y,s in((117,71,1),(92,70,-1)): [fill((X==x+(s*(i-4)//2 if i>4 else 0))&(Y==y-i),'2a2230') for i in range(12)];[fill((X==x-s*i)&(Y==y-5-i),'2a2230') for i in range(4)]
    # 2 the forest of mist
    L=line(84,4,26,55);fill(Y>=L,'2c5450')
    def pine(x,y,s,a,b):
        for i in range(s): j=(i%4)*.55+i*.30;fill((np.abs(X-x)<=j)&(Y==y-s+i),a);fill((X<=x-j*.2)&(X>=x-j)&(Y==y-s+i),b)
        fill((X==x)&(Y>=y)&(Y<y+2),'2a2028')
    for x in sorted(range(1,130,5),key=lambda v:r.random()): 
        if abs(x-80)>7: pine(x+int(r.integers(-1,2)),84+int(r.integers(0,3)),int(r.integers(9,14)),'34605c','54847a')
    k=(Y>78)&(Y<88)&(noise(h,w,2,22,56)>.42);C[k]=C[k]*.45+col('c8dcd8')*.55
    for x in range(-1,131,7):
        if abs(x-77)>9: pine(x+int(r.integers(-1,3)),92+int(r.integers(0,3)),int(r.integers(12,17)),'24503c','447a50')
    k=(np.abs(Y-91-np.sin(X*.09)*1.4)<1.6)&(noise(h,w,2,18,57)>.38);C[k]=C[k]*.5+col('d8e8dc')*.5
    # 1 the green plains with their windmill
    L=93-noise(2,w,1,40,58)[0]*2;fill(Y>=L,'7cac4c');fill((Y>=L)&(Y<L+1),'c0d878');k=(Y>L+1)&(noise(h,w,2,9,59)>.62);fill(k,'94c05c');fill((Y>L+1)&(noise(h,w,2,7,60)<.26),'64944a')
    for a,b,c0 in((50,97,'e8c054'),(108,99,'e0b048')): k=(np.abs(X-a)<9)&(np.abs(Y-b)<2);fill(k,c0);fill(k&((X+Y)%3==0),'f8dc84')
    fill((np.abs(X-103)<=2+(Y-88)*.16)&(Y>=88)&(Y<98),'e4d4bc');fill((X>103)&(np.abs(X-103)<=2+(Y-88)*.16)&(Y>=88)&(Y<98),'b89c8c');q=np.abs(X-103)<=(Y-84)*.9;fill(q&(Y>=84)&(Y<88),'c84838');fill((X>=102)&(X<104)&(Y>=95)&(Y<98),'6a4030')
    for a,b in((58,103),(64,101),(115,105),(38,102),(20,100)): fill((np.abs(X-a)<4)&(np.abs(Y-b)<2.6),'3c7038');fill((np.abs(X-a+1)<2)&(Y>=b-2)&(Y<b),'568c40')
    # the road climbs through all of it, narrowing
    ys=np.array([112,100,93,85,77,71,64,57,53]);xs=np.array([82,86,79,76,82,79,84,82,83.]);ws=np.array([11,5.6,3.4,2.2,1.7,1.3,1,.8,.8])
    yy=Y[:,0];cx=np.interp(yy,ys[::-1],xs[::-1])[:,None];ww=np.interp(yy,ys[::-1],ws[::-1])[:,None];cx=cx+np.where(Y>92,np.sin((Y-92)*.3)*1.5,0);k=(np.abs(X-cx)<=ww)&(Y>=55);sh=np.where(Y<66,0,np.where(Y<78,1,np.where(Y<91,2,3)));P=np.array([col(s) for s in('8c5048','a88468','a8a084','e4c088')]);C[k]=P[sh][k];e=k&(X-cx>ww-1.2)&(Y>90);fill(e,'b88c5c')
    return Image.fromarray(np.dstack([np.clip(C,0,255),np.full((h,w),255)]).astype(np.uint8))
def clouds(): return [cloud(190-i*36,58-i*9,40+i) for i in range(3)]
JOBS=dict(st_floor=ground,st_sky=sky,st_far=far,st_mid=mid,st_back=back)
def everything():
    from concurrent.futures import ProcessPoolExecutor as Ex
    with Ex(5) as ex: R={k:ex.submit(f) for k,f in JOBS.items()};O=dict(st_wall=facades());O.update({k:v.result() for k,v in R.items()})
    O.update(st_vista=vista(),f_horse0=horse("leath",.50,("dark",.34),("dark",.42),False,1),f_horse1=horse("stone",.74,("paper",.86),("leath",.80),True,2));O.update({f"st_cloud{i}":c for i,c in enumerate(clouds())});return O
