"""The wolf who leads them, drawn the way the pack draws its werewolf (black line, slate fur in few steps, pale muzzle, red eyes, a strap, a pale chopping blade) but as large as the slime king and at the same size of pixel.
He is a small puppet: a pose is a handful of numbers, the limbs follow by themselves, and every frame lies on the way between two poses. So nothing jumps from one picture to the next, and the pale sweep behind the blade is the way the blade really went.
200x128 frames, he stands at x=100 with his soles on y=112, facing right. Two coats: his own, and the one the full moon gives him."""
import math
import numpy as np
from PIL import Image,ImageDraw
from sprites import strip,hx
W_,H_,CX,GY,Z=200,128,100,112,4
K=hx('000000')
COAT=dict(
    slate=dict(f=('1c3340','355464','497083','6f95a8','a7c4d2'),n=('142733','264353','355464','4a6d7e','6a8a9a'),p=('607581','8b9fa8','b4c6ce','dfe9ed'),eye=('880000','ff4030','ffd0a0')),
    moon=dict(f=('33405e','5c7090','8ba4c4','c4d8ec','ffffff'),n=('26304c','43547a','60789e','86a0c4','b0c8e4'),p=('8094b4','b4c8e0','e0ecf8','ffffff'),eye=('ff2020','ff7050','ffffff')))
RED=('4c1220','8c2430','d0443c','f0785c');HIDE=('2c1a20','5c2c26','865847','b07c5c');STEEL=('56707c','8ba4ae','c9d5d9','ffffff');GOLD=('8a5c24','e6bf5c')
C=lambda a:(math.cos(math.radians(a)),math.sin(math.radians(a)))
def area(*P):
    """polygons in his own measure (x forward, y up from the ground) -> the pixels they fill"""
    im=Image.new("L",(W_*Z,H_*Z));d=ImageDraw.Draw(im)
    for p in P: d.polygon([((CX+x)*Z,(GY+1-y)*Z) for x,y in p],fill=255)
    return np.array(im.reduce(Z))>=128
def moved(m,x,y):
    o=np.zeros_like(m);h,w=m.shape;o[max(0,y):h+min(0,y),max(0,x):w+min(0,x)]=m[max(0,-y):h-max(0,y),max(0,-x):w-max(0,x)];return o
def grow(m): return m|moved(m,1,0)|moved(m,-1,0)|moved(m,0,1)|moved(m,0,-1)
def limb(P,R,n=7):
    """a tapering tube through the points P with half widths R, rounded at both ends"""
    A=[];
    for (x0,y0),(x1,y1),r0,r1 in zip(P,P[1:],R,R[1:]):
        a=math.atan2(y1-y0,x1-x0);s,c=math.sin(a),math.cos(a);A.append([(x0-s*r0,y0+c*r0),(x1-s*r1,y1+c*r1),(x1+s*r1,y1-c*r1),(x0+s*r0,y0-c*r0)])
    for (x,y),r in zip(P,R): A.append([(x+r*C(i*360/14)[0],y+r*C(i*360/14)[1]) for i in range(14)])
    return A
def tufts(P,a,L,w):
    """locks of hair standing off the points P in the direction a"""
    return [[(x-w*C(a+90)[0],y-w*C(a+90)[1]),(x+L*C(a+d)[0],y+L*C(a+d)[1]),(x+w*C(a+90)[0],y+w*C(a+90)[1])] for (x,y),d in P]
def bend(a,b,l0,l1,way):
    """the joint between a and b"""
    dx,dy=b[0]-a[0],b[1]-a[1];d=max(.01,math.hypot(dx,dy));k=min(d,(l0+l1)*.999);u=(l0*l0-l1*l1+k*k)/(2*k);h=math.sqrt(max(0,l0*l0-u*u));ex,ey=dx/d,dy/d;j=(a[0]+ex*u-ey*h*way,a[1]+ey*u+ex*h*way);return j,(a[0]+ex*k,a[1]+ey*k)
BASE=dict(hx=-8,hy=25,tors=60,neck=26,head=-6,jaw=0,ear=0,hfx=20,hfy=22,sa=12,hbx=16,hby=30,ffx=6,ffy=0,fbx=-18,fby=0,tail=196,curl=-34,wave=0,flow=186,puff=0,sx=1,claw=0,eye=0,rot=0,blade=1)
def pose(b=None,**k): return {**(b or BASE),**k}
def mix(a,b,u): return {k:a[k]+(b[k]-a[k])*u for k in a}
class Canvas:
    def __init__(s): s.o=np.zeros((H_,W_,4),np.uint8)
    def part(s,m,T,lit=2,line=True,shade=2,ink=None):
        """one piece: a black line round it, a dark one where it lies on the rest of him, light along its upper left, shadow along its lower right"""
        if line: l=grow(m)&~m;on=s.o[...,3]>0;s.o[l&~on]=K;s.o[l&on]=hx(ink or T[0])
        s.o[m]=hx(T[2]);s.o[m&~moved(m,-1,-shade)]=hx(T[1]);l=m&~moved(m,1,lit);s.o[l&moved(l|m,0,0)]=hx(T[3])
    def put(s,m,c): s.o[m]=hx(c) if isinstance(c,str) else c
