"""Every trinket and every tool has a picture of its own, painted like the other icons (hud.Ic): 24 pixels for the panels, 16 for the lists, 12 for what floats over a plinth, all from the same drawing."""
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
def ember(I):
    I.part(poly((22,2),(22,6),(11,17),(7,13),(18,2)),FIRE);I.part(line([(20,4),(10,14)],1),W,False);I.part(line([(4.6,10.6),(13.4,19.4)],3),IRON);I.part(line([(7.4,16.6),(3,21)],2.6),WOOD)
    I.part(poly((19.4,11.4),(20.4,14.6),(22.4,16.4),(22.2,20.4),(19.6,22.4),(16.8,21.6),(15.8,18.6),(17.4,17),(17.8,14.4)),FIRE);I.part(poly((19.4,16.4),(20.8,19),(19.8,21),(18,20.6),(17.8,18.8)),HOT,False)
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
def whistle(I): I.part(poly((1,9),(4,6),(10,9),(15,8),(19,2),(23,5),(23,15),(18,19),(10,18),(4,14)),BONE);I.part(disc(19.4,9.4,3.5),COAL,False);I.part(line([(8,8),(7,17)],2),GOLD,False);I.part(line([(14,8),(14,19)],2),GOLD,False);I.part(line([(4,15),(9,22),(16,19)],1.2),RED)
@pic
def lava(I): cord(I);I.part(poly((12,8),(19,12),(18,20),(12,23),(6,20),(5,12)),COAL);I.part(line([(12,9),(10,14),(14,16),(11,22)],1.7),HOT,False);I.part(line([(6,14),(10,14)],1.3),FIRE,False);I.part(line([(14,16),(18,17)],1.3),FIRE,False)
@pic
def soul(I): I.part(arc(12,1,11,12,168,2.2),WOOD);[I.part(poly((x-3.4,y),(x+3.4,y),(x+1.4,y+l),(x-.8,y+l+1)),BONE) for x,y,l in((4.6,7,9),(19.4,7,9),(12,11,11))];[I.part(line([(x-3,y+.6),(x+3,y+.6)],2.6),RED) for x,y in((4.6,7),(19.4,7),(12,11))]
@pic
def fang(I): cord(I,RED);I.part(poly((7,9),(17,9),(16.4,15),(10.6,23),(9,16)),BONE);I.part(line([(7,10),(17,10)],2.8),GOLD)
@pic
def frostmail(I):
    for s in(-1,1): I.part(poly((12+s*5,5),(12+s*10,5.6),(12+s*11,10),(12+s*9,13.4),(12+s*5.6,11)),ICE);I.part(poly((12+s*7,1),(12+s*10,5.4),(12+s*6,6)),W)
    I.part(poly((6.4,4),(17.6,4),(18.4,12),(17,20),(12,23),(7,20),(5.6,12)),ICE);I.part(line([(12,5),(12,22)],1.2),BLUE,False);I.part(poly((8,3),(12,7),(16,3),(15,1.6),(9,1.6)),W);I.part(line([(7,15.6),(17,15.6)],1.8),GOLD,False);I.part(poly((12,8.4),(14.4,11),(12,14),(9.6,11)),BLUE)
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
# ---- the second lot, from plain things to one of a kind
@pic
def whetstone(I): I.part(poly((2,14),(17,9),(22,13),(22,18),(7,23),(2,19)),IRON);I.part(poly((2,14),(17,9),(22,13),(7,18.4)),('ffffff','c8c0cc','a098a8','6c6478','3c384c'),False);I.part(poly((5,11),(17,1),(20,1),(20,4),(9,14)),STEEL);I.part(star(19,7,3),HOT,False)
@pic
def feather(I): I.part(poly((21,1),(22,7),(17,14),(10,18),(6,18),(6,13),(11,6),(16,2)),('ffffff','eaf6ff','b8d4ec','7c98bc','3c5074'));I.part(line([(20,3),(3,22)],1.5),GOLD,False);I.part(line([(12,7),(13,11)],1.1),K,False);I.part(line([(17,14),(14,12)],1.1),K,False);I.part(line([(6,18.6),(3,22)],1.8),GOLD)
@pic
def luckcoin(I): I.part(disc(12,12,10),GOLD);I.part(disc(12,12,7.4,1.2),('7a4c24',)*5,False);[I.part(disc(x,y,2.6),LEAF,False) for x,y in((9.8,9.6),(14.2,9.6),(9.8,13.6),(14.2,13.6))];I.part(line([(12,12),(13.6,17.4)],1.4),('347040',)*5,False)
@pic
def stoneboot(I): boot(I,('ffffff','bcb4bc','8c8490','5c5468','302a3c'),IRON);I.part(line([(9,8),(11,11),(9,14)],1),K,False);I.part(line([(15,15),(17,18)],1),K,False);I.part(poly((4,19),(8,18),(12,19),(12,20.4),(4,20.4)),LEAF,False)
@pic
def candle(I):
    I.part(poly((8,10.4),(16,10.4),(16,20),(8,20)),PAPER);I.part(poly((8,10.4),(11,10.4),(11,14.4),(9.6,16),(8,13.6)),W,False);I.part(poly((3,18.6),(21,18.6),(18.6,22.8),(5.4,22.8)),GOLD)
    I.part(poly((12,.6),(13.6,3.4),(15.4,6),(15,8.6),(12.8,10),(11.2,10),(9,8.6),(8.6,6),(10.8,3.6)),FIRE);I.part(poly((12,4.4),(13.6,7.2),(12.8,9.2),(11.2,9.2),(10.4,7.2)),HOT,False)
