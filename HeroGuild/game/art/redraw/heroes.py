"""The player's three spirits. 200x200 frames, feet at (100,112), facing right, drawn at half size in the 320x180 fight world (= one screen pixel each).
One frame = one pose: where the hip, feet, hands and blade are. Coordinates from rig.py: (0,0) on the ground between the feet, y down."""
import math
import numpy as np
from rig import *
from kids import KEY
def K(**o): return dict(KEY,**{'1':'2e3448','2':'5c6880','3':'98a8b8','4':'e4f0f4','g':'e4ac50','G':'fbdc8c'},**o) if not o else {**KEY,'1':'2e3448','2':'5c6880','3':'98a8b8','4':'e4f0f4','g':'e4ac50','G':'fbdc8c',**o}
RED=K(H='4e1430',h='982440',l='d84850',L='ff947c',i='2f8f9c');BLOND=K(H='7a4830',h='b07838',l='dca850',L='f8dc90',i='3f7fc0');DUSK=K(H='2c1e2c',h='54383c',l='7c5648',L='a47c5c',i='8a5a30')
SW=["......l..l........","..l..lL.lLl.......","..hl.LLLLLL1111...","..hllLLLL1344432..",".hhlLLLL134443332.",".hlLLLl1g344333321","hhlLllh13222222221",".hllhhl11lLlhllh1.",".hhlhHlhllhslhshh.","hHhhshsshtsstssh..",".hHSseesstseess...",".HHDswesstswees...","..HSsiesstssies...","...SSbssssssbb....","....SSssmmsss.....",".....DSSSsss......"]
SWB=["......l...l.......","...l.lLl.lL.......","...hlLLLLLLl11....","..hllLLLLLLLL131..",".hhlLLlLLLLLll131.",".hlLLllLLlLLLl1g1.","hhlLlhlLLhlLLll11.",".hllhhlLlhllLlhl..",".hhlhhllhhlllhll..","hHhlhhlhhhllhhlh..",".hhHhhlhHhlhhhh...",".HhHhhhhHhhhhH....","..HHhHhhHhhHhH....","...HHhHhHHhHH.....","....HHHHHHHH......"]
FACE=["......hhhhhh......","....hhlllllhh.....","...hllllllllhh....","..hhlllllllllh....","..hllllllllllhh...","..hlhhlllhllhlh...","..hhhhhlhshlshh...","..Hhhshssttsssh...","..hHSseesstseess..","..HHDswesstswees..","...HSsiesstssies..","....SSbssssssbb...",".....SSssmmsss....","......DSSSsss....."]
ARCH=["......hhllll......","....hhlLLLLLll....","...hllLLLLLLLll...","..hhlLLLLLLLLLll..","..hlLLlLLLLlLLLl..","..hlLllhLLLllhLll.",".hhlllhhllLlhlhll.",".hllhhhllhlshlshh.",".hllhHhhsshtsshh..",".hlhshssttsssssh..",".hhSseesstseess...",".hhDswesstswees...",".lhSSsiesstssies..",".lh.SSbssssssbb...",".hl..SSssmmsss....","..h...DSSSsss....."]
A0=dict(hip=(0,-13),lean=1,sq=0,head=(0,0),tilt=0,nf=(-4,0),ff=(5,0),nh=(-6,9),fh=(9,9),blade=-28,cape=(-9,15),back=False,over=True,wind=0,shut=False,z=0,x=0)
def pose(**k): return {**A0,**k}
def figure(who,p,R=None):
    """draws one body and returns the Rig before outlining, plus where the hands are"""
    R=R or Rig();ox,oz=p['x'],-p['z'];O=lambda q:(q[0]+ox,q[1]+oz);H=O(p['hip']);S=(H[0]+p['lean'],H[1]-11+p['sq']);W=p['wind'];Q=dict(sw=dict(leg='slate',boot='leather',sl='slate',top='slate',tab='bone',glove='leather'),soldier=dict(leg='brown',boot='iron',sl='rust',top='rust',tab='mail',glove='leather'),archer=dict(leg='leather',boot='leather',sl='forest',top='forest',tab='leather',glove='leather'))[who]
    ns,fs=(S[0]-5.4,S[1]+2.6),(S[0]+4.8,S[1]+2);bk=p['back'];A=lambda q:(S[0]+q[0],S[1]+q[1])
    # behind everything: cape, quiver, hair or scarf that trails
    cx,cy=p['cape']
    if who=='sw' and not bk:
        a,b=(S[0]-4,S[1]+.5),(S[0]+3,S[1]+1);t=(S[0]+cx,S[1]+cy);m=(S[0]+cx*.62-1,S[1]+cy*.45);nx,ny=-cy,cx;d=math.hypot(nx,ny) or 1;nx,ny=nx/d*5,ny/d*5
        k=R.poly([a,(m[0]+nx*.7,m[1]+ny*.7),(t[0]+nx*.9,t[1]+ny*.9),(t[0]-nx*.2,t[1]-ny*.2+1.4),(t[0]-nx*.9,t[1]-ny*.9),(m[0]-nx,m[1]-ny),b]);v=((R.X-t[0])*nx+(R.Y-t[1])*ny)/25;R.part(k,'rose',2-np.where((np.floor(v*4.2+W)%3)==0,1,0)+(v>.6)*1.-(v<-.55)*1.);e=((R.X-S[0])*cx+(R.Y-S[1])*cy)/(d*d);R.part(k&(e>.84),'crimson',2-(v<0)*1.,False)
    if who!='sw':
        q=(S[0]-7,S[1]+5);top=(S[0]-11,S[1]-5)
        if bk: q,top=(S[0]-2,S[1]+8),(S[0]+4,S[1]-5)
        for i,a in enumerate((-2,0,2)): R.line((top[0]+a,top[1]),(top[0]+a*1.4-2,top[1]-5),'e8bc78');R.limb([(top[0]+a*1.4-1.6,top[1]-4),(top[0]+a*1.4-2.6,top[1]-6.4)],2,('red','white','red')[i],2)
        R.limb([q,top],[5,6],'leather',2);R.limb([(top[0]-2.4,top[1]+1.2),(top[0]+2.4,top[1]+.4)],1.8,'gold',2)
    sc='red' if who!='sw' else None
    if sc and not bk:
        t=[(S[0]-4,S[1]+1),(S[0]-8-W*3,S[1]+3-W*3),(S[0]-10-W*8,S[1]+7-W*7)];R.limb(t,[3.6,3.6,2.4],sc,1.6)
    if p.get('town') and who=='archer': bow(R,(S[0]-11,S[1]+7),None,deg=190,size=16)          # in town the bow hangs on the back
    # legs
    def leg(foot,near):
        hp=(H[0]+(-2.2 if near else 2.4),H[1]);f=O(foot);an=(f[0],f[1]-2.4);kn,an=ik(hp,an,6.2,6.4,-1);b=2. if near else 1.2;R.limb([hp,kn],[5.4,4.8],Q['leg'],b);R.limb([kn,an],[4.4,3.8],Q['boot'],b)
        up=min(3,max(0,-foot[1])*.35);R.limb([(an[0]-.4,an[1]+.7),(an[0]+3.2,an[1]+.9+up*(1 if foot[0]<H[0]-ox-3 else -.6))],[3.4,3],Q['boot'],b);R.limb([(kn[0]-1.6,kn[1]+1.8),(kn[0]+1.8,kn[1]+1.6)],1.6,Q['boot'],b+.9)
        if who=='soldier': R.ball(kn[0]+.6,kn[1],2.4,2.4,'iron',1.8 if near else 1)
    leg(p['ff'],False);leg(p['nf'],True)
    def arm(hand,near):
        sh=ns if near else fs;el,ha=ik(sh,A(hand),5.8,5.8,1 if near else .999);b=2. if near else 1.5;w=((el[0]*.45+ha[0]*.55),(el[1]*.45+ha[1]*.55));R.limb([sh,el],[4.4,3.8],Q['sl'],b);R.limb([el,w],[3.8,3.4],Q['sl'],b);R.limb([w,ha],[3.8,3.2],Q['glove'],b+.2);R.ball(ha[0],ha[1],1.9,1.9,'skin' if who!='soldier' else 'leather',2);return ha
    far=None
    if not p['over']: far=arm(p['fh'],False);weapon(R,who,p,far,A)
    # torso, in its own leaning coordinates: d down the spine, u across
    n=11.-p['sq'];d=(R.Y-S[1]);u=R.X-(S[0]-p['lean']*d/n);long=dict(sw=14.5,soldier=15,archer=15)[who]+0*n;hw=np.where(d<n-2,6.4-np.maximum(0,d-2)*.12,5.4+(d-n+2)*.32)+(0)
    m=(d>=-.6)&(d<=long)&(np.abs(u)<=hw);sway=u+W*np.maximum(0,d-n)*.5;t=2.1-u*.17-np.maximum(0,d-n)*.08;R.part(m,Q['top'],np.where((d>n)&(np.floor(sway+40)%4==0),t-.9,t))
    if bk:
        if who=='sw': k=(d>=0)&(d<=long+1)&(np.abs(u+W)<=hw+1.4);R.part(k,'rose',2-u*.1-np.where(np.floor(u*1.0+W*d*.12+30)%4==0,1,0));R.part(k&(d>=long-.6),'crimson',2)
        else: R.part(m&(np.abs(u+d*.6-4)<1.2),'leather',2.2)
    else:
        if who=='sw':
            k=m&(np.abs(u-.8)<=3.5+np.maximum(0,d-n)*.1);R.part(k,'bone',2.5-u*.2-(d>n+1)*(np.floor(sway+40)%3==0)*.9);R.part(k&(d>=long-1.2),'gold',2.4-u*.12,False)
            for a,b in((0,3),(-1,4),(0,4),(1,4),(2,4),(0,5),(0,6),(0,7)): x,y=S[0]-p['lean']*(b+.5)/n+1+a,S[1]+b;R.dot(x,y,'d84850' if a<1 else '982440')
        if who=='soldier':
            k=m&(d<n-1.4);R.part(k,'mail',np.where((np.floor(u)+np.floor(d))%2==0,2.6,1.6)-u*.12);k=m&(np.abs(u-.8)<=3.4)&(d>1);R.part(k,'red',2.3-u*.2-(d>n+1)*(np.floor(sway+40)%3==0)*.9);R.part(k&(np.abs(u-1)<.7)&(d>3)&(d<n-1),'gold',2.6,False);R.part(k&(np.abs(u-1)<2.1)&(np.abs(d-5.5)<.6),'gold',2.6,False)
        if who=='archer':
            k=m&(d<n-1)&(np.abs(u-1)>1.4);R.part(k,'leather',2.2-u*.16);R.part(m&(np.abs(u+d*.75-3.4)<1.1)&(d<n),'wood',2.2);R.part(m&(d>=long-1.1),'gold',1.6-u*.1,False)
    k=m&(d>=n-2)&(d<n);R.part(k,'leather',2.4-u*.16);
    if not bk: R.part(k&(np.abs(u-1)<1.4),'gold',2.8,False)
    if who=='archer' and not bk: R.ball(S[0]-p['lean']-4,H[1]+2.4,2.2,2.4,'leather',2.)
    bowed=who=='archer' or p.get('bow')
    if p['over'] and bowed: far=arm(p['fh'],False);weapon(R,who,p,far,A)                   # string and bow pass behind the face
    if p.get('town') and who!='archer' and not bk:                                          # in town the sword stays in its sheath at the hip
        h=(H[0]-1.6,H[1]-1.2);a=208-W*10;m,_,_=R.seg(polar(h,a,2),polar(h,a,24),4.4,3);R.part(m,'crimson' if who=='sw' else 'leather',2.1-(R.Y-h[1])*.05);R.limb([polar(h,a,21),polar(h,a,25)],[3.6,2.4],'gold',2.2);R.limb([polar(h,a+180,0),polar(h,a+180,5)],2.4,'leather',2.4);R.limb([polar(h,a+90,2.6),polar(h,a-90,2.6)],1.8,'gold',2.4);R.ball(*polar(h,a+180,6),1.5,1.5,'gold',2.3)
    # head
    hx,hy=S[0]-8.6+p['head'][0]+p['lean']*.25,S[1]-(15 if who!='soldier' else 13)+p['head'][1]+0;tl=p['tilt'];G=SWB if bk and who=='sw' else dict(sw=SW,soldier=FACE,archer=ARCH)[who];key=dict(sw=RED,soldier=DUSK,archer=BLOND)[who]
    if who=='sw':                                                                          # loose locks at the nape ride the wind
        for a,b,l in((2,8,5),(1,10,5),(2,12,4)): q0=(hx+a+(16-b)*tl,hy+b);R.limb([q0,(q0[0]-l*(.35+W*.75),q0[1]+l*(.75-W*.6))],[3,1.4],'crimson',1.4)
        R.art(G,hx,hy,key,tl)
        e0=10
    if who=='soldier':
        if not bk: R.part(R.ell(hx+8.6,hy+9.5,7.8,7.4)&(R.Y<S[1]+3),'mail',np.where((np.floor(R.X)+np.floor(R.Y))%2==0,2.3,1.2)-(R.X-hx-9)*.06);R.art(G[5:],hx,hy+5,key,tl);
        x,y=hx+8.6+8*tl,hy+7;hh=11.5;k=(R.Y<=y)&(R.Y>y-hh)&(np.abs(R.X-x+.0)<=8.2*np.sqrt(np.clip((R.Y-y+hh)/hh,0,1))**1.15);v=(R.X-x)/8;k|=bk&(np.abs(R.X-x)<=8)&(R.Y>y-1)&(R.Y<=y+6);R.part(k,'steel',1.7+1.5*np.exp(-((v+.35)/.3)**2)-np.maximum(0,v-.15)*1.5);R.part(k&(np.abs(R.X-x-2.2-(R.Y-y)*.18)<.7),'steel',3,False)
        k=(np.abs(R.X-x-.3)<=8.7)&(R.Y>=y-2.4)&(R.Y<=y+.4);R.part(k,'gold',2.3-v*.9);[R.dot(x+a,y-1,'7c4430') for a in(-6,-2,2,6)]
        if not bk: R.limb([(x+1.6,y+.4),(x+1.8,y+2.4)],1.8,'steel',2.6)
        e0=8
    if who=='archer':
        if bk: G=[r.translate(str.maketrans('sStDewibmM','hhlhhhhhhh')) for r in ARCH]
        R.art(G,hx,hy,key,tl);x,y=hx+8.4+14*tl,hy+1.6;f=[(x-4,y-3),(x-9-W*2,y-8+W*3),(x-14-W*3,y-8+W*5)];R.limb(f,[2.4,3.4,1.4],'red',2.2)
        k=R.poly([(x-8,y+2),(x-8,y-2),(x-5,y-6),(x+1,y-7),(x+6,y-4),(x+9.4,y+.6),(x+4,y+1)]);R.part(k,'forest',2.3-(R.X-x)*.12-(R.Y-y+3)*.13);k=R.poly([(x-9,y+3),(x-8,y-.6),(x+3,y-.8),(x+11,y+1),(x+3,y+2)]);R.part(k,'forest',2.7-(R.X-x)*.09-(R.Y-y)*.2);R.ball(x-4.4,y+.4,1.5,1.5,'gold',2.3);e0=10
    if p['shut'] and not bk:                                                                # eyes shut
        for a in((5,11) if who!='soldier' else(6,12)):
            for j in range(3):
                for i in range(2): R.dot(hx+a+i+(len(G)-e0-j)*tl,hy+e0+j,'5a2c30' if j==1 else 'f2bfa0')
    if sc: R.limb([(S[0]-5,S[1]+.4),(S[0]-1,S[1]+2),(S[0]+5,S[1]+.8)],[3.4,3.8,3],sc,2.1)
    if p['over'] and not bowed: far=arm(p['fh'],False);weapon(R,who,p,far,A)
    if who=='archer' and p.get('draw') is not None: nh=arm(p['draw'],True)
    elif who=='soldier' and p.get('bow'): nh=arm(p['draw'] if p.get('draw') else p['nh'],True)
    elif not (bk and p['nh'] is None): nh=arm(p['nh'],True)
    if who=='sw' and not bk: R.ball(ns[0]-.2,ns[1]-.7,3.2,2.7,'steel',2.1)
    if who=='soldier': R.ball(ns[0]-.2,ns[1]-.5,3.3,3,'iron',2.1);R.dot(ns[0]-1,ns[1]-1,'e4f0f4')
    if who=='archer': R.limb([(nh[0]-2.6,nh[1]-1),(nh[0]-1,nh[1]-.4)],3,'gold',1.4) if p.get('draw') is None else None
    R.hand=far;R.S=S;R.H=H;return R
