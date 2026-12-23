"""The two children, drawn pixel by pixel at 640x360 (nothing here is scaled up). Frames 80x72, feet at (40,64), facing right.
Every part is its own layer with its own dark edge, so an arm in front of a coat stays readable."""
import numpy as np
from PIL import Image
FW,FH=80,72
c=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
RAMP=dict(skin=('9c5a58','d08c78','f2bfa0','ffe0c4'),brown=('3e2028','6a3a34','965a40','c4844e'),gold=('7c4430','b87838','e4ac50','fbdc8c'),green=('1e3c3c','2f6248','55944e','96c462'),blue=('20305c','34568e','5088c4','92c4ec'),
 white=('8c84a0','bcb4c4','e4dcd8','fffaf0'),red=('5c1c34','98303c','d44c44','f88c64'),leather=('30202c','573438','845040','b47c54'),wood=('4a2c30','80503c','b88050','e8bc78'),straw=('6e4a30','a87c40','dcb45c','f8e09c'))
class Layer:
    def __init__(s,w=FW): s.a=np.zeros((FH,w,4));s.Y,s.X=np.mgrid[0:FH,0:w]
    def part(s,mask,mat,tone):
        """tone 0..3 per pixel; darkens its own border where it lies over something"""
        t=np.clip(np.round(tone),0,3).astype(int) if isinstance(tone,np.ndarray) else np.full(s.X.shape,int(round(tone)));R=np.array([c(x) for x in RAMP[mat]]);e=np.zeros_like(mask)
        for d,x in((1,0),(-1,0),(1,1),(-1,1)): e|=np.roll(mask,d,x)
        e&=~mask&(s.a[...,3]>0);s.a[e,:3]=R[0]*.55+c('1c1022')*.45;s.a[mask,:3]=R[t][mask];s.a[mask,3]=255
    def limb(s,pts,w,mat,base=2):
        m=np.zeros(s.X.shape,bool);lit=m.copy()
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            n=int(max(abs(x1-x0),abs(y1-y0))*3)+1
            for i in range(n+1):
                x,y=x0+(x1-x0)*i/n,y0+(y1-y0)*i/n;k=(np.abs(s.X+.5-x)<=w/2)&(np.abs(s.Y+.5-y)<=w/2);m|=k;lit|=(np.abs(s.X+.5-x+w/2-.5)<=.5)&k
        s.part(m,mat,np.where(lit,base+1,base).astype(float)-(~lit&np.roll(~m,-1,1))*1.);return m
    def art(s,rows,x,y,key):
        """a hand-set picture: one letter per pixel"""
        m=np.zeros(s.X.shape,bool);C=np.zeros((*s.X.shape,3))
        for j,r in enumerate(rows):
            for i,ch in enumerate(r):
                if ch!='.': m[y+j,x+i]=True;C[y+j,x+i]=c(key[ch])
        e=np.zeros_like(m)
        for d,q in((1,0),(-1,0),(1,1),(-1,1)): e|=np.roll(m,d,q)
        e&=~m&(s.a[...,3]>0);s.a[e,:3]=c('2c1826');s.a[m,:3]=C[m];s.a[m,3]=255
    def done(s):
        m=s.a[...,3]>0;e=np.zeros_like(m)
        for d,q in((1,0),(-1,0),(1,1),(-1,1)): e|=np.roll(m,d,q)
        e&=~m;s.a[e]=(26,16,32,255);return Image.fromarray(s.a.astype(np.uint8))
