"""Enemies and the two bosses of the green plains, drawn at 640x360 one pixel at a time. Small ones: 200x200 frames, feet (100,112). Goblin king: 400x260, feet (200,224). Slime king: 256x192, base (128,176)."""
import math
import numpy as np
from rig import *
HIT=('fff8f0','f4d8d0','c89098');GOLD=('fffbe0','ffd878','d08c38');BLOOD=('ffd0b0','d8583c','8c2830')
# ---------------------------------------------------------------- goblins
GOB=dict(hip=(0,-9.5),lean=1,sq=0,head=(0,0),nf=(-4,0),ff=(5,0),nh=(-7,7),fh=(9,7),axe=50,over=True,shut=False,mouth=0,z=0,ear=0)
def gob(R,p,arm=False):
    """a small wide goblin; arm = with helmet, mail and shield"""
    H=(p['hip'][0],p['hip'][1]-p['z']);n=8.6-p['sq'];S=(H[0]+p['lean'],H[1]-n);A=lambda q:(S[0]+q[0],S[1]+q[1]);sk='goblin' if not arm else 'moss'
    def leg(f,near):
        hp=(H[0]+(-2.2 if near else 2.4),H[1]);f=(f[0],f[1]-p['z']);an=(f[0],f[1]-2);kn,an=ik(hp,an,4.6,4.6,-1);b=2. if near else 1.2;R.limb([hp,kn,an],[4.6,4,3.4],'leather' if not arm else 'iron',b);R.limb([(an[0]-.6,an[1]+.6),(an[0]+3.4,an[1]+.8)],[3.2,2.6],sk if not arm else 'iron',b)
    def hand(q,near):
        sh=(S[0]+(-5.4 if near else 4.8),S[1]+2.4);el,h=ik(sh,A(q),5.4,5.4,1);b=2. if near else 1.4;R.limb([sh,el],[4,3.4],sk,b);R.limb([el,h],[3.4,3.6],sk if not arm else 'leather',b);R.ball(h[0],h[1],2.1,2.1,sk,1.9);return h
    leg(p['ff'],False);leg(p['nf'],True);far=None
    def club(h):
        a=p['axe']
        if a is None: return
        if arm:                                                                             # a flanged mace
            b=polar(h,a+180,5);t=polar(h,a,17);R.limb([b,t],2.6,'wood',1.8);R.ball(t[0],t[1],4,4,'iron',2)
            for d in range(0,360,60): R.limb([polar(t,a+d,3.2),polar(t,a+d,5.6)],[2.4,1.2],'steel',2)
            R.ball(t[0],t[1],2,2,'red',2.2)
        else:                                                                               # a rusty hatchet
            b=polar(h,a+180,5);t=polar(h,a,14);R.limb([b,t],2.4,'wood',1.9);e=polar(h,a,11.6);sd=-1 if p.get('flip') else 1;q=lambda r,o:polar(polar(e,a,r),a-90*sd,o)
            R.part(R.poly([q(-1.6,0),q(2.4,0),q(5,5.6),q(1,7.4),q(-3.6,6)]),'steel',2);k=R.poly([q(4.6,5.2),q(1,6.8),q(-3.4,5.6),q(-3.8,6.6),q(1,8.2),q(5.4,6)]);R.part(k,'steel',3,False);R.limb([q(-1.4,.6),q(2,.6)],2,'rust',1.8)
        R.ball(h[0],h[1],2.1,2.1,sk,2)
    if not p['over']: far=hand(p['fh'],False);club(far)
    d=R.Y-S[1];u=R.X-(S[0]-p['lean']*d/n);m=(d>=-.6)&(d<=n+3)&(np.abs(u)<=np.where(d<n,5.6+np.sin(np.clip(d/n,0,1)*3.14)*.9,5.2+(d-n)*.3));R.part(m,'mail' if arm else sk,(2.1-u*.17) if not arm else np.where((np.floor(u)+np.floor(d))%2==0,2.4,1.4)-u*.1)
    if not arm: R.part(m&(np.abs(u-1.2)<3)&(d>2)&(d<n-1.4),sk,2.8-u*.1,False);R.part(m&(np.abs(u+d*.8-4)<1.2)&(d<n),'leather',2)
    else: R.part(m&(d<n-1)&(np.abs(u-1)<3.4),'iron',2.4-u*.2)
    k=m&(d>=n-1.8)&(d<n);R.part(k,'leather',2.3-u*.15);R.part(k&(np.abs(u-1)<1.3),'bone',2.6,False);R.part((d>=n-.2)&(d<=n+4.4+((np.floor(u+30)%3)==0)*1.4)&(np.abs(u)<=5.4+(d-n)*.3),'rust' if not arm else 'red',2-u*.12-(np.floor(u+30)%3==0)*.8)
    # head: long ears, brow, yellow eyes, fangs
    X,Y=S[0]+1+p['head'][0]+p['lean']*.3,S[1]-5+p['head'][1];e=p['ear']
    def ear(sx,b): t=[(X+sx*5,Y-1),(X+sx*10,Y-3.4+e),(X+sx*13.5,Y-5+e*2)];R.limb(t,[4.6,3.6,1.2],sk,b);R.limb([(X+sx*7,Y-1.6+e*.4),(X+sx*10.4,Y-3+e)],1.5,'red',.8,False)
    if not arm: ear(1,1.4)
    m=R.ell(X,Y,8,6.9);R.part(m,sk,2.0-(R.X-X)*.09-(R.Y-Y)*.17);R.part(m&(R.Y>Y+2)&R.ell(X+2,Y+3,6,4.4),sk,2.2-(R.X-X)*.12,False)
    if not arm: ear(-1,2)
    for ex in(0,5.6):
        if p['shut']: R.line((X+ex,Y),(X+ex+2,Y+.6),'24403c')
        else: 
            for j in(-1,0,1): R.dot(X+ex-1,Y+j,'ffe45c');R.dot(X+ex,Y+j,'fff08c');R.dot(X+ex+1,Y+j,'ffe45c' if j<0 else '3a1420')
            R.dot(X+ex-1,Y-1,'fffbd8')
        R.line((X+ex-2.4,Y-(3.2 if ex==0 else 1.8)),(X+ex+2,Y-(1.8 if ex==0 else 3.2)),'24403c')
    R.ball(X+4,Y+1.6,1.7,1.4,sk,2.6);my=Y+4
    if p['mouth']: R.part(R.ell(X+3,my,3.6,1.9),'crimson',.6);[R.dot(X+a,my-1.5,'fffbe8') for a in(1,3,5)];R.dot(X+2,my+1.3,'fffbe8')
    else: R.line((X,my),(X+6,my-.4),'24403c');R.dot(X+.4,my-1,'fffbe8');R.dot(X+5,my-1,'fffbe8');R.dot(X+5,my-2,'fffbe8')
    if arm:                                                                                # bucket helmet with two horns
        k=R.ell(X,Y-1.4,8.8,8.4)&(R.Y<=Y-2);v=(R.X-X)/8.8;R.limb([(X+6,Y-6),(X+10,Y-9),(X+10.6,Y-14)],[4,3,1],'bone',1.7);R.part(k,'steel',1.6+1.5*np.exp(-((v+.35)/.3)**2)-np.maximum(0,v-.1)*1.5);R.part((np.abs(R.X-X)<=9)&(R.Y>=Y-3.6)&(R.Y<=Y-1.4),'iron',2.4-v);[R.dot(X+a,Y-3,'c4ccd4') for a in(-7,-3,1,5)]
        R.limb([(X+3,Y-3),(X+3.4,Y+1)],2,'steel',2.4);R.limb([(X-6,Y-6),(X-10.5,Y-9),(X-11,Y-14.6)],[4.4,3.2,1],'bone',2.3);[R.line((X-9.6+i*.0,Y-9-i*2),(X-7.8,Y-8.6-i*2),'a89080') for i in(0,1)]
    if p['over']: far=hand(p['fh'],False);club(far)
    nh=hand(p['nh'],True)
    if arm:                                                                                # round shield with a skull
        x,y=nh[0]+.4,nh[1]+.6;m=R.ell(x,y,8,8.6);R.part(m,'iron',2.3-(R.X-x)*.12-(R.Y-y)*.1);k=R.ell(x,y,6.2,6.8);R.part(k,'red',2.2-(R.X-x)*.16-(R.Y-y)*.1);R.art([".###.","#####","#.#.#",".###.",".#.#."],x-2.5,y-3,{'#':'e0d0ac'},edge=False);[R.dot(x+a,y+b,'c4ccd4') for a,b in((-6.6,-1),(6,-1),(-.5,-8),(-.5,7))]
    else: R.limb([(nh[0]-1.4,nh[1]-2.4),(nh[0]+1.2,nh[1]-2.2)],1.8,'bone',2)
    R.hand=far;return R
