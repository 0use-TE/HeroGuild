"""Who lives in the Misty Forest. The wolf and the bear are the pack's own, untouched; their leaders are the same drawings at twice the size (as the goblin king is), each with something of his own to know him by.
The mushroom slime is the pack's slime in another colour with a cap on; the wisp is drawn here."""
import colorsys
from PIL import Image
from sprites import load,cut,strip,hx,cursed
K=(0,0,0,255);RED,DARK=hx('d0443c'),hx('8c2430')
def epx(im):
    w,h=im.size;p=im.load();o=Image.new("RGBA",(w*2,h*2));q=o.load();g=lambda x,y:p[min(w-1,max(0,x)),min(h-1,max(0,y))]
    for y in range(h):
        for x in range(w):
            e=p[x,y];u,l,r,d=g(x,y-1),g(x-1,y),g(x+1,y),g(x,y+1);a=b=c=f=e
            if u!=d and l!=r: a=u if u==l else e;b=u if u==r else e;c=d if d==l else e;f=d if d==r else e
            q[x*2,y*2]=a;q[x*2+1,y*2]=b;q[x*2,y*2+1]=c;q[x*2+1,y*2+1]=f
    return o
def head(f):
    """top of the head: the highest thing of any width near the middle"""
    q=f.load()
    for y in range(20,60):
        L=[x for x in range(38,60) if q[x,y][3] and q[x,y][:3]!=(255,255,255)]
        if len(L)>=5: return (min(L)+max(L))//2,y
    return 50,40
# ---------------------------------------------------------------- the slime with a cap
CAP=["....kkkkkk....","..kkrrRRrrkk..",".krrRwwRRrrrk.","krrwwRRRrwwrrk","krrrrrrrrwwrdk","kddrrrrrrrrddk",".kkkkkkkkkkkk."]
CP=dict(k=K,r=hx("b0405c"),R=hx("d8687c"),w=hx("f4e8d4"),d=hx("742848"))
def shroom(f):
    o=f.copy();q=o.load()
    for y in range(100):
        for x in range(100):
            r,g,b,a=q[x,y]
            if a and (r,g,b)!=(0,0,0):
                h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
                if .15<h<.5 and s>.2: c=colorsys.hsv_to_rgb(.76+(h-.25)*.25,s*.62,min(1,v*1.02));q[x,y]=tuple(int(i*255) for i in c)+(a,)
    b=f.getbbox()
    if not b: return o
    # it sits on the highest part of him
    top=[(x,min(y for y in range(b[1],b[3]) if f.getpixel((x,y))[3])) for x in range(max(b[0],36),min(b[2],64)) if any(f.getpixel((x,y))[3] for y in range(b[1],b[3]))]
    if not top: return o
    y0=min(y for _,y in top);X=[x for x,y in top if y<=y0+1];cx=(min(X)+max(X))//2;h=56-y0
    if h<4: return o
    for j,l in enumerate(CAP):
        for i,c in enumerate(l):
            x,y=cx-7+i,y0-4+j
            if c!='.' and 0<=x<100 and 0<=y<100: o.putpixel((x,y),CP[c])
    return o