@pic
def icicle(I): I.part(arc(12,4.6,3.4,150,390,1.6),GOLD);I.part(poly((6.6,7),(17.4,7),(15,14),(12,23.4),(9,14)),ICE);I.part(line([(10.4,9),(11.6,17)],1.3),W,False);I.part(poly((3,9),(6,8.4),(5.6,12),(4.4,16),(2.8,12)),ICE);I.part(poly((21,9),(18,8.4),(18.4,12),(19.6,16),(21.2,12)),ICE)
@pic
def bandage(I):
    I.part(poly((3,6),(6,3),(18,3),(21,6),(21,18),(18,21),(6,21),(3,18)),PAPER);I.part(poly((9.6,6),(14.4,6),(14.4,9.6),(18,9.6),(18,14.4),(14.4,14.4),(14.4,18),(9.6,18),(9.6,14.4),(6,14.4),(6,9.6),(9.6,9.6)),RED,False)
    I.part(line([(4,16.6),(8,20)],1),('a88858',)*5,False);I.part(poly((17,16),(23,20),(21.6,23.4),(14,20.4)),PAPER)
@pic
def sling(I):
    I.part(line([(12,23),(12,13)],3.6),WOOD);I.part(line([(12,14.6),(5,10),(4.4,3)],3.2),WOOD);I.part(line([(12,14.6),(19,10),(19.6,3)],3.2),WOOD);I.part(line([(3,3.6),(6.4,3.6)],2),GOLD,False);I.part(line([(17.6,3.6),(21,3.6)],2),GOLD,False)
    I.part(poly((5,4),(12,7.4),(19,4),(19,6),(12,10.4),(5,6)),RED);I.part(disc(12,7,3.2),('ffffff','dcd8dc','a8a4b0','6c6878','3a3646'));I.part(line([(10.6,19),(13.4,19)],1.4),GOLD,False)
@pic
def lantern(I): I.part(arc(12,5,3.6,180,360,1.5),GOLD);I.part(poly((7,4.6),(17,4.6),(19,8),(5,8)),GOLD);I.part(poly((6,8),(18,8),(17,19),(7,19)),('ffffff','d8ffa8','98d85c','4c8c44','1c4430'));I.part(disc(12,13.4,3.2),HOT,False);I.part(line([(6.4,8),(7.4,19)],1.4),GOLD,False);I.part(line([(17.6,8),(16.6,19)],1.4),GOLD,False);I.part(poly((5,19),(19,19),(20.6,22.8),(3.4,22.8)),GOLD)
@pic
def icespike(I): I.part(poly((4,22),(3,12),(7,16),(8,22)),ICE);I.part(poly((20,22),(21.4,10),(16.6,15),(15.6,22)),ICE);I.part(poly((7.6,22),(11.6,1),(16,14),(16.6,22)),ICE);I.part(line([(11.8,6),(11.4,19)],1.3),W,False);I.part(poly((1.6,20.4),(22.4,20.4),(20,23.2),(4,23.2)),IRON)
@pic
def dragonfang(I): cord(I,WOOD);I.part(poly((8,8),(18,8),(19,13),(14,19),(6,23),(9.6,16)),('fff4d8','ffd070','f08c38','b84428','601c1c'));I.part(line([(11,11),(10.6,17)],1.3),W,False);I.part(line([(8,9),(18,9)],2.8),GOLD);I.part(disc(13,9,1.6),RED,False)
@pic
def snowcloud(I):
    C=('ffffff','eaf4ff','c0d4f0','8098c8','3c4c78');I.part(lambda d,z:[d.ellipse(((x-r)*z,(y-r)*z,(x+r)*z,(y+r)*z),fill=255) for x,y,r in((6,10.4,4.8),(11,6.6,5.6),(17,8.4,4.6),(19.4,11.4,3.6),(12,11.4,4))],C);I.part(poly((4,13),(20,13),(18,15),(6,15)),('8098c8',)*5,False)
    I.part(arc(10.4,7,3.4,170,290,1.2),W,False);[I.part(star(x,y,r),ICE) for x,y,r in((5.4,19,2.8),(12,21,2.8),(18.6,18.6,2.8))]