def bow(R,h,string,arrow=True,deg=0,size=17,heavy=False,lit=None):
    """string: where it is pulled to (None = at rest); deg: which way it points"""
    P=lambda a,b:(h[0]+a*math.cos(math.radians(deg))+b*math.sin(math.radians(deg)),h[1]-a*math.sin(math.radians(deg))+b*math.cos(math.radians(deg)));k=0 if string is None else 1;s=size;pt=[P(-5.5-k*2.5,-s+k*1.5),P(-3-k,-s*.82),P(.6,-s*.42),P(1.2,0),P(.6,s*.42),P(-3-k,s*.82),P(-5.5-k*2.5,s-k*1.5)]
    st=string or P(-5.5,0);R.line(pt[0],st,'f4ece0' if not lit else lit);R.line(st,pt[-1],'f4ece0' if not lit else lit);R.limb(pt,[1.8,2.4,3.2,3.4,3.2,2.4,1.8],'rust' if heavy else 'wood',2);R.limb([P(1,-3),P(1,3)],3.6,'leather',2.2)
    for a in(1,-1): R.limb([P(-.6,s*.55*a),P(-.2,s*.42*a)],3.2,'gold',2.2)
    if arrow and string:
        e=P(9,0);R.line(st,e,'e8bc78');R.line((st[0],st[1]+1),(e[0],e[1]+1),'80503c');q=polar(e,deg,5);R.limb([e,q],[4,1],'steel',2.6);[R.line((st[0]+i,st[1]-2+i%2),(st[0]+i+2,st[1]),'d44c44') for i in range(3)]
