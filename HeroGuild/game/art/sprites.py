"""Character sheets for the game: dash and air poses, the two bosses. 100x100 frames, feet y=56, centre x=50 (bosses: see each)."""
import os,math
import bowaim,bowstride,meleestride,wizard,lancer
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
def trail(f,part):
    """the soldier's chop came with a white slab in front of him. Instead: the thin line the end of his sword has just gone, first all of it, then the last piece"""
    o=f.copy();q=o.load()
    for y in range(54):
        for x in range(100):
            dx,dy=x-55,y-47;r=math.hypot(dx,dy);a=math.degrees(math.atan2(-dy,dx));u=(84-a)/112
            if 0<=u<=1 and 17-(.6+2.2*u)<r<=17.2 and (part==0 or u>.6) and q[x,y][3]==0: q[x,y]=(255,255,255,255)
    return o
def sweep(f,part,cx=53,cy=47,rx=28,ry=13):
    """the soldier's own level cut, only wider: from the front over the floor to behind him, grey where it began and white where the sword is now. It passes behind his body. part 1: a moment later"""
    l=Image.new("RGBA",f.size);q=l.load();W=(255,255,255,255);G=(183,165,155,255)
    for y in range(64):
        for x in range(100):
            dx,dy=(x-cx)/rx,(y-cy)/ry;r=math.hypot(dx,dy);a=(math.degrees(math.atan2(dy,dx))+90)%360;u=(a-8)/262
            if not 0<=u<=1: continue
            k=min(1,u/.62)**1.5*min(1,(1-u)/.3)**.7*(1 if part==0 else .55);w=max(.05,.52*k)
            if part and u<.3: continue
            if 1-w<r<=1.02: q[x,y]=G if u<(.3 if part==0 else .48) else W
    l.alpha_composite(f);return l
def whirl(front,n=8,cx=50,cy=47,rx=31,ry=12):
    """the soldier turning on his heel: his own pose with the sword held out, to one side and then the other, and the ring the blade draws round him, white where it is and grey where it was. The far half goes behind him"""
    out=[]
    for f in range(n):
        h=(f*360/n+20)%360;back,near=Image.new("RGBA",(100,100)),Image.new("RGBA",(100,100));B,F=back.load(),near.load()
        for y in range(30,64):
            for x in range(100):
                dx,dy=(x-cx)/rx,(y-cy)/ry;r=math.hypot(dx,dy);u=((h-math.degrees(math.atan2(dy,dx)))%360)/250
                if u>1: continue
                w=max(.05,.44*(1-u)**.8)
                if 1-w<r<=1.02: (F if dy>0 else B)[x,y]=(183,165,155,255) if u>.6 else (255,255,255,255)
        back.alpha_composite(front if math.cos(math.radians(h))>=0 else front.transpose(Image.FLIP_LEFT_RIGHT));back.alpha_composite(near);out.append(back)
    return strip(out)
def thrown(f,R=12):
    """his own sword let go of and turning in the air: only ever upright or level, so the blade stays straight, with the ring its two ends draw. 40x40 a frame, the middle of the sword in the middle"""
    s=Image.new("RGBA",(100,100));q,p=s.load(),f.load()
    for x in range(56,72):
        for y in range(52,60):
            if p[x,y][3] and p[x,y]!=SHADOW: q[x,y]=p[x,y]
    s=s.crop((52,46,72,66));q=s.load()                      # guard at x 4, blade to the right of it, steel on rows 9 and 10
    for x in(1,2,3): q[x,9]=q[x,10]=(128,81,33,255);q[x,8]=q[x,11]=(0,0,0,255)
    q[0,9]=q[0,10]=(0,0,0,255);out=[]
    for i in range(4):
        o=Image.new("RGBA",(40,40));c=o.load();h=i*90
        for y in range(40):
            for x in range(40):
                r=math.hypot(x-19.5,y-19.5);u=((h-math.degrees(math.atan2(y-19.5,x-19.5)))%180)/150
                if u<1 and R-4.6*(1-u)**.8<r<=R+.2: c[x,y]=(183,165,155,255) if u>.55 else (255,255,255,255)
        o.alpha_composite(s.rotate(-h),(10,10));out.append(o)
    return strip(out)
