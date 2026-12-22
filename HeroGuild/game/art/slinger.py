"""The goblin who throws stones: the pack's own goblin, frame by frame, with the axe taken out of his hands, a red rag round his head and a stone instead."""
from PIL import Image
from sprites import load,cut,strip,hx
BLACK=(0,0,0,255);RED,DARK=hx("c8463c"),hx("8c2c30");STONE=("..kkk..",".kLMMk.","kLMMMDk","kMMMDDk",".kDDDk.","..kkk..");TONE=dict(k=BLACK,L=hx("e2dcd4"),M=hx("a89f9c"),D=hx("6c6468"))
def top(f):
    """where the head begins: the first row, looking only at the middle, with its six pixels of outline"""
    q=f.load()
    for y in range(30,60):
        for x in range(42,56):
            if all(q[x+i,y][3] for i in range(6)) and not q[x-1,y][3] and not q[x+6,y][3]: return x,y
def bare(f,keep):
    """only the pixels that belong to him, and the line closed again where the axe was"""
    X,Y=top(f);q=f.load();ink=q[X,Y];o=Image.new("RGBA",f.size);r=o.load()
    for y in range(100):
        for x in range(100):
            if q[x,y][3] and keep(x-X,y-Y): r[x,y]=q[x,y]
    for x,y in [(x,y) for y in range(1,99) for x in range(1,99) if r[x,y][3] and r[x,y]!=ink]:
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if not r[x+a,y+b][3]: r[x+a,y+b]=ink
    return o,X,Y,ink
def rag(o,X,Y,ink,flap=0):
    if ink!=BLACK: return o
    r=o.load()
    for x in range(X-3,X+8):
        if r[x,Y+3][3] and r[x,Y+3]!=BLACK: r[x,Y+3]=RED
        if r[x,Y+2][3] and r[x,Y+2]!=BLACK and x<X+1: r[x,Y+2]=RED
    for i,(a,b) in enumerate(((-3,3),(-4,3+flap),(-5,4+flap),(-3,4))):
        r[X+a,Y+b]=RED if i<3 else DARK
    for a,b in((-3,2),(-4,2+flap),(-5,3+flap),(-6,4+flap),(-5,5+flap),(-4,4+flap),(-4,5)):
        if r[X+a,Y+b] not in(RED,DARK): r[X+a,Y+b]=BLACK
    return o
def stone(o,x,y):
    for j,l in enumerate(STONE):
        for i,c in enumerate(l):
            if c!='.': o.putpixel((x+i,y+j),TONE[c])
    return o
SIDE=lambda a,b:a<9 if b<8 else a<8
def everything(ROOT):
    B=ROOT+"/BaseAsset/Characters(100x100 split)/Orc/Orc/Orc_";F={k:cut(load(B+k+".png")) for k in("Idle","Walk","Hurt","Death","Attack01","Attack02")};O={}
    def down(f): o=f.copy();o.paste((0,0,0,0),(55,0,100,100));return stone(o,58,51)
    def held(f,n): o,X,Y,k=bare(f,SIDE);return stone(rag(o,X,Y,k,n%2),X+6,Y+7)
    for a in("Idle","Walk"): O["orcs_"+a.lower()]=strip([held(f,i//2) for i,f in enumerate(F[a])])
    O["orcs_hurt"]=strip([rag(*bare(f,SIDE)) for f in F["Hurt"]]);O["orcs_death"]=strip([rag(*bare(f,SIDE)) if i<2 else down(f) for i,f in enumerate(F["Death"])])
    up=lambda a,b:b>=0 and (a>=-1 if b<3 else a>=-5)
    def raised(f,dx=0,dy=0): o,X,Y,k=bare(f,up);return stone(rag(o,X,Y,k),X-8+dx,Y-3+dy)
    def out(f):
        """the arm that has just let go"""
        o,X,Y,k=bare(f,lambda a,b:a<9 if b<9 else a<8 if b==10 else a<5 if b==11 else a<6);r=o.load();skin=r[X+2,Y+1]
        for i in range(4): r[X+6+i,Y+9]=skin if i<3 else BLACK;r[X+6+i,Y+8]=r[X+6+i,Y+10]=BLACK
        return rag(o,X,Y,k,1)
    A,C=F["Attack01"],F["Attack02"];O["orcs_attack01"]=strip([held(F["Idle"][0],0),raised(C[1]),raised(C[2],-1,1),raised(C[1]),out(A[5]),out(A[5])]);O["fx_rock"]=stone(Image.new("RGBA",(7,6)),0,0);return O
