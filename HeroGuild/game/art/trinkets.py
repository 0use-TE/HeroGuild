"""Every trinket and every tool has a picture of its own, painted like the other icons (hud.Ic): 24 pixels for the panels, 16 for what floats over a plinth, both from the same drawing."""
import hud
from PIL import Image
from hud import Ic,poly,line,disc,arc,moon,GOLD,IRON,STEEL,WOOD,BLUE,RED,GREEN,FIRE,VIO
PAPER=('fffaf0','f4e4c0','dcc090','a88858','5c4028');ICE=('ffffff','dff6ff','8cd0f4','4488c4','1c3c70');LEAF=('f4ffd0','b8e070','6cb04c','347040','183828');SKIN=('fff0dc','f0c8a0','d09068','8c5440','4c2824');COAL=('8c7c84','54485a','342c40','201a2c','14101c');BONE=('ffffff','f4ead4','d8c8a4','a08c70','5c4a40')
W=('ffffff',)*5;K=('0e0a14',)*5;HOT=('fffbe0','fff0a0','ffc850','f08c38','b84428');CORAL=('ffe4dc','f8a894','e06c60','a03c4c','5c1c34')
def flame(x,y,s=1.): return poly((x,y-9*s),(x+3*s,y-4*s),(x+4.4*s,y-5.4*s),(x+5.4*s,y),(x+3*s,y+4*s),(x-3*s,y+4*s),(x-5.4*s,y),(x-3.8*s,y-4*s),(x-2*s,y-3*s))
def star(x,y,r): return poly((x,y-r),(x+r*.28,y-r*.28),(x+r,y),(x+r*.28,y+r*.28),(x,y+r),(x-r*.28,y+r*.28),(x-r,y),(x-r*.28,y-r*.28))
def boot(I,R,cuff): I.part(poly((6,3),(14,3),(14,12),(20,15),(21.4,20),(5,20),(6,12)),R);I.part(poly((5,2),(15,2),(15,6),(5,6)),cuff);I.part(poly((4,20),(22,20),(22,22.4),(4,22.4)),WOOD)
def ring(I,R,gem): I.part(disc(12,15.4,7.4,3),GOLD);I.part(gem,R)
def book(I,R): I.part(poly((3,3),(18,2),(20,19),(5,21)),R);I.part(poly((5,19),(20,17.4),(20.6,20.4),(6,22.4)),PAPER)
def cord(I,R=WOOD): I.part(arc(12,4,8.4,8,172,1.6),R)
T={}
def pic(f): T[f.__name__]=f;return f
@pic
def phoenix(I): I.part(poly((8,2),(16,2),(18,8),(22,22),(17,20),(14,22.6),(11,20),(7,22.6),(2,21),(6,8)),RED);I.part(poly((9,9),(12,6),(15,9),(17,18),(13,16),(11,18),(7,17)),FIRE,False);I.part(line([(8,4),(16,4)],2.4),GOLD)
@pic
def knifeboot(I): boot(I,WOOD,GOLD);I.part(poly((13,16),(23.4,12),(16,20)),STEEL);I.part(line([(8,9),(12,9)],1.2),GOLD,False);I.part(line([(8,12.4),(12,12.4)],1.2),GOLD,False)
@pic
def snowboot(I): boot(I,ICE,W);I.part(star(9.8,12.6,4),W,False);I.part(star(20,6,3.4),ICE)
@pic
def hammer(I): I.part(line([(12,10),(12,23)],3),WOOD);I.part(poly((3,2),(21,2),(22,5),(21,12),(3,12),(2,5)),('ffffff','c0b8b5','807a83','4b4854','211d28'));I.part(line([(8,3),(10,6),(8,8),(10,11)],1),K,False);I.part(line([(10.6,16),(13.4,16)],1.4),GOLD,False)
@pic
def ember(I): I.part(poly((22,2),(22,6),(10,18),(6,14),(18,2)),FIRE);I.part(line([(20,4),(9,15)],1),W,False);I.part(line([(4,11),(13,20)],3),IRON);I.part(line([(7,17),(3,21)],2.6),WOOD);I.part(flame(19,17,.62),FIRE)
@pic
def galeblade(I): ring(I,LEAF,poly((12,1),(17,5),(15,10),(9,10),(7,5)));I.part(moon(12,15,11,-3.4,10.4),('ffffff','e4ffe4','a8e8b0','4c9c68','1c4c34'))
@pic
def frostcore(I): I.part(poly((12,22),(3,13),(2,7),(6,3),(12,7),(18,3),(22,7),(21,13)),ICE);I.part(line([(12,8),(9,12),(14,14),(11,19)],1.2),W,False);I.part(line([(6,7),(8,6)],1.6),W,False)
@pic
def axe(I): I.part(line([(7,23),(15,3)],3),WOOD);I.part(poly((13,3),(20,1),(23.4,8),(21,15),(12,11)),IRON);I.part(poly((20,1),(23.4,8),(21,15),(19,14),(21,8),(18.4,2)),STEEL,False);I.part(poly((10,3),(5,5),(8,9),(11,9)),IRON)
@pic
def thunder(I): I.part(poly((9,3),(15,3),(17,8),(19,17),(22,20),(2,20),(5,17),(7,8)),GOLD);I.part(disc(12,21,2.4),IRON);I.part(arc(12,3,2.6,170,370,1.5),GOLD);I.part(poly((13,6),(8,13),(11.4,13),(10,18.4),(16,11),(12.4,11),(14.6,6)),W,True)
@pic
def tinder(I): book(I,RED);I.part(flame(11.6,12.6,.8),HOT,False);I.part(poly((3,3),(6,2.8),(8,20.6),(5,21)),GOLD,False)
@pic
def saintpin(I):
    for a,b in((12,5),(18.4,9.6),(16,17),(8,17),(5.6,9.6)): I.part(disc(a,b,4),('ffffff','fff4f8','f4c8d8','c87c98','6c3454'))
    I.part(disc(12,11.8,3.6),GOLD);I.part(line([(12,20),(12,23)],1.6),GOLD)
