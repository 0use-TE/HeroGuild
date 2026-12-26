"""The fortune tent: the back of a card, the faces, the rays behind a card that has just been turned, and the tent itself.
The faces are the deck of 1909 by Pamela Colman Smith (public domain; Wikimedia Commons, "RWS1909"), scans in art/tarot/, turned into dots by scan(): no paper, flat colours, black line.
They are twice as fine as everything else in the game: a card is 72 by 122 dots of the art, its picture file 144 by 244."""
import os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import pixelfont
import tombkit as K
from tombkit import Pic,BONE,GOLD,WOOD,ROCK,INK,ramp,hx,ell,box,cap,poly,curve,grow,blur,sheet,size
CW,CH=72,122;L,T,PW,PH=4,4,64,102          # the picture on the card
# all twenty-two, in the order and with the numbers of the deck of 1909
NAME={'fool':('0','愚者'),'magician':('I','魔术师'),'priestess':('II','女祭司'),'empress':('III','女皇'),'emperor':('IV','皇帝'),'hierophant':('V','教皇'),
      'lovers':('VI','恋人'),'chariot':('VII','战车'),'strength':('VIII','力量'),'hermit':('IX','隐者'),'wheel':('X','命运之轮'),'justice':('XI','正义'),
      'hanged':('XII','倒吊人'),'death':('XIII','死神'),'temperance':('XIV','节制'),'devil':('XV','恶魔'),'tower':('XVI','高塔'),'star':('XVII','星星'),
      'moon':('XVIII','月亮'),'sun':('XIX','太阳'),'judgement':('XX','审判'),'world':('XXI','世界')}
