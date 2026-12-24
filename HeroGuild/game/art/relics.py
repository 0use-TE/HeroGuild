"""What the second lot of trinkets throws, calls or leaves standing in the fight, and the light a trinket of each quality stands in. One pixel is one pixel of the figures; things have the black line, light has none but goes in hard steps from a dark rim to a white heart, like the swordsman's own bursts."""
import math,random
from PIL import Image,ImageDraw
from hud import Ic,poly,line,disc,arc,hx,GOLD,IRON,STEEL,WOOD,BLUE,RED,FIRE,VIO
from trinkets import ICE,HOT,W,BONE,LEAF
Z=6;TAU=math.tau
def strip(F): o=Image.new("RGBA",(F[0].width*len(F),F[0].height));[o.paste(f,(i*F[0].width,0)) for i,f in enumerate(F)];return o
def mask(w,h,fn):
    m=Image.new("L",(w*Z,h*Z));fn(ImageDraw.Draw(m),Z);m=m.resize((w,h),Image.BOX).load();return{(x,y) for x in range(w) for y in range(h) if m[x,y]>118}
def nest(w,h,L):
    """[(shape, colour)...], each laid over the one before"""
    im=Image.new("RGBA",(w,h));p=im.load()
    for fn,c in L:
        for k in mask(w,h,fn): p[k]=hx(c)
    return im
def ink(im):
    s=im.copy().load();p=im.load();w,h=im.size
    for y in range(h):
        for x in range(w):
            if not s[x,y][3] and any(0<=x+a<w and 0<=y+b<h and s[x+a,y+b][3] for a,b in((1,0),(-1,0),(0,1),(0,-1))): p[x,y]=(0,0,0,255)
    return im
def spikes(x,y,A,k=1.,w=.16):
    """a star of blades: [(angle, length)...] shrunk by k"""
    def f(d,z):
        for a,l in A:
            l*=k;u,v=math.cos(a),math.sin(a);q=l*w+.6*k;d.polygon([((x+u*l)*z,(y+v*l)*z),((x+u*l*.3-v*q)*z,(y+v*l*.3+u*q)*z),((x-u*l*.12)*z,(y-v*l*.12)*z),((x+u*l*.3+v*q)*z,(y+v*l*.3-u*q)*z)],fill=255)
    return f
def lens(x0,y0,x1,y1,w,bow=0):
    mx,my=(x0+x1)/2,(y0+y1)/2;L=math.hypot(x1-x0,y1-y0) or 1;u,v=-(y1-y0)/L,(x1-x0)/L
    P=[];Q=[]
    for i in range(17):
        t=i/16;b=4*t*(1-t);x=x0+(x1-x0)*t+u*bow*b;y=y0+(y1-y0)*t+v*bow*b;P.append((x+u*w*b/2,y+v*w*b/2));Q.append((x-u*w*b/2,y-v*w*b/2))
    return poly(*P,*Q[::-1])
def firefly():
    F=[]
    for i in range(6):
        I=Ic(18);up=(-1,1,3,3,1,-1)[i]
        for s in(-1,1): I.part(poly((9+s*1,8),(9+s*7,5-up),(9+s*7.4,8-up*.6),(9+s*3,9.6)),('ffffff','eafff4','b4e4d8','5c9c94','24484c'))
        I.part(disc(9,6.6,2.6),('8c7c84','54485a','342c40','201a2c','14101c'));I.part(disc(9,11,3.6,0,4),('ffffff','f8ffb0','c0f060','6cb04c','347040'));I.part(disc(9,11.4,1.8),W,False);F.append(I.im)
    return strip(F)
def icespikes():
    """out of the ground in two frames, standing, then broken off from the top"""
    F=[];S=((13,28,0),(6.4,17,-3),(20,19,3),(2.6,8,-2.4),(24,9,2.4))
    for i in range(7):
        I=Ic(32,34,off=2);g=(.35,.85,1.08,1,1,.62,.3)[i]
        for x,h,l in(S[3],S[4],S[1],S[2],S[0]):
            H=h*g;w=1.6+h*.11
            if i>4: I.part(poly((x-w,31),(x-w*.8+l*.3,31-H*.7),(x-w*.1+l*.5,31-H*.5),(x+w*.3+l*.6,31-H),(x+w*.9,31-H*.55),(x+w,31)),ICE)
            else: I.part(poly((x-w,31),(x-w*.7+l*.6,31-H*.62),(x+l,31-H),(x+w*.8+l*.5,31-H*.55),(x+w,31)),ICE);I.part(line([(x-w*.2+l*.8,31-H*.8),(x-w*.3,31-H*.2)],.9),W,False)
        if i>4:
            r=random.Random(i)
            for j in range(7): x,y=r.uniform(3,25),31-r.uniform(12,28)*(1 if i==5 else 1.05);I.part(poly((x,y-1.8),(x+1.4,y),(x,y+1.8),(x-1.4,y)),ICE)
        F.append(I.im.crop((0,2,32,33)))
    return strip(F)