def charge(f,box,up,C,n=6,loop=6):
    """the blade while a blow is drawn back. n frames: the light climbs from the guard to the point, its front edge white. Then `loop` frames: all of it burns, tongues running off it"""
    C=[tuple(int(c[i:i+2],16) for i in(0,2,4))+(255,) for c in C];p=f.load();x0,y0,x1,y1=box;B={(x,y):sum(p[x,y][:3])<60 for x in range(x0,x1) for y in range(y0,y1) if p[x,y][3]};out=[]
    at=(lambda x,y:(y1-1-y)/(y1-1-y0)) if up else (lambda x,y:(x1-1-x)/(x1-1-x0))
    for i in range(n+loop):
        o=Image.new("RGBA",f.size);q=o.load();full=i>=n;w=(i-n)/loop*6.2832
        if full:
            for x in range(x0-7,x1+7):
                for y in range(y0-9,y1+3):
                    if (x,y) in B: continue
                    L=[]                                                   # how far up from the blade, and how high the tongue is there
                    for j in range(1,9):
                        if (x,y+j) in B: L.append((j,(3.4+1.9*math.sin(x*1.25-w)+1.5*math.sin(x*2.1+2*w+1))*(1 if not up else 1.25)));break
                    if up:
                        for j in(1,2,3):
                            if (x-j,y) in B or (x+j,y) in B: L.append((j,1.25+1.1*math.sin(y*.85+w+(x<58)*2)+.5*math.sin(y*1.9+2*w)));break
                    elif (x,y-1) in B: L.append((1,1.1))
                    for j,h in L:
                        if j<=h: q[x,y]=C[1] if j<h*.4 else C[2] if j<h*.8 else C[3];break
        for(x,y),ink in B.items():
            t=at(x,y);e=(i+1)/n
            if full: q[x,y]=C[1] if ink else C[0]
            elif t<=e: q[x,y]=(C[2] if ink else C[0] if t>e-.2 else C[1])
        out.append(o)
    return strip(out)
def shift(f,dx):
    o=Image.new("RGBA",f.size);o.paste(f,(dx,0));return o
def stroke(cx,cy,rx,ry,a0,a1,wide,tilt=0,comb=True):
    """one big cut of the soldier's sword, five moments of it: it runs out, stands there whole, and is eaten up from behind. White where the blade is, then steel, then the grey of his other cuts, combed into lines at the tail. 160x112 a frame, his feet at 80,96"""
    out=[]
    for tail,head,k in((0,.42,.7),(0,.86,1),(.08,1,1),(.42,1,.62),(.7,1,.3)):
        o=Image.new("RGBA",(160,112));q=o.load()
        for y in range(98):
            for x in range(160):
                dx=(x-cx)/rx;dy=(y-cy+(x-cx)*tilt)/ry;r=math.hypot(dx,dy);a=math.degrees(math.atan2(-dy,dx));u=((a-a0)*(1 if a1>a0 else -1)%360)/abs(a1-a0)
                if not tail<=u<=head: continue
                v=(u-tail)/(head-tail);w=wide*k*min(1,v/.7)**1.25*min(1,(1-v)/.14)**.6
                if not 1-w<r<=1.0+.012: continue
                d=(1-r)/max(w,.01)                                  # 0 on the edge, 1 on the inside
                if comb and v<.5 and int((1-r)*rx)%3==2: continue
                q[x,y]=(255,255,255,255) if d<.45 and v>.3 else (201,213,217,255) if v>.42 else (183,165,155,255)
        out.append(o)
    return strip(out)