@pic
def chisel(I): I.part(poly((16,1),(22.6,7.4),(19,11),(12.4,4.6)),IRON);I.part(line([(15.6,7.8),(10,13.4)],4.6),WOOD);I.part(poly((9.4,10.4),(13.4,14.4),(6,20),(1.4,22.6),(4,18)),STEEL);I.part(line([(13.4,8.6),(15.6,10.8)],1.4),GOLD,False);I.part(star(4.4,20,3),HOT,False)
@pic
def catpaw(I):
    F=('fff0d0','f4bc70','d88840','90502c','4c2418');I.part(disc(12,16,7.4,0,6.4),F);[I.part(disc(x,y,2.7,0,3.3),F) for x,y in((4.4,10.4),(19.6,10.4),(9,5.8),(15,5.8))]
    [I.part(poly((x-1.3,y),(x+1.3,y),(x+d,y-4.2)),W) for x,y,d in((3.6,7.8,-.8),(20.4,7.8,.8),(8.6,3.8,-.4),(15.4,3.8,.4))];P_=('ffd8d8','f8a8b0','e07888','a04c60','582838');I.part(poly((12,12.4),(16,16),(15.4,19),(12,18),(8.6,19),(8,16)),P_,False);[I.part(disc(x,y,1.3),P_,False) for x,y in((4.6,11),(19.4,11),(9,6.6),(15,6.6))]
@pic
def twinmirror(I):
    I.part(line([(6,14.6),(2.6,22)],2.8),IRON);I.part(line([(18,14.6),(21.4,22)],2.8),IRON)
    for x,r in((7.6,ICE),(16.4,VIO)): I.part(disc(x,8.6,6.8,0,8),GOLD);I.part(disc(x,8.6,4.6,0,5.8),r,False);I.part(line([(x-2.2,8.4),(x+1,4.6)],1.5),W,False);I.part(line([(x-1.4,11.4),(x+2.2,7.4)],1),W,False)
@pic
def meteor(I): I.part(poly((22.6,1),(21,7),(14,16),(8,9),(15,3)),FIRE);I.part(poly((21,3),(18,8),(13,13),(11,10),(16,5)),HOT,False);I.part(disc(8,16,6.4),('d8a890','94604c','64403c','40282c','20141c'));I.part(disc(6.2,14.6,1.7),K,False);I.part(disc(10,18,1.3),K,False);I.part(line([(4,18),(7,18.6)],1.2),FIRE,False)
@pic
def soulbadge(I):
    I.part(poly((3,2),(21,2),(21,13),(12,23),(3,13)),VIO);I.part(poly((5.4,4.4),(18.6,4.4),(18.6,12),(12,19.6),(5.4,12)),COAL,False);I.part(poly((12,5),(15.4,6.4),(16.4,9.4),(16.4,14.6),(14.4,13),(12.6,15.6),(10.6,13.4),(7.6,15),(7.6,9.4),(8.8,6.4)),('ffffff','dffcff','90e8f0','4ca8c0','1c5068'),False)
    [I.part(poly((x,8.4),(x+1.6,8.4),(x+1.6,11),(x,11)),K,False) for x in(9.4,13)]
@pic
def storm(I):
    I.part(line([(12.6,11.4),(3.4,20.6)],3.4),WOOD);I.part(line([(3.6,20.4),(2.4,21.6)],4),GOLD)
    I.part(poly((7,5.6),(12.6,.6),(23.4,11.4),(18.4,16.8)),('ffffff','dcecfc','94b8dc','4c74a4','243c68'));I.part(line([(9.4,8),(15,2.4)],1.7),GOLD,False);I.part(line([(16,14.6),(21.6,9)],1.7),GOLD,False)
    I.part(poly((20,14.4),(14.4,19.2),(17.6,19.8),(15.6,23.6),(22.8,18.4),(19.6,17.8),(23,14.8)),HOT)