def draw(q,coat='slate',sweep=None):
    T=COAT[coat];F,N,P=T['f'],T['n'],T['p'];c=Canvas();sx=q['sx'];R=lambda L:[[(x*sx,y) for x,y in p] for p in L];wild=q['puff']+(1.2 if coat=='moon' else 0)
    if q['rot']:                                                                               # the whole of him turned round his middle, for a leap or a fall
        r=math.radians(q['rot']);ox,oy=q['hx']+5,q['hy']+7;R0=lambda L:[[((x-ox)*math.cos(r)-(y-oy)*math.sin(r)+ox,(x-ox)*math.sin(r)+(y-oy)*math.cos(r)+oy) for x,y in p] for p in L];R1=R;R=lambda L:R1(R0(L))
    A=lambda L:area(*R(L))
    hip=(q['hx'],q['hy']);t=q['tors'];ch=(hip[0]+18*C(t)[0],hip[1]+18*C(t)[1]);up=C(t);bk=C(t+90)
    nk=(ch[0]+4*up[0],ch[1]+4*up[1]);hd=(nk[0]+10*C(q['neck'])[0],nk[1]+10*C(q['neck'])[1])
    # ---- tail
    L=[];x,y=hip[0]-4,hip[1]+1;a=q['tail']
    for i in range(6): L.append((x,y));x+=5.2*C(a)[0];y+=5.2*C(a)[1];a+=q['curl']/5+math.sin(q['wave']+i*.9)*7
    w=[2.4,3.6,4.8+wild*.4,4.9+wild*.5,3.6,1.2];m=A(limb(L,w)+tufts([(L[3],24),(L[4],-20),(L[4],18)],a,9+wild,2.6));c.part(m,N,2);c.put(A(limb(L[3:],[w[3]*.5,w[4]*.55,.5]))&m,F[3]);c.put(A(limb(L[4:],[1.6,.4]))&m,P[2])
    # ---- legs: thigh, shank, and the long foot he walks on the tips of
    def leg(fx,fy,T,near):
        h=(hip[0]+(1.5 if near else 2.5),hip[1]-1+(0 if near else 1));lift=min(1,fy/9);hock=(fx-5-2*lift,fy+8.5-lift*1.5);kn,hk=bend(h,hock,13,13,1);toe=(fx,fy+1.6)
        c.part(A(limb([hk,(fx-1.5,fy+2.2),(fx+4.5,fy+1.5)],[2.3,2.4,1.7])+limb([kn,hk],[3.6,2.2])+tufts([(hk,0)],150,6,1.8)),T,1)
        for i in(2.2,5): c.put(area([((fx+i)*sx,fy-.2),((fx+i+1.2)*sx,fy-.2),((fx+i+1)*sx,fy+1.2),((fx+i)*sx,fy+1.2)]) if not q['rot'] else A([[(fx+i,fy-.2),(fx+i+1.2,fy-.2),(fx+i+1,fy+1.2),(fx+i,fy+1.2)]]),P[3])
        m=A(limb([h,kn],[6.2,3.8])+tufts([(kn,10),((h[0]*.5+kn[0]*.5-3,h[1]*.5+kn[1]*.5-2),14)],215,7,2.2));c.part(m,T,2);c.put(A(tufts([((h[0]*.55+kn[0]*.45+1,h[1]*.55+kn[1]*.45+2),0)],250,7,1.3))&m,T[3]);return m
    leg(q['fbx'],q['fby'],N,False)
    # ---- the arm behind, with its claws
    def paw(hand,el,T,closed):
        a=math.degrees(math.atan2(hand[1]-el[1],hand[0]-el[0]));c.part(A(limb([hand,(hand[0]+1.5*C(a)[0],hand[1]+1.5*C(a)[1])],[3.2,2.8])),T,1)
        if not closed:
            for d in(-34,-6,22): p=(hand[0]+3*C(a+d)[0],hand[1]+3*C(a+d)[1]);m=A(tufts([(p,0)],a+d*(.6+q['claw']*.6)-10,6+q['claw']*2,1.1));c.o[grow(m)&(c.o[...,3]==0)]=K;c.put(m,P[3])
    def arm(sh,hx_,hy_,T,closed):
        el,hand=bend(sh,(hx_,hy_),12,12.5,-1);c.part(A(limb([el,hand],[3.7,2.5])+tufts([(el,-14),(el,16)],math.degrees(math.atan2(el[1]-hand[1],el[0]-hand[0])),7+wild,1.9)),T,1);m=A(limb([sh,el],[5.4,3.5]));c.part(m,T,2);return el,hand
    sb=(ch[0]+3.5,ch[1]-1.5);el,hand=arm(sb,q['hbx'],q['hby'],N,False);paw(hand,el,N,False)
    # ---- the cloth's loose ends, in the wind behind him
    for j,(l,dy,ph) in enumerate(((33,1.5,0),(26,-2.5,1.4))):
        L=[];x,y=nk[0]-5*up[1],nk[1]+dy+1;a=q['flow']+j*7
        for i in range(6): L.append((x,y));x+=l/5*C(a)[0];y+=l/5*C(a)[1];a+=math.sin(q['wave']*1+i*1.15+ph)*13
        m=A(limb(L,[1.8,2.2,2.6,2.9,2.8,2.5])+[[(L[-1][0]+3*C(a+90)[0],L[-1][1]+3*C(a+90)[1]),(L[-1][0]+5*C(a+18)[0],L[-1][1]+5*C(a+18)[1]),(L[-1][0]+1*C(a)[0],L[-1][1]+1*C(a)[1]),(L[-1][0]+5*C(a-18)[0],L[-1][1]+5*C(a-18)[1]),(L[-1][0]-3*C(a+90)[0],L[-1][1]-3*C(a+90)[1])]]);c.part(m,RED if not j else (RED[0],RED[0],RED[1],RED[2]),1)
    # ---- body: narrow at the waist, a barrel at the chest, pale fur down the front
    back=[(hip[0]+bk[0]*6.4,hip[1]+bk[1]*6.4-1),(hip[0]+up[0]*8+bk[0]*6.6,hip[1]+up[1]*8+bk[1]*6.6),(ch[0]+bk[0]*9.6,ch[1]+bk[1]*9.6),(nk[0]+bk[0]*7.4,nk[1]+bk[1]*7.4)]
    front=[(nk[0]-bk[0]*4+up[0]*2,nk[1]-bk[1]*4+up[1]*2),(ch[0]-bk[0]*8.4,ch[1]-bk[1]*8.4),(hip[0]+up[0]*8-bk[0]*5.6,hip[1]+up[1]*8-bk[1]*5.6),(hip[0]-bk[0]*5.6,hip[1]-bk[1]*5.6-1)]
    hair=tufts([(back[1],-8),(back[2],-16),(back[2],14),(back[3],-4)],t+118,8+wild*2.4,2.9);m=A([back+front]+limb([hip],[6.4])+hair);c.part(m,F,2)
    be=A([[front[0],(front[1][0]+.4*bk[0],front[1][1]+.4*bk[1]),front[2],(front[2][0]+3.4*bk[0]-up[0]*3,front[2][1]+3.4*bk[1]-up[1]*3),(ch[0]-bk[0]*2,ch[1]-bk[1]*2-3),(nk[0],nk[1])]])&m;c.put(be,P[1]);c.put(be&~moved(be,1,2),P[2]);c.put(be&~moved(be,-1,-1),P[0])
    for u,d in((.45,3),(.75,4.2),(.98,3.4)):                                                  # locks on his flank
        x,y=hip[0]+up[0]*17*u+bk[0]*d,hip[1]+up[1]*17*u+bk[1]*d;c.put(A(tufts([((x,y),0)],t+168,5.5,1.2))&m,F[3]);c.put(A(tufts([((x-1.5*bk[0]+1,y-2.5),0)],t+168,4.5,1))&m,F[1])
    s0=(ch[0]+bk[0]*8+up[0]*2,ch[1]+bk[1]*8+up[1]*2);s1=(front[2][0]+bk[0]*.6-up[0]*1,front[2][1]+bk[1]*.6-up[1]*1);k=A(limb([s0,s1],[1.7,1.7]))&m;c.put(grow(k)&m,K);c.put(k,HIDE[2]);c.put(k&~moved(k,-1,-1),HIDE[1])
    k=A(limb([(hip[0]+up[0]*3+bk[0]*6.6,hip[1]+up[1]*3+bk[1]*6.6),(hip[0]+up[0]*3-bk[0]*6,hip[1]+up[1]*3-bk[1]*6)],[1.6,1.6]))&grow(m);c.put(grow(k)&grow(m),K);c.put(k,HIDE[2]);c.put(k&~moved(k,0,-1),HIDE[1]);b=(hip[0]+up[0]*3-bk[0]*3,hip[1]+up[1]*3-bk[1]*3);k=A(limb([b],[2.3]));c.put(grow(k),K);c.put(k,GOLD[1]);c.put(k&~moved(k,-1,-1),GOLD[0])
    leg(q['ffx'],q['ffy'],F,True)
    # ---- mane, head
    a=q['head'];ca,sa=C(a);at=lambda L:[[(hd[0]+x*ca-y*sa,hd[1]+x*sa+y*ca) for x,y in p] for p in L]
    base=math.degrees(math.atan2(hd[1]-nk[1],hd[0]-nk[0]));ne=limb([nk,hd],[8.2,7.4]);mane=tufts([((nk[0]-3,nk[1]+5),0),((hd[0]-5,hd[1]+4),8),((nk[0]-5,nk[1]),6),((hd[0]-7,hd[1]-1),-4)],base+146,11+wild*2.6,3.6);m=A(ne+mane);c.part(m,F,2)
    for i,(x,y) in enumerate(((nk[0]-2,nk[1]+4),(nk[0]+1,nk[1]-1),(hd[0]-6,hd[1]+1))): c.put(A(tufts([((x,y),0)],base+150,7,1.3))&m,(F[3],F[1],F[4])[i])
    e=q['ear'];ear=lambda x,l:[(x-3.4,5.5),(x-1.5-e*7,5.5+l-e*4),(x+1.2-e*5,5+l*.62-e*2),(x+3.6,6)]
    m=A(at([ear(-3.6,12)]));c.part(m,N,1)
    j=q['jaw'];ja=-26*j;cj,sj=C(ja);jx=lambda L:[(4+(x-4)*cj-(y+3)*sj,-3+(x-4)*sj+(y+3)*cj) for x,y in L]
    if j>.08: c.put(grow(A(at([[(4,-1),(17,-2)]+jx([(15.5,-4.2),(5,-6)])]))),K);c.put(A(at([[(5,-2),(16,-2.6)]+jx([(14.5,-4),(5,-5)])])),'5c1420');c.put(A(at([jx([(6,-3.6),(12,-3.6),(11,-5),(6,-5.4)])])),'c0404c')
    m=A(at([jx([(2,-3),(14.6,-3.6),(15.4,-5.2),(13,-6.6),(6,-8),(1,-7)])]));c.part(m,P[:3]+(P[2],),1)
    if j>.2:
        for x in(13,10): m=A(at([jx([(x-1,-4),(x,-1),(x+1.1,-4)])]));c.put(m,'ffffff')
    skull=[[(-8.6,-3),(-8.4,3),(-5,7.4),(1,8.6),(6,7),(9,4.2),(14,3),(18.6,1.6),(19.4,-.4),(18.4,-2.8),(10,-3.6),(4,-6),(-4,-7)]];m=A(at(skull));c.part(m,F,2)
    if j>.2:
        for x in(16.6,12.6): k=A(at([[(x-1.1,-2.4),(x,-5.6),(x+1.1,-2.4)]]));c.put(k,'ffffff')
    mz=A(at([[(6.6,1.2),(12,1),(17.4,.4),(18.4,-2.8),(10,-3.6),(4,-6),(1,-3)]]))&m;c.put(mz,P[2]);c.put(mz&~moved(mz,0,-1),P[1]);k=A(at([[(17,2),(19.8,1.4),(20,-.8),(17.6,-1)]]));c.put(grow(k)&(c.o[...,3]==0),K);c.put(k,'442a33');c.put(k&~moved(k,1,1),'7a5560')
    ch_=[[(1,1.5),(5.6,-.5),(3,-3.4),(4.6,-7.4),(-.4,-6.2),(-2,-11.4-wild),(-5,-6.6),(-9.6-wild,-9.8),(-8.6,-4),(-13-wild,-3.6),(-8,1.6),(-4,3.6)]];m=A(at(ch_));l=grow(m)&~m;c.put(l&moved(l|m,0,-1),F[0]);c.put(m,P[1]);c.put(m&~moved(m,1,2),P[2]);c.put(m&~moved(m,-1,-1),P[0]);c.o[grow(m)&~m&(c.o[...,3]==0)]=K
    c.put(A(at([[(-4,5.6),(1,7),(5,5.6),(2,4.8)]])),F[4]);c.put(A(at([[(9,3.6),(14,2.4),(14,1.6),(9,2.2)]])),F[4])
    x,y=at([[(7.2,2.6)]])[0][0];X,Y=int(CX+x*sx),int(round(GY-y));lit=q['eye']>.5 or coat=='moon'                                        # the eye is set by hand: two pixels and a brow
    for i,j_ in((-2,-2),(-1,-2),(0,-1),(1,-1),(2,0),(-2,-1),(-2,0),(-1,1),(0,1),(1,1)): c.o[Y+j_,X+i]=K
    for i in(-1,0,1): c.o[Y,X+i]=hx(T['eye'][1 if lit else 0])
    c.o[Y-1,X-1]=hx(T['eye'][0]);c.o[Y,X]=hx(T['eye'][2 if lit else 1])
    m=A(at([ear(2.6,13)]));c.part(m,F,1);c.put(A(at([[(1.4,6.5),(1.5-e*6,14.5-e*4),(3.6-e*2,7)]]))&m,P[0])
    # ---- the cloth round his neck
    p=(nk[0]-bk[0]*-6.4-up[0]*0,nk[1]+bk[1]*6.4);r=(nk[0]-bk[0]*6.6+up[0]*.5,nk[1]-bk[1]*6.6-2);mid=((p[0]+r[0])/2-up[0]*2.4,(p[1]+r[1])/2-up[1]*2.4);m=A(limb([p,mid,r],[2.6,3.2,2.8]));c.part(m,RED,1);c.put(A(limb([p,mid,r],[.5,.5,.5]))&m,RED[1])
    # ---- the sweep, the blade, the arm that holds it
    sf=(ch[0]-1.5,ch[1]+.5);el,hand=bend(sf,(q['hfx'],q['hfy']),12,12.5,-1);a=q['sa']
    if sweep and abs(sweep[-1][2]-sweep[0][2])>36: smear(c,sweep,sx)
    if q['blade']>.5: cleaver(c,A,hand,a)
    arm(sf,q['hfx'],q['hfy'],F,True);k=A(limb([(sf[0]-.5,sf[1]+.5),(sf[0]*.6+el[0]*.4,sf[1]*.6+el[1]*.4)],[5.8,4.2])+tufts([((sf[0]-3,sf[1]+3),0),((sf[0]-3,sf[1]-1),10),((sf[0]-1,sf[1]-4),24)],t+125,8+wild,2.4));c.part(k,F,2);[c.put(A(tufts([((sf[0]+x,sf[1]+y),0)],t+138,6.5,1.2))&k,F[i]) for x,y,i in((2,3.5,4),(3,-.5,3),(0,-3.5,1))];paw(hand,el,F,q['blade']>.5)
    c.o[GY+2:]=0;return Image.fromarray(c.o)                                                       # what goes into the ground is not seen