# ---------------------------------------------------------------- the wisp: a cold flame with a face in it
def wisp(t,mood=0,big=1.,sink=0):
    """mood 0 floats, 1 fills up before it spits, 2 has just spat, 3 is hurt"""
    import math
    o=Image.new("RGBA",(100,100));P={};cx,cy=50,46+sink;R=(6.2+(1.6 if mood==1 else -1 if mood==2 else 0))*big
    for y in range(20,60):
        for x in range(34,66):
            d=y-cy;w=R*math.sqrt(max(0,1-(d/R)**2)) if d>0 else R*(1-(-d/(R*2.5))**1.25) if -d<R*2.5 else -1
            sway=math.sin(t*1.05+d*.34)*max(0,-d)*.2
            if w>0 and abs(x-cx-sway)<w: P[(x,y)]=(abs(x-cx-sway)/w,d)
    C=[hx("ffffff"),hx("c8fff0"),hx("70dcd0"),hx("3494a8"),hx("205870")] if mood!=3 else [hx("ffffff"),hx("ffd8d0"),hx("e89088"),hx("a84c60"),hx("602c48")]
    for (x,y),(u,d) in P.items(): o.putpixel((x,y),C[min(4,int(u*2.6+(1 if d>R*.45 else 0)+(-d/R*.55 if d<0 else 0)+.6))])
    for x,y in list(P):
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if (x+a,y+b) not in P and 0<=y+b<100: o.putpixel((x+a,y+b),K)
    if big>.6:
        for s in(-1,1):
            for j in range(3 if mood!=3 else 1): o.putpixel((cx+1+s*3-(s>0),int(cy)-1+j),K)
        m=dict([(0,[(1,3),(2,3)]),(1,[(0,2),(1,2),(2,2),(0,3),(1,3),(2,3),(1,4)]),(2,[(0,2),(1,2),(2,2),(0,4),(2,4),(1,4),(0,3),(2,3)]),(3,[(0,3),(1,2),(2,3)])])[mood]
        for a,b in m: o.putpixel((cx+a,int(cy)+b),K)
    return o
def orb():
    F=[]
    for i in range(3):
        o=Image.new("RGBA",(11,11))
        for y in range(11):
            for x in range(11):
                d=((x-5)**2+(y-5)**2)**.5
                if d<5.4: o.putpixel((x,y),K if d>=4.4 else hx("3494a8") if d>3.3 else hx("70dcd0") if d>2.1-(i==1)*.7 else hx("ffffff"))
        F.append(o)
    return strip(F)
# ---------------------------------------------------------------- the two leaders
def scarf(f,o):
    """the wolf who leads them wears a red cloth round his neck, and his fur has gone silver"""
    q=o.load()
    for y in range(100):
        for x in range(100):
            r,g,b,a=q[x,y]
            if a and r+g+b>60:
                h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
                if .5<h<.68 and s>.12: q[x,y]=tuple(int(255*i) for i in colorsys.hsv_to_rgb(.64,s*.55,min(1,v*1.28)))+(a,)
    X,Y=head(f);row=[x for x in range(X-9,X+7) if f.getpixel((x,Y+9))[3]]
    if len(row)<7: return o                                                    # half gone already: nothing to tie it to
    for j in(9,10):
        for x in row:
            if q[x,Y+j][3] and q[x,Y+j][:3]!=(0,0,0): q[x,Y+j]=RED if j==9 else DARK
    x0=row[0]
    for i,(dx,dy) in enumerate(((-1,8),(-2,8),(-3,7),(-4,7),(-5,8),(-1,9),(-2,9),(-3,9),(-4,8))): q[x0+dx,Y+dy]=RED if i<5 else DARK
    for dx,dy in((-1,7),(-2,7),(-3,6),(-4,6),(-5,7),(-6,8),(-5,9),(-4,9),(-3,10),(-2,10),(-1,10)):
        if not q[x0+dx,Y+dy][3]: q[x0+dx,Y+dy]=K
    return o
def leader(F,paint):
    return strip([epx(paint(f)) for f in F])
CROWN=["Y...Y...Y...Y","YY.YYY.YYY.YY","GYYGYYGYYGYYG","GGGGGRRRGGGGG","oGGGGRRRGGGGo",".ooooooooooo."]
CR=dict(Y=hx("fff2b8"),G=hx("f0c860"),o=hx("a87c34"),R=hx("6c2ca8"))
def crowned(im2,f,dy=0,lost=False):
    """a gold crown between the bear's ears. im2 is the doubled frame, f the frame it came from"""
    if lost: return im2
    x,y=head(f);X,Y=x*2-6,y*2-3+dy;o=im2;M=[(i,j,c) for j,l in enumerate(CROWN) for i,c in enumerate(l) if c!='.'];S={(X+i,Y+j) for i,j,_ in M}
    for i,j in S:
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if (i+a,j+b) not in S and 0<=i+a<200 and 0<=j+b<200: o.putpixel((i+a,j+b),K)
    for i,j,c in M: o.putpixel((X+i,Y+j),CR[c])
    return o