def weapon(R,who,p,h,A):
    if p.get('nobow'): return
    if who=='archer' or p.get('bow'): bow(R,h,A(p['draw']) if p.get('draw') and p.get('taut') else None,p.get('arrow',True),p.get('aim',0),16 if who=='archer' else 16,who=='soldier',p.get('lit'))
    elif p['blade'] is not None: R.blade(h,p['blade'],24 if who=='sw' else 21,3.2 if who=='sw' else 4.6,guard=3.6 if who=='sw' else 4.4);R.ball(h[0],h[1],2.1,2.1,'leather' if who=='soldier' else 'skin',2)
def fr(who,p,fx=None):
    R=figure(who,p);R.done();R.body=R.a[...,3]>0
    if fx: fx(R)
    return R.image()
def lying(who,p,dx,sword=None):
    """fallen on the back: the standing figure turned a quarter, laid on the ground"""
    R=figure(who,p);R.done();a=np.rot90(R.a,1).copy();ys,xs=np.nonzero(a[...,3]);Q=Rig();h=ys.max();o=np.zeros_like(Q.a);sy=Q.cy+1-h;x0=int((xs.min()+xs.max())/2);o=np.roll(np.roll(a,sy,0),int(Q.cx+dx-x0),1);o[Q.cy+2:]=0
    if sword: S=Rig();S.blade(*sword);S.done();Q.a=S.a
    k=o[...,3]>0;Q.a[k]=o[k];return Q.image()
def run(who,f,**o):
    a=f/8*2*math.pi;ft=lambda q:(math.cos(q)*8.4+.5,-max(0,-math.sin(q))*6.4-(max(0,math.cos(q))*0));b=(0,1,0,-1.4,0,1,0,-1.4)[f];s=math.cos(a)
    return pose(**{**dict(hip=(0,-12.6+b),lean=3.4,nf=ft(a),ff=ft(a+math.pi),nh=(-5-s*5,7-abs(s)*1.5),fh=(7+s*3,8-abs(s)),blade=-22+s*6,cape=(-13-(f%4>1),8+math.sin(a*2)*1.6),wind=.75+.25*math.sin(a*2),head=(1,0)),**o})
