"""Saint (re-dressed priest frames) and receptionist (drawn to the priest's proportions)."""
from PIL import Image
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))+(255,)
SK={'#':'000000','S':'f2dad2','s':'edbeb6','v':'e0b3a5','i':'da957c','w':'ffffff'}
def P(**k): d={a:hx(b) for a,b in SK.items()};d.update({a:hx(b) for a,b in k.items()});return d
def put(pal,y0,rows,im=None,x0=40):
    im=im or Image.new("RGBA",(100,100))
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch!='.': im.putpixel((x0+i,y0+j),pal[ch])
    return im
# ---- the saint: the pack's own priest frames, re-dressed. long golden hair, circlet, white gown, crystal staff
MAPC={'a24736':'a8743a','ca7759':'dba54a','da957c':'f2d080','4f728f':'f4f1ea','2f506b':'b4bccd','3c5e7b':'ddb75f','1f1a1a':'c9a24c','7a483e':'c99a4b','91655b':'f0d890','be4242':'54a5f4','91725c':'d6d8e0','313f86':'2f5a96','4c6380':'4aa0e0','e0e0e0':'f7f5ef','bec6ce':'cfd4e0','9facba':'b4bccd','d7e26c':'9cd4ff','b3d963':'5f9fe8','eef2cb':'ffffff'}
MAPC={hx(a):hx(b) for a,b in MAPC.items()}
STAFF={hx(k) for k in('7a483e','91655b','be4242','d7e26c','b3d963','eef2cb')}
SP=P(D='a8743a',h='dba54a',H='e8bc5c',L='f8e4a4',y='ddb75f',Y='fff0b0',o='54a5f4',W='f7f5ef',d='cfd4e0',q='a4adc2',b='86a6d8')
HAIR=["....#####...","..##LLHHh##.",".#hLLLHHHhh#",".#DHLHHHHhh#",".#yyyYoYyyy#",".#DhHhSHhSh#"]                    # y 40..45, x from 44
def frame(root,anim,i):
    im=Image.open(f"{root}/BaseAsset/Characters(100x100 split)/Priest/Priest/Priest_{anim}.png").convert("RGBA").crop((i*100,0,i*100+100,100));p=im.load()
    cr=[(x,y) for y in range(100) for x in range(100) if p[x,y]==hx('ddb75f')];top=min(y for _,y in cr);dx=[x for x,y in cr if y==top][0]-51;dy=top-40
    o=Image.new("RGBA",(100,100));q=o.load()
    for y in range(48+dy,56):                                                      # long hair hanging down her back
        w=(44,48) if y<54 else (45,48)
        for x in range(w[0]+dx,w[1]+dx): q[x,y]=hx('a8743a' if x==w[0]+dx or y>53 else 'dba54a')
        q[w[0]+dx-1,y]=hx('000000')
    for y in range(100):
        for x in range(100):
            c=p[x,y]
            if not c[3]: continue
            st=c in STAFF and x>=54+dx
            if y<=45+dy and x<=55+dx and not st: continue                          # the bishop's hat goes
            if y>=54 and x<=55+dx and not st: continue                              # so do the bare feet
            q[x,y]=MAPC[c] if c in MAPC and (st or c not in STAFF) else hx('cfd4e0') if c in STAFF else c
    put(SP,40+dy,HAIR,o,44+dx)
    return o,dx,dy
def gown(o,dx,dy,sw=0):
    """floor-length skirt, always reaching the ground"""
    q=o.load()
    for y in range(53+dy,57):
        k=max(0,y-52);a,b=(46,54) if y<54 else (45,54) if y<55 else (44,55+(sw>0));a+=dx;b+=dx
        if y==56: a-=0
        for x in range(a,b+1):
            if q[x,y][3] and q[x,y] in(hx('c99a4b'),hx('f0d890')) and x>54+dx: continue
            if q[x,y]==hx('e0b3a5'): continue
            c='000000' if x in(a,b) or y==56 else 'a4adc2' if x<a+2 else 'cfd4e0' if x<a+4 or x==b-1 else '86a6d8' if x==50+dx+(y>54)*sw else 'f7f5ef'
            q[x,y]=hx(c)
