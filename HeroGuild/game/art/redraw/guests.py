"""Everyone in the guild hall, the smith, the instructor and the dog, drawn pixel by pixel like the townsfolk (folk.py). None of them is one of the eight dead heroes.
Drinkers have 8 frames: 0-3 talk with the mug on the table, 4 lift, 5-6 drink, 7 lower."""
import math
import numpy as np
from PIL import Image
from kids import Layer,RAMP,FW,FH,c
import rig                                                                                  # adds more colour ramps
from folk import person,F,W,OLD,OK,hair,ell,ball,bun,mane,strawhat
BD=["......sssss......","....sssttttss....","...ssstttttttss..","..SssttttttttssS.","..Ssstttttttttss.","..SrrrRRRRRRrrr..",".VSssssttssssssV.",".VvBBBsssssBBBvV.",".VvsseesstseessV.","..vssswesssswesv.","..VvsbssSSssssbv.","..VVVvvsSSsvvVV..","..VVVVvmmmvVVVV..","...VVVVvvvVVVV...","....vVVVVVVVv...."]
def bald(V,v,B): return dict(OK,V=V,v=v,B=B,r='982440',R='d84850',b='e8987c')
HORN=hair('4a4458','787488','aca8b8','e0dce4',i='4a78b0')
def mug(x,y,deg,L,foam=True,plain=False):
    a=math.radians(deg);u=(math.cos(a),-math.sin(a));p=lambda k:(x+u[0]*k,y+u[1]*k);h=(-u[1],u[0])
    if not plain: L.limb([(x+h[0]*3.4+u[0]*1.6,y+h[1]*3.4+u[1]*1.6),(x+h[0]*5,y+h[1]*5),(x+h[0]*3.4-u[0]*2,y+h[1]*3.4-u[1]*2)],1.6,'steel',2)
    L.limb([p(-2.6),p(2.6)],5.6 if not plain else 6,'wood',2)
    if plain: L.a[int(y+1),int(x-3):int(x+3),:3]=c('98a8b8');L.a[int(y-2),int(x-3):int(x+3),:3]=c('98a8b8')
    for k in(-2.4,1) if not plain else(): L.limb([(p(k)[0]-h[0]*2,p(k)[1]-h[1]*2),(p(k)[0]+h[0]*2,p(k)[1]+h[1]*2)],1.2,'steel',2)
    if foam: ball(L,*p(4.4),3.2,1.9,'cream',None,2.6);ball(L,p(5)[0]-1.4,p(5)[1]-.4,1.6,1.4,'cream',None,3)
def drink(rest=(57,48),lip=(50.5,45.5)):
    def at(f): k={4:.55,5:1,6:1,7:.5}.get(f,0);return (rest[0]+(lip[0]-rest[0])*k,rest[1]+(lip[1]-rest[1])*k)
    def prop(P,h): f=P['f'];mug(h[0]+.6,h[1]-2.4,{4:98,5:140,6:152,7:104}.get(f,90),P['L'],f not in(5,6));P['L'].limb([(h[0]-1,h[1]-1.6),(h[0]+.8,h[1]-1.6)],3.2,P['q'].get('glove','skin') if 'q' in P else 'skin',2)
    return dict(far=at,farprop=prop,late=True)
# ---- hats and hair
def visor(P):
    L,x,y=P['L'],P['hx']+8,P['hy'];m=ell(L,x-.6,y+5,8.6,8)&(L.Y<=y+4);u=(L.X+.5-x)/8;L.part(m,'steel',1.8+1.4*np.exp(-((u+.35)/.3)**2)-np.maximum(0,u-.1)*1.2);m=ell(L,x+1.8,y,6.6,3.4);L.part(m,'steel',2.5-u*.9);[L.a.__setitem__((int(y+k),int(x+a),slice(0,3)),c('2e3448')) for k in(-1,1) for a in range(-1,7) if a!=2];ball(L,x-4.4,y+2.6,1.6,1.6,'gold',None,2.4);t=[(x-4,y-3),(x-9,y-6),(x-13,y-3+P['br']),(x-14,y+1+P['br'])];L.limb(t,3.4,'crimson',2)
