from kit import *
import os,cast
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def people(root,tab):
    """standing onlookers taken straight from the pack so the scale can never drift"""
    def g(n,f=0,flip=False,town=False):
        b=f"{root}/NewAnimations/Townsfolk" if town else f"{root}/BaseAsset/Characters(100x100 split)"
        im=Image.open(f"{b}/{n}/{n}/{n}_Idle.png").convert("RGBA").crop((f*100,0,f*100+100,100));return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return g
def stamp(s,im,x,y,tone=None):
    a=np.array(im)
    if tone is not None:
        g=a[...,:3].mean(-1,keepdims=True)/255;t=np.array(hx(tone),float);a[...,:3]=np.clip((.35+g*1.25)*t,0,255).astype(np.uint8)
    im=Image.fromarray(a);s.im.paste(im,(int(x)-50,int(y)-56),im)
# ================================================================ guild hall, 320 wide. floor meets wall at y=98
def guild(g):
    s=Set(320,seed=11);W='7d4e36'
    s.boards(0,0,320,98,sc(W,.9),7)
    # upper gallery behind a rail, left and right
    for x0,x1 in((0,118),(212,320)):
        s.boards(x0,14,x1-x0,38,sc(W,.62),6)
        for x in range(x0+10,x1-14,36):
            if (x//36)%2: s.glassw(x,22,12,16,('86a8c8','b8d4e4'))
            else: s.r(x,24,14,28,'2e1a14');s.r(x+1,25,12,27,sc(W,.72));s.r(x+3,28,3,8,sc(W,.55));s.r(x+8,28,3,8,sc(W,.55));s.p(x+11,39,'ddb75f')
        for x in range(x0+28,x1-6,36): s.lantern(x,24)
    fl=lambda im,f:im.transpose(Image.FLIP_LEFT_RIGHT) if f else im
    for im,x in((fl(cast.witch(ROOT,"Idle",0),0),40),(g("Village Woman",0,1,True),70),(cast.elf(ROOT,"Idle",0),104),(cast.veteran(0),228),(g("Merchant",0,1,True),262),(g("Villager",0,1,True),297)): stamp(s,im,x,53,'a89a98')   # today's adventurers, never the eight
    for x0,x1 in((0,118),(212,320)):
        s.beam(x0,53,x1-x0,5);s.r(x0,43,x1-x0,1,'b07a4e');s.r(x0,44,x1-x0,1,'4a2c20')
        for x in range(x0+1,x1,4): s.r(x,45,1,8,'8a5838');s.p(x+1,48,'5a3626')
        s.r(x0,58,x1-x0,3,sc(W,.35))                                                     # shadow under the gallery
    # tall middle bay: arched window, banner, rafters
    s.stones(118,0,94,98,'7a7076',5,(7,12))
    cx=165;s.d.pieslice((cx-19,8,cx+19,46),180,360,fill=hx('3a2a2a'));s.r(cx-19,27,39,31,'3a2a2a')
    s.d.pieslice((cx-17,10,cx+17,44),180,360,fill=hx('ffeebc'));s.r(cx-17,27,35,29,'ffeebc');s.ed.pieslice((cx-17,10,cx+17,44),180,360,fill=255);s.ed.rectangle((cx-17,27,cx+17,55),fill=255)
    A=np.array(s.im);E=np.array(s.e);Y,X=np.mgrid[0:135,0:320];m=(E>0)&(abs(X-cx)<=17)&(Y>=10)&(Y<56)
    A[m&((X+Y)%6==0)]=hx('e8c878');A[m&((X-Y)%6==0)]=hx('e8c878');A[m&(Y>40)&((X*3+Y*5)%11<3)]=hx('bfe0e8');A[m&(abs(X-cx)==6)]=hx('4a3432');A[m&((Y==27)|(Y==42))]=hx('4a3432');s.im.paste(Image.fromarray(A))
    s.r(cx-22,58,45,2,'9a9098');s.r(cx-22,60,45,1,'4a4048')
    for x in(116,210): s.beam(x,0,6,98,'6a4430');s.r(x-1,51,8,2,'8a5c3e');s.r(x-1,94,8,4,'4a2e20')
    for x in(124,196): s.banner(x,14,10,28,'8c3440' if x<150 else '3a5c98')
    for x in(38,76,252,290): s.beam(x,58,4,40)
    # quest board: the heart of the hall. about two people wide, sheets the size of a hand
    s.r(141,66,50,29,'2e1a14');s.r(142,67,48,27,'a87a4c');s.r(142,67,48,1,'c89a68');s.r(143,95,2,3,'3a2218');s.r(187,95,2,3,'3a2218');s.r(139,64,54,2,'6a4430');s.r(139,64,54,1,'a87450')
    for _ in range(38):
        x,y=s.q.randrange(143,185),s.q.randrange(68,88);w,h=s.q.randint(3,5),s.q.randint(4,6);c=s.q.choice(('f0e4c4','e4d0a0','f8f2e0','d8c090'));s.r(x+1,y+1,w,h,'7a5636');s.r(x,y,w,h,c);s.p(x+w//2,y,'c0443c')
        for k in range(2,h-1,2): s.r(x+1,y+k,w-2,1,'9a8464')
    # entrance on the left: double door one and a half people tall
    s.r(8,69,24,29,'2e1a14');s.d.pieslice((8,62,31,80),180,360,fill=hx('2e1a14'));s.d.pieslice((9,63,30,80),180,360,fill=hx('8a5838'));s.r(9,72,22,26,'8a5838')
    for x in(12,16,23,27): s.r(x,66,1,32,'6a4028')
    s.r(19,64,2,34,'2e1a14');s.r(9,76,22,1,'3a3a48');s.r(9,90,22,1,'3a3a48');s.p(18,84,'f0c060');s.p(21,84,'f0c060')
    # hearth
    s.stones(46,62,28,36,'82767a',4,(5,8));s.r(43,68,34,2,'9a8c90');s.r(43,70,34,1,'4a4048');s.r(51,78,18,20,'1c1014');s.d.pieslice((51,73,68,86),180,360,fill=hx('1c1014'))
    s.r(53,95,14,2,'5a3a2a');s.r(55,93,10,2,'7a4a30');s.r(49,64,3,4,'c8a060');s.r(66,64,3,4,'c8a060');s.r(56,59,8,8,'8a8a98');s.r(57,60,6,6,'c94f4a');s.p(60,61,'f0d890');s.r(59,62,3,1,'f0d890')      # shield over the mantel
    s.lights+=[(60,90,46,(1,.55,.22),1.0),(60,100,60,(1,.5,.2),.45,1.6)]
    # weapon rack and maps
    s.r(82,72,30,1,'5a3826');s.r(82,92,30,1,'5a3826')
    for k,x in enumerate(range(84,111,5)): s.r(x,74,1,20,'c8d0d8' if k%2 else '8a5838');s.r(x-1,(89 if k%2 else 74),3,1,'ddb75f' if k%2 else 'c8d0d8');s.p(x,73,'eef4f8')
    # bar side: shelves of real-size bottles, kegs, counter comes separately
    s.r(216,62,34,34,'3a2018');s.boards(217,63,32,32,sc(W,.55),5);s.r(258,62,32,34,'3a2018');s.boards(259,63,30,32,sc(W,.55),5)
    for y in(70,78,86): s.shelf(217,y,32);s.shelf(259,y,30)
    for x,y in((296,97),(306,97),(301,88)): s.d.ellipse((x,y-9,x+9,y),fill=hx('5a3826'));s.d.ellipse((x+1,y-8,x+8,y-1),fill=hx('a06c44'));s.r(x+4,y-6,1,4,'6a4028');s.p(x+4,y-3,'ddb75f')
    s.floor(98,'94613f')
    s.d.polygon([(136,104),(204,104),(214,124),(124,124)],fill=hx('7a2e38'));s.d.polygon([(139,105),(201,105),(210,123),(129,123)],fill=hx('9c3f46'))         # woven rug
    for k in range(131,209,7): s.r(k,114,3,1,'ddb75f');s.r(k+3,111,2,1,'5a2430');s.r(k+3,117,2,1,'5a2430')
    s.ln((139,105),(129,123),'ddb75f');s.ln((201,105),(210,123),'ddb75f')
    s.barrel(300,107)
    ov=1+beamfield(320,135,[(148,166,28,110,150,134,.55),(168,182,28,160,206,134,.5)])
    lit=s.bake((.50,.44,.50),[(165,40,70,(1,.9,.66),.75),(232,52,60,(1,.72,.42),.5),(100,34,58,(1,.72,.42),.55),(232,34,58,(1,.72,.42),.55),(165,120,90,(1,.84,.6),.3)],over=ov)
    return lit
def counter():
    s=Set(66,11,'ff00ff');c='a0683f';s.r(0,1,66,10,'2e1a14');s.r(1,3,64,7,c);s.r(0,0,66,2,'d49a64');s.r(0,0,66,1,'f0c08c');s.r(1,2,64,1,'5a3624')
    for x in range(3,62,10): s.r(x,4,8,6,sc(c,.62));s.r(x+1,5,6,4,sc(c,1.08));s.r(x+1,5,6,1,sc(c,1.3))
    return s.im
def table(seed):
    s=Set(28,16,'ff00ff',seed=seed);s.q.random();y=16;c='9c643e';s.r(3,y-6,2,6,sc(c,.5));s.r(23,y-6,2,6,sc(c,.5));s.r(1,y-8,26,2,c);s.r(1,y-8,26,1,sc(c,1.35));s.r(1,y-6,26,1,sc(c,.45))
    for a in(3,20): s.r(a,y-11,3,3,'d8b070');s.r(a,y-11,3,1,'fff4dc');s.p(a+3,y-10,'a07c48')
    s.r(8,y-9,5,1,'d8d4cc');s.r(9,y-10,3,1,'c0703c');s.r(16,y-9,2,1,'eee2c4')
    return s.im
def chandelier():
    s=Set(38,24,'ff00ff');s.r(19,0,1,8,'3a3440')
    for x in(3,35): s.ln((19,7),(x,15),'3a3440')
    s.d.ellipse((1,13,37,19),outline=hx('3a2820'));s.d.ellipse((1,14,37,20),outline=hx('8a5c3e'))
    for x in(2,9,19,29,36): s.r(x,12+(2 if x in(9,29) else 1 if x in(2,36) else 6),1,3,'efe2c0')
    return s.im
# ================================================================ cathedral, 260 wide
def church(g,mode):
    s=Set(260,seed=5);c='6a6c94'
    s.stones(0,0,260,100,sc(c,.72),5,(8,13));cx=130
    def lancet(x,y,w,h,seed,big=False):
        q=random.Random(seed);R=w//2
        for o,k in((3,'8a8cb4'),(1,'26263e')): s.d.pieslice((x-R-o,y-o,x+R+o,y+2*R+o),180,360,fill=hx(k));s.r(x-R-o,y+R,2*(R+o)+1,h-R+o,k)
        m=Image.new("L",s.im.size);md=ImageDraw.Draw(m);md.pieslice((x-R,y,x+R,y+2*R),180,360,fill=255);md.rectangle((x-R,y+R,x+R,y+h),fill=255)
        G=Image.new("RGB",s.im.size,hx('26263e'));gd=ImageDraw.Draw(G);pal=('3f6fc4','5a90dc','86bcf0','6a5cc0','4a4aa8')
        for yy in range(y-2,y+h+4,4):
            for xx in range(x-R-3,x+R+4,4):
                k=q.choice(pal) if q.random()<.84 else q.choice(('d8586a','eebc58','5ab49a'));gd.polygon([(xx+2,yy),(xx+4,yy+2),(xx+2,yy+4),(xx,yy+2)],fill=hx(k));gd.point((xx,yy),fill=sc(k,.7))
        if big:                                                                       # the old hero raising a sword before the moon
            gd.ellipse((x-13,y+7,x+13,y+33),fill=hx('eebc58'));gd.ellipse((x-12,y+8,x+12,y+32),fill=hx('fff0c0'));gd.ellipse((x-7,y+12,x+1,y+20),fill=hx('f0d898'));gd.ellipse((x+2,y+22,x+7,y+27),fill=hx('f0d898'))
            H=[(x,y+27,3,4,'f0c8a8'),(x-1,y+26,5,2,'c0443c'),(x-2,y+31,7,10,'3a5c98'),(x-4,y+33,3,16,'b03a44'),(x-5,y+40,3,12,'d8586a'),(x-1,y+41,2,11,'8a8cb4'),(x+2,y+41,2,11,'8a8cb4'),(x+5,y+26,2,6,'f0c8a8')]
            for a,b,w_,h_,k in H: gd.rectangle((a-1,b,a+w_-2,b+h_-1),fill=hx(k))
            gd.rectangle((x+5,y+8,x+6,y+25),fill=hx('ffffff'));gd.rectangle((x+3,y+25,x+8,y+25),fill=hx('eebc58'))
            for k in range(8): a=k*math.pi/4+.39;px,py=x+a*0+math.cos(a)*(R-4),y+20+math.sin(a)*(R-3);gd.rectangle((px-1,py-1,px+1,py+1),fill=hx('bfe8ff'))   # eight stones
            gd.rectangle((x-R,y+h-8,x+R,y+h-8),fill=hx('26263e'))
            for k in range(x-R+1,x+R,4): gd.rectangle((k,y+h-7,k+2,y+h),fill=hx(q.choice(('eebc58','d8586a','5ab49a'))))
        s.im.paste(G,(0,0),m);s.e.paste(255,(0,0),m)
        s.r(x-R-4,y+h+2,2*R+9,2,'8a8cb4');s.r(x-R-4,y+h+4,2*R+9,1,'34345a')
    lancet(cx,4,34,62,3,True)
    for i,x in enumerate((93,167)): lancet(x,20,16,42,20+i)
    for i,x in enumerate((52,208)): lancet(x,24,14,38,30+i)
    # rib vault and arcade
    for a,b in((-14,72),(72,109),(151,188),(188,274)):
        m=(a+b)//2;w=(b-a)//2
        for t in range(0,181,2):
            X=m+w*math.cos(math.radians(t));Y=22-20*math.sin(math.radians(t));s.r(int(X)-1,int(Y),3,3,'9092ba');s.p(int(X),int(Y)+3,'34345a')
    names=["Soldier","Archer","Priest","Wizard","Knight Templar","Armored Axeman","Hero","Lancer"]                        # the eight, in stone
    for k,x in enumerate((22,41,59,91,169,201,219,238)):
        s.r(x-8,72,17,24,'3c3c62');s.d.pieslice((x-8,64,x+8,80),180,360,fill=hx('3c3c62'));s.r(x-6,92,13,6,'8a8cb4');s.r(x-7,91,15,1,'b8bada');s.r(x-6,97,13,1,'44466e');st=cast.gild(g('Swordsman')) if names[k]=='Hero' else g(names[k]);stamp(s,st.transpose(Image.FLIP_LEFT_RIGHT) if x>cx else st,x,91,'9a9cc0')
    for x in(8,73,109,151,187,252):
        q=x in(109,151);w=8 if q else 7;s.r(x-w//2,14,w,86,'7c7ea8');s.r(x-w//2,14,2,86,'a6a8d0');s.r(x+w//2-2,14,2,86,'52547e')
        for k in(-1,): s.r(x+k,16,1,82,'6a6c94')
        for y,b in((12,3),(14,2),(95,2),(97,3)): s.r(x-w//2-b,y,w+2*b,2,'a6a8d0');s.r(x-w//2-b,y+1,w+2*b,1,'5a5c88')
        if not q: s.banner(x-3,34,7,26,'8c3440')
    # floor: marble in perspective, long carpet and altar steps
    s.r(0,100,260,35,'5a5c84')
    ys=[100,103,107,112,118,126,135]
    for r in range(6):
        for k in range(-16,17):
            f=lambda y,k:cx+k*(9+(y-100)*.42);a,b=ys[r],ys[r+1]
            s.poly([(f(a,k),a),(f(a,k+1),a),(f(b,k+1),b),(f(b,k),b)],sc('5c5e88' if (k+r)%2 else '787aa6',1+s.q.uniform(-.06,.06)))
        s.r(0,ys[r],260,1,'4a4c74')
    s.poly([(114,100),(146,100),(172,135),(88,135)],'8c2f3f');s.poly([(117,100),(143,100),(167,135),(93,135)],'b23f4b')
    for y in range(102,135,6): w=13+(y-100)*.7;s.r(int(cx-w),y,int(2*w),1,'a03843')
    s.ln((115,100),(90,134),'ddb75f');s.ln((145,100),(170,134),'ddb75f')
    for k,(w,y) in enumerate(((52,97),(44,94),(36,91))): s.r(cx-w//2,y,w,4,('7c7ea8','8e90ba','a2a4cc')[k]);s.r(cx-w//2,y,w,1,'c8cae8');s.r(cx-w//2,y+3,w,1,'4a4c74')
    s.r(cx-9,82,19,9,'b8bada');s.r(cx-11,81,23,2,'dcdef4');s.r(cx-9,83,19,1,'6a6c94');s.r(cx-6,85,13,5,'8c2f3f');s.p(cx,87,'ddb75f');s.r(cx-1,86,3,1,'ddb75f')
    # pews at the edges, half sunk in shadow
    for x in(0,24,196,220,244):
        for y in(112,124): s.shade(x+9,y+1,12);s.r(x,y-9,19,2,'8a5838');s.r(x,y-9,19,1,'b07a50');s.r(x,y-7,19,4,'5c3828');s.r(x,y-4,19,2,'7a4c34');s.r(x+1,y-2,2,3,'3a2218');s.r(x+16,y-2,2,3,'3a2218')
    on=mode=='lit'
    pts=[(cx-20,94),(cx-17,91),(cx-14,91),(cx+14,91),(cx+17,91),(cx+20,94),(cx-23,97),(cx+23,97),(cx-26,97),(cx+26,97)]
    for x,y in pts: s.candle(x,y,False)
    for x in(84,176,101,159):                                                         # candle stands, chest high
        s.shade(x,104,5);s.r(x,91,1,13,'c99a4b');s.r(x-2,103,5,1,'c99a4b');s.r(x-3,91,7,1,'ddb75f')
        for k in(-3,0,3): s.candle(x+k,91,False)
    if on: L=[(cx-18,90,34,(1,.66,.34),.8),(cx+18,90,34,(1,.66,.34),.8),(84,90,30,(1,.66,.34),.75),(176,90,30,(1,.66,.34),.75),(cx,112,60,(1,.72,.46),.35)]
    else: L=[]
    ov=1+beamfield(260,135,[(118,142,34,92,150,134,.75),(48,58,30,70,92,120,.35),(202,212,30,170,192,120,.35)])
    amb=(.42,.44,.66) if on else (.40,.20,.30) if mode=='red' else (.40,.42,.66)
    im=s.bake(amb,L+([(cx,40,66,(.62,.74,1),.55)] if mode!='red' else [(cx,40,60,(1,.35,.42),.6),(168,104,80,(1,.16,.16),.75)]),over=ov)
    if mode=='red':                                                                 # moonlight behind the glass turns to blood
        a=np.array(im).astype(float);E=np.array(s.e)>0;g_=a.mean(-1);t=np.stack([g_*1.25+30,g_*.38,g_*.46],-1);a[E]=(a[E]*.25+t[E]*.75);im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    return im
# ================================================================ town, 440 wide. street starts at y=100
def cloud(s,x,y,w,c=('fffaf0','f2e6d8','dcd4d8')):
    for k in range(w//5):
        a=x+s.q.uniform(-w/2,w/2);r=s.q.uniform(3,7)*(1-abs(a-x)/w);s.d.ellipse((a-r*1.7,y-r*1.3,a+r*1.7,y+r*.5),fill=hx(c[1]))
    for k in range(w//4):
        a=x+s.q.uniform(-w/2.4,w/2.4);r=s.q.uniform(2,6)*(1-abs(a-x)/w);s.d.ellipse((a-r*1.5,y-r*1.5-1,a+r*1.5,y-r*.2),fill=hx(c[0]))
    s.r(int(x-w/2),int(y+2),w,1,c[2])
def mountains(s,base,h,c,snow,step=(26,50)):
    x=-20
    while x<s.w+20:
        w=s.q.randint(*step);H=s.q.randint(int(h*.55),h);L=R=0;peak=x+w//2
        for y in range(base-H,base):
            t=y-(base-H);L+=s.q.choice((0,1,1,1.4));R+=s.q.choice((0,1,1,1.4));k=t/H
            s.r(int(peak-L),y,int(L)+1,1,mixc(sc(snow,1.05),c,min(1,k*3.2+s.q.uniform(-.25,.25)) if k*3.2>.35 else 0));s.r(peak,y,int(R)+1,1,mixc(sc(snow,.8),sc(c,.8),min(1,k*3.2+s.q.uniform(-.25,.25)) if k*3.2>.35 else 0))
        x+=int(w*.6)
def roof(s,x,y,w,h,c,over=4):
    """tiled roof seen from the front; y is the eave"""
    for i in range(h):
        a=x-over+int(i*.55);b=x+w+over-int(i*.55);yy=y-i
        for px in range(a,b):
            k=(px+(i//3%2)*2)%4;f=1.0+(.14 if i%3==2 else -.0)-(.2 if i%3==0 else 0)-(.12 if k==0 else 0);s.p(px,yy,sc(c,f*(1.06-.16*(px-a)/max(1,b-a))+((px*7+i*13)%17==0)*.12))
    s.r(x-over,y,w+2*over,1,sc(c,.45));t=y-h;a=x-over+int(h*.55);s.r(a-1,t,x+w+over-int(h*.55)-a+2,2,sc(c,1.3));s.r(a-1,t+2,x+w+over-int(h*.55)-a+2,1,sc(c,.6))
def house(s,x,w,wall,rf,base=100,h1=21,h2=17,door=None,seed=0,ivy=False,sign=None):
    q=s.q;T='6a4430'
    s.stones(x,base-5,w,5,'8a8088',3,(4,7))
    y=base-h1;s.r(x,y,w,h1-5,wall);s.r(x+w-4,y,4,h1-5,sc(wall,.84))
    for _ in range(w//3): s.p(x+q.randrange(w),y+q.randrange(h1-5),sc(wall,q.choice((.9,1.06))))
    y2=y-h2;s.r(x-2,y2,w+4,h2,sc(wall,1.04));s.r(x+w-3,y2,5,h2,sc(wall,.86));s.r(x-2,y,w+4,2,T);s.r(x-2,y,w+4,1,sc(T,1.4));s.r(x,y+2,w,2,sc(wall,.66))              # upper floor juts out
    for a in range(x-2,x+w+2,max(9,w//4)): s.r(a,y2,2,h2,T);s.r(a,y2,1,h2,sc(T,1.3))
    s.r(x+w,y2,2,h2,T)
    for a in range(x-2,x+w-8,max(9,w//4)*2): s.ln((a+2,y-1),(a+max(9,w//4)-1,y2+1),T)
    def win(a,b,lit=False,box=True):
        s.r(a-1,b-1,8,8,sc(T,.6));s.r(a,b,6,6,'ffdf96' if lit else '6a8cb0',lit);s.r(a,b,3,2,'fff2c8' if lit else 'b4d4e8',lit);s.r(a+3,b,1,6,sc(T,.8));s.r(a,b+3,6,1,sc(T,.8));s.r(a-4,b-1,3,8,'4f7a5e' if seed%2 else '9c4a42');s.r(a+7,b-1,3,8,'4f7a5e' if seed%2 else '9c4a42');s.r(a-4,b+2,3,1,'34523e' if seed%2 else '6c302c');s.r(a+7,b+2,3,1,'34523e' if seed%2 else '6c302c')
        if box:
            s.r(a-2,b+7,10,2,'7a4a30')
            for k in range(9): s.p(a-2+k,b+6-(k%3==1),q.choice(('5f9a4c','7ab05c','e06070','f4c860','f0f0f0','e06070')))
    n=max(1,w//22)
    for k in range(n): win(x+(k*2+1)*w//(2*n)-3,y2+5,(k+seed)%3==0)
    dx=x+w//2-6 if door is None else x+door;s.r(dx-1,base-25+4,14,21,sc(T,.55));s.r(dx,base-20,12,20,'7a4c34');s.r(dx,base-20,12,1,'a87450')
    for k in(3,6,9): s.r(dx+k,base-19,1,18,'5c3626')
    s.p(dx+10,base-10,'f0c860');s.r(dx-2,base-1,16,1,'a8a0a4')
    for a in((x+4,) if dx-x>16 else ())+((x+w-11,) if x+w-dx>26 else ()): win(a,y+5,False,True)
    H=max(14,min(24,w//2+2));cxh=x+w*3//4;s.stones(cxh,y2-H-5,7,14,'8a6a62',3,(3,5));s.r(cxh-1,y2-H-6,9,2,'a88a80')
    roof(s,x-2,y2,w+4,H,rf)
    if w>34: a=x+w//3;s.r(a-1,y2-14,12,10,sc(T,.6));s.r(a,y2-13,10,9,sc(wall,.95));s.r(a+3,y2-10,4,4,'ffdf96',True);[s.r(a-2+k,y2-14-k,14-2*k,1,sc(rf,1.15-.06*k)) for k in range(6)]
    if ivy:
        for _ in range(90): a=int(abs(q.gauss(0,1))*5);b=q.randrange(h1+h2-4);s.p(x-2+a,base-3-b,q.choice(('4a7a44','5f9650','3a6238')))
    if sign: s.r(x+w,y+4,9,1,'3a3440');s.r(x+w+2,y+6,8,7,'5a3826');s.r(x+w+3,y+7,6,5,'e8c890');sign(s,x+w+3,y+7)
def cobble(s,y0,c,seed=3):
    q=random.Random(seed);s.r(0,y0,s.w,s.h-y0,sc(c,.72));y=y0;n=0
    while y<s.h:
        h=2+(y-y0)//9;a=-q.randrange(6)
        while a<s.w: w=h+q.randint(2,4);t=sc(c,q.uniform(.86,1.1));s.r(a,y,w-1,h-(h>2),t);s.r(a,y,max(1,w-2),1,sc(t,1.13));a+=w
        y+=h;n+=1
def town(g):
    s=Set(440,seed=21);s.r(0,76,440,28,'86aa88');s.grad(0,78,('5c9cd0','84bcdc','b4d8dc','f0e4c4'))
    for x,y,w in((30,20,44),(118,32,30),(196,14,40),(300,24,50),(392,16,36),(430,40,26)): cloud(s,x,y,w)
    mountains(s,84,38,'8aa8c0','eef4f4');s.r(0,84,440,18,'7fa888');s.leaves(220,88,460,20,'7fa888',2600,1.15)
    cx=208                                                                          # the guild keep, far away on its hill
    for r in range(26): s.r(cx-34-r*2,58+r,68+r*4,1,mixc('8fb48a','7fa888',r/26))
    s.leaves(cx,72,110,22,'7aa47c',500,1.2)
    for x,w,h in((cx-22,9,20),(cx+13,9,22),(cx-13,26,16),(cx-5,11,36)):
        s.r(x,60-h,w,h+2,'cfc0ae');s.r(x+w-3,60-h,3,h+2,'a8988c');s.r(x,60-h,1,h,'e8dccc')
        if w<20: [s.r(x-1+k//2,60-h-k,w+2-(k//2)*2,1,sc('5a78a8',1.1-.02*k)) for k in range(int(w*1.1)+1)]
        else: [s.r(k,60-h-2,2,2,'cfc0ae') for k in range(x,x+w,4)]
        s.r(x+w//2,60-h+5,1,3,'5a4a52');s.r(x+w//2,60-h+12,1,3,'5a4a52')
    s.r(cx,2,1,11,'5a4a52');s.poly([(cx+1,3),(cx+8,5),(cx+1,8)],'c0443c')
    for k in range(26):                                                             # hazy rooftops behind the street
        x=k*18+s.q.randint(-5,5);h=s.q.randint(10,20);c=s.q.choice(('b88478','8498b4','a89a8c','98a884'));s.r(x,92-h,16,h+8,mixc('d8c8b0','a8bcc4',.45));[s.r(x-2+i,92-h-i,20-2*i,1,mixc(c,'a8bcc4',.35)) for i in range(9)];s.p(x+5,96-h,'5a6478');s.p(x+10,96-h,'5a6478')
    s.r(0,97,440,4,'6a8a5c')
    sw=lambda s,x,y:(s.r(x+1,y+2,4,1,'8a94a4'),s.p(x+4,y+1,'8a5838'),s.p(x+4,y+3,'8a5838'))
    pt=lambda s,x,y:(s.r(x+2,y+1,2,3,'c0443c'),s.p(x+2,y,'5a3826'))
    house(s,6,46,'e6d4ac','b4584a',seed=1,ivy=True);house(s,64,34,'dccab4','5a78a4',seed=2,h1=20,h2=14,sign=pt);house(s,112,42,'e8dcc4','6f8f5a',seed=3)
    # smithy: open front, forge glowing inside
    x=172;s.stones(x,62,64,38,'8c848c',4,(5,9));s.r(x+6,74,34,26,'1e1418');s.beam(x+4,71,38,3);s.beam(x+4,74,3,26);s.beam(x+39,74,3,26);s.stones(x+11,82,16,18,'5a4a50',3,(4,6));s.r(x+14,88,10,8,'ff8a34',True);s.r(x+16,90,6,6,'ffd470',True);s.r(x+18,92,3,4,'fff2c0',True)
    for k in range(3): s.r(x+30+k*3,78,1,7,'b8c0cc');s.r(x+29+k*3,85,3,1,'8a5838')
    s.r(x+46,74,14,1,'5a3826');s.r(x+46,84,14,1,'5a3826')
    for k in range(4): s.r(x+47+k*4,76,1,16,'c8d2dc');s.p(x+47+k*4,75,'ffffff');s.r(x+46+k*4,88,3,1,'ddb75f')
    s.stones(x+24,30,12,20,'7c7078',4,(4,6));s.r(x+22,29,16,2,'9a8e96');roof(s,x,62,64,18,'5c5468',5);s.lights+=[(x+20,92,40,(1,.55,.22),.8)]
    s.barrel(x+62,102);s.barrel(x+54,103,'7a5a48')
    # market stalls: counter at waist height
    def stall(x,c1,c2):
        s.shade(x+20,102,24);s.beam(x,76,2,26);s.beam(x+38,76,2,26);s.r(x,91,40,11,'8a5838');s.r(x,91,40,1,'c08a5c');[s.r(k,92,1,10,'6a4028') for k in range(x+4,x+40,5)]
        for k in range(12): b=x+2+k*3;c=s.q.choice(('d85048','f0b848','7fae54','e88a3c','9a5a9a'));s.r(b,88,3,3,sc(c,.8));s.r(b,88,2,2,c);s.p(b,88,sc(c,1.4))
        for k in range(8): a=x-4+k*6;c=c1 if k%2 else c2;s.poly([(a+2,72),(a+7,72),(a+6,79),(a,79)],c);s.d.ellipse((a,77,a+5,82),fill=hx(c));s.r(a,79,6,1,sc(c,.82))
        s.r(x-2,71,46,1,sc(c1,.6))
        for k in(8,20,31): s.r(x+k,82,1,3,'5a3826');s.r(x+k-1,84,3,3,s.q.choice(('c8a060','a85c44','d8c8a0')))
    stall(250,'c0443c','f4ead4');stall(300,'3f6a9c','f4ead4')
    s.crate(343,103);s.crate(346,95,8,7);s.barrel(356,104)
    house(s,372,44,'e2d0b0','9a5a4a',seed=5,ivy=True);house(s,426,30,'d8cab8','5a78a4',seed=6)
    cobble(s,100,'b8a48c')
    for x in(104,164,244,364):                                                       # lamp posts two people tall
        s.shade(x+1,103,5);s.r(x,68,2,35,'2e2c38');s.r(x-1,100,4,3,'2e2c38');s.r(x-2,61,6,7,'2e2c38');s.r(x-1,62,4,5,'ffe6a0',True);s.r(x-1,60,4,1,'2e2c38');s.r(x-4,72,2,5,'c0443c');s.r(x+4,72,2,5,'3f6a9c')
    def bunt(x0,y0,x1,y1,dip):
        for k in range(x0,x1): t=(k-x0)/(x1-x0);y=y0+(y1-y0)*t+dip*4*t*(1-t);s.p(k,int(y),'5a4a52');(k-x0)%6==2 and s.poly([(k-1,int(y)+1),(k+2,int(y)+1),(k,int(y)+5)],('c0443c','eab84c','3f6a9c','6fa05c')[(k//6)%4])
    bunt(52,56,64,62,2);bunt(98,60,164,60,10);bunt(164,60,244,60,12);bunt(244,58,364,58,14);bunt(364,60,426,64,8)
    for x in(2,58,108,160,368,422): s.leaves(x,99,12,7,'5f9250',50)
    # drying herbs, cat on the crate, pigeons
    for x,y in((348,88),): s.r(x,y-3,4,3,'3a3440');s.r(x+3,y-5,3,3,'3a3440');s.p(x+3,y-6,'3a3440');s.p(x+5,y-6,'3a3440');s.p(x+5,y-4,'f0c860');s.r(x-1,y-5,1,4,'3a3440')
    for x,y in((140,108),(146,110),(286,109)): s.r(x,y-2,3,2,'8a94a8');s.p(x+3,y-3,'6a7488');s.p(x-1,y-2,'c8d0dc')
    Y,X=np.mgrid[0:135,0:440];sh=np.ones((135,440));sh[(Y>=101)&(Y<107+((X*.7)%9)*0)]=.86
    return s.bake((.96,.93,.92),[(120,96,150,(1,.86,.6),.2,1.6),(330,96,150,(1,.86,.6),.2,1.6)],over=sh,steps=14)
# ================================================================ town gate at dusk, 320 wide
def gate(g):
    s=Set(320,seed=31);s.grad(0,86,('3c4a86','6a6ca4','b88cac','f0a48c','ffcf8c'))
    for x,y,w in((150,18,50),(236,30,40),(296,14,36),(200,44,30)): cloud(s,x,y,w,('ffd4b4','e09c98','a8789c'))
    s.d.ellipse((222,58,246,82),fill=hx('fff0bc'));mountains(s,92,32,'7a6a96','e0b8bc');s.r(0,90,320,14,'3e5a4c')
    for k in range(60): s.pine(s.q.randrange(100,325),94+s.q.randint(-2,2),s.q.randint(10,18),'4a5a72')
    for k in range(46): s.pine(s.q.randrange(112,325),99+s.q.randint(-1,3),s.q.randint(20,34),'32503f')
    s.r(0,98,320,5,'5c7a48')
    # far watchtower and broken fence
    s.beam(276,62,3,40);s.beam(293,62,3,40);s.ln((278,100),(294,72),'5a3826');s.ln((294,100),(278,72),'5a3826');s.r(271,60,30,3,'7a4c34');s.r(271,52,30,1,'7a4c34');[s.r(k,52,1,8,'5a3826') for k in range(271,302,5)];roof(s,274,48,24,10,'6a4a48',3);s.beam(275,48,1,12);s.beam(297,48,1,12)
    for x in range(122,320,5):
        if s.q.random()<(.94 if x<176 else .6): h=s.q.randint(9,14) if x<176 else s.q.randint(4,13);s.r(x,103-h,4,h,'8a6044');s.r(x,103-h,1,h,'b08460');s.r(x+3,103-h,1,h,'5a3a2c');s.p(x+1,102-h,'8a6044')
    s.r(122,94,54,1,'5a3a2c')
    # curtain wall with a proper gatehouse
    s.stones(0,42,122,60,'94888e',5,(8,13));s.r(119,42,3,60,'5a5058')
    for x in range(0,122,9): s.r(x,37,6,6,'94888e');s.r(x,37,6,1,'c4b8b8');s.r(x+5,37,1,6,'5a5058')
    s.r(0,43,122,1,'c4b8b8');s.r(0,50,122,2,'7a6e76');s.r(0,52,122,1,'4a4048')
    for x0 in(20,82):                                                                # round towers
        s.stones(x0,18,24,84,'a0949a',5,(6,10));
        for k in range(24): s.r(x0+k,18,1,84,None or (0,0,0)) if False else None
        A=np.array(s.im);A[18:102,x0:x0+24]=(A[18:102,x0:x0+24]*np.clip(1.14-.55*(np.arange(24)/23)**1.5,0,2)[None,:,None]).clip(0,255);s.im.paste(Image.fromarray(A.astype(np.uint8)))
        s.r(x0-2,15,28,4,'b0a4a8');s.r(x0-2,18,28,1,'5a5058')
        for k in range(x0-2,x0+26,6): s.r(k,11,4,4,'b0a4a8');s.r(k,11,4,1,'d4c8c4')
        for y in(30,62): s.r(x0+11,y,2,7,'1e1a24')
        s.banner(x0+7,40,10,16,'3a5c98')
    cx=63;s.d.pieslice((cx-14,58,cx+14,86),180,360,fill=hx('5a5058'));s.r(cx-14,72,29,30,'5a5058');s.d.pieslice((cx-11,61,cx+11,83),180,360,fill=hx('2a2230'));s.r(cx-11,72,23,30,'2a2230')
    s.r(cx-11,86,23,16,'5c4a50');s.r(cx-9,82,6,12,'8a6a58');s.r(cx+2,84,8,10,'7a6470')                                      # street glimpsed through the arch
    for k in range(cx-10,cx+12,4): s.r(k,62,1,13,'14101a');s.p(k,75,'14101a')
    for y in(66,71): s.r(cx-11,y,23,1,'14101a')
    for x in(cx-19,cx+18): s.r(x,76,1,5,'5a3826');s.r(x-1,74,3,2,'ff9a3c',True);s.p(x,72,'ffe08c',True);s.p(x,73,'ffc050',True);s.lights.append((x,74,34,(1,.6,.28),.8))
    # road and field
    s.r(0,102,320,33,'8c9a54')
    for _ in range(1500): x,y=s.q.randrange(320),s.q.randrange(102,135);s.r(x,y,s.q.choice((1,1,2)),1,sc('8c9a54',s.q.uniform(.78,1.2)))
    for y in range(102,135):
        t=(y-102)/33;a=int(0);b=int(320);w0=106+t*4;w1=127
        if 105<y<129:
            s.r(0,y,320,1,sc('c09a6c',1.04-.12*t))
    for _ in range(420): x,y=s.q.randrange(320),s.q.randrange(106,129);s.r(x,y,s.q.randint(1,5),1,sc('c09a6c',s.q.uniform(.8,1.14)))
    for x in range(0,320,3): s.r(x,105,s.q.randint(1,3),1,'7a8a4a');s.r(x,129,s.q.randint(1,3),1,'7a8a4a')
    for _ in range(26): x,y=s.q.randrange(320),s.q.choice((103,104,131,133));s.r(x,y-2,1,2,'6a8a44');s.p(x,y-3,s.q.choice(('f0e080','e8e8f0','d86a6a','6a8a44')))
    # overturned, burning cart
    x=196;s.shade(x+12,105,18);s.r(x,96,24,2,'7a4c34');s.ln((x,96),(x+4,88),'5a3626');s.ln((x+23,97),(x+27,89),'5a3626');s.r(x+3,90,20,6,'8a5a3c');[s.r(x+3+k,90,1,6,'5a3626') for k in range(0,20,4)]
    for a in(x+3,x+19): s.d.ellipse((a-4,97,a+4,105),outline=hx('3a2620'));s.r(a,97,1,9,'3a2620');s.r(a-4,101,9,1,'3a2620')
    s.crate(x+32,106,8,7);s.barrel(x-14,106);s.lights.append((x+14,92,60,(1,.5,.22),.7))
    for x,h in((112,30),(306,40)): s.tree(x+12 if x<200 else x,104,h,'4a6a44')
    return s.bake((.74,.66,.80),[(236,80,190,(1,.72,.5),.55)],steps=14)
def front(kind):
    """dark foreground shapes for depth; transparent elsewhere"""
    s=Set(320,60,'ff00ff',seed=41);k={'guild':'1c0f12','town':'2c3a30','gate':'1e2430','church':'0c0c1c'}[kind]
    if kind=='guild': s.r(0,44,40,16,k);s.r(0,42,46,3,sc(k,1.7));s.r(8,34,4,8,k);s.r(20,37,3,5,k);s.r(286,38,26,22,k);s.r(284,44,30,10,k);s.r(284,46,30,1,sc(k,2))
    if kind in('town','gate'):
        for x in(-4,10,24,292,306,322): s.leaves(x,58,34,30,k,260,1.5)
    if kind=='church':
        for x in(0,298): s.r(x,0,22,60,k);s.r(x+(21 if x==0 else 0),0,1,60,sc(k,2.6))
    a=np.array(s.im.convert("RGBA"));a[(a[...,0]==255)&(a[...,1]==0)&(a[...,2]==255)]=0;return Image.fromarray(a)
def key(im): a=np.array(im.convert("RGBA"));a[(a[...,0]==255)&(a[...,1]==0)&(a[...,2]==255)]=0;return Image.fromarray(a)

# ================================================================ a hundred years ago, 264 wide, ground at y=106
def battlefield():
    s=Set(264,seed=51);s.grad(0,92,('140c2c','2e1440','5e1c46','a83a44','e87a44'))
    for _ in range(70): s.p(s.q.randrange(264),s.q.randrange(46),s.q.choice(('8a6a9a','c8a8c8','5a3a6a')))
    for x,y,w in((40,24,70),(120,14,60),(214,30,80),(160,46,50),(20,50,50)): cloud(s,x,y,w,('6a2a4e','4a1c40','2e1232'))
    mountains(s,96,34,'3a1838','7a3048',(22,44));s.r(0,92,264,16,'341430')
    for x,h in((8,24),(24,16),(222,30),(238,20),(252,14)):                              # a city already lost
        s.r(x,98-h,12,h+6,'241028');[s.r(x+k,96-h-s.q.randint(0,4),3,5,'241028') for k in range(0,12,4)];s.p(x+5,104-h,'ff9a4c');s.p(x+8,108-h,'e8622c');s.r(x+11,98-h,1,h,'8a3440')
    for x in range(-4,268,9): s.leaves(x,101,14,7,'2a1028',40,1.8)
    s.stones(0,106,264,29,'4a2438',4,(6,14),.2);A=np.array(s.im);q=np.random.default_rng(3);n=q.random((29,264));A[106:]=np.where((n<.5)[...,None],np.array(hx('3a1c30')),np.where((n<.62)[...,None],np.array(hx('5a2c3c')),A[106:]));s.im.paste(Image.fromarray(A.astype(np.uint8)))
    for _ in range(70): x,y=s.q.randrange(264),s.q.randrange(108,134);w=s.q.randint(2,7);s.r(x,y,w,1,s.q.choice(('6e3844','2a1226','2a1226')))
    s.r(0,106,264,1,'8a4448')
    for x,h,t in((14,17,-3),(48,14,4),(128,16,3),(196,15,-4),(228,18,4),(246,13,-2)):       # spears, swords and torn banners left standing
        s.ln((x,110),(x+t,110-h),'1c0c1c');s.p(x+t,109-h,'c8a0a0')
        if h>15: [s.r(x+t+1,111-h+k,max(1,9-k-s.q.randint(0,3)),1,'8c2f3f' if k<3 else '6a2234') for k in range(7)]
    for x,y in((60,124),(140,128),(214,122),(20,129),(178,126)):
        s.shade(x,y+1,9);s.d.ellipse((x-4,y-5,x+4,y+1),fill=hx('5c4a5a'));s.d.ellipse((x-3,y-4,x,y-2),fill=hx('8a7484'));s.r(x-3,y-2,5,1,'1c0c1c');s.r(x+9,y-7,1,8,'a08c98');s.r(x+8,y-8,3,1,'8a5a3a');s.r(x+9,y-10,1,2,'6a4a3a')
    return s.bake((.86,.8,.92),[(166,104,90,(1,.36,.2),.45,1.6)],steps=12)
# ================================================================ the falling star: sky and three depths, by night and at dawn
def travel(day):
    amb=(1.0,.94,.9) if day else (.34,.40,.70);out={}
    s=Set(240,seed=61);s.grad(0,135,('4a78b4','7aa8cc','bcd0cc','f6d2a4','ffb884') if day else ('080a20','10143a','1c2258','34336e','5a4a84'))
    if day:
        for x,y,w in((40,30,50),(150,20,60),(214,44,40),(96,56,44)): cloud(s,x,y,w,('fff0dc','f8cfb4','d8a8a8'))
    else:
        for x,y,w in((60,40,60),(190,54,60)): cloud(s,x,y,w,('343a78','262c62','1c2050'))
        s.d.ellipse((26,12,46,32),fill=hx('f4ecd0'));s.d.ellipse((30,16,36,22),fill=hx('d8d0bc'));s.d.ellipse((38,22,42,26),fill=hx('d8d0bc'))
    out['sky']=s.im
    def lay(w,seed,draw):
        s=Set(w,bg='ff00ff',seed=seed);draw(s);a=np.array(s.im);m=(a[...,0]==255)&(a[...,1]==0)&(a[...,2]==255);b=np.array(s.bake(amb,steps=14).convert("RGBA"));b[m]=0;return Image.fromarray(b)
    def far(s): mountains(s,112,58,'7a8cb0','f4f4fa',(40,74));s.r(0,110,s.w,25,'6a84a0');s.leaves(s.w//2,114,s.w+30,16,'6a8a9a',900,1.2)
    def mid(s):
        h=lambda x:int(100+7*math.sin(x/37)+4*math.sin(x/15+2))
        for x in range(s.w): s.r(x,h(x),1,135-h(x),sc('5f8a5c',1.1-.12*((x//3)%2)));s.p(x,h(x),'8ab070')
        for x in range(60,s.w,140):                                                        # sleeping farmsteads
            y=h(x+10)+3
            for k,w in((0,18),(24,14)): s.r(x+k,y-8,w,9,'d8c4a0');s.r(x+k+3,y-5,3,3,'ffdc80',True);s.r(x+k+w-6,y-6,4,7,'6a4430');roof(s,x+k,y-8,w,8,'a85444' if k else '5a78a4',2)
        for _ in range(s.w//5): x=s.q.randrange(s.w);s.pine(x,h(x)+s.q.randint(2,12),s.q.randint(12,22),'3f7058')
        for x in range(0,s.w,2): s.leaves(x,128,8,16,'4a7a50',5)
    def near(s):
        for _ in range(s.w//9): s.pine(s.q.randrange(s.w),136,s.q.randint(26,50),'2c5444')
        for x in range(0,s.w,5): s.leaves(x,134,16,12,'34603f',22)
    out['m1']=lay(340,62,far);out['m2']=lay(470,63,mid);out['m3']=lay(760,64,near);return out