@pic
def bloodpact(I): I.part(poly((4,2),(20,2),(20,19),(16,22),(4,22)),PAPER);I.part(line([(7,6),(17,6)],1.2),('a88858',)*5,False);I.part(line([(7,9),(15,9)],1.2),('a88858',)*5,False);I.part(poly((12,10.4),(16.4,15.6),(15.4,19),(12,20.4),(8.6,19),(7.6,15.6)),RED);I.part(line([(10.4,15.4),(10.4,17)],1.3),W,False);I.part(poly((2.6,.8),(21.4,.8),(21.4,3.8),(2.6,3.8)),COAL)
@pic
def angel(I):
    for s in(-1,1): I.part(poly((12+s*2,10),(12+s*6,3),(12+s*11.4,1.4),(12+s*11,7),(12+s*9.4,11),(12+s*7.6,14.4),(12+s*3,16)),('ffffff','fffaf0','e4dcd8','a89cb0','585070'));I.part(line([(12+s*10.4,5.4),(12+s*4.6,9.4)],1),('a89cb0',)*5,False);I.part(line([(12+s*9,9.6),(12+s*4.6,12.4)],1),('a89cb0',)*5,False)
    I.part(poly((9.6,11),(14.4,11),(17.4,22.8),(6.6,22.8)),STEEL);I.part(line([(12,15),(12,22)],1),('6c84a4',)*5,False);I.part(disc(12,8.4,4,0,3.8),GOLD);I.part(poly((9.8,8),(14.2,8),(14,11),(12,12),(10,11)),SKIN,False);[I.part(line([(x,9),(x,10)],1),K,False) for x in(10.8,13.4)]
    I.part(disc(12,2,4.2,1.2,1.7),HOT);I.part(line([(9.6,14.4),(12,13),(14.4,14.4)],1.8),SKIN,False)
@pic
def shadow(I): I.part(poly((23,3),(21,1),(9,11),(6.4,17.4),(12.6,15)),('c89cf4','8c5cd0','54348c','2c1c50','14101c'));I.part(poly((19.6,.8),(22,.8),(22,3.4),(10,15.4),(7.4,12.6)),STEEL);I.part(line([(4.4,10.4),(12.6,18.6)],2.8),VIO);I.part(line([(7.4,15.6),(3,20)],2.8),COAL);I.part(disc(2.8,20.6,2.2),VIO)
@pic
def furnace(I): I.part(poly((5,5),(19,5),(22,11),(20,20),(4,20),(2,11)),IRON);I.part(poly((7,8.6),(17,8.6),(18,17.4),(6,17.4)),('601c1c',)*5,False);I.part(flame(12,15,.86),HOT,False);I.part(line([(4,5.6),(20,5.6)],2.6),GOLD);I.part(line([(3.4,20.6),(20.6,20.6)],3),GOLD);I.part(poly((9,.8),(15,.8),(15,4),(9,4)),IRON)
@pic
def winter(I):
    I.part(poly((12,23),(3.4,14.6),(2.4,9),(21.6,9),(20.6,14.6)),('ffffff','e8f4ff','a0b8f8','5c68d0','281c70'));I.part(star(12,14.4,6),W,False);I.part(disc(12,14.4,1.6),BLUE,False)
    I.part(poly((2.4,10),(1.6,2),(6.4,5.4),(12,.6),(17.6,5.4),(22.4,2),(21.6,10)),GOLD);I.part(disc(12,7,1.8),BLUE,False);I.part(disc(6,7.8,1.2),ICE,False);I.part(disc(18,7.8,1.2),ICE,False)
@pic
def egg(I): I.part(poly((3,16),(6,13),(18,13),(21,16),(19,22.6),(5,22.6)),WOOD);I.part(poly((12,1),(17,5),(19.4,12),(17,18),(12,20),(7,18),(4.6,12),(7,5)),('ffe0c0','f08850','c84838','842438','40142c'));[I.part(poly((x,y-2.4),(x+2,y),(x,y+2.4),(x-2,y)),HOT,False) for x,y in((10,7),(14.6,11),(9,13.4))];I.part(line([(3.4,18),(20.6,18)],2),('c8925c','9c643c','74462c','4c2c20','301a16'))
def websac(I):
    I.part(poly((5,5),(10,4),(15,1),(14,5),(21,4),(17,10),(21,15),(19,21),(10,23),(3,18),(3,12),(8,8)),VIO)
    I.part(disc(11,14,7.3),LEAF)
    for x,y in [(7,14),(13,11),(13,17)]: I.part(disc(x,y,2.7),PAPER)
    for pts in [[(3,11),(17,20)],[(4,17),(16,7)],[(9,21),(19,12)]]: I.part(line(pts,1.4),W,False)