def longhair(mat): return lambda P:(ball(P['L'],P['hx']+2,P['hy']+13,5,9.4,mat,None,1.7),ball(P['L'],P['hx']+13,P['hy']+14,3,6.6,mat,None,1.2))
def beret(mat,feather='white'):
    def g(P):
        L,x,y=P['L'],P['hx']+8,P['hy'];t=[(x+4,y+1),(x+9,y-3),(x+12,y-7+P['br'])];L.limb(t,3,feather,2);m=ell(L,x-1,y+1,9.6,5)&(L.Y<=y+4);ball(L,x-1.4,y,10,5.4,mat,m,2.0);L.part((np.abs(L.X+.5-x)<=7.6)&(L.Y>=y+4)&(L.Y<=y+5),'gold',2.4-(L.X-x)*.12);ball(L,x+4.6,y+2.4,1.5,1.5,'gold',None,2.6)
    return g
def flatcap(P): L,x,y=P['L'],P['hx']+8,P['hy'];m=ell(L,x-.4,y+2,9.4,4.8)&(L.Y<=y+4);ball(L,x-1,y+1,10,5,'rust',m,2.0);L.part(ell(L,x+6.4,y+4,5.4,1.6),'rust',1.4)
def horned(P):
    L,x,y=P['L'],P['hx']+8,P['hy']
    for s,b in((1,1.5),(-1,2.2)): L.limb([(x+s*7,y+3),(x+s*11,y),(x+s*11.6,y-5)],3.4,'bone',b);L.limb([(x+s*11.6,y-5),(x+s*11.4,y-6.6)],1.8,'bone',3)
    m=ell(L,x,y+5,8.8,8)&(L.Y<=y+3);u=(L.X+.5-x)/8.8;L.part(m,'steel',1.7+1.4*np.exp(-((u+.35)/.3)**2)-np.maximum(0,u-.1)*1.3);L.part((np.abs(L.X+.5-x)<=8.8)&(L.Y>=y+3)&(L.Y<=y+4),'gold',2.3-u*.9);L.part((np.abs(L.X+.5-x-1.4)<.8)&(L.Y>=y-3)&(L.Y<=y+4),'gold',2.6)
def patch(P): L,x,y=P['L'],P['hx'],P['hy'];[L.a.__setitem__((int(y+5+i*.34),int(x+2+i),slice(0,3)),c('2a2234')) for i in range(12)];[L.a.__setitem__((int(y+7+j),int(x+4+i),slice(0,3)),c('17121f' if j else '443a50')) for i in range(4) for j in range(3) if (i,j) not in((0,2),(3,2))]
def witchhat(P):
    L,x,y=P['L'],P['hx']+8,P['hy']+1;s=P['br'];L.limb([(x-1,y),(x-2,y-7),(x-5,y-13),(x-10,y-15+s)],[11,8,4.4,2][0],'plum',1.4) if False else None
    for (a,b,r) in((0,-1,7.2),(-.6,-4,5.8),(-1.6,-7,4.6),(-3,-10,3.6),(-5.4,-12.4,2.6),(-8,-13.4+s,1.8)): ball(L,x+a,y+b,r,3,'night',None,2.2)
    m=ell(L,x-.4,y+2.6,14,3.4);ball(L,x-1,y+1.6,14,4,'night',m,2.0);L.part((np.abs(L.X+.5-x)<=7)&(L.Y>=y-1)&(L.Y<=y),'gold',2.4-(L.X-x)*.13);ball(L,x+3,y-.4,1.8,1.8,'ember',None,2.8)
def widehat(P):
    L,x,y=P['L'],P['hx']+8,P['hy']+1
    for (a,b,r) in((0,-1,7),(-1,-4,5.8),(-3,-7,4.2),(-6.4,-9,3),(-10,-8+P['br'],2)): ball(L,x+a,y+b,r,3.2,'teal',None,2.2)
    m=ell(L,x,y+2.4,12.4,3);ball(L,x-1,y+1.4,12,3.6,'teal',m,2.0);L.part((np.abs(L.X+.5-x)<=6.8)&(L.Y>=y-1)&(L.Y<=y),'cream',2.4-(L.X-x)*.12);ball(L,x-10,y-6.4+P['br'],1.5,1.5,'gold',None,2.8)
