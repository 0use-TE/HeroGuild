"""The slime king, drawn the way the pack draws its slime: no face, a lopsided heap that drags a tail, a bright core in the top, four greens and a black line.
What makes him a king is what he has swallowed: a crown, a knight's skull, blades. 128x96 frames, ground at y=88, centre x=64, facing right."""
import math
import numpy as np
from PIL import Image,ImageDraw
from sprites import load,strip,hx
G=dict(k='000000',d='2f5854',m='3b7d4f',l='63ab3f',b='a0c537');W_,H_,B_=128,96,88
CROWN=["..k......k......k..",".kYk....kYk....kYk.",".kYYk..kYYYk..kYyk.",".kYYYkkYYYYYkkYYyk.",".kYYYYYYYYYYYYYyyk.",".kYYrrYYYbbYYYrryk.",".kyYrrYYYbbYYyrryk.",".kyyyyyyyyyyyyyyok.","..kkkkkkkkkkkkkkk.."]
CP=dict(k='000000',Y='e6bf5c',y='ac7628',o='7f4c18',r='a93d38',b='5a70b4')
def grow(m): o=m.copy();o[1:]|=m[:-1];o[:-1]|=m[1:];o[:,1:]|=m[:,:-1];o[:,:-1]|=m[:,1:];return o
def poly(p): im=Image.new("1",(W_,H_));ImageDraw.Draw(im).polygon([(round(a),round(b)) for a,b in p],fill=1);return np.array(im)
def tube(P,w0,w1):
    Y,X=np.mgrid[0:H_,0:W_];m=np.zeros((H_,W_),bool);n=len(P)-1
    for i in range(n*12+1):
        t=i/(n*12);k=min(n-1,int(t*n));u=t*n-k;x=P[k][0]+(P[k+1][0]-P[k][0])*u;y=P[k][1]+(P[k+1][1]-P[k][1])*u;r=w0+(w1-w0)*t;m|=(X-x)**2+(Y-y)**2<=r*r
    return m
def blade(o,x,y,a,L=34):
    """the old greatsword; (x,y) is the grip, a the way it points"""
    c,s=math.cos(a),math.sin(a);at=lambda u,v:(x+c*u-s*v,y+s*u+c*v)
    whole=poly([at(3,-3),at(L-6,-3),at(L,0),at(L-6,3),at(3,3)]);guard=poly([at(1,-7),at(4,-7),at(4,7),at(1,7)]);grip=poly([at(-9,-1),at(2,-1),at(2,1.4),at(-9,1.4)])
    o[grow(whole|guard|grip)]=hx(G['k']);o[grip]=hx('694133');o[whole]=hx('8bc2bf');o[poly([at(4,.6),at(L-6,.6),at(L-6,3),at(4,3)])&whole]=hx('568289');o[poly([at(4,-3),at(L-8,-3),at(L-8,-2),at(4,-2)])&whole]=hx('c5d0d5');o[guard]=hx('865847')
    for u,v in((12,-3),(13,-3),(22,3),(23,3),(24,2)):                                          # nicks in the edge
        X,Y=at(u,v);X,Y=round(X),round(Y)
        if 0<=X<W_ and 0<=Y<H_ and u<L-7: o[Y,X]=hx(G['k'])
