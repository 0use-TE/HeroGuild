# New townsfolk, drawn pixel by pixel as letter grids (x origin, y origin, rows)
from PIL import Image
def c(h): return (int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),255)
BASE={'#':c('000000'),'S':c('f2dad2'),'s':c('edbeb6'),'k':c('d49c8c'),'w':c('ffffff'),'i':c('1f1a1a')}
import colorsys
def pal(**k):
    # muted cloth like the originals; skin, eyes and outline stay as they are
    d=dict(BASE)
    for a,v in k.items():
        q=c(v)
        if a not in 'Ssklwief':
            h,u,b=colorsys.rgb_to_hsv(*[z/255 for z in q[:3]]);q=tuple(round(z*255) for z in colorsys.hsv_to_rgb(h,u*.76,b*.93))+(255,)
        d[a]=q
    return d
def new(): return Image.new("RGBA",(100,100))
def draw(P,x0,y0,rows,im=None):
    im=im or new()
    for j,l in enumerate(rows):
        for n,ch in enumerate(l):
            if ch not in '. ':
                im.putpixel((x0+n,y0+j),P[ch])
    return im
# ---------------------------------------------------------------- old farmer: flat cap, white moustache, waistcoat, hay fork
MAN=dict(P=pal(S='ebbd9c',s='d29a7c',w='ffffff',G='5f7d46',g='3f5a34',L='86a25c',W='f4f1ea',V='d2cfcc',e='2a2430',N='c9745c',C='efe6d2',c='c4b698',T='efe6d2',t='c4b698',M='9a5a34',m='6e3c26',y='ddb75f',
 R='c4483c',q='4a4438',Q='6a6250',o='4a2f22',O='6b4430',F='b8c0c8',f='7c8894',H='a8763a',h='7b4e16'),
 head=(42,39,[
 ".....######.....",
 "...##LGGGGG##...",
 "..#gGLLGGGGGG#..",
 "..#ggGGGGGGGGG#.",
 "..##ggggggggggg#",
 "..#VWsSSSSSS###.",
 "..#VWWWSSWWS#...",
 "..#sWweSSweS#...",
 "...#sSSSNNSS#...",
 "...#sWWWWWWs#...",
 "....##sSSs##....",
 ]),
 body=(42,49,[
 "...##RRRRRR##...",
 "..#tCMRRRRMCt#..",
 ".#tC#MCyCCM#Ct#.",
 ".#CC#MCCCCm#CC#.",
 ".#Ss#mMyMMm#Ss#.",
 "..##qQQQQQQq##..",
 ]))
MAN['P']['i']=c('a86a54')
FORK=["#.#.#.#","#F#F#F#","#F#F#F#","#FFfFF#",".##h##."]+["..#H#..","..#h#.."]*7+["..###.."]
# ---------------------------------------------------------------- village woman
WOMAN=dict(P=pal(Q='8e3f3a',q='c4625a',v='e39a8c',B='4f2a1c',b='84492c',e='4a3526',f='8a6238',
 W='b9ad98',T='e6dcc8',a='f0ebe0',A='c9c0ae',p='3f6a4a',m='5f8f66',n='35503f',o='5b3826',O='7d5136',y='ddb75f'),
 head=(42,39,[
 "......####......",
 "....##qvvq##....",
 "...#QqvvqqqQ#...",
 "..#QqqqqqqqqQ#..",
 ".#QQqQQQQqqqQ#..",
 ".#Q#BbbBBbbQ#...",
 "#Qq#BbbSbbSb#...",
 ".##BBbeeSSeb#...",
 "..#BBswfSSfS#...",
 "..#Bb#sSSSs#....",
 ]),
 body=(42,48,[
 "..#Bb##ss##.....",
 "..#bB#TyyT#.....",
 ".#WB#TTTTTT#....",
 ".#WT#WTTTTW#W#..",
 ".#Ss#maaaam#TW#.",
 ".##mmaaaaAm#sS#.",
 "..#pmmaaaAmp#...",
 "..#npmaaaAmpn#..",
 ]))