def gf(p,arm=False,fx=None,turn=None):
    R=Rig();gob(R,{**GOB,**p},arm);R.done();R.body=R.a[...,3]>0
    if fx: fx(R)
    return R.image()
def fallen(img,dx,extra=None):
    a=np.rot90(np.array(img),1);ys,xs=np.nonzero(a[...,3]);Q=Rig();o=np.roll(np.roll(a,113-ys.max(),0),int(100+dx-(xs.min()+xs.max())/2),1).copy()
    if extra: extra(Q);Q.done()
    k=o[...,3]>0;Q.a[k]=o[k];return Q.image()
def goblin():
    O={};B=lambda f:[0,0,1,1.4,1,0][f]
    O['idle']=[gf(dict(sq=B(f),hip=(0,-9.5+B(f)*.4),axe=52-B(f)*4,ear=(0,0,0,1,-1,0)[f],shut=f==4)) for f in range(6)]
    def w(f): a=f/8*6.283;g=lambda q:(math.cos(q)*6.4+.5,-max(0,-math.sin(q))*4.4);return dict(hip=(0,-9.3-abs(math.sin(a))*1.2),lean=2.6,nf=g(a),ff=g(a+math.pi),nh=(-6-math.cos(a)*4,6),fh=(8+math.cos(a)*2,6),axe=56+math.cos(a)*10,ear=math.sin(a*2)*1.4)
    O['walk']=[gf(w(f)) for f in range(8)]
    O['hurt']=[gf(dict(lean=l,hip=(-x,-9),nf=(-6,0),ff=(6,0),nh=(-9,1),fh=(9,1),axe=80,shut=s,mouth=1,ear=2)) for l,x,s in((-2,1,1),(-4,3,1),(-3,2,1),(0,0,0))]
    O['death']=[gf(dict(lean=-3,hip=(-2,-9),nh=(-9,-1),fh=(9,-1),axe=100,mouth=1,shut=1,ear=2)),gf(dict(lean=-6,hip=(-4,-7),nf=(-6,0),ff=(5,-2),nh=(-8,-3),fh=(9,-3),axe=130,mouth=1,shut=1,ear=3)),fallen(gf(dict(axe=None,shut=1,mouth=1,nh=(-9,2),fh=(9,2),nf=(-5,-1))),-8,lambda R:_drop(R,22,-9)),fallen(gf(dict(axe=None,shut=1,nh=(-7,7),fh=(8,8),lean=0)),-8,lambda R:_drop(R,22,-2))]
    ch=dict(hip=(4,-8),lean=5,nf=(-9,0),ff=(10,0),nh=(-9,3),fh=(11,7),axe=-30,mouth=1,ear=2)
    def sw(R): R.arc(6,-16,42,34,122,-62,20,HIT,head=5);R.arc(6,-16,48,40,70,-30,3,HIT);R.dust(34,1,1.2);R.motes(40,-12,6,20,8,71,HIT)
    O['attack01']=[gf(dict()),gf(dict(lean=-1,hip=(-1,-9.6),fh=(6,-3),axe=100,nh=(-8,3))),gf(dict(lean=-3.6,hip=(-3,-9),nf=(-8,0),fh=(0,-8),nh=(-9,2),axe=136,mouth=1),fx=lambda R:R.star(*polar(R.hand,136,14),6,HIT[:2])),gf(ch,fx=sw),gf(ch,fx=lambda R:(R.arc(6,-16,43,35,70,-64,11,HIT,wear=.5),R.dust(38,1,1.1))),gf(dict(hip=(3,-8.4),lean=4,nf=(-7,0),ff=(8,0),fh=(10,8),axe=-24))]
    return O
def _drop(R,x,y,king=False):
    R.limb([(x-7,y-1),(x+8,y)],2.4,'wood',2);k=R.poly([(x+4,y-1),(x+9,y-1),(x+11,y-6),(x+6,y-8),(x+2,y-6)]);R.part(k,'steel',2);R.line((x+2,y-7),(x+11,y-6),'e4f0f4')
