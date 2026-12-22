"""Animals and the fountain's hero, set pixel by pixel like the character pack: chunky shapes, four or five tones, black line outside."""
import numpy as np
from PIL import Image
from film import hx,MAT
def plot(rows,pal,line=True,w=None,h=None,dx=1,dy=1,bare=""):
    """letters to pixels; `bare` letters get no black line (thin legs)"""
    W=w or max(map(len,rows))+2;H=h or len(rows)+2;a=np.zeros((H,W,4),np.uint8);s=np.zeros((H,W),bool)
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            y,x=j+dy,i+dx
            if c in pal and 0<=y<H and 0<=x<W: a[y,x]=(*hx(pal[c]),255);s[y,x]=c not in bare
    if line:
        n=np.zeros_like(s);n[1:]|=s[:-1];n[:-1]|=s[1:];n[:,1:]|=s[:,:-1];n[:,:-1]|=s[:,1:];a[n&(a[...,3]==0)]=(0,0,0,255)
    return Image.fromarray(a)
HORSE="""
.........h...........
........hh...........
.......mhhd..........
......mmhhdh.........
.....mmmmhhhh........
....mmMmmhhhhhl......
...mmMmmhhhhhhll.....
...mMmmhhhhwehhll....
..mmMmhhhhheehhhll...
..mMmmhhhhhhhhhhhlb..
..mMmhhhhhhhhhhhhbl..
.mmMmhhbbbbbbbbbbhhn.
.mMmmhhhdhhhhhhhbnnnn
.mMmhhhhddhhhhhhbnnkn
mmMmhhhhhddhhhhhbnnnn
mMmhhhhhh.ddddhhnnnk.
mMmhhhhhhd...dddnnn..
mMmhhhhhhd...........
MmmhhhhhhhD..........
MmhhhhhhhhD..........
MmhhhhhhhhdD.........
MmhhhhhhhhhD.........
mmhhhhhhhhhdD........
mhhhhhhhhhhhD........
mhhhhhhhhhhhD........
mhhhhhhhhhhhD........
""".strip().split("\n")
def horse(i):
    """four frames of 22x27: still, ear back, head low, chewing"""
    P=[dict(h="a8683c",l="d09860",d="7c4628",D="5c3220",m="3e2422",M="2a1618",n="dcb894",k="6a4038",e="1c1014",w="ffffff",b="d8a83c"),
       dict(h="e4dace",l="fffaf0",d="b8a8a4",D="94848a",m="b08a5c",M="866444",n="dca898",k="8a5c58",e="2a1c24",w="ffffff",b="b83c40")][i];o=Image.new("RGBA",(88,27))
    for f in range(4):
        R=list(HORSE)
        if f==1: R[0]="."*21;R[1]=".......h.............";R[2]="......hhhd...........";R[3]="......mhhddh........."
        if f==3: R[15]="mMmhhhhhh.dddddhhnnn.";R[16]="mMmhhhhhhd...dddknn..";R[17]="mMmhhhhhhd....ddnn..."
        if f==2: R=["."*21]+R[:-1]
        o.paste(plot(R,P,w=22,h=27,dx=1,dy=1),(f*22,0))
    return o
DOVE=["""
........hh..
.......hhwhy
.......hhhhY
....ggggvu..
..ggGGggvu..
.gGGGGGggg..
ttgGGgggc...
tt.ggccc....
.....r.r....
""","""
............
............
....gggg....
..ggGGggg...
.gGGGGGggv..
ttgGGgggvuh.
tt.ggccc.hwh
.....r.r.hhy
.....r.r..Y.
""","""
..WW........
..WGW...hh..
...WGG.hhwhy
...gGGGgvhhY
..ggGGggvu..
tttgggggc...
.tt.gccc....
............
............
""","""
............
........hh..
.......hhwhy
...ggggvvhhY
tttgGGggvu..
.ttGGGgcc...
...WGG......
...WWG......
....W.......
"""]
def pigeon():
    """14x11 a frame: standing, pecking, wings up, wings down"""
    P=dict(h="6e7ca0",g="a6b0c4",G="76829c",v="58a088",u="8c6cb4",c="d8dee8",t="4a546e",w="fff0c0",y="f0b850",Y="c88838",r="d8604c",W="dfe6f0");o=Image.new("RGBA",(56,11))
    for f,s in enumerate(DOVE): o.paste(plot(s.strip("\n").split("\n"),P,w=14,h=11,bare="r"),(f*14,0))
    return o