BL=36
def cleaver(c,A,h,a):
    """a wolf's blade: narrow at the grip, broad and bent near the end, nicked by a hundred fights"""
    ca,sa=C(a);at=lambda L:[(h[0]+x*ca-y*sa,h[1]+x*sa+y*ca) for x,y in L]
    grip=A([at([(-6,-1.3),(5,-1.3),(5,1.3),(-6,1.3)])]);whole=A([at([(5,-2.2),(14,-3.4),(24,-5),(31,-4.4),(BL+1,2.4),(29,3.6),(18,2.6),(5,2.2)])]);guard=A([at([(3.6,-4),(6,-4),(6,3.6),(3.6,3.6)])])
    c.o[grow(grip|whole|guard)]=K;c.put(grip,HIDE[2]);c.put(whole,STEEL[2]);c.put(A([at([(5,-2.2),(14,-3.4),(24,-5),(31,-4.4),(BL+1,2.4),(30,-1.6),(23,-2.8),(14,-1.4),(5,-.6)])])&whole,STEEL[3]);c.put(A([at([(5,2.2),(5,.9),(18,1.2),(29,2),(BL,2.4),(29,3.6),(18,2.6)])])&whole,STEEL[1]);c.put(guard,GOLD[1]);c.put(guard&~moved(guard,-1,-1),GOLD[0])
    for x in(13,22): k=A([at([(x,3.4),(x+1.2,1.4),(x+2.4,3.6)])]);c.put(k,K)
    k=A(limb([at([(-6.5,0)])[0]],[1.7]));c.o[grow(k)&~k]=K;c.put(k,GOLD[0])