def greathelm(mat,trim,cross):
    def g(P):
        L,x,y=P['L'],P['hx']+8,P['hy']-1;m=((np.abs(L.X+.5-x)<=8)&(L.Y>=y+3)&(L.Y<=y+14))|(ell(L,x,y+4,8,4.6)&(L.Y<=y+4));u=(L.X+.5-x)/8;L.part(m,mat,1.7+1.4*np.exp(-((u+.4)/.28)**2)-np.maximum(0,u-.1)*1.4);L.part((L.Y>=y+7)&(L.Y<=y+8)&(L.X>=x-3)&(L.X<=x+7)&m,'black',0)
        if cross: L.part((np.abs(L.X+.5-x-2)<=1)&(L.Y>=y+1)&(L.Y<=y+13)&m,trim,2.6);L.part((L.Y>=y+5)&(L.Y<=y+6)&(L.X>=x-4)&(L.X<=x+7),trim,2.4);[L.a.__setitem__((int(y+k),int(x+a),slice(0,3)),c('1c1022')) for k in(10,12) for a in(-2,5)]
        else:
            [L.part((L.X==int(x+a))&(L.Y>=y+10)&(L.Y<=y+12),'black',0) for a in(1,3,5)];L.part((L.Y>=y+5)&(L.Y<=y+6)&(np.abs(L.X+.5-x)<=8.4),trim,2.4-u);[ball(L,x+s*9,y+5,2.6,3.4,'bone',None,1.8) for s in(-1,1)]
        L.part((L.Y>=y+14)&(L.Y<=y+15)&(np.abs(L.X+.5-x)<=7),trim,2-u)
    return g
def elfears(P):
    L,x,y=P['L'],P['hx'],P['hy'];L.limb([(x+3,y+10),(x-3,y+7.4)],3,'skin',2);L.limb([(x-3,y+7.4),(x-5.6,y+5.6)],1.6,'skin',2);L.part((np.abs(L.X+.5-x-8)<=7.4)&(np.abs(L.Y-(y+4))<=.6),'leaf' if 'leaf' in RAMP else 'gold',2.4);ball(L,x+9,y+4.4,1.5,1.5,'green',None,2.6)
def fur(P): L,X,t=P['L'],P['X'],P['top'];[ball(L,X+a,t+1.6+abs(a)*.12,3.4,2.8,'fur',None,2.1-a*.06) for a in(-6,6,-3,3,0)]
def recepback(P): longhair('brown')(P);L=P['L'];
def pin(P): L,x,y=P['L'],P['hx'],P['hy'];ball(L,x+13,y+5,1.6,1.6,'gold',None,2.8);L.limb([(x+1.6,y+5),(x-1.6,y+2.6)],2.4,'red',2);L.limb([(x+1.6,y+5),(x-2,y+7.4)],2.4,'red',1.6)
def kerch(P):
    L,x,y=P['L'],P['hx']+8,P['hy'];m=ell(L,x,y+5.4,8.6,7)&(L.Y<=y+4-(L.X-x)*.26+1);ball(L,x,y+3,9,7,'blue',m,2.0);d=m&((L.X+L.Y)%5==0)&((L.X-L.Y)%3==0);L.a[d,:3]=c('e4dcd8');L.limb([(x-7,y+7),(x-10,y+10+P['br'])],3,'blue',1);L.limb([(x-7,y+7.5),(x-8,y+12+P['br'])],2.6,'blue',2)