# The origin is the trailing shoulder in the original 100px pose. Hand-keying
# the attachment keeps it independent of hit flashes, weapon trails and facing.
CAPE_COLOURS={k:hx(v) for k,v in zip('#dsmhlg',('100b19','44162e','761e3d','a82845','d64850','ff7970','efb75c'))}
CAPES={
    'hang':(6,[
        '     ######',
        '    #hmmsss#',
        '   #lhmssd#',
        '   #hmssmd#',
        '  #hhmsmms#',
        '  #hmsmmss#',
        ' #hmsshmssd#',
        '#hhmsmmsgd#',
        ' #ggsggdd#',
        '  ##d###',
        '    #']),
    'sway':(7,[
        '      ######',
        '     #hmmsss#',
        '    #lhmssd#',
        '    #hmssmd#',
        '   #hhmsmms#',
        '  #hhmsmmss#',
        ' #hmsshmssd#',
        '#hmssmmggd#',
        ' #ggsggdd#',
        '  ##d###',
        '    #']),
    'stream':(11,[
        '       ########',
        '    ###hhhmmsms#',
        '  ##hlhhmmsssd#',
        ' #hhmmsssmmsd#',
        '#mmssmmhhmsd#',
        ' ##dshhmsggd#',
        '  #mmsggdd##',
        ' #ggdd####',
        '  ####']),
    'lift':(11,[
        '  ###    ######',
        ' #hh#####lhhmms#',
        '  #mlhhhhhmmssd#',
        '  #mmmmmsssmmd#',
        ' #hssssmhhmgd#',
        '#hmshhhmggdd#',
        ' #ggggdd####',
        '  ######']),
    'fall':(10,[
        '        ######',
        '      ##hmmmss#',
        ' ### #lhmsssd#',
        '#lhh#hmmshms#',
        ' #hmmsshmggd#',
        '  #sgggdd###',
        '   #####']),
    'down':(10,[
        '       #######',
        '  #####hhmssdd#',
        ' #hhmmssmmggd#',
        '#ggssgggdd###',
        ' #########']),
    'back':(6,[
        '   #########',
        '  #ghhmmmshg#',
        '  #hmsmhmssh#',
        '  #mssmhmssmh#',
        ' #hmsmhmmhssmh##',
        ' #hssmhmshmsmhh#',
        ' #msshhmsmmhgg#',
        '#hmssmhmssgg##',
        '#ggssmmsgd##',
        ' ##ggggg##',
        '   #####'])
}
CAPE_POSES={
    'Idle':[(44,y,k) for y,k in zip((45,45,44,44,45,45),('hang','hang','sway','sway','sway','hang'))],
    'Walk':[(44,y,k) for y,k in zip((45,44,45,46)*2,('stream','lift','lift','stream')*2)],
    'Hurt':[(42,45,'sway'),(42,45,'stream'),(42,45,'sway'),(42,45,'hang')],
    'Death':[(44,45,'hang'),(46,46,'sway'),(50,49,'fall'),(53,52,'down')],
    'Attack01':[(44,45,'hang'),(44,44,'sway'),(44,44,'sway'),
                (46,46,'lift'),(46,46,'stream'),(46,46,'stream'),(45,45,'sway')],
    'Attack02':[(44,45,'hang')]+[(44,44,'lift'),(55,44,'stream'),(49,45,'back'),(50,45,'back')]*2+
               [(44,44,'lift'),(45,45,'sway')],
    'Attack03':[(44,45,'hang'),(45,40,'sway'),(44,38,'hang'),(45,37,'lift'),
                (49,49,'lift'),(48,50,'fall'),(48,50,'fall'),(45,47,'stream'),(45,46,'sway')]
}
def king_pose(f,action,index):
    x,y,shape=CAPE_POSES[action][index]
    origin,rows=CAPES[shape]
    cloak=Image.new('RGBA',f.size)
    # Reverse the train as his back swings through the turn.
    facing=-1 if action=='Attack02' and index in (2,4,6,8) else 1
    for j,row in enumerate(rows):
        for i,k in enumerate(row):
            if k!=' ': cloak.putpixel((x+facing*(i-origin),y+j),CAPE_COLOURS[k])
    if shape=='back':
        f.alpha_composite(cloak)
        return f
    cloak.alpha_composite(f)
    return cloak