def smear(c,S,sx):
    """the pack paints a swing as one pale sweep. S: where the hand was and where the blade pointed, from the last picture to this one"""
    tip=[(x+(BL+1)*C(a)[0],y+(BL+1)*C(a)[1]) for x,y,a in S];n=len(S)-1
    def band(k): return [[(x*sx,y) for x,y in tip+[(S[i][0]+(BL+1-(BL-4)*k*(i/n)**.7)*C(S[i][2])[0],S[i][1]+(BL+1-(BL-4)*k*(i/n)**.7)*C(S[i][2])[1]) for i in range(n,-1,-1)]]]
    m=area(*band(.78));c.put(m,STEEL[2]);c.put(area(*band(.46))&m,STEEL[3])
# ---------------------------------------------------------------- how he moves
EASE=dict(io=lambda u:u*u*(3-2*u),out=lambda u:1-(1-u)**2,in_=lambda u:u*u,lin=lambda u:u)
def clip(start,keys,w=(0,0)):
    """keys: (pictures to get there, the pose, how it gets there, 'cut' if the blade leaves a sweep). w: how far the cloth and the tail wave on the way. Gives [(pose, sweep)]"""
    F=[];a=start;n=sum(k[0] for k in keys);i=0
    for m,b,*o in keys:
        e=EASE[o[0] if o else 'io'];at=lambda u:mix(a,b,e(u))
        for j in range(1,m+1):
            i+=1;q=at(j/m);q['wave']=w[0]+(w[1]-w[0])*i/n;s=None
            if len(o)>1:
                s=[]
                for v in range(13):
                    z=at((j-1+v/12)/m);t=z['tors'];sf=(z['hx']+18*C(t)[0]-1.5,z['hy']+18*C(t)[1]+.5);h=bend(sf,(z['hfx'],z['hfy']),12,12.5,-1)[1];s.append((h[0],h[1],z['sa']))
            F.append((q,s))
        a=b
    return F