# ---- things held
def lute(P,h):
    L=P['L'];x,y=40,49+P['br'];L.limb([(x+4,y-1),(x+20,y-9)],3,'wood',1);L.limb([(x+19,y-8.6),(x+23.4,y-12)],3.4,'leather',2);[L.limb([(x+20+i*1.6,y-11.6-i*1.2),(x+19.4+i*1.6,y-13.6-i*1.2)],1.2,'gold',2) for i in(0,1,2)];ball(L,x,y+1,9,7.4,'wood',None,2.1);ball(L,x+1.6,y+.4,2.8,2.6,'black',None,.6);L.part(ell(L,x-5,y+3,1.4,2.6),'leather',1.6)
    for k in(0,1): 
        for i in range(27): X,Y=int(x-5+i),int(y+3.4+k*1.4-i*.5);L.a[Y,X,:3]=c('fff6d8') if L.a[Y,X,3] else L.a[Y,X,:3]
    ball(L,58,41+P['br'],2.2,2.2,'skin',None,2.2)
def strum(f): return (41+(0,1,2,1,-1,-1)[f%6],(49,51,53,52,50,48)[f%6])
def tray(P,h):
    L=P['L'];x,y=h[0]+3,h[1]-3;L.part(ell(L,x,y+1,14,2.6),'steel',2.4-(L.X-x)*.06);L.part(ell(L,x,y+.2,12,1.5),'steel',3);[mug(x+a,y-3.6,90,L,True,True) for a in(-8,0,8)];L.limb([(h[0]-1,h[1]),(h[0]+1,h[1])],3.4,'skin',2)
def lance(P,h):
    L=P['L'];x,y=h;L.limb([(x+.6,63),(x,y-20)],2.6,'iron',2);ball(L,x,y-22,3.4,3.2,'steel',None,2);[L.limb([(x+a,y-22),(x+a*1.7,y-24)],1.8,'steel',2.4) for a in(-3,3)];L.limb([(x,y-24),(x,y-30)],3,'steel',2.6);L.limb([(x,y-30),(x,y-31.6)],1.4,'steel',3);L.limb([(x-.8,y),(x+.8,y)],3.6,'steel',2)
def crest(P,h): L=P['L'];x,y=h[0]-.5,h[1]-2;m=(np.abs(L.X+.5-x)<=5.8)&(L.Y>=y-8)&(L.Y<=y+9)&(np.abs(L.X+.5-x)<=5.8-np.maximum(0,L.Y-y-2)*.7);L.part(m,'gold',2.4-(L.X-x)*.2);n=(np.abs(L.X+.5-x)<=4.4)&(L.Y>=y-6)&(np.abs(L.X+.5-x)<=4.6-np.maximum(0,L.Y-y-1.4)*.72);L.part(n,'blue',2.2-(L.X-x)*.22);L.part(n&((np.abs(L.X+.5-x)<.9)|(np.abs(L.Y+.5-y+1.5)<.9)),'white',2.6)
def greataxe(P,h):
    L=P['L'];x,y=h;L.limb([(x+.6,63),(x,y-20)],2.8,'wood',2);k=(L.X+.5-x>=.5)&(np.abs(L.Y+.5-y+15)<=2.6+np.maximum(0,L.X-x)*.62)&(((L.X+.5-x)/10)**2+((L.Y+.5-y+15)/9.4)**2<=1.05);L.part(k,'steel',1.8+(((L.X-x)/10)**2+((L.Y-y+15)/9.4)**2>.66)*1.2);L.limb([(x-.5,y-18),(x-.5,y-12)],4,'iron',2);L.limb([(x-2,y-15),(x-6,y-15)],2,'steel',2);L.limb([(x-.8,y),(x+.8,y)],3.6,'leather',2)
def wand(gem):
    def g(P,h):
        L=P['L'];x,y=h;L.limb([(x+.6,63),(x+.4,y-6),(x-.6,y-14)],2.4,'wood',2);L.limb([(x-.6,y-14),(x+3,y-17),(x+1.6,y-21),(x-2.4,y-20.4)],2,'wood',2);ball(L,x-.2,y-17.4,2,2.2,gem,None,2.8);L.limb([(x-.7,y),(x+.7,y)],3.2,'skin',2)
    return g
