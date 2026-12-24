"""What the slime king throws about: the wave that runs along the ground, the splash of his landing, the spout that comes out of the floor, the crests of the ring, and his crown, spinning.
Goo is a heap of round drops. Every pixel takes its light from the drop it belongs to, so it looks round and wet; the greens are those of his body, the line is black."""
import math
import numpy as np
from PIL import Image
from sprites import hx
from slimeking import CROWN,CP,grow
K,D,M,L,B,S=(hx(c) for c in('000000','2f5854','3b7d4f','63ab3f','a0c537','d8f088'))
def royalaxe():
    # Twelve poses of the king's gold-edged axe.
    from PIL import ImageDraw
    out=Image.new("RGBA",(42*12,42))
    for i in range(12):
        a=math.pi*i/6
        c,s=math.cos(a),math.sin(a)
        im=Image.new("RGBA",(42,42))
        d=ImageDraw.Draw(im)
        def poly(color,*xy):
            d.polygon([(round(21+x*c-y*s),round(21+y*c+x*s)) for x,y in xy],fill='#'+color)
        for j in range(2):
            for k in range(21):
                t=a+math.pi*j-k*.054
                x,y=round(21+17*math.cos(t)),round(21+17*math.sin(t))
                d.rectangle((x,y,x+1,y+int(k<12)),fill=(255,224,144,245-10*k))
        poly('1b101f',(-3,-14),(3,-14),(2,13),(3,15),(-3,15),(-2,12))
        poly('92332a',(-1,-6),(1,-6),(1,13),(-1,13))
        poly('ffc654',(-1,10),(1,10),(1,12),(-1,12))
        for v in [-1,1]:
            poly('190e1d',(v,-12),(v*6,-13),(v*9,-16),(v*13,-11),(v*14,-6),(v*12,1),(v*7,-3),(v,-4))
            poly('ffda73',(v,-11),(v*7,-12),(v*9,-14),(v*12,-10),(v*13,-6),(v*11,-2),(v*7,-4),(v,-5))
            poly('a84b28',(v,-10),(v*7,-11),(v*10,-9),(v*10,-5),(v,-6))
            poly('fff6ce',(v*10,-12),(v*12,-9),(v*12,-5),(v*11,-7))
        poly('462136',(-4,-8),(0,-13),(4,-8),(0,-3))
        poly('ff9949',(-2,-8),(0,-11),(2,-8),(0,-5))
        poly('fff6ba',(-1,-9),(0,-10),(1,-9),(0,-7))
        out.paste(im,(42*i,0))
    return out

def blur(a,n):
    for _ in range(n):
        for x in(0,1): q=np.pad(a,1,mode="edge");a=(q[1:-1,1:-1]*2+(q[:-2,1:-1]+q[2:,1:-1] if x else q[1:-1,:-2]+q[1:-1,2:]))/4
    return a
def goo(w,h,drops,cut=(),floor=None,soft=7,pal=None):
    """soft: over how many pixels the light bends; one body, however many drops it is made of"""
    Y,X=np.mgrid[0:h,0:w].astype(float);m=np.zeros((h,w),bool)
    for x,y,r in drops:
        if r>=.8: m|=np.hypot(X-x,Y-y)<=r
    for x,y,r in cut: m&=np.hypot(X-x,Y-y)>r
    if floor is not None: m&=Y<=floor
    a=np.pad(m.astype(float),6);
    if floor is not None: a[floor+7:]=a[floor+6]
    f=blur(a,soft);gy,gx=np.gradient(f);lit=(gy*.95+gx*.3)[6:-6,6:-6]*4.2
    if floor is not None: lit=lit-.16*np.clip(1-(floor-Y)/9,0,1)
    ink,*T=[hx(c) for c in pal] if pal else (K,D,M,L,B,S);o=np.zeros((h,w,4),np.uint8);o[grow(m)]=ink
    if floor is not None: o[floor+1:]=0
    for lo,c in zip((-9,-.2,.03,.2,.4),T): o[m&(lit>lo)]=c
    return Image.fromarray(o)
