"""What a beaten room leaves behind: a chest that springs open, the light that comes out of it, and gold coins. The colours of the gold gate."""
import math
import numpy as np
from PIL import Image
from sprites import hx,strip
from falls import ray,lay,rim,moved
INK=hx('140c14');W,H,G,C=40,40,36,20            # a cell, the ground in it, the middle
WOOD=[hx(c) for c in('c88448','a0602c','7c441c','50280f')]
BAND=[hx(c) for c in('fff0a8','f0b83c','b4741c','704010')]
STONE=[hx(c) for c in('ffb0a0','e04838','8c1c20')]
GLOW=[hx(c) for c in('a05c1c','eca838','fce08c')]
def chest(lid,squash=0,lit=False):
    """lid: 0 shut, 1 ajar, 2 half way, 3 thrown back"""
    A,B,S,L=WOOD,BAND,STONE,GLOW;o=np.zeros((H,W,4),np.uint8);r=13
    def box(x0,y0,x1,y1,c): o[y0:y1+1,x0:x1+1]=c
    top=G-10+squash
    box(C-r,top,C+r-1,G,A[1]);box(C-r,top,C+r-1,top,A[0]);box(C-r,top+5,C+r-1,top+5,A[2]);box(C-r,top+6,C+r-1,top+6,A[0]);box(C-r,G-1,C+r-1,G,A[2]);box(C-r,G,C+r-1,G,A[3])   # two planks
    for x in(C-r,C+r-4):                                                                                       # iron at both ends
        box(x,top,x+3,G,B[1]);box(x,top,x,G,B[0]);box(x+3,top,x+3,G,B[2]);box(x,G,x+3,G,B[3]);o[top+3,x+1]=o[G-3,x+1]=B[3]
    box(C-r,top,C+r-1,top,B[1]);box(C-r,top+1,C+r-1,top+1,B[2])
    def lidbox(y1,h,inside):
        for j in range(h):
            y=y1-j;k=0 if j<h-3 else (1,2,4)[j-h+3];x0,x1=C-r+k,C+r-1-k
            if inside: box(x0,y,x1,y,A[3] if j>1 else A[2]);box(x0,y,x0+1,y,B[2]);box(x1-1,y,x1,y,B[3])
            else:
                box(x0,y,x1,y,A[1] if j<h-2 else A[0])
                for x in(C-r,C+r-4):
                    for i in range(4):
                        if x0<=x+i<=x1: o[y,x+i]=B[0] if i==0 or j==h-1 else B[2] if i==3 else B[1]
        if inside: box(C-r+4,y1-h+1,C+r-5,y1-h+1,B[1])
    if lid==0:
        lidbox(top-1,8,False);box(C-r,top-1,C+r-1,top-1,A[3])
        box(C-3,top-3,C+2,top+4,B[1]);box(C-3,top-3,C+2,top-3,B[0]);box(C-3,top+4,C+2,top+4,B[3]);box(C+2,top-2,C+2,top+3,B[2]);box(C-1,top-1,C,top+1,S[1]);o[top-1,C-1]=S[0];o[top+1,C]=S[2]
    elif lid==1:
        box(C-r+1,top-3,C+r-2,top-1,L[2]);box(C-r+3,top-2,C+r-4,top-2,hx('ffffff'));lidbox(top-4,8,False)
    else:
        n=7 if lid==2 else 9;lidbox(top-3,n,True);box(C-r+1,top-2,C+r-2,top-1,L[1] if lit or lid==2 else L[0])
        if lit or lid==2:
            box(C-r+3,top-2,C+r-4,top-2,L[2])
            for x in range(C-r+3,C+r-3): o[top-3-(x*7%3>0),x]=L[1] if x%3 else L[0]
        box(C-2,top,C+1,top+3,B[1]);box(C-2,top,C+1,top,B[0]);box(C-2,top+3,C+1,top+3,B[3]);box(C-1,top+1,C,top+2,S[1])
    m=o[...,3]>0;o[rim(m)]=INK
    return Image.fromarray(o)
def light():
    """7 frames of 84x76, the mouth of the chest at (42,60): a fan of light, longest at once, gone soon"""
    Y,X=np.mgrid[0:76,0:84].astype(float);F=[]
    for i,(s,e,k) in enumerate(((2,24,3.6),(3,50,5),(8,56,4.6),(20,58,3.8),(33,58,2.8),(44,58,1.8),(52,58,1))):
        L=[np.zeros(X.shape,bool) for _ in range(3)]
        for n,a in enumerate((90,68,112,46,134,28,152)): z=(1,.86,.86,.7,.7,.5,.5)[n];ray(L,X,Y,42,60,a,s*z,e*z,k*(1 if n<3 else .75))
        for m in L: m&=Y<=60
        F.append(Image.fromarray(lay(X.shape,L,GLOW)))
    return strip(F)
def coin():
    """9x9 cells: 0-3 turning in the air, 4 lying flat"""
    A=[hx(c) for c in('fff4b8','f8c840','c88420','6c3c10')];F=[];Y,X=np.mgrid[0:9,0:9].astype(float)
    for w,h in((3.4,3.4),(2.2,3.4),(.9,3.4),(2.2,3.4),(3.4,1.6)):
        m=((X-4)/w)**2+((Y-4)/h)**2<=1;o=np.zeros((9,9,4),np.uint8);o[rim(m)]=A[3];o[m]=A[1];o[m&~moved(m,1,1)]=A[0];o[m&~moved(m,-1,-1)]=A[2]
        if w>3 and h>3: o[3:6,4]=A[2]
        F.append(Image.fromarray(o))
    return strip(F)
def everything(): return dict(fx_coin=coin(),fx_chest=strip([chest(0),chest(0,1),chest(1),chest(2),chest(3,lit=True),chest(3)]),fx_chestglow=light())
if __name__=="__main__":
    import sys
    O=everything();b=Image.new("RGBA",(600,sum(o.height+4 for o in O.values())),(96,72,84,255));y=0
    for o in O.values(): b.alpha_composite(o,(0,y));y+=o.height+4
    b.resize((b.width*2,b.height*2),0).save(sys.argv[1])