# ---------------------------------------------------------------- weapon shop owner
SMITH=dict(P=pal(S='e2b096',s='cb8f77',k='a56a56',w='ffffff',l='f6d3bd',B='8c3a1e',b='c25f2c',V='e08a45',e='2f3f52',f='58789a',
 a='5a3420',A='83502f',d='a9713f',n='3b3b46',N='565766',y='ddb75f',Y='a77b2f',o='2a2220',O='4a3a34',R='6b2a2a',r='9a3f3a'),
 head=(40,36,[
 ".......#####........",
 ".....##SSlSS##......",
 "....#sSSllSSSS#.....",
 "...#kRrrrrrrrR#.....",
 "...#ksBBSSSBBS#.....",
 "..#ksSeeSSSeeS#.....",
 "..#kBSwfSSSwfS#.....",
 "...#BBsSkssSSB#.....",
 "...#BbbVVVVVbB#.....",
 "....#BbVbbbVb#......",
 "....#BbbVVbbB#......",
 ]),
 body=(38,47,[
 "....##BbVVVVbB##....",
 "...#rr#BbVVbB#rr#...",
 "..#rrR#aBbbBa#Rrr#..",
 "..#rR##aABBAa##Rr#..",
 "..#SS#aAAddAAa#SS#..",
 "..#Ss#aAAdddAa#sS#..",
 "...##YyyYwwYyyY##...",
 "....#aAAAddAAAa#....",
 ]))
# ---------------------------------------------------------------- travelling merchant
MERCH=dict(P=pal(P='4b2a5e',p='6f4189',q='9a68b4',y='f0cf72',Y='c2913a',B='3a2822',b='684a38',e='2c4a3c',f='4f8a62',
 M='3d2b25',T='1f5a5c',t='2f8080',u='58acA2'.lower(),c='a2564a',C='7c3a38',o='5b3826',O='7d5136',F='fff0c0'),
 head=(41,37,[
 "......#####...###...",
 "....##pqqpp##yFF#...",
 "...#PpqqppppPyFy#...",
 "..#PPppppppPPPY#....",
 "..#YyyyFyyyyY##.....",
 "..#BBBbBSBBb#.......",
 "..#BBbeeSSeb#.......",
 "..#BBswfSSfS#.......",
 "...#BSSSSSSs#.......",
 "...#BsMMSMM#........",
 "....##sSSs#.........",
 ]),
 body=(40,48,[
 "...#yYC####Yy#......",
 "..#TtyTcccTytT#.....",
 ".#TttyTcycTyttT#....",
 ".#TtuyTccCTyutT#....",
 ".#Tt#yTccCTy#tT#....",
 ".#Ss#yYYFYYy#sS#....",
 ".###TyTcCcTyT###....",
 "...#TyTTtTTyT#......",
 ]))
PACK=["..#######...",".#rRRRRRr#..","#rRvRRRvRr#.","#rRRRRRRRr#.",".#########..","#mMMMMMMMm#.","#MmmmmmmmM#.","#MmMYYMmmM#.","#MmMyYMmmM#.","#mMMMMMMMm#.",".#mmmmmmm#..","..#######..."]
PACKP=pal(r='7a2f2f',R='b04a40',v='e0b060',m='6b4427',M='936239',Y='c2913a',y='f0cf72')
HAMMER=[".######..","#xXXXXx#.","#xXXXXx##","#vxxxxv#.",".##hH##..","..#hH#...","..#hH#...","..#hH#...","..#hH#...","..#hH#...","..####..."]
HAMP=pal(x='7f909a',X='c5d0d5',v='55666f',h='7b4e16',H='a8763a')
BASKET=["..####..",".#MM M#.".replace(' ','M'),"#M#rgR#M","#rRrRrR#","#mMmMmM#",".#mMmM#.","..####.."]
BASKP=pal(M='c99a4b',m='94662f',r='a83232',R='dd5a4a',g='6f9273');BASKP.update(r=c('9c3434'),R=c('cf5648'))
# feet: (x offset from 44, art) per walk phase
def feet(P,a,b,o,x0=45,kind='stand'):
    A={'stand':[f"#{a}{b}##{a}{b}#",f"#{o}{o}##{o}{o}#"],
       'pass':[f".#{a}{b}{b}#..",f"..#{o}{o}#.."],
       'spread':[f"#{a}{b}##{a}{b}#",f"#{o}#..#{o}#"],
       'front':[f"..#{a}{b}{b}#.",f"...#{o}{o}#."],
       'low':[f"#{o}{o}##{o}{o}#"]}
    return A[kind]