def breath():
    """a ball of fire flying to the right"""
    F=[]
    for i in range(6):
        t=i/6*TAU;L=[]
        for k,c in zip((1,.8,.6,.4,.22),('9f3232','d95e38','ed984b','ffc568','fff6d8')):
            r=7*k;x=21;tail=[(x-r*.2,9-r),(x-7-r*.8,9-r*.72+math.sin(t)*1.2),(x-(19*k**.6),9-r*.15+math.sin(t+1.4)*2.4),(x-8-r*.5,9+r*.2+math.sin(t+.8)),(x-(14*k**.6),9+r*.6+math.sin(t+3)*2),(x-r*.2,9+r)]
            L.append((lambda d,z,r=r,x=x,q=tail:(d.ellipse(((x-r)*z,(9-r)*z,(x+r)*z,(9+r)*z),fill=255),d.polygon([(a*z,b*z) for a,b in q],fill=255)),c))
        f=nest(30,18,L);p=f.load()
        for j in(0,1):
            x=int(6-((i+j*3)%6));y=int(5+j*7+math.sin(t+j))
            if 0<=x<29: p[x,y]=hx('ffc568');p[x+1,y]=hx('d95e38')
        F.append(f)
    return strip(F)
def cloud():
    F=[];C=('ffffff','eaf4ff','c0d4f0','8098c8','3c4c78')
    for i in range(4):
        b=(0,.5,1,.5)[i];I=Ic(44,26,off=1);P=((9,14,6+b*.4),(16.6,9.6-b*.4,7.4),(26,8.6+b*.4,7),(33.4,13.4,6.2+b*.3),(21,14,6.4))
        I.part(lambda d,z:[d.ellipse(((x-r)*z,(y-r)*z,(x+r)*z,(y+r)*z),fill=255) for x,y,r in P],C)
        I.part(lambda d,z:[d.ellipse(((x-r+2)*z,(y+r*.42)*z,(x+r-2)*z,(y+r-.8)*z),fill=255) for x,y,r in(P[0],P[4],P[3])],('8098c8','8098c8','8098c8','5c70a4','3c4c78'),False)
        I.part(arc(16.6,9.8-b*.4,4.8,180,280,1.2),W,False);I.part(arc(26,8.8+b*.4,4.4,190,290,1.2),W,False);F.append(I.im)
    I=Ic(11,14,off=1);I.part(poly((4.5,.6),(7.6,5),(4.5,11.4),(1.4,5)),ICE);I.part(line([(4,3),(3.6,6)],1),W,False);return strip(F),I.im
def claw():
    """three nails through the air, from the upper right to the lower left"""
    F=[]
    for i,(a,b,w) in enumerate(((.55,1,2.4),(.1,1,4.4),(0,1,3.8),(0,.8,2.2),(0,.5,1.1))):
        L=[]
        for k,c in((1.5,'b84428'),(1.1,'f08c38'),(.66,'fff0a0'),(.36,'ffffff')):
            if i==4 and k<1: continue
            def f(d,z,k=k):
                for j,l in((-1,.82),(0,1),(1,.82)):
                    x0,y0,x1,y1=31+j*8,20-19*l,13+j*8,20+18*l;p=lambda t:(x0+(x1-x0)*t,y0+(y1-y0)*t);s,e=p(1-b),p(1-a);lens(*s,*e,w*k*l,-3)(d,z)
            L.append((f,c))
        F.append(nest(44,42,L))
    return strip(F)
def shards():
    """a mirror flies apart: light first, then the pieces, turning as they go"""
    F=[];r=random.Random(5);P=[(j/11*TAU+r.uniform(-.2,.2),r.uniform(.7,1.05),r.uniform(3,5.4),r.uniform(0,TAU)) for j in range(11)]
    for i in range(7):
        im=nest(68,60,[(spikes(34,30,[(j/12*TAU+.13,(29 if j%2 else 19)) for j in range(12)],k*(.62,1,.78)[i]),c) for k,c in((1,'4488c4'),(.8,'8cd0f4'),(.58,'dff6ff'),(.36,'ffffff'))]) if i<3 else Image.new("RGBA",(68,60));I=Ic(68,60);I.im=im
        if i:
            for a,q,s,t in P:
                R=(0,11,17,21,24,26.5,28)[i]*q;s*=(1,1,1,.95,.8,.6,.4)[i];x,y=34+math.cos(a)*R,30+math.sin(a)*R*.86+i*i*.12;t+=i*.7;I.part(poly(*[(x+math.cos(t+o)*s*m,y+math.sin(t+o)*s*m) for o,m in((0,1),(1.9,.62),(3.3,.9),(4.8,.5))]),ICE)
        F.append(I.im)
    return strip(F)