def king(W,H,lean=0,tail=16,core=(0,.66,.62,.27),crown=0,tilt=0,arm=None,sword=None,open_=0,seed=0,skull=None,melt=False,smear=0):
    """W half width, H height, lean: how far the top hangs forward, core: (x, height, half width, half height) as parts of the body"""
    Y,X=np.mgrid[0:H_,0:W_].astype(float);t=(B_-Y)/H;f=np.sqrt(np.clip(1-np.clip(t,0,1)**2.5,0,1))*np.where(t<.2,1+.1*(1-t/.2),1);cx=64+lean*np.clip(t,0,1)**1.4
    wob=np.sin(Y*.55+seed*1.7)*.8+np.sin(Y*.23+seed)*1.1;R=W*f+wob;L=W*f+tail*np.clip(1-t/.34,0,1)**1.7-wob*.6
    m=(t>=0)&(t<=1)&(X-cx<=R)&(cx-X<=L);m[B_]=m[B_-1]&(np.arange(W_)%23>4)
    if open_: m&=~(((X-64-lean)/(W*.42))**2+((Y-(B_-H))/open_)**2<1)
    o=np.zeros((H_,W_,4),np.uint8);A=None
    if arm: A=tube(arm,6,3.4)
    if sword and arm is not None: blade(o,*sword)
    M=m|A if A is not None else m;o[grow(M)]=hx(G['k']);o[M]=hx(G['d']);full=M
    inner=lambda n:_shrink(full,n)
    top=t>.3
    o[full&~inner(3)&(X>cx+W*.2)]=hx(G['m']);o[full&~inner(2)&top]=hx(G['l']);o[full&~inner(4)&top&(X<cx-W*.1)]=hx(G['l'])
    # the foot: a lighter band, uneven, with clots of light in it
    foot=full&(t<.17+.035*np.sin(X*.31+seed)+.03*np.sin(X*.83));o[foot]=hx(G['m']);q=np.random.default_rng(3);
    for _ in range(9):
        x=int(q.integers(64-W-tail+4,64+W-6));y=B_-1-int(q.integers(0,max(2,int(H*.13))));w=int(q.integers(2,6));k=np.zeros_like(foot);k[max(0,y):y+1,x:x+w]=True;k[max(0,y-1):y,x+1:x+w-1]=True;o[k&foot]=hx(G['l'] if q.random()<.75 else G['b'])
    # light hanging down from the core in thick strings
    kx,kh,kw,kv=core;Cx=64+lean*kh**1.4+kx*W;Cy=B_-kh*H;D=((X-Cx)/(kw*W))**2+((Y-Cy)/(kv*H))**2+.1*np.sin(X*.5+seed)+.07*np.sin(Y*.7+X*.2)
    for i,dx in enumerate((-.42,-.1,.2,.46)):
        l=(.5,.34,.44,.26)[i]*H*.75;x=Cx+dx*W;o[full&~foot&(abs(X-x-np.sin(Y*.3)*1.2)<2.6*np.clip(1-(Y-Cy)/l*.8,0,1)+.3)&(Y>Cy)&(Y<Cy+l)]=hx(G['m'])
    o[inner(1)&(D<1.42)]=hx(G['l']);o[inner(2)&(D<1)]=hx(G['b']);o[inner(3)&(D<1)&(Y>Cy+kv*H*.42)&(((X*.5+Y)%9)<2.2)]=hx(G['l'])
    if A is not None:
        root=((X-arm[0][0])**2+(Y-arm[0][1])**2)<70;o[grow(A)&~A&~root]=hx(G['k']);o[A]=hx(G['l']);o[_shrink(A,2)]=hx(G['b']);o[A&np.roll(~A,-2,1)&~root]=hx(G['m'])
    if smear:                                                                                  # the pack paints a swing as one pale sweep
        r=np.hypot((X-70)/54,(Y-78)/60);a=np.arctan2(78-Y,X-70);w=np.clip((1.45-a)/1.4,0,1);k=(a>-.06)&(a<1.45)&(r<=1)&(r>1-.3*w*smear);o[k]=hx('c5d0d5');o[k&(r>1-.17*w*smear)]=hx('ffffff')
    im=Image.fromarray(o)
    def sunk(p,x,y,k=.42):
        """a swallowed thing, seen through green"""
        a=np.array(p).astype(float);v=a[...,3]>0;c=np.array(hx(G['l'])[:3],float);a[v,:3]=a[v,:3]*(1-k)+c*k*.8;P=Image.fromarray(a.astype(np.uint8));x,y=round(x),round(y);box=Image.new("RGBA",(W_,H_));box.alpha_composite(P,(max(0,x),max(0,y)));z=np.array(box);z[~_shrink(m,2)]=0;im.alpha_composite(Image.fromarray(z))
    if not melt:
        sunk(SKULL,Cx-7+(skull or 0),Cy-3)
        sunk(HELM,64-W*.62+lean*.2,B_-H*.30,.55);sunk(BONE,64+W*.30,B_-H*.24,.5)
    if not melt and (not sword or arm is None):                                                               # the hilt stands out of his back until he needs it
        z=np.zeros((H_,W_,4),np.uint8);hy=B_-H*.70;hx_=64-W*.62+lean*.5;blade(z,hx_,hy,math.pi*.36+tilt*.02,24);P=np.array(im);z[int(B_-H*.45):]=0;z[_shrink(m,1)]=0;P[z[...,3]>0]=z[z[...,3]>0];im=Image.fromarray(P)
    if not open_:
        c=Image.new("RGBA",(19,9))
        for j,r in enumerate(CROWN):
            for i,ch in enumerate(r):
                if ch!='.': c.putpixel((i,j),hx(CP[ch]))
        if tilt: 
            q=Image.new("RGBA",(19,15))
            for i in range(19): q.alpha_composite(c.crop((i,0,i+1,9)),(i,max(0,min(6,3+round((i-9)*tilt/9)))))
            c=q
        im.alpha_composite(c,(max(0,round(64+lean-9)),max(0,round(B_-H-crown-(8 if tilt else 5)))))
    return im
