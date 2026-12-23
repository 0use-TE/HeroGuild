"""Character sheets for the game: dash and air poses, the two bosses. 100x100 frames, feet y=56, centre x=50 (bosses: see each)."""
import os,math
from PIL import Image
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))+(255,)
SHADOW=(83,69,69,255)
def load(p):
    im=Image.open(p).convert("RGBA");q=im.load()
    for y in range(im.height):
        for x in range(im.width):
            if q[x,y]==SHADOW: q[x,y]=(0,0,0,0)
    return im
cut=lambda im,w=100:[im.crop((i*w,0,i*w+w,im.height)) for i in range(im.width//w)]
def strip(F):
    o=Image.new("RGBA",(sum(f.width for f in F),F[0].height));x=0
    for f in F: o.paste(f,(x,0));x+=f.width
    return o
def lean(im,k,low=0,dy=0):
    """slant a pose forward row by row; low takes rows out of the body so it runs crouched"""
    o=Image.new("RGBA",im.size);rows=[y for y in range(100)]
    if low: rows=[y for y in rows if y not in range(52,52+low)];rows=[0]*low+rows
    for y,r in enumerate(rows): o.alpha_composite(im.crop((0,r,100,r+1)),(max(0,round((56-y)*k)),max(0,min(99,y+dy)))) if y<70 else None
    return o
def speed(im,n,seed,ghost=0):
    """wind lines behind the body and a pale blue after-image"""
    o=Image.new("RGBA",im.size);b=im.getbbox()
    for g in range(ghost,0,-1):
        c=((130,172,210,110),(173,216,239,170))[g==1];m=Image.new("RGBA",im.size)
        for y in range(b[1],b[3]):
            for x in range(b[0],b[2]):
                if im.getpixel((x,y))[3] and (x+y)%2==0 and 0<=x-g*7: m.putpixel((x-g*7,y),c)
        o.alpha_composite(m)
    L=[(41,0),(45,5),(49,-2),(53,3),(38,8)]
    for k,(y,off) in enumerate(L):
        a=max(0,36-n-off+(seed*5+k*3)%7);e=max(a,42-off)
        for x in range(a,e): o.putpixel((x,y),hx('ffffff') if x>e-n*.45 else hx('add8ef') if x>e-n*.8 else hx('82acd2'))
    o.alpha_composite(im);return o
def dust(im,x,r,s=1):
    for a,b,w in((0,55,r+1),(3,53,r-1),(-3,54,r-1)):
        for i in range(max(0,w)):
            for j in range(max(1,w//2+1)):
                X,Y=x+a+i*s,b+j
                if 0<=X<100 and Y<58: im.putpixel((X,Y),hx('ffffff' if j==0 else 'd8e4ec'))
    return im
def dash(walk,crouch,run=None):
    """7 frames: gather, launch, full stretch x3, brake, recover"""
    R=run or [lean(walk[1],.34,1),lean(walk[5],.42,2),lean(walk[1],.42,2)]
    return [crouch.copy(),dust(speed(R[0],14,1),30,3,-1),speed(R[1],28,2,2),speed(R[2],32,3,2),speed(R[1],24,4,1),dust(lean(crouch,-.1),62,4),crouch.copy()]
def blink(F):
    """the flash step out of its own sheet: the runner brought back to the middle of every frame, and the star of cuts without him"""
    skin=hx('f2dad2');mid=lambda f:(lambda x:round(sum(x)/len(x)))([i%100 for i,p in enumerate(f.getdata()) if p==skin]);m0=mid(F[0]);run=[]
    for f in F[:7]: o=Image.new("RGBA",(100,100));o.paste(f,(m0-mid(f),0));run.append(o)
    still=F[6].load();stars=[]
    for f in F[8:13]:
        q=f.load();P={(x,y):q[x,y] for x in range(100) for y in range(100) if q[x,y][3] and q[x,y]!=still[x,y]};stars.append(P)
    # by the last frame he has already begun to move, so there the whole of him is left out, not only what stood still
    a,b,c,d=F[6].getbbox();stars[-1]={(x,y):v for (x,y),v in stars[-1].items() if not(a-6<=x<=c+6 and b-4<=y<=d+4)}
    B=[p for p in stars[2] if p[0]<70 and stars[2][p]==(255,255,255,255)];cx=round(sum(x for x,_ in B)/len(B));cy=round(sum(y for _,y in B)/len(B));out=[]
    for P in stars:
        o=Image.new("RGBA",(100,100))
        for (x,y),c in P.items():
            for X,Y in((x,y),(2*cx-x,2*cy-y)):                                                # his body hides part of the right side: there, and only there, it is the left side turned about
                a,b=X-cx+50,Y-cy+56
                if 0<=a<100 and 0<=b<100 and ((X,Y)==(x,y) or X>cx+7 and (X,Y) not in P): o.putpixel((a,b),c)
        out.append(o)
    return strip(run),strip(out)
def falling(im):
    """the pack's arrow turned to point down and leaned over by whole pixels, so it stays as crisp as it was; and the great one, drawn at the same pixel size in the same colours"""
    v=im.rotate(-90);lean=lambda s,w:(lambda o:([o.paste(s.crop((0,y,s.width,y+1)),((y-s.height)//3+w,y)) for y in range(s.height)],o)[1])(Image.new("RGBA",(s.width+w,s.height)))
    b=v.getbbox();small=lean(v.crop(b),(b[3]-b[1])//3+1)
    W,H=25,92;o=Image.new("RGBA",(W+2,H+2));p=o.load();C=W//2+1
    def row(y,a,b,cols):
        for x in range(a,b+1): p[C+x,y+1]=cols[min(len(cols)-1,(x-a)*len(cols)//(b-a+1))]
    ST=[hx('eef4f8'),hx('b8c8d8'),hx('7c8ea4')];WD=[hx('c08850'),hx('8c5a34'),hx('5c3a28')];FE=[hx('d85048'),hx('a83038'),hx('6c1c2c')]
    for y in range(H):
        if y>=66: w=round((H-1-y)*11/(H-67)); row(y,-w,w,ST)
        elif y>=62: row(y,-3,3,[hx('f0c860'),hx('b07830')])
        else:
            row(y,-1,2,WD)
            if y<24:
                k=min(9,3+y//2) if y<14 else 9-(y-14)
                if k>1 and y%5!=4: row(y,-1-k,-2,FE[:2]);row(y,3,2+k,FE[1:])
    q=o.copy();a=q.load();ink=hx('14101c')
    for x in range(W+2):
        for y in range(H+2):
            if not a[x,y][3] and any(0<=x+i<W+2 and 0<=y+j<H+2 and a[x+i,y+j][3] for i,j in((1,0),(-1,0),(0,1),(0,-1))): p[x,y]=ink
    return small,lean(o,32)
def pillar(F):
    """three frames high, three frames low"""
    out=[];P=[]
    for f in F[3:5]:
        q=f.load();pts=[(x,y,q[x,y]) for x in range(100) for y in range(100) if q[x,y][3] and min(q[x,y][:3])>140 and abs(q[x,y][0]-q[x,y][2])<14 and x>55];P.append(pts)
    x0=min(x for x,_,_ in P[0]);x1=max(x for x,_,_ in P[0]);cx=(x0+x1)//2;base=max(y for _,y,_ in P[0])
    for tall in(2.1,1.25):
        for pts,k in((P[0],1),(P[0],.8),(P[1],1)):
            o=Image.new("RGBA",(100,100));H=tall*k;col={}
            for x,y,c in pts: col.setdefault(x,[]).append((base-y,c))
            for x,L in col.items():
                top=max(h for h,_ in L);T=round((top+1)*H)
                for j in range(T):
                    c=min(L,key=lambda a:abs(a[0]-j/H))[1];X=50+x-cx;Y=56-j
                    if 0<=X<100 and 0<=Y<100: o.putpixel((X,Y),c)
            out.append(o)
    return strip(out)
def cursed(im):
    """the goblin king once the crown has him: gold, cloak and axe-light turn violet, the skin stays his own"""
    import colorsys
    o=im.convert("RGBA");q=o.load();R=[(26,10,48),(60,20,104),(108,44,168),(156,84,220),(204,148,255),(240,216,255)]
    for y in range(o.height):
        for x in range(o.width):
            r,g,b,a=q[x,y]
            if not a or r+g+b<60: continue
            h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
            if s>.2 and (h<.15 or h>.8): q[x,y]=R[min(5,int((.3*r+.59*g+.11*b)/255*6.2))]+(a,)
    return o
def rest(im,foot=56):
    """the swordsman's blade, when he does not strike, reached three or four pixels into the floor. It is laid flatter, as one clean line from the hand to a tip that lies on the floor; he himself stays as he is"""
    p=im.load();o=im.copy();q=o.load();dark=lambda c:c[3]>0 and sum(c[:3])<60
    for s,x0,end in((1,55,100),(-1,45,-1)):
        low=[x for x in range(x0,end,s) for y in range(foot+1,64) if dark(p[x,y])]
        if not low: continue
        tip=max(low,key=lambda x:x*s);cols={}
        for x in range(x0,tip+s,s):
            ys=[y for y in range(48,64) if p[x,y][3]>0]
            if ys: cols[x]=[y for y in range(max(ys),max(ys)-4,-1) if p[x,y][3]>0]
        y0=max(cols[x0])-1.5;steel=[p[x,y] for x in cols for y in cols[x] if not dark(p[x,y]) and p[x,y][2]>=p[x,y][0]]
        a,b=max(set(steel),key=lambda c:sum(c)),sorted(steel,key=lambda c:sum(c))[len(steel)//2]
        for x in cols:
            for y in cols[x]: q[x,y]=(0,0,0,0)
        mid={x:round(y0+(foot-1-y0)*(x-x0)/(tip-x0)) for x in range(x0,tip+s,s)}
        for x,y in mid.items():
            for d in((-1,0,1) if x!=tip else (0,)): q[x,y+d]=(0,0,0,255)
        for x,y in mid.items():
            if x!=tip: q[x,y]=a if (x-x0)*s%4<2 else b
    return o
def leap(chop,crouch,idle):
    """the soldier's chop. The sheet he came with shows it as a white slab standing in front of him; here the body is his own, and only the sword and the path it cuts are drawn: one clean arc from behind the head down to the floor.
    returns the leaping blow (0 crouch, 1 rising, 2 sword far back, 3 coming down, 4 5 the cut, 6 after it, 7 up again) and the two frames that replace the slab"""
    INKC=(0,0,0,255);S=[hx(c)+(255,) if len(hx(c))==3 else hx(c) for c in("f4f6fa","c4d0dc","8a5636","fbfbff","c8c4cc")]
    def bare(f,box):
        o=f.copy();q=o.load()
        for y in range(100):
            for x in range(100):
                if box(x,y): q[x,y]=(0,0,0,0)
        return o
    def sword(f,x,y,deg,behind=False,n=16):
        """hilt in the hand at x,y; the blade is two pixels thick with an ink line round it"""
        a=math.radians(deg);ux,uy=math.cos(a),-math.sin(a);vx,vy=-uy,ux;blade={}
        for i in range(n*3):
            for w in(-.5,.5):
                l=3+i/3
                if l>n-1.5 and w>0: continue
                blade[(round(x+ux*l+vx*w),round(y+uy*l+vy*w))]=S[0] if w<0 else S[1]
        for w in(-2,-1,0,1,2): blade[(round(x+ux*2+vx*w),round(y+uy*2+vy*w))]=S[2]
        blade[(round(x),round(y))]=S[2];blade[(round(x+ux),round(y+uy))]=S[2];l=Image.new("RGBA",f.size);q=l.load()
        for (a0,b0) in blade:
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                if (a0+dx,b0+dy) not in blade: q[a0+dx,b0+dy]=INKC
        for k,c in blade.items(): q[k]=c
        o=Image.new("RGBA",f.size)
        for im in((l,f) if behind else (f,l)): o.alpha_composite(im)
        return o
    def arc(f,a0,a1,thick,old=False,cx=51,cy=45,R=22,ry=.92):
        """the cut: thin where it began, full where the blade is now"""
        l=Image.new("RGBA",f.size);q=l.load()
        for y in range(100):
            for x in range(100):
                dx,dy=x-cx,(y-cy)/(ry if y<cy else .56);r=math.hypot(dx,dy);a=math.degrees(math.atan2(-dy,dx))
                if not(a1<=a<=a0) or y>56: continue
                u=(a0-a)/(a0-a1);w=max(1,thick*math.sin(min(1,u*1.05)*math.pi*.5)**1.6*(1 if u<.93 else .75))
                if R-w<r<=R+.4:
                    if old and (R-r>w*.55 or (int(a)//9)%4==3): continue
                    q[x,y]=S[4] if r<R-w+1.1 and w>2.4 else S[3]
        o=Image.new("RGBA",f.size);o.alpha_composite(l);o.alpha_composite(f);return o
    up=bare(chop[1],lambda x,y:x>=57 or x>=55 and y<47);low=bare(chop[5],lambda x,y:x>=57);flat=chop[5]
    cut4=arc(flat,128,-72,9);cut5=arc(flat,70,-72,6,True)
    F=[sword(crouch,43,49,205,True),chop[1],sword(up,52,38,152,True),sword(lean(up,.12),57,43,45),cut4,cut5,flat,idle]
    return strip(F),(arc(flat,112,-72,8),cut5)
def sheets(ROOT):
    B=ROOT+"/BaseAsset/Characters(100x100 split)/";N=ROOT+"/NewAnimations/";O={}
    b=lambda n,a:load(f"{B}{n}/{n}/{n}_{a}.png");n=lambda a:load(f"{N}Swordsman/Swordsman/Swordsman_{a}.png")
    for k,c in(("sw","Swordsman"),("soldier","Soldier"),("archer","Archer"),("slime","Slime"),("orc","Orc"),("aorc","Armored Orc")):
        for a in("Idle","Walk","Hurt","Death","Attack01","Attack02"): O[f"{k}_{a.lower()}"]=b(c,a)
    O["soldier_attack03"]=b("Soldier","Attack03");O["sw_thrusts"]=b("Swordsman","Attack3");O["bat_walk"]=b("Bat","Flying")
    for a in("Hurt","Death","Attack01"): O["bat_"+a.lower()]=b("Bat",a)
    O["bat_idle"]=O["bat_walk"]
    for a,f in(("whirl","Attack04"),("flash","Attack05"),("crescent","Attack06"),("counter","Attack07"),("jump","Jump")): O["sw_"+a]=n(f)
    O["sw_blink"],O["fx_cuts"]=blink(cut(O["sw_flash"]))
    O["fx_pillar"]=pillar(cut(O["soldier_attack02"]))
    O["fx_crescent"]=Image.open(N+"Swordsman/Magic(projectile)/Swordsman_Attack06_Effect.png").convert("RGBA")
    O["fx_arrow"]=Image.open(ROOT+"/BaseAsset/Arrow(Projectile)/Arrow01(32x32).png").convert("RGBA")
    O["fx_rain"],O["fx_giant"]=falling(O["fx_arrow"])
    # the swordsman already has a low running pose inside the ultimate: blade swept back, body forward
    u=Image.open(N+"Swordsman/Swordsman/Swordsman_Ultimate.png").convert("RGBA")
    def pose(k):
        f=u.crop((k%4*512,k//4*144,k%4*512+512,k//4*144+144));sk=[(x,y) for y in range(144) for x in range(512) if f.getpixel((x,y))==hx('f2dad2')]
        cx=round(sum(x for x,_ in sk)/len(sk));bot=f.getbbox()[3]
        top=min(y for _,y in sk);o=Image.new("RGBA",(100,100));o.alpha_composite(f.crop((cx-50,top-46,cx+50,top+54)));return o
    P=[pose(k) for k in(1,3,4)]
    D={"sw":dash(cut(O["sw_walk"]),cut(O["sw_whirl"])[1],[lean(P[0],.12),lean(P[1],.3,1),lean(P[2],.3,1)])}
    for k,c in(("soldier","Soldier"),("archer","Archer")):
        w=cut(O[k+"_walk"]);i=cut(O[k+"_idle"]);D[k]=dash(w,lean(i[0],.06,2))
        O[k+"_jump"]=strip([i[0],lean(i[0],0,2),lean(w[1],.12),lean(w[1],.06),lean(w[5],-.08),dust(lean(i[0],0,2),34,3),i[0]])
        p=f"{N}{c}/{c}";os.makedirs(p,exist_ok=True);strip(D[k]).save(f"{p}/{c}_Dash.png");O[k+"_jump"].save(f"{p}/{c}_Jump.png")
    c=cut(O["soldier_attack02"]);O["soldier_leap"],(c[3],c[4])=leap(c,cut(O["soldier_jump"])[1],cut(O["soldier_idle"])[0]);O["soldier_attack02"]=strip(c)
    strip(D["sw"]).save(N+"Swordsman/Swordsman/Swordsman_Dash.png")
    for k in D: O[k+"_dash"]=strip(D[k])
    for a in("idle","walk","jump","dash"): O["sw_"+a]=strip([rest(f) for f in cut(O["sw_"+a])])
    # goblin king: 200x200 frames, feet y=112, centre x=100
    GM={'b1a9a6':'c9a24c','9a8b85':'a87c34','d2cecc':'f0d070','98857d':'9c7030','d5cac5':'f4dc88','b7a59b':'c09844','f4edea':'fff2b8','d7d5d2':'f4dc88','868634':'868634'}
    GM={hx(a):hx(c) for a,c in GM.items()}
    def epx(im):
        w,h=im.size;p=im.load();o=Image.new("RGBA",(w*2,h*2));q=o.load();g=lambda x,y:p[min(w-1,max(0,x)),min(h-1,max(0,y))]
        for y in range(h):
            for x in range(w):
                e=p[x,y];u,l,r,d=g(x,y-1),g(x-1,y),g(x+1,y),g(x,y+1);a=b2=c=f=e
                if u!=d and l!=r: a=u if u==l else e;b2=u if u==r else e;c=d if d==l else e;f=d if d==r else e
                q[x*2,y*2]=a;q[x*2+1,y*2]=b2;q[x*2,y*2+1]=c;q[x*2+1,y*2+1]=f
        return o
    for a in("Idle","Walk","Hurt","Death","Attack01","Attack02","Attack03"):
        F=[];last=None
        for f in cut(b("Elite Orc",a)):
            q=f.load();cloak=Image.new("RGBA",f.size);G=[(x,y) for y in range(100) for x in range(100) if q[x,y]==hx('7d984b')]
            for y in range(100):
                for x in range(100): q[x,y]=GM.get(q[x,y],q[x,y])
            # painted red by a blow or falling over, he keeps the cloak he had: it goes down with his shoulders
            top=f.getbbox()[1];at=last
            if G and(a!="Death" or not last): x0=round(sum(x for x,_ in G)/len(G))-9;y0=min(y for _,y in G)+4;at=last=(x0,y0,top)
            if at:
                x0,y0=at[0]+(7 if a=="Death" and len(F)>1 else 0),min(52,at[1]+(max(0,len(F)-1)*4 if a=="Death" else 0))
                for j in range(min(11,57-y0)):
                    w=4+j*2//5;
                    for i in range(-w,2): cloak.putpixel((x0+i+2,y0+j),hx('000000') if i==-w or j==10 or y0+j==56 else hx('6c2450' if (i+j//4)%4==0 else '9c3870' if i>-w+2 else 'c45a90'))
            cloak.alpha_composite(f);F.append(epx(cloak))
        O["gking_"+a.lower()]=strip(F)
        O["gking2_"+a.lower()]=cursed(O["gking_"+a.lower()])
    return O