CH=dict(Villager=(MAN,('q','Q','o')),Woman=(WOMAN,('o','O','o')),Smith=(SMITH,('n','N','o')),Merchant=(MERCH,('T','t','o')))
def extras(name,im_back,im_front,dy=0,hx=0,hy=0):
    if name=='Villager': draw(MAN['P'],37,36+dy,FORK,im_front);draw(MAN['P'],38,50+dy,[".####","#SsC#","#SSt#",".###."],im_front)
    if name=='Merchant': draw(PACKP,34,41+dy,PACK,im_back)
    if name=='Smith': smith_arm(im_front,'rest',dy)
    if name=='Woman': draw(BASKP,54+hx,49+dy+hy,BASKET,im_front)

ANVIL=[".###########.","#XXXXXXXXXXx#",".#xxxxxxxvv#.","..##xxxv##...","...#xxv#.....","..#xxxxv#....",".#vvvvvvv#...",".#########..."]
ARMS=dict(Villager=((0,0,0,0),(54,50,57,54)),Woman=((43,51,46,54),(54,51,57,54)),Smith=((39,48,43,53),(39,48,43,53)),Merchant=((41,51,44,55),(53,51,56,55)))
def erase(im,x0,y0,x1,y1): im.paste((0,0,0,0),(x0,y0,x1,y1))
# the working arm: rolled sleeve, forearm and fist, no thicker than the arms in the original pack. rows from y=47 at x=52 unless noted
S_ARM=dict(
 rest=(52,47,["##......","#rr#....","#rrr####.",".#rRSSSS#","..#RssSs#","...#####."],(58,49),(58,45),'up'),
 up=(52,40,["...###.","..#SSS#","..#Sss#","..#SS#.","..#Ss#.","..#Ss#.",".#rrr#.","#rrrR#.","rrrR#..","rRR#...","###...."],(56,40),(56,35),'up'),
 back=(52,39,["...###.","..#SSS#","..#Sss#","..#SS#.","..#Ss#.","..#Ss#.","..#Ss#.",".#rrr#.","#rrrR#.","rrrR#..","rRR#...","###...."],(56,39),(56,34),'up'),
 hit=(52,46,["......###.","##..##SSS#","rr##rSSsS#","rrrrRSs##.","#RRR###...","###......."],(62,47),(69,46),'down'))