def dashes(who,B):
    low=dict(lean=8,hip=(-1,-9.6),head=(2.4,2),tilt=.12,wind=1.3,cape=(-17,3))
    G=[pose(**{**dict(hip=(-1,-10),lean=3,nf=(-6,0),ff=(6,0),head=(1,1),wind=.2),**B(0)}),pose(**{**low,**dict(nf=(-12,-1),ff=(7,-3)),**B(1)}),pose(**{**low,**dict(nf=(-13,-4),ff=(10,-2)),**B(2)}),pose(**{**low,**dict(nf=(-12,-5),ff=(11,-3),lean=8.6),**B(2)}),pose(**{**low,**dict(nf=(-9,-3),ff=(10,-1),lean=7),**B(2)}),pose(**{**dict(hip=(-1,-10),lean=-1.6,nf=(-5,0),ff=(9,0),wind=-.3,cape=(-3,15)),**B(3)}),pose(**{**dict(hip=(0,-11.4),lean=2,nf=(-5,0),ff=(6,0)),**B(0)})]
    def fx(n,g,sd):
        def q(R):
            for i in range(1,g+1): R.ghost(R.body,-9*i,0,('9fd2f2','5a9ade','3f74c4')[i-1],2)
            R.wind(-14,-38,-3,n,sd)
        return q
    return [fr(who,G[0]),fr(who,G[1],lambda R:(fx(30,1,1)(R),R.dust(-20,-1,1.1))),fr(who,G[2],fx(62,3,2)),fr(who,G[3],fx(68,3,3)),fr(who,G[4],fx(48,2,4)),fr(who,G[5],lambda R:R.dust(17,1,1.2)),fr(who,G[6])]
