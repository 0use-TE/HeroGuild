"""The whirlwind out of the bottle. One ribbon of wind climbs in a widening spiral round a darker body, with a bright upper lip and bright strokes that run along it, and lets go at the top.
After one loop every turn of the ribbon stands where the next one stood, so 8 frames turn for ever. 5 frames of growing, 8 that loop, 5 of flying apart; the foot stands at (56,94) of a 112x98 cell."""
import math
from PIL import Image
W,H,CX,FOOT=112,98,56,94
INK=(20,28,44,255);DEEP=(44,98,112,255);MID=(98,176,176,255);PALE=(176,228,214,255);WHITE=(250,255,250,255);BODY=((118,188,188,255),(84,152,162,255),(58,116,134,255))
DUST=((246,240,226,255),(218,206,186,255),(176,160,146,255))
GROW,LOOP,END=5,8,5
TURNS=6
def whirl(t,size=1.,gone=0.):
    """t: place in the loop, 0..1; size: how far it has grown; gone: how far it has come apart"""
    tau=2*math.pi;f=Image.new("RGBA",(W,H));p=f.load();tall=74*size
    def put(x,y,c):
        x=round(x);y=round(y)
        if 0<=x<W and 0<=y<H: p[x,y]=c
    def at(u): return CX+(math.sin(tau*(t-u*.8))*4.5*u**.7+math.sin(u*5.2)*5)*size
    def wide(u): return (3.2+25*u**1.5)*(.35+.65*size)*(1+.6*gone)
    def dust(front):
        for i in range(15):
            a=tau*(i+2*t)/15;s=math.sin(a)
            if (s>=0)!=front: continue
            b=(i*7%15)/15*0+.5+.5*math.sin(a*3+tau*t);r=(1.7+1.5*b)*(1-gone)*min(1,size*1.3);X=CX+math.cos(a)*(15+3*b+20*gone)*(.45+.55*size);Y=FOOT-1.5+s*2.4-b*1.6-gone*4
            for y in range(-6,7):
                for x in range(-7,8):
                    if (x/1.2)**2+y*y<=r*r: put(X+x,Y+y,DUST[0 if y+x*.3<-r*.1 else 1 if y+x*.2<r*.5 else 2])
    pts=[];n=TURNS*400
    for k in range(2*n+2):                           # a broad ribbon, and a thin bright one half a turn behind it
        two=k>n;v=k%(n+1)/n*TURNS;u=v/TURNS;a=tau*(v-t+.5*two);R=wide(u)*(1+.07*math.sin(v*2.3))
        if u>.86: R*=1+(u-.86)*1.5
        th=(1.8+7.6*u)*(.5+.5*size)*min(1,v*1.5)*min(1,(TURNS-v)/.7)*(1-.72*gone)*(.34 if two else 1)
        pts.append((v,u,a,at(u)+math.cos(a)*R,FOOT-5-tall*u**.9-gone*8*u+math.sin(a)*R*.27,th,(.62*(v-t)-t+.3*two)%1))
    pts.sort(key=lambda q:q[0]);dust(False)
    for v,u,a,x,y,th,q in pts:                       # the far side of the ribbon, thin and dark
        if math.sin(a)<0 and th>.8 and not(gone and (q+gone*.7)%1>1-gone*.8):
            for i in range(max(1,round(th*.45))): put(x,y-i,BODY[1] if i else DEEP)
    if gone<.35:
        for i in range(int(tall*.9)):                # the body it winds round
            u=(i/tall)**(1/.9);r=wide(u)*.84;m=at(u)
            for x in range(round(m-r),round(m+r)+1): put(x,FOOT-4-i,BODY[0 if x-m<-r*.45 else 1 if x-m<r*.4 else 2])
    for v,u,a,x,y,th,q in pts:
        if math.sin(a)<0 or th<.5: continue
        if gone and (q+gone*.7)%1>1-gone*.8: continue
        n_=max(1,round(th*(.5+.5*math.sin(a))))
        for i in range(n_):
            e=(i+.5)/n_;c=PALE if e<.45 else MID if e<.8 else DEEP
            if q<.46 and e<.75-abs(q-.2)*1.9: c=WHITE
            put(x,y-n_+1+i,c)
    s=f.copy().load()                                # ink round everything, as everybody else has
    for y in range(H):
        for x in range(W):
            if s[x,y][3]==0 and any(0<=x+a<W and 0<=y+b<H and s[x+a,y+b][3]==255 for a,b in((1,0),(-1,0),(0,1),(0,-1))): p[x,y]=INK
    dust(True)
    return f
def everything():
    L=[whirl((i-GROW)/LOOP%1,(.22,.45,.72,.95,1.06)[i]) for i in range(GROW)]+[whirl(i/LOOP) for i in range(LOOP)]+[whirl(i/LOOP%1,1.04+i*.03,(i+1)/END*.92) for i in range(END)]
    o=Image.new("RGBA",(W*len(L),H))
    for i,f in enumerate(L): o.paste(f,(i*W,0))
    return {"fx_whirl":o}
if __name__=="__main__":
    import sys
    o=everything()["fx_whirl"];n=o.width//W;b=Image.new("RGBA",(W*6,H*3),(62,72,120,255))
    for i in range(n): f=o.crop((i*W,0,i*W+W,H));b.paste(f,(i%6*W,i//6*H),f)
    b.resize((b.width*3,b.height*3),0).save(sys.argv[1])