def heavy():
    O={};B=lambda f:[0,0,1,1.4,1,0][f];f0=lambda p,fx=None:gf(p,True,fx)
    O['idle']=[f0(dict(sq=B(f),hip=(0,-9.5+B(f)*.4),axe=46-B(f)*3,nh=(-5,6+B(f)*.4),shut=f==4)) for f in range(6)]
    def w(f): a=f/8*6.283;g=lambda q:(math.cos(q)*5.4+.5,-max(0,-math.sin(q))*3.6);return dict(hip=(0,-9.4-abs(math.sin(a))),lean=2,nf=g(a),ff=g(a+math.pi),nh=(-4-math.cos(a)*1.4,6),fh=(8+math.cos(a)*1.6,6),axe=48+math.cos(a)*7)
    O['walk']=[f0(w(f)) for f in range(8)]
    O['hurt']=[f0(dict(lean=l,hip=(-x,-9),nf=(-6,0),ff=(6,0),nh=(-3,3),fh=(9,2),axe=70,shut=s,mouth=1)) for l,x,s in((-1,1,1),(-3,2,1),(-2,1,1),(0,0,0))]
    mace=lambda x,y:lambda R:(R.limb([(x-12,y),(x+6,y)],2.6,'wood',2),R.ball(x+9,y,4,4,'iron',2),[R.limb([polar((x+9,y),d,3),polar((x+9,y),d,5.4)],[2.4,1.2],'steel',2) for d in range(0,360,60)])
    O['death']=[f0(dict(lean=-3,hip=(-2,-9),nh=(-8,1),fh=(9,-1),axe=80,mouth=1,shut=1)),f0(dict(lean=-6,hip=(-4,-7),ff=(5,-2),nh=(-8,-2),fh=(9,-3),axe=110,mouth=1,shut=1)),fallen(f0(dict(axe=None,shut=1,mouth=1,nh=(-4,5),fh=(9,2))),-10,mace(24,-8)),fallen(f0(dict(axe=None,shut=1,nh=(-4,6),fh=(8,8),lean=0)),-10,mace(24,-3))]
    back=dict(hip=(-3,-9),lean=-4,nf=(-8,0),ff=(6,0),nh=(2,4),fh=(2,-7),axe=128);th=dict(hip=(4,-8),lean=6,nf=(-9,0),ff=(11,0),nh=(-7,3),fh=(12,5),axe=-22,mouth=1)
    def hit(R): R.arc(6,-18,50,38,126,-60,24,HIT,head=5);R.arc(6,-18,57,45,70,-30,3,HIT);R.dust(36,1,1.6);[R.ray(42,-3,d,l,4,HIT[:2]) for d,l in((22,26),(60,22),(100,14))]
    O['attack02']=[f0(dict()),f0(dict(lean=-1,hip=(-1,-9.4),fh=(6,-3),axe=92,nh=(-2,5))),f0(back),f0({**back,**dict(lean=-5,axe=140)},lambda R:R.star(*polar(R.hand,140,17),8,HIT[:2])),f0(th,hit),f0(th,lambda R:(R.arc(6,-18,52,40,70,-62,13,HIT,wear=.5),R.dust(42,1,1.4),R.motes(40,-14,6,24,8,72,HIT))),f0({**th,**dict(mouth=0)}),f0(dict(hip=(2,-8.8),lean=3,fh=(10,7),axe=0))]
    return O
# ---------------------------------------------------------------- bat
def bat():
    def one(wing,y=0,tilt=0,open_=False,shut=False,fx=None,dead=False):
        """wing: angle of the wings, +up"""
        R=Rig();cx,cy=1,-16+y
        for sx,b in((1,-.5),(-1,.2)):
            sh=(cx+sx*4,cy-2);el=polar(sh,90-sx*(90-wing),10);wr=polar(el,90-sx*(90-wing*.4+18),11);tips=[polar(el,90-sx*(90-wing*.4+k),l) for k,l in((18,11),(58,11),(96,8.4))]
            p=[sh,el,wr];mid=lambda a,c:((a[0]+c[0])/2*.7+el[0]*.3,(a[1]+c[1])/2*.7+el[1]*.3);root=(cx+sx*3,cy+4);pts=[sh,el,tips[0],mid(tips[0],tips[1]),tips[1],mid(tips[1],tips[2]),tips[2],mid(tips[2],root),root];m=R.poly(pts);v=np.hypot(R.X-el[0],R.Y-el[1]);R.part(m,'night',1.6+b+(v>7)*.6)
            [R.line(el,t,'9070a4' if sx<0 else '5c4474') for t in tips[1:]];R.limb([sh,el,tips[0]],[2.6,2,1.2],'night',2.2+b)
            R.dot(el[0],el[1]-2,'e0d0ac')
        for sx in(1,-1): R.limb([(cx+sx*3.4,cy-4.6),(cx+sx*5.4,cy-10)],[4,1.2],'night',2.1 if sx<0 else 1.5);R.line((cx+sx*3.8,cy-5.6),(cx+sx*4.8,cy-8),'c0608c')
        R.ball(cx,cy,6.6,6.4,'night',1.9);[R.dot(cx+a,cy+3+b,'9070a4') for a,b in((-3,0),(-1,1),(1,0),(3,1),(0,2))]
        for ex in(-.6,4):
            if shut: R.line((cx+ex-.6,cy-.6),(cx+ex+1.4,cy-.2),'fff0a0')
            else: [R.dot(cx+ex+i,cy-1+j,'ff5a5a' if i else 'ffb0a0') for i in(0,1) for j in(0,1)];R.dot(cx+ex+1,cy,'fff4d0')
        if open_: R.part(R.ell(cx+2.4,cy+3,3,2),'crimson',.6);[R.dot(cx+a,cy+2,'ffffff') for a in(.6,4)];[R.dot(cx+a,cy+3,'ffffff') for a in(.6,4)]
        else: R.dot(cx+1,cy+2.4,'ffffff');R.dot(cx+4,cy+2.4,'ffffff')
        for a in(-2,2): R.limb([(cx+a,cy+6),(cx+a+.4,cy+8)],1.4,'fur',1.6)
        R.done();R.body=R.a[...,3]>0
        if fx: fx(R)
        return R.image()
    O={};W=[one(42,1),one(66,2),one(18,0),one(-22,-2),one(-40,-2),one(8,0)];O['walk']=W;O['idle']=W
    O['hurt']=[one(60,0,shut=True,open_=True),one(76,1,shut=True,open_=True),one(50,1,shut=True),one(10)]
    O['attack01']=[one(30),one(64,-2),one(78,-5,open_=True),one(-6,2,open_=True,fx=lambda R:(R.ghost(R.body,-9,-2,'9070a4',2),R.ghost(R.body,-18,-4,'5c4474',2),R.wind(-24,-28,-6,26,73,HIT),R.arc(8,-14,24,22,80,-84,13,HIT,head=4))),one(-30,3,open_=True,fx=lambda R:R.arc(12,-14,24,22,50,-70,7,HIT,wear=.4)),one(20)]
    O['death']=[one(70,-2,shut=True,open_=True),one(84,4,shut=True,open_=True),one(-34,8,shut=True),one(-26,9,shut=True)]
    return O