def chalice(I):
    I.part(poly((10,12),(14,12),(14,18),(19,21),(19,23),(5,23),(5,21),(10,18)),GOLD)
    I.part(poly((2,5),(22,5),(20,11),(16,15),(8,15),(4,11)),GOLD)
    I.part(poly((5,7),(19,7),(17,11),(12,13),(7,11)),RED,False)
    I.part(line([(4,5),(20,5)],2.4),HOT)
    I.part(poly((12,1),(15,6),(12,9),(9,6)),CORAL)
    I.part(line([(11,5),(11,6)],1.4),W,False)
def starfall(I):
    I.part(poly((1,13),(8,4),(8,8),(16,1),(15,6),(23,2),(20,12),(23,10),(17,20),(6,22)),FIRE)
    I.part(poly((4,15),(12,7),(11,11),(19,6),(14,17),(7,21)),HOT,False)
    I.part(poly((2,14),(7,9),(14,10),(16,16),(11,22),(4,21)),COAL)
    I.part(line([(6,10),(10,14),(8,17),(12,20)],1.8),FIRE,False)
    I.part(line([(10,14),(14,13)],1.4),HOT,False)
def jawtrap(I):
    # Cast steel rim, hinged at the front and back, with a brass trigger.
    I.part(line([(12,5),(12,19)],2.5),IRON)
    I.part(line([(3,12),(21,12)],2),COAL)
    I.part(disc(12,12,4,ry=2.7),GOLD)
    for d in (-1,1):
        def jaw(*pts): return poly(*[(12+d*x,y) for x,y in pts])
        I.part(jaw((1,7),(5,7),(8,10),(9,13),(7,16),(3,18),(0,18),
                   (0,21),(5,20),(9,18),(11,14),(11,9),(8,6),(4,5),(1,5)),IRON)
        for x,y in [(4,7),(8,9),(10,13),(7,17),(3,19)]:
            I.part(jaw((x-1.6,y),(x-.7,y-4.7),(x+1.3,y-.6)),STEEL,False)
    I.part(disc(12,19,1.9),GOLD)
def aegis(I):
    I.part(poly((12,1),(16,4),(22,5),(20,15),(17,19),(12,23),(7,19),(4,15),(2,5),(8,4)),GOLD)
    I.part(poly((12,4),(19,7),(17,15),(12,20),(7,15),(5,7)),BLUE,False)
    I.part(poly((12,5),(13.6,10),(17,11),(13.6,12),(12,17),(10.4,12),(7,11),(10.4,10)),ICE,False)
def tempest(I):
    I.part(line([(3,21),(15,9)],3.4),VIO)
    I.part(disc(4,20,2.6),GOLD)
    I.part(poly((8,5),(12,9),(15,12),(21,11),(19,15),(11,16),(7,12)),GOLD)
    I.part(disc(16,7,5.5),BLUE)
    I.part(poly((17,1),(12,7),(15,7),(13,12),(20,5),(17,5),(19,1)),HOT,False)
def bomb(I): I.part(disc(11,14.4,8.4),COAL);I.part(poly((8,11),(11,13),(14,11),(15,17),(11,20),(7,17)),LEAF,False);I.part(line([(8.6,14.6),(8.6,16)],1.4),K,False);I.part(line([(13.4,14.6),(13.4,16)],1.4),K,False);I.part(poly((13,3),(18,6),(16,9),(11,6)),STEEL);I.part(line([(16,5),(20,2)],1.8),WOOD);I.part(star(21,2.8,3.2),HOT,False)
def gust(I): I.part(poly((9,1),(15,1),(15,6),(9,6)),WOOD);I.part(poly((9,6),(15,6),(21,13),(20,20),(16,23),(8,23),(4,20),(3,13)),('ffffff','d4f8ec','88d4bc','3c8c84','1c4850'));I.part(line([(6,12),(17,12)],1.7),W,False);I.part(line([(8,15.4),(18,15.4)],1.7),W,False);I.part(line([(9,18.8),(15,18.8)],1.7),W,False)
def scroll(I): I.part(poly((5,4),(19,4),(19,20),(5,20)),PAPER);I.part(poly((2.4,1.6),(21.6,1.6),(21.6,5.6),(2.4,5.6)),RED);I.part(poly((2.4,18.4),(21.6,18.4),(21.6,22.4),(2.4,22.4)),RED);I.part(flame(12,14,.78),FIRE,False);[I.part(line([(x,1.8),(x,5.4)],1.4),GOLD,False) for x in(4,20)]
def frost(I): I.part(poly((9.6,1),(14.4,1),(14.4,6),(9.6,6)),WOOD);I.part(poly((9,6),(15,6),(21.4,20),(19,23),(5,23),(2.6,20)),ICE);I.part(poly((6,14),(18,14),(20.4,20),(18.6,22),(5.4,22),(3.6,20)),BLUE,False);I.part(star(12,17,4.6),W,False)
def drum(I):
    I.part(poly((2.6,9),(21.4,9),(19.6,20),(4.4,20)),RED);I.part(line([(3.6,12.6),(7.8,19),(12,13),(16.2,19),(20.4,12.6)],1.5),HOT,False);I.part(line([(4.4,21),(19.6,21)],2),GOLD);I.part(disc(12,8.6,10.6,0,3.6),GOLD);I.part(disc(12,8,8.6,0,2.4),PAPER,False)
    for q in(-1,1): I.part(line([(12+q*2.4,6.4),(12+q*9.4,1.6)],1.5),WOOD);I.part(disc(12+q*2.4,6.6,1.5),RED)