def lids(o,dx,dy):
    q=o.load()
    for x in range(46+dx,55+dx):
        if q[x,46+dy]==hx('2f5a96'): q[x,46+dy]=hx('f2dad2')
        if q[x,47+dy] in(hx('4aa0e0'),hx('ffffff')): q[x,47+dy]=hx('7a5a68')
def kneel(root,shut,b=0):
    o,dx,dy=frame(root,"Idle",0)
    if shut: lids(o,dx,dy)
    # torso, forearm, thigh and trailing skirt are kept apart by outlines so the pose reads at this size
    G=["........#Dh#WWyWd#......","........#Dh#WWyqSS#.....","........#Dh#yyyqss#.....","......##qD#dWWbWWWd#....","....##qqdd#dWWWbWWWd#...","....#################..."]
    im=put(SP,51,G,None,36);st=o.crop((56,30,64,58));p=st.load()
    for y in(16,17): p[0,y]=(0,0,0,0)
    hd=o.crop((40,38,57,49));h=hd.load()
    for y in(9,10):
        h[3,y]=(0,0,0,0);h[4,y]=hx('000000');h[5,y]=hx('a8743a');h[6,y]=hx('dba54a')
    im.alpha_composite(hd,(40,40+b));im.alpha_composite(st,(56,30))
    for x in range(54,62): im.putpixel((x,57),(0,0,0,0))
    for y in range(50,57):                                                                 # the shaft, down to the floor
        for x,c in((56,'000000'),(57,'c99a4b'),(58,'000000')): im.putpixel((x,y),hx(c if y<56 else '000000'))
    for x,y,c in((55,52,'f2dad2'),(56,52,'f2dad2'),(57,52,'edbeb6'),(55,53,'edbeb6'),(56,53,'edbeb6'),(57,53,'e0b3a5'),(58,52,'000000'),(55,51,'000000'),(56,51,'000000'),(55,54,'000000'),(56,54,'000000')): im.putpixel((x,y),hx(c))
    return im