# ---------------------------------------------------------------- slimes
def blob(R,x,base,W,H,lean=0.,eye='open',mouth=0,big=1.,core=True,mat='jelly',smear=0.):
    """a drop of jelly: glossy cap, dark rim, bubbles; lean pushes the top sideways"""
    t=(base-R.Y)/H;sx=lean*np.clip(t,0,1)**1.4;w=W*np.where(t>.18,np.sqrt(np.clip(1-(np.clip(t-.18,0,1)/.82)**2.3,0,1)),1.+.05*(1+np.cos(np.clip(t,0,.18)*17.45)));u=(R.X-x-sx)/np.maximum(W,1);m=(t>=0)&(t<=1)&(np.abs(R.X-x-sx)<=w)
    q=(np.abs(R.X-x-sx)/np.maximum(w,.5));far=np.hypot((u+.34)*.95,(t-.74)*1.15);lit=3.05-far*1.75-np.maximum(0,q-.8)*2.4*(u>-.2)-(t<.10)*.7+(((np.floor(R.X)+np.floor(R.Y))%2)*.16 if big>1.4 else 0);R.part(m,mat,lit)
    rim=m&(q>.80)&(u>.2)&(t>.1)&(t<.8);R.part(rim&(q<.92),mat,2,False)                      # light coming back through the far side
    R.glow(R.ell(x+lean*.75-W*.42,base-H*.79,W*.12,max(.8,H*.045),20)&m,'fbffe0')
    for a,b,r in((-.6,.24,1.2),(.34,.16,1.5),(.62,.42,1.),(-.2,.12,1.),(.1,.86,.9)):
        k=R.ell(x+lean*b+a*W*.9,base-b*H,r*big,r*big)&m;R.part(k,mat,3,False);R.dot(x+lean*b+a*W*.9+r*big*.5,base-b*H+r*big*.5,'2e8c54') if k.any() else None
    ex,ey=x+lean*.55+W*.12,base-H*.5
    if H<12: return m
    for d in(-.26*W,.30*W):
        X=ex+d;e=(2.1 if big<1.4 else 2.9)*big
        if eye=='shut': R.limb([(X-e*.8,ey),(X,ey+e*.4),(X+e*.8,ey)],max(1.1,.55*big),'jelly',0,False)
        else:
            k=R.ell(X,ey,e*.82,e*(1.15 if eye=='open' else 1.4))&m;s=R.a;s[k,:3]=c('14261c');R.dot(X-e*.45,ey-e*.6,'ffffff')
            if big>1.4: [R.dot(X-e*.45+i,ey-e*.6+j,'ffffff') for i in(0,1) for j in(0,1)];k=R.ell(X+e*.2,ey+e*.6,e*.36,e*.3)&m;s[k,:3]=c('3e9c6c')
    if big>1.4:                                                                            # angry brows
        for d,sg in((-.26*W,1),(.30*W,-1)): y1=ey-(9 if eye!='shut' else 5);R.limb([(ex+d-sg*8,y1-3.4),(ex+d+sg*6.4,y1+2.4)],[2.6,3.6],'jelly',0,False)
    my=ey+3.4*big
    if mouth: k=R.ell(ex+.02*W,my+mouth*.4,W*.24,mouth)&m;s=R.a;s[k,:3]=c('4e1430');k2=R.ell(ex+.02*W,my+mouth*.9,W*.17,mouth*.6)&k;s[k2,:3]=c('d84850');[R.limb([(ex+a*W,my-mouth*.4),(ex+a*W,my-mouth*.4+1.6*big)],[1.4*big,.8],'pale',3,False) for a in(-.13,.17)]
    else: R.limb([(ex-1.5*big,my-.4),(ex,my+.3*big),(ex+1.7*big,my-.4)],max(1.05,.5*big),'jelly',0,False)
    return m
def slime():
    def one(W,H,lean=0,x=0,fx=None,**k):
        R=Rig();blob(R,x,0,W,H,lean,**k);R.done()
        for a,b in((-W-3,1.6),(W+3,1.2)): None
        R.body=R.a[...,3]>0
        if fx: fx(R)
        return R.image()
    GO=('fbffe0','d0f05c','74c43c');O={}
    O['idle']=[one(16,17),one(15.4,18.4),one(14.4,20.4),one(14.6,20),one(15.6,18.2,eye='shut'),one(16.8,16)]
    O['walk']=[one(17,15.6,1),one(19,13,2),one(16,18,5),one(13.4,22.6,5),one(14.4,21,2),one(18.4,14)]
    O['hurt']=[one(17,14.6,-4,eye='shut',mouth=2),one(13.4,21,-7,eye='shut',mouth=2.6),one(16,17,-3,eye='shut'),one(16,17)]
    O['attack01']=[one(16,17),one(19,13,-2),one(14,21,-8,eye='wide',mouth=1.6),one(20,14,16,8,eye='wide',mouth=3,fx=lambda R:(R.arc(18,-9,34,16,96,-70,12,GO,head=4),R.motes(44,-10,4,18,12,74,GO))),one(20,13,12,8,mouth=2,fx=lambda R:(R.arc(20,-9,36,17,40,-70,7,GO,wear=.4),R.motes(48,-10,6,22,10,75,GO))),one(18,15,4,3)]
    def melt(i):
        def g(R): R.motes(0,-8,14+i*6,24+i*8,16-i*3,76+i,GO)
        return g
    O['death']=[one(18,14,-2,eye='shut',mouth=2),one(21,10,eye='shut',fx=melt(0)),one(24,6.4,eye='shut',fx=melt(1)),one(25,4,eye='shut',fx=melt(2))]
    return O
