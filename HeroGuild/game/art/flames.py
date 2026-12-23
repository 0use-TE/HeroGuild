"""Fire. One tongue is drawn as five nested shapes (dark rim to white heart), and each shape has its own row in the sheet: the game draws the first row of all tongues, then the second row of all of them, so that tongues side by side run together into one body of fire.
The colours are those of the wizard's fireball in the pack. 8 frames that loop, two different tongues in a sheet."""
import math
from PIL import Image
TONES=((0x9f,0x32,0x32),(0xd9,0x5e,0x38),(0xed,0x98,0x4b),(0xff,0xc5,0x68),(0xff,0xf6,0xd8))
SIZE={"s":(16,20,4.6,12),"m":(22,34,6.6,21),"l":(28,48,8.6,31)}      # cell, half width at the widest, height of the body
SHRINK=((1,1),(.84,.86),(.66,.68),(.47,.49),(.27,.3))
def tongue(w,h,W,H,k,t,v):
    f=Image.new("RGBA",(w,h));p=f.load();sw,sh=SHRINK[k];c=(*TONES[k],255);tau=2*math.pi;ph=v*.37
    def cx(u): return w/2-.5+W*.75*u**1.3*math.sin(tau*(t-u*.75+ph))+(1.5 if v else -1.5)*u
    for y in range(h):
        u=(h-1-y)/H                                                  # 0 at the foot, 1 at the tip of the outermost shape
        q=(u-.02*k)/sh
        if 0<=q<1:
            r=W*sw*((.72+1.1*q) if q<.25 else (1-(q-.25)/.75)**.8)*(1+.2*math.sin(tau*(1.6*u-t*2+ph)))
            m=cx(u)
            for x in range(w):
                if abs(x-m)<=r: p[x,y]=c
    # curls that have come away: a drop with a bite out of it, rising and shrinking
    for j in(0,1):
        s=(t+j*.5+ph)%1;R=W*(.52-.42*s)*(1-.2*k)
        if k>3 or R<.8: continue
        Y=h-1-H*(.72+.62*s);X=cx(.8)+(1 if (j+v)%2 else -1)*(W*.35+W*.5*s);d=1 if (j+v)%2 else -1
        for y in range(max(0,int(Y-R*2)),min(h,int(Y+R*2)+1)):
            for x in range(w):
                a,b=x-X,(y-Y)*.72
                if a*a+b*b<=R*R and (a-d*R*.75)**2+(b+R*.35)**2>(R*.72)**2: p[x,y]=c
    return f
def everything():
    O={}
    for n,(w,h,W,H) in SIZE.items():
        o=Image.new("RGBA",(w*16,h*5))
        for k in range(5):
            for i in range(16): o.paste(tongue(w,h,W,H,k,i%8/8,i//8),(i*w,k*h))
        O["fx_fire_"+n]=o
    return O
