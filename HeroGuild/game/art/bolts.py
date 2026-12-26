"""The archer's arrows in flight: the pack's own arrow turned to thirty-two directions, and the great arrow that ends the third skill, in the same colours at the same pixel size"""
import math
from PIL import Image
INK=(34,2,29,255);N=32;CELL=25
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))+(255,)
def rim(im):
    """one dark dot round everything"""
    o=im.copy();a=im.load();p=o.load();w,h=im.size
    for y in range(h):
        for x in range(w):
            if not a[x,y][3] and any(0<=x+i<w and 0<=y+j<h and a[x+i,y+j][3] for i,j in((1,0),(-1,0),(0,1),(0,-1))): p[x,y]=INK
    return o
def turned(arrow):
    """frame i looks i/32 of a turn clockwise from the right; the arrow's middle is the middle of the cell"""
    a=arrow.crop(arrow.getbbox());w,h=a.size;src=a.load();F=[]
    for i in range(N):
        t=i*2*math.pi/N;c,s=math.cos(t),math.sin(t);o=Image.new("RGBA",(CELL,CELL));p=o.load();m=CELL//2
        for y in range(1,CELL-1):
            for x in range(1,CELL-1):
                u=(x-m)*c+(y-m)*s+(w-1)/2;v=-(x-m)*s+(y-m)*c+(h-1)/2;u,v=math.floor(u+.5),math.floor(v+.5)
                if 0<=u<w and 0<=v<h and src[u,v][3] and src[u,v]!=INK: p[x,y]=src[u,v]
        F.append(rim(o))
    s=Image.new("RGBA",(CELL*N,CELL));[s.paste(f,(i*CELL,0)) for i,f in enumerate(F)];return s
def great():
    """17 by 50, head down, its point in the middle of the last row"""
    W,H=17,50;o=Image.new("RGBA",(W,H));p=o.load();C=W//2
    wood=[hx(c) for c in('d8b0a0','af8f88','8d675f')];steel=[hx(c) for c in('f4fbff','b4ccd8','6e8897','2b405f')];wing=[hx(c) for c in('dff2f8','a0b8c4','6e8897','425c6b')]
    for y in range(1,H-1):
        if y>=35:
            w=round((H-2-y)*6/13)
            for x in range(-w,w+1): p[C+x,y]=steel[3] if x==w and w>1 else steel[0] if x<0 and x<=-w+1 else steel[1] if x<0 else steel[1] if x==0 else steel[2]
        elif y>=33:
            for x in range(-2,3): p[C+x,y]=hx('f0c860') if x<1 else hx('b07830')
        else:
            for x in(-1,0,1): p[C+x,y]=wood[x+1]
        if y<=17:                                        # three pairs of feathers, swept back
            k=min(6,2+y) if y<12 else 6-(y-12)
            if k>1:
                for x in range(2,k+1):
                    for d in(-1,1): p[C+d*x,y]=wing[3] if y%5==0 else wing[(0 if x<4 else 1) if d<0 else (1 if x<4 else 2)]
    return rim(o)
def everything(O): return dict(fx_bolt=turned(O["fx_arrow"]),fx_greatbolt=great())