def armored_smash(attack,thrust):
    """Keep the overhead windup. Plant the mace at x+16, with its spikes on row 57."""
    frames=cut(attack)
    # The stock swing ends five pixels below the soles. Shorten the downward
    # angle of the haft and keep the head visible through the fading trail.
    trail=(hx('b7a59b'),hx('f4edea'))
    palette={'#':'000000','h':'5b1e1a','w':'784b48','s':'c5d0d5','m':'9c726f'}
    for f in frames[4:]:
        stroke=f.crop((64,36,73,62))
        f.paste((0,0,0,0),(57,35,74,63))
        for y in range(stroke.height):
            for x in range(stroke.width):
                c=stroke.getpixel((x,y))
                if c in trail:
                    f.putpixel((64+x,36+round(y*21/25)),c)
        for j,row in enumerate((
            '##.....##..##',
            'hw###..#s##s#',
            '#hwww##hmmh#',
            '.####wwhsmh#',
            '.....##hmmh#',
            '......#s##s#',
            '......##..##',
        )):
            for i,c in enumerate(row):
                if c!='.':f.putpixel((57+i,51+j),hx(palette[c]))
    frames.append(cut(thrust)[2])  # lift the head level before returning to idle
    return strip(frames)

def orc_pounce(attack):
    """Jump in the same 100px cells as the walk and ground attack. Physics supplies the lift."""
    ready,raise_axe,back,slash,impact,rest=cut(attack)
    crouch=Image.new("RGBA",ready.size)
    crouch.paste(ready.crop((0,42,100,55)),(0,44))
    crouch.paste(ready.crop((47,55,54,57)),(47,55))
    # Bend the trailing leg, then pull the front knee up under the belt.
    def airborne(src,tucked):
        f=src.copy()
        f.paste((0,0,0,0),(43,55,55,57))
        for x,y in ((44,53),(53,52) if tucked else (51,54)):
            f.paste(ready.crop((47,55,50,57)),(x,y))
        return f
    high=airborne(back,True)
    # Connect the backswing to the descending arc with a separate overhead pose.
    over=airborne(raise_axe,True)
    over.paste((0,0,0,0),(55,30,72,45))
    over.paste((0,0,0,0),(56,45,72,51))
    ink={'#':'000000','h':'4c3029','s':'516d7d','m':'9badb7','l':'f4edea','a':'b7a59b'}
    for j,row in enumerate((
        '.......####.....',
        '..aaaa#hss##....',
        '......#hsmmm##..',
        '......#h#smmml#.',
        '.....#h##smml#..',
        '.....#h##smll#..',
        '....#h#.#mll#...',
        '....#h#..###....',
        '...#h#..........',
        '...#h#..........',
        '..#h#...........',
        '..#h#...........',
        '.#h#............',
        '.#h#............',
        '.##.............')):
        for i,c in enumerate(row):
            if c!='.':over.putpixel((55+i,35+j),hx(ink[c]))
    return strip([ready,crouch,raise_axe,airborne(back,False),high,over,slash,impact,rest])