def saint_strip(root):
    F=[kneel(root,True),kneel(root,True,1),kneel(root,False)]
    for a,n in(("Idle",6),("Walk",8),("Heal",6)):
        for i in range(n): o,dx,dy=frame(root,a,i);gown(o,dx,dy,(i//2)%2 if a=="Walk" else 0);F.append(o)
    return F
# ---- people of today. same skeleton (the priest), different hair, hats and clothes, so nobody alive wears a dead hero's face
def dress(root,anim,i,cmap,pal,top,at=(44,40),back=None,staff=True,feet=None):
    """returns (image, dx, dy). back=(dark, light, last row) hangs hair behind; at is where the head grid goes in the reference frame"""
    im=Image.open(f"{root}/BaseAsset/Characters(100x100 split)/Priest/Priest/Priest_{anim}.png").convert("RGBA").crop((i*100,0,i*100+100,100));p=im.load()
    cr=[(x,y) for y in range(100) for x in range(100) if p[x,y]==hx('ddb75f')];t=min(y for _,y in cr);dx=[x for x,y in cr if y==t][0]-51;dy=t-40
    m={hx(a):hx(b) for a,b in cmap.items()};o=Image.new("RGBA",(100,100));q=o.load()
    if back:
        for y in range(47+dy,back[2]+1+dy):
            for x,c in((43,'000000'),(44,back[0]),(45,back[1]),(46,back[1])): q[x+dx,y]=hx(c if y<back[2]+dy else '000000')
    for y in range(100):
        for x in range(100):
            c=p[x,y]
            if not c[3]: continue
            st=c in STAFF and x>=54+dx
            if y<=45+dy and x<=55+dx and not st or not staff and x>=56+dx: continue
            if feet and y>=54+dy and x<=55+dx and not st: continue
            q[x,y]=m.get(c,c)
    if feet: put(pal,54+dy,feet[:1]*(1-dy)+feet[1:] if dy<=0 else feet[dy:],o,45+dx)
    if not staff:
        for y in range(100):
            for x in range(1,99):
                if q[x,y][3] and q[x,y]!=hx('000000') and not q[x+1,y][3]: q[x+1,y]=hx('000000')
    put(pal,at[1]+dy,top,o,at[0]+dx);return o,dx,dy
def shut(o,dx,dy,lid,eye):
    q=o.load()
    for x in range(46+dx,55+dx):
        if q[x,46+dy]==hx(lid): q[x,46+dy]=hx('f2dad2')
        if q[x,47+dy] in(hx(eye),hx('ffffff')): q[x,47+dy]=hx('7a4a44')
# receptionist: chestnut hair tied over the shoulder, white blouse, navy waistcoat, guild pin
RMAP={'a24736':'63341f','ca7759':'8f5232','da957c':'bd7a4e','4f728f':'f4efe4','2f506b':'c4bdb4','3c5e7b':'c4483c','1f1a1a':'2b4068','e0e0e0':'3f6096','bec6ce':'33507e','9facba':'2b4068','7a483e':'3f6096','91725c':'33507e','313f86':'35503c','4c6380':'4f9a6c','ddb75f':'ddb75f'}
RP=P(d='c4bdb4',D='63341f',h='8f5232',H='a9643c',L='d29a68',N='3f6096',m='2b4068',W='f4efe4',K='4a3a44',O='2c2028',y='ddb75f',r='c4483c')
RTOP=["....#####...","..##HLLHh##.",".#hHLLHHHhh#",".#DHLHHHhhh#",".#DhHHhHHhy#",".#DhHSHhHSh#"]
RFEET=["#mNNNNNm#",".#K##K#..",".#O##O#.."]
def recep_strip(root):
    F=[]
    for i in(0,1,2,3,4,5,0,0):
        o,dx,dy=dress(root,"Idle",i,RMAP,RP,RTOP,back=('63341f','8f5232',53),staff=False,feet=RFEET);q=o.load()
        for x in(44,45,46): q[x+dx,50+dy]=hx('c4483c')                                  # ribbon round the tail of hair
        q[51+dx,51+dy]=hx('ffe08a')
        for x,y,c in((54,52,'f2dad2'),(54,53,'e0b3a5'),(55,52,'000000'),(55,53,'000000'),(56,53,None),(56,52,None)): q[x+dx,y+dy]=hx(c) if c else (0,0,0,0)
        F.append((o,dx,dy))
    shut(*F[6],'35503c','4f9a6c');o,dx,dy=F[7]
    put(RP,49+dy,["#####.","WWNSS#","dWNSs#","#####."],o,54+dx);return [f[0] for f in F]
# elf ranger
EMAP={'a24736':'6f8f86','ca7759':'a8cfc0','da957c':'dff2e4','4f728f':'5a8a4c','2f506b':'3e6438','3c5e7b':'c9a24c','1f1a1a':'5a3c28','e0e0e0':'c9a678','bec6ce':'a88658','9facba':'8a6a42','7a483e':'7a5232','91655b':'c8d2dc','be4242':'eef4f8','91725c':'6a4a30','313f86':'2f5a3c','4c6380':'5fb05a'}
EP=P(D='6f8f86',h='a8cfc0',H='c4e2d4',L='eefaf0',y='c9a24c',g='5a8a4c')
ETOP=["....#####...","..##HLLHh##.",".#hHLLHHHhh#",".#DHLHHHhhh#",".#yygyygyyy#",".#DhHSHhHSh#"]
def elf(root,a,i):
    o,dx,dy=dress(root,a,i,EMAP,EP,ETOP,back=('6f8f86','a8cfc0',54));put(P(),44+dy,["##..","#SSS","..##"],o,41+dx);return o
# young witch
WMAP={'a24736':'8a3f1c','ca7759':'d0662c','da957c':'f09a50','4f728f':'7a5a9c','2f506b':'54397a','3c5e7b':'f0a040','1f1a1a':'2a2036','e0e0e0':'5c5070','bec6ce':'4a4060','9facba':'3a324c','7a483e':'8a5c36','91655b':'d8b060','be4242':'f0d080','91725c':'3a324c','313f86':'3a2a5a','4c6380':'8a5ac0'}
WP=P(D='8a3f1c',h='d0662c',H='f09a50',p='3c3054',Q='5a4a7c',o='f0a040',Y='ffd890')
WTOP=[".......##.......","......#Qp#......",".....#Qpp#......",".....#Qppp#.....","....#QQppp#.....","....#Qppppp#....","...#QQpppppp#...","...#oooYYooo#...",".##QQQpppppp##..","#QQQQQpppppppp#.",".#############..","...#DhHhShHSh#.."]
def witch(root,a,i): return dress(root,a,i,WMAP,WP,WTOP,at=(42,34),back=('8a3f1c','d0662c',52))[0]
# one-eyed veteran in a horned helmet, built like the blacksmith
def veteran(k):
    import townsfolk as T
    if 'Veteran' not in T.CH:
        sm=T.SMITH;P2=dict(sm['P']);P2.update(T.pal(B='4a4a56',b='74747f',V='a4a4ae',a='3a4a3a',A='566a50',d='74886a',R='7a6a58',r='b8a888',x='7c8894',X='c0cad2',v='525e6a',n='3b3b46',N='565766'));P2.update(u=T.c('f0e4c8'),U=T.c('c0a880'))
        head=(40,35,["..#....#####....#...",".#u#.##xXXXx##.#u#..",".#uU#xXXxXXxxx#Uu#..","..#UuxXXxXXxxvuU#...","...#vvvvvvvvvvv#....","...#ksSSSSSSSss#....","..#BkiiiSSSeeSB#....","..#BBiiSSSSwfSB#....","...#BBsSkssSSB#.....","...#BbbVVVVVbB#.....","....#BbVbbbVb#......","....#BbbVVbbB#......"])
        T.CH['Veteran']=(dict(P=P2,head=head,body=sm['body']),('n','N','o'))
    return T.idle('Veteran')[k]
# ---- the hero of a hundred years ago: the swordsman's moves, but white hair, gilded plate and a long red cloak
OMAP={'9a414a':'56648e','c06363':'8796c0','d08282':'aab8da','e29898':'cfd9ee','2d0909':'3a3f58','380604':'1c2f5a','8b0e09':'2f7ad0','7f909a':'c08a38','c5d0d5':'f2cf74','e8eef2':'fff2c0','9badb7':'d9a850','607581':'94662a','90a8b3':'e0b458','33433e':'8c2430','283833':'641824','cea74e':'54a5f4','ddb75f':'9cd4ff','426072':'7a2634','243955':'4c1622','914a33':'ddb75f'}
OMAP={hx(a):hx(b) for a,b in OMAP.items()}
CLOAK=[".......##..","......#rR#.",".....#rrR#.",".....#rrRR#","....#rrRRR#","...#lrrRRR#","...#lrRRRR#","..#lrrRRRR#","..#########"]
CP=P(r='c03a40',R='8c2430',l='e0605c')
def gild(im,w=100,h=100):
    """im: any swordsman sheet made of w x h frames, without effects"""
    o=Image.new("RGBA",im.size)
    for Y in range(0,im.height,h):
        for X in range(0,im.width,w):
            f=im.crop((X,Y,X+w,Y+h));p=f.load();sk=[(x,y) for y in range(h) for x in range(w) if p[x,y]==hx('f2dad2')]
            if not f.getbbox(): continue
            t=Image.new("RGBA",(w,h))
            if len(sk)>=4:
                top=min(y for _,y in sk);fx=sorted(x for x,y in sk if y<top+3);fx=fx[len(fx)//2];
                for j,r in enumerate(CLOAK):
                    for i,ch in enumerate(r):
                        x,y=fx-14+i,top+3+j
                        if ch!='.' and 0<=x<w and 0<=y<h: t.putpixel((x,y),CP[ch])
            for y in range(h):
                for x in range(w):
                    if p[x,y] in OMAP: p[x,y]=OMAP[p[x,y]]
            t.alpha_composite(f);o.paste(t,(X,Y))
    return o
def living(root,w,a="Idle"):
    n=6 if a=="Idle" else 8
    return [veteran(i) for i in range(6)] if w=="veteran" else [dict(elf=elf,witch=witch)[w](root,a,i) for i in range(n)]