@pic
def watch(I): I.part(line([(12,4),(18,1),(22,3)],1.4),GOLD);I.part(poly((10,2),(14,2),(14,6),(10,6)),GOLD);I.part(disc(12,14,9),GOLD);I.part(disc(12,14,6.6),PAPER,False);I.part(line([(12,14.4),(12,9.6)],1.5),K,False);I.part(line([(12,14.4),(15.6,15.6)],1.5),K,False)
@pic
def frostring(I): ring(I,ICE,star(12,6,6.6))
@pic
def jack(I): I.part(line([(12,14),(8,12),(16,10),(9,8),(12,6)],1.8),STEEL);I.part(disc(12,5,4),RED);I.part(poly((4,14),(20,14),(20,23),(4,23)),VIO);I.part(poly((2.4,12.4),(21.6,12.4),(21.6,15.4),(2.4,15.4)),GOLD);I.part(star(12,19,3),HOT,False);I.part(line([(10.6,4.6),(10.6,5.4)],1.2),K,False);I.part(line([(13.6,4.6),(13.6,5.4)],1.2),K,False)
@pic
def whistle(I): I.part(poly((1,9),(4,6),(10,9),(15,8),(19,2),(23,5),(23,15),(18,19),(10,18),(4,14)),BONE);I.part(disc(20.4,9.6,4.6),COAL,False);I.part(line([(8,8),(7,17)],2),GOLD,False);I.part(line([(14,8),(14,19)],2),GOLD,False);I.part(line([(4,15),(9,22),(16,19)],1.2),RED)
@pic
def lava(I): cord(I);I.part(poly((12,8),(19,12),(18,20),(12,23),(6,20),(5,12)),COAL);I.part(line([(12,9),(10,14),(14,16),(11,22)],1.7),HOT,False);I.part(line([(6,14),(10,14)],1.3),FIRE,False);I.part(line([(14,16),(18,17)],1.3),FIRE,False)
@pic
def soul(I): I.part(arc(12,1,11,12,168,2.2),WOOD);[I.part(poly((x-3.4,y),(x+3.4,y),(x+1.4,y+l),(x-.8,y+l+1)),BONE) for x,y,l in((4.6,7,9),(19.4,7,9),(12,11,11))];[I.part(line([(x-3,y+.6),(x+3,y+.6)],2.6),RED) for x,y in((4.6,7),(19.4,7),(12,11))]
@pic
def fang(I): cord(I,RED);I.part(poly((7,9),(17,9),(16.4,15),(10.6,23),(9,16)),BONE);I.part(line([(7,10),(17,10)],2.8),GOLD)
@pic
def frostmail(I): I.part(poly((3,4),(8,2),(12,5),(16,2),(21,4),(21,11),(18,11),(18,22),(6,22),(6,11),(3,11)),ICE);I.part(line([(12,6),(12,21)],1.2),BLUE,False);I.part(line([(7,16.4),(17,16.4)],1.6),GOLD,False);I.part(star(9,9.6,2.6),W,False)
@pic
def thorn(I):
    I.part(disc(12,12.6,8,4.6),LEAF)
    for x,y,a,b in((12,1,10,14),(1.6,8,8,11),(22.4,8,8,11),(4,22,9,17),(20,22,17,17)): I.part(poly((x,y),(x+(12-x)*.3+1.8,y+(12.6-y)*.36),(x+(12-x)*.3-1.8,y+(12.6-y)*.36+.6)),CORAL)