def _shrink(m,n):
    for _ in range(n): m=~grow(~m)
    return m
def everything(ROOT):
    global SKULL,HELM,BONE
    C=ROOT+"/BaseAsset/Characters(100x100 split)/";f=load(C+"Skeleton/Skeleton/Skeleton_Idle.png").crop((0,0,100,100));b=f.getbbox();SKULL=f.crop((b[0]+4,b[1],b[0]+17,b[1]+11));h=load(C+"Armored Skeleton/Armored Skeleton/Armored Skeleton_Idle.png").crop((0,0,100,100));b=h.getbbox();HELM=h.crop((b[0],b[1]+4,b[0]+14,b[1]+13))
    BONE=Image.new("RGBA",(11,5))
    for x,y in [(i,2) for i in range(2,9)]+[(1,1),(1,3),(2,1),(2,3),(8,1),(8,3),(9,1),(9,3)]: BONE.putpixel((x,y),hx('e2dcd4'))
    K=king
    idle=[K(33,40,2,17,seed=0),K(32,42,3,16,seed=.5),K(31,44,4,15,seed=1),K(31,45,4,15,seed=1.4),K(32,43,3,16,seed=1),K(33,41,2,17,seed=.5)]
    jump=[K(37,31,0,14,(0,.62,.66,.28),seed=1),K(41,25,-2,12,(0,.6,.7,.3),crown=-1,seed=2),K(25,56,5,6,(0,.7,.6,.22),crown=2,seed=1),K(28,48,2,4,(0,.62,.62,.26),crown=5,seed=2),K(27,52,-3,5,(0,.5,.6,.24),crown=8,seed=3),K(46,20,0,14,(0,.6,.72,.32),crown=-1,seed=1),K(38,31,0,16,seed=2)]
    spit=[K(38,31,-4,14,(0,.6,.66,.28),seed=1),K(40,27,-6,12,(0,.58,.68,.3),seed=2),K(27,52,6,8,(.05,.74,.62,.2),open_=8,seed=1),K(29,47,5,10,(.05,.72,.62,.22),open_=6,seed=2),K(33,41,2,16,seed=1)]
    A=math.pi
    sword=[K(35,36,-3,16,(-.1,.64,.6,.27),seed=1),
        K(33,38,-5,16,(-.15,.64,.58,.27),arm=[(72,62),(80,48),(78,34),(70,26)],sword=(70,26,-A*.62,30),seed=2),
        K(33,38,-8,16,(-.2,.64,.58,.27),arm=[(72,62),(80,46),(72,32),(58,26)],sword=(57,26,-A*.86,32),seed=2.4),
        K(34,35,7,18,(.15,.62,.6,.28),arm=[(78,66),(92,58),(98,70),(100,79)],sword=(100,80,A*.10,27),crown=2,tilt=2,seed=1,smear=1),
        K(35,34,8,18,(.15,.62,.6,.28),arm=[(78,66),(90,60),(97,70),(100,80)],sword=(100,81,A*.10,27),tilt=2,seed=2),
        K(34,38,4,17,(.1,.64,.6,.27),arm=[(76,64),(88,56),(92,58),(94,62)],sword=(94,62,-A*.2,30),seed=1)]
    hurt=[K(35,36,-5,14,seed=1),K(37,30,-7,14,(-.1,.6,.62,.28),crown=1,tilt=-3,seed=2),K(39,26,-5,16,(-.05,.58,.66,.3),crown=0,tilt=-3,seed=1)]
    death=[K(38,28,0,16,(0,.6,.62,.28),tilt=3,seed=1),K(43,18,0,16,(0,.6,.6,.3),crown=-1,tilt=3,seed=2,melt=True),K(47,11,0,12,(0,.6,.5,.3),crown=-2,tilt=3,seed=1,melt=True),K(49,8,0,9,(0,.6,.4,.3),crown=-3,tilt=3,seed=3,melt=True)]
    return {"sking_"+k:strip(v) for k,v in dict(idle=idle,jump=jump,spit=spit,blade=sword,hurt=hurt,death=death).items()}