def soul():
    """somebody's last breath, looking for the next one: a pale skull with a tail, flying to the right"""
    F=[]
    for i in range(6):
        t=i/6*TAU;q=lambda k:[(19,9-6*k),(12,9-5.4*k+math.sin(t)*.8),(9-8*k**.6,6+math.sin(t+1)*2.2),(9-3*k,9+math.sin(t+2)*1.4),(8-6*k**.6,13+math.sin(t+3)*2),(13,9+5.6*k),(19,9+6*k)]
        f=nest(28,19,[((lambda d,z,k=k:(d.ellipse(((19-7*k)*z,(9.5-7*k)*z,(19+7*k)*z,(9.5+7*k)*z),fill=255),d.polygon([(x*z,y*z) for x,y in q(k)],fill=255))),c) for k,c in((1,'1c5068'),(.86,'4ca8c0'),(.68,'90e8f0'),(.48,'ecffff'))]);p=f.load()
        for x in(18,22):
            for a in(0,1):
                for b in(0,1,2): p[x+a,8+b]=hx('0e2c3c')
        for x in(19,21,23): p[x,13]=hx('1c5068')
        F.append(f)
    return strip(F)
def wings():
    """a pair of wings opens behind him, stands, and loses its feathers. The feathers hang from an arm that goes up and out, the long ones at its end"""
    F=[];C=('ffffff','fffaf0','e8dcc8','b8a090','5c4a50');G=('ffffff','fff2b8','f0c860','c8923c','7a4c24')
    for i in range(8):
        I=Ic(112,60);o=(.3,.7,1.05,1,1,1,1,1)[i];gone=max(0,i-4)
        def at(t,s): a=-1.25+(1-o)*.5;x=4+t*23*(.35+.65*min(1,o));y=34-22*math.sin(min(1,t*1.25)*1.57)*(.5+.5*o)+max(0,t-.8)*10;return 56+s*x,y
        for s in(-1,1):
            for row,(n,l0,l1,wd,R) in enumerate(((8,12,25,5.4,C),(6,7,14,5,C))):
                for j in range(n):
                    t=j/(n-1);k=(j*3+row)%8
                    if gone and k<gone*2.6-row: continue
                    x,y=at(.12+t*.88,s);a=math.radians(78-t*(88 if row==0 else 70)*min(1,o)-(1-min(1,o))*0);l=(l0+(l1-l0)*t)*(.6+.4*min(1,o));dy=gone*gone*(.5+k*.16);I.part(lens(x,y+dy,x+s*math.cos(a)*l,y+dy+math.sin(a)*l,wd,s*1.6),R)
            if gone<2: I.part(line([at(t/8,s) for t in range(9)],3.4),G)
        F.append(I.im)
    return strip(F)