KEY=dict(H='3e2028',h='6a3a34',l='965a40',L='c4844e',s='f2bfa0',S='d08c78',D='a8665c',t='ffe0c4',e='2a1626',i='3f7a50',w='ffffff',b='f0988a',m='8c3038',M='e8787c')
BOY=["......lL..lL.....","...hllLLLlLLl.l..","..hllLLLLLLLLll..",".hllLLllLLLLlLLl.",".hllLllhLLLllhLll","hhlllhhllLlhllhl.","Hhllhhlllhlshlhl.","HhhlhHlhsshtsshh.","HHhhSShssttsssss.",".HhsSseesstseess.",".HHSDswesstsweest"[:16]+".","..HSSsiesstssies.","...SSbbsssssssb..","....SSSssMMsss...",".....DSSSsss....."]
GK=dict(KEY,H='8a4c30',h='b87838',l='e4ac50',L='fbdc8c',i='3f6cb0',r='d44c44',R='f88c64',q='98303c')
GIRL=[".....hlLLLl......","...hlLLLLLLll....","..hlLLLLlLLLll...",".hlLLLLlhLLLLll..",".hlLLLlhslLLLLl..","hhlLLlhssshlLLl..","hhllLhsssttshll..","HhlllhSsstttsshl.","HHhlhSSssttsssh..",".HhhSseesstseess.",".HhSDsweestswees.","..HSSsiesstssies.","...SSbbssssssbb..","....SSSssMMsss...",".....DSSSsss....."]
def frame(who,run,f):
    L=Layer();n=8 if run else 6;a=f/8*2*np.pi;lift=(0,-1,-2,-1,0,-1,-2,-1)[f] if run else 0;br=0 if run or f in(0,1,5) else 1;Y=54+lift;lean=1 if run else 0;X=40
    def leg(ph,front):
        """hip, knee, heel and a shoe that points where the foot is going"""
        if run: fx=np.cos(ph)*6.2;up=max(0,-np.sin(ph))*5.5;hip=(X+(.8 if front else 1.8),Y+3);foot=(X+fx+.5,62-up);knee=((hip[0]+foot[0])/2+1.4+up*.25,(hip[1]+foot[1])/2-.2)
        else: hip=(X-1.8 if front else X+3,Y+3);foot=(hip[0],62);knee=(hip[0]+.2,59.5)
        b=2 if front else 1
        if who=='boy': L.limb([hip,knee],4,'leather',b);L.limb([knee,foot],3,'skin',b);L.limb([(foot[0],foot[1]-1.2),foot],4,'brown',b);L.limb([foot,(foot[0]+2.4,foot[1]+.6)],3,'brown',b)
        else: L.limb([hip,knee],3,'skin',b);L.limb([knee,foot],3,'white',b);L.limb([foot,(foot[0]+2.2,foot[1]+.6)],3,'red',b)
    def arm(sw,front):
        sx,sy=X+lean+(-3.6 if front else 4.2),Y-4.5+br;q=np.cos(sw);b=2 if front else 1;sl='green' if who=='boy' else 'white'
        if run: el=(sx-q*3.2-.6,sy+3);ha=(el[0]+3.2+max(0,-q)*1.2,el[1]+.6-max(0,-q)*3.6)
        else: el=(sx-.8*(1 if front else -1),sy+3);ha=(sx+(.2 if front else -.4),sy+6)
        L.limb([(sx,sy),el],4 if who=='girl' else 3.4,sl,b);L.limb([el,ha],3,'skin',b);return ha
    bob=lift+(br if not run else 0);hx,hy=X-8+lean*2,36+bob;lag=int(round(np.sin(a-1.1)*1.6)) if run else 0
    if who=='girl':                                                                        # the far braid flies behind
        t=[(hx+3,hy+9),(hx-1-lean*2,hy+13-lean*2+lag),(hx-3-lean*4,hy+18-lean*6+lag*2)];L.limb(t,4,'gold',1);L.limb([t[2],(t[2][0]-1.4,t[2][1]+(1.4 if not run else .4))],2.2,'red',1)
    else:                                                                                  # scarf tails
        t=[(X-3,Y-6),(X-7-lean*3,Y-5-lean*2+lag+(0 if run else 3)),(X-9-lean*6,Y-3-lean*3-lag+(0 if run else 5))]
        if run: L.limb(t,3,'red',2)
        else: L.limb([(X-4,Y-5),(X-5.5,Y+1+br)],3,'red',1)
    ha=arm(a+np.pi,False)
    if who=='boy':                                                                         # wooden sword in the far hand
        q=(0,-1,-1,0,1,1,1,0)[f] if run else 0;b0=(ha[0]+.5,ha[1]);tip=(ha[0]+7,ha[1]-9+q) if run else (ha[0]+8,ha[1]+1.5);L.limb([b0,tip],2.4,'wood',2);d=(b0[0]*.78+tip[0]*.22,b0[1]*.78+tip[1]*.22);L.limb([(d[0]-2,d[1]-1.6),(d[0]+2,d[1]+1.6)],1.6,'leather',3);L.limb([(ha[0]-.6,ha[1]),(ha[0]+.8,ha[1])],3,'skin',2)
    if run: leg(a+np.pi,False);leg(a,True)
    else: leg(0,False);leg(0,True)
    X0,Yy=L.X-X,L.Y
    if who=='boy':
        k=(Yy>=Y-7+br)&(Yy<=Y+4)&(np.abs(X0-lean*(1-(Yy-Y+7)/11)+.0)<=4.6+(Yy-Y+7)*.13);t=2-(X0>2)*1.-(X0>4)*.6+(X0<-2)*(Yy<Y)*1.;t=np.where((Yy>=Y+3),t-1,t);t=np.where((np.abs(X0-lean-1)<1)&(Yy<Y-1),t-1,t);L.part(k,'green',t);L.part(k&(Yy>=Y)&(Yy<=Y+1),'leather',np.where(X0<0,3,2));L.part(k&(Yy>=Y)&(Yy<=Y+1)&(np.abs(X0-1.5)<1),'gold',3)
        L.part((Yy>=Y-8+br)&(Yy<=Y-5+br)&(np.abs(X0-lean)<=5.2),'red',np.where(Yy<=Y-7+br,3,2)-(X0>3))
    else:
        sw=np.sin(a*2)*.9 if run else 0;d=(Yy-Y+7);k=(d>=br)&(Yy<=Y+5)&(np.abs(X0-lean*.6+(np.maximum(0,d-6)*.32*lean))<=np.where(d<6,4.2,4.2+(d-5)*.62));t=2-(X0>3)*1.+(X0<-3)*(d<9)*1.;t=np.where((d>6)&((X0*1.0+sw*2).astype(int)%4==0),t-1,t);L.part(k,'blue',t);L.part(k&(Yy>=Y+5),'white',2)
        ap=(d>=2)&(Yy<=Y+3)&(np.abs(X0-1.5-lean*.5)<=np.where(d<6,2.4,2.6+(d-5)*.35));L.part(ap,'white',np.where(X0>3,2,3)-((d>7)&((X0.astype(int))%3==0))*1.);L.part(k&(d>=6)&(d<7),'red',np.where(X0<0,3,2))
    ha=arm(a,True)
    if who=='girl' and not run: pass
    L.art(BOY if who=='boy' else GIRL,hx,hy,KEY if who=='boy' else GK)
    if not run and f==3:                                                                   # blink
        for x in(6,12) if who=='boy' else(6,12): L.a[hy+9:hy+12,hx+x:hx+x+2,:3]=c('f2bfa0');L.a[hy+11,hx+x:hx+x+2,:3]=c('5a2c30')
    if who=='girl':
        t=[(hx+3,hy+10),(hx+1-lean*3,hy+15-lean*2-lag),(hx+1-lean*7,hy+20-lean*6-lag)];L.limb(t,4,'gold',2)
        for i in(.35,.7,1.05,1.4,1.75): j=min(1,int(i));z=i-j;p=(t[j][0]*(1-z)+t[j+1][0]*z,t[j][1]*(1-z)+t[j+1][1]*z);y,x=int(p[1]),int(p[0]);L.a[y,x:x+2,:3]=c('b87838')
        L.limb([t[2],(t[2][0]-.6,t[2][1]+.8)],2.6,'red',2);L.limb([(hx+3.5,hy+2.5),(hx+4.6,hy+.6)],2.4,'red',2);L.limb([(hx+2.5,hy+3.5),(hx+.8,hy+2.4)],2.4,'red',1)
    return L.done()
def everything():
    O={}
    for w in("boy","girl"):
        for r in(0,1): n=8 if r else 6;o=Image.new("RGBA",(FW*n,FH));[o.paste(frame(w,r,f),(f*FW,0)) for f in range(n)];O[f"p_{w}"+("_w" if r else "")]=o
    return O
