"""The ruined keep at night: the first room in the new look. Cold moonlight, warm torches; what is behind the fighters stays dark and quiet, a black frame of stone and weeds passes in front of the lens."""
import json,os
import numpy as np
from PIL import Image
from film import Flat,bands,cloud,peaks,hx,RAMP
from sprites import load,cut,strip
NIGHT=(.60,.68,1.02);COLD=(.44,.54,.92)
def out(c): return Image.fromarray(np.dstack([np.clip(c,0,255),np.full(c.shape[:2],255)]).astype(np.uint8),"RGBA")
def tone(im,cols):
    """repaint a layer in a few chosen tones, dark to light"""
    a=np.array(im).astype(float);m=a[...,3]>0;y=(a[...,:3]*(.3,.59,.11)).sum(2);q=np.quantile(y[m],np.linspace(0,1,len(cols)+1)[1:-1]);P=np.array([hx(c) for c in cols],float);a[m,:3]=P[np.digitize(y[m],q)];return Image.fromarray(a.astype(np.uint8))
def sky():
    c=bands(320,180,"0e1030 141a42 1c2656 28366c 384a80 4c5e90",176,(226,52,.75,170),9,6);Y,X=np.mgrid[0:180,0:320];q=np.random.default_rng(4)
    for _ in range(70): x,y=q.integers(320),q.integers(96);c[y,x]=hx("8ea4d8" if q.random()<.6 else "dfe8ff")
    for r,k in((34,"44568c"),(29,"5c70a4"),(23,"dfe6f4")): c[np.hypot(X-226,Y-52)<r]=hx(k)
    for x,y,r in((219,46,5),(233,58,4),(229,42,2.4),(217,60,2.6)): c[np.hypot(X-x,Y-y)<r]=hx("b8c6e4")
    cloud(c,96,64,110,("2a3668","34427a","42528c"),3);cloud(c,262,82,130,("28346a","324078","3e4e88"),8);cloud(c,176,112,150,("2c3a6c","36467c","445690"),5);return out(c)