# left half and the middle column; the right half is its mirror, one shade darker
ARMOUR="""
.............
.............
.............
.............
.........LLLL
........WLMMM
.......LWLMMM
.......LWLMMM
.......LWMMMM
.......LNNNNN
.......LMMMMN
.......MMMMMN
.......kDMMMN
........kDMMN
...WWL..kkDDD
..WLLLMkEDDDD
.WLLLMMkLMGGG
.LLLMMDkWLGWW
.EkkkkkkWLGBW
..WLMDkWLMGBW
..LLMDkWLMkGB
..kkkkkLLMMkG
..WLMDkLMMMMk
..LLMDkGGGGGG
..kLLMDkMMDkH
...kLLMDkkkkG
....kLLMMWLkG
.....kkLLLLMG
.......kkDDEG
.......kHGGGG
......WLkkkkW
......WLMMDkW
......WLMMDkW
......LLMMDkW
.....WWLLMMkW
.....kLLMMkkW
......kkkkkkW
......LLMMDkW
......LMMDDkL
.....kkkkkkkk
....WLLLMMDkk
.kkkkkkkkkkkk
.SSSSSSSkGGGG
.SSSSSSSkGGGG
.TTTTTTTTTTTT
""".strip("\n").split("\n")
def armour():
    """the suit in the guild hall: arms that reach the hilt, knees and pointed boots, a cloak with folds. Same build, plume, cloak and base as ever"""
    dark=dict(W="L",L="M",M="D",D="E");R=[list(r)+[dark.get(c,c) for c in r[-2::-1]] for r in ARMOUR]
    for y,(a,b) in enumerate(((12,16),(10,18),(9,20),(9,21),(10,22),(17,22),(18,23),(19,23),(20,23),(21,22))):
        for x in range(a,b+1):
            if R[y][x]==".": R[y][x]="P" if y<2 or x<b-4 and y<3 else "p" if x>b-2 or y>6 else "Q"
    for y in range(22,41):
        x0=2 if y<30 else 1 if y<41 else 0
        for x in range(x0,25-x0):
            if R[y][x]==".": d=min(x,24-x);R[y][x]="G" if y==40 else "r" if d in(3,5) or x>20 and d==2 else "R"
    return plot(["".join(r) for r in R],dict(W="eaf2f4",L="bccad2",M="98a9b4",D="74889a",E="506274",k="0c0a12",N="1c1f2c",G="d8a848",H="f8e098",B="4a64b0",R="b04038",r="862c30",P="dc7458",Q="c05044",p="94343a",S="a89ca0",T="7f777f"))
# rows and columns of the big figure that say the same as their neighbour: without them he is three quarters the size and the same shape
SLIM=((2, 6, 11, 12, 16, 22, 28, 31, 32, 37),(4, 8, 9, 15, 16, 20, 27, 31))
def statue():
    """the same knight in stone for the fountain: hands on the sword, plume and long cloak in the wind"""
    dark=dict(W="L",L="M",M="D",D="E");W,H=36,43;R=[["."]*W for _ in range(H)]
    for x in range(3,33):                                                  # the cloak, behind him, drifting to the right
        u=max(0,(x-17)/15);top=15+7.5*u**1.3+.8*np.sin(u*7);low=39-9*u**1.7+1.2*np.sin(x*.95)*(u>0)
        if x<5: top,low=24,36+x-3
        for y in range(round(top),round(low)+1): f=np.sin((x-(y-15)*.42*(u>0))*1.05);R[y][x]="M" if y==round(top) and u else "D" if f>.35 else "E" if f>-.55 else "F"
    for y,(a,b) in enumerate(((13,17),(11,20),(10,22),(10,24),(11,25),(17,26),(19,26),(20,27),(22,28),(23,26),(24,25))):   # the plume, falling behind the helm
        for x in range(a,b+1): R[y][x]="W" if y<2 and x<17 else "L" if x<a+(5 if y<4 else 2) else "D" if x>b-2 or (x+y)%5==0 and y>2 else "M"
    for y,r in enumerate(ARMOUR[:41]):
        for x,c in enumerate(list(r)+[dark.get(c,c) for c in r[-2::-1]]):
            if c!=".": R[y][x]=c
    for y,r in enumerate(("LLLLLLL","LWWLMML","LWWLMML","DWWLMMD",".DWLMD.","..DLD..")):         # a plain shield on the chest
        for x,c in enumerate(r):
            if c!=".": R[16+y][9+x]=c
    for x in range(3,22): R[41][x]="L" if x<19 else "M";R[42][x]="D"
    R=[[c for x,c in enumerate(r) if x not in SLIM[1]] for y,r in enumerate(R) if y not in SLIM[0]]
    return plot(["".join(r) for r in R],dict(W="f6f1e6",L="d6d0ca",M="b0a9ac",D="8a848e",E="68636f",F="504c5a",k="211f2a",N="2a2833",G="c4bcb8",H="f6f1e6",B="68636f"))