def clock(I): I.part(poly((6,4),(18,4),(13,12),(18,20),(6,20),(11,12)),ICE);I.part(poly((8,17.6),(12,14),(16,17.6),(16.4,20),(7.6,20)),HOT,False);I.part(poly((8.6,6.6),(15.4,6.6),(12,11)),HOT,False);I.part(poly((3.6,1.4),(20.4,1.4),(20.4,4.8),(3.6,4.8)),GOLD);I.part(poly((3.6,19.4),(20.4,19.4),(20.4,22.8),(3.6,22.8)),GOLD)

def horn(I):
    I.part(poly((2,6),(6,6),(7,12),(12,14),(16,11),(17,6),(22,8),(21,15),(17,20),(10,21),(5,18),(3,13)),ICE)
    I.part(line([(4,10),(8,18),(13,19)],1.6),BLUE,False)
    I.part(line([(2,6),(6,5)],2),GOLD)
    I.part(line([(15,6),(22,9)],3),GOLD)
    I.part(line([(11,14),(10,21)],2),GOLD)
def totem(I):
    I.part(line([(12,6),(12,22)],6),WOOD)
    for q in [-1,1]:
        I.part(poly((12,10),(12+10*q,3),(12+9*q,11),(12,15)),RED)
        I.part(line([(12+9*q,7),(12+6*q,11)],2),HOT,False)
    I.part(poly((6,6),(12,2),(18,6),(16,14),(12,18),(8,14)),WOOD)
    I.part(poly((7,8),(12,10),(17,8),(12,14)),HOT,False)
    I.part(line([(7,20),(17,20)],2),GOLD)
def abyss(I):
    I.part(disc(12,12,10),VIO)
    I.part(disc(12,12,8),COAL)
    I.part(poly((2,12),(7,8),(14,7),(22,12),(16,16),(8,17)),VIO)
    I.part(disc(12,12,4),ICE)
    I.part(disc(12,12,1.6,ry=4),K,False)
    I.part(arc(12,12,10,185,278,2),ICE,False)
def shade(I):
    I.part(poly((2,2),(9,7),(15,7),(22,2),(20,15),(12,22),(4,15)),VIO)
    I.part(poly((4,6),(10,10),(14,10),(20,6),(17,15),(12,21),(7,15)),COAL,False)
    for q in [-1,1]:
        I.part(line([(12+q*6,11),(12+q*2,13)],1.8),CORAL,False)
    I.part(line([(12,6),(12,10)],2),ICE)
def gauntlet(I):
    I.part(poly((3,8),(19,7),(22,14),(17,22),(8,22),(3,16)),IRON)
    for x,y in [(4,7),(9,5),(14,6),(19,8)]:
        I.part(poly((x-2,y-3),(x+2,y-3),(x+2,y+4),(x-2,y+4)),BONE)
    I.part(line([(6,16),(16,12),(20,14)],4),BONE)
    I.part(line([(7,20),(17,20)],2),GOLD)
def javelin(I):
    I.part(line([(3,21),(17,7)],2.4),WOOD)
    I.part(poly((11,8),(22,2),(17,13)),STEEL)
    I.part(line([(10,10),(15,15)],2),RED)
def spring(I):
    boot(I,BLUE,GOLD)
    I.part(line([(5,6),(12,8),(5,11),(12,13),(5,16)],2),STEEL)
def pepper(I):
    I.part(disc(10,15,8,ry=7),PAPER)
    I.part(poly((6,10),(4,4),(15,3),(13,10)),WOOD)
    I.part(line([(5,9),(14,8)],2),RED)
    for x,y in [(10,15),(14,14),(8,18),(19,6),(21,10)]:I.part(disc(x,y,1.5),RED,False)
