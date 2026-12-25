"""The archer aiming up and down. The body is his own (the pixels the bow used to hide are filled in from his other frames); the bow, the string, the arrow and the arm are drawn again along the aim, in the colours of the sheet.
A turned copy of the level frames would tear the one-pixel lines."""
import math
from PIL import Image
INK=dict(A='000000',B='4c5754',C='7a847e',D='afc3b7',E='cddbd3',F='b88b54',I='323c39',J='92aa9c',L='1f1a1a',M='9d7e39',N='ba974b',O='c59c8f',P='d9bc78',Q='c9c0be',R='1a456e',S='ebc4b8',T='ffffff',U='3f87cc',V='f2dad2',W='b19e9a',X='8d6534',Y='7b4e16',Z='6b1a11',a='a63125',b='be633d',c='5b605e',d='a16a47',e='b78c61',f='ddede4',g='d5d9d7',h='8d291e',n='d7b872')
# both start at x=36; standing (first shot) and braced (second shot), without the bow
STAND=(40,"""
.............AAA
...........AABCCAA
..........ABDEFFDEA
.........AIFJDBBJDA
.........AFIIIILLIA
......AA.AILLLMNnOPA
.....AAQAALMPRRSMRNA
....AAQLAOSNPTUVVUNA
....AQLWLAAANVVVVVA
.....AWLXYLLZZZZZA
......AXYLZZabbbaA
.......AAZaabZZIIA
........AIILIIIdIA
........AccLdefgeA
.........AAIBBIIBA
...........AhhAAZZA
...........AhA.AZA""")
BRACED=(42,"""
..........AAA
........AABCCAA
.......ABDEFFDEA
...AA.AIFJDBBJDA
..AAQAAFIIIILLIA
.AAQL.AILLLMNnOPA
.AQLWLALMPRRSMRNA
..AWLXYSNPTUVVUNA
...AXYALLNVVVVVA
....AAAZZabbbaAA
.....AZAAbZZIdIA
......AIILIefgeeA
......AccLeIBBIIA
.......AAAhZA.ZZA
........AhAA..AZA""")
rgb=lambda h:tuple(int(h[i:i+2],16) for i in(0,2,4))+(255,)
LIMB,EDGE,CORD,SHAFT,TIP=map(rgb,('d1dadb','a7bfc3','fff0ef','c9c0be','8fa1ae'))
BLACK,SLEEVE,CUFF,SKIN=map(rgb,('000000','323c39','5b605e','ebc4b8'))
ANGLE=math.atan2(.64,.77)          # the same forty degrees as SLANT in systems/arts.js
SHOULDER=(48,50)
def body(which,way):
    """he looks where he aims: a pixel back when aiming up, a pixel forward when aiming down"""
    top,rows=which;o=Image.new("RGBA",(100,100))
    for j,row in enumerate(rows.strip('\n').split('\n')):
        y=top+j;dx=way if y<50 else 0
        for i,c in enumerate(row):
            if c!='.': o.putpixel((36+i+dx,y),rgb(INK[c]))
    return o
def line(o,a,b,c):
    n=max(1,math.ceil(max(abs(b[0]-a[0]),abs(b[1]-a[1]))))
    for i in range(n+1):
        x,y=round(a[0]+(b[0]-a[0])*i/n),round(a[1]+(b[1]-a[1])*i/n)
        if 0<=x<100 and 0<=y<100: o.putpixel((x,y),c)
