"""The two children, drawn at the packs' own size and rules (100x100 frames, big head, black outline, two-pixel eyes), so they
belong with the grown-ups. Soles stand on y 55, their outline on 56, around x 50; patrons.big() turns a frame into the 80x72 one the rooms use."""
import numpy as np
from PIL import Image
COL=dict(boy=dict(d='6b4327',h='94602f',H='b98142',L='dba860',S='f2dad2',I='edbeb6',k='3a2618',W='ffffff',e='3f7a9a',r='9c3434',R='cf5648',g='44634c',G='638568',t='86a884',b='553c2f',y='ceb374',n='d6cfc1',N='aca495',q='4a3a34',Q='6a5040',w='8c5642',v='c8935c'),
 girl=dict(d='9a6a30',h='c4913f',H='e2b85c',L='f6dc92',S='f2dad2',I='edbeb6',k='5a3c22',W='ffffff',e='4f9a6c',r='9c3434',R='cf5648',g='33507e',G='4a78b0',t='7aa6d0',b='dfdcd4',y='bbb5a8',n='f4efe4',N='c4bdb4',q='e0b3a5',Q='f2dad2',w='7a2c34',v='b0444a'))
HEAD=dict(boy=[
 "...h.HH..",
 ".hHLhLHH.",
 "dhHLHHHHh",
 "dhHHhHHhH",
 "dhhShhShh",
 "dhkkSSkS.",
 "dIWeSSeS.",
 ".dSSSSI..",],girl=[
 "...hHHH..",
 ".hHLLHHH.",
 "RhHLHHHHh",
 "RRhHHhHHH",
 "rhHhShShh",
 "dhkkSSkSh",
 "dIWeSSeS.",
 ".dSSSSI..",])
BODY=dict(boy=[".rRRRr.",".gGtGg.",".gGGGg.",".bbybb."],girl=["..RRR..",".GGnGg.",".GnnGg.","GGnnNGg"])
#       near foot: forward, up, over eight steps; on the ground it travels back, in the air it comes forward
STEP=[(2,0),(1,0),(-1,0),(-2,0),(-2,1),(-1,2),(1,2),(2,1)];BOB=[0,0,1,1,0,0,1,1];SWING=[-1,-1,0,1,1,1,0,-1]
def frame(who,run=False,f=0):
    C={k:tuple(int(v[i:i+2],16) for i in(0,2,4))+(255,) for k,v in COL[who].items()};a=np.zeros((100,100,4),np.uint8)
    def px(x,y,k): a[int(y),int(x)]=C[k]
    def art(rows,x,y): [px(x+i,y+j,ch) for j,r in enumerate(rows) for i,ch in enumerate(r) if ch!='.']
    up=BOB[f%8] if run else 0;dip=0 if run else int(f in(2,3,4));lean=1 if run else 0;top=50-up
    def leg(x,step,near):
        dx,lift=step;fy=55-lift
        for y in range(top+3,int(fy)+1):
            t=(y-top-3)/max(1,fy-top-3);X=round(x+dx*t);last=y==fy
            for i in(0,1): px(X+i,y,('v' if near else 'w') if last else ('Q' if near else 'q'))
            if last and run and dx>=0: px(X+2,y,'v' if near else 'w')
    def arm(x,s,near,sword=False):
        y=top+1+dip;sl=('t' if near else 'g') if who=='boy' else ('n' if near else 'N')
        if who=='boy' and near: sl='n'
        hx,hy=x+s,y+2-(abs(s)>1);px(x,y,sl);px(x+(s>0)-(s<0),y+1,sl if who=='boy' else 'S' if near else 'I');px(hx,hy,'S' if near else 'I')
        if sword: px(hx+1,hy,'w');[px(hx+2+i,hy-1-i//2,'v' if i%2==0 else 'y') for i in range(5)];px(hx+1,hy-1,'y')
    # far limbs, plaits, body, head, near limbs
    s=SWING[f%8] if run else 0
    if who=='girl':                                                                         # two plaits that lag behind her
        w=(0,1,1,0,0,-1,-1,0)[f%8] if run else 0
        pts=[(43,47),(42,48),(41,49+w),(40,50+w)] if run else [(44,48),(43,49),(43,50),(43,51)]
        for i,(x,y) in enumerate(pts): px(x,y-up+dip,'h' if i<len(pts)-1 else 'R');px(x+1,y-up+dip,'H' if i<len(pts)-1 else 'r')
    leg(50,STEP[(f+4)%8] if run else (0,0),False);arm(53+lean,-s if who=='girl' or not run else 1,False,who=='boy');leg(47,STEP[f%8] if run else (0,0),True)
    art(BODY[who],46+lean,top+dip);art(HEAD[who],45+lean,top-8+dip)
    if who=='boy' and run: [px(46-i,top+(i+f)%2,'R' if i%2 else 'r') for i in range(3)]              # the ends of his neckerchief fly
    arm(46+lean,s,True)
    m=a[...,3]>0;n=np.zeros_like(m)
    for d,x in((1,0),(-1,0),(1,1),(-1,1)): n|=np.roll(m,d,x)
    a[n&~m]=(0,0,0,255);return Image.fromarray(a)