def buckler(I):
    for r,c in [(10,STEEL),(8,WOOD),(4,IRON),(2,GOLD)]:I.part(disc(12,12,r),c)
def oil(I):
    I.part(disc(10,15,8),COAL)
    I.part(line([(13,10),(18,5)],5),WOOD)
    I.part(flame(18,5,.52),HOT)
    I.part(flame(10,15,.55),RED,False)
def hook(I):
    I.part(disc(12,5,4,2),STEEL)
    I.part(line([(12,8),(12,20)],3),IRON)
    I.part(line([(6,10),(18,10)],2.5),GOLD)
    I.part(poly((1,12),(7,15),(5,15),(12,18),(19,15),(17,15),(23,12),(20,19),(12,22),(4,19)),STEEL)
def glacier(I):
    for x,y in [(6,8),(18,6),(12,2)]:I.part(poly((x-4,18),(x,y),(x+4,18),(x,22)),ICE)
def swords(I):
    for x in [6,12,18]:
        y=2 if x==12 else 5
        I.part(poly((x-2,17),(x-2,y+4),(x,y),(x+2,y+4),(x+2,17)),STEEL)
        I.part(line([(x-3,16),(x+3,16)],2),GOLD)
    I.part(line([(5,20),(19,20)],4),BLUE)
def mist(I):
    I.part(poly((4,18),(5,10),(10,4),(21,2),(20,10),(14,11),(18,13),(8,18)),VIO)
    I.part(line([(2,22),(17,7)],1.6),ICE,False)
def sun(I):
    I.part(star(12,12,11),HOT)
    I.part(disc(12,12,8,2),GOLD)
    I.part(disc(12,12,4),PAPER)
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

# ---- the 16 pixel ones that say nothing when they are merely shrunk are drawn again, in their own 16 pixels
S={}
def tiny(f): S[f.__name__[:-1]]=f;return f
def small(g): I=Ic(16);g(I);return I.im
def dots(I,P,c):
    for x,y in P: I.im.putpixel((x,y),hud.hx(c))
