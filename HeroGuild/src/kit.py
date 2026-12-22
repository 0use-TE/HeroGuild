"""Pixel-set toolkit. The ruler for everything: a person is 18 px tall. Door 27, counter 10, table 8, bottle 4, book 3, candle 2+flame."""
import random,math
import numpy as np
from PIL import Image,ImageDraw
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def sc(c,f): c=hx(c) if isinstance(c,str) else c;return tuple(max(0,min(255,round(v*f))) for v in c[:3])
def mixc(a,b,k): a=hx(a) if isinstance(a,str) else a;b=hx(b) if isinstance(b,str) else b;return tuple(round(x+(y-x)*k) for x,y in zip(a,b))
class Set:
    def __init__(s,w,h=135,bg='000000',seed=1):
        s.w,s.h=w,h;s.im=Image.new("RGB",(w,h),hx(bg));s.d=ImageDraw.Draw(s.im);s.e=Image.new("L",(w,h),0);s.ed=ImageDraw.Draw(s.e);s.q=random.Random(seed);s.lights=[]
    def c(s,c): return hx(c) if isinstance(c,str) else c
    def r(s,x,y,w,h,c,em=False):
        if w>0 and h>0:
            s.d.rectangle((x,y,x+w-1,y+h-1),fill=s.c(c))
            s.ed.rectangle((x,y,x+w-1,y+h-1),fill=255 if em else 0)
    def p(s,x,y,c,em=False):
        if 0<=x<s.w and 0<=y<s.h:
            s.im.putpixel((int(x),int(y)),s.c(c))
            s.e.putpixel((int(x),int(y)),255 if em else 0)
    def poly(s,pts,c): s.d.polygon(pts,fill=s.c(c))
    def ln(s,a,b,c): s.d.line((*a,*b),fill=s.c(c))
    def grad(s,y0,y1,cols,x0=0,x1=None,em=False):
        x1=x1 or s.w;n=len(cols)-1;A=np.array(s.im);C=np.array([hx(k) for k in cols],float);t=np.linspace(0,n,y1-y0)
        Y,X=np.mgrid[y0:y1,x0:x1];T=t[:,None]+0*X;i=np.minimum(n-1,T.astype(int));f=T-i
        up=(f*3+BAY[Y%4,X%4]).astype(int)/3                                              # three in-between tones, dithered
        A[y0:y1,x0:x1]=(C[i]+(C[i+1]-C[i])*np.minimum(1,up)[...,None]).astype(np.uint8);s.im.paste(Image.fromarray(A))
        if em: s.ed.rectangle((x0,y0,x1-1,y1-1),fill=255)
    # ---- materials
    def boards(s,x,y,w,h,c,bw=6,j=.09):
        a=x
        while a<x+w:
            k=min(bw+s.q.choice((-1,0,0,1)),x+w-a);t=sc(c,1+s.q.uniform(-j,j));s.r(a,y,k,h,t);s.r(a,y,1,h,sc(c,.62));s.r(a+1,y,1,h,sc(t,1.12))
            for _ in range(h//12+1):
                gy=y+s.q.randrange(max(1,h-3));s.r(a+2+s.q.randrange(max(1,k-2)),gy,1,s.q.randint(2,6) if gy+6<y+h else 1,sc(t,.82))
            a+=k
    def stones(s,x,y,w,h,c,bh=5,bw=(7,12),j=.12):
        yy=y;row=0
        while yy<y+h:
            hh=min(bh,y+h-yy);a=x-s.q.randint(0,6)
            while a<x+w:
                k=s.q.randint(*bw);x0,x1=max(a,x),min(a+k,x+w)
                if x1>x0:
                    t=sc(c,1+s.q.uniform(-j,j));s.r(x0,yy,x1-x0,hh,t);s.r(x0,yy,x1-x0,1,sc(t,1.16));s.r(x0,yy+hh-1,x1-x0,1,sc(c,.66))
                    if a>=x: s.r(a,yy,1,hh,sc(c,.66))
                    if s.q.random()<.3: s.p(min(x1-1,x0+2+s.q.randrange(4)),yy+min(hh-1,2),sc(t,.8))
                a+=k
            yy+=hh
    def floor(s,y0,c,rows=(3,4,5,7,9,12),bw=26):
        y=y0
        for n,h in enumerate(rows):
            a=-s.q.randrange(bw)
            while a<s.w:
                k=s.q.randint(bw-8,bw+14)+n*4;t=sc(c,1+s.q.uniform(-.1,.1));s.r(a,y,k,h,t);s.r(a,y,k,1,sc(t,1.13));s.r(a,y,1,h,sc(c,.6))
                for _ in range(2): gx=a+s.q.randrange(max(1,k-8));s.r(gx,y+s.q.randrange(1,max(2,h)),s.q.randint(4,10),1,sc(t,.86))
                a+=k
            s.r(0,y+h-1,s.w,1,sc(c,.6));y+=h
    def beam(s,x,y,w,h,c='5a3826'):
        s.r(x,y,w,h,c);v=h>w
        if v: s.r(x,y,1,h,sc(c,1.45));s.r(x+w-1,y,1,h,sc(c,.55))
        else: s.r(x,y,w,1,sc(c,1.45));s.r(x,y+h-1,w,1,sc(c,.5))
        for _ in range(max(w,h)//9): 
            if v: s.r(x+s.q.randrange(1,max(2,w-1)),y+s.q.randrange(h),1,min(4,h),sc(c,.78))
            else: s.r(x+s.q.randrange(w),y+s.q.randrange(1,max(2,h-1)),min(5,w),1,sc(c,.78))
    # ---- props, all measured against an 18 px person
    def shade(s,x,y,w,k=.7):
        A=np.array(s.im);Y,X=np.mgrid[0:s.h,0:s.w];m=((X-x)/max(1,w))**2+((Y-y)/2.2)**2<=1;A[m]=(A[m]*k).astype(np.uint8);s.im.paste(Image.fromarray(A))
    def barrel(s,x,y,c='8a5636'):
        s.shade(x+4,y,7);s.r(x+1,y-11,7,11,c);s.r(x,y-9,9,7,c);s.r(x+2,y-11,2,11,sc(c,1.25));s.r(x+7,y-10,1,9,sc(c,.65));s.r(x,y-9,9,1,'4a4a56');s.r(x,y-4,9,1,'4a4a56');s.r(x+2,y-9,2,1,'9a9aa8');s.r(x+2,y-4,2,1,'9a9aa8');s.r(x+1,y-11,7,1,sc(c,.55))
    def crate(s,x,y,w=10,h=9,c='a87444'):
        s.shade(x+w/2,y,w*.65);s.r(x,y-h,w,h,sc(c,.55));s.r(x+1,y-h+1,w-2,h-2,c);s.r(x+1,y-h+1,w-2,1,sc(c,1.25));s.ln((x+1,y-2),(x+w-2,y-h+1),sc(c,.72))
        for k in range(3,h-1,3): s.r(x+1,y-h+k,w-2,1,sc(c,.8))
    def table(s,x,y,w=24,c='9c643e',things=True):
        s.shade(x+w/2,y,w*.55);s.r(x+2,y-6,2,6,sc(c,.5));s.r(x+w-4,y-6,2,6,sc(c,.5));s.r(x,y-8,w,2,c);s.r(x,y-8,w,1,sc(c,1.35));s.r(x,y-6,w,1,sc(c,.5))
        if things:
            for a in range(x+3,x+w-3,6):
                k=s.q.randrange(4)
                if k==0: s.r(a,y-11,2,3,'d8b070');s.r(a,y-11,2,1,'fff4dc');s.p(a+2,y-10,'a07c48')
                elif k==1: s.r(a,y-9,4,1,'d8d4cc');s.r(a+1,y-10,2,1,'c0703c')
                elif k==2: s.r(a,y-12,1,4,'4f8a62');s.r(a+1,y-11,1,3,'3a6a4a')
                else: s.r(a,y-9,3,1,'eee2c4')
    def stool(s,x,y,c='8a5636'): s.r(x,y-5,6,2,c);s.r(x,y-5,6,1,sc(c,1.3));s.r(x+1,y-3,1,3,sc(c,.55));s.r(x+4,y-3,1,3,sc(c,.55))
    def bottle(s,x,y): c=s.q.choice(('7fc4a0','e08a5c','86aee0','e0b04c','b06cb0'));s.r(x,y-3,2,3,c);s.p(x,y-4,sc(c,.7));s.p(x,y-3,sc(c,1.4))
    def books(s,x,y,w):
        a=x
        while a<x+w: h=s.q.choice((3,4,4,5));c=s.q.choice(('a8423c','3a5c98','4f7a52','7a5a9a','b88a44','5a4a4a'));s.r(a,y-h,1,h,c);s.p(a,y-h+1,sc(c,1.5));a+=1 if s.q.random()<.92 else 2
    def shelf(s,x,y,w,kind=0):
        s.r(x,y,w,1,'8a5636');s.r(x,y+1,w,1,'3a2018');a=x+1
        while a<x+w-3:
            k=s.q.random()
            if k<.45: n=s.q.randint(4,8);n=min(n,x+w-1-a);s.books(a,y,n);a+=n+1
            elif k<.85: s.bottle(a,y);a+=3
            else: s.r(a,y-3,4,3,'c8a878');s.r(a,y-3,4,1,'e8d0a0');a+=5
    def candle(s,x,y,on=True): s.r(x,y-2,1,2,'efe2c0');(s.p(x,y-3,'ffd070',True),s.p(x,y-4,'ff9a3c',True)) if on else None
    def lantern(s,x,y,lit=True):
        s.p(x+1,y,'3a3440');s.r(x,y+1,4,5,'3a3440');s.r(x+1,y+2,2,3,'ffdc8c',lit)
        if lit: s.lights.append((x+2,y+3,30,(1,.72,.4),.6))
    def banner(s,x,y,w,h,c='3a5c98'):
        s.r(x-1,y-1,w+2,1,'c99a4b');s.r(x,y,w,h,c);s.r(x,y,1,h,sc(c,1.3));s.r(x+w-2,y,2,h,sc(c,.72));m=x+w//2
        for i in range(w//2): s.r(x+i,y+h,1,(w//2-i)//1,c);s.r(x+w-1-i,y+h,1,(w//2-i)//1,sc(c,.72))
        R=max(2,w//3-1);s.d.ellipse((m-R,y+3,m+R,y+3+2*R),fill=hx('f0d890'));s.r(m,y+2,1,2*R+3,'e8eef6');s.r(m-1,y+2*R+4,3,1,'c99a4b')
    def glassw(s,x,y,w,h,c=('ffe9ae','fff6d4'),fr='4a2c22',em=True):
        s.r(x-1,y-1,w+2,h+2,fr);s.r(x,y,w,h,c[0],em);s.r(x,y,w//2,h//2,c[1],em)
        for a in range(x+3,x+w,4): s.r(a,y,1,h,fr)
        for a in range(y+4,y+h,5): s.r(x,a,w,1,fr)
        s.r(x-2,y+h+1,w+4,1,sc(fr,1.6))
    def leaves(s,x,y,w,h,c,n=None,hi=1.35):
        for _ in range(n or w*h//5):
            a,b=s.q.uniform(-1,1),s.q.uniform(-1,1)
            if a*a+b*b>1: continue
            t=sc(c,(.72 if b>.25 else 1 if b>-.35 else hi)*s.q.uniform(.9,1.1));px=x+a*w/2;py=y+b*h/2;s.r(round(px),round(py),2,1,t);s.p(round(px),round(py)+1,sc(t,.85))
    def tree(s,x,y,h,c='4a7a4c',tr='5a3c2c'):
        s.shade(x,y,h*.32);s.r(x-1,y-h//2,3,h//2,tr);s.r(x-1,y-h//2,1,h//2,sc(tr,1.4))
        for a,b,w in((0,.66,.75),(-.2,.55,.5),(.22,.56,.5),(0,.84,.5)): s.d.ellipse((x+a*h-w*h/2,y-b*h-w*h*.36,x+a*h+w*h/2,y-b*h+w*h*.36),fill=sc(c,.62))
        for a,b,w in((0,.62,.8),(-.2,.55,.5),(.22,.56,.5),(0,.84,.55)): s.leaves(x+a*h,y-b*h,int(w*h),int(w*h*.74),c)
    def pine(s,x,y,h,c='35604a'):
        s.r(x,y-h//5,1,h//5,'4a3226');n=max(3,h//5)
        for k in range(n):
            t=k/n;w=(1-t)*h*.26+1;yy=y-h//6-int(t*h*.84)
            for j in range(h//n+2):
                q=w*(j+1)/(h//n+2);s.r(round(x-q),yy-h//n-1+j,round(q*2)+1,1,sc(c,.8+.25*t));s.r(round(x-q),yy-h//n-1+j,max(1,round(q*.7)),1,sc(c,1.15+.2*t))
    # ---- light
    def bake(s,amb,lights=(),steps=10,cap=1.7,over=None):
        """multiply the paint by coloured light, in dithered steps so it still reads as pixel art"""
        Y,X=np.mgrid[0:s.h,0:s.w];L=np.ones((s.h,s.w,3))*np.array(amb)
        for l in list(lights)+s.lights:
            x,y,r,c,k=l[:5];sq=l[5] if len(l)>5 else 1.
            L+=(np.clip(1-np.sqrt((X-x)**2+((Y-y)*sq)**2)/r,0,1)**1.6*k)[...,None]*np.array(c)
        if over is not None: L*=over[...,None] if over.ndim==2 else over
        L=np.minimum(cap,np.floor(L*steps+BAY[Y%4,X%4][...,None])/steps);A=np.array(s.im,float);E=np.array(s.e)>0
        return Image.fromarray(np.where(E[...,None],A,np.clip(A*L,0,255)).astype(np.uint8))
def beamfield(w,h,quads):
    """soft shafts of light: (x top left, x top right, y top, x bottom left, x bottom right, y bottom, strength)"""
    Y,X=np.mgrid[0:h,0:w];o=np.zeros((h,w))
    for a,b,y0,c,d,y1,k in quads:
        t=np.clip((Y-y0)/(y1-y0),0,1);l=a+(c-a)*t;r=b+(d-b)*t;m=(Y>=y0)&(Y<=y1);e=np.clip(np.minimum(X-l,r-X)/4,0,1);o=np.maximum(o,m*e*k*(1-.55*t))
    return o