def drake():
    '''Eight wing positions per pose. The muzzle stays level across the wingbeat.'''
    colors=dict(k='1d1326',p='5c2039',v='962439',r='d73732',s='fc5940',
                o='ff944f',g='ffc057',y='ffe497',w='fff8dd',b='27738b',t='64f6ed')
    colors={k:hx(v) for k,v in colors.items()}
    frames=[]
    for pose in range(4):  # cruising, blink, wind-up, breath
        for i in range(8):
            f=Image.new("RGBA",(38,32))
            d=ImageDraw.Draw(f)
            def paint(x,y,rows):
                for j,row in enumerate(rows):
                    for k,ch in enumerate(row):
                        if ch!='.': f.putpixel((x+k,y+j),colors[ch])
            def poly(c,*points): d.polygon(points,colors[c])
            def stroke(c,*points): d.line(points,colors[c])
            # The two wing tips lag the shoulder as the membrane folds.
            def wing(x,y,far):
                u,v,h=( (11,-13,9),(13,-11,8),(14,-8,6),(12,-3,4),
                        (9,1,4),(8,3,5),(9,-1,6),(11,-8,9) )[i]
                a,b=x-u,y+v
                joint=(a+5,b-1)
                mid=(x-3,y+min(-2,v//2-2))
                edge=[(a+1,b+h),(a+4,b+h-2),(min(x-2,a+6),b+h),(x-3,y+1)]
                poly('p' if far else 'r',(x,y),(a,b),joint,mid)
                poly('v' if far else 'o',(x,y),(a,b),*edge)
                stroke('k',(x,y),mid,joint,(a,b))
                stroke('p' if far else 's',(x-1,y-1),(a+5,b),(a+2,b))
                stroke('k',(a,b),*edge,(x,y))
                stroke('p' if far else 'v',(a+5,b+1),edge[2])
                if not far:
                    stroke('g',(a+3,b),(a+5,b))
                    stroke('r',(a+2,b+2),edge[1])
            wing(20,17,True)
            # Curled tail and a little flame that leans into the slipstream.
            lift=(0,0,2,4,4,3,2,1)[i]
            poly('v',(16,19),(10,22),(7,21+lift),(5,18+lift),(6,23+lift),(10,25),(16,24))
            stroke('s',(5,18+lift),(7,21+lift),(10,22),(15,20))
            stroke('g',(7,22+lift),(10,24),(14,23))
            paint(1,14+lift,[".r....." if i%3 else "...r...",".sr.r..","rsoos..","rgyosr.",".oywsr.","..osvr."])
            paint(11,13,[
                ".......kkrrrk", "....kgkssoosrk", "...kgrsssryyyk",
                "..kvrrrsrywwwyk", ".krrrssryyyyyyk", ".krsrrrggoooogk",
                "kvrrrvrgyyyygkk", "kvrrvvrgggggk", "kpvvvprooogk",
                ".kppprvgggk", "..kkvrppkk", "...kvrsk", "...kykyk"])
            paint(21,18,[".kkk","krrsk","kvrrk",".kgyk","..kk"])
            wing(17,17,False)
            # Horns, cheek fin, eye and muzzle. Pull back before firing.
            X=17-(1 if pose==2 else 0)
            Y=3-(1 if pose==2 else 0)
            paint(X,Y,[
                ".........kwk", "..kwk....kygk", "..kyyk..kgggk",
                "...kgokkrsssrk", "....krsoooossrk", ".kkkrsoosssssrk",
                ".korssssrrrrssrk", "..kgrssrkkkksrsk", "...kvrsrkwtksrsskk",
                ".kksvrsrktbkssoooosk", "..kvvrrrkbkkssogskok",
                "...kvrssrssssryyyygk", "....kvrroosrrkkkkkk",
                ".....kpoogggrgyywk", "......kkggggooogk", "........kkkkkkkk"])
            if pose==1:
                paint(X+8,Y+7,["ssss","ssss","kkkk","rrrr"])
            elif pose==2:
                paint(X+11,Y+11,["soogggok","rywwwygk","ogyyygk"])
            elif pose==3:
                paint(X+10,Y+11,["rssyyygyk","rvkwkppp.","vrpkkkk..","pvooyyyg.",".pgggggk.","..kkkkk.."])
            # Outline after downsampling to keep a continuous one-pixel rim.
            small=f.resize((22,18),Image.NEAREST)
            # Keep a bright eye and a distinct horn at sprite scale.
            if pose!=2:
                small.putpixel((12,2),colors['y'])
                small.putpixel((13,3),colors['g'])
                small.putpixel((15,6),colors['k'])
                small.putpixel((15,7),colors['t'] if pose!=1 else colors['r'])
                small.putpixel((15,8),colors['b'] if pose!=1 else colors['p'])
            if pose in (0,1):
                ImageDraw.Draw(small).line((17,8,19,8),colors['p'])
            frames.append(ink(small))
    return strip(frames)

# ---- the light of the four qualities. An ordinary thing has none
# Each stand is 28 pixels from the next. Keep the persistent light in its
# own column, with a quiet central area for the 16-pixel item.
RIM=(('393445','69647a','b4b0c5','e5dfef','ffffff'),
     ('122859','2356b7','449eff','81dfff','e4ffff'),
     ('391667','6525b9','ae56fc','e39aff','fff0ff'),
     ('632513','b84a13','fc951c','ffdc50','fffbd0'))

def stand_glow(q):
    frames=[]
    for i in range(16):
        im=Image.new('RGBA',(28,52))
        d=ImageDraw.Draw(im)
        t=TAU*i/16
        def c(n,a=255): return hx(RIM[q][n])[:3]+(int(a),)
        def star(x,y,r):
            d.line((x-r,y,x+r,y),c(3))
            d.line((x,y-r-1,x,y+r+1),c(3))
            d.point((x,y),c(4))
        pulse=math.sin(t)
        # A stepped wash behind the find, brightest above the stone.
        for y in range(1,42):
            for x in range(28):
                radius=math.hypot((x-13.5)/14,(y-30)/17)
                if radius<1:
                    d.point((x,y),c(1 if radius>.7 else 2, (1-radius**2)*178+8*pulse))
        for side in (-1,1):
            def pts(*L): return [(round(13.5+side*x),y) for x,y in L]
            if q==1:
                # Silver-blue crescent of light at the foot.
                d.line(pts((1,40),(8,39),(11,37),(11,35)),c(2))
                d.line(pts((1,40),(7,39),(9,38)),c(4))
            if q==2:
                # Two tongues of amethyst flame curve around the item.
                h=21+round(3*math.sin(t+side))
                d.polygon(pts((3,41),(10,40),(13,34),(12,30),(11,h),(9,h+6),(10,32),(7,36)),c(1,225))
                d.polygon(pts((4,40),(9,40),(12,34),(11,h+4),(10,34)),c(2))
                d.line(pts((5,40),(9,38),(11,34),(11,31)),c(3))
                d.line(pts((4,40),(8,39),(10,36)),c(4))
                d.line(pts((1,15),(6,20),(9,24)),c(2,200))
                d.line(pts((1,16),(5,20)),c(3))
            if q==3:
                # Sunbeams and gilded feathers below the halo.
                for x in (2,5,9):
                    top=round(6+4*math.sin(t+x*1.7)+x*.7)
                    for y in range(top,38):
                        d.line(pts((x,y),(x+1,y)),c(3,(y-top)*3))
                for j in range(3):
                    y=29+4*j+round(pulse)
                    x=13-j
                    d.polygon(pts((4,39),(x,y),(x-1,y+5),(6,41)),c(1))
                    d.line(pts((5,39),(x,y)),c(3),2)
                    d.line(pts((6,38),(x,y)),c(4))
            # Motes rise at staggered intervals on either side.
            for j in range(q):
                u=(i/16+j/q+side*.16)%1
                x,y=pts((10+2*math.sin(u*TAU+j),round(39-u*(21+q*3))))[0]
                if .1<u<.9:d.point((x,y),c(4 if u<.6 else 3))
        if q==1:
            if i in (1,2,3,4,5):star(22,22,2 if i==3 else 1)
        if q==2:
            d.polygon([(14,12),(17,16),(14,20),(11,16)],c(1))
            d.polygon([(14,13),(16,16),(14,19),(12,16)],c(3))
            d.line((14,15,14,17),c(4))
        if q==3:
            d.ellipse((1,17,26,41),outline=c(1))
            d.ellipse((2,18,25,40),outline=c(3))
            d.arc((2,18,25,40),i*22.5,i*22.5+65,fill=c(4))
            d.arc((2,18,25,40),180+i*22.5,245+i*22.5,fill=c(4))
            # A small three-point crown, separate from the item silhouette.
            d.polygon([(8,11),(11,14),(14,9),(17,14),(20,11),(18,17),(10,17)],c(1))
            d.polygon([(9,12),(12,15),(14,10),(16,15),(19,12),(18,16),(10,16)],c(3))
            d.line((11,16,17,16),c(4))
            star(14,9,1+(i%8==0))
        frames.append(im)
    return strip(frames)

def glint():
    """rare: a short blue star"""
    F=[]
    for i in range(6):
        k=(.35,.8,1,.7,.4,.18)[i];F.append(nest(25,25,[(spikes(12.5,12.5,[(j*TAU/4,12*k) for j in range(4)]+[(j*TAU/4+TAU/8,5.4*k) for j in range(4)],q),c) for q,c in((1,'3070c0'),(.78,'6cb4f4'),(.55,'c4e8ff'),(.34,'ffffff'))]))
    return strip(F)
def pillar():
    """legendary: a column of gold comes down, strikes, thins out. Straight edges that flicker, and bright streaks running down it"""
    F=[];w,h=64,170
    for i in range(10):
        W0=(1.6,3,15,17,14,10.4,7,4.4,2.4,1)[i];top=0 if i<7 else (i-6)*30;foot=(60,h-3,h-3)[min(i,2)];r=random.Random(i*7+1);J=[r.uniform(-1.3,1.3) for _ in range(60)];R=[r.uniform(-1.3,1.3) for _ in range(60)];L=[]
        for k,c in((1,'c8923c'),(.78,'f0c860'),(.52,'fff2b8'),(.28,'ffffff')):
            def f(d,z,k=k):
                q=W0*k;Y=list(range(top,foot+1,7));e=lambda A,y:q+(A[y//7]*(.5+.5*k) if W0>4 else 0)+max(0,(y-(h-26))/26)**2*W0*.5*k
                P=[(32-e(J,y),y) for y in Y]+[(32-e(J,Y[-1]),foot),(32+e(R,Y[-1]),foot)]+[(32+e(R,y),y) for y in Y[::-1]];d.polygon([(a*z,b*z) for a,b in P],fill=255)
                if 2<=i<8: s=(0,0,1,1.16,1,.8,.6,.4)[i];spikes(32,h-4,[(-math.pi+j*math.pi/8,(30 if j%2==0 else 21)*s) for j in range(9)],k,.13)(d,z)
            L.append((f,c))
        im=nest(w,h,L);p=im.load()
        if 2<=i<7:
            for j in range(5):                                             # streaks beside it, and in it
                x=int(32+(-1)**j*(W0+3+r.uniform(0,6)));y0=int(r.uniform(0,h-60));n=int(r.uniform(16,38))
                for y in range(y0,y0+n):
                    if 0<=x<w and not p[x,y][3]: p[x,y]=hx('f0c860' if y<y0+n*.6 else 'fff2b8')
        q=random.Random(3)
        for j in range(16):
            x,v=q.uniform(-26,26),q.uniform(4,13)
            if i>2:
                y=int(h-8-(i-2)*v);X=int(32+x)
                if 0<=y<h: p[X,y]=hx('fff2b8');y+1<h and p.__setitem__((X,y+1),hx('f0c860'))
        F.append(im)
    return strip(F)
def plinths(base):
    O={}
    for q,ramp in enumerate(RIM):
        im=base.copy()
        d=ImageDraw.Draw(im)
        dark,shade,main,edge,white=map(hx,ramp)
        # Cloth with a light lip and rank inlays, readable without color.
        d.rectangle((7,2,16,7),dark)
        d.rectangle((7,2,16,5),shade)
        d.line((7,2,16,2),main)
        d.line((7,6,16,6),main)
        if q:
            d.line((2,2,21,2),edge)
            d.line((5,10,18,10),main)
            for j in range(q):
                x=11+4*j-2*(q-1)
                d.rectangle((x,4,x+1,5),white)
                d.line((x,6,x+1,6),edge)
        else:
            d.line((7,6,16,6),edge)
        O[f"rw_plinth{q}"]=im
        if q: O[f'fx_stand{q}']=stand_glow(q)
    return O

# ---- what the older trinkets and the tools set off
HEATS=('9f3232','d95e38','ed984b','ffc568','fff6d8')
def turned(im,n,a0=0,step=None,size=None):
    """a picture turned round its middle, inked again after turning"""
    w=size or max(im.size)+6;big=im.resize((im.width*8,im.height*8),0);F=[]
    for i in range(n):
        q=Image.new("RGBA",(w*8,w*8));q.paste(big,((w-im.width)*4,(w-im.height)*4));q=q.rotate(a0-i*(step or 360/n),Image.NEAREST).load();f=Image.new("RGBA",(w,w));p=f.load()
        for y in range(w):
            for x in range(w):
                c=q[x*8+4,y*8+4]
                if c[3] and c[:3]!=hx('0e0a14')[:3] and c[:3]!=(0,0,0): p[x,y]=c
        F.append(ink(f))
    return F
def jester():
    """the little bomb out of the box: a laughing red face under a cap, rocking as it flies, its fuse spitting"""
    F=[]
    for i in range(4):
        I=Ic(15,15);I.part(disc(7.5,8,5.6),RED,False);I.part(poly((1.6,6.4),(3.4,3),(7.5,1.6),(11.6,3),(13.4,6.4)),VIO,False);p=I.im.load()
        for x in range(2,13): p[x,6]=hx('ffc850' if x%2 else 'f0d890')
        for x in(5,9): p[x,8]=p[x,9]=hx('14101d')
        for x,y in((4,11),(5,12),(6,12),(7,12),(8,12),(9,12),(10,11)): p[x,y]=hx('fff0dc')
        a=(-24,0,24,0)[i];f=turned(I.im,1,-a,size=23)[0];p=f.load();q=math.radians(a-90);x,y=11.5+math.cos(q)*8.6,11.5+math.sin(q)*8.6
        for t in range(3): p[int(x-math.cos(q)*t),int(y-math.sin(q)*t)]=hx('dcc090')
        for u,v in((0,-1),(1,0),(-1,0),(0,1)) if i%2 else((1,-1),(-1,-1),(1,1),(-1,1)): p[int(x)+u,int(y)+v]=hx('ffc850')
        p[int(x),int(y)]=hx('ffffff');F.append(f)
    return strip(F)
def pop():
    """a small explosion: a ball of fire that tears open, and rags of smoke that rise from it. 64x60"""
    F=[];r=random.Random(9);B=[(j/8*TAU+r.uniform(-.25,.25),r.uniform(.72,1.05),r.uniform(6,9)) for j in range(8)]+[(r.uniform(0,TAU),r.uniform(.2,.5),r.uniform(6,9)) for _ in range(5)]
    for i in range(8):
        if i==0: F.append(nest(64,60,[(spikes(32,34,[(j*TAU/8+.2,17 if j%2 else 11) for j in range(8)],k,.3),c) for k,c in((1,'ed984b'),(.75,'ffc568'),(.5,'ffffff'))]));continue
        R=(0,11,16,18,19,20,21,22)[i];k0=(0,1.2,1.25,1.1,.85,.85,.6,.32)[i];hole=(0,0,0,.42,.72,0,0,0)[i];L=[]
        if i<5:
            for n,(k,c) in enumerate(zip((1,.8,.6,.42,.22),HEATS)):
                if i==4 and n==4: continue
                def f(d,z,k=k,n=n):
                    for a,q,s in B:
                        s=s*k0*k;x,y=32+math.cos(a)*R*q,34+math.sin(a)*R*q*.86;d.ellipse(((x-s)*z,(y-s)*z,(x+s)*z,(y+s)*z),fill=255)
                    if n<3: spikes(32,34,[(a+.1,(R*q+13)*(1.05 if i==2 else .92)) for a,q,_ in B[:8:1+(i>2)]],k,.2)(d,z)
                    if hole:
                        for a,q,_ in B[8:]: h=R*hole*(1.15-k*.5)*.62;x,y=32+math.cos(a)*R*q*.5,32+math.sin(a)*R*q*.4;d.ellipse(((x-h)*z,(y-h)*z,(x+h)*z,(y+h)*z),fill=0)
                L.append((f,c))
            F.append(nest(64,60,L))
        else:
            for k,o,c in((1,0,'54485a'),(.84,-.8,'8c7c84'),(.56,-1.8,'c0b4b4')):
                def f(d,z,k=k,o=o):
                    for j,(a,q,s) in enumerate(B[:8]):
                        if (j*3+i)%8<i-4: continue
                        for u,v,m in((0,0,1),(-5,2,.7),(5,1.4,.75),(1,-4,.7)): S=s*k0*m*.8*k;x,y=32+math.cos(a)*R*q+u*k0+o,31-(i-5)*4+math.sin(a)*R*q*.7+v*k0+o;d.ellipse(((x-S)*z,(y-S)*z,(x+S)*z,(y+S)*z),fill=255)
                L.append((f,c))
            F.append(ink(nest(64,60,L)))
    return strip(F)
def holy():
    """the saint's light: a slim shaft with a cross of light at its foot. 48x170"""
    F=[];w,h=48,170;G=('c8923c','f0c860','fff2b8','ffffff')
    for i in range(9):
        W0=(.8,1.2,7,8.4,7,5.2,3.6,2.2,1)[i];top=0 if i<6 else (i-5)*34;foot=(90,h-3,h-3)[min(i,2)];r=random.Random(i*5+2);J=[r.uniform(-.8,.8) for _ in range(40)];L=[]
        for k,c in zip((1,.76,.5,.26),G):
            def f(d,z,k=k):
                q=W0*k;Y=list(range(top,foot+1,9));P=[(24-q-J[y//9]*k,y) for y in Y]+[(24-q,foot),(24+q,foot)]+[(24+q+J[y//9+20]*k,y) for y in Y[::-1]];d.polygon([(a*z,b*z) for a,b in P],fill=255)
                if 2<=i<8: s=(0,0,1,1.15,1,.8,.55,.3)[i];spikes(24,h-13,[(0,21*s),(math.pi,21*s),(-math.pi/2,28*s),(math.pi/2,12*s)],k,.13)(d,z)
            L.append((f,c))
        im=nest(w,h,L);p=im.load();q=random.Random(6)
        for j in range(12):
            x,v=q.uniform(-19,19),q.uniform(5,15);y=int(h-6-(i-2)*v)
            if i>2 and 0<=y<h: p[int(24+x),y]=hx('fff2b8')
        F.append(im)
    return strip(F)
def rime(R,n):
    """cold bursts out of the ground at his feet, along it and up, like the light of the sword that is left behind; then the splinters come off and fly. The ground is the last line"""
    F=[];w,h=int(R*2+12),int(R*.86+8);r=random.Random(int(R));C=('183c78','3070c0','6cb4f4','c4e8ff','ffffff');A=[]
    for j in range(n):
        a=-math.pi*j/(n-1);side=abs(math.cos(a));A.append((a,(.5+.5*side**1.5)*(1 if j%2==0 else .66)*(1 if j in(0,n-1) else r.uniform(.88,1.05))))
    for i in range(9):
        u=(.36,.82,1,1,1.01,1.02,1.03,1.04,1.05)[i];b0=(0,0,0,.2,.42,.6,.74,.85,.94)[i];wd=(.17,.19,.2,.19,.17,.15,.12,.1,.08)[i];L=[]
        for k,c in zip((1,.82,.62,.42,.24),C):
            def f(d,z,k=k):
                for a,q in A:
                    e=R*q*u;ca,sa=math.cos(a),math.sin(a);X,Y=w/2,h-2
                    if b0==0: spikes(X,Y,[(a,e*(.4+.6*k))],1,wd*k)(d,z)
                    else:
                        b=e*b0;m=b+(e-b)*.4;t=max(1.2,R*q*wd*.9)*k*.9;p0,p1=m-(m-b)*k,m+(e-m)*k;d.polygon([((X+ca*D-sa*T)*z,(Y+sa*D+ca*T)*z) for D,T in((p0,0),(m,t),(p1,0),(m,-t))],fill=255)
                if i<3: s=R*(.12,.2,.17)[i]*k;d.ellipse(((w/2-s*1.7)*z,(h-2-s)*z,(w/2+s*1.7)*z,(h-2+s)*z),fill=255)
            L.append((f,c))
        im=nest(w,h,L);im.paste((0,0,0,0),(0,h-1,w,h));F.append(im)
    return strip(F)
def beat():
    """the drum: bows of sound run off to both sides, one behind the other, thick in the middle, and get thinner"""
    F=[];w,h=156,100
    for i in range(8):
        L=[]
        for k,c in zip((1,.72,.4),('b84428','f08c38','ffe48c')):
            def f(d,z,k=k):
                for o in(0,1.6,3.2):
                    u=(i-o)/4.6
                    if not 0<=u<=1: continue
                    R=15+59*(1-(1-u)**1.7);t=(5.4*(1-u)+1.4)*k;s=math.radians(44-u*12)*(.88+.12*k)
                    for q0 in(0,math.pi):
                        N=14;P=[(78+math.cos(q0+s*j/N)*(R+g_*t*(1-(j/N)**2)**.6),50+math.sin(q0+s*j/N)*(R+g_*t*(1-(j/N)**2)**.6)*.92) for g_ in(1,-1) for j in(range(-N,N+1) if g_>0 else range(N,-N-1,-1))];d.polygon([(x*z,y*z) for x,y in P],fill=255)
            L.append((f,c))
        F.append(nest(w,h,L))
    return strip([q.crop((0,0,w,61)) for q in F])   # what would go into the ground is cut off
def hourglass(icon):
    """it turns over once above his head; then the sand is up again and it shines"""
    F=[];n=(0,0,-14,20,75,130,180,194,180,180,180)
    for i,a in enumerate(n):
        t=turned(icon,1,-a,size=34)[0];im=Image.new("RGBA",(50,50))
        if i>5:
            q=(0,.55,1,.8,.45)[i-6]
            if q: im.alpha_composite(nest(50,50,[(spikes(25,25,[(j*TAU/12+.13,(24 if j%2 else 17)*q) for j in range(12)],k,.07),c) for k,c in((1,'c8923c'),(.8,'f0c860'),(.55,'fff2b8'))]))
        im.alpha_composite(t,(8,8));F.append(im)
    return strip(F)
def thorns():
    """thorns shoot out all round him and break off"""
    F=[];r=random.Random(4);A=[((j+r.uniform(-.2,.2))/14*TAU,r.uniform(.78,1.05)) for j in range(14)]
    for i in range(7):
        I=Ic(104,100,off=4);u=(.35,.8,1,1,1,1.1,1.2)[i]
        for j,(a,q) in enumerate(A):
            if i>4 and (j+i)%3==0: continue
            c,s=math.cos(a),math.sin(a)*.94;e=43*u*q;b=(12,13,14,17,22,32,42)[i]*(q if i>4 else 1);wd=(2.4,3.6,3.8,3.4,3,2.2,1.4)[i]
            if e-b<3: continue
            x,y,X,Y=48+c*b,46+s*b,48+c*e,46+s*e;I.part(poly((X,Y),(x-s*wd,y+c*wd),(x-c*2,y-s*2),(x+s*wd,y-c*wd)),LEAF)
            if e-b>14: m=b+(e-b)*.4;g_=1 if j%2 else -1;I.part(poly((48+c*m,46+s*m),(48+c*(m+4)-s*5.4*g_,46+s*(m+4)+c*5.4*g_),(48+c*(m+5),46+s*(m+5))),LEAF)
        F.append(I.im)
    return strip([q.crop((0,0,104,60)) for q in F])   # below that is the ground
def ward():
    """the guard's shield: held up in light for a moment, then its light flies off"""
    F=[];P=((-14,-16),(0,-20),(14,-16),(13,3),(0,20),(-13,3))
    for i in range(7):
        k0=(.5,1.02,1.1,1.05,1.1,1.2,1.3)[i];sh=lambda k:poly(*[(24+x*k,26+y*k) for x,y in P])
        if i<4:
            im=nest(48,52,[(sh(k0*k),c) for k,c in((1,'183c78'),(.92,'6cb4f4'),(.8,'c4e8ff' if i in(1,2) else '3070c0'),(.62,'ffffff' if i==1 else '6cb4f4'))])
            im2=nest(48,52,[(line([(24,26-14*k0),(24,26+13*k0)],3),'fff2b8'),(line([(24-10*k0,22),(24+10*k0,22)],3),'fff2b8')]);im.alpha_composite(im2)
        else:
            def rim(d,z,t): sh(k0)(d,z);d.polygon([((24+x*(k0-t))*z,(26+y*(k0-t))*z) for x,y in P],fill=0);[d.rectangle(((24+a-2)*z,0,(24+a+2)*z,52*z),fill=0) for a in((-9,9) if i<6 else(-14,-9,0,9,14))]
            im=nest(48,52,[(lambda d,z:rim(d,z,(.2,.12,.08)[i-4]),'6cb4f4'),(lambda d,z:rim(d,z,(.1,.06,.04)[i-4]),'c4e8ff')])
        F.append(im)
    return strip(F)
def guardlet():
    """small, beside him: the shield is ready"""
    I=Ic(13,15,off=1);I.part(poly((1.4,1.4),(9.6,1.4),(9.6,7),(5.5,12),(1.4,7)),BLUE);I.part(line([(5.5,2.6),(5.5,10)],1.1),HOT,False);I.part(line([(2.6,5),(8.4,5)],1.1),HOT,False);return I.im
def older():
    import trinkets
    I=Ic(24);trinkets.clock(I);return dict(fx_jester=jester(),fx_pop=pop(),fx_holy=holy(),fx_rime=rime(96,13),fx_rime2=rime(62,11),fx_beat=beat(),fx_sands=hourglass(I.im),fx_thorns=thorns(),fx_ward=ward(),fx_guard=guardlet())
def everything(plinth):
    c,h=cloud();O=dict(fx_firefly=firefly(),fx_icespike=icespikes(),fx_breath=breath(),fx_cloud=c,fx_hail=h,fx_claw=claw(),fx_shards=shards(),fx_soul=soul(),fx_wings=wings(),fx_drake=drake(),fx_rare_glint=glint(),fx_goldfall=pillar());O.update(plinths(plinth));O.update(older());return O