@tiny
def soulbadge_(I): I.part(poly((1.5,1),(14.5,1),(14.5,9),(8,15),(1.5,9)),VIO);I.part(poly((3,3),(13,3),(13,8.4),(8,13),(3,8.4)),COAL,False);I.part(poly((5,5),(6,4),(10,4),(11,5),(11,10),(9.6,9),(8,10.6),(6.4,9),(5,10)),('ffffff','dffcff','90e8f0','4ca8c0','1c5068'),False);dots(I,((6,6),(6,7),(9,6),(9,7)),'0e0a14')
@tiny
def jack_(I): I.part(line([(8,10),(8,6)],2.4),STEEL);I.part(disc(8,4,3.2),RED);dots(I,((7,4),(9,4)),'0e0a14');I.part(poly((2.6,9.6),(13.4,9.6),(13.4,15),(2.6,15)),VIO);I.part(poly((1.6,8.4),(14.4,8.4),(14.4,10.4),(1.6,10.4)),GOLD);dots(I,((8,12),(7,13),(8,13),(9,13),(8,14)),'ffc850')
@tiny
def icebook_(I): I.part(poly((2,1.6),(13,1.6),(13,13),(2,13)),BLUE);I.part(poly((3,12.4),(13.6,12.4),(13.6,14.6),(3,14.6)),PAPER);I.part(poly((2,1.6),(4,1.6),(4,14.4),(2,14.4)),STEEL,False);I.part(poly((8.6,3),(11,7),(8.6,11),(6.2,7)),ICE,False);dots(I,((8,5),(8,6)),'ffffff')
@tiny
def luckcoin_(I): I.part(disc(8,8,6.8),GOLD);I.part(disc(8,8,4.9),('5c3818',)*5,False);dots(I,[(x+a,y+b) for x,y in((5,5),(8,5),(5,8),(8,8)) for a in(0,1,2) for b in(0,1,2) if (x+a,y+b) not in((5,5),(10,5),(5,10),(10,10))],'6cb04c');dots(I,((6,5),(9,5),(5,6),(8,6),(6,6),(9,6)),'b8e070');dots(I,((7,7),(8,8),(9,10),(10,10),(8,9),(9,9)),'347040')
@tiny
def snowboot_(I): I.part(poly((3,3),(8,3),(8,8),(12.4,10),(13.4,13),(3,13)),ICE);I.part(poly((2.4,1.4),(9,1.4),(9,4.4),(2.4,4.4)),W);I.part(poly((2.4,12.8),(14,12.8),(14,14.6),(2.4,14.6)),WOOD);I.part(star(12.4,4.6,2),ICE)
@tiny
def bandage_(I): I.part(poly((2,4),(4,2),(12,2),(14,4),(14,12),(12,14),(4,14),(2,12)),PAPER);I.part(poly((6.6,4),(9.4,4),(9.4,6.6),(12,6.6),(12,9.4),(9.4,9.4),(9.4,12),(6.6,12),(6.6,9.4),(4,9.4),(4,6.6),(6.6,6.6)),('ec4448',)*5,False)
@tiny
def angel_(I): [I.part(poly((8+s*1,7),(8+s*4,2),(8+s*7,1.4),(8+s*6.4,6),(8+s*4.6,9.4),(8+s*1,10.4)),('ffffff','fffaf0','e4dcd8','a89cb0','585070')) for s in(-1,1)];I.part(poly((6.6,7),(9.4,7),(11.4,14.6),(4.6,14.6)),STEEL);I.part(disc(8,5.6,2.5),GOLD);dots(I,((7,6),(8,6)),'f0c8a0');I.part(line([(5.6,1.6),(10.4,1.6)],1.2),HOT)
@tiny
def lava_(I): I.part(line([(4,4.4),(2.4,1.4)],1.8),WOOD);I.part(line([(12,4.4),(13.6,1.4)],1.8),WOOD);I.part(poly((5,3),(11,3),(14,7),(12.6,12),(8,14.6),(3.4,12),(2,7)),COAL);I.part(line([(8,4),(7,7),(10,9),(8,13)],1.3),HOT,False);I.part(line([(3.6,8),(7,7.4)],1.1),FIRE,False);I.part(line([(10,9),(12.6,8)],1.1),FIRE,False)
@tiny
def storm_(I): I.part(line([(8.4,7.6),(2.6,13.4)],2.6),WOOD);I.part(poly((4.6,3.8),(8.6,.8),(15,7.4),(11.8,11)),('ffffff','dcecfc','94b8dc','4c74a4','243c68'));I.part(line([(6.4,5.6),(10,2.4)],1.2),GOLD,False);I.part(line([(10.6,9.6),(13.8,6.4)],1.2),GOLD,False);I.part(poly((13.6,9.6),(9.6,12.6),(12,13),(10.8,15.4),(15.2,12),(13,11.6)),HOT)
def plaster():
    """the bandage at 12 pixels: its cross needs whole dots"""
    I=Ic(12);I.part(poly((1.4,3),(3,1.4),(9,1.4),(10.6,3),(10.6,9),(9,10.6),(3,10.6),(1.4,9)),PAPER);dots(I,[(x,y) for x in range(3,9) for y in range(3,9) if x in(5,6) or y in(5,6)],'ec4448');return I.im
def fitted(f,n,k=1):
    """the whole picture with its black line, inside n pixels: one that runs over the edge is pushed back in, and made a little smaller if it is too big"""
    for q in(1,.97,.94,.91,.88,.85):
        I=Ic(n+4,k=k*q,off=2);f(I);a,b,c,d=I.im.getbbox()
        if c-a<=n and d-b<=n: x,y=min(max(a-2,0),n-c+a),min(max(b-2,0),n-d+b);o=Image.new("RGBA",(n,n));o.paste(I.im.crop((a,b,c,d)),(x,y));return o
    raise ValueError(f.__name__)
def everything():
    O={}
    def both(a,b,f): O[a]=fitted(f,24);g=S.get(f.__name__);O[b]=fitted(f,16,.66) if not g else small(g)
    for k,f in T.items(): both("it_"+k,"ic_"+k,f);O["fl_"+k]=fitted(f,12,.5)
    O["fl_bandage"]=plaster()
    for f in(bomb,gust,scroll,frost,drum,clock,jawtrap,aegis,tempest,websac,chalice,starfall,horn,totem,abyss,shade,gauntlet,javelin,spring,pepper,buckler,oil,hook,glacier,swords,mist,sun): both("tb_"+f.__name__,"tl_"+f.__name__,f)
    O["fx_knife"]=knives();O["fx_knifein"]=knives(4)
    return O
if __name__=="__main__":
    from PIL import Image
    O=everything();b=[v for k,v in O.items() if k[:3] in("it_","tb_")];s=[v for k,v in O.items() if k[:3] in("ic_","tl_")];im=Image.new("RGBA",(9*30,8*30),(58,48,70,255))
    for i,(u,v) in enumerate(zip(b,s)): im.alpha_composite(u,(i%9*30+3,i//9*30+3));im.alpha_composite(v,(i%9*30+7,i//9*30+127))
    im.resize((im.width*5,im.height*5),0).convert("RGB").save(__import__("sys").argv[1])