SHIFT=[0,1,0,-1,26,26,25,25,25,25,25,25,23,-6,2,2]                                          # flash step: where the body is, in fight units (2 pixels each)
def swordsman():
    F=lambda p,fx=None:fr('sw',p,fx);O={}
    O['idle']=[F(pose(sq=b,hip=(0,-13+b*.4),blade=-28-b*2,fh=(9,9+b*.4),cape=(-8-w,14),shut=(i==4),wind=w*.12)) for i,(b,w) in enumerate(((0,0),(0,1),(1,2),(1.4,2),(1,1),(0,0)))]
    O['walk']=[F(run('sw',f)) for f in range(8)]
    O['hurt']=[F(pose(lean=l,hip=(-x,-12.4),nf=(-7,0),ff=(6,0),nh=(-9,4),fh=(10,3),blade=20,head=(-l0,0),tilt=t,shut=s,cape=(-2,14),wind=-.2)) for l,x,l0,t,s in((-2,1,1,0,True),(-5,3,2,-.12,True),(-4,3,2,-.1,True),(-2,2,1,0,False),(0,1,0,0,False))]
    kneel=dict(hip=(-1,-7),nf=(-9,0),ff=(6,0),lean=4,head=(2,2),shut=True,wind=0,cape=(-9,11))
    O['death']=[F(pose(lean=-4,hip=(-2,-12),nf=(-6,0),ff=(6,0),nh=(-8,3),fh=(9,2),blade=30,shut=True,tilt=-.1)),F(pose(**{**kneel,**dict(fh=(8,8),blade=-60,nh=(-4,10))})),F(pose(**{**kneel,**dict(hip=(-2,-6),lean=7,sq=1.5,head=(3,3),fh=(7,8),blade=-20,nh=(0,10),tilt=.12)})),lying('sw',pose(blade=None,nh=(-9,8),fh=(8,10),nf=(-3,0),ff=(4,0),lean=0,shut=True,cape=(-9,12)),-6,((16,-2),0,24,3.2))]
    up=dict(hip=(-2,-12.4),lean=-1.5,nf=(-7,0),ff=(6,0),fh=(3,-6),nh=(-2,3),blade=118,wind=.2,cape=(-6,14));low=dict(hip=(2,-10.4),lean=5,nf=(-11,0),ff=(10,0),head=(1,1),wind=1,cape=(-15,7));tail={**low,**dict(fh=(-5,10),blade=196,nh=(-8,5),wind=.4,cape=(-13,10))}
    s1=lambda R:(R.arc(4,-24,50,30,100,-128,19,rot=6),R.arc(4,-24,56,35,40,-60,3.4,('bfe6fa','74b4ea','4a80d0'),rot=6),R.motes(30,-18,24,34,10,3))
    s1b=lambda R:(R.arc(4,-24,52,31,20,-140,11,rot=6,wear=.45),R.motes(28,-14,20,40,12,4))
    O['attack01']=[F(pose()),F(pose(**up)),F(pose(**{**up,**dict(blade=138,fh=(1,-6),lean=-3,hip=(-3,-11.6))})),F(pose(**{**low,**dict(fh=(8,8),blade=-52,nh=(-9,3))}),s1),F(pose(**{**low,**dict(fh=(0,10),blade=-128,nh=(-9,4))}),s1b),F(pose(**tail)),F(pose(hip=(0,-12),lean=2,fh=(6,10),blade=-60))]
    st={**tail,**dict(hip=(-1,-10.6),lean=2,nf=(-8,0),ff=(7,0),wind=.1)};rise=dict(hip=(3,-12.4),lean=3,nf=(-9,-1),ff=(8,0),back=True,wind=.8,nh=(-8,2))
    s2=lambda R:(R.arc(2,-26,48,40,-112,72,20,rot=-4),R.arc(2,-26,55,46,-60,60,3.4,('bfe6fa','74b4ea','4a80d0'),rot=-4),R.motes(34,-40,8,22,12,5))
    pull=dict(hip=(-3,-10.8),lean=-1,nf=(-9,0),ff=(7,0),fh=(-1,7),nh=(6,7),blade=0,wind=.1,over=True);lunge=dict(hip=(5,-9.4),lean=6,nf=(-13,0),ff=(14,0),fh=(12,4),nh=(-10,4),blade=0,wind=1.1,cape=(-17,5),head=(1,1))
    def beam(R):
        y=R.hand[1];R.ray(48,y,0,46,11,back=22);[R.ray(54,y,d,l,5) for d,l in((60,24),(-60,20),(120,20),(-120,17))];R.star(56,y,13,diag=.55);R.motes(54,y,14,34,14,6);R.wind(-14,-34,-6,24,7)
    O['attack02']=[F(pose()),F(pose(**st)),F(pose(**{**st,**dict(hip=(-2,-10),blade=206)})),F(pose(**{**rise,**dict(fh=(9,-5),blade=62)}),s2),F(pose(**{**rise,**dict(fh=(9,-5),blade=48)}),lambda R:(R.arc(2,-26,50,42,-40,74,10,rot=-4,wear=.5),R.motes(38,-44,4,20,12,8))),F(pose(**{**rise,**dict(fh=(10,-3),blade=36,wind=.3)}))]
    O['attack02']+=[O['attack01'][3],O['attack01'][4],O['attack01'][5],F(pose(**st)),F(pose(**pull)),F(pose(**{**pull,**dict(hip=(-4,-10.2),fh=(-3,7))}),lambda R:R.star(R.hand[0]+22,R.hand[1]-1,6)),F(pose(**lunge),beam),F(pose(**lunge),lambda R:(R.ray(54,R.hand[1],0,40,4,back=14),R.star(60,R.hand[1],8,diag=.6),R.motes(56,-19,10,34,16,9))),F(pose(**{**lunge,**dict(hip=(3,-10.6),lean=4,wind=.4,cape=(-12,10),fh=(11,6))}))]
    hi=dict(hip=(-3,-11.6),lean=-3,nf=(-8,0),ff=(6,0),fh=(3,-7),nh=(1,-4),blade=112,wind=.4,cape=(-7,13));tip=lambda R,n=24:polar(R.hand,112,n)
    big=lambda R:(R.arc(6,-28,52,42,118,-84,24,head=4),R.arc(6,-28,60,49,70,-50,3.6,('bfe6fa','74b4ea','4a80d0')),R.motes(44,-30,10,30,18,11),R.wind(-16,-32,-6,30,3))
    dn={**low,**dict(fh=(8,9),blade=-38,nh=(-9,3))}
    O['crescent']=[F(pose()),F(pose(**{**hi,**dict(blade=70,fh=(6,-3))})),F(pose(**hi),lambda R:(R.motes(*tip(R,14),8,24,14,12),)),F(pose(**{**hi,**dict(hip=(-3,-11),blade=120)}),lambda R:(R.motes(*tip(R,20),8,22,12,13),R.star(*tip(R,24),12))),F(pose(**dn),big),F(pose(**dn),lambda R:(R.arc(6,-28,54,44,40,-88,10,wear=.5),R.wind(-16,-30,-6,22,5),R.dust(-14,-1))),F(pose(**{**dn,**dict(wind=.7)})),F(pose(**{**dn,**dict(wind=.5,cape=(-13,9))})),F(pose(hip=(1,-11.6),lean=3,nf=(-7,0),ff=(7,0),fh=(9,9),blade=-34,wind=.3,cape=(-11,12))),F(pose(hip=(0,-12.4),lean=2)),F(pose(sq=1)),F(pose())]
    gd=dict(hip=(-1,-11),lean=0,nf=(-7,0),ff=(7,0),fh=(10,5),nh=(8,8),blade=88,wind=.1,cape=(-7,14));mid=lambda R:(R.hand[0]+1,R.hand[1]-14)
    ct={**low,**dict(hip=(4,-9.8),lean=6,fh=(10,6),blade=-40,nh=(-10,3),wind=1.2,cape=(-18,5))}
    O['counter']=[F(pose()),F(pose(**gd)),F(pose(**{**gd,**dict(hip=(-1,-10.6))}),lambda R:R.star(R.hand[0]+1,R.hand[1]-24,7)),F(pose(**{**gd,**dict(hip=(-3,-11),lean=-2)}),lambda R:(R.star(*mid(R),30,diag=.6),R.glow(R.ring(R.ell(*mid(R),16,16)),'74b4ea'),R.motes(*mid(R),16,30,20,14))),F(pose(**{**gd,**dict(hip=(-3,-11),lean=-1)}),lambda R:(R.star(*mid(R),12),R.motes(mid(R)[0]+6,mid(R)[1],14,34,18,15),R.dust(-12,-1))),F(pose(**{**tail,**dict(hip=(-2,-9),lean=4,nf=(-9,0),ff=(8,0))}),lambda R:R.star(*polar(R.hand,196,22),7)),
        F(pose(**ct),lambda R:([R.ghost(R.body,-11*i,0,q,2) for i,q in((1,'9fd2f2'),(2,'5a9ade'),(3,'3f74c4'))],R.wind(-16,-34,-6,34,8),R.arc(12,-30,56,46,96,-78,26,head=4),R.arc(12,-30,63,53,50,-50,3.6,('bfe6fa','74b4ea','4a80d0')))),F(pose(**{**hi,**dict(hip=(4,-12.4),lean=3,nf=(-10,0),ff=(8,0),fh=(9,-3),nh=(-9,3),blade=64,wind=.9,cape=(-15,7))}),lambda R:(R.ray(50,-34,56,48,9,back=44),R.wind(-16,-26,-6,20,9),R.dust(-14,-1))),F(pose(**{**hi,**dict(hip=(4,-12.4),lean=3,nf=(-10,0),ff=(8,0),fh=(9,-3),nh=(-9,3),blade=58,wind=.5,cape=(-13,9))}),lambda R:(R.ray(50,-34,56,40,2.4,back=36),R.star(50,-34,10),R.motes(50,-34,10,30,16,16))),F(pose(**tail)),F(pose(hip=(0,-12),lean=2,blade=-40)),F(pose())]
    # flash step: gone, there, and only then the cut opens
    q0={**tail,**dict(hip=(-1,-9.6),lean=4,nf=(-9,0),ff=(8,0),wind=.1)};X=lambda i,**k:pose(**{**k,'x':SHIFT[i]*2});go={**low,**dict(hip=(0,-9),lean=8,fh=(10,6),blade=-8,nh=(-10,3),wind=1.3,cape=(-18,3),nf=(-13,-1),ff=(11,-1),tilt=.1)};calm=dict(hip=(0,-12.4),lean=1,nf=(-6,0),ff=(6,0),fh=(9,9),blade=-34,wind=.2);C=(6,-26)
    def trail(n):
        def g(R): [R.ghost(R.body,-13*i,0,q,1 if i<2 and n>3 else 2) for i,q in list(((1,'9fd2f2'),(2,'74b4ea'),(3,'5a9ade'),(4,'3f74c4')))[:n]];R.wind(34,-36,-4,96 if n>3 else 70,21);R.dust(-26,-1)
        return g
    cut=lambda w:lambda R:[R.ray(C[0],C[1],d,l,w,back=l*.98) for d,l in((38,60),(-38,60))]
    def burst(w,n,sd): return lambda R:([R.ray(C[0],C[1],d,l,w) for d,l in((36,64),(144,60),(-36,62),(-144,60),(90,58),(-92,26),(4,40),(178,66))],R.star(C[0],C[1],n*1.5,diag=.8),R.motes(C[0],C[1],22,62,26,sd))
    O['flash']=[F(X(0)),F(X(1,**q0)),F(X(2,**q0),lambda R:R.motes(R.H[0],-10,12,34,14,17)),F(X(3,**q0),lambda R:(R.star(*polar(R.hand,196,6),12),R.motes(R.H[0],-12,14,30,8,18))),F(X(4,**go),trail(4)),F(X(5,**{**go,**dict(hip=(0,-9.6),lean=5,blade=-24,fh=(8,8))}),trail(2)),F(X(6,**calm)),F(X(7,**calm),lambda R:R.star(*polar(R.hand,-34,22),8)),F(X(8,**calm),cut(3)),F(X(9,**calm),cut(9)),F(X(10,**calm),burst(12,17,19)),F(X(11,**calm),burst(3.4,8,20)),F(X(12,**calm),lambda R:R.motes(C[0],C[1],36,66,30,22)),F(X(13,**go),lambda R:[R.ghost(R.body,13*i,0,q,2) for i,q in((1,'9fd2f2'),(2,'5a9ade'))]),F(X(14,**q0),lambda R:R.dust(-14,-1)),F(X(15))]
    # leaping whirl: front, side and back turn past the camera while the ring of steel climbs
    Z=[0,0,0,0,0,0,12,20,24,30,38,38,38,20,0,0,0];spin=[(False,-10,1),(False,190,-1),(True,190,-1),(True,10,1)]
    def ring(z,w,full=True,a=0):
        def g(R):
            y=-z-15
            for dy,rx,k in((0,62,w),(9,52,w*.45),(-8,48,w*.3)): R.arc(0,y+dy,rx,rx*.24,a+350,a,k*.55,('bfe6fa','9fd2f2','5a9ade'),under=True,head=8);R.arc(0,y+dy,rx,rx*.24,a+186,a+352,k,head=8) if k>3 else None
            R.motes(0,y,30,66,14,int(z)+31,under=True)
        return g
    W=[F(pose()),F(pose(**q0)),F(pose(**q0),lambda R:R.motes(0,-10,16,36,16,23)),F(pose(**{**q0,**dict(hip=(-1,-9))}),lambda R:(R.star(*polar(R.hand,196,20),9),R.motes(0,-10,18,38,12,24)))]
    for i in range(4,12): b,ang,s=spin[(i-4)%4];z=Z[i];W.append(F(pose(hip=(0,-12),lean=2*s,nf=(-5,-3 if z else 0),ff=(6,-5 if z else 0),fh=(11*s if s>0 else -11,5),nh=(-9*s,4),blade=ang,back=b,wind=1.2*s,cape=(-15*s,7),z=z,over=not b),ring(z,24 if i<11 else 12,a=i*40)))
    W+=[F(pose(**{**hi,**dict(hip=(0,-12),nf=(-6,-4),ff=(5,-6),lean=-1,z=38,blade=62,fh=(6,-6),nh=(4,-3))}),lambda R:(R.star(*polar(R.hand,62,24),12),R.arc(0,-50,60,14,200,330,4,('bfe6fa','74b4ea','5a9ade'),under=True,wear=.4))),F(pose(**{**hi,**dict(hip=(1,-12),nf=(-6,-5),ff=(6,-3),lean=2,z=20,blade=66,fh=(7,-6),nh=(5,-3),wind=-.6,cape=(-9,-6))}),lambda R:[R.ray(a,-72,90,26,1.4) for a in(-12,-3,7,15)]),F(pose(**{**tail,**dict(hip=(1,-8.6),lean=6,fh=(9,9),blade=-24,wind=.6)}),lambda R:(R.arc(2,-14,66,17,186,354,7),R.dust(-26,-1,1.5),R.dust(28,1,1.5))),F(pose(**{**tail,**dict(hip=(1,-9.6),lean=4,fh=(9,9),blade=-28)}),lambda R:(R.dust(-34,-1),R.dust(36,1))),F(pose(hip=(0,-12)))]
    O['whirl']=W
    O['jump']=[F(pose(hip=(0,-9.4),lean=3,nf=(-6,0),ff=(6,0),head=(1,1),cape=(-9,11))),F(pose(hip=(0,-14),lean=2,nf=(-6,2),ff=(3,-1),nh=(-9,3),fh=(9,4),blade=-10,wind=.2,cape=(-6,16))),F(pose(hip=(0,-13),lean=2,nf=(-6,-1),ff=(6,-6),nh=(-9,3),fh=(9,5),blade=-14,wind=.1,cape=(-6,17))),F(pose(hip=(0,-13),lean=1,nf=(-3,-4),ff=(6,-6),nh=(-9,2),fh=(10,5),blade=-12,wind=.5,cape=(-11,9))),F(pose(hip=(0,-13),lean=1,nf=(-6,-3),ff=(4,-1),nh=(-9,-1),fh=(9,-1),blade=34,wind=.9,cape=(-10,-4))),F(pose(hip=(0,-8.4),lean=4,nf=(-8,0),ff=(8,0),nh=(-9,5),fh=(9,8),blade=-14,head=(1,1),wind=-.1,cape=(-10,4)),lambda R:(R.dust(-14,-1),R.dust(16,1))),F(pose(hip=(0,-11.6),lean=2))]
    O['dash']=dashes('sw',lambda i:[dict(fh=(-4,10),blade=196),dict(fh=(-7,8),blade=184,nh=(-9,3)),dict(fh=(-8,6),blade=180,nh=(-10,2)),dict(fh=(9,7),blade=-20)][i])
    return O