# grip distance, how far back the tips are, half its height, how far back the string is drawn
REST=(9,5,9,5);HALF=(9,6,8.6,8);FULL=(9,7,7.8,10)
def pose(which,way,bow,arrow):
    o=body(which,way);t=way*ANGLE;c,s=math.cos(t),math.sin(t);grip,back,tall,pull=bow
    if way<0: grip+=2;pull+=1      # held clear of the helmet
    at=lambda u,v:(SHOULDER[0]+u*c-v*s,SHOULDER[1]+u*s+v*c)
    # the arm that holds the bow
    for dv in(-1,1): line(o,at(3,dv),at(grip-1,dv),BLACK)
    line(o,at(2,0),at(grip-2,0),CUFF)
    # the limb: every pixel asks how far it is from the curve
    limb,rim=[],[]
    for y in range(100):
        for x in range(100):
            X,Y=x-SHOULDER[0],y-SHOULDER[1];u,v=X*c+Y*s,-X*s+Y*c
            if abs(v)>tall+1.4: continue
            k=min(1,abs(v)/tall);d=(u-(grip-back*k*k))/math.hypot(1,2*back*k/tall)
            if abs(v)<=tall+.3 and -.55<=d<.6: limb.append((x,y,v))
            elif -.55<=d<1.6: rim.append((x,y))
    for p in rim: o.putpixel(p,BLACK)
    for x,y,v in limb: o.putpixel((x,y),LIMB if -tall*.75<v<tall*.3 else EDGE)
    nock=at(grip-pull,0)
    for v in(-tall,tall): line(o,at(grip-back,v),nock,CORD)
    if pull>back: line(o,at(grip-pull-3,1),at(grip-pull-1,0),SLEEVE)
    if arrow:
        line(o,nock,at(grip+4,0),SHAFT);x,y=map(round,at(grip+6,0))
        for p in((x,y),(x-1,y),(x-2,y),(x,y-way),(x,y-2*way),(x-1,y-way)): o.putpixel(p,TIP)
        o.putpixel((x,y),rgb('c9d5d9'))
    line(o,at(grip-1,0),at(grip-1,0),SKIN)
    return o
BOWINK={rgb(h) for h in('000000','a7bfc3','d1dadb','fff0ef','c9c0be','8fa1ae','c9d5d9','ddede4','d5d9d7','f2dad2','ebc4b8')}
def flash(o,f,way,x0=51):
    """the light of the shot is torn off the level frame and turned: it has no thin lines to lose"""
    c,s=math.cos(way*ANGLE),math.sin(way*ANGLE);own={rgb(h) for h in INK.values()}-{rgb('ffffff')}
    for y in range(100):
        for x in range(100):
            X,Y=x-SHOULDER[0],y-SHOULDER[1];u,v=math.floor(X*c+Y*s+SHOULDER[0]+.5),math.floor(-X*s+Y*c+SHOULDER[1]+.5)
            if x0<=u<100 and 0<=v<100:
                p=f.getpixel((u,v))
                if p[3]>40 and p not in BOWINK and p not in own: o.putpixel((x,y),p)
    return o
def aimed(first,second):
    """archer_up1, archer_up2, archer_down1, archer_down2: the same frame numbers as the level sheets"""
    cut=lambda im:[im.crop((x,0,x+100,100)) for x in range(0,im.width,100)];A,B=cut(first),cut(second);out={}
    for name,w in(("up",-1),("down",1)):
        one=[pose(STAND,w,REST,False)]*3+[pose(STAND,w,REST,True),pose(STAND,w,HALF,True),pose(STAND,w,FULL,True),flash(pose(STAND,w,REST,False),A[6],w),flash(pose(STAND,w,REST,False),A[7],w),pose(STAND,w,REST,False)]
        two=[pose(STAND,w,REST,False)]*3+[pose(STAND,w,REST,True),pose(BRACED,w,REST,True),pose(BRACED,w,HALF,True)]+[flash(pose(BRACED,w,FULL,True),B[i],w,56) for i in(6,7,8)]+[flash(pose(BRACED,w,REST,False),B[i],w) for i in(9,10,11)]
        for k,L in((1,one),(2,two)):
            o=Image.new("RGBA",(100*len(L),100))
            for i,f in enumerate(L): o.paste(f,(100*i,0))
            out[f"archer_{name}{k}"]=o
    return out