def strip(F): o=Image.new("RGBA",(F[0].width*len(F),F[0].height));[o.paste(f,(i*F[0].width,0)) for i,f in enumerate(F)];return o
TAU=2*math.pi
def surge(n=6):
    """a breaker of goo running to the right; the foot of its front stands at (46,38) of a 66x42 cell"""
    F=[]
    for i in range(n):
        t=i/n;w=lambda k,a=1.: a*math.sin(TAU*(t+k));P=[]
        for x in range(3,47):
            u=x/46;top=38-2-25*u**1.55-w(-u*2,1.5)*u*(1-u)*3
            for y in range(int(top)+3,39,3): P.append((x,y,3))
        P+=[(44+k*1.7,13.5+k*k*.32+w(k*.05,.8),4.6-k*.5) for k in range(7)]                                   # the lip, hanging over
        P+=[(55+w(.1),24+((t*2)%1)*9,1.9*(1-(t*2)%1)+.4),(49+w(.5),37,3),(53+w(.8),38,2.2)]                    # it drips, and pushes a little ahead of it
        for k in range(4): v=(t+k/4)%1;P.append((40-v*30,11-math.sin(v*math.pi)*8+v*13,2.3*(1-v)+.4))
        f=goo(66,42,P,cut=[(56,27+w(.3,.7),9.4)],floor=38).copy();p=f.load()
        for k in range(5):                                                                                   # light running up its back
            v=(t+k/5)%1;n=int(5+9*math.sin(v*math.pi))
            for q in range(n):
                x=int(8+v*32+q*.8);y=int(37-(3+k*3.1%9)*(x/46)-20*(x/46)**1.8*(.35+.5*(k*.37%1)))
                if p[x,y][:3] in(M[:3],L[:3]): p[x,y]=L if p[x,y][:3]==M[:3] else B
        F.append(f)
    return strip(F)
def minisplash():
    """A low skirt of slime and two beads flung out from each side of the landing."""
    frames=[]
    for i in range(9):
        drops=[]
        for side in (-1,1):
            # Spread over the ground, then break up at the edges.
            edge=14+min(i,4)*2
            for x in range(5+2*i,edge+1):
                drops.append((28+side*x,15,2.4-i*.21+.8*math.cos(x)))
            for speed,height,radius,duration in ((14,5,1.8,6),(8,9,1.55,8)):
                t=(i+.25)/duration
                if t>1: continue
                x=10+speed*t
                y=4*t*(1-t)*(height+side)
                # The tips detach as the splash rises.
                for u in np.linspace(min(1,i*.45),1,8):
                    drops.append((28+side*(9+(x-9)*u),14-y*u,radius*(1-.42*t)*(.6+.4*u)))
        frames.append(goo(56,16,drops,floor=15,soft=2))
    return strip(frames)

def splash(big,n=7):
    """goo thrown up on both sides of where he comes down; the middle of the ground at (w/2,h-4)"""
    w,h,R,V=(190,84,34,1.) if big else (124,50,28,.62);F=[]
    for i in range(n):
        a=(i+.7)/n;P=[]
        for s in(-1,1):
            for an,v,r in((20,62,3.4),(36,88,4.6),(50,70,3.6),(63,98,4.4),(78,74,3.2)):                        # five tongues, each with a round head
                an=math.radians(an+s*3);v*=V*(1+.08*s);last=1-max(0,a-.35)*1.35
                for j in range(41):
                    u=j/40
                    if a>.55 and u<=.93 and j%14: continue
                    if u<(a-.32)*1.7: continue                                                                # the stems let go from below
                    X=R*(.55+.45*math.cos(an))+math.cos(an)*v*a*1.35*u;Y=(math.sin(an)*v*a*2.1-88*V*a*a*1.25)*u
                    if Y>-2: P.append((w/2+s*X,h-4-Y,(r if u>.93 else r*(.42+.25*(1-u)))*last*(1 if big else .74)))
            for j in range(12): P.append((w/2+s*(R*.35+j*(3+5*a)*(1 if big else .7)),h-3,(7.5-j*.45)*(1-a)**.8*(1 if big else .7)))
        F.append(goo(w,h,P,floor=h-4,soft=5))
    return strip(F)