WARM=('ffffff','ffe8b4','e0a45c');THIN=('ffe8b4','e0a45c','a86038')
def soldier():
    F=lambda p,fx=None:fr('soldier',p,fx);O={};B0=dict(fh=(8,9),blade=-40,nh=(-6,9))
    O['idle']=[F(pose(**{**B0,**dict(sq=b,hip=(0,-13+b*.4),blade=-40-b*2,shut=i==4,wind=w*.1)})) for i,(b,w) in enumerate(((0,0),(0,1),(1,2),(1.4,2),(1,1),(0,0)))]
    O['walk']=[F(run('soldier',f,blade=-34+math.cos(f/8*6.283)*5)) for f in range(8)]
    O['hurt']=[F(pose(lean=l,hip=(-x,-12.4),nf=(-7,0),ff=(6,0),nh=(-9,4),fh=(10,3),blade=14,head=(-h,0),shut=s,wind=-.2)) for l,x,h,s in((-2,1,1,True),(-5,3,2,True),(-3,2,1,True),(0,1,0,False))]
    kneel=dict(hip=(-1,-7),nf=(-9,0),ff=(6,0),lean=4,head=(2,2),shut=True)
    O['death']=[F(pose(lean=-4,hip=(-2,-12),nf=(-6,0),ff=(6,0),nh=(-8,3),fh=(9,2),blade=30,shut=True)),F(pose(**{**kneel,**dict(fh=(8,8),blade=-60,nh=(-4,10))})),F(pose(**{**kneel,**dict(hip=(-2,-6),lean=7,sq=1.5,head=(3,3),fh=(7,8),blade=-16,nh=(0,10))})),lying('soldier',pose(blade=None,nh=(-9,8),fh=(8,10),nf=(-3,0),ff=(4,0),lean=0,shut=True),-6,((16,-2),0,21,4.6))]
    up=dict(hip=(-2,-12.2),lean=-2,nf=(-7,0),ff=(6,0),fh=(5,-5),nh=(3,-2),blade=96,wind=.2);low=dict(hip=(2,-10.6),lean=4.6,nf=(-10,0),ff=(10,0),head=(1,1),wind=.9,nh=(-9,3))
    sweep=lambda R:(R.arc(2,-19,56,20,78,-176,20,WARM,rot=3),R.arc(2,-19,62,24,30,-90,3.4,THIN,rot=3),R.motes(40,-14,8,24,10,41,WARM))
    O['attack01']=[F(pose(**B0)),F(pose(**up)),F(pose(**{**up,**dict(hip=(-3,-11.4),lean=-3,blade=112,fh=(4,-6))}),lambda R:R.star(*polar(R.hand,112,20),7,('ffffff','ffe8b4'))),F(pose(**{**low,**dict(fh=(3,10),blade=-150)}),sweep),F(pose(**{**low,**dict(fh=(-3,10),blade=186)}),lambda R:(R.arc(2,-19,58,21,10,-184,13,WARM,rot=3,wear=.45),R.motes(20,-6,20,44,10,42,WARM))),F(pose(**{**low,**dict(fh=(-5,10),blade=184,wind=.3)}))]
    leap=dict(hip=(0,-14),lean=-3,nf=(-7,-5),ff=(5,-7),fh=(2,-7),nh=(0,-4),blade=118,wind=.7);chop=dict(hip=(2,-8.8),lean=7,nf=(-11,0),ff=(11,0),head=(2,2),fh=(11,9),nh=(8,10),blade=-12,wind=1)
    def smash(R): R.arc(8,-20,46,42,112,-44,24,WARM,head=5);R.arc(8,-20,53,48,70,-20,3.4,THIN);R.dust(30,1,1.6);R.dust(8,-1,1.2);[R.ray(44,-2,d,l,4,('ffffff','ffe8b4')) for d,l in((24,30),(62,24),(100,16),(8,34))]
    O['attack02']=[F(pose(**B0)),F(pose(**{**leap,**dict(hip=(0,-13),nf=(-6,-1),ff=(6,-3),blade=92,fh=(5,-5))})),F(pose(**leap)),F(pose(**chop),smash),F(pose(**chop),lambda R:(R.arc(8,-20,48,43,60,-46,12,WARM,wear=.5),R.dust(40,1,1.5),R.dust(4,-1,1.3),R.motes(44,-10,6,24,12,43,WARM))),F(pose(**{**chop,**dict(wind=.3)}))]
    b=dict(bow=True,hip=(-1,-12),lean=-1,nf=(-7,0),ff=(6,0),fh=(11,4),arrow=True);dr=lambda d,t=True,**k:pose(**{**b,**dict(draw=d,taut=t),**k})
    O['attack03']=[F(dr((2,8),False,fh=(9,8))),F(dr((4,6),False)),F(dr((-7,-1),False)),F(dr((4,3))),F(dr((0,3.5))),F(dr((-3,4),hip=(-2,-11.6),lean=-2)),F(dr((-5,4),hip=(-2.4,-11.2),lean=-2.4),lambda R:(R.star(R.hand[0]+15,R.hand[1],9,('ffffff','ffe8b4')),R.motes(R.hand[0]+8,R.hand[1],10,22,8,44,WARM))),
        F(dr((-8,1),False,hip=(-3,-12),lean=-3,wind=-.3),lambda R:(R.ray(R.hand[0]+12,R.hand[1],0,60,8,('ffffff','ffe8b4'),back=16),R.arc(R.hand[0]-2,R.hand[1],17,20,64,-64,3,WARM))),F(dr((-6,5),False,lean=-2),lambda R:(R.arc(R.hand[0]+2,R.hand[1],20,24,60,-60,3,WARM,wear=.4),R.motes(R.hand[0]+30,R.hand[1],4,24,8,45,WARM)))]
    O['jump']=[F(pose(**{**B0,**dict(hip=(0,-9.4),lean=3,nf=(-6,0),ff=(6,0),head=(1,1))})),F(pose(hip=(0,-14),lean=2,nf=(-6,2),ff=(3,-1),nh=(-9,3),fh=(9,4),blade=-10,wind=.2)),F(pose(hip=(0,-13),lean=2,nf=(-6,-1),ff=(6,-6),nh=(-9,3),fh=(9,5),blade=-16)),F(pose(hip=(0,-13),lean=1,nf=(-3,-4),ff=(6,-6),nh=(-9,2),fh=(10,5),blade=-14,wind=.4)),F(pose(hip=(0,-13),lean=1,nf=(-6,-3),ff=(4,-1),nh=(-9,-1),fh=(9,-1),blade=30,wind=.9)),F(pose(hip=(0,-8.4),lean=4,nf=(-8,0),ff=(8,0),nh=(-9,5),fh=(9,8),blade=-14,head=(1,1)),lambda R:(R.dust(-14,-1),R.dust(16,1))),F(pose(**{**B0,**dict(hip=(0,-11.6),lean=2)}))]
    O['dash']=dashes('soldier',lambda i:[dict(fh=(2,8),blade=0),dict(fh=(12,3),blade=0,nh=(-8,5)),dict(fh=(12,2),blade=0,nh=(-9,5)),dict(fh=(10,7),blade=-24)][i])
    return O