def loop(im): o=Image.new("RGBA",(im.width*2,im.height));o.paste(im,(0,0));o.paste(im.transpose(0),(im.width,0));return o
def far():
    p=Flat(420,180,6);q=p.q
    for x,h,w in((20,60,26),(66,92,20),(110,74,40),(168,112,24),(206,84,34),(262,66,22),(300,98,26),(350,70,40),(398,86,20)):
        p.r(x,150-h,w,h+30,'steel',2.6)
        for a in range(x-1,x+w,6): p.r(a,150-h-4,4,5,'steel',2.6)
        p.add(p.box(x,150-h,3,h),1)
        if q.random()<.7: p.put(p.box(x+w//2-1,150-h+10,3,7),'steel',1)
    p.put((p.Y>138+4*np.sin(p.X/23)),'steel',1.7);im=tone(p.bake(),("1c2750","24315e","2e3d70","3a4a80"));return loop(im)
def ring(p,cx,hw,top,bot,t,w=9):
    o=p.arch(cx,hw+w,top-w,bot);i=p.arch(cx,hw,top,bot);k=o&~i;p.bricks(k,'stone',t,8,12,.4);p.edge(k);return i
def mid():
    """a colonnade that has lost half its arches"""
    p=Flat(520,180,12);q=p.q
    for n,(x,broken) in enumerate(((60,0),(164,1),(268,0),(372,0),(470,1))):
        if not broken: ring(p,x,34,52,170,2.7)
        else:
            k=p.box(x-43,96,9,80)|p.box(x+35,74,9,100);p.bricks(k,'stone',2.6,8,12,.4)
        p.post(x-58,64 if n%2 else 40,15,130,'stone',2.9,False);p.slab(x-61,60 if n%2 else 36,21,5,'stone',3.8,False)
    p.bricks(p.Y>150+5*np.sin(p.X/31)+3*np.sin(p.X/9),'stone',2,7,13);im=tone(p.bake(),("121a38","19234a","222f5c","2d3c6c","3b4b7c"));return loop(im)
def near():
    p=Flat(640,180,21);q=p.q
    for x,h in((40,96),(210,150),(330,70),(500,128)):
        p.post(x,176-h,20,h+4,'stone',2.6,False);p.bricks(p.box(x+1,178-h,18,h),'stone',2.4,10,18,.4);p.slab(x-3,174-h,26,5,'stone',3.4,False)
        for i in range(5): y=176-h+q.integers(0,h-20);p.put(p.ell(x+q.integers(0,20),y,6,5),'pine',2.2)
    for x in range(0,640,34): p.bush(x+int(q.integers(0,20)),176,int(q.integers(14,24)),int(q.integers(8,16)),'pine',1.6,False)
    im=tone(p.bake(),("0e1430","141c3e","1b264c","24325a"));return loop(im)
def fire(p,x,y,L,r=58): p.r(x-1,y,3,9,'steel',2,True);p.slab(x-3,y-2,7,3,'steel',3);L.append((x,y-6,r,1.25,1))
def room(R):
    W,H=R["w"],R["h"];L=[];gy=lambda x:next(g[2] for g in R["ground"] if g[0]<=x<g[1])
    for x,y,*_ in R["lights"]: L.append((x,y,78,1.25,1))
    # ---- the hall behind the walkway
    p=Flat(W,H,31);q=p.q
    for x,top in((18,20),(128,64),(318,8),(438,36),(566,54)):
        b=gy(x);p.post(x,top,18,b-top,'stone',2.6,True);p.bricks(p.box(x+1,top+1,16,b-top-1),'stone',2.6,11,17,.35);p.add(p.box(x,top,4,b-top),.9);p.add(p.box(x+13,top,5,b-top),-.9);p.slab(x-4,top,26,6,'stone',3.4);p.slab(x-3,b-7,24,7,'stone',3)
    for cx,hw,top,b in((82,34,66,190),(378,48,62,190)):
        ring(p,cx,hw,top,gy(cx) if cx<230 else 176,2.6,8)
    for x,y,w,h in((196,140,40,50),(520,150,44,40)): p.bricks(p.box(x,y,w,h)&(p.Y>y+6*np.sin(p.X/5.)+4),'stone',2.4,8,13);p.edge(p.box(x,y+10,w,h-10)&(p.m<0))
    for x,y,h,m in((132,78,42,'red'),(320,24,54,'blue'),(442,50,46,'red')): p.cloth(x-1,y,16,h,m,3.4,lambda a,b:p.shield(a,b,3,'steel'))
    for x,y in((26,40),(330,96),(572,80),(440,120)):
        for i in range(7): p.put(p.ell(x+q.integers(-7,8),y+i*5,q.integers(3,6),3.2),'pine',2.6+(i%2)*.7)
    back=p.bake([(x,y,r,k*.9,w) for x,y,r,k,w in L],-.9,NIGHT,(1.35,.92,.62),4,back=.55)
    # ---- things in the light, and the ground
    p=Flat(W,H,32);q=p.q
    for x in(110,300,486):
        b=gy(x);p.post(x,b-20,13,20,'dark',2.9);p.r(x,b-15,13,2,'steel',4);p.r(x,b-6,13,2,'steel',4);p.put(p.ell(x+6,b-20,6,1.6),'dark',2)
    for x in(208,540): b=gy(x);p.slab(x,b-13,14,13,'dark',3);p.r(x+2,b-11,10,9,'dark',2.4);p.put(p.line([(x+2,b-11),(x+11,b-3)],2),'dark',3.6)
    for x in(170,412,600): b=gy(x);[p.put(p.line([(x+i*5,b),(x+i*5+5,b-16)],1),'steel',5-(i%2),True) for i in range(3)]
    for x in(50,250,352,460,580):
        b=gy(x)
        for i in range(4): p.put(p.ell(x+i*5,b-1,q.uniform(2,4.5),q.uniform(1.6,3.4)),'stone',3.4+q.uniform(-.5,.6),True)
    for x,y,*_ in R["lights"]: p.r(x-1,y+5,3,gy(x)-y-5,'dark',3,True);p.slab(x-4,y+3,9,3,'steel',3.4)
    for x0,x1,y in R["ground"]:
        k=p.box(x0,y,x1-x0,H-y);p.edge(k);p.bricks(k,'stone',3.1,10,19,.5);p.t-=k*np.clip((p.Y-y-6)/7,0,2.4);p.slab(x0,y,x1-x0,4,'cob',4.6,False)
        for x in range(x0+int(q.integers(4,18)),x1,int(q.integers(17,25))): p.add(p.box(x,y,1,4),-2.2)
        for _ in range((x1-x0)//22):
            x=int(q.integers(x0,x1-14));w=int(q.integers(7,18))
            for a in range(x,min(x+w,x1)): d=2+int(q.integers(0,4));p.r(a,y,1,d,'green',3.7);p.r(a,y,1,1,'green',5);(p.r(a,y-int(q.integers(1,4)),1,3,'green',4.4) if q.random()<.3 else None)
    p.r(0,H-1,W,1,'stone',0)
    for x,y,w in R["platforms"]:
        for a in(x+6,x+w-8):
            for b in range(0,y,4): p.r(a+(b//4)%2,b,1,3,'steel',3.4)
        p.slab(x,y,w,6,'dark',3.3);[p.add(p.box(a,y+1,1,5),-1.8) for a in range(x+9,x+w,11)];p.r(x+3,y+7,3,4,'dark',2,True);p.r(x+w-7,y+7,3,4,'dark',2,True);p.r(x+5,y-1,2,8,'steel',4.4);p.r(x+w-9,y-1,2,8,'steel',4.4)
    im=p.bake(L,-.35,(.72,.78,1.04),(1.32,1.0,.72),4);back.alpha_composite(im);return back
def front():
    """what passes close to the lens: no detail, only shape"""
    p=Flat(900,180,44);q=p.q;ink='steel'
    for x,o in((-22,0),(680,-1)): p.r(x,0,34,180,ink,1);p.r(x-6,0,46,16,ink,1);p.r(x-6,150,46,30,ink,1);p.r(x+(30 if o==0 else 2),0,2,180,ink,2)
    for x,w in((90,80),(330,60),(620,110)): p.put((p.Y<9+5*np.sin((p.X-x)/7.)+(p.X%5==0)*4)&(p.X>x)&(p.X<x+w),ink,1)
    for x in(250,740):
        for b in range(0,58,7): p.put(p.ell(x,b,2.4,3.6)&~p.ell(x,b,.9,2),ink,1)
    for x in range(60,900,3):
        if (x//60)%3 and q.random()<.8: h=int(q.integers(5,19));p.put(p.line([(x,180),(x+int(q.integers(-4,5)),180-h)],1+(h>12)),ink,1)
    a=np.array(p.bake());m=a[...,3]>0;a[m,:3]=hx("090b1a");a[m&(p.t>1.5),:3]=hx("121630");a[m,3]=255;return Image.fromarray(a)
def bones(ROOT):
    """the garrison: the pack's skeletons as they are, and one that carries a tall shield"""
    B=ROOT+"/BaseAsset/Characters(100x100 split)/";O={};b=lambda n,a:load(f"{B}{n}/{n}/{n}_{a}.png")
    for a in("Idle","Walk","Hurt","Death","Attack01","Attack02"): O["skel_"+a.lower()]=b("Skeleton",a)
    for a in("Idle","Walk","Hurt","Death"): O["skar_"+a.lower()]=b("Skeleton Archer",a)
    O["skar_attack01"]=b("Skeleton Archer","Attack")
    P=dict(k="000000",W="e8f1f4",L="bccbd3",M="97aab5",D="56707f",E="3d5264",G="e6bf5c",g="ac7628",b="414f96",B="5a70b4",d="303870")
    S=[".kkkkkkk.","kLWWLLMMk","kWgGGGgDk","kLGBBbGDk","kLGBbbGDk","kLGBGdGDk","kLGGWGGDk","kLGBGdGDk","kLGBbdGDk","kLGbbdGDk","kMgGbGgEk","kMDgGgDEk",".kMDgDEk.","..kkDkk..","....k...."]
    def shield(f,x,y):
        o=f.copy()
        for j,r in enumerate(S):
            for i,c in enumerate(r):
                if c!='.' and 0<=x+i<100: o.putpixel((x+i,y+j),hx(P[c])+(255,))
        return o
    for a in("idle","walk","hurt"): O["sksh_"+a]=strip([shield(f,53,(f.getbbox() or (0,42))[1]+3 if a!="hurt" else 44) for f in cut(O["skel_"+a])])
    F=cut(O["skel_idle"]);O["sksh_block"]=strip([shield(F[0],51,43),shield(F[0],52,43)])
    O["sksh_death"]=O["skel_death"];O["sksh_attack01"]=strip([shield(f,50 if i<3 else 44,43) if i in(0,5) else f for i,f in enumerate(cut(O["skel_attack01"]))]);return O
BLUE=("ffffff","d4ecfa","add8ef","54a5f4")
def swing(rx,ry,tilt,a0,a1,T,cx=80,cy=86,w=160):
    """a sword's path as a fat crescent, five frames: cut, full, thinning, slivers"""
    F=[];Y,X=np.mgrid[0:w,0:w].astype(float);c,s=np.cos(tilt),np.sin(tilt);u=((X-cx)*c+(Y-cy)*s)/rx;v=(-(X-cx)*s+(Y-cy)*c)/ry;R=np.hypot(u,v);th=np.arctan2(v,u);lo,hi=min(a0,a1),max(a0,a1);th=lo+np.mod(th-lo,2*np.pi);t=(th-lo)/(hi-lo)
    if a1<a0: t=1-t
    for k,(h,q,m) in enumerate(((.72,0,.8),(1,.06,1),(1,.3,.66),(1,.52,.34),(1,.7,.16))):
        z=np.clip((t-q)/(h-q),0,1);W=T/rx*m*np.sin(np.pi*z**1.5)**.7;on=(t>=q)&(t<=h)&(R<=1)&(R>1-W);d=(1-R)/np.maximum(W,1e-6);o=np.zeros((w,w,4),np.uint8)
        for n,l in((3,on),(2,on&(d<.86)),(1,on&(d<.7)),(0,on&(d<.56)&(z>.16))): o[l]=hx(BLUE[n])+(255,)
        F.append(Image.fromarray(o))
    return strip(F)
def lance():
    F=[]
    for k,(a,b,h) in enumerate(((6,50,5),(8,76,7),(26,80,5),(48,82,3),(64,84,1))):
        o=np.zeros((160,160,4),np.uint8)
        for x in range(a,b):
            t=(x-a)/(b-a);H=h*(t/.62 if t<.62 else (1-t)/.38)**.8
            for n,q in((3,1),(2,.8),(0,.56)):
                r=int(round(H*q))
                if n==0 or r>0: o[87-r:88+r,80+x-10]=hx(BLUE[n])+(255,)
        if k in(1,2):                                                                         # the ring the point tears open
            for i in range(64):
                g=i/64*6.283;r=(13,18)[k-1];o[int(87+np.sin(g)*r),int(80+44+np.cos(g)*r*.34)]=hx(BLUE[k])+(255,)
        F.append(Image.fromarray(o))
    return strip(F)
def star(big):
    """where steel meets bone: a hard white star, then its splinters"""
    F=[];q=np.random.default_rng(5+big);A=[(q.uniform(0,6.283),q.uniform(.55,1)) for _ in range(9 if big else 6)];L=44 if big else 17
    for k,(a,b,h) in enumerate(((0,.7,4),(0,1,3),(.45,1.1,2),(.85,1.2,1))):
        o=np.zeros((160,160,4),np.uint8);Y,X=np.mgrid[0:160,0:160].astype(float);X-=80;Y-=96
        for n,g in((2,1.5),(0,1)):
            for an,l in A:
                u=X*np.cos(an)+Y*np.sin(an);v=abs(-X*np.sin(an)+Y*np.cos(an));t=(u/(L*l)-a)/(b-a);o[(t>=0)&(t<=1)&(v<=h*g*(1+.5*big)*(1-t)+(.2 if n==0 else .5))]=hx(BLUE[n])+(255,)
            if k<2: o[np.hypot(X,Y)<(8 if big else 3)*g*(1-.4*k)]=hx(BLUE[n])+(255,)
        F.append(Image.fromarray(o))
    return strip(F)
def slam():
    """the ground bursts upward on both sides"""
    F=[];q=np.random.default_rng(9);A=[(i*7-56+q.integers(-2,3),q.uniform(.5,1)) for i in range(17)]
    for k,(w,h) in enumerate(((.4,.7),(.75,1),(1,.7),(1.1,.36),(1.15,.14))):
        o=np.zeros((160,160,4),np.uint8);Y,X=np.mgrid[0:160,0:160].astype(float);X-=80;Y=96-Y
        for n,g in((2,1.35),(0,.85)):
            for x,l in A:
                if abs(x)>62*w: continue
                H=40*h*l*(1-abs(x)/80)*(1 if n else .8);c=x+Y*x/60;o[(Y>=0)&(Y<H)&(abs(X-c)<=3.4*g*(1-Y/H))]=hx(BLUE[n])+(255,)
            if k<3: o[(abs(X)<66*w)&(Y>=0)&(Y<(3 if n else 2))]=hx(BLUE[n])+(255,)
        F.append(Image.fromarray(o))
    return strip(F)
def glow(c,r):
    Y,X=np.mgrid[-r:r,-r:r]+.5;d=np.hypot(X,Y)/r;o=np.zeros((2*r,2*r,4),np.uint8);o[...,:3]=hx(c)
    for q,a in((1,16),(.78,34),(.55,56),(.32,84)): o[d<q,3]=a
    return Image.fromarray(o)
def effects():
    return dict(fxb_cut1=swing(56,30,-.32,2.7,-.75,17,84,84),fxb_cut2=swing(46,44,.1,-2.3,1.15,17,84,80),fxb_cut3=lance(),fxb_star=star(0),fxb_burst=star(1),fxb_slam=slam(),fx_glow_w=glow("ff9a4c",60),fx_glow_c=glow("6cb4ff",52))
def everything(ROOT):
    R=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/../data/rooms.json"))["keep"]
    return dict(bg_keep_0=sky(),bg_keep_1=far(),bg_keep_2=mid(),bg_keep_3=near(),room_keep=room(R),fg_keep=front(),**effects(),**bones(ROOT))