def spout():
    """8 frames of 44x92, the ground at y=88: it breaks out, stands, and falls back"""
    F=[]
    for i,(H,W) in enumerate(((16,1.),(50,1.05),(74,1.),(78,.95),(70,.9),(48,.75),(24,.6),(8,.45))):
        P=[];t=i*.21
        for j in range(int(H/4)+1): u=j*4/max(H,1);P.append((22+math.sin(u*5-i*1.3)*2.2*u,88-j*4,(7.6-3*math.sin(min(1,u)*math.pi*.8))*W))
        if i<6:
            y=88-H;P+=[(22+math.sin(5-i*1.3)*2,y,8.6*W),(15,y+4+i,5*W),(29,y+5+i,4.6*W),(11-i*.6,y+10+i*3,3*W),(33+i*.6,y+12+i*3,2.8*W)]
        for s in(-1,1):
            for j in range(3): P.append((22+s*(7+j*3.4),88-j*(1.5 if i>4 else 0)-max(0,2-j)*2,(5.4-j*1.2)*(1 if i<5 else .7)))
            u=i/7;P.append((22+s*(6+15*u),88-H*.5-20*u+46*u*u,2.4*(1-u)+.6))
        F.append(goo(44,92,P,floor=88))
    return strip(F)
def boil(n=6):
    """the ground before the spout: a puddle that bubbles, 40x16, ground at y=12"""
    F=[]
    for i in range(n):
        t=i/n;P=[(20+j*3.6,13.5,3.4-abs(j)*.45) for j in range(-4,5)]
        for k,(x,r) in enumerate(((12,3.),(21,3.8),(28,2.8))): u=(t+k*.37)%1;P.append((x,12-u*4,r*math.sin(u*math.pi)))
        F.append(goo(40,16,P,floor=13))
    return strip(F)
def crest(n=6):
    """one tooth of the ring that runs out over the floor, 18x18, ground at y=15"""
    F=[]
    for i in range(n): s=math.sin(TAU*i/n);F.append(goo(18,18,[(4,15,3.6),(9,14,5),(14,15,3.6),(9+s,9-s,3.6),(9+s*1.6,5.5-s*1.6,2.1)],floor=16))
    return strip(F)
def stones():
    """a blow that runs through the ground: three slabs break out and sink again. 5 frames of 26x32, ground at y=28"""
    INK,E1,E2,E3,E4=(hx(c) for c in('000000','4a2c28','7c4a34','b07848','e8bc80'));F=[]
    for i,up in enumerate((.5,1.,.94,.6,.25)):
        o=np.zeros((32,26,4),np.uint8);Y,X=np.mgrid[0:32,0:26].astype(float);A=np.zeros((32,26),bool);S=[]
        for x,w,h,l in((7,4.6,13,-3.2),(18.5,4.4,11,3.6),(12.5,5.6,23,1.2)):
            h*=up;t=np.clip((28-Y)/max(h,1),0,1.2);c=x+l*t;r=w*(1-t**1.5*.82);m=(Y<=28)&(t<=1)&(np.abs(X-c)<=r);S.append((m,c,r,t));A|=m
        o[grow(A)]=INK
        for m,c,r,t in S:
            e=grow(m)&~m&A;o[e]=INK;o[m]=E2;o[m&(X<c-r*.05)]=E3;o[m&(X<c-r*.55)]=E4;o[m&(X>c+r*.5)]=E1;o[m&(((X*2+Y*3)%17)<1.2)]=E1
        o[29:]=0
        for k in range(7):                                                                                    # clods
            a=math.radians(25+k*21);v=(9+k*5%7)*(1+i*.35);x=int(13+math.cos(a)*v);y=int(26-math.sin(a)*v*1.1+i*i*1.3)
            if 1<x<24 and 1<y<28 and i<4: o[y:y+2,x:x+2]=E2;o[y,x]=E4
        F.append(Image.fromarray(o))
    return strip(F)
