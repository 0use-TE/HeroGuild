"""The guild hall and the town street as walkable rooms. The opening's painted sets are reused; the guild front and the town wall are new."""
import os,sys
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE+"/../../src")
from kit import *
import sets
UP=20                                                                                    # the sets are 135 tall; rooms are 180
def extend(im,down,period,shift=0,top=4,dark=.8,clean=None):
    """grow a 135 px set to 180: repeat the sky or ceiling upwards and the paving downwards, sinking into shadow"""
    a=np.array(im.convert("RGB"));o=np.zeros((180,a.shape[1],3),np.uint8);o[UP:UP+135]=a
    for y in range(UP): o[y]=np.tile(a[(y-UP)%top,clean:clean+8],(a.shape[1]//8+1,1))[:a.shape[1]] if clean is not None else a[(y-UP)%top]
    for y in range(UP+135,180):
        k=y-UP-135;n=k//period;r=a[down+k%period];o[y]=np.clip(np.roll(r,shift*(n+1),0)*(dark**(n+1)),0,255)
    return Image.fromarray(o)
def hall(g):
    im=extend(sets.guild(g),126,9,37,1,.8);s=np.array(im).astype(float)
    for y in range(UP): s[y]*=.55+.45*y/UP
    return Image.fromarray(s.astype(np.uint8)).convert("RGBA")
def street(w,seed):
    s=Set(w,seed=seed);s.grad(0,78,('5c9cd0','84bcdc','b4d8dc','f0e4c4'));s.r(0,76,w,28,'86aa88');sets.cloud(s,w*.5,18,40);sets.mountains(s,84,38,'8aa8c0','eef4f4');s.r(0,84,w,18,'7fa888');s.leaves(w//2,88,w+20,20,'7fa888',900,1.15);s.r(0,97,w,4,'6a8a5c');return s
def bake(s):
    sh=np.ones((135,s.w));sh[101:107]=.86;return s.bake((.96,.93,.92),over=sh,steps=14)
def front():
    s=street(172,41);W='e0caa4';T='6a4430';b=100;x,w=14,140
    # side tower with a flag
    s.stones(x+w-30,8,30,70,'a49aa0',5,(6,10));A=np.array(s.im);A[8:78,x+w-30:x+w]=(A[8:78,x+w-30:x+w]*np.clip(1.12-.5*(np.arange(30)/29)**1.5,0,2)[None,:,None]).clip(0,255);s.im.paste(Image.fromarray(A.astype(np.uint8)))
    s.glassw(x+w-19,18,8,12,('ffdf96','fff2c8'))
    # ground floor: stone, with the great door
    s.stones(x,58,w,42,'8f858c',5,(8,13));s.r(x,58,1,42,'b8acb0');s.r(x+w-4,58,4,42,'6a626c');s.r(x-2,96,w+4,4,'746a74');s.r(x-2,96,w+4,1,'a49aa4')
    cx=x+62;s.d.pieslice((cx-17,61,cx+17,95),180,360,fill=hx('4a4048'));s.r(cx-17,78,35,22,'4a4048');s.d.pieslice((cx-14,64,cx+14,92),180,360,fill=hx('8a5838'));s.r(cx-14,78,29,22,'8a5838')
    for k in range(cx-14,cx+15,4): s.r(k,68,1,32,'6a4028')
    s.r(cx,64,1,36,'2e1a14');[s.r(cx-14,y,29,1,'3a3a48') for y in(76,90)];s.p(cx-3,85,'f0c060');s.p(cx+3,85,'f0c060');s.r(cx-20,98,41,2,'b0a4a8');s.r(cx-23,100,47,2,'c8bcbc')
    for a in(x+12,x+30,x+w-46,x+w-24): s.glassw(a,68,11,15,('ffdf96','fff2c8'));s.r(a-1,84,13,2,'7a4a30');[s.p(a-1+k,83-(k%3==1),s.q.choice(('5f9a4c','7ab05c','e06070','f4c860'))) for k in range(13)]
    for a in(cx-22,cx+21): s.r(a,72,1,4,'2e2c38');s.r(a-1,76,4,5,'ffe08c',True);s.r(a-1,75,4,1,'2e2c38');s.lights.append((a,80,26,(1,.7,.35),.5))
    # upper floor: timber, jutting out
    u=w-26;s.r(x-3,38,u+6,20,W);s.r(x+u-2,38,5,20,sc(W,.84));s.r(x-3,56,u+6,3,T);s.r(x-3,56,u+6,1,sc(T,1.4));s.r(x,59,u,2,'5a525c')
    for a in range(x-3,x+u+3,16): s.r(a,38,2,18,T);s.r(a,38,1,18,sc(T,1.3));s.ln((a+2,55),(a+14,39),T) if (a//16)%2 else None
    for a in(x+6,x+28,x+78,x+98): s.r(a-1,42,12,11,sc(T,.6));s.r(a,43,10,9,'ffdf96' if a%4 else '8ab4d0',True);s.r(a+4,43,1,9,T);s.r(a,47,10,1,T)
    sets.roof(s,x-2,38,u+4,27,'a84c44',5)
    for a in(x+18,x+84): s.r(a-1,18,14,13,sc(T,.6));s.r(a,19,12,11,W);s.r(a+4,22,4,5,'ffdf96',True);[s.r(a-3+k,17-k,18-2*k,1,sc('a84c44',1.15-.05*k)) for k in range(7)]
    # the guild's arms over the door
    s.r(cx-14,40,29,17,'5a2430');s.r(cx-14,40,29,1,'ddb75f');s.r(cx-14,56,29,1,'ddb75f')
    for y in range(13): k=6 if y<7 else 6-(y-7);s.r(cx-k,42+y,2*k+1,1,'ddb75f');k-=1;(s.r(cx-k,42+y,2*k+1,1,'3a5c98') if 0<y<12 and k>=0 else None)
    s.r(cx,43,1,9,'eef4f8');s.r(cx-2,49,5,1,'ddb75f')
    for a in(x+44,x+72): s.banner(a,62,9,20,'a83c44')
    sets.cobble(s,100,'b8a48c')
    for a in(2,164): s.leaves(a,99,14,8,'5f9250',60)
    s.barrel(x+w-10,103);return bake(s)
def wall():
    s=street(150,43);s.leaves(136,92,60,26,'5f9250',500);x0=18
    s.stones(x0,40,104,62,'a0949a',5,(8,13));s.r(x0,43,104,1,'c8bcbc');s.r(x0,50,104,2,'7a6e76')
    for x in range(x0,x0+102,9): s.r(x,35,6,6,'a0949a');s.r(x,35,6,1,'d0c4c4')
    for x in(x0+2,x0+78):
        s.stones(x,16,24,86,'b0a4a8',5,(6,10));A=np.array(s.im);A[16:102,x:x+24]=(A[16:102,x:x+24]*np.clip(1.12-.5*(np.arange(24)/23)**1.5,0,2)[None,:,None]).clip(0,255);s.im.paste(Image.fromarray(A.astype(np.uint8)))
        s.r(x-2,13,28,4,'c0b4b8');s.r(x-2,16,28,1,'6a6068');[(s.r(k,9,4,4,'c0b4b8'),s.r(k,9,4,1,'e0d4d4')) for k in range(x-2,x+26,6)];s.r(x+11,28,2,7,'2a2430');s.banner(x+7,40,10,18,'3a5c98')
    c=x0+52;s.d.pieslice((c-17,56,c+17,90),180,360,fill=hx('6a6068'));s.r(c-17,73,35,29,'6a6068');s.d.pieslice((c-14,59,c+14,87),180,360,fill=hx('b4d8dc'));s.r(c-14,73,29,27,'b4d8dc')
    s.r(c-14,82,29,10,'8ab07a');s.r(c-14,88,29,12,'7aa85a');[s.tree(a,92,14,'5a9050') for a in(c-10,c+9)];s.poly([(c-3,90),(c+3,90),(c+10,101),(c-10,101)],'c8a878')
    for k in range(c-12,c+14,5): s.r(k,60,1,9,'2a2430');s.p(k,69,'2a2430')
    s.r(c-14,66,29,1,'2a2430');s.r(c-10,48,21,6,'5a3826');s.r(c-9,49,19,4,'e8c890');[s.r(c-7+k,50,2,2,'7a4a30') for k in(0,4,8,12)]
    sets.cobble(s,100,'b8a48c')
    for a in(c-24,c+22): s.r(a,78,1,5,'5a3826');s.r(a-1,76,3,2,'ff9a3c',True);s.p(a,74,'ffe08c',True);s.p(a,75,'ffc050',True)
    s.crate(6,104);s.barrel(124,103);s.barrel(134,104);return bake(s)
def town(g):
    f,m,w=front(),sets.town(g),wall();o=Image.new("RGB",(f.width+m.width+w.width-22,135));o.paste(w,(0,0));o.paste(m,(w.width,0));G=w.width+m.width-22;o.paste(f,(G,0))                  # gate on the left, guild on the right;
    [o.paste(f.crop((0,24,4,62)),(G-4+k*4,24)) for k in range(5)]                                        # half a cloud left at the join
    o=extend(o,125,10,23,4,.86,4)
    for k in range(27):                                                                  # the tower's spire reaches into the new sky
        r=18-k*18//27
        for x in range(G+139-r,G+139+r): o.putpixel((x,28-k),(24,20,32) if x in(G+139-r,G+139+r-1) or k==0 else sc('5a78a4',(1.25 if x<G+139-r//3 else 1 if x<G+139+r//3 else .72)*(.86 if k%4==0 else 1)))
    for y in range(3): o.putpixel((G+139,y),(60,50,60))
    return o.convert("RGBA")
def everything(root):
    g=sets.people(root,None);t=town(g);O=dict(room_hall=hall(g),room_town=t)
    for k,v in(("counter",sets.counter()),("table",sets.table(1)),("lamp",sets.chandelier())): O["set_"+k]=sets.key(v)
    return O