def longbow(P):
    L=P['L'];X=P['X'];L.limb([(X-10,30),(X-14,38),(X-14.6,46),(X-13,54),(X-8.6,61)],2.4,'wood',2);n=31
    for i in range(n): L.a[30+i,int(X-9.6+i*.03),:]=(*c('f4ece0'),255)
    [L.limb([(X-8+i*2.2,40),(X-8.6+i*2.2,34)],1.6,('green','white')[i%2],2) for i in range(3)]
def ledger(P,h):
    L=P['L'];x,y=h[0]+1,h[1]-1;L.part((np.abs(L.X+.5-x)<=6)&(np.abs(L.Y+.5-y)<=4.6),'crimson',2-(L.X-x)*.1);L.part((np.abs(L.X+.5-x)<=5)&(L.Y+.5-y<=3)&(L.Y+.5-y>=-5.6),'cream',2.7-(np.abs(L.X+.5-x)<.6)*1.4-(((L.Y-int(y))%2==0)&(np.abs(np.abs(L.X+.5-x)-2.6)<1.6))*.8);L.limb([(x-6,y+3),(x-4.4,y+3)],3,'skin',2)
def quill(P,h): L=P['L'];x,y=h;L.limb([(x-.4,y),(x+3,y-6)],1.4,'white',2);L.limb([(x+2,y-4),(x+4,y-8)],2.6,'white',3);L.limb([(x-.6,y),(x+.6,y)],3,'skin',2)
def buckler(P,h): L=P['L'];x,y=h;ball(L,x-1,y-1,6.4,6.8,'steel',None,1.8);ball(L,x-1,y-1,4.8,5.2,'forest',None,1.9);ball(L,x-1,y-1,1.7,1.7,'gold',None,2.5)
def practice(P,h): L=P['L'];x,y=h;L.limb([(x-1,y+3),(x+5,y-19)],3.4,'wood',2);L.limb([(x+5,y-19),(x+5.4,y-21)],2,'wood',3);L.limb([(x-2.6,y-3),(x+4,y-1.4)],2.2,'leather',2);L.limb([(x-.7,y),(x+.7,y)],3.4,'skin',2)
def bigbeard(mat):
    """a plaited beard down to the belt"""
    def g(P):
        L,x,y=P['L'],P['hx']+8.6,P['hy']+11;m=(L.Y>=y)&(L.Y<=y+12)&(np.abs(L.X+.5-x)<=8.2-np.maximum(0,L.Y-y-3)*.62)&((L.Y>y+1)|(np.abs(L.X+.5-x)>3.4));L.part(m,mat,2.5-(L.X-x)*.13-(((L.X+L.Y//3)%4)==0)*.9);[L.limb([(x-1,y+k),(x+1,y+k)],1.8,'gold',2.4) for k in(9,)];L.limb([(x-2,y+1),(x+2.4,y+1)],1.6,'skin',.8)
    return g
def ironcap(P): L,x,y=P['L'],P['hx']+8,P['hy'];m=ell(L,x,y+4,8.8,6.6)&(L.Y<=y+4);u=(L.X+.5-x)/8.8;L.part(m,'iron',1.9+1.2*np.exp(-((u+.35)/.3)**2)-np.maximum(0,u-.1)*1.2);L.part((np.abs(L.X+.5-x)<=9)&(L.Y>=y+3)&(L.Y<=y+4),'gold',2.3-u*.9);ball(L,x,y-3,1.8,1.8,'gold',None,2.6)
def sash(P): L,X,t=P['L'],P['X'],P['top'];u=L.X+.5-X;d=L.Y-t;L.part((d>=1)&(d<=9)&(np.abs(u+d*.9-4)<1.5)&(np.abs(u)<6),'crimson',2.2)
def both(*g): return lambda P:[q(P) for q in g]
D=drink();BR=hair('2c1c24','4e3034','7a4e44','a87c60',i='3f7a50');DK=hair('1c1624','2f2638','4c3e58','75688a',i='3f9a6c');MINT=hair('3f6468','70a49c','acdcc4','e4fbe8',i='3f8a50');GING=hair('7a2c24','b84c24','ec8038','ffc070',i='7a48a8');HON=hair('4a2424','80402c','b4683c','e09c60',i='3f8a5c');BL=hair('7a5030','b48440','e4c060','fcec9c',i='4a88a8')
CAST=dict(
 p_knight=dict(kind='legs',head=W,key=DK,eyes=(9,(5,11)),hat=visor,back=longhair('ink'),top='steel',tabard='green',legs='steel',boots='iron',sleeve='steel',glove='steel',near=(32,50),prop=buckler,**D),
 p_dwarf=dict(kind='legs',head=BD,key=bald('b46a38','7c3c28','7c3c28'),eyes=None,hat=both(ironcap,bigbeard('rust')),top='brown',long=True,vest='leather',belt='leather',trim='gold',legs='ink',boots='leather',sleeve='rust',**D),
 p_farmer=dict(kind='legs',seat=True,head=OLD,key=OK,eyes=None,hat=flatcap,top='cream',vest='olive',legs='brown',boots='leather',sleeve='cream',**drink((57,47),(50.5,48.5))),
 p_traveller=dict(kind='legs',seat=True,head=F,key=BR,eyes=(9,(5,11)),hat=beret('green'),top='ember',collar='gold',vest='leather',legs='leather',boots='brown',sleeve='ember',**drink((57,47),(50.5,48.5))),
 p_veteran=dict(kind='legs',head=OLD,key=dict(OK,V='c4c0cc',v='787488'),eyes=None,hat=both(horned,patch),top='forest',long=True,trim='gold',vest='mail',legs='brown',boots='leather',sleeve='forest',**D),
 p_bard=dict(kind='legs',head=F,key=BR,eyes=(9,(5,11)),hat=beret('crimson'),top='crimson',long=True,trim='gold',collar='cream',legs='plum',boots='leather',sleeve='crimson',far=(58,41),near=strum,late=True,farprop=lute),
 p_maid=dict(kind='skirt',head=W,key=BR,eyes=(9,(5,11)),hat=kerch,back=bun,top='forest',bodice='leather',apron='white',trim='cream',boots='leather',sleeve='white',far=(53,34),farprop=tray,walk=1),
 p_templar=dict(kind='legs',hat=greathelm('steel','gold',True),top='steel',long=True,tabard='white',trim='blue',legs='steel',boots='steel',sleeve='steel',glove='steel',far=(50,46),farprop=lance,near=(33,50),prop=crest),
 p_axeman=dict(kind='legs',hat=both(fur,greathelm('ember','leather',False)),top='rust',long=True,vest='leather',trim='fur',legs='brown',boots='fur',sleeve='rust',glove='leather',far=(50,46),farprop=greataxe),
 p_mage=dict(kind='robe',head=F,key=BL,eyes=(9,(5,11)),hat=widehat,top='teal',trim='cream',collar='cream',boots='leather',sleeve='teal',far=(50,47),farprop=wand('teal'),near=(38,48)),
 p_elf=dict(kind='legs',head=W,key=MINT,eyes=(9,(5,11)),hat=elfears,back=both(longbow,longhair('teal')),top='wood',long=True,trim='green',vest='forest',collar='cream',legs='leather',boots='brown',sleeve='cream',near=(36,50)),
 p_witch=dict(kind='robe',head=W,key=GING,eyes=(9,(5,11)),hat=witchhat,back=longhair('ember'),top='plum',trim='gold',collar='night',boots='black',sleeve='night',far=(50,47),farprop=wand('ember'),near=(38,48)),
 p_recep=dict(kind='skirt',head=W,key=HON,eyes=(9,(5,11)),hat=pin,back=longhair('brown'),top='blue',bodice='ink',trim='gold',collar='white',boots='leather',sleeve='white',far=(52,44),farprop=quill,near=(42,49),prop=ledger),
 p_trainer=dict(kind='legs',head=OLD,key=dict(OK,V='8c8494',v='57505f',t='f2c8a4',s='d89c7c',S='b0705c',D='8c4c48'),eyes=None,hat=lambda P:(ball(P['L'],P['hx']+8,P['hy']+1.6,7.6,4.6,'grey',None,1.6),P['L'].part((np.abs(P['L'].X+.5-P['hx']-8)<=7.6)&(P['L'].Y>=P['hy']+4)&(P['L'].Y<=P['hy']+5),'crimson',2.3),P['L'].limb([(P['hx']+.6,P['hy']+5),(P['hx']-4,P['hy']+8+P['br'])],2.4,'crimson',1.6),sash(P)),top='iron',long=True,vest='steel',trim='crimson',legs='ink',boots='leather',sleeve='rust',far=(49,46),farprop=practice,near=(35,51)))
# ---- the smith at his anvil, 120 px wide
def hammerat(f): return ((52,49),(50,40),(48,35),(48,34),(60,40),(60,41),(57,42),(53,46))[f]
def hammer(P,h):
    L,f=P['L'],P['f'];a=(62,96,112,116,-4,-6,34,56)[f];r=math.radians(a);p=lambda k,o=0:(h[0]+math.cos(r)*k+math.sin(r)*o,h[1]-math.sin(r)*k+math.cos(r)*o);L.limb([p(-3),p(13)],2.6,'wood',2);L.limb([p(14,-4.6),p(14,4.6)],7,'iron',2);L.limb([p(14,4.6),p(14,5.6)],7,'steel',2.6);ball(L,h[0],h[1],2.6,2.6,'skin',None,2.2)
def anvil(P):
    L,f=P['L'],P['f'];x=79;L.part((np.abs(L.X+.5-x)<=6+(np.abs(L.Y-61)<2)*2)&(L.Y>=57)&(L.Y<=63),'wood',2-(L.X-x)*.1);L.part((np.abs(L.X+.5-x)<=4.4)&(L.Y>=53)&(L.Y<=58),'iron',2-(L.X-x)*.2);m=(L.Y>=48)&(L.Y<=53)&(L.X>=x-10+np.maximum(0,L.Y-49)*1.4)&(L.X<=x+10+np.maximum(0,51-L.Y)*1.2-(L.Y>51)*3);L.part(m,'iron',1.7+(L.Y<=49)*1.3-(L.X-x)*.03);m=(L.Y>=46)&(L.Y<=47)&(L.X>=x-9)&(L.X<=x+13);hot=2.6 if f in(4,5,6) else 2;L.part(m,'ember',hot+(np.abs(L.X-x+3)<4)*.9)
def sparks(P):
    L,f=P['L'],P['f']
    if f not in(4,5,6): return
    g=np.random.RandomState(f)
    if f==4: ball(L,75,46,4,2.6,'ember',None,3);L.a[ell(L,75,46,2.2,1.4),:3]=c('fff8d8')
    for i in range((14,12,6)[f-4]):
        a=g.rand()*3.0+.07;r=(5,10,16)[f-4]+g.rand()*8;x,y=int(75+math.cos(a)*r*1.3),int(45-math.sin(a)*r)
        if 0<=x<119 and 0<=y<FH: L.a[y,x]=(*c(('fff8d8','ffd860','ec9448')[g.randint(3)]),255)
SMITH=dict(kind='legs',w=120,head=BD,key=bald('d87838','98442c','98442c'),eyes=None,top='cream',apron='leather',vest='rust',belt='leather',legs='ink',boots='leather',sleeve='skin',near=(35,51),back=anvil,far=hammerat,farprop=hammer,late=True,hat=lambda P:([ball(P['L'],P['X']+s*6.4,P['top']+3.4,3.8,3.6,'skin',None,2-s*.2) for s in(-1,1)],bigbeard('ember')(P)))
def smith():
    F8=[];import folk
    for f in range(8):
        q=dict(SMITH);q['prop']=lambda P,h:None;im=person(q,0,f);L=Layer(120);L.a=np.array(im).astype(float);sparks(dict(L=L,f=f));F8.append(Image.fromarray(L.a.astype(np.uint8)))
    return F8
# ---- the dog
def dog(run,f):
    L=Layer();n=8 if run else 6;a=f/n*2*np.pi;X=40;by=-abs(np.sin(a))*1.4 if run else 0;br=.6 if not run and f in(2,3) else 0
    def leg(x,ph,front,b):
        hp=(x,54+by);dx=np.cos(ph)*5 if run else 0;up=max(0,-np.sin(ph))*2.6 if run else 0;ft=(x+dx,62-up);k=((hp[0]+ft[0])/2+(.8 if front else -1.6),(hp[1]+ft[1])/2);L.limb([hp,k],3.8 if not front else 3.4,'ember',b);L.limb([k,ft],2.8,'ember',b);L.limb([ft,(ft[0]+1.4,ft[1]+.4)],2.8,'cream',b)
    leg(X-6,a+np.pi*.9,False,.8);leg(X+7,a+np.pi*1.4,True,.8)
    w=np.sin(a*(1 if run else 2))*3;L.limb([(X-10,51+by),(X-14,46+by),(X-15+w*.5,40+by-abs(w)*.3)],3.4,'ember',2);L.limb([(X-15+w*.5,41+by),(X-14.6+w*.7,38.6+by)],2.4,'cream',2)
    ball(L,X-6,52+by,6,5.4,'ember',None,1.9);ball(L,X+4,52+by-br,7.4,5.8,'ember',None,2);m=(np.abs(L.X+.5-X)<=8)&(L.Y>=48+by)&(L.Y<=55+by);L.part(m,'ember',2-(L.Y-50-by)*.24);L.a[ell(L,X+1,57+by,7,2)&(L.a[...,3]>0),:3]=c('ecdcb8')
    leg(X-7,a,False,2);leg(X+6,a+np.pi*.5,True,2)
    hx,hy=X+12,43+by-br*.6;ball(L,X+9,49+by,4.4,5,'ember',None,2.1);L.limb([(X+6.6,48.6+by),(X+12,50.4+by)],2.6,'crimson',2);ball(L,X+10,52+by,1.4,1.4,'gold',None,2.8);ball(L,hx,hy,6,5.6,'ember',None,2.1);ball(L,hx+6,hy+2.4,4,2.8,'cream',None,2.4);ball(L,hx+9.4,hy+1,1.6,1.4,'black',None,1.4)
    L.limb([(hx+5,hy+4),(hx+8,hy+4)],1.1,'brown',0)
    if not run and f in(1,2,3,4): L.limb([(hx+6.4,hy+5),(hx+6.6,hy+6.4+(f%2)*.6)],2,'red',2.6)
    if not run and f==5: L.a[int(hy),int(hx+2):int(hx+4),:3]=c('4a2020')
    else: L.a[int(hy-1):int(hy+1),int(hx+2):int(hx+4),:3]=c('24141c');L.a[int(hy-1),int(hx+2),:3]=c('ffffff')
    fl=np.sin(a*2)*1.6 if run else 0;L.limb([(hx-2.6,hy-4),(hx-5,hy+.6-fl),(hx-4.4,hy+4-fl*1.4)],4,'brown',1.8);return L.done()
def row(F):
    o=Image.new("RGBA",(sum(i.width for i in F),F[0].height));x=0
    for i in F: o.paste(i,(x,0));x+=i.width
    return o
def seated200(im,n,w=FW):
    """the same people for the 200x200 frames of the fight world"""
    o=Image.new("RGBA",(200*n,200));[o.paste(im.crop((i*w,0,i*w+w,FH)),(i*200+60,48)) for i in range(n)];return o
def everything(only=None):
    import folk
    O={}
    for n,q in CAST.items(): m=8 if q.get('late') and n!='p_bard' or q.get('walk') else 6;O[n]=row([person(q,q.get('walk',0),f) for f in range(m)])
    O['p_smith']=row(smith())
    for r in(0,1): O['p_dog'+('_w' if r else '')]=row([dog(r,f) for f in range(8 if r else 6)])
    O['trainer_idle']=seated200(O['p_trainer'],6);O['npc_smith']=seated200(O['p_smith'],8,120);O['npc_merchant']=seated200(row([person(folk.CAST['merchant'],0,f) for f in range(6)]),6);return O