# ---- the goblin king: what his axe does to the ground, what his people throw, and what the crown lets him throw
ROCK=dict(own=('000000','3c2224','6c4434','a07048','dca870','ffd070','f08838'),crown=('000000','241440','4c2c78','7c50b0','b890e8','ffffff','c060f8'))
def slabs(k):
    """the ground breaking open in a line: 6 frames of 46x64, ground at y=60, leaning the way the blow runs (right)"""
    ink,e1,e2,e3,e4,g1,g2=(hx(c) for c in ROCK[k]);F=[]
    for i,up in enumerate((.42,.9,1.,.96,.6,.22)):
        o=np.zeros((64,46,4),np.uint8);Y,X=np.mgrid[0:64,0:46].astype(float);A=np.zeros((64,46),bool);S_=[]
        for x,w,h,l in((13,4.6,14,-3),(32,4.8,17,6),(18,5.4,23,1),(26,6,28,4)):
            h*=up;t=(60-Y)/max(h,1);c=x+l*np.clip(t,0,1);v=np.clip(t,0,1);r_=w*np.where(v<.62,1-.18*v,.89*(1-(v-.62)/.38));m=(t>=0)&(t<=1)&(X-c<=r_)&(c-X<=r_*(1+.25*(v>.4)*(v<.62)));S_.append((m,c,r_,v,h));A|=m
        o[grow(A)]=ink
        for n,(m,c,r_,v,h) in enumerate(S_):
            o[grow(m)&~m&A]=ink;o[m]=e2;q=(X-c)/np.maximum(r_,.5);o[m&(q<.1)]=e3;o[m&(q<-.45)]=e4;o[m&(q>.55)]=e1
            vein=np.abs(q-.15-.35*np.sin(Y*.45+n*2))<1.3/np.maximum(r_,1);o[m&vein&(v<.72)]=g2 if i in(1,2,3) else e1                                      # it still glows inside
            if i in(1,2): o[m&vein&(v<.34)]=g1
        o[61:]=0
        glow=(np.abs(X-22)<14*(1-i*.12))&(Y>=58-(2 if i<3 else 0)-np.abs(np.sin(X*1.1+i))*3)&(Y<=60)
        if i<4: o[glow]=g2;o[glow&(Y>=59)]=g1
        q=np.random.default_rng(5)
        for _ in range(9):                                                                                    # splinters
            an=math.radians(q.uniform(25,150));v=q.uniform(12,24)*(.45+i*.2);x=round(24+math.cos(an)*v);y=round(48-math.sin(an)*v+i*i*2.2)
            if 1<x<43 and 1<y<58 and i<5: o[y:y+2,x:x+2]=e1;o[y,x:x+2]=e3;o[y,x]=e4
        F.append(Image.fromarray(o))
    return strip(F)
def dust(n=7):
    """where he lands: dust rolling out both ways and stones thrown up, 170x64, ground at y=60"""
    F=[];q=np.random.default_rng(8);C=[(q.uniform(28,152),q.uniform(60,120),int(q.integers(2,5))) for _ in range(16)]
    for i in range(n):
        a=(i+.6)/n;P=[]
        for s in(-1,1):
            for j in range(9): P.append((85+s*(22+(j*5+6)*(.35+a*1.0)),59-(1.5+j%3*3.2)*(1-a*.3)-(j%2)*a*7,(8.5-j*.45)*(1-a)**.75*(.7+.3*min(1,a*4))))
        f=goo(170,64,P,floor=60,soft=5,pal=('5a4238','a88468','cdb08c','e6d2ae','f6ead0','ffffff'));p=f.copy();o=np.array(p)
        for an,v,z in C:
            x=int(85+math.cos(math.radians(an))*v*a*1.05);y=int(58-math.sin(math.radians(an))*v*a*1.5+118*a*a)
            if 2<x<164 and 2<y<59: o[y:y+z,x:x+z]=hx('4a2c28');o[y:y+z-1,x:x+z-1]=hx('7c4a34');o[y,x:x+z-1]=hx('dca870')
        F.append(Image.fromarray(o))
    return strip(F)