def templar_sheets(read):
    """Knight Templar, facing right. Keep the planted foot on row 56."""
    # The source has a second, pale cloak behind the shield, legs and lance.
    # Remove it before attaching the red mantle or sampling any body parts.
    cloth={hx(c) for c in ('a79898','d0d0d0','e9e9e9')}
    black=hx('000000')
    def around(x,y):
        return ((x-1,y),(x+1,y),(x,y-1),(x,y+1))
    def frames(action):
        poses=cut(read('Knight Templar',action))
        # Hurt reuses the same silhouette with two different damage tints.
        neutral=poses[0].copy() if action=='Hurt' else None
        for p in poses:
            src=(neutral or p).load()
            hem={(x,y) for y in range(45,57) for x in range(38,58) if src[x,y] in cloth}
            # Keep any shared outline on the armour or weapon, but not the
            # upright black lines that framed only cloth.
            rim={v for xy in hem for v in around(*xy) if src[v]==black}
            edge={xy for xy in hem|rim if any(
                src[v][3] and src[v]!=black and v not in hem for v in around(*xy))}
            # Close the one-pixel join between the glove and lance shaft.
            edge.update({(x,y) for x,y in rim-edge if (x-1,y) in edge and (x+1,y) in edge})
            for xy in (hem|rim)-edge: p.putpixel(xy,(0,0,0,0))
            for xy in hem&edge: p.putpixel(xy,black)
            # The hem was painted right over the soles. Match the armour
            # colours of this frame, including the red flash when hurt.
            planted=(45,56) in hem or action=='Hurt'
            if planted and action!='Walk01':
                front=52 if action=='Hurt' or (55,56) in hem else 51
                shade,light=p.getpixel((48,55)),p.getpixel((50,46))
                for x in (48,front):
                    p.paste(black,(x-1,55,x+2,57))
                    p.putpixel((x,55),shade)
                    p.putpixel((x,56),light if x==front else shade)
                    p.putpixel((x+1,56),shade)
                    p.putpixel((x+2,56),black)
        return poses
    idle,walk,block=map(frames,('Idle','Walk01','Block'))
    chop,turn=map(frames,('Attack02','Attack03'))
    out={}
    def add(name,poses):
        out['templar_'+name]=strip(poses)

    def mantle(pose,shape='hang',x=46,y=46):
        # A short gold-edged mantle hangs from the back shoulder, behind the lance.
        f=Image.new("RGBA",pose.size)
        origin,rows=CAPES[shape]
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c!=' ': f.putpixel((x+i-origin,y+j),CAPE_COLOURS[c])
        f.alpha_composite(pose)
        return f
    # Two pixels per picture, four pictures per planted foot. Only replace
    # the legs below the belt: the raised shield must not bob with the gait.
    def boot_step(pose,i,dx,guard=False):
        f=pose.copy()
        f.paste((0,0,0,0),(44+dx,55,56+dx,57))
        if guard:
            f.paste(hx('000000'),(44,54,47,55))
        for near,phase in ((False,(i+4)%8),(True,i)):
            heel=dx+(52,50,48,46,44,46,48,50)[phase]
            y=56-(0,0,0,0,0,1,2,1)[phase]
            # Greaves and toes pick up the light of the original walk.
            shade=hx('323c39' if near else '222f2d')
            toe=hx('7f909a' if near else '4b6370')
            knee=(heel+dx+(48 if near else 50))//2
            f.paste(hx('000000'),(knee-1,53,knee+2,55))
            f.putpixel((knee,53),shade)
            f.putpixel((knee,54),hx('607581' if near else '324955'))
            f.paste(hx('000000'),(heel-1,y-1,heel+3,y+1))
            f.putpixel((heel,y-1),shade)
            f.putpixel((heel,y),hx('607581' if near else '324955'))
            f.putpixel((heel+1,y),toe)
        return f
    rest=[mantle(p,'sway' if i in (2,3,4) else 'hang',46,45 if i in (2,3) else 46)
          for i,p in enumerate(idle)]
    for i,p in enumerate(walk):
        stepping=boot_step(p,i,0)
        stepping.alpha_composite(p.crop((0,0,100,55)))
        if i%4 in (0,3): stepping.alpha_composite(p.crop((44,55,48,56)),(44,55))
        walk[i]=stepping
    stride=[mantle(p,('stream','lift','lift','stream')[i%4],46,(46,45,46,47)[i%4])
            for i,p in enumerate(walk)]
    # Shorten the legs, never the row through the shaft of his lance.
    crouch=rest[0].copy()
    crouch.paste(rest[0].crop((0,0,100,54)),(0,2))
    crouch.paste(rest[0].crop((56,48,70,56)),(56,49))
    crouch=lean(crouch,.08)
    add('idle',rest)
    add('walk',stride)
    add('hurt',[mantle(p,'sway',43,46) for p in frames('Hurt')])
    add('death',[mantle(p,*pos) for p,pos in zip(frames('Death'),(
        ('hang',46,46),('sway',45,46),('fall',48,49),('down',50,52)))])
    # Keep the speed streaks. Dust is already emitted on takeoff and landing
    # by the game, so no solid white puffs need to be baked into these poses.
    launch=lean(stride[1],.34)
    run=lean(stride[5],.42)
    add('dash',[crouch,speed(launch,14,1),speed(run,28,2,2),speed(launch,32,3,2),
                speed(run,24,4,1),crouch,rest[0]])
    add('jump',[rest[0],crouch,lean(stride[1],.12),stride[5],stride[7],crouch,rest[0]])

    # First cut: wind back across the body, then sweep the point through a
    # low ellipse. Keep the tip visible when the white streak falls away.
    level=turn[3].copy()
    level.paste((0,0,0,0),(61,45,82,61))
    level.paste((0,0,0,0),(57,52,61,60))
    level.paste(turn[4].crop((44,55,57,60)),(44,55))
    level.alpha_composite(idle[0].crop((57,49,70,56)),(61,46))
    level=mantle(level,'stream',48,45)
    add('attack01',[shift(mantle(turn[1],'sway'),-1),lean(mantle(turn[1]),.08,1),
                    sweep(level,0,52,48,28,10),sweep(level,1,52,48,28,10),level])

    # Turn the shield broadside for an unambiguous held pose. The lance is
    # tucked back under the arm so the shield really leads the charge.
    crest=(
        '...####...', '.##lllg##.', '#llgggggd#', '#gmhlghmd#',
        '#gmmlgmmd#', '#gllllggd#', '#gggggggd#', '#gmslgmsd#',
        '#gsmlgmsd#', '#dssggssd#', '.#ggssgd#.', '..##gd##..', '....##....')
    def brace(extension=0,low=0,lit=False,shape='sway',run=False):
        body=block[2].copy()
        body.paste((0,0,0,0),(57,47,68,56))
        body.paste(idle[0].crop((50,49,56,56)),(50,49))
        body=lean(body,.26 if run else .12 if low else 0,low)
        f=mantle(body,shape,48 if run else 46,46+low)
        x=52+extension
        # Chainmail and glove behind the moving shield.
        if extension:
            f.paste(hx('000000'),(54,49+low,x+2,54+low))
            f.paste(hx('7f909a'),(54,50+low,x+2,53+low))
            f.paste(hx('bccdd7'),(55,50+low,x+2,51+low))
        ink={**CAPE_COLOURS,'l':hx('fff5bc'),'g':hx('e5ac48'),'d':hx('89552e')}
        if lit: ink.update(l=hx('ffffff'),g=hx('fff6b2'),d=hx('eeac39'),m=hx('e76436'))
        for j,row in enumerate(crest):
            for i,c in enumerate(row):
                if c!='.': f.putpixel((x+i,43+j+low),ink[c])
        return f
    raised=brace()
    flash=brace(lit=True)
    low=brace(1,1)
    add('block',[mantle(block[2]),flash,raised,mantle(block[3])])
    add('attack02',[raised,shift(low,-2),shift(brace(6,1,True,'lift'),3),
                    shift(brace(4,1,False,'stream'),2),low])
    add('rush',[low]+[brace(3+i%2,i%2,i in (0,4),'lift' if i%2 else 'stream',True)
                      for i in range(5)]+[brace(2,1),raised])
    add('arrival',[brace(1,0,True,'lift'),brace(1,0,True,'stream'),
                   brace(1,1,True,'lift'),low,raised,rest[0]])

    # Re-angle the haft and tip to stop at floor level. The stock swing
    # would pass six pixels below the feet and disappear into the platform.
    def impact(index,holy=False):
        body=chop[index].copy()
        # Follow the back of the helmet and the shield to lift away the
        # white tabard from the source pose before attaching the red mantle.
        for top,bottom,edge in ((45,48,47),(48,49,45),(49,54,44)):
            body.paste((0,0,0,0),(38,top,edge,bottom))
        body.paste((0,0,0,0),(51,30,58,40))
        body.paste((0,0,0,0),(58,30,79,63))
        f=mantle(body,'lift' if index==5 else 'stream',48,46)
        steel=('000000','4c3029','865847','607581','9badb7','bccdd7')
        gold=('7a361c','ac6228','edab39','ffb640','ffdf68','ffffff')
        ink={k:hx(v) for k,v in zip('#abshl',gold if holy else steel)}
        for j,row in enumerate((
                '###.......#...', '#aa###...#l#..', '.##bbb###l#...',
                '...###bbsh##..', '......##shll#.', '.......#s###l#',
                '.......##...##')):
            for i,c in enumerate(row):
                if c!='.': f.putpixel((58+i,51+j),ink[c])
        if index!=7:
            # Taper the arc toward the top of the downswing.
            for y in range(31,57):
                for x in range(56,82):
                    a=math.atan2(y-51,x-56)
                    w=(a+1.55)/(1.9 if index==5 else 3.5)
                    rim=21 if holy else 19
                    r=math.hypot(x-56,y-51)
                    if rim-5*w<r<=rim and (index==5 or a>-.65):
                        c=('ffca51' if r>rim-1.5 else 'fff5af') if holy else 'd5d5d5'
                        f.putpixel((x,y),hx('ffffff' if index==5 and r<rim-1.5 else c))
        return f
    windup=[mantle(p,'sway',46,45) for p in chop[2:5]]
    add('attack03',windup+[impact(i) for i in (5,6,7)])
    def spark(p,x,y,r):
        f=p.copy()
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if abs(i)+abs(j)<=r and abs(i*j)<r/2:
                    f.putpixel((x+i,y+j),hx('ffce55' if abs(i)+abs(j)>=r-1 else 'ffffff'))
        return f
    add('judgment',[windup[0],windup[1],spark(windup[2],57,34,3),
                    spark(windup[1],56,33,6),impact(5,True),impact(6,True),
                    impact(7,True),impact(7)])
    # Follow the hips of each wind-up. The lance arc stays on the original
    # layer below the feet. Keep the shield's bottom corner over the boots.
    for name,offsets in (
        ('block',[0,0,0,0]),('attack01',[-1,0,1,1,1]),
        ('attack02',[0,-2,3,2,0]),('attack03',[0,0,0,1,1,1]),
        ('judgment',[0,0,0,0,1,1,1,1]),('arrival',[0]*6),('rush',[0]*8)):
        key='templar_'+name
        poses=cut(out[key])
        sheet=Image.new('RGBA',(out[key].width,800))
        for col,(pose,dx) in enumerate(zip(poses,offsets)):
            for row in range(8):
                foot=boot_step(pose,row,dx,guard=name=='block' and col==2)
                if name in ('block','attack02','arrival','rush'):
                    foot.alpha_composite(pose.crop((54+dx,53,63+dx,56)),(54+dx,53))
                sheet.paste(foot,(100*col,100*row))
        out[key+'_stride']=sheet
    return out

