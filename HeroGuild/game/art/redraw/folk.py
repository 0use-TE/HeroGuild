"""The grown-ups of the town, drawn pixel by pixel at 640x360 with the same layers and joints as the children (kids.py).
Frames 80x72, feet at (40,64), facing right. A person is a head picture, a costume and what they carry."""
import numpy as np
from PIL import Image
import kids
from kids import Layer,RAMP,KEY,FW,FH,c
RAMP.update(steel=('2e3448','5c6880','98a8b8','e4f0f4'),plum=('341c48','5e3478','8e58a4','c498d0'),teal=('163840','24605f','3f9488','86ccb0'),cream=('8a7068','c0a48c','ecdcb8','fffaf0'),grey=('4a4458','787488','aca8b8','e0dce4'),black=('17121f','2a2234','443a50','6c6078'),ink=('221c3c','343464','505890','8894c4'),ember=('78302c','b45038','ec9448','ffe0a0'),olive=('343826','58603a','88904e','c0c478'))
F=["......lL..lL.....","....hllLLLLLl....","...hlLLLLLLLll...","..hlLLllLLLLlLl..","..hlLllhLLLllhLl.",".hhlllhhllLlhlhl.",".hllhhlllhlshlhh.",".hhlhHlhsshtsshh.",".Hhhshssttsssss..",".hHSseesstseess..",".HHDswesstswees..","..HSsiesstssies..","...SSbssssssbb...","....SSssmmsss....",".....DSSSsss....."]
W=["......lLLLl......","....hlLLLLLll....","...hlLLLLlLLLl...","..hlLLLLlhLLLLl..","..hlLLllhslLLLl..",".hhlLlhssshlLLh..",".hhllhssstsshlh..",".Hhllhssttsssh...",".HhlhsSsttsssh...",".HhSseeestseees..",".HhDswesstswess..","..HSsiesstsies...","..HSSbssssssbb...","....SSssMMsss....",".....DSSSsss....."]
OLD=["......sssss......","....sssttttss....","...ssstttttttss..","..SssttttttttssS.","..Ssstttttttttss.",".vSssssttsssstss.","vVSssssssssssssS.","vVvSsvvvsssvvvss.","vVvDsseesstseess.",".VvSsswesssswes..","..vSsbssSSssssb..","..vVVVVVVVVVVVV..","...VVVVvmmvVVV...","....vVVVVVVVv....",".....vvVVVvv....."]
def hair(d,h,l,L,**o): return dict(KEY,H=d,h=h,l=l,L=L,**o)
OK=dict(KEY,V='f0ece4',v='b4a8b4',i='4a78b0')
def ell(L,x,y,rx,ry): return ((L.X+.5-x)/rx)**2+((L.Y+.5-y)/ry)**2<=1
def ball(L,x,y,rx,ry,mat,mask=None,base=1.7):
    k=ell(L,x,y,rx,ry) if mask is None else mask;L.part(k,mat,base-(L.X+.5-x)/rx*.75-(L.Y+.5-y)/ry*.95)