T2=2*math.pi
def clips():
    B=BASE;P=pose;O={}
    def loop(n,f): return [(P(**{**f(i/n*T2),'wave':i/n*T2}),None) for i in range(n)]
    s=math.sin
    O['idle']=loop(12,lambda a:dict(hy=25+s(a)*.9,tors=60-s(a)*1.8,head=-6+s(a-.8)*2,hfy=22+s(a-.5)*1.3,hby=30+s(a-.3)*1.4,sa=12+s(a-.9)*2.5,tail=196+s(a)*4))
    def step(u,x0):
        """one foot: on the ground it goes back as fast as he goes on, then it is lifted forward"""
        u%=1;return (x0+15-30*u/.55,0) if u<.55 else (x0-15+30*EASE['io']((u-.55)/.45),7.5*s((u-.55)/.45*math.pi))
    def walk(a):
        u=a/T2;f=step(u,3);b=step(u+.5,-10);return dict(ffx=f[0],ffy=f[1],fbx=b[0],fby=b[1],hy=23.5+s(a*2+.6)*1.1,tors=52+s(a*2)*1.5,neck=20,head=-3+s(a*2-.8)*1.6,hfx=19+s(a)*2.5,hfy=20,hbx=14-s(a)*4,hby=27,sa=8+s(a)*4,flow=180,tail=190)
    O['walk']=loop(12,walk)
    O['turn']=[(P(sx=.72,hy=24,tors=66),None),(P(sx=.3,hy=23,tors=74,head=-2),None)]
    # three strokes: over the shoulder and down, back up, and the heavy one that sticks
    back=P(hx=-13,hy=20,tors=62,head=-2,neck=22,hfx=-13,hfy=43,sa=148,hbx=18,hby=26,ffx=8,fbx=-22,flow=178,ear=.5,eye=1);low=P(hx=0,hy=17,tors=34,neck=14,head=-6,hfx=33,hfy=15,sa=-16,hbx=-6,hby=20,ffx=18,fbx=-20,flow=172,tail=176,jaw=.6,ear=.8,eye=1)
    O['cut1']=clip(B,[(7,back),(3,P(back,hx=-14,hy=19,hfx=-15,sa=153)),(3,low,'out','cut'),(3,P(low,hx=1,hfx=31,hfy=14,sa=-20))],(0,4))
    O['back1']=clip(P(low,hx=1,hfx=31,hfy=14,sa=-20),[(6,B)],(4,T2))
    coil=P(low,hx=-1,hy=15,tors=30,hfx=16,hfy=14,sa=-24,hbx=4,hby=22,jaw=.2);high=P(hx=4,hy=27,tors=70,neck=40,head=8,hfx=6,hfy=58,sa=128,hbx=22,hby=24,ffx=18,fbx=-14,flow=206,tail=214,jaw=.6,ear=.6,eye=1)
    O['cut2']=clip(P(low,hx=1,hfx=31,hfy=14,sa=-20),[(5,coil),(3,high,'out','cut'),(2,P(high,hy=28,hfx=3))],(4,6.4))
    top=P(hx=-2,hy=30,tors=84,neck=56,head=6,hfx=-2,hfy=66,sa=118,hbx=2,hby=60,ffx=12,fbx=-14,flow=214,tail=222,jaw=1,ear=1,eye=1);stuck=P(hx=6,hy=14,tors=22,neck=8,head=-10,hfx=36,hfy=13,sa=-17,hbx=32,hby=15,ffx=24,fbx=-18,flow=160,tail=170,jaw=.5,ear=1,eye=1)
    O['chop']=clip(P(high,hy=28,hfx=3),[(8,top),(3,P(top,hx=-4,hy=29,sa=124)),(3,stuck,'out','cut'),(3,P(stuck,hy=13,tors=20,head=-14))],(6.4,11))
    O['stuck']=[(P(stuck,hy=13+s(a:=i/8*T2)*.9,tors=20+s(a)*2.4,head=-14+s(a-.7)*4,jaw=.45+.25*s(a),eye=0,hbx=32,wave=11+a),None) for i in range(8)]
    O['pull']=clip(P(stuck,hy=13,tors=20,head=-14,jaw=.45,eye=0),[(3,P(stuck,hx=-1,hy=18,tors=40,hfx=33,hfy=15,sa=-12,hbx=30,hby=17,jaw=.3)),(5,B,'out')],(11,2*T2))
    # the leap: gathered on all fours, over in an arc, and the blade comes down with him
    crouch=P(hx=-10,hy=13,tors=24,neck=26,head=0,hfx=-16,hfy=30,sa=152,hbx=20,hby=5,ffx=9,fbx=-24,flow=176,tail=214,ear=1,jaw=.4,eye=1,claw=1)
    O['crouch']=clip(B,[(8,crouch),(2,P(crouch,hy=12,hx=-12))],(0,2.6))
    fly=P(hx=-6,hy=30,tors=46,neck=26,head=-8,hfx=-10,hfy=56,sa=142,hbx=24,hby=46,ffx=-16,ffy=10,fbx=-30,fby=14,flow=206,tail=206,jaw=1,ear=1,eye=1,claw=1);fall=P(fly,tors=32,hfx=2,hfy=58,sa=112,ffx=14,ffy=8,fbx=-14,fby=12,flow=128,tail=150,head=-16)
    O['leap']=clip(P(crouch,hy=12,hx=-12),[(2,P(fly,hy=26,ffx=-12,ffy=0,fbx=-28,fby=2,flow=215),'out'),(4,fly),(4,fall)],(2.6,5))
    down=P(stuck,hy=12,tors=18)
    O['land']=clip(fall,[(2,down,'out','cut'),(3,P(down,hy=11,tors=15,head=-16)),(4,P(stuck,hy=16,tors=34,hfx=30,hfy=17,sa=-8,hbx=24,hby=22,jaw=.2)),(4,B,'out')],(5,T2))
    # straight through: blade behind him, gone, and the stroke is already made
    draw_=P(hx=-10,hy=15,tors=30,neck=16,head=-4,hfx=-17,hfy=20,sa=188,hbx=20,hby=20,ffx=12,fbx=-26,flow=184,tail=178,ear=1,eye=1)
    O['draw']=clip(B,[(7,draw_),(3,P(draw_,hx=-13,hy=14,sa=194))],(0,3))
    run=P(hx=-4,hy=17,tors=10,neck=8,head=2,hfx=-14,hfy=24,sa=172,hbx=26,hby=16,ffx=24,ffy=3,fbx=-32,fby=5,flow=180,tail=178,ear=1,eye=1,jaw=.6,claw=1)
    O['rush']=[(P(run,hy=17+k,wave=3+i*1.4,ffx=24-i*3,fbx=-32+i*3,ffy=3+k,sa=172-i*3),None) for i,k in enumerate((0,1,0))]
    past=P(hx=-2,hy=14,tors=28,neck=18,head=-6,hfx=32,hfy=26,sa=14,hbx=-14,hby=24,ffx=22,fbx=-22,flow=176,tail=172,ear=.8,eye=1)
    O['past']=clip(P(run,sa=168),[(3,past,'out','cut'),(5,P(past,hx=-7,hy=15,hfx=30,hfy=22,sa=2,ffx=16,flow=160)),(5,B,'io')],(3+2.8,2*T2))
    # moonlight on the blade, thrown off along the ground
    sink=P(hx=-10,hy=16,tors=36,neck=18,head=-2,hfx=-13,hfy=19,sa=203,hbx=22,hby=26,ffx=10,fbx=-24,flow=190,tail=184,ear=.8,eye=1)
    O['moon']=clip(B,[(7,sink),(4,P(sink,hx=-12,hy=15,sa=206)),(3,P(high,hx=2,hfx=16,hfy=54,sa=420,flow=196),'out','cut'),(2,P(high,hx=2,hfx=12,hfy=55,sa=430)),(4,P(hfx=20,hfy=22,sa=372))],(0,T2))
    # the song
    sing=P(hx=-7,hy=27,tors=80,neck=70,head=60,hfx=21,hfy=23,sa=-24,hbx=-6,hby=19,ffx=7,fbx=-17,flow=214,tail=216,jaw=1,ear=1,eye=1,claw=1)
    O['howl']=clip(B,[(4,P(hy=20,tors=42,head=-26,neck=10,hfx=18,hfy=16,sa=-10,hbx=20,hby=18,ear=.6)),(5,sing,'out')],(0,4))
    O['sing']=[(P(sing,tors=80+s(a:=i/6*T2)*1.2,head=60+s(a)*3,hby=19,jaw=.92+.08*s(a),wave=4+a),None) for i in range(6)]
    O['calm']=clip(sing,[(6,B)],(4,T2))
    # out of breath, leaning on the blade
    lean=P(hx=-8,hy=19,tors=36,neck=6,head=-22,hfx=31,hfy=27,sa=-84,hbx=12,hby=16,ffx=10,fbx=-19,flow=236,tail=236,jaw=.7,ear=1)
    O['tire']=clip(P(past,hx=-7,hy=15,hfx=30,hfy=22,sa=2,ffx=16,flow=160),[(6,lean)],(8.6,2*T2))
    O['pant']=[(P(lean,hy=19+s(a:=i/8*T2)*1.1,tors=36+s(a)*3.4,head=-22+s(a-.6)*5,jaw=.6+.35*s(a),wave=a),None) for i in range(8)]
    O['rise']=clip(P(lean,jaw=.6),[(6,B)],(0,T2))
    # knocked off his feet for a while
    reel=P(hx=-13,hy=20,tors=98,neck=84,head=34,hfx=-6,hfy=44,sa=60,hbx=14,hby=48,ffx=9,ffy=3,fbx=-16,flow=20,tail=150,jaw=1,ear=1);knee=P(hx=-9,hy=13,tors=44,neck=4,head=-32,hfx=29,hfy=23,sa=-78,hbx=12,hby=4,ffx=11,fbx=-25,flow=238,tail=226,jaw=.5,ear=1)
    O['hurt']=clip(B,[(3,reel,'out'),(5,knee)],(0,3))
    O['daze']=[(P(knee,hy=13+s(a:=i/8*T2)*.7,tors=44+s(a)*2.6,head=-32+s(a-.6)*5,jaw=.5+.2*s(a),wave=3+a),None) for i in range(8)]
    O['stand']=clip(knee,[(6,B)],(3,T2))
    gone=P(hx=-12,hy=7,tors=6,neck=-14,head=-12,hfx=22,hfy=4,sa=2,hbx=16,hby=3,ffx=10,fbx=-30,flow=176,tail=184,jaw=.3,ear=1)
    O['death']=clip(B,[(3,reel,'out'),(5,P(knee,hbx=16,hby=6)),(2,P(knee,hbx=16,hby=6,head=-36)),(4,gone,'in_'),(2,P(gone,hy=6.4,tors=4))],(0,5))
    return O