def slimeking():
    def crown(R,x,y,tilt=0):
        P=lambda a,b:(x+a+b*tilt,y-b);m=R.poly([P(-15,0),P(-17,14),P(-9.4,7),P(-7,17),P(-.4,8),P(0,20),P(.8,8),P(7.4,17),P(9.8,7),P(17,14),P(15,0)]);R.part(m,'gold',2.2-(R.X-x)*.075+(y-R.Y-6)*.05);R.part(R.poly([P(-15.4,-1),P(-15.6,4),P(15.6,4),P(15.4,-1)]),'gold',2.5-(R.X-x)*.09);
        for a,mm in((-10,'blue'),(0,'crimson'),(10,'blue')): q=P(a,1.6);R.ball(q[0],q[1],2.4,2,mm,2.4);R.dot(q[0]-1,q[1]-1,'ffffff')
        for a,b in((-17,15),(-7,18),(0,21),(7.4,18),(17,15)): q=P(a,b);R.ball(q[0],q[1],1.9,1.9,'gold',2.6)
        [R.line(P(a,5.2),P(a+3,5.2),'7c4430') for a in(-13,-6,1,8)]
    def one(W,H,lean=0,eye='open',mouth=0,up=0,cr=0,fx=None):
        R=Rig(256,192,128,176);m=blob(R,0,0,W,H,lean,eye,mouth,2.6)
        def inside(mask,col): k=mask&m;R.a[k,:3]=R.a[k,:3]*.42+c(col)*.58
        # swallowed adventurers' things float in the jelly: a sword, a skull, a helmet, coins
        z=H/84;sx=lean*.2;p=(W*.60+sx,-H*.14);q=(W*.74+sx,-H*.14-26*z);inside(R.seg(p,q,3)[0],'d4ecd8');inside(R.seg((p[0]-4,p[1]-5*z),(p[0]+5,p[1]-3.6*z),2.4)[0],'e4ac50');inside(R.seg(p,(p[0]-1.4,p[1]+5*z),2.4)[0],'845040')
        X,Y=-W*.68+sx,-H*.22;inside(R.ell(X,Y,5.4,5),'f4f4d0');inside(R.ell(X+.4,Y+4.6,3.2,2.4),'f4f4d0');inside(R.ell(X-1.8,Y+.4,1.4,1.6),'1c5450');inside(R.ell(X+2.4,Y+.4,1.4,1.6),'1c5450')
        for a,b in((-.30,.10),(-.12,.07),(.24,.08),(.42,.62),(-.52,.60)): inside(R.ell(a*W+lean*b,-b*H,2,1.7),'ffd860')
        crown(R,lean*.98,-H+5-cr,lean/H*.6);R.done()
        for a in(-.86,-.4,.5,.9):                                                          # drips spread on the ground
            None
        if fx: fx(R)
        return R.image()
    GO=('fbffe0','d0f05c','74c43c');O={};sp=lambda n,r0,r1,s,y=-20:lambda R:R.motes(0,y,r0,r1,n,s,GO)
    O['idle']=[one(60,84),one(61.6,82,1),one(63,79,2),one(62,81,1),one(60,84,-1,eye='shut'),one(58.6,87,-1)]
    O['jump']=[one(68,64,0,'shut'),one(74,54,0,'shut',cr=-1),one(50,106,0,'wide',7,cr=4),one(55,97,0,'open',3,cr=8),one(52,103,0,'wide',7,cr=12),one(82,44,0,'shut',cr=-2,fx=lambda R:(sp(30,60,110,81,-10)(R),R.dust(-86,-1,2.4),R.dust(86,1,2.4))),one(73,60,0,'open',cr=3)]
    O['spit']=[one(65,72,-6,'shut'),one(67,68,-10,'shut'),one(57,92,9,'wide',11,fx=lambda R:R.motes(50,-60,6,34,20,82,GO)),one(59,88,6,'wide',8),one(60,84)]
    O['death']=[one(65,72,5,'shut',6),one(76,50,0,'shut',fx=sp(26,60,100,83)),one(88,30,0,'shut',fx=sp(24,60,110,84)),one(96,20,0,'shut',fx=sp(14,70,115,85))]
    return O