FIRE=('fff8dc','ffe070','ffb038','f0702c','b83c28','6c2028')
def layers(w,h,sets,ink,floor=None,cut=()):
    """flat nested shapes, dark rim to white heart, the way the pack paints fire. sets: [(drops, colour), ...] from the outside in"""
    o=np.zeros((h,w,4),np.uint8);Y,X=np.mgrid[0:h,0:w].astype(float);out=None
    for drops,c in sets:
        m=np.zeros((h,w),bool)
        for x,y,r in drops:
            if r>=.7: m|=np.hypot(X-x,Y-y)<=r
        for x,y,r in cut: m&=np.hypot(X-x,Y-y)>r
        if floor is not None: m&=Y<=floor
        if out is None: out=m;o[grow(m)]=hx(ink)
        else: m&=out
        o[m]=hx(c)
    if floor is not None: o[floor+1:]=0
    return o
def meteor(n=6):
    """a burning stone out of a catapult, coming down to the left; 84x108, the stone's middle at (20,90)"""
    F=[];d=(.40,-.917)
    for i in range(n):
        t=i/n;S=[]
        for k,(wd,L,c) in enumerate(((1,1,FIRE[4]),(.8,.86,FIRE[3]),(.6,.7,FIRE[2]),(.42,.52,FIRE[1]),(.24,.36,FIRE[0]))):
            P=[]
            for j in range(34):
                u=j/33;a=math.sin(TAU*(u*1.6-t)+k*.3)*5*u*(1-.25*k*.5);P.append((20+d[0]*u*92*L-d[1]*a,88+d[1]*u*92*L+d[0]*a,(12.5*(1-u)**.75+.6)*wd))
            for q in range(3):                                                                               # licks that tear off sideways
                v=(t+q/3)%1;sd=1 if q%2 else -1;P.append((20+d[0]*(20+v*66)-d[1]*sd*(7+v*8),88+d[1]*(20+v*66)+d[0]*sd*(7+v*8),(4.6*(1-v)+.4)*wd))
            S.append((P,c))
        o=layers(84,108,S,'3c1018');Y,X=np.mgrid[0:108,0:84].astype(float);r=np.hypot(X-20,Y-90);R=8.4+.9*np.sin(np.arctan2(Y-90,X-20)*5+i*1.2);m=r<=R
        o[grow(m)&~m]=hx('24101c');o[m]=hx('4a2c30');o[m&((X-20)*.5+(Y-90)<-2.5)]=hx('7c4a3c');o[m&(np.abs(np.sin((X-20)*.55+(Y-90)*.35+i)*3+(Y-90)*.5)<.8)]=hx('ffb038');o[m&((X-20)*-.4+(Y-90)>5.2)]=hx('ffe070')
        F.append(Image.fromarray(o))
    return strip(F)