def person(q,walk,f):
    L=Layer(q.get('w',FW));a=f/8*2*np.pi;br=1 if not walk and f in(2,3,4) else 0;lift=(0,0,-1,-1,0,0,-1,-1)[f] if walk else 0;X=40;Y=52+lift+(3 if q.get('seat') else 0);top=Y-11+br;hx,hy=X-8,top-14;X0,Yy=L.X+.5-X,L.Y;k=q['kind'];P=dict(L=L,X=X,Y=Y,top=top,hx=hx,hy=hy,br=br,f=f,walk=walk,a=a)
    def leg(ph,front):
        b=2 if front else 1;hip=(X+(-2.4 if front else 2.6),Y+1)
        if walk: foot=(X+np.cos(ph)*5+(-.6 if front else .8),62-max(0,-np.sin(ph))*2.6);knee=((hip[0]+foot[0])/2+.9+max(0,-np.sin(ph)),(hip[1]+foot[1])/2)
        else: foot=(hip[0]+(-.3 if front else .4),62);knee=(hip[0],57)
        L.limb([hip,knee],4.6,q['legs'],b);L.limb([knee,foot],4,q['legs'],b);L.limb([(foot[0],foot[1]-3),foot],4.4,q['boots'],b);L.limb([foot,(foot[0]+2.6,foot[1]+.5)],3.4,q['boots'],b)
    def arm(front,hand=None):
        sx,sy=X+(-5.2 if front else 5.4),top+3.2;b=2 if front else 1;s=np.cos(a+(0 if front else np.pi)) if walk else 0
        if callable(hand): hand=hand(f)
        if hand: ha=(hand[0],hand[1]+br);el=((sx+ha[0])/2+(-1.6 if front else 1.2),(sy+ha[1])/2+1.8)
        else: el=(sx+(-.8 if front else .6)-s*1.4,sy+4);ha=(el[0]+.6-s*2,sy+8.4-abs(s)*.8)
        L.limb([(sx,sy),el],4.6,q['sleeve'],b);L.limb([el,((el[0]+ha[0]*2)/3,(el[1]+ha[1]*2)/3)],4,q['sleeve'],b);L.limb([((el[0]+ha[0]*2)/3,(el[1]+ha[1]*2)/3),ha],3,q.get('glove','skin'),b);return ha
    if q.get('back'): q['back'](P)
    def reach(): q.get('farprop',lambda *z:None)(P,arm(False,q.get('far')))
    if not q.get('late'): reach()
    d=Yy-top
    if k=='skirt':
        for fr,ph in((False,np.pi),(True,0)): x=X+(np.cos(a+ph)*3 if walk else (-2.2 if fr else 2.6));up=max(0,-np.sin(a+ph))*1.6 if walk else 0;L.limb([(x,60-up),(x,62-up)],3.6,q['boots'],2 if fr else 1);L.limb([(x,62-up),(x+2.4,62.4-up)],3.2,q['boots'],2 if fr else 1)
        sw=np.sin(a*2)*1.2 if walk else 0;hw=np.where(d<9,5.6-np.maximum(0,d-4)*.16,4.9+(d-8)*.40);m=(d>=0)&(Yy<=60)&(np.abs(X0+np.maximum(0,d-10)*.03*sw)<=hw);t=2.1-X0*.16-np.maximum(0,d-12)*.05;fold=((X0+sw+(d-9)*np.sign(X0)*-.22)//1).astype(int)%4;t=np.where((d>9)&(fold==0),t-.9,np.where((d>9)&(fold==1),t+.45,t));L.part(m,q['top'],t);L.part(m&(Yy>=59),q['trim'],2.2-X0*.12)
        if q.get('bodice'): L.part(m&(d>=2)&(d<9),q['bodice'],2.1-X0*.2-(np.abs(X0-1)<.6)*1.)
        if q.get('apron'):
            z=m&(d>=(9 if q.get('bodice') else 3))&(Yy<=57)&(np.abs(X0-1.2)<=np.where(d<9,3,3.6+(d-8)*.26));L.part(z,q['apron'],2.75-X0*.10-((d>10)&(((X0+30)//1).astype(int)%4==1))*.9);L.part(m&(d>=8)&(d<10),q['apron'],1.8-X0*.1)
        L.part((d>=0)&(d<2)&(np.abs(X0-.6)<4),q.get('collar','white'),2.6-X0*.2)
    else:
        if q.get('seat'):                                                                  # on a stool: thighs forward, boots on the floor
            for e,b in((3,1),(0,2)): L.limb([(X-1+e,Y+1),(X+6+e,Y+1),(X+7+e,61)],4.4,q['legs'],b);L.limb([(X+7+e,59.6),(X+7+e,62)],4.4,q['boots'],b);L.limb([(X+7+e,62),(X+10+e,62.5)],3.4,q['boots'],b)
        elif k=='legs': leg(a+np.pi,False);leg(a,True)
        low=60 if k=='robe' else Y+(4 if q.get('long') else 2);hw=np.where(d<9,6.2-np.maximum(0,d-3)*.10,5.6+(d-9)*(.30 if k=='robe' else .24))
        if k=='robe': [L.limb([(X+e,62),(X+e+2,62.4)],3.4,q['boots'],1) for e in(3,-2)]
        m=(d>=0)&(Yy<=low+(k=='robe'))&(np.abs(X0)<=hw);t=2.1-X0*.17-np.maximum(0,d-9)*.06;t=np.where((d>11)&(((X0+40)//1).astype(int)%5==0),t-.9,t);L.part(m,q['top'],t)
        if q.get('vest'): z=m&(d<=11)&(np.abs(X0-1.2)>1.6);L.part(z,q['vest'],2.1-X0*.17-(d>9)*.4)
        if q.get('tabard'): z=m&(np.abs(X0-.8)<=3.2);L.part(z,q['tabard'],2.3-X0*.2);L.part(z&(((np.abs(X0-1)<.6)&(d>3)&(d<10))|((d==5)&(np.abs(X0-1)<2))),'gold',3)
        if q.get('apron'): z=m&(d>=4)&(np.abs(X0-1)<=3.8);L.part(z,q['apron'],2.4-X0*.16)
        if q.get('trim'): L.part(m&(Yy>=low-1),q['trim'],2.2-X0*.15);L.part(m&(np.abs(X0-2)<1)&(d>9),q['trim'],2.2) if k=='robe' else None
        L.part(m&(d>=9)&(d<11),q.get('belt','leather'),2.4-X0*.16);L.part(m&(d>=9)&(d<11)&(np.abs(X0-1.2)<1.2),'gold',2.8)
        if q.get('collar'): L.part((d>=0)&(d<2.5)&(np.abs(X0-.6)<4.4),q['collar'],2.6-X0*.22)
    if q.get('head'):
        L.art(q['head'],hx,hy,q['key'])
        if f==3 and not walk and q.get('eyes'):
            y0,xs=q['eyes']
            for x in xs: L.a[hy+y0:hy+y0+(2 if q['head'] is OLD else 3),hx+x:hx+x+2,:3]=c(q['key']['s']);L.a[hy+y0+(1 if q['head'] is OLD else 2),hx+x:hx+x+2,:3]=c('5a2c30')
    if q.get('hat'): q['hat'](P)
    if q.get('late'): reach()
    nh=arm(True,q.get('near'));q.get('prop',lambda *z:None)(P,nh);return L.done()
# ---- hats
def band(L,m,y,mat): L.part(m&(L.Y>=y)&(L.Y<y+2),mat,2.4-(L.X-40)*.12)
def strawhat(rib,flower=False):
    def g(P):
        L,x,y=P['L'],P['hx']+8.6,P['hy']+1.6;ball(L,x,y+1.2,12.5,3.2,'straw',None,2.0);w=((L.X+L.Y*2)%4==0)&ell(L,x,y+1.2,12,2.7);L.a[w,:3]=L.a[w,:3]*.86
        m=ell(L,x-.4,y-.4,6.8,6)&(L.Y<=y);ball(L,x,y-3,7,6,'straw',m,2.0);L.part(m&(L.Y>=y-1),rib,2.4-(L.X-x)*.14);w=((L.X*2+L.Y)%5==0)&m&(L.Y<y-1);L.a[w,:3]=L.a[w,:3]*.88
        if flower:
            for a,b,q in((-5,-1,'red'),(-2.6,-2,'white'),(-4,-3.4,'plum')): ball(L,x+a,y+b,1.9,1.9,q,None,2.2);L.a[int(y+b),int(x+a),:3]=c('fbdc8c')
    return g
def kerchief(P):
    L,x,y=P['L'],P['hx']+8,P['hy'];m=ell(L,x,y+5.4,8.6,7)&(L.Y<=y+5-(L.X-x)*.30+1);ball(L,x,y+3,9,7,'red',m,2.0);d=m&((L.X+L.Y)%5==0)&((L.X-L.Y)%3==0);L.a[d,:3]=c('ffe0c4');L.limb([(x-7,y+7),(x-10,y+10+P['br'])],3,'red',1);L.limb([(x-7,y+7.5),(x-8,y+12+P['br'])],2.6,'red',2)
def bonnet(P):
    L,x,y=P['L'],P['hx']+8,P['hy'];
    for a,b,r in((-5,0,4.6),(4.6,-.4,4.6),(0,-2.4,5.4)): ball(L,x+a,y+b,r,r*.9,'cream',None,2.3)
    L.part((np.abs(L.X+.5-x)<=7.4)&(L.Y>=y+2)&(L.Y<=y+4),'white',2.4-(L.X-x)*.14)
def featherhat(P):
    L,x,y=P['L'],P['hx']+8.4,P['hy'];t=[(x-3,y-1),(x-8,y-5),(x-12,y-4+(P['br'])),(x-14,y-1+P['br'])];L.limb(t,3,'white',2);m=ell(L,x-1,y+.6,8.6,4.8);ball(L,x-1,y,8.6,5,'plum',m,2.0);L.part(ell(L,x+.4,y+4,8.8,1.8),'gold',2.4-(L.X-x)*.12);ball(L,x-4,y+2.4,1.5,1.5,'red',None,2.4)
def hood(P):
    L,x,y=P['L'],P['hx']+8,P['hy'];o=ell(L,x-.6,y+6,10,9.4);i=ell(L,x+2.4,y+8.6,7,7.4);m=o&~i&(L.Y<y+15);ball(L,x-1,y+5,10,9,'ink',m,1.9);r=m&ell(L,x+2.4,y+8.4,8.2,8.8);L.part(r,'gold',2.3-(L.X-x)*.1-(L.Y-y-6)*.08)
def goggles(P):
    L,x,y=P['L'],P['hx']+8,P['hy'];L.part((np.abs(L.X+.5-x)<=8)&(L.Y>=y+4)&(L.Y<=y+5),'leather',2)
    for a in(0,6.4): ball(L,x+a,y+4.6,3,3,'gold',None,2);ball(L,x+a,y+4.6,1.9,1.9,'teal',None,2.4)
def helm(P):
    L,x,y=P['L'],P['hx']+8,P['hy'];s=np.sin(P['a']) if P['walk'] else P['br'];pts=[(x-1,y-2),(x-5,y-5),(x-10,y-4),(x-13,y+s)];L.limb(pts,4.4,'blue',2);L.limb(pts[1:],2,'blue',3)
    m=ell(L,x,y+6.4,8,8.8)|((np.abs(L.X+.5-x)<=7)&(L.Y>=y+6)&(L.Y<=y+13));u=(L.X+.5-x)/8;L.part(m,'steel',1.5+1.6*np.exp(-((u+.35)/.32)**2)-np.maximum(0,u-.2)*1.3+(L.Y<y+1)*.3)
    v=m&(L.Y>=y+4)&(u>-.35);L.part(v,'steel',2.2-u*1.0);L.part((np.abs(L.X+.5-x-3)<=5)&(L.Y>=y+7)&(L.Y<=y+8),'black',0);L.part((np.abs(L.X+.5-x-3)<=.6)&(L.Y>=y-2)&(L.Y<=y+13),'steel',3)
    for a in(0,2,5,7): L.a[int(y+10):int(y+12),int(x+a),:3]=c('2a2234')
    ball(L,x-3.4,y+6,1.6,1.6,'gold',None,2.4);L.part((L.Y>=y+13)&(L.Y<=y+14)&(np.abs(L.X+.5-x)<=6.4),'gold',2.4-u)
# ---- things to carry
def fork(P,h):
    L=P['L'];x,y=h;L.limb([(x+1.5,63),(x-.5,y-16)],2,'wood',2);L.limb([(x-4,y-17),(x+3,y-17)],1.6,'steel',2);[L.limb([(x+a,y-17),(x+a-.2,y-24)],1.4,'steel',2) for a in(-4,-.6,2.8)];L.limb([(x-.7,y),(x+.7,y)],3.2,'skin',2)
def pack(P):
    L=P['L'];x,y=P['X']-10,P['top']+5
    m=(np.abs(L.X+.5-x)<=6.6)&(np.abs(L.Y+.5-y-1)<=7);L.part(m,'leather',2.2-(L.X-x)*.14-(L.Y-y)*.09);L.part(m&(L.Y<y-1),'leather',2.8-(L.X-x)*.14);[L.part(m&(np.abs(L.X+.5-x-a)<=.9),'wood',2.4) for a in(-3.4,2.6)];ball(L,x-3.4,y+1,1.5,1.5,'gold',None,2.4);ball(L,x+2.6,y+1,1.5,1.5,'gold',None,2.4)
    m=(np.abs(L.X+.5-x)<=7.6)&(np.abs(L.Y+.5-y+9)<=2.9);L.part(m,'red',2.3-(L.Y-y+9)*.4);ball(L,x-7,y-8.6,2.4,3,'cream',None,2.3);ball(L,x-7,y-8.6,1.1,1.5,'red',None,1.4);L.part(m&(np.abs(L.X+.5-x)<1),'gold',2.6);L.limb([(x+4,y-13),(x+7,y-13)],2.2,'steel',2)
def basket(goods):
    def g(P,h):
        L=P['L'];x,y=h[0]+.5,h[1]+4.4;t=np.abs(np.hypot((L.X+.5-x)/5.6,(L.Y+.5-y)/5.2)-1)<.13;L.part(t&(L.Y<y),'wood',2)
        for a,b,m in goods: ball(L,x+a,y+b,2,2,m,None,2.2)
        m=ell(L,x,y+1,6.4,4.6)&(L.Y>=y);L.part(m,'wood',2.0-((L.X+(L.Y//2)%2*2)%4<2)*.9-(L.X-x)*.1);L.part((L.Y==int(y))&(np.abs(L.X+.5-x)<=6.8),'wood',3);L.limb([(h[0]-.6,h[1]),(h[0]+.6,h[1])],3,'skin',2)
    return g
def pin(P,h): L=P['L'];x,y=h;L.limb([(x-4,y+2.4),(x+7,y-3.2)],3.4,'wood',2);L.limb([(x-6,y+3.6),(x-4.5,y+2.7)],1.8,'wood',1);L.limb([(x+7.6,y-3.5),(x+9.4,y-4.4)],1.8,'wood',1);L.limb([(x-.6,y),(x+.6,y)],3,'skin',2)
def purse(P,h): L=P['L'];x,y=h;ball(L,x+.4,y+3.6,3.2,3.4,'leather',None,2.2);L.limb([(x-1.4,y+.8),(x+2,y+.8)],1.6,'gold',2);L.limb([(x-.6,y),(x+.6,y)],3,'skin',2)
def staff(P,h):
    L=P['L'];x,y=h;L.limb([(x+.6,63),(x,y-14)],2.2,'wood',2);L.limb([(x-3,y-16),(x-4,y-20),(x-2,y-24)],1.8,'gold',2);L.limb([(x+3,y-16),(x+4,y-20),(x+2,y-24)],1.8,'gold',2);L.limb([(x-3,y-15),(x+3,y-15)],2.4,'gold',2);m=(np.abs(L.X+.5-x)*1.5+np.abs(L.Y+.5-y+20))<=4.6;L.part(m,'blue',2.8-(L.X-x)*.6);L.limb([(x-.7,y),(x+.7,y)],3.2,'skin',2)
def beard(P):
    hood(P);L,x,y=P['L'],P['hx']+9,P['hy']+11;m=(L.Y>=y)&(L.Y<=y+13)&(np.abs(L.X+.5-x+(L.Y-y)*.08)<=6-(L.Y-y)*.40);L.part(m,'white',2.7-(L.X-x)*.12-(((L.X+L.Y//4)%3)==0)*.9);L.part((L.Y==y+1)&(np.abs(L.X+.5-x-.5)<=1.4),'skin',1)
def flask(P,h): L=P['L'];x,y=h;ball(L,x+1,y-3,3.2,3.2,'green',None,2.2);L.limb([(x+1,y-6),(x+1,y-8)],2,'steel',3);L.limb([(x-.6,y),(x+1.4,y)],3,q_glove,2)
q_glove='leather'
def shield(P,h):
    L=P['L'];x,y=h[0]-.5,h[1]-3;m=(np.abs(L.X+.5-x)<=5.6)&(L.Y>=y-7)&(L.Y<=y+8)&(np.abs(L.X+.5-x)<=5.6-np.maximum(0,L.Y-y-1)*.72);L.part(m,'steel',2.6-(L.X-x)*.2);n=(np.abs(L.X+.5-x)<=4.2)&(L.Y>=y-5)&(np.abs(L.X+.5-x)<=4.4-np.maximum(0,L.Y-y-.4)*.74);L.part(n,'blue',2.2-(L.X-x)*.22);L.part(n&((np.abs(L.X+.5-x)<.8)|(np.abs(L.Y+.5-y+1.5)<.8)),'gold',2.8)
def spear(P,h): L=P['L'];x,y=h;L.limb([(x+.6,63),(x,y-22)],2.2,'wood',2);m=(np.abs(L.X+.5-x)<=np.minimum(2.4,(L.Y-y+31)*.55))&(L.Y>=y-31)&(L.Y<=y-23);L.part(m,'steel',2.6-(L.X-x)*.9);L.limb([(x-2,y-21.5),(x+2,y-21.5)],1.8,'red',2);L.limb([(x-.8,y),(x+.8,y)],3.4,'steel',2)
def bun(P): L=P['L'];ball(L,P['hx']-.5,P['hy']+8,3.6,3.8,'brown',None,1.8);ball(L,P['hx']+.6,P['hy']+13,2.6,4.6,'brown',None,1.6)
def mane(P): L=P['L'];ball(L,P['hx']+1,P['hy']+13,4.4,8.6,'gold',None,1.6)
BR=hair('4a2630','7a4030','a86444','d0906054'[:6],i='4a7c4a');BK=hair('1c1624','342a3c','54445c','84708c',i='3f8a6a');GD=hair('7a4830','b07838','dca850','f8dc90',i='4c78b8');VI=hair('3c2050','6a3c86','9c66b4','d0a0dc',i='3f9a68')
CAST=dict(
 oldfarmer=dict(kind='legs',head=OLD,key=OK,eyes=(8,(6,12)),hat=strawhat('red'),top='white',vest='olive',legs='ink',boots='leather',sleeve='white',far=(48,46),farprop=fork),
 merchant=dict(kind='legs',head=F,key=BK,eyes=(9,(5,11)),hat=featherhat,back=pack,top='teal',long=True,trim='gold',collar='cream',vest='plum',legs='brown',boots='leather',sleeve='teal',near=(37,50),prop=purse),
 baker=dict(kind='skirt',head=W,key=BR,eyes=(9,(5,11)),hat=bonnet,back=bun,top='ember',bodice=None,apron='white',trim='ember',boots='leather',sleeve='cream',near=(41,48),prop=pin),
 florist=dict(kind='skirt',head=W,key=GD,eyes=(9,(5,11)),hat=strawhat('green',True),back=mane,top='green',bodice='plum',apron='cream',trim='cream',boots='leather',sleeve='white',near=(37,49),prop=basket([(-3.6,-1,'red'),(0,-2.4,'white'),(3.4,-1,'plum'),(-1.6,-3.6,'gold'),(2.2,-3.6,'red')])),
 woman=dict(kind='skirt',head=W,key=BR,eyes=(9,(5,11)),hat=kerchief,back=bun,top='blue',bodice='leather',apron='white',trim='ink',boots='leather',sleeve='white',near=(37,49),prop=basket([(-3.2,-.6,'red'),(0,-1.6,'red'),(3.2,-.6,'green')])),
 guard=dict(kind='legs',hat=helm,top='steel',tabard='blue',legs='steel',boots='steel',sleeve='steel',glove='steel',far=(49,46),farprop=spear,prop=shield,near=(33,50)),
 keeper=dict(kind='robe',head=OLD,key=OK,hat=beard,top='ink',trim='gold',boots='leather',sleeve='ink',far=(50,47),farprop=staff,near=(38,48)),
 alch=dict(kind='legs',head=F,key=VI,eyes=(9,(5,11)),hat=goggles,top='cream',long=True,vest='green',apron='leather',collar='plum',legs='black',boots='leather',sleeve='green',glove='leather',near=(48,49),prop=flask))
def everything():
    O={}
    for n,q in CAST.items():
        for w in((0,1) if n in("woman","guard") else (0,)): m=8 if w else 6;o=Image.new("RGBA",(FW*m,FH));[o.paste(person(q,w,f),(f*FW,0)) for f in range(m)];O["p_"+n+("_w" if w else "")]=o
    return O