# ---------------------------------------------------------------- goblin king
KG=dict(hip=(0,-26),lean=3,sq=0,head=(0,0),nf=(-13,0),ff=(14,0),nh=(-20,24),fh=(24,18),axe=52,back=False,mouth=0,shut=False,z=0,cape=(-26,46),wind=0,flip=1,x=0,over=True)
def king(R,p):
    x0=p['x'];H=(p['hip'][0]+x0,p['hip'][1]-p['z']);n=27-p['sq'];S=(H[0]+p['lean'],H[1]-n);A=lambda q:(S[0]+q[0],S[1]+q[1]);bk=p['back'];W=p['wind']
    def cloak():
        cx,cy=p['cape'];t=(S[0]+cx,min(-1,S[1]+cy));a=(S[0]-14,S[1]+2);b=(S[0]+10,S[1]+2);nx,ny=-(t[1]-S[1]),t[0]-S[0];d=math.hypot(nx,ny) or 1;nx,ny=nx/d,ny/d;mid=((S[0]+t[0])/2-2,(S[1]+t[1])/2)
        P=[a,(mid[0]+nx*15,mid[1]+ny*15)]+[(t[0]+nx*(17-i*5.6),t[1]+ny*(17-i*5.6)+(3 if i%2 else 0)) for i in range(7)]+[(mid[0]-nx*15,mid[1]-ny*15),b];m=R.poly(P)&(R.Y<=-1);v=(R.X-S[0])*nx+(R.Y-S[1])*ny;l=((R.X-S[0])*(t[0]-S[0])+(R.Y-S[1])*(t[1]-S[1]))/(math.hypot(t[0]-S[0],t[1]-S[1])**2+1);f=np.sin(v*.75+W*3+l*2);R.part(m,'royal',1.5+f*.9+v*.03-l*.4);R.part(m&(l>.90),'gold',2+f*.7,False)
    if not bk: cloak()
    def leg(f,near):
        hp=(H[0]+(-6 if near else 6.4),H[1]);f=(f[0]+x0,f[1]-p['z']);an=(f[0],f[1]-5);kn,an=ik(hp,an,12.6,11.6,-1);b=2. if near else 1.2;R.limb([hp,kn],[13,11],'moss',b);R.limb([kn,an],[10.4,9],'gold',b-.2);R.limb([(kn[0]-3,kn[1]+1),(kn[0]+4,kn[1]+.6)],5,'gold',b+.5);R.limb([(an[0]-1.6,an[1]+1.6),(an[0]+7,an[1]+2)],[7.6,6.4],'iron',b);R.limb([(an[0]+5,an[1]-.4),(an[0]+8.4,an[1]+2.4)],[4,3],'gold',b)
    leg(p['ff'],False);leg(p['nf'],True)
    def axe(h):
        a=p['axe'];
        if a is None: return
        b=polar(h,a+180,17);t=polar(h,a,38);R.limb([b,t],4.4,'wood',1.9);[R.limb([polar(h,a,k),polar(h,a,k+2)],5,'leather',2.4) for k in(-9,8,14)];R.ball(b[0],b[1],3.4,3.4,'gold',2);e=polar(h,a,29);q=lambda r,o:polar(polar(e,a,r),a-90,o)
        for sd in(1,-1):
            k=R.poly([q(-4,0),q(5,0),q(8,sd*7),q(15,sd*13),q(9,sd*19),q(0,sd*20.4),q(-9,sd*18.4),q(-14,sd*12),q(-7,sd*7)]);v=((R.X-e[0])*-math.sin(math.radians(a))-(R.Y-e[1])*math.cos(math.radians(a)))*sd*-1;up=.5 if sd*math.cos(math.radians(a))<0 else -.1;R.part(k,'iron',1.5+up+(np.abs(v)>9)*.7);R.part(k&(np.abs(v)>14.6),'steel',2.6+up,False);R.part(k&(np.abs(np.abs(v)-10.6)<.9),'crimson',2,False)
        R.ball(e[0],e[1],5.4,5.4,'gold',2);R.ball(e[0],e[1],2.4,2.4,'crimson',2.4);R.limb([polar(h,a,35),polar(h,a,42)],[4.4,1.4],'steel',2.4);R.ball(h[0],h[1],5,4.8,'moss',2)
        for i in(-1,1): g=polar(h,a,i*1.8);R.dot(g[0]+1,g[1]+1,'2a3a2c')
    def arm(q,near):
        sh=(S[0]+(-14 if near else 12.4),S[1]+7);el,h=ik(sh,A(q),14.6,14.4,1);b=2. if near else 1.4;R.limb([sh,el],[11.4,9.6],'moss',b);R.limb([el,h],[9.4,8],'moss',b);w=((el[0]*.4+h[0]*.6),(el[1]*.4+h[1]*.6));v=((el[0]*.8+h[0]*.2),(el[1]*.8+h[1]*.2));R.limb([v,w],[10.4,9.6],'gold',b);R.ball(h[0],h[1],5,4.8,'moss',2);return h
    far=None
    if not p['over']: far=arm(p['fh'],False);axe(far)
    d=R.Y-S[1];u=R.X-(S[0]-p['lean']*d/n);t=np.clip(d/n,0,1);hw=15+4*np.sin(t*2.7);m=(d>=-1)&(d<=n+3)&(np.abs(u)<=hw);R.part(m,'moss',2.1-u*.06-(d-12)*.02)
    if bk: R.part((d>=0)&(d<=n+18)&(R.Y<=-1)&(np.abs(u+W*d*.12)<=15+d*.17),'royal',1.7+np.sin(u*.8+W*2)*.9-d*.01);R.part((d>n+13)&(d<=n+18)&(R.Y<=-1)&(np.abs(u+W*d*.12)<=15+d*.17),'gold',2.2)
    else:
        k=m&(d<n*.58);R.part(k,'gold',2.3-np.abs(u+4)*.09-(np.abs(d-n*.56)<1.2)*1.2);R.part(k&(np.abs(u-2)<.8),'gold',.8,False);R.part(k&R.ell(S[0]+2,S[1]+8,4.6,4.6),'gold',3);R.ball(S[0]+2,S[1]+8,2.8,2.8,'crimson',2.3)
        g=m&(d>=n*.58)&(d<n-3);R.part(g&R.ell(H[0]+5+p['lean']*.4,H[1]-8,10,7),'moss',2.9-u*.05,False);R.dot(H[0]+4+p['lean']*.4,H[1]-6,'2a3a2c')
    k=(d>=n-4)&(d<=n+1)&(np.abs(u)<=17.4);R.part(k,'leather',2.2-u*.06);R.part(k&(np.abs(u-2)<4.4),'gold',2.6-u*.1);[R.dot(H[0]+a,H[1]-1.6,'fbdc8c') for a in(-13,-9,-5,10,14)]
    if not bk:
        k=(d>n)&(d<=n+15+(np.floor(u*.4+20)%2)*2)&(np.abs(u-1)<=7+(d-n)*.14);R.part(k,'royal',2-u*.08+np.sin(u*.9)*.5);R.part(k&(d>n+11),'gold',2.2,False)
    # crowned head
    X,Y=S[0]+4+p['head'][0]+p['lean']*.4,S[1]-9+p['head'][1]
    for sx,b in((1,1.4),(-1,2.)): R.limb([(X+sx*11,Y),(X+sx*19,Y-3),(X+sx*25,Y-8)],[9,7,2],'moss',b);R.limb([(X+sx*14,Y-.6),(X+sx*20,Y-3.4)],2.6,'rust',1.4,False);R.ball(X+sx*19,Y+2.4,2.2,2.6,'gold',2.2)
    m=R.ell(X,Y,14,12.6);R.part(m,'moss',2.0-(R.X-X)*.05-(R.Y-Y)*.09)
    if not bk:
        R.part(m&R.ell(X+3,Y+6,11,7),'moss',2.3-(R.X-X)*.06-(R.Y-Y-5)*.08,False)
        for ex in(-3,7.4):
            if p['shut']: R.limb([(X+ex-1.4,Y-1),(X+ex+2.6,Y-.4)],1.4,'moss',0,False)
            else: k=R.ell(X+ex,Y-1,2.8,2.4);R.part(k,'gold',3,False);R.part(R.ell(X+ex+.8,Y-.8,1.2,1.7),'crimson',.6,False);R.dot(X+ex-1,Y-2,'ffffff')
        R.limb([(X-7.4,Y-6),(X+1,Y-3.4)],3,'moss',.4,False);R.limb([(X+4.6,Y-3.4),(X+11.6,Y-6)],3,'moss',.4,False);R.ball(X+4,Y+3,3.6,3,'moss',2.5)
        if p['mouth']: k=R.ell(X+3,Y+8.4,7.4,3.4);R.part(k,'crimson',.6);R.part(R.ell(X+3,Y+10,4.4,1.6)&k,'crimson',2,False)
        else: R.limb([(X-4.6,Y+7.4),(X+3,Y+8.6),(X+10.6,Y+7.2)],1.5,'moss',0,False)
        for a in(-3,9): R.limb([(X+a,Y+9),(X+a+(-.8 if a<0 else .8),Y+3.8)],[3.4,1],'bone',2.4)
        for i in range(5): R.limb([(X-5+i*4,Y+12),(X-4.4+i*3.6,Y+16.6+(i==2)*2)],[3,1.4],'rust',2-(i%2)*.6)
    q=lambda a,b:(X+a,Y-8-b);k=R.poly([q(-13.6,-1),q(-16,12),q(-8.6,6),q(-6,16),q(-.6,7),q(1,19),q(2.4,7),q(8,16),q(10,6),q(17,12),q(14.4,-1)]);R.part(k,'gold',2.2-(R.X-X)*.07+(Y-14-R.Y)*.05);R.part(R.poly([q(-14,-2),q(-14.2,3),q(14.8,3),q(14.6,-2)]),'gold',2.6-(R.X-X)*.08)
    for a in(-9,1,10.6): R.ball(X+a,Y-8.4,2.3,2,'crimson' if a!=1 else 'teal',2.3)
    for sx in(-1,1): R.limb([(X+sx*13,Y-6),(X+sx*20,Y-11),(X+sx*20.6,Y-22)],[7,5.4,1.4],'bone',2.1 if sx<0 else 1.6);[R.line((X+sx*20-1.4,Y-12-i*3),(X+sx*20+1.4,Y-11.4-i*3),'a89080') for i in(0,1,2)]
    if p['over']: far=arm(p['fh'],False);axe(far)
    nh=arm(p['nh'],True)
    for sx,b in((-1,2.),(1,1.5)):
        if sx>0 and p['over']: continue
        x,y=S[0]-15,S[1]+4;R.ball(x,y,9.4,7.6,'gold',b);R.limb([(x-7.6,y+4),(x+7.6,y+4.6)],2.4,'gold',1);R.limb([(x-5,y-5),(x-9,y-12)],[5,1.2],'bone',2.2);R.limb([(x+2,y-6.4),(x+.6,y-13)],[4.4,1.2],'bone',2.2)
    R.hand=far;return R