def boom(n=9):
    """where it strikes: a flash, a crown of flame, then smoke that rolls up and thins out. 132x104, ground at y=98"""
    F=[]
    for i in range(n):
        a=i/(n-1);o=np.zeros((104,132,4),np.uint8);im=Image.fromarray(o);g=np.random.default_rng(4)
        if i>=2:                                                                                             # smoke behind and above the fire
            b=(i-2)/6;P=[(66+math.cos(j*TAU/9)*(17+17*b)*(1+.12*(j%2)),80-26*b-math.sin(j*TAU/9)*(13+13*b),(13.5-(j%3)*1.6)*(1 if b<.4 else max(0,1-(b-.4)*1.35))) for j in range(9)]
            for s_ in(-1,1): P+=[(66+s_*(26+j*7+b*20),95-j%2*3-b*4,(7.5-j)*(1-b)) for j in range(4)]
            cut=[(66+math.cos(j*2.3+1)*16*b,80-26*b-math.sin(j*2.3+1)*14*b,(b-.35)*24) for j in range(3)] if b>.35 else ()
            im.alpha_composite(goo(132,104,P,cut=cut,floor=98,soft=5,pal=('1c1420','3a2c38','54424c','74605f','9c857c','c4b09c')))
        if i<7:
            R=(15,29,36,38,34,27,18)[i];lift=max(0,i-3)*6;S=[]
            for k in range(5):
                if i==0 and k<3: continue
                if i>=4 and k>=(5,4,3)[i-4]: continue
                q=(1,.8,.6,.41,.22)[k];P=[(66,92-lift,R*.55*q)]
                for m_,an in enumerate((4,24,47,70,92,113,136,158,176)):
                    A=math.radians(an+math.sin(m_*2.1+i*.7)*6);L=R*(1.0+.34*((m_*5+i)%3)/2)*q*(1.15 if 40<an<140 else 1.25 if an in(4,176) else .95)
                    for j in range(14): u=j/13;bend=math.sin(u*3+m_+i*.8)*3.2*u*q;P.append((66+math.cos(A)*u*L+bend*math.sin(A),92-lift-math.sin(A)*u*L+bend*math.cos(A)*.5,(R*.3*(1-u)**.9)*q**.7+.5))
                S.append((P,FIRE[4-k]))
            cut=[(66+math.cos(j*2.1+.6)*R*.5,90-lift-abs(math.sin(j*2.1+.6))*R*.6,(i-3)*3.6) for j in range(3)] if i>3 else ()
            im.alpha_composite(Image.fromarray(layers(132,104,S,'3c1018',floor=98,cut=cut)))
        o=np.array(im)
        for _ in range(16):                                                                                  # sparks with tails
            an=math.radians(g.uniform(12,168));v=g.uniform(46,82);b=min(1,.18+a*1.25);x=66+math.cos(an)*v*b;y=92-math.sin(an)*v*b*1.05+34*b*b;L=int(g.integers(2,6)*(1-a))
            if 0<i<7:
                for z in range(L+1):
                    X=round(x-math.cos(an)*z);Y=round(y+math.sin(an)*z-z*b*.6)
                    if 0<X<130 and 0<Y<97: o[Y:Y+(2 if z==0 else 1),X:X+(2 if z==0 else 1)]=hx(FIRE[min(4,(0 if z==0 else 1+z//2)+i//3)])
        F.append(Image.fromarray(o))
    return strip(F)
def scorch(n=4):
    """what stays on the ground: burnt earth that goes out. 56x10, ground line at y=4"""
    F=[]
    for i in range(n):
        Y,X=np.mgrid[0:10,0:56].astype(float);e=((X-28)/(25+np.sin(X*.9)*1.6))**2+((Y-4.5)/3.6)**2;o=np.zeros((10,56,4),np.uint8);o[e<1]=hx('1c1018');o[e<.62]=hx('38201f')
        v=(e<.75)&(np.abs(np.sin(X*.42)*2.2+4.5-Y)<.7)|(e<.7)&((X*7+Y*3)%23<1)
        if i<3: o[v]=hx(('ffe070','f0702c','8c3024')[i])
        F.append(Image.fromarray(o))
    return strip(F)
def ring(c1,c2,c3,n=8):
    """a warning on the ground: a ring that turns, seen flat. 52x14, ground line at y=6"""
    F=[]
    for i in range(n):
        Y,X=np.mgrid[0:14,0:52].astype(float);dx=(X-25.5)/23;dy=(Y-6.5)/5.6;e=np.hypot(dx,dy);a=np.arctan2(dy,dx)/TAU;o=np.zeros((14,52,4),np.uint8)
        o[e<.98]=hx(c3)[:3]+(120,);b=(e<=1.04)&(e>.8);o[b]=hx(c1);o[b&(((a+i/n/6)*6)%1<.38)]=hx(c2);o[(e<.56)&(e>.42)&(((a-i/n/4)*4)%1<.6)]=hx(c1);F.append(Image.fromarray(o))
    return strip(F)
def beam(n=8):
    """the crown's own light, straight up out of the ground: 60x132, ground at y=126"""
    C=('2c0c50','7c2cc8','b45cf0','e0a8ff','ffffff');F=[]
    for i in range(n):
        W_=(3,13,15,14,12,8,4,0)[i];o=np.zeros((132,60,4),np.uint8);Y,X=np.mgrid[0:132,0:60].astype(float);u=(126-Y)/118
        if W_:
            w=W_*(1+.10*np.sin(Y*.33+i*2.1)+.06*np.sin(Y*.9-i*3))*np.clip((1-u)/.24,0,1)**.7*(1+1.0*np.clip(1-u/.10,0,1)**2);d=np.abs(X-29.5-np.sin(Y*.12+i)*.8);m=(d<=w)&(u>=0)&(u<=1)
            if i>4: m&=np.sin(Y*.42+i*5)>-.75+.45*(i-4)
            o[grow(m)]=hx(C[0])
            for q,c in((1,C[1]),(.78,C[2]),(.52,C[3]),(.3,C[4])): o[m&(d<=w*q)]=hx(c)
            for k in range(4):                                                                               # bands that wind round it
                y0=126-((k*31+i*13)%112);a=(X-29.5)/(W_+6.5);yy=y0+a*5+np.sqrt(np.clip(1-a*a,0,1))*4;b=(np.abs(a)<1)&(np.abs(Y-yy)<1.3)&(y0>26)&(0<i<6);o[b]=hx(C[3] if k%2 else C[4])
        g=np.random.default_rng(3);k_=i/(n-1)
        for q in range(12):
            an=math.radians(g.uniform(15,165));v=g.uniform(14,30);x=round(29.5+math.cos(an)*v*(.35+k_));y=round(122-math.sin(an)*v*(.4+k_*2.2))
            if 1<x<57 and 1<y<125 and i: z=2 if i<5 else 1;o[y:y+z,x:x+z]=hx(C[2+q%3])
        o[127:]=0;F.append(Image.fromarray(o))
    return strip(F)
def arc(n=4):
    """what flies off the axe: a crescent running to the right, 40x36, its middle at (24,18)"""
    F=[]
    for i in range(n):
        Y,X=np.mgrid[0:36,0:40].astype(float);d=np.hypot((X-15)/1.02,Y-18);m=(d<=16)&(np.hypot(X-(7-(i%2)),Y-18)>15);o=np.zeros((36,40,4),np.uint8);o[grow(m)]=hx('1c0c34')
        o[m]=hx('6c2ca8');o[m&(d>8.5)]=hx('b45cf0');o[m&(d>12)]=hx('f0c0ff');o[m&(d>14)]=hx('ffffff')
        for k in range(5): x=int(12-((i*3+k*5)%13));y=7+k*5;o[y,max(0,x):x+6]=hx(('b45cf0','6c2ca8')[k%2])
        F.append(Image.fromarray(o))
    return strip(F)
def crown():
    c=Image.new("RGBA",(27,27))
    for j,r in enumerate(CROWN):
        for i,ch in enumerate(r):
            if ch!='.': c.putpixel((i+4,j+9),hx(CP[ch]))
    F=[]
    for i in range(8):
        b=c.resize((27*8,27*8),0).rotate(-45*i,0);p=b.load();f=Image.new("RGBA",(27,27))
        for y in range(27):
            for x in range(27):
                q={}
                for v in range(1,8,2):
                    for u in range(1,8,2): k=p[x*8+u,y*8+v];q[k]=q.get(k,0)+1
                k=max(q,key=q.get);f.putpixel((x,y),k if k[3] else (0,0,0,0))
        F.append(f)
    return strip(F)
def slime_jump():
    """A short squash, a single airborne arc, then a grounded squash.
    The foot stays on row 56. Only moveBody supplies the height of the leap.
    """
    def pose(w,h,tilt,tail_y,tail_x,ground=False):
        y,x=np.mgrid[0:100,0:100]
        u=x-49.5
        v=56-y
        # A rounded leading edge and a trailing tip that follows the momentum.
        t=(v-.5)/(h-2)
        cx=tilt*(t-.5)
        r=w*.5*np.sqrt(np.clip(1-((t-(.27 if ground else .5))/(.73 if ground else .5))**2,0,1))
        body=(t>=0)&(t<=1)&(abs(u-cx)<=r)
        for q in np.linspace(0,1,18):
            X=-(w*.27+(tail_x-w*.27)*q)
            Y=h*.42+(tail_y-h*.42)*q
            body|=((u-X)**2+(v-Y)**2<=max(.7,min(w,h)*.31*(1-q)+.6)**2)&(v>=1)
        ink=np.zeros((100,100,4),np.uint8)
        ink[grow(body)]=K
        ink[body]=D
        s=(u-cx)/w
        edge=t+1.25*s**2
        ink[body&((abs(s)>.39)|(t<.27+.09*np.sin(12*s)))]=M
        ink[body&((edge>.80)|(s<-.42)&(t>.2))]=L
        ink[body&(((s+.03)/.34)**2+((t-.83)/.32)**2<1)]=B
        ink[body&(s<-.34)&(t>.42)&(t<.66)]=B
        ink[body&(t<.15+.045*np.sin(17*s))]=D
        ink[body&((s-.33)**2+(t-.27)**2<.009)]=L
        return Image.fromarray(ink)
    # Idle width through full compression. Reuse the sequence in reverse on impact.
    ground=[pose(w,h,0,2,tip,True) for w,h,tip in
            [(16,11,11),(18,10,12),(20,9,12),(22,8,13),(24,7,14)]]
    air=[pose(*p) for p in [
        (16,12,4,2,11),(13,16,6,2,10),(13,17,6,3,9),(14,16,5,4,9),
        (15,15,3,5,9),(16,14,1,6,9),(16,14,0,7,9),(16,14,-1,8,9),
        (15,15,-3,10,9),(14,16,-5,12,9),(13,17,-6,14,10)]]
    return strip(ground+air)

def everything(): return dict(fx_minisplash=minisplash(),slime_jump=slime_jump(),fx_surge=surge(),fx_splash=splash(True),fx_splat=splash(False),fx_spout=spout(),fx_boil=boil(),fx_crest=crest(),fx_stones=stones(),fx_slab=slabs('own'),fx_slab2=slabs('crown'),fx_dust=dust(),fx_boom=boom(),fx_meteor=meteor(),fx_scorch=scorch(),fx_mark=ring('ff5a30','ffd060','c83c28'),fx_rune=ring('b45cf0','f0c0ff','5a1c98'),fx_beam=beam(),fx_arc=arc(),fx_crown=crown())
if __name__=="__main__":
    import sys
    O=everything();O={k:v for k,v in O.items() if len(sys.argv)<3 or k in sys.argv[2].split(',')};w=max(o.width for o in O.values());b=Image.new("RGBA",(w,sum(o.height+4 for o in O.values())),(208,120,90,255));y=0
    for o in O.values(): b.alpha_composite(o,(0,y));y+=o.height+4
    b.resize((b.width*2,b.height*2),0).save(sys.argv[1])