# ---------------------------------------------------------------- the pack that comes when he sings: only their shape, in moonlight
def shade(i,n=8):
    """a running wolf of cold light, 72x40, his feet on y=36, picture i of a gallop"""
    global W_,H_,CX,GY
    keep=(W_,H_,CX,GY);W_,H_,CX,GY=72,40,38,35;a=i/n*T2;s=math.sin
    st=s(a);hy=13+s(a+1)*2;ch=(9+st*1.5,hy+1.5+s(a+2.2));hp=(-9-st*1.5,hy)
    D=limb([hp,(0,hy+1.6-st),ch],[4.4,4.2,5.4]);hd=(ch[0]+8,ch[1]+5+s(a+.6))
    D+=limb([ch,hd],[4.6,3.4])+[[(hd[0]-2,hd[1]+3.2),(hd[0]+4,hd[1]+2.4),(hd[0]+10,hd[1]-.4),(hd[0]+9.4,hd[1]-2.2),(hd[0]+1,hd[1]-3.4)],[(hd[0]-2.6,hd[1]+2),(hd[0]-5,hd[1]+8.4),(hd[0]+1.4,hd[1]+3)],[(hd[0]+3,hd[1]-2.6),(hd[0]+8.6,hd[1]-3.4-st),(hd[0]+7.6,hd[1]-5-st),(hd[0]+1,hd[1]-3.8)]]
    def leg(o,ph,back):
        u=s(a+ph);x=o[0]+u*9.5+(2 if back else 3);y=max(0,3.6*math.cos(a+ph))+.6;k,e=bend((o[0],o[1]-1),(x,y),7,7,1 if back else -1);return limb([(o[0],o[1]-1),k,e],[3.2,2,1.3])+limb([e,(e[0]+2.4,e[1])],[1.3,1])
    far=leg((hp[0]+2,hp[1]),.7,True)+leg((ch[0]+1,ch[1]-2),3.5,False);D+=leg(hp,0,True)+leg((ch[0]-1,ch[1]-2),2.8,False)
    D+=limb([(hp[0]-3,hp[1]+1),(hp[0]-10,hp[1]+3+st),(hp[0]-17,hp[1]+2-st*2)],[2.2,3,.8])+tufts([((-2,hy+4),0),((ch[0]-3,ch[1]+4),0),((-9,hy+3),0)],166,7,1.8)
    c=Canvas();f=area(*far);c.o[grow(f)&~f]=hx('16265c');c.put(f,'2c4c98');m=area(*D);c.part(m,('16265c','3c68b8','7cb4ec','e4f6ff'),2,ink='16265c');c.o[grow(m)&~m]=hx('16265c');c.put(m&~moved(m,-3,-3)&~moved(m,0,2),'3c68b8')
    X,Y=round(CX+hd[0]+3),round(GY+1-hd[1]);c.o[Y,X-1:X+2]=hx('ff3030');c.o[Y-1,X-1]=hx('16265c');c.o[Y,X+1]=hx('ffd0a0')
    # what the wind takes off him
    q=np.random.default_rng(i)
    for _ in range(9): x=int(q.integers(0,22));y=int(q.integers(12,33));l=int(q.integers(3,8));k=np.zeros((H_,W_),bool);k[y,x:x+l]=True;c.o[k&(c.o[...,3]==0)]=hx(('7cb4ec','3c68b8')[int(q.integers(0,2))])
    W_,H_,CX,GY=keep;return Image.fromarray(c.o)