def goblinking():
    def f(p,fx=None,k=None):
        R=Rig(400,260,200,224);king(R,{**KG,**p});R.done();R.body=R.a[...,3]>0
        if fx: fx(R)
        return R.image()
    O={};B=[0,.6,1.6,2,1.2,.2]
    O['idle']=[f(dict(sq=b,hip=(0,-26+b*.4),axe=52-b*2,cape=(-26-b,46),wind=b*.3,shut=i==5)) for i,b in enumerate(B)]
    def w(i): a=i/8*6.283;g=lambda q:(math.cos(q)*13+1,-max(0,-math.sin(q))*7);return dict(hip=(0,-25.6-abs(math.sin(a))*2),lean=5,nf=g(a),ff=g(a+math.pi),nh=(-19-math.cos(a)*7,22),fh=(23+math.cos(a)*3,17),axe=54+math.cos(a)*6,cape=(-32-math.sin(a*2)*2,43),wind=math.sin(a*2))
    O['walk']=[f(w(i)) for i in range(8)]
    O['hurt']=[f(dict(lean=l,hip=(-x,-25),nh=(-24,8),fh=(24,8),axe=70,shut=s,mouth=1,cape=(-18,46))) for l,x,s in((-3,2,1),(-8,5,1),(-6,4,1),(0,1,0))]
    down=dict(hip=(-2,-14),nf=(-18,0),ff=(14,0),lean=10,shut=1,cape=(-34,28))
    def loose(R): R.motes(10,-60,20,60,20,91,GOLD)
    O['death']=[f(dict(lean=-10,hip=(-6,-24),nh=(-24,0),fh=(24,0),axe=100,mouth=1,shut=1,cape=(-16,46)),loose),f({**down,**dict(hip=(-3,-18),fh=(22,18),axe=62,mouth=1,nh=(-16,22))},lambda R:(loose(R),R.dust(-30,-1,2),R.dust(34,1,2))),f({**down,**dict(fh=(21,16),axe=60,nh=(-10,24),lean=13,head=(3,4))},lambda R:R.dust(-34,-1,1.6)),f({**down,**dict(hip=(-2,-10),fh=(20,14),axe=10,nh=(-6,20),lean=17,sq=5,head=(5,8),cape=(-38,20))})]
    up=dict(hip=(-4,-24.6),lean=-5,nf=(-16,0),ff=(13,0),fh=(6,-12),nh=(-2,-4),axe=128,cape=(-16,46));low=dict(hip=(8,-20.6),lean=14,nf=(-22,0),ff=(24,0),nh=(-22,10),mouth=1,cape=(-42,26),wind=1,head=(2,2))
    def sweep(R): R.arc(6,-36,108,46,104,-150,46,GOLD,rot=6,head=5);R.arc(6,-36,120,55,50,-70,6,GOLD,rot=6);R.dust(70,1,2.4);R.motes(70,-24,10,50,24,92,GOLD)
    O['attack01']=[f(dict()),f({**up,**dict(lean=-1,hip=(-2,-25.6),fh=(16,-6),axe=96)}),f(up,lambda R:R.star(*polar(R.hand,128,34),16,GOLD[:2])),f({**low,**dict(fh=(8,24),axe=-128)},sweep),f({**low,**dict(fh=(-2,24),axe=-158)},lambda R:(R.arc(6,-36,110,48,20,-158,24,GOLD,rot=6,wear=.45),R.motes(60,-20,10,50,18,93,GOLD))),f({**low,**dict(fh=(-6,22),axe=190,wind=.4,cape=(-36,34),mouth=0)}),f({**low,**dict(hip=(4,-22.6),lean=9,fh=(0,24),axe=-140,wind=.2,cape=(-32,40),mouth=0)})]
    # the spin: front, side, back, side, twice round
    def turn(i,z=0):
        b,a,s=((False,-8,1),(False,188,-1),(True,172,-1),(True,8,1))[i%4]
        def ring(R):
            y=-34
            for dy,rx,w in((0,122,52),(12,104,24),(-10,96,16)): R.arc(0,y+dy,rx,rx*.24,i*90+350,i*90,w*.5,BLOOD,under=True,head=8);R.arc(0,y+dy,rx,rx*.24,i*90+190,i*90+352,w,BLOOD,head=8)
            R.dust(-50*s,-s,2);R.motes(0,y,70,130,18,94+i,BLOOD,under=True)
        return f(dict(hip=(0,-23),lean=4*s,nf=(-15,0),ff=(15,0),fh=(25*s,14),nh=(-20*s,12),axe=a,back=b,mouth=1,wind=1.2*s,cape=(-40*s,28),over=not b),ring)
    O['attack02']=[f(dict(hip=(-2,-23),lean=-4,fh=(-6,16),nh=(-20,16),axe=186))]+[turn(i) for i in(0,1,2,3,0,1,2,3,0)]+[f({**low,**dict(fh=(26,18),axe=-20,wind=.3,cape=(-34,36),mouth=0)},lambda R:R.dust(60,1,2))]
    air=dict(hip=(0,-30),lean=-4,nf=(-14,-6),ff=(12,-10),fh=(2,-16),nh=(-4,-10),axe=126,mouth=1,cape=(-20,30));cr=dict(hip=(6,-16),lean=16,nf=(-24,0),ff=(24,0),head=(3,5),fh=(27,19),nh=(14,22),axe=-18,mouth=1,cape=(-38,14),wind=1)
    def slam(R): R.arc(14,-46,104,92,116,-40,52,BLOOD,head=5);R.arc(14,-46,116,104,74,-20,6,BLOOD);[R.ray(90,-4,d,l,9,GOLD[:2]) for d,l in((12,60),(38,56),(66,52),(100,40),(140,30))];R.dust(100,1,3);R.dust(50,-1,2.4)
    O['attack03']=[f(dict()),f(dict(hip=(-2,-17),lean=6,fh=(14,10),nh=(-14,20),axe=80,nf=(-16,0),ff=(16,0),head=(1,2),cape=(-28,34))),f({**air,**dict(cape=(-18,52))}),f({**air,**dict(axe=138,hip=(0,-29),lean=2,cape=(-26,-6),wind=1)},lambda R:R.star(*polar(R.hand,138,34),14,GOLD[:2])),f(cr,slam),f(cr,lambda R:(R.arc(14,-46,106,94,60,-44,28,BLOOD,wear=.45),R.dust(108,1,2.8),R.dust(44,-1,2.4),R.motes(90,-20,10,60,24,97,GOLD))),f(cr,lambda R:(R.arc(14,-46,108,95,20,-46,14,BLOOD,wear=.7),R.dust(116,1,2),R.motes(90,-30,20,70,14,98,GOLD))),f({**cr,**dict(mouth=0,wind=.3)}),f({**cr,**dict(hip=(4,-20),lean=11,mouth=0,wind=.1,cape=(-32,34))})]
    return O
