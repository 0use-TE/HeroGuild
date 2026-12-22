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
def sheets(ROOT):
    B=ROOT+"/BaseAsset/Characters(100x100 split)/";N=ROOT+"/NewAnimations/";O={}
    b=lambda n,a:load(f"{B}{n}/{n}/{n}_{a}.png");n=lambda a:load(f"{N}Swordsman/Swordsman/Swordsman_{a}.png")
    for k,c in(("sw","Swordsman"),("soldier","Soldier"),("archer","Archer"),("slime","Slime"),("orc","Orc"),("aorc","Armored Orc")):
        for a in("Idle","Walk","Hurt","Death","Attack01","Attack02"): O[f"{k}_{a.lower()}"]=b(c,a)
    O["soldier_attack03"]=b("Soldier","Attack03");O["bat_walk"]=b("Bat","Flying")
    for a in("Hurt","Death","Attack01"): O["bat_"+a.lower()]=b("Bat",a)
    O["bat_idle"]=O["bat_walk"]
    for a,f in(("whirl","Attack04"),("flash","Attack05"),("crescent","Attack06"),("counter","Attack07"),("jump","Jump")): O["sw_"+a]=n(f)
    O["fx_crescent"]=Image.open(N+"Swordsman/Magic(projectile)/Swordsman_Attack06_Effect.png").convert("RGBA")
    O["fx_arrow"]=Image.open(ROOT+"/BaseAsset/Arrow(Projectile)/Arrow01(32x32).png").convert("RGBA")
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
    strip(D["sw"]).save(N+"Swordsman/Swordsman/Swordsman_Dash.png")
    for k in D: O[k+"_dash"]=strip(D[k])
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
        F=[]
        for f in cut(b("Elite Orc",a)):
            q=f.load();cloak=Image.new("RGBA",f.size);G=[(x,y) for y in range(100) for x in range(100) if q[x,y]==hx('7d984b')]
            for y in range(100):
                for x in range(100): q[x,y]=GM.get(q[x,y],q[x,y])
            if G and a!="Death":
                x0=round(sum(x for x,_ in G)/len(G))-9;y0=min(y for _,y in G)+4
                for j in range(min(11,57-y0)):
                    w=4+j*2//5;
                    for i in range(-w,2): cloak.putpixel((x0+i+2,y0+j),hx('000000') if i==-w or j==10 or y0+j==56 else hx('6c2450' if (i+j//4)%4==0 else '9c3870' if i>-w+2 else 'c45a90'))
            cloak.alpha_composite(f);F.append(epx(cloak))
        O["gking_"+a.lower()]=strip(F)
    # slime king: 128x96 frames, base y=88, centre x=64. (half width, height, wobble, eyes)
    def blob(W,H,wob=0,eye="open",crown=0,melt=0):
        o=Image.new("RGBA",(128,96));q=o.load();base=88;top=base-H
        def half(y):
            t=(base-y)/H
            if t<0 or t>1: return -1
            return W*((1-t**2.6)**.5 if t>.16 else .93+.07*math.cos((t-.08)*20))+wob*math.sin(t*4)
        mask=set()
        for y in range(top,base+1):
            w=half(y);s=wob*(base-y)/H*1.4
            for x in range(128):
                if abs(x+.5-64-s)<=w: mask.add((x,y))
        for x,y in mask:
            t=(base-y)/H;u=(x-64)/W;d=(u*.8+.25)**2+(t-.85)**2*1.8
            edge=min(((x+a,y+b2) not in mask)*1 for a,b2 in((1,0),(-1,0),(0,1),(0,-1)));out=any((x+a,y+b2) not in mask for a,b2 in((1,0),(-1,0),(0,1),(0,-1)))
            ring=any((x+a,y+b2) not in mask for a,b2 in((2,0),(-2,0),(0,2),(0,-2)));dz=((x+y)%2)*.05
            c='000000' if out else '3b7d4f' if ring else 'a0c537' if d+dz<.16 else '7fb83c' if d+dz<.42 else '63ab3f' if d+dz<.85 else '3b7d4f' if t>.13 else '2f5854'
            q[x,y]=hx(c)
        def dot(x,y,c):
            if (x,y) in mask and q[x,y]!=hx('000000'): q[x,y]=hx(c)
        # swallowed things: a sword, a skull, a helmet
        for k in range(15): dot(82+k//3,base-6-k,'9fc9b0');dot(83+k//3,base-6-k,'6a9a86')
        for a in(-2,-1,0,1,2,3): dot(82+a,base-7,'b88a44')
        for a,r in enumerate((" ### ","#####","#.#.#"," ### ")):
            for i,ch in enumerate(r):
                if ch!=' ': dot(36+i,base-13+a,'b8d8a0' if ch=='#' else '2f5854')
        for x,y in((48,-9),(74,-18),(55,-5),(90,-14)): dot(x,base+y,'c8e878');dot(x+1,base+y,'8cc850')
        s=round(wob*.7);ey=base-round(H*.52)
        for sx in(-13,9):
            X=64+sx+s
            if eye=="shut":
                for i in range(6): dot(X+i,ey+2+(i in(0,5)),'14261c')
            else:
                for i in range(6):
                    for j in range(6 if eye=="open" else 4):
                        if (i in(0,5)) and j in(0,5): continue
                        dot(X+i,ey+j,'14261c' if i>1 or j==0 else 'f4ffd8')
                        if i==4 and j==1: dot(X+i,ey+j,'ffffff')
                for i in range(7): dot(X-1+i if sx<0 else X+i,ey-3+(i//2 if sx<0 else (6-i)//2),'14261c')
        m=7 if eye=="open" else 9
        for i in range(-m,m+1):
            y=ey+10-(abs(i)//3);dot(64+s+i,y,'14261c')
            if eye=="wide":
                for j in range(1,5-abs(i)//3): dot(64+s+i,y+j,'5a1e34' if j<3 else 'c45a70')
        for i in(-4,4): dot(64+s+i,ey+10,'ffffff')
        # crown
        cx=64+round(wob*1.4);cy=top+3-crown;C=["#...#...#...#","##.###.###.##","#Y##Y###Y##Y#","#YYYYYyYYYYy#","#YrYYbYYrYYy#","#yyyyyyyyyyy#",".###########."]
        C=[".#....#....#.","#Y#..#Y#..#Y#","#YY##YYY##Yy#","#YYYYYYYYYYy#","#YrYYYbYYYry#","#Yyyyyyyyyyy#",".###########."]
        for j,r in enumerate(C):
            for i,ch in enumerate(r):
                if ch!='.':
                    for a in(0,1): 
                        X=cx-13+i*2+a
                        for b2 in(0,1):
                            Y=cy-10+j*2+b2
                            if 0<=Y<96: q[X,Y]=hx({'#':'000000','Y':'ffd860','y':'c8902c','r':'e04848','b':'58a8f0'}[ch])
        return o
    K=dict(idle=[blob(30,42),blob(31,41,.6),blob(32,39,1),blob(31,40,.4),blob(30,42,-.4),blob(29,44,-.6)],
        jump=[blob(35,32,0,"shut"),blob(38,27,0,"shut",-1),blob(25,54,0,"wide",3),blob(28,48,0,"open",5),blob(26,52,0,"wide",7),blob(42,22,0,"shut",-1),blob(37,30,0,"open",2)],
        spit=[blob(33,36,-2,"shut"),blob(34,34,-3,"shut"),blob(29,45,3,"wide"),blob(30,43,2,"wide"),blob(30,42,0)],
        death=[blob(33,36,2,"shut"),blob(38,26,0,"shut"),blob(44,16,0,"shut"),blob(48,12,0,"shut")])
    for k,F in K.items(): O["sking_"+k]=strip(F)
    return O