S_ARM['mid']=S_ARM['rest']
S_HEAD=dict(up=["#######","#XXXXx#","#Xxxxv#","#xxxvv#","#######"],down=["#####","#XXx#","#Xxv#","#xxv#","#xvv#","#####"])
def smith_arm(im,pose,dy=0):
    x,y,g,p,q,h=S_ARM[pose];n=max(abs(q[0]-p[0]),abs(q[1]-p[1]));L=[(p[0]+round((q[0]-p[0])*i/n),p[1]+round((q[1]-p[1])*i/n)) for i in range(n+1)]
    for a,b in L:
        for u,v in(((1,0),(-1,0)) if h=='up' else ((0,1),(0,-1))): im.putpixel((a+u,b+v+dy),(0,0,0,255))
    draw(SMITH['P'],x,y+dy,g,im)
    for a,b in L: im.putpixel((a,b+dy),HAMP['H'])
    G=S_HEAD[h];draw(HAMP,q[0]-len(G[0])//2,q[1]-len(G)//2+dy-(h=='up'),G,im)
def compose(name,hdy=0,bdy=0,foot='stand',hx=0,hy=0,ex=True,blink=False,arm=None,cut=None,swing=0):
    ch,(a,b,o)=CH[name];P=ch['P'];bk,fr=new(),new()
    if ex: extras(name,bk,fr,bdy,hx,hy)
    im=bk;x,y,r=ch['body'];f=feet(P,a,b,o,kind=foot);fx=46
    if name=='Smith':
        fx=45;f={'stand':["#nNN##nNN#","#ooo##ooo#"],'spread':["#nNN##nNN#","#oo#..#oo#"],'pass':["..#nNNN#..","..#oooo#.."],'front':["...#nNN#..","....#ooo#."],'low':["#ooo##ooo#"]}[foot]
    if name=='Villager':
        fx=45;f={'stand':["#qQQ##QQq#","#oOO##OOo#"],'spread':["#qQQ##QQq#","#oO#..#Oo#"],'pass':[".#qQQQQq#.","..#oOOo#.."],
                 'front':[".#qQQQQq#.","...#oOOo#."],'low':["#oOO##OOo#"]}[foot]
    draw(P,fx,57-len(f),f,im)
    b2=new()
    if True:                                # stretch instead of leaving a gap over the feet
        for g in range(bdy+1,1): draw(P,x,y+len(r)-1+g,[r[-1]],b2)
    draw(P,x,y+bdy,r,b2)
    if swing:                               # the far or near hand lifts a pixel as the legs change over
        x0,y0,x1,y1=ARMS[name][swing-1];y0+=bdy;y1+=bdy
        a=b2.crop((x0,y0,x1,y1));erase(b2,x0,y0,x1,y1);b2.alpha_composite(a,(x0,y0-1))
    if name=='Smith' and not cut: cut=(53,47+bdy,60,53+bdy)
    if cut: erase(b2,*cut)
    im.alpha_composite(b2)
    x,y,r=ch['head']
    if blink: r=[l.translate(str.maketrans({'e':'i','w':'i'})) if any('e'==q for q in l) else l.translate(str.maketrans({'w':'S','f':'S'})) if 'f' in l and 'w' in l else l for l in r]
    for g in range(hdy+1,bdy+1): draw(P,x,y+len(r)-1+g,[r[-1]],im)
    draw(P,x,y+hdy,r,im);im.alpha_composite(fr)
    if arm: draw(P,arm[0],arm[1],arm[2],im)
    return im
W4=c('ffffff');GO=c('ffd98a');OR=c('ef8a3c');RD=c('c4452e')
def px(im,col,pts):
    for x,y in pts:
        if 0<=x<100 and 0<=y<100: im.putpixel((x,y),col)
def idle(n): return [compose(n),compose(n),compose(n,-1,-1),compose(n,-1,-1),compose(n,blink=True),compose(n)]
def walk(n): 
    ph=[('pass',0,0),('spread',-1,1),('front',0,1),('low',1,0),('pass',0,0),('spread',-1,2),('front',0,2),('low',1,0)]
    return [compose(n,d,d,f,swing=w) for f,d,w in ph]
def star(im,x,y,r=1): px(im,W4,[(x+i,y) for i in range(-r,r+1)]+[(x,y+i) for i in range(-r,r+1)])
def wave():
    A=[".....###","....#Ss#","....#Sk#","...#tT#.",".##tT#..","#tTT#...",".###...."]
    B=["......###",".....#Ss#","...##tSk#",".##tTT##.","#tTT##...",".###....."]
    F=[]
    for k,(d,a) in enumerate(((0,None),(1,None),(-1,A),(-2,B),(-1,A),(-1,B),(-2,A),(-1,B),(0,A),(0,None))):
        if a is None: F.append(compose('Villager',d,0,blink=k==1));continue
        dy=min(0,d);F.append(compose('Villager',dy,dy,blink=k in(3,4,5),arm=(53,(44 if a is A else 45)+dy,a),cut=(54,48,62,54)))
    return F
def give():
    ap=[(0,0),(0,0),(0,-4),(1,-9),(1,-11),(1,-9),(0,-4),(0,0),(0,0),(0,0)]
    F=[]
    for k in range(10):
        up=[0,1,-2,-3,-3,-3,-2,0,0,0][k];hx=[0,0,2,3,3,3,3,2,1,0][k]
        d=[0,1,0,-1,-1,-1,0,0,0,0][k]
        im=compose('Woman',d,min(0,d),hx=hx,hy=up-min(0,d),blink=k in(4,5,6),
                   arm=(51,51,["###..","TTSs#","####."]) if 2<=k<=7 else None)
        if 2<=k<=6:
            x,y=57+hx-2+ap[k][0],51+up+ap[k][1]
            draw(BASKP,x,y-3,[".#g.","#rR#","#rr#",".##."],im)
        if k==4: star(im,63,37,1)
        if k==5: star(im,64,38,2)
        F.append(im)
    return F
def forge():
    F=[]
    def scene(st,hot,d=0):
        cut=(53,47,60,54);im=compose('Smith',d,max(0,d),ex=False,cut=cut)
        an=new();draw(HAMP,64,49,ANVIL,an);px(an,OR if hot<2 else GO,[(x,48) for x in range(66,75)]);px(an,GO if hot else RD,[(x,48) for x in range(68,72)]);px(an,BASE['#'],[(x,47) for x in range(66,75)]+[(75,48),(65,48)])
        im.alpha_composite(an);smith_arm(im,st,max(0,d) if st!='hit' else 0);return im
    F.append(scene('mid',0));F.append(scene('up',0,0));F.append(scene('back',0,-1));F.append(scene('back',0,-1))
    a=scene('hit',2,1);px(a,W4,[(75,46),(76,45),(77,47),(73,41)]);px(a,GO,[(64,42),(63,41),(75,43),(77,42),(79,45),(76,40)]);F.append(a)
    b=scene('hit',2,1);px(b,GO,[(63,39),(76,38),(79,40),(67,36),(74,35),(81,44)]);px(b,OR,[(65,41),(77,42),(72,37)]);F.append(b)
    e=scene('mid',1);px(e,OR,[(63,40),(80,42),(77,37),(68,36),(82,48)]);F.append(e)
    F.append(scene('mid',0));return F
def coin():
    P=MERCH['P'];ys=[0,0,-6,-11,-14,-15,-13,-8,0,0,0];F=[]
    arm=["####...","TtSSs#.","##sSs#.",".####.."]
    for k in range(11):
        d=[0,1,-1,-1,0,0,0,0,1,0,0][k];im=compose('Merchant',d,max(-1,min(0,d)),arm=(53,50,arm) if 1<=k<=9 else None,cut=(53,50,62,56) if 1<=k<=9 else None,blink=k in(9,))
        if 1<=k<=7:
            y=48+ys[k];w=k%3
            draw(P,56,y-3,[[".##.","#yF#","#Yy#",".##."],[".##.",".#F#",".#y#",".##."],[".##.","#Fy#","#yY#",".##."]][w],im)
        if k==5: star(im,61,30,1)
        if k in(8,9): star(im,60,47,3 if k==8 else 1)
        F.append(im)
    return F
SET=dict(Villager=("Villager",wave,"Wave",[100,90,70,80,90,90,90,90,90,90],7),Woman=("Village Woman",give,"Give",[100,100,60,60,90,90,60,120,120,100],7),
 Smith=("Blacksmith",forge,"Forge",[110,90,90,160,60,80,100,110],9),Merchant=("Merchant",coin,"Coin",[100,90,50,60,70,90,70,60,120,120,100],8))
def shadow(im,w):
    g=new()
    for y,q in((55,w-3),(56,w-1),(57,w),(58,w-1),(59,w-3)): px(g,(83,69,69,255),[(x,y) for x in range(50-q,51+q)])
    g.alpha_composite(im);return g
def sheet(F): a=Image.new("RGBA",(100*len(F),100));[a.paste(f,(i*100,0)) for i,f in enumerate(F)];return a
def grid(fs,path,cols=11,box=(28,26,84,62)):
    w,h=box[2]-box[0]+1,box[3]-box[1]+1;W=Image.new("RGB",(cols*w,-(-len(fs)//cols)*h),(200,60,160))
    for i,f in enumerate(fs):
        t=Image.new("RGBA",(w-1,h-1),(92,120,84,255));t.alpha_composite(f.crop(box));W.paste(t.convert("RGB"),(i%cols*w,i//cols*h))
    W.resize((W.width*3,W.height*3),0).save(path)
if __name__=="__main__":
    import sys,os
    O,S=sys.argv[1:3];ALL={};pad=[]
    for k,(nm,fn,act,dur,sw) in SET.items():
        sets=(("Idle",idle(k)),("Walk",walk(k)),(act,fn()));assert len(sets[2][1])==len(dur)
        ALL[k]=[[shadow(f,sw) for f in s[1]] for s in sets]
        for t,sh in((nm,0),(nm+" with shadows",1)):
            os.makedirs(f"{O}/{nm}/{t}",exist_ok=True)
            for i,(a,fr) in enumerate(sets): sheet(ALL[k][i] if sh else fr).save(f"{O}/{nm}/{t}/{nm}_{a}.png")
        for s in ALL[k]: pad+=s+[new()]*(11-len(s))
    grid(pad,S+"/npc_all.png")
    R=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))+"/../BaseAsset/Characters(100x100 split)/"
    ref=lambda n:Image.open(R+f"{n}/{n} with shadows/{n}_Idle.png").convert("RGBA").crop((0,0,100,100))
    row=[ref("Priest")]+[ALL[k][0][0] for k in SET]+[ref("Swordsman")]
    W=Image.new("RGBA",(len(row)*34,30),(92,120,84,255))
    for i,im in enumerate(row): W.alpha_composite(im.crop((33,32,67,62)),(i*34,0))
    W.convert("RGB").resize((W.width*9,W.height*9),0).save(S+"/n.png")

    # ---- little market street, everyone doing their thing
    VW,VH=196,74;bg=Image.new("RGBA",(VW,VH),c('9fd0dc'))
    def rect(col,x,y,w,h): bg.paste(c(col),(x,y,x+w,y+h))
    for x,y,w in((14,8,22),(18,6,12),(92,12,26),(98,10,14),(160,6,20)): rect('e6f4f3',x,y,w,2)
    for x in range(VW):
        import math
        h=int(9+5*math.sin(x/17)+3*math.sin(x/7+1));rect('7fae86',x,46-h,1,h+8)
    def house(x,w,wall,shade,roof,roofd,hh=24):
        rect('2a1f1c',x-1,54-hh,w+2,hh);rect(wall,x,54-hh,w,hh-1);rect(shade,x+w-5,54-hh,5,hh-1)
        for k in range(10): rect('2a1f1c',x-4+k,54-hh-1-k,w+8-2*k,1);rect(roof if k%3 else roofd,x-3+k,54-hh-1-k,w+6-2*k,1)
        rect('2a1f1c',x+5,54-hh-11,w-10,1)
    house(4,38,'d9c39a','bda37b','b0614a','8f4a3a');house(104,46,'8d8a86','75726f','5c5566','49434f',27);house(154,36,'d9c39a','bda37b','6b7f9c','556680')
    for x in(12,30,162,178): rect('2a1f1c',x-1,35,8,8);rect('ffe3a0',x,36,6,6);rect('2a1f1c',x+3,36,1,6);rect('2a1f1c',x,39,6,1)
    rect('2a1f1c',110,36,14,18);rect('3b2320',111,37,12,17);rect('ef8a3c',113,46,8,7);rect('ffd98a',115,49,4,4)      # forge mouth
    rect('2a1f1c',128,31,16,11);rect('936239',129,32,14,9)                                                         # sword sign
    rect('e8eef0',131,36,8,1);rect('aab8be',131,37,8,1);rect('f0cf72',139,34,1,5);rect('5b3826',140,36,2,2)
    rect('2a1f1c',52,30,44,24);rect('6b4427',53,42,42,11);rect('936239',53,42,42,2);rect('3f2c22',54,37,40,5)       # stall
    for k in range(7): rect('c4625a' if k%2==0 else 'efe6d2',53+k*6,31,6,5);rect('a34b45' if k%2==0 else 'd3c8b2',53+k*6,35,6,2)
    for x,col in((57,'c4452e'),(60,'c4452e'),(66,'5fa8a2'),(70,'9a68b4'),(76,'ebcb7d'),(80,'ebcb7d'),(86,'6f9273'),(89,'6f9273')): rect('2a1f1c',x-1,38,4,4);rect(col,x,39,2,3)
    rect('7a9b62',0,53,VW,3);rect('c9ab7c',0,56,VW,18);rect('dcc294',0,56,VW,1)
    for k in range(40): rect('b4966a',(k*37)%VW,59+(k*7)%13,4+(k%3),1)
    bg.save(S+"/street.png")
    tl=[];pos=dict(Villager=22,Woman=62,Smith=118,Merchant=174);N=30
    order={k:[0,0,1,2,3,4,5,0] for k in SET}
    fr=[]
    for t in range(N):
        v=bg.copy()
        for q,k in enumerate(SET):
            I,_,A=ALL[k];n=len(A);u=(t+q*0)%N;lead=[4,12,2,8][q]
            f=A[(u-lead)%n] if (k=='Smith' and u>=lead and (u-lead)<n*3) or lead<=u<lead+n else I[u%6]
            v.alpha_composite(f.crop((16,8,90,66)),(pos[k]-34,66-51)) if pos[k]-34>=0 else v.alpha_composite(f.crop((16+34-pos[k],8,90,66)),(0,15))
        fr.append(v.convert("RGB").resize((VW*5,VH*5),0))
    fr[0].save(O+"/Townsfolk_preview.gif",save_all=True,append_images=fr[1:],duration=100,loop=0,disposal=1)
    fr[14].save(S+"/scene.png")
    big=[ALL['Villager'][2][i] for i in(2,3,6)]+[ALL['Woman'][2][3]]+[ALL['Smith'][2][i] for i in(0,2,4,5)]+[ALL['Merchant'][2][i] for i in(2,5,8)]
    grid(big,S+"/big.png",6);im=Image.open(S+"/big.png");im.resize((im.width*2,im.height*2),0).save(S+"/big.png")