@pic
def guard(I): I.part(poly((3,3),(12,1.5),(21,3),(21,12),(12,22.5),(3,12)),STEEL);I.part(poly((5.6,5.4),(12,4.4),(18.4,5.4),(18.4,11.4),(12,18.8),(5.6,11.4)),BLUE);I.part(line([(12,5),(12,18)],1.8),GOLD,False);I.part(line([(6,9.5),(18,9.5)],1.8),GOLD,False);I.part(line([(16,3),(18,7),(16.6,10)],1),K,False)
@pic
def mask(I): I.part(poly((2,6),(6,1),(8,5),(16,5),(18,1),(22,6),(21,14),(16,21),(12,18),(8,21),(3,14)),RED);I.part(poly((5.4,9),(10.4,11.4),(9,14),(6,12.6)),HOT,False);I.part(poly((18.6,9),(13.6,11.4),(15,14),(18,12.6)),HOT,False);I.part(line([(12,6),(12,10)],1.5),GOLD,False)
@pic
def icebook(I): book(I,BLUE);I.part(poly((11.6,4.6),(15,10),(12,17.4),(8.4,11.4)),ICE,True);I.part(poly((3,3),(6,2.8),(8,20.6),(5,21)),STEEL,False)
@pic
def ruby(I): ring(I,('ffffff','ffa8a0','ec4448','a01c38','501024'),poly((8,1),(16,1),(19.4,5),(12,11.6),(4.6,5)))
@pic
def eagle(I): I.part(disc(12,16,7,3),GOLD);I.part(poly((1.6,7),(7,2),(17,2),(22.4,7),(17,12),(7,12)),PAPER);I.part(disc(12,7,4.6),HOT);I.part(disc(12,7,2),K,False)
@pic
def plate(I): I.part(poly((4,3),(9,2),(12,5),(15,2),(20,3),(22,9),(18,11),(18,18),(12,22.4),(6,18),(6,11),(2,9)),STEEL);I.part(line([(12,6),(12,21)],1.2),IRON,False);I.part(line([(7,17),(17,17)],2),WOOD,False);I.part(disc(12,17,1.8),GOLD,False);I.part(line([(15,8),(17,12)],1),IRON,False)
@pic
def psalter(I): book(I,('fff0d8','c89c70','946444','5c3c34','30201f'));I.part(line([(11.6,6),(12.4,16)],2),GOLD,False);I.part(line([(8.4,9.6),(15.4,9.2)],2),GOLD,False);I.part(poly((15,2),(17.4,2),(18,9),(16.4,7.6),(15.4,9)),RED,False)
@pic
def walker(I): boot(I,SKIN,PAPER);I.part(poly((8,12),(1,9),(0.6,5),(4,7),(3.6,3),(8,8)),W);I.part(line([(8,14),(13,14)],1.2),GOLD,False)
def bomb(I): I.part(disc(11,14.4,8.4),COAL);I.part(poly((8,11),(11,13),(14,11),(15,17),(11,20),(7,17)),LEAF,False);I.part(line([(8.6,14.6),(8.6,16)],1.4),K,False);I.part(line([(13.4,14.6),(13.4,16)],1.4),K,False);I.part(poly((13,3),(18,6),(16,9),(11,6)),STEEL);I.part(line([(16,5),(20,2)],1.8),WOOD);I.part(star(21,2.8,3.2),HOT,False)
def gust(I): I.part(poly((9,1),(15,1),(15,6),(9,6)),WOOD);I.part(poly((9,6),(15,6),(21,13),(20,20),(16,23),(8,23),(4,20),(3,13)),('ffffff','d4f8ec','88d4bc','3c8c84','1c4850'));I.part(line([(6,12),(17,12)],1.7),W,False);I.part(line([(8,15.4),(18,15.4)],1.7),W,False);I.part(line([(9,18.8),(15,18.8)],1.7),W,False)
def scroll(I): I.part(poly((5,4),(19,4),(19,20),(5,20)),PAPER);I.part(poly((2.4,1.6),(21.6,1.6),(21.6,5.6),(2.4,5.6)),RED);I.part(poly((2.4,18.4),(21.6,18.4),(21.6,22.4),(2.4,22.4)),RED);I.part(flame(12,14,.78),FIRE,False);[I.part(line([(x,1.8),(x,5.4)],1.4),GOLD,False) for x in(4,20)]
def frost(I): I.part(poly((9.6,1),(14.4,1),(14.4,6),(9.6,6)),WOOD);I.part(poly((9,6),(15,6),(21.4,20),(19,23),(5,23),(2.6,20)),ICE);I.part(poly((6,14),(18,14),(20.4,20),(18.6,22),(5.4,22),(3.6,20)),BLUE,False);I.part(star(12,17,4.6),W,False)
def drum(I): I.part(poly((3,8),(21,8),(19,21),(5,21)),RED);[I.part(line([(a,10),(b,20)],1.2),GOLD,False) for a,b in((5,9),(12,9),(12,15),(19,15))];I.part(disc(12,8,9.4,0,3.6),PAPER);I.part(line([(5,20.4),(19,20.4)],2),GOLD);I.part(line([(14,7),(22,1)],1.8),WOOD);I.part(disc(13.6,7.4,1.9),BONE)
def clock(I): I.part(poly((6,4),(18,4),(13,12),(18,20),(6,20),(11,12)),ICE);I.part(poly((8,17.6),(12,14),(16,17.6),(16.4,20),(7.6,20)),HOT,False);I.part(poly((8.6,6.6),(15.4,6.6),(12,11)),HOT,False);I.part(poly((3.6,1.4),(20.4,1.4),(20.4,4.8),(3.6,4.8)),GOLD);I.part(poly((3.6,19.4),(20.4,19.4),(20.4,22.8),(3.6,22.8)),GOLD)