def sheets(ROOT):
    B=ROOT+"/BaseAsset/Characters(100x100 split)/";N=ROOT+"/NewAnimations/";O={}
    b=lambda n,a:load(f"{B}{n}/{n}/{n}_{a}.png");n=lambda a:load(f"{N}Swordsman/Swordsman/Swordsman_{a}.png")
    for k,c in(("sw","Swordsman"),("soldier","Soldier"),("archer","Archer"),("slime","Slime"),("orc","Orc"),("aorc","Armored Orc")):
        for a in("Idle","Walk","Hurt","Death","Attack01","Attack02"): O[f"{k}_{a.lower()}"]=b(c,a)
    O["aorc_smash"]=armored_smash(O["aorc_attack01"],O["aorc_attack02"])
    O.update(templar_sheets(b))
    O.update(wizard.sheets(b,cut,strip))
    O.update(lancer.sheets(b,cut,strip))
    O["orc_pounce"]=orc_pounce(O["orc_attack01"])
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
    c=cut(O["soldier_attack02"]);c[3],c[4]=trail(c[5],0),trail(c[5],1);O["soldier_attack02"]=strip(c)
    a=cut(O["soldier_attack01"])
    bare=c[5].copy();q=bare.load()                         # the same stroke with the hand empty
    for x in range(56,100):
        for y in range(53,60): q[x,y]=(0,0,0,0)
    for y in(53,54,55): q[56,y]=(0,0,0,255)
    O["soldier_throw"]=strip([a[1],a[2],bare,bare]);O["fx_blade"]=thrown(c[5])
    O["soldier_whirl"]=whirl(c[5]);O["soldier_slash"]=strip([shift(a[5],-1),shift(a[5],-2),c[5],c[5]])
    # his third blow: the sword drawn back behind him, then the first cut the other way round, from behind him to the front
    M=lambda f:f.transpose(Image.FLIP_LEFT_RIGHT);O["soldier_third"]=strip([shift(a[5],-1),shift(a[5],-2)]+[M(sweep(M(c[5]),i,44)) for i in(0,1)]+[c[5]])
    O["fxb_slash"]=stroke(84,80,66,20,-205,38,.52,.08,False)
    O["fxb_slash2"]=stroke(60,72,98,24,-172,32,.3,.12,True)                                  # drawn right back: his feet at x=60
    # a blow drawn back: the light on his blade, blue where it is held up to be thrown, fire where it lies behind him for the big cut
    O["soldier_charge0"]=charge(a[2],(56,34,60,47),True,('ffffff','c4e8ff','6cb4f4','3070c0'));O["soldier_charge1"]=charge(cut(O["soldier_slash"])[0],(35,53,48,57),False,('ffffff','ffe48c','f49038','c04c28'))
    strip(D["sw"]).save(N+"Swordsman/Swordsman/Swordsman_Dash.png")
    for k in D: O[k+"_dash"]=strip(D[k])
    O.update(king_sheets(ROOT))
    O.update(bowaim.aimed(O["archer_attack01"],O["archer_attack02"]))
    bowstride.add(O)
    meleestride.add(O)
    # The player reuses the original art above and below this 16-pixel band.
    # Store only that band to avoid eight copies of every full sprite on GPU.
    for key,im in list(O.items()):
        if not key.endswith('_stride'): continue
        band=Image.new('RGBA',(im.width,8*16))
        for i in range(8):
            band.paste(im.crop((0,i*100+44,im.width,i*100+60)),(0,i*16))
        O[key]=band
    return O

def king_sheets(ROOT):
    # goblin king: 200x200 frames, feet y=112, centre x=100
    O={}
    folder=ROOT+'/BaseAsset/Characters(100x100 split)/Elite Orc/Elite Orc/'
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
        poses=cut(load(folder+'Elite Orc_'+a+'.png'))
        assert len(poses)==len(CAPE_POSES[a]),a
        for i,f in enumerate(poses):
            q=f.load()
            for y in range(100):
                for x in range(100): q[x,y]=GM.get(q[x,y],q[x,y])
            F.append(epx(king_pose(f,a,i)))
        O["gking_"+a.lower()]=strip(F)
        O["gking2_"+a.lower()]=cursed(O["gking_"+a.lower()])
    return O