def wave(i):
    """moonlight off the blade: a sickle that stands on the ground and runs, 44x34, foot on y=31, picture i of 6"""
    Y,X=np.mgrid[0:34,0:44].astype(float);o=np.zeros((34,44,4),np.uint8);w=math.sin(i/6*T2);R=15+w*.6
    d=np.hypot((X-20)*.92,Y-17);e=np.hypot(X-(10-w*.6),(Y-17)*.94);m=(d<=R)&(e>R-.5)&(Y<31);i2=(d<=R-1.8)&(e>R+1.4)&(Y<30);i3=(d<=R-3)&(e>R+3.6)&(Y<29)
    o[grow(m)&~m]=hx('16265c');o[m]=hx('4c84d4');o[i2]=hx('a8dcff');o[i3]=hx('ffffff')
    q=np.random.default_rng(40+i)
    for _ in range(8): y=int(q.integers(5,29));x=int(q.integers(1,16));l=int(q.integers(3,8));k=np.zeros_like(m);k[y,x:x+l]=True;o[k&(o[...,3]==0)]=hx(('4c84d4','a8dcff')[int(q.integers(0,2))])
    for _ in range(5): x=int(q.integers(18,38));h=int(q.integers(2,6));k=np.zeros_like(m);k[31-h:31,x:x+2]=True;o[k&(o[...,3]==0)]=hx('a8dcff')
    return Image.fromarray(o)