def knives(cut=0,n=24,R=13):
    """the throwing knife of the knife boots, turned all the way round in n steps, in the steel of the swordsman's own blade. Turned first and inked afterwards, so the black line stays one pixel at every angle. cut: so much of the point is inside somebody"""
    W,H=15,5;b=Image.new("RGBA",(W,H));p=b.load();h=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))+(255,)
    for y in(1,2,3): p[0,y]=h("#c8923c")
    for x in range(1,5): p[x,2]=h("#8a5636" if x%2 else "#6a3c28")
    for y,c in enumerate(("#ffe08c","#e6bf5c","#e6bf5c","#c8923c","#8a5c34")): p[5,y]=h(c)
    for y,end,c in((1,12,"#ffffff"),(2,15,"#e8f1f4"),(3,11,"#90a8b3")):
        for x in range(6,end-max(0,cut-(15-end))): p[x,y]=h(c)
    big=Image.new("RGBA",(R*2*8,R*2*8));big.paste(b.resize((W*8,H*8),Image.NEAREST),(R*8-W*4,R*8-H*4));o=Image.new("RGBA",(R*2*n,R*2))
    for i in range(n):
        q=big.rotate(-i*360/n,Image.NEAREST).load();f=Image.new("RGBA",(R*2,R*2));m=f.load()
        for y in range(R*2):
            for x in range(R*2):
                c=q[x*8+4,y*8+4]
                if c[3]: m[x,y]=c
        s=f.copy().load()
        for y in range(1,R*2-1):
            for x in range(1,R*2-1):
                if not s[x,y][3] and any(s[x+a,y+d][3] for a,d in((1,0),(-1,0),(0,1),(0,-1))): m[x,y]=(0,0,0,255)
        o.paste(f,(i*R*2,0))
    return o

def everything():
    O={}
    def both(a,b,f): I=Ic(24);f(I);O[a]=I.im;I=Ic(16,k=.66);f(I);O[b]=I.im
    for k,f in T.items(): both("it_"+k,"ic_"+k,f)
    for f in(bomb,gust,scroll,frost,drum,clock): both("tb_"+f.__name__,"tl_"+f.__name__,f)
    O["fx_knife"]=knives();O["fx_knifein"]=knives(4)
    return O
if __name__=="__main__":
    from PIL import Image
    O=everything();b=[v for k,v in O.items() if k[:3] in("it_","tb_")];s=[v for k,v in O.items() if k[:3] in("ic_","tl_")];im=Image.new("RGBA",(9*30,8*30),(58,48,70,255))
    for i,(u,v) in enumerate(zip(b,s)): im.alpha_composite(u,(i%9*30+3,i//9*30+3));im.alpha_composite(v,(i%9*30+7,i//9*30+127))
    im.resize((im.width*5,im.height*5),0).convert("RGB").save(__import__("sys").argv[1])