def archer():
    F=lambda p,fx=None:fr('archer',p,fx);O={};B0=dict(fh=(8,8),nh=(-6,9),aim=-50)
    O['idle']=[F(pose(**{**B0,**dict(sq=b,hip=(0,-13+b*.4),aim=-50-b*2,shut=i==4,wind=w*.12)})) for i,(b,w) in enumerate(((0,0),(0,1),(1,2),(1.4,2),(1,1),(0,0)))]
    O['walk']=[F(run('archer',f,aim=-42+math.cos(f/8*6.283)*5,fh=(8+math.cos(f/8*6.283)*2,7))) for f in range(8)]
    O['hurt']=[F(pose(lean=l,hip=(-x,-12.4),nf=(-7,0),ff=(6,0),nh=(-9,4),fh=(10,3),aim=10,head=(-h,0),shut=s,wind=-.2)) for l,x,h,s in((-2,1,1,True),(-5,3,2,True),(-3,2,1,True),(0,1,0,False))]
    kneel=dict(hip=(-1,-7),nf=(-9,0),ff=(6,0),lean=4,head=(2,2),shut=True)
    G=Rig();bow(G,(24,-3),None,deg=-90,size=16);G.done();dead=lying('archer',pose(nh=(-9,8),fh=(8,10),nf=(-3,0),ff=(4,0),lean=0,shut=True,nobow=True),-6);g=G.image();g.alpha_composite(dead)
    O['death']=[F(pose(lean=-4,hip=(-2,-12),nf=(-6,0),ff=(6,0),nh=(-8,3),fh=(9,2),aim=20,shut=True)),F(pose(**{**kneel,**dict(fh=(8,7),aim=-30,nh=(-4,10))})),F(pose(**{**kneel,**dict(hip=(-2,-6),lean=7,sq=1.5,head=(3,3),fh=(9,6),aim=-60,nh=(0,10))})),g]
    LEAF=('ffffff','e4f8c0','8ccc78');b=dict(hip=(-1,-12.2),lean=-1,nf=(-7,0),ff=(6,0),fh=(11.4,4.4));dr=lambda d,t=True,**k:pose(**{**b,**dict(draw=d,taut=t),**k});rest=dr((3,6),False)
    pull=dr((-5,3.4),hip=(-2,-11.4),lean=-2);loose=dr((-9,1),False,hip=(-3,-12),lean=-2.6,wind=-.3)
    O['attack01']=[F(rest),F(dr((-7,-2),False)),F(dr((4,2.4))),F(dr((1,3))),F(dr((-3,3.2))),F(pull,lambda R:R.star(R.hand[0]+15,R.hand[1],7,('ffffff','e4f8c0'))),F(loose,lambda R:(R.ray(R.hand[0]+12,R.hand[1],0,56,6,('ffffff','e4f8c0'),back=14),R.arc(R.hand[0]-2,R.hand[1],16,20,64,-64,3,LEAF))),F(dr((-7,4),False,lean=-2),lambda R:(R.arc(R.hand[0]+3,R.hand[1],19,24,60,-60,3,LEAF,wear=.4),R.motes(R.hand[0]+28,R.hand[1],4,22,8,51,LEAF))),F(rest)]
    ch=lambda n,sd:lambda R:(R.star(R.hand[0]+15,R.hand[1],n,diag=.6),R.motes(R.hand[0]+13,R.hand[1],n,n+14,12,sd),R.glow(R.ring(R.ell(R.hand[0]+13,R.hand[1],n*1.1,n*1.1)),'74b4ea',True) if n>9 else None);deep={**pull,**dict(hip=(-3,-9.8),nf=(-10,0),ff=(8,0),lit='bfe6fa')};out={**loose,**dict(hip=(-5,-11),nf=(-11,0),ff=(6,0),lean=-4,shut=False,lit='bfe6fa')}
    def moon(R): y=R.hand[1];R.ray(R.hand[0]+16,y,0,74,16,back=20);[R.ray(R.hand[0]+14,y,d,l,5) for d,l in((58,30),(-58,30),(100,20),(-100,20))];R.arc(R.hand[0]+2,y,20,30,72,-72,8);R.wind(-18,-34,-4,22,52)
    def wheel(k,w,wear): return lambda R:(R.arc(R.hand[0]+k,R.hand[1]-2,22,38,96,-96,w,wear=wear),R.arc(R.hand[0]+k-12,R.hand[1]-2,14,26,90,-90,w*.45,wear=wear),R.motes(R.hand[0]+k,R.hand[1],16,42,16,int(k)))
    O['attack02']=[F(rest),F(dr((-7,-2),False)),F(dr((4,2.4))),F(dr((0,3))),F(dr((-3,3.2),hip=(-2,-11)),ch(5,53)),F(deep,ch(8,54)),F(deep,ch(12,55)),F(deep,ch(16,56)),F(deep,ch(10,57)),F(out,moon),F(out,wheel(34,15,0)),F({**out,**dict(lean=-2,hip=(-4,-11.6))},wheel(48,9,.45))]
    O['jump']=[F(pose(**{**B0,**dict(hip=(0,-9.4),lean=3,nf=(-6,0),ff=(6,0),head=(1,1))})),F(pose(hip=(0,-14),lean=2,nf=(-6,2),ff=(3,-1),nh=(-9,3),fh=(9,4),aim=-20,wind=.2)),F(pose(hip=(0,-13),lean=2,nf=(-6,-1),ff=(6,-6),nh=(-9,3),fh=(9,5),aim=-24)),F(pose(hip=(0,-13),lean=1,nf=(-3,-4),ff=(6,-6),nh=(-9,2),fh=(10,5),aim=-20,wind=.4)),F(pose(hip=(0,-13),lean=1,nf=(-6,-3),ff=(4,-1),nh=(-9,-1),fh=(9,-1),aim=20,wind=.9)),F(pose(hip=(0,-8.4),lean=4,nf=(-8,0),ff=(8,0),nh=(-9,5),fh=(9,8),aim=-30,head=(1,1)),lambda R:(R.dust(-14,-1),R.dust(16,1))),F(pose(**{**B0,**dict(hip=(0,-11.6),lean=2)}))]
    O['dash']=dashes('archer',lambda i:[dict(fh=(5,8),aim=-60),dict(fh=(10,5),aim=-24,nh=(-9,3)),dict(fh=(10,5),aim=-20,nh=(-10,2)),dict(fh=(9,7),aim=-40)][i])
    return O
