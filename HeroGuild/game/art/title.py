"""The main menu, 640x360: a full moon, a sea of cloud over the valley, and an empty crag."""
import numpy as np
from PIL import Image
from paint import noise
hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
pal=lambda s:np.array([hx(c) for c in s.split()])
B=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
def ramp(v,P,dither=1.):
    """v in 0..1 -> palette colours, with an ordered dither between neighbours"""
    h,w=v.shape;b=np.tile(B,(h//4+1,w//4+1))[:h,:w];k=np.clip(v,0,1)*(len(P)-1)
    return P[np.clip(np.floor(k+.5+(b-.5)*dither),0,len(P)-1).astype(int)]
def pic(c,a): return Image.fromarray(np.dstack([np.clip(c,0,255),np.where(a,255,0)]).astype(np.uint8),"RGBA")
MOON=(478,150,98)
def sky(w=660,h=360):
    Y,X=np.mgrid[0:h,0:w].astype(float);mx,my,r=MOON;mx+=10;d=np.hypot(X-mx,Y-my)
    v=Y/h*.86+np.clip(1-d/330,0,1)**2*.42+(noise(h,w,40,150,5)-.5)*.10
    c=ramp(v,pal("070716 0b0b24 101233 181a45 222358 30306c 443d80 5f4c92 805f9e a478a6 c896a8"),.9)
    b=np.tile(B,(h//4,w//4));m=np.clip(1-(d-r)/64,0,1)**1.8*.62
    for k in(.12,.30,.5): z=m+(b-.5)*.16>k;c[z]=c[z]*.89+hx("ffdcb8")*.11
    m=d<r;n=noise(h,w,34,40,11)*.6+noise(h,w,13,15,12)*.4;t=.86-np.clip(np.hypot(X-mx+30,Y-my+34)/(r*2.1),0,1)*.42-np.where(n>.55,.17,0)-np.where(n>.66,.10,0)
    for x,y,q in((-38,-30,13),(24,-52,9),(46,8,12),(-14,34,8),(10,-12,6),(-60,18,7)):
        e=np.hypot(X-mx-x,Y-my-y);t[e<q]-=.13;k=(e<q)&(np.hypot(X-mx-x-1.6,Y-my-y-1.6)>q-1.4);t[k]+=.24
    c[m]=ramp(t,pal("8a6f94 ae8c9e cfae a8 e8cdb0 f8e6c0 fff6da".replace("cfae a8","cfaea8")),.8)[m];return pic(c,np.ones((h,w),bool))
def ridge(w,base,amp,seed,cells=(120,46,17,6)):
    y=np.zeros(w);k=1
    for i,c in enumerate(cells): n=noise(3,w,9,c,seed+i)[0];y+=(1-abs(n*2-1)*1.25 if i<2 else n-.5)*k;k*=.45
    return base-amp*y
def range_(w,h,base,amp,seed,P,snow=None,dip=0):
    """a mountain range lit from the moon's side"""
    Y,X=np.mgrid[0:h,0:w].astype(float);top=ridge(w,base,amp,seed);a=Y>=(top:=top+np.clip((np.arange(w)-372)/70,0,1)*dip);n=noise(h,w,16,9,seed+20)+noise(h,w,6,4,seed+21)*.5;depth=(Y-top)
    sl=np.gradient(ndsmooth(top,5));lit=np.where(np.sin((X*.11+n*5+depth*.035))+np.sign(sl)*-.55*np.sign(X-MOON[0])>.15,.26,0)
    v=.34+lit-np.clip(depth/150,0,.3)*-1+(n-.75)*.1;c=ramp(v,P,.5)
    if snow: k=(depth<snow*(.5+n*.8))&(top<base-amp*.55);c[k]=np.where(lit[k][:,None]>0,hx("c9bfe0"),hx("7f7fb8"))
    return c,a,top
def ndsmooth(y,k): return np.convolve(np.pad(y,k,mode="edge"),np.ones(2*k+1)/(2*k+1),"valid")
def valley(w=700,h=360):
    c,a,_=range_(w,h,262,74,31,pal("1b1c48 24265a 2f326c 3d3f7e 51508f 6b64a2"),22,95)
    c2,a2,t2=range_(w,h,300,34,52,pal("101234 161940 1e214e 282b5e 34366e"));c[a2]=c2[a2];a|=a2
    # the castle and the roofs of the town, only shapes and lit windows
    q=np.random.default_rng(4);dk,rf,ed,wn=hx("14133a"),hx("1f1e50"),hx("4a4688"),hx("ffc860")
    def tower(x,y,W,H,roof):
        c[y-H:y,x:x+W]=dk;a[y-H:y,x:x+W]=True;c[y-H:y,x+W-1]=ed
        for j in range(roof):
            z=int((W/2+2)*(j+1)/roof);m=x+W//2;c[y-H-roof+j,m-z:m+z]=rf;a[y-H-roof+j,m-z:m+z]=True;c[y-H-roof+j,m+z-1]=ed
        for yy in range(y-H+4,y-5,9):
            if q.random()<.75: xx=x+W//2-1+int(q.integers(-1,2));c[yy:yy+3,xx:xx+2]=wn
    for x,W,H,R in((292,12,40,14),(308,16,58,20),(328,30,34,0),(336,14,76,26),(356,12,46,16),(370,10,30,12)): tower(x,296,W,H,R)
    for x in range(328,358,6): c[258:262,x:x+3]=dk;a[258:262,x:x+3]=True
    for i in range(46):
        x=int(150+q.beta(2,2)*300);y=int(302+q.random()*20);W=int(q.integers(10,18));H=int(q.integers(6,11));tower(x,y,W,H,int(q.integers(5,9)))
    # forest line in front
    X=np.arange(w);tr=318-6*noise(3,w,9,60,71)[0]*2;Y=np.mgrid[0:h,0:w][0]
    for x0 in range(-4,w,5):
        H=int(q.integers(9,20));b=tr[min(max(x0,0),w-1)]+6
        for j in range(H):
            z=int(j*.32)+(j%4==0);y=int(b-H+j);p,r=max(0,x0-z),min(w,x0+z+1);c[y,p:r]=hx("0c1030");a[y,p:r]=True
            if r>p and z: c[y,r-1]=hx("20285a")
    k=Y>=tr;c[k]=hx("0c1030");a|=k;return pic(c,a)
def clouds(w,h,seed,P,thick):
    """one tile of cloud sea; the left edge continues the right"""
    q=np.random.default_rng(seed);Y,X=np.mgrid[0:h,0:w].astype(float);top=np.full((h,w),False);v=np.zeros((h,w))
    heap=[(q.uniform(0,w),q.uniform(.45,1)) for _ in range(w//46)];puffs=[]                      # tall heaps, each a pile of round puffs
    for x,s in heap:
        for _ in range(26): u=q.normal(0,1);R=q.uniform(5,13)*(.6+.5*s);puffs.append((x+u*30,h*(1-thick*s*np.exp(-u*u*.7))+R+q.uniform(0,14),R))
    for i in range(w//7): R=q.uniform(6,12);puffs.append((i*7+q.uniform(-3,3),h*(1-thick*.32)+R+q.uniform(0,h*.4),R))
    for x,y,R in sorted(puffs,key=lambda b:b[1]):
        dx=(X-x+w/2)%w-w/2;d=np.hypot(dx,Y-y)/R;m=d<1;t=1.02-(Y/h)*.62-np.clip((Y-y)/R+.45,0,1.4)*.17+dx/R*.05;v[m]=t[m];top|=m
    k=Y>h*.9;v[k&~top]=.2;top|=k;return pic(ramp(v,P,.6),top)
def crag(w=330,h=200):
    """placed at (330,170); its tip points at the valley"""
    Y,X=np.mgrid[0:h,0:w].astype(float);n1=noise(3,w,9,30,81)[0];n2=noise(3,w,9,7,82)[0];top=66-(np.clip((X[0]-58)/60,0,1)*3)-np.clip((X[0]-215)/115,0,1)**1.3*44*(.8+.4*n1)-n2*3+np.clip((70-X[0])/30,0,1)*4
    e1=noise(h,3,26,9,83)[:,0];e2=noise(h,3,7,9,84)[:,0];left=54+np.clip((Y[:,0]-64)/136,0,1)**.8*104-e1*26-e2*9+np.clip(Y[:,0]-64,0,8)*1.5
    a=(Y>=top)&(X>=left[:,None]);f=noise(h,w,17,11,85)*.65+noise(h,w,6,5,86)*.35;gy,gx=np.gradient(f);dep=Y-top;edge=X-left[:,None]
    v=.30+np.clip(-gx*6-gy*5,-.24,.34)+np.clip(1-dep/16,0,1)*.22-np.clip(dep/130,0,1)*.22+np.where(edge<2,.18,0);c=ramp(v,pal("0a0a20 10112c 181a3a 232548 32335a 474670 65608a 8f86a8"),.45)
    fr=np.sin(X*.16+Y*.09+f*9)>.965;c[fr&(dep>9)]=hx("0a0a20")
    g=dep<3.2+n2*4;c[g]=hx("1d3a48");c[dep<2]=hx("4e8a86");c[(dep<1)]=hx("b6e0c4");return pic(c,a)
def everything():
    R={"tt_sky":sky(),"tt_valley":valley(),"tt_crag":crag(),"tt_cloud0":clouds(960,64,3,pal("2a2a62 3a3876 54498c 7a62a0 a884b0 d8b4c0"),.55),"tt_cloud1":clouds(960,84,9,pal("171840 20214f 2f2d66 484080 6c579a 9c7cb0"),.6)}
    return R
if __name__=="__main__":
    import sys;out=sys.argv[1];I=everything();c=I["tt_sky"].crop((10,0,650,360))
    for k,x,y in(("tt_cloud0",0,232),("tt_valley",-30,0),("tt_cloud1",0,292),("tt_crag",330,170)): c.alpha_composite(I[k].crop((max(0,-x),0,min(I[k].width,640-x),min(I[k].height,360-y))),(max(0,x),y))
    c.resize((1280,720),0).save(out+"/title.png")