def dark(im):
    """the bear when the crown will not let him lie down: violet runs through his fur, his eyes burn"""
    o=im.copy();q=o.load();R=[hx(c) for c in("140a24","2c1450","4a2280","7038b4","a468e4","dcb0ff","f8ecff")]
    for y in range(o.height):
        for x in range(o.width):
            r,g,b,a=q[x,y]
            if not a or r+g+b<40: continue
            h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255);l=(.3*r+.59*g+.11*b)/255
            if s<.35 or .5<h<.8: q[x,y]=R[min(6,int(l*6.6+.5))]
    return o
def everything(ROOT):
    C=ROOT+"/BaseAsset/Characters(100x100 split)/";b=lambda n,a:load(f"{C}{n}/{n}/{n}_{a}.png");O={}
    for a in("Idle","Walk","Hurt","Death","Attack01","Attack02"): O["wolf_"+a.lower()]=b("Werewolf",a);O["bear_"+a.lower()]=b("Werebear",a)
    O["bear_attack03"]=b("Werebear","Attack03")
    for a in("Idle","Walk","Hurt","Death","Attack01"): O["shroom_"+a.lower()]=strip([shroom(f) for f in cut(b("Slime",a))])
    O["wisp_idle"]=O["wisp_walk"]=strip([wisp(i*1.05) for i in range(6)]);O["wisp_hurt"]=strip([wisp(i,3) for i in range(4)]);O["wisp_death"]=strip([wisp(i,3,1-i*.24,i*2) for i in range(4)])
    O["wisp_attack01"]=strip([wisp(0,0),wisp(1,1,1.08),wisp(2,1,1.18),wisp(3,1,1.28),wisp(4,2,.96),wisp(5,2,1)]);O["fx_orb"]=orb()
    for a in("Idle","Walk","Hurt","Death","Attack01","Attack02"): O["wking_"+a.lower()]=leader(cut(O["wolf_"+a.lower()]),lambda f:scarf(f,f.copy()))
    for a in("Idle","Walk","Hurt","Death","Attack01","Attack02","Attack03"):
        F=cut(O["bear_"+a.lower()]);G=[crowned(epx(f),f,lost=a=="Death" and i>1) for i,f in enumerate(F)];O["bking_"+a.lower()]=strip(G);O["bking2_"+a.lower()]=strip([crowned(dark(epx(f)),f,lost=a=="Death" and i>1) for i,f in enumerate(F)])
    O["bfree_idle"]=strip([epx(f) for f in cut(O["bear_idle"])]);return O
if __name__=="__main__":
    import sys;O=everything(sys.argv[2]);R=["shroom_idle","shroom_attack01","shroom_death","wisp_idle","wisp_attack01","wisp_death","wolf_death","wking_idle","wking_attack01","wking_attack02","wking_hurt","bking_idle","bking_attack01","bking_attack03","bking_death","bking2_idle","bking2_attack02"]
    print({k:(v.width//v.height) for k,v in O.items()});S=Image.new("RGBA",(1500,1),(90,110,100,255));T=[]
    for k in R:
        im=O[k];z=im.height//100;h=62*z if z>1 else 44;s=Image.new("RGBA",(1500,h),(96,120,112,255));w=100*z;c=(110,90) if z>1 else (56,56)
        for i in range(im.width//w): f=im.crop((i*w+w//2-c[0]//2-(0 if z<2 else 0),(16 if z>1 else 18)*z//1 if z>1 else 18,i*w+w//2+c[0]//2+(30 if z>1 else 0),60*z));s.alpha_composite(f,(i*(c[0]+(34 if z>1 else 4)),0))
        T.append(s)
    H=sum(t.height for t in T);o=Image.new("RGBA",(1500,H));y=0
    for t in T: o.paste(t,(0,y));y+=t.height
    o.convert("RGB").save(sys.argv[1])