def crescent():
    """the flying blade of light, 8 frames"""
    F=[]
    for i in range(8):
        R=Rig();g=(.55,.8,1,1,1,1,.9,.8)[i];w=(10,16,22,24,23,24,14,8)[i];R.arc(2,-22,24*g,40*g,104,-104,w*.8,wear=0 if i<6 else .4,head=2.2,pal=('ffffff','bfe6fa','74b4ea'));R.arc(-14-(i%2)*2,-22,18*g,30*g,96,-96,3,pal=('bfe6fa','74b4ea','4a80d0'))
        R.motes(-14,-22,10,36,12,60+i);R.image();F.append(R.image())
    return strip(F)
def arrow():
    """64x64, flying right, middle at (32,32)"""
    R=Rig(64,64,32,32);R.limb([(-17,0),(12,0)],1.8,'wood',2);k=R.poly([(11,-3),(20,0),(11,3),(13,0)]);R.part(k,'steel',2.4-(R.Y>.6)*1.);[R.limb([(-12-i*2.4,0),(-16-i*2.4,s*3.4)],1.8,'red' if i%2==0 else 'white',2.2 if s<0 else 1.4) for i in(0,1,2) for s in(-1,1)];R.done();return R.image()
def rooms(who):
    """a spirit walking about the hall and the town, weapon put away: 80x72 frames, feet at (40,64)"""
    T=dict(town=True,blade=None,nobow=True);F=lambda **k:fr(who,pose(**{**k,**T}));D=lambda R:(R.dust(-14,-1),R.dust(16,1));G={}
    G['idle']=[F(sq=b,hip=(0,-13+b*.4),fh=(6.4,9.6+b*.3),nh=(-6.4,9.4+b*.3),cape=(-9-w,15),shut=i==4,wind=w*.12) for i,(b,w) in enumerate(((0,0),(0,1),(1,2),(1.4,2),(1,1),(0,0)))]
    def step(f): p=run(who,f);s=math.cos(f/8*2*math.pi);return fr(who,{**p,**T,'lean':2.4,'nh':(-4.6-s*5.4,8-abs(s)*1.6),'fh':(5+s*5,8.4-abs(s)*1.6)})
    G['walk']=[step(f) for f in range(8)]
    J=[dict(hip=(0,-9.4),lean=3,nf=(-6,0),ff=(6,0),head=(1,1),fh=(7,8)),dict(hip=(0,-14),lean=2,nf=(-6,2),ff=(3,-1),nh=(-9,3),fh=(9,1),wind=.2,cape=(-6,16)),dict(hip=(0,-13),lean=2,nf=(-6,-1),ff=(6,-6),nh=(-9,3),fh=(9,1),cape=(-6,17)),dict(hip=(0,-13),lean=1,nf=(-3,-4),ff=(6,-6),nh=(-9,2),fh=(9,3),wind=.5,cape=(-11,9)),dict(hip=(0,-13),lean=1,nf=(-6,-3),ff=(4,-1),nh=(-9,-1),fh=(9,-1),wind=.9,cape=(-10,-4)),dict(hip=(0,-8.4),lean=4,nf=(-8,0),ff=(8,0),nh=(-9,5),fh=(9,6),head=(1,1),wind=-.1,cape=(-10,4)),dict(hip=(0,-11.6),lean=2,fh=(7,9))]
    G['jump']=[fr(who,pose(**{**k,**T}),D if i==5 else None) for i,k in enumerate(J)]
    G['dash']=dashes(who,lambda i:{**T,**[dict(fh=(7,7)),dict(fh=(8,6),nh=(-9,3)),dict(fh=(8,7),nh=(-10,2)),dict(fh=(8,6))][i]})
    return {f"h_{who}_{a}":strip([i.crop((60,48,140,120)) for i in L]) for a,L in G.items()}
def everything(only=None):
    """name -> strip; only = names or prefixes to paint"""
    O={}
    for n,g in(('sw',swordsman),('soldier',soldier),('archer',archer)):
        if not only or any(x.startswith(n) for x in only):
            for a,F in g().items(): O[f"{n}_{a}"]=strip(F)
    if not only or 'fx_crescent' in only: O.update(fx_crescent=crescent(),fx_arrow=arrow())
    return O