def glint(i):
    """where he went through: a cut in the air that opens and closes, 72x24, picture i of 5"""
    Y,X=np.mgrid[0:24,0:72].astype(float);o=np.zeros((24,72,4),np.uint8);h=(2.4,5.2,4,2.2,1)[i];l=(24,35,35,32,26)[i];u=np.clip(1-np.abs(X-36)/l,0,1);y=12-(X-36)*.05;m=np.abs(Y-y)<h*u**.8
    o[grow(m)&~m]=hx('16265c');o[m]=hx('7cb4ec');o[np.abs(Y-y)<h*.55*u]=hx('ffffff');return Image.fromarray(o)
def moon():
    """the full moon close to, 132x132: he sings in front of it"""
    n=132;Y,X=np.mgrid[0:n,0:n].astype(float);d=np.hypot(X-65.5,Y-65.5);o=np.zeros((n,n,4),np.uint8)
    for r,c in((65,'3c5890'),(61,'7c9cd0'),(57,'e4ecf8')): o[d<=r]=hx(c)
    o[(d<=57)&(np.hypot(X-58,Y-58)>58)]=hx('b8cce8')
    for x,y,r in((46,40,9),(84,50,13),(60,84,11),(38,70,5),(92,86,7),(70,30,5),(28,52,4)): k=(np.hypot(X-x,Y-y)<=r)&(d<=56);o[k]=hx('b8cce8');o[k&(np.hypot(X-x-1.6,Y-y-1.6)<=r-1)]=hx('ccdcf0')
    return Image.fromarray(o)
def everything():
    O={};Q=clips()
    for coat,k in(('slate','wking_'),('moon','wking2_')):
        for n,F in Q.items(): O[k+n]=strip([draw(q,coat,s) for q,s in F])
    O.update(fx_pack=strip([shade(i) for i in range(8)]),fx_moonwave=strip([wave(i) for i in range(6)]),fx_glint=strip([glint(i) for i in range(5)]),fx_fullmoon=moon());return O
if __name__=="__main__":
    import sys
    Q=clips();S=sys.argv[1];print({k:len(v) for k,v in Q.items()},sum(map(len,Q.values())))
    names=sys.argv[2].split(',') if len(sys.argv)>2 else list(Q);rows=[]
    for n in names: F=Q[n];r=Image.new("RGBA",(len(F)*150,120),(70,88,120,255));[r.alpha_composite(draw(q,'slate',s).crop((25,0,175,120)),(i*150,0)) for i,(q,s) in enumerate(F)];rows.append(r)
    o=Image.new("RGBA",(max(r.width for r in rows),len(rows)*122),(40,50,70,255));[o.paste(r,(0,i*122)) for i,r in enumerate(rows)];o.save(S)