# ---------------------------------------------------------------- straw dummies
def dummy():
    def one(lean=0,arm=0,hit=False,club=None,fx=None):
        R=Rig();q=lambda x,y:(x+lean*(-y/40)**1.3 if y<0 else x,y);R.limb([(0,0),q(0,-20)],4.6,'wood',1.8);[R.limb([(a,-1),(a*.2,-5)],3,'wood',1.7) for a in(-7,7)];y=-29;L,Rr=q(-15,y+arm),q(15,y-arm);R.limb([L,q(0,y),Rr],4,'wood',2)
        for p,s in((L,-1),(Rr,1)): [R.limb([p,(p[0]+s*4+b*.4,p[1]+b)],[2.6,1.2],'straw',2.2) for b in(-3,0,3)];R.limb([(p[0]-s*2,p[1]-1),(p[0]-s*2,p[1]+1)],4.6,'leather',2)
        cx=q(0,-22)[0];m=R.ell(cx+lean*.1,-22,9,11);R.part(m,'straw',2.1-(R.X-cx)*.12-(R.Y+22)*.07-((np.floor(R.X+R.Y*.3)%4)==0)*.8);R.part(m&(np.abs(R.X-cx+(R.Y+22)*.9)<1.3),'leather',2);R.part(m&(np.abs(R.X-cx-(R.Y+22)*.9)<1.3),'leather',2.4);R.part(m&(np.abs(R.Y+13.4)<1.3),'leather',2);[R.limb([(cx+a,-12),(cx+a*1.2,-8)],[2.4,1],'straw',2-(a%2)*.5) for a in(-6,-3,0,3,6)]
        for r,k in((5.4,'red'),(3.6,'white'),(1.8,'red')): R.part(R.ell(cx+1,-23,r,r),k,2.3-(R.X-cx)*.1,r>5)
        h=q(0,-40);m=R.ell(h[0],-40,7.6,7.4);R.part(m,'cream',2.1-(R.X-h[0])*.13-(R.Y+40)*.11);R.limb([(h[0]-4.6,-33.6),(h[0]+4.6,-33.4)],2.4,'leather',2)
        for e in(-1.4,4): (([R.dot(h[0]+e+i,-41+i,'4a2c30') for i in(-1,0,1)],[R.dot(h[0]+e-i,-41+i,'4a2c30') for i in(-1,0,1)]) if hit else R.ball(h[0]+e,-41,1.3,1.5,'black',.4))
        R.line((h[0]-1.4,-37),(h[0]+4.6,-37),'4a2c30');[R.line((h[0]+a,-38),(h[0]+a,-36),'4a2c30') for a in(-1,1.4,4)]
        m=R.ell(h[0]-.4,-45,12.4,2.8);R.part(m,'straw',2.4-(R.X-h[0])*.08);m=R.ell(h[0]-.6,-46,6.6,6.6)&(R.Y<=-45);R.part(m,'straw',2.4-(R.X-h[0])*.14-((np.floor(R.X-R.Y)%4)==0)*.7);R.part(m&(R.Y>-47.6),'red',2.2-(R.X-h[0])*.1)
        if club is not None: t=polar(Rr,club,20);R.limb([polar(Rr,club+180,4),t],[2.6,5.6],'wood',2);[R.limb([polar(Rr,club,k),polar(Rr,club,k+1.4)],5.4,'iron',2) for k in(11,16)];R.ball(Rr[0],Rr[1],2.4,2.4,'leather',2)
        R.done();R.tip=polar(Rr,club or 0,18)
        if fx: fx(R)
        return R.image()
    bits=lambda n,s:lambda R:R.motes(0,-26,14,34,n,s,('f8e09c','dcb45c','a87c40'))
    return dict(idle=[one()],hurt=[one(-9,3,True,fx=bits(16,61)),one(7,-3,True,fx=bits(10,62)),one(-3,1)],attack01=[one(0,club=60),one(-6,-4,club=100),one(-10,-7,club=130,fx=lambda R:R.star(*R.tip,7,HIT[:2])),one(9,8,club=-30,fx=lambda R:(R.arc(8,-26,42,36,110,-60,20,HIT,head=5),bits(8,63)(R))),one(7,6,club=-36,fx=lambda R:R.arc(8,-26,43,37,40,-62,10,HIT,wear=.5)),one(2,1,club=20)])
ALL=dict(orc=goblin,aorc=heavy,bat=bat,slime=slime,sking=slimeking,gking=goblinking,dummy=dummy)
def everything(only=None):
    O={}
    for n,g in ALL.items():
        if not only or any(x.split('_')[0]==n for x in only):
            for a,F in g().items(): O[f"{n}_{a}"]=strip(F)
    return O