FACES=tuple(NAME)
RAY=dict(gold=ramp('5a2a18 a8521c e8963a ffd070 fff4c0'),rose=ramp('1c1424 3c2444 6e3a5c b0627a f0c0b8'),blue=ramp('101a38 203a6c 3a6cac 7cb8e8 e0f8ff'),red=ramp('2c0c14 6c1c24 b43a30 f08058 ffd8b0'),green=ramp('10281c 1e4c34 3c8450 88cc7c e4f8c8'),violet=ramp('1c1238 3c2470 6c48b0 b090f0 f0e4ff'))   # the light behind a card that has been turned
CJK="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def text(p,s,cx,y,c,n=12,dark=INK):
    # the same way of snapping strokes to dots as the letters of the game
    f=ImageFont.truetype(CJK,n,index=2);i=Image.new('L',(K.W,K.H));w=round(f.getlength(s));ImageDraw.Draw(i).text((cx-w//2,y),s,font=f,fill=255,anchor='ls');pixelfont.mend(i,118);m=np.array(i)>118;p.fill(np.roll(m,1,0)&~m,dark) if dark is not None else None;p.fill(m,c)
DIGIT={'0':('111','101','101','101','111'),'X':('101','101','010','101','101'),'V':('101','101','101','101','010'),'I':('1','1','1','1','1')}
def numeral(p,s,cx,y,c):
    w=sum(len(DIGIT[a][0])+1 for a in s)-1;x=cx-w//2
    for a in s:
        for j,r in enumerate(DIGIT[a]):
            for i,b in enumerate(r):
                if b=='1':p.r(x+i,y+j,1,1,c)
        x+=len(DIGIT[a][0])+1
IVORY=ramp('8c7458 c8b48c ece0c0 fcf4dc')
def star(x,y,r,k=.38,n=4,a0=-90):
    return poly([(x+np.cos(np.radians(a0+i*180/n))*(r if i%2==0 else r*k),y+np.sin(np.radians(a0+i*180/n))*(r if i%2==0 else r*k)) for i in range(n*2)])
def slab():
    """a card with cut corners"""
    X,Y=K.X,K.Y;u=np.minimum(X-1,CW-2-X);v=np.minimum(Y-1,CH-2-Y);return (u>=0)&(v>=0)&(u+v>=3)
def plate(p):
    m=slab();X,Y=K.X,K.Y;p.fill(grow(m),INK);p.fill(m,IVORY[2]);p.fill(m&~np.roll(m,1,0),IVORY[3]);p.fill(m&~np.roll(m,1,1),IVORY[3]);p.fill(m&~np.roll(m,-1,0),IVORY[1]);p.fill(m&~np.roll(m,-1,1),IVORY[1])
    p.r(L-1,T-1,PW+2,PH+2,INK);p.r(L-1,T+PH+1,PW+2,14,INK);p.r(L,T+PH+1,PW,13,IVORY[2]);p.r(L,T+PH+1,PW,1,IVORY[3])
# where the middle of the number is, in dots of the picture; none for the Fool, whose 0 comes through
NUM=dict(magician=63,priestess=60,empress=64,emperor=61,hierophant=63,lovers=62,chariot=63,strength=63,hermit=65,wheel=63,justice=66,hanged=65,death=67,temperance=57,devil=64,tower=65,star=66,moon=65,sun=66,judgement=63,world=62)
# the picture inside its black line, in parts of the scan
BOX=dict(fool=(.034,.031,.912,.869),magician=(.048,.024,.92,.871),priestess=(.07,.051,.934,.873),empress=(.072,.051,.93,.871),emperor=(.036,.037,.938,.884),
    hierophant=(.056,.026,.952,.875),lovers=(.038,.033,.95,.881),chariot=(.036,.041,.924,.874),strength=(.032,.026,.928,.892),hermit=(.064,.026,.936,.872),
    wheel=(.024,.045,.934,.883),justice=(.032,.039,.904,.88),hanged=(.048,.019,.972,.882),death=(.064,.029,.964,.88),temperance=(.042,.042,.934,.879),
    devil=(.056,.044,.902,.87),tower=(.056,.03,.95,.865),star=(.054,.029,.94,.876),moon=(.014,.034,.942,.88),sun=(.066,.052,.93,.866),
    judgement=(.052,.026,.936,.879),world=(.038,.023,.94,.869))
LINE=100   # what is darker than this in a scan is line
# the pictures are left as they were drawn in 1909; only the children in two of them get a tunic (shapes in the dots of a scan 500 wide, and the colour)
ROBE=dict(
 sun=[([(168,508),(196,493),(242,490),(252,516),(242,565),(232,614),(204,638),(164,620),(192,588),(190,545)],(232,222,200))],
 judgement=[([(203,627),(234,620),(267,627),(262,680),(264,728),(208,728),(210,680)],(168,166,156)),([(262,568),(281,568),(281,602),(263,602)],(168,166,156))])
def dress(k,im):
    for q,c in ROBE.get(k,()):
        m=Image.new('L',im.size);ImageDraw.Draw(m).polygon(q,fill=255);x=[a for a,b in q];y=[b for a,b in q];x0,x1,y0,y1=min(x),max(x),min(y),max(y);f=Image.new('RGB',im.size,c);d=ImageDraw.Draw(f)
        # shade on the right, two folds down to the hem
        d.polygon([(x0+(x1-x0)*.72,y0),(x1,y0),(x1,y1),(x0+(x1-x0)*.78,y1)],fill=tuple(int(v*.78) for v in c))
        if y1-y0>70:
            for u in(.34,.62):d.line((x0+(x1-x0)*(u+(.5-u)*.4),y0+(y1-y0)*.5,x0+(x1-x0)*u,y1),fill=(20,16,20),width=4)
        im.paste(f,(0,0),m);ImageDraw.Draw(im).line(q+q[:1],fill=(20,16,20),width=5,joint='curve')
    return im
def scan(k,ROOT,w=PW*2,h=PH*2,n=20,cut=.5,sat=1.45):
    im=Image.open(ROOT+'/HeroGuild/game/art/tarot/'+k+'.jpg').convert('RGB');W,H=im.size;im=dress(k,im);e=np.array(im.crop((int(W*.3),int(H*.955),int(W*.7),int(H*.975))),float).reshape(-1,3);paper=np.median(e,axis=0);b=BOX[k];im=im.crop((int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H))).resize((w*6,h*6),Image.LANCZOS)
    a=np.array(im.filter(ImageFilter.GaussianBlur(1.2)),float);a=np.clip(a/paper*[252,249,241],0,255);lum=a@[.3,.59,.11]
    dark=np.clip((138-lum)/68,0,1);ink=dark.reshape(h,6,w,6).mean((1,3))
    # colours without the lines and without the grain of the print
    s=np.where((lum<LINE)[...,None],0,a);m=(lum>=LINE)*255.
    def blur(x,r):return np.array(Image.fromarray(x.astype(np.uint8)).filter(ImageFilter.BoxBlur(r)),float)
    f=np.stack([blur(s[...,i],5) for i in range(3)],-1)/np.maximum(blur(m,5)/255,.02)[...,None];solid=blur(m,5)<30
    f=f.reshape(h,6,w,6,3).mean((1,3));solid=solid.reshape(h,6,w,6).mean((1,3))>.5
    g=f.mean(-1,keepdims=True);f=np.clip(g+(f-g)*sat,0,255);lo,hi=62,250;f=np.clip((f-lo)/(hi-lo),0,1)**.95*225+30
    y=np.clip((f[...,:2].min(-1)-f[...,2]-90)/90,0,1)[...,None];f=f*(1-y)+np.minimum(f,[250,212,52])*y+np.array([0,0,34])*y  # the yellow of the print, not of a lamp
    q=Image.fromarray(f.clip(0,255).astype(np.uint8)).quantize(n,method=Image.MEDIANCUT,kmeans=6,dither=0)
    idx=np.array(q);P=np.array(q.getpalette()[:n*3],float).reshape(-1,3);n=len(P)
    # colours that are nearly the same become one: no blotches in the sky
    C=np.bincount(idx.ravel(),minlength=n)
    for i in np.argsort(C):
        d=np.sqrt((((P-P[i])*[1,1.2,.7])**2).sum(1));d[i]=1e9;d[C==0]=1e9;j=d.argmin()
        if d[j]<27:idx[idx==i]=j;C[j]+=C[i];C[i]=0
    # lone dots take the colour around them
    for _ in range(2):
        c=np.stack([sum(np.roll(np.roll(idx==i,y,0),x,1) for x in(-1,0,1) for y in(-1,0,1)) for i in range(n)],-1);best=c.argmax(-1);own=np.take_along_axis(c,idx[...,None],-1)[...,0];idx=np.where(own<=3,best,idx)
    o=P[idx];K=np.array([26,20,32.])
    o=np.where((ink>cut)[...,None],K,np.where((ink>cut*.62)[...,None],o*.55+K*.45,o));o[solid]=K
    if k in NUM:   # the number is too thin to come through: set again, dot by dot
        q=[DIGIT[v] for v in NAME[k][0]];wide=sum(len(v[0])+1 for v in q)*2-2;x=NUM[k]-wide//2;y=4 if k=='death' else 3
        # on the colour that is there already; on black it is written in white
        z=np.s_[y-2:y+12,x-3:x+wide+3];c=o[z].reshape(-1,3);light=c[c@[.3,.59,.11]>75];dark=len(light)<len(c)*.42 or k=='death';o[z]=K if dark else max((tuple(v) for v in light),key=[tuple(v) for v in light].count);paint=(252,244,226) if dark else K
        for v in q:
            for j,row in enumerate(v):
                for i,b_ in enumerate(row):
                    if b_=='1':o[y+j*2:y+j*2+2,x+i*2:x+i*2+2]=paint
            x+=len(v[0])*2+2
    return Image.fromarray(o.clip(0,255).astype(np.uint8))
def frame(p,k):text(p,NAME[k][1],CW//2,T+PH+12,'4c1820',12,None)
def back(p,_=0):
    """a night blue cloth with crossed lines, a sun and a moon in one ring: turned round it is still the same card"""
    plate(p);X,Y=K.X,K.Y;w=box(4,4,CW-8,CH-8);p.fill(grow(w),INK);C=ramp('101a3c 1c2c5c 2c4480 4c6cac');p.fill(w,C[1]);p.fill(w&((X+Y)%8==0),C[2]);p.fill(w&((X-Y)%8==0),C[2]);p.fill(w&((X+Y)%8==0)&((X-Y)%8==0),'e8c060')
    e=box(6,6,CW-12,CH-12)&~box(7,7,CW-14,CH-14);p.fill(e,'e8c060')
    cx,cy=35.5,60.5;p.fill(ell(cx,cy,25,25),INK);p.fill(ell(cx,cy,24,24),'e8c060');p.fill(ell(cx,cy,22.6,22.6),C[0]);p.fill(star(cx,cy,21,.5,16),'a87830');p.fill(star(cx,cy,21,.36,8),'f0d078');p.fill(ell(cx,cy,11.4,11.4),INK);p.fill(ell(cx,cy,10.4,10.4),'f8e8a8')
    m=ell(cx,cy,10.4,10.4)&~ell(cx+4.4,cy-2.4,9,9);p.fill(m,'e8b848');p.r(33,57,3,1,'7c4c20');p.r(39,57,3,1,'7c4c20');p.r(37,59,1,4,'c89038');p.r(35,65,5,1,'7c4c20')
    for y in(20,101):
        p.fill(ell(cx,y,7.4,7.4),INK);p.fill(ell(cx,y,6.4,6.4),'fcf4dc');p.fill(ell(cx+2.4,y-(1 if y<60 else -1),5.4,5.4),C[1])
    for x in(13,58):
        for y in(13,30,91,108):p.fill(star(x,y,4,.3),'f0d078')
def rays(p,i,k):
    """twelve beams, turning by a sixth of the way to the next one in every picture"""
    C=RAY[k];X,Y=K.X,K.Y;r=np.hypot(X-99.5,Y-99.5);a=(np.degrees(np.arctan2(Y-99.5,X-99.5))+i*30/6)%30;b=(np.degrees(np.arctan2(Y-99.5,X-99.5))+i*30/6)%60<30
    for e,f,c in((99,82,C[1]),(88,72,C[2]),(76,62,C[3])):p.fill((a<13)&(r<np.where(b,e,f)),c)
def candles(p,x,y,n=3):
    for i in range(n):
        a=x+(i-n//2)*5;h=[5,8,4][i%3];p.r(a-2,y-h-1,4,h+2,INK);p.r(a-1,y-h,2,h,'d9d1c2');p.r(a,y-h,1,h,'948b8a');p.r(a-1,y-h-4,2,3,'ffb23c');p.r(a-1,y-h-3,1,2,'fff4b8')
def tent(p,_=0):
    X,Y=K.X,K.Y;C=ramp('120a1e 20122e 341c42 50285a 743c74');D=ramp('2a1026 4a1a38 74284a a03c5c cc6474');q=p.q
    p.k[:]=True
    # the far cloth in folds, with small gold stars sewn on
    f=np.sin(X/9+np.sin(Y/50))+.4*np.sin(X/4);p.a[:]=C[np.clip((1.2+f*.8).astype(int),0,2)]
    for _ in range(34):
        x,y=int(q.integers(20,300)),int(q.integers(30,112));p.r(x,y,1,1,'c98a30')
        if q.random()<.3:
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):p.r(x+a,y+b,1,1,'74402f')
    # curtains drawn to both sides
    for s in(0,1):
        x=X if s==0 else 319-X;edge=62-26*np.clip((Y-20)/80.,0,1)**1.4+30*np.clip((Y-100)/80.,0,1)**1.3;m=x<edge;p.fill(grow(m),INK);v=np.sin((x/np.maximum(edge,1))*17+s);p.a[m]=D[np.clip((1.6+v*1.5-x/90).astype(int),0,4)][m]
        t=m&(abs(Y-100-(.16*(edge-x)))<4);p.fill(t,GOLD[2]);p.fill(t&(abs(Y-98-(.16*(edge-x)))<1.2),GOLD[4])
        for j in range(3):
            bx=(27+j*3) if s==0 else 319-(27+j*3);p.r(bx,106,2,14-j*2,GOLD[2]);p.r(bx,106,1,12-j*2,GOLD[3])
    # the scalloped top
    m=Y<15+7*abs(np.sin(X/320*np.pi*8));p.fill(grow(m),INK);p.a[m]=D[np.clip(1+((X/20).astype(int)%2)*1+(Y<5),0,4)][m];r=grow(m)&~m;e=np.roll(m,-0,0)&~np.roll(m,-3,0);p.fill(m&~np.roll(m,-3,0),GOLD[2]);p.fill(m&~np.roll(m,-1,0),GOLD[4])
    for x in range(20,320,40):p.solid(ell(x,26,3.4,3.4),GOLD,3,speck=0)
    # the round table
    m=ell(160,150,128,20)|(box(32,150,257,40)&(abs(X-160)<128-(Y-150)*.12));p.fill(grow(m),INK);v=np.sin(X/7.)+.5*np.sin(X/3.3);p.a[m]=ramp('1a1236 2a1c54 3e2c78 5a44a0')[np.clip((1.3+v*.8).astype(int),0,3)][m]
    t=ell(160,148,128,18);p.fill(t,'3e2c78');p.fill(t&ell(160,146,118,14),'4c3890');o=(abs(np.hypot((X-160)/118,(Y-147)/14)-.93)<.022);p.fill(o,GOLD[2]);h=(abs(np.hypot((X-160)/128,(Y-149)/19)-.985)<.03)&(Y>149);p.fill(h,GOLD[2])
    for x in range(40,284,12):
        y=149+19*np.sqrt(max(0,1-((x-160)/128)**2));p.r(x,round(y)+1,2,5,GOLD[2]);p.r(x,round(y)+1,1,4,GOLD[4])
    k=p.k.copy();p.light((.62,.58,.74),[(58,118,86,70,'ffa050',.85),(262,118,86,70,'ffa050',.85),(160,90,120,90,'b070ff',.42)]);p.k=k
    for x,n in((58,5),(262,5)):
        p.solid(box(x-14,141,29,4),GOLD,3,speck=0);candles(p,x,141,n)
def everything(ROOT):
    O={};S=lambda w,h,n,f,c=8:sheet(w,h,n,f,c,bg=None)
    O['ta_back']=S(CW,CH,1,back).convert('RGBA').resize((CW*2,CH*2),0)
    def face(k):
        def f(p,_):plate(p);frame(p,k)
        o=S(CW,CH,1,f).convert('RGBA').resize((CW*2,CH*2),0);o.paste(scan(k,ROOT),(L*2,T*2));return o
    for k in FACES:
        O['ta_'+k]=face(k)
    for k in RAY:O['ta_r_'+k]=S(200,200,6,lambda p,i:rays(p,i,k),6)
    O['ta_tent']=S(320,180,1,tent);size(320,180);return O
