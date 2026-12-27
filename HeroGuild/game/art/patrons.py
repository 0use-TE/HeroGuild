"""People of the hall at 640x360. Built from the packs' own faces and bodies (new hair, clothes and gear, so none of them
is one of the eight), then given drinking arms, seats and instruments. Frames are 80x72, feet at (40,64)."""
import colorsys,math,numpy as np
from PIL import Image,ImageDraw
import hires
FW,FH,CX,CY=80,72,40,64;INK=(24,16,30,255);c=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))+(255,)
class Cast:
    def __init__(s,root): s.B=root+"/BaseAsset/Characters(100x100 split)/";s.N=root+"/NewAnimations/"
    def pack(s,n,a="Idle",f=0): return Image.open(f"{s.B}{n}/{n}/{n}_{a}.png").convert("RGBA").crop((f*100,0,f*100+100,100))
    def folk(s,n,a="Idle",f=0): return Image.open(f"{s.N}Townsfolk/{n}/{n}/{n}_{a}.png").convert("RGBA").crop((f*100,0,f*100+100,100))
    def cast(s,n,f=0): return Image.open(f"{s.N}GuildCast/{n}.png").convert("RGBA").crop((f*100,0,f*100+100,100))
def dye(im,box,frm,hue,sat=1.,val=1.,smin=.12):
    """move a range of hues inside a box to another colour, keeping the shading"""
    im=im.copy();p=im.load()
    for y in range(box[1],box[3]):
        for x in range(box[0],box[2]):
            r,g,b,a=p[x,y]
            if a<250 or r+g+b<30: continue
            h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255);h*=360
            if s>=smin and (frm[0]<=h<=frm[1] or frm[0]<=h-360<=frm[1]): q=colorsys.hsv_to_rgb(hue/360,min(1,s*sat),min(1,v*val));p[x,y]=(*[round(k*255) for k in q],255)
    return im
def keep(im,x0,x1,cut=()):
    """drop whatever is carried outside x0..x1 and close the outline again"""
    a=np.array(im);a[a[...,3]<250]=0;a[:,:x0]=0;a[:,x1:]=0
    for b in cut: a[b[1]:b[3],b[0]:b[2]]=0
    s=(a[...,3]>0)&(a[...,:3].sum(2)>30);n=np.zeros_like(s)
    for d,x in((1,0),(-1,0),(1,1),(-1,1)): n|=np.roll(s,d,x)
    a[n&(a[...,3]==0)]=(0,0,0,255);return Image.fromarray(a)
def head(body,top,y,dx=0): o=Image.new("RGBA",(100,100));o.paste(body.crop((0,y,100,100)),(0,y));t=top.crop((0,0,100,y));o.alpha_composite(t,(max(0,dx),0));return o
def big(im): im=im.crop((30,24,70,60));im.paste((0,0,0,0),(0,33,40,36));return hires.refine(im)                                    # 80x72, feet at y 64
def stroke(d,pts,w,col):
    d.line(pts,fill=INK,width=w+2,joint="curve");[d.ellipse((x-w/2-1,y-w/2-1,x+w/2,y+w/2),fill=INK) for x,y in pts];d.line(pts,fill=col,width=w,joint="curve")
def shiftrows(im,y,dy):
    o=im.copy();t=im.crop((0,0,FW,y));o.paste((0,0,0,0),(0,0,FW,y));o.alpha_composite(t,(0,dy));return o
MUG=["..www...","wWWWWw..","WWWWWWnn","bBBhbb.n","nnnnnn.n","bBBhbbnn","bBBhbb..","nnnnnn.."]
MP=dict(w=c('fff8e8'),W=c('e8d8b8'),b=c('7a4a34'),B=c('a86c44'),h=c('c89058'),n=c('8893a2'))
def mugs():
    m=Image.new("RGBA",(12,12))
    for j,r in enumerate(MUG):
        for i,ch in enumerate(r):
            if ch!='.': m.putpixel((2+i,2+j),MP[ch])
    a=np.array(m);s=a[...,3]>0;n=np.zeros_like(s)
    for d,x in((1,0),(-1,0),(1,1),(-1,1)): n|=np.roll(s,d,x)
    a[n&~s]=INK;return Image.fromarray(a)
def sleeved(im,pts,col,r=2.1):
    """a bent arm as one smooth shape: lit from above, outlined except where it joins the shoulder"""
    a=np.array(im);Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]]+.5;m=np.zeros(X.shape,bool)
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        dx,dy=x1-x0,y1-y0;t=np.clip(((X-x0)*dx+(Y-y0)*dy)/max(.01,dx*dx+dy*dy),0,1);m|=(X-x0-t*dx)**2+(Y-y0-t*dy)**2<=r*r
    e=np.zeros_like(m)
    for d,x in((1,0),(-1,0),(1,1),(-1,1)): e|=np.roll(m,d,x)
    a[e&~m&((X-pts[0][0])**2+(Y-pts[0][1])**2>9)]=INK;q=np.array(c(col)[:3],float);up=m&~np.roll(m,1,0);dn=m&~np.roll(m,-1,0)
    a[m]=c(col);a[up]=(*np.minimum(255,q*1.14).astype(int),255);a[dn]=(*(q*.72).astype(int),255);return Image.fromarray(a)
def drinker(im,sleeve,shoulder,mouth,skin='edbeb6',top=47):
    """8 frames: 0-3 talking with the mug held at the chest, 4 lifting, 5-6 drinking, 7 lowering. The hanging arm on the mug's side is
    taken off at the shoulder and drawn anew, so there are two arms and not three. They all keep behind their table, bodies whole"""
    a=np.array(big(im));sx,sy=shoulder;a[top:66,sx+1:]=0
    for y in range(top,65):
        if a[y,sx,3] and a[y,sx,:3].sum()>90: a[y,sx+1]=INK
    b=Image.fromarray(a);M=mugs();o=Image.new("RGBA",(FW*8,FH));mx,my=mouth
    for f in range(8):
        dy=2 if f in(1,2) else 0
        k=b.copy()
        k=shiftrows(k,46,dy);p={4:.55,5:1,6:1,7:.5}.get(f,0);S0=(sx-1,sy+dy);rest=(sx+9,sy+3+dy);lift=(mx+7,my+2)
        hx,hy=(rest[0]+(lift[0]-rest[0])*p,rest[1]+(lift[1]-rest[1])*p);elbow=(S0[0]+3+p*3,S0[1]+5-p*1)
        k=sleeved(k,[S0,elbow,(hx-1,hy+1)],sleeve);d=ImageDraw.Draw(k);m=M.rotate({5:50,6:62,4:16,7:14}.get(f,0),0);k.alpha_composite(m,(round(hx)-5,round(hy)-8))
        d.ellipse((hx-3,hy-2,hx+2,hy+3),fill=INK);d.ellipse((hx-2,hy-1,hx+1,hy+2),fill=c(skin));o.paste(k,(f*FW,0))
    return o
def burly(im,rows,cols,drop=(),top=None,arm=None):
    """a bigger build out of the same pixels: whole rows and columns are repeated (never scaled), the feet stay where they are. `top` is where the crest sits when standing, so a walking head keeps its own rows. `legs` in rows is the lowest row there is; from column `arm` on it is the weapon, which only moves"""
    a=np.asarray(im);d=0 if top is None else im.getbbox()[1]-top;low=im.getbbox()[3]-1;legs=rows.count('legs');rows=[low if r=='legs' else r+d for r in rows]
    R=[r for r in range(100) for _ in range(1+rows.count(r))][len(rows):len(rows)+100];X=[x for x in range(100) if x not in drop for _ in range(1+cols.count(x))][len(cols)//2:];X=(X+[99]*100)[:100];b=a[R]
    if arm: b=np.concatenate([b[:,:arm],np.roll(a,-legs,0)[:,arm:]],1)
    return Image.fromarray(b[:,X])
def greaves(im,hip,keep=99,step=None,near=52,far=48,rag=1):
    """plate from the hem down: two legs of the same steel, a bright knee, a pointed boot. hip: first row of leg; from column `keep` on nothing is touched; step 0..7 is the place in the walk"""
    a=np.array(im);a[hip:57,47:keep]=0;a[hip+rag:57,40:47]=0;K=("d2dce0","a4b4bc","788a96","50626f","384854");s=0 if step is None else math.cos((step-3)*math.pi/4)
    for c,k,m,up in((far,1,-1,step==5),(near,0,1,step==1)):
        x=(near+far)//2+round(2.4*s*m) if step is not None else c;low=56-up;L={}
        for y in range(hip,low+1):
            if y==low: L.update({(x-1,y):2+k,(x,y):1+k,(x+1,y):0+k,(x+2,y):1+k})
            else: L.update({(x-1,y):(0 if y==hip+1 else 1)+k,(x,y):(0 if y==hip+1 else 2)+k,(x+1,y):(1 if y==hip+1 else 3)+k})
        for x0,y in L:
            for q in((x0-1,y),(x0+1,y)):
                if q not in L and q[0]<keep and (q[0]>46 or y>hip): a[q[1],q[0]]=(0,0,0,255)
        for (x0,y),t in L.items():
            if x0<keep: a[y,x0]=(*bytes.fromhex(K[t]),255)
    return Image.fromarray(a)
def breathe(im,n=6,neck=46):
    b=big(im);o=Image.new("RGBA",(FW*n,FH));[o.paste(shiftrows(b,neck,2 if n//3<=f<n-1 else 0),(f*FW,0)) for f in range(n)];return o
def bard(im):
    b=big(im);o=Image.new("RGBA",(FW*6,FH))
    for f in range(6):
        k=shiftrows(b,46,2 if f in(2,3) else 0);d=ImageDraw.Draw(k);d.line((CX+4,51,CX+22,40),fill=INK,width=5);d.line((CX+4,51,CX+22,40),fill=c('8c5642'),width=3);d.line((CX+19,41,CX+25,36),fill=INK,width=5);d.line((CX+20,41,CX+24,38),fill=c('c8935c'),width=2)
        d.ellipse((CX-9,45,CX+8,59),fill=INK);d.ellipse((CX-8,46,CX+7,58),fill=c('a86c44'));d.ellipse((CX-7,46,CX+4,54),fill=c('d09a5c'));d.ellipse((CX-3,49,CX+2,54),fill=c('3a1c20'));d.line((CX-6,54,CX+20,41),fill=c('f6dca4'))
        y=(50,53,55,53,51,54)[f];d.ellipse((CX-4,y-2,CX+1,y+3),fill=INK);d.ellipse((CX-3,y-1,CX,y+2),fill=c('edbeb6'));d.ellipse((CX+13,42,CX+18,47),fill=INK);d.ellipse((CX+14,43,CX+17,46),fill=c('edbeb6'));o.paste(k,(f*FW,0))
    return o
def maid(C):
    o=Image.new("RGBA",(FW*8,FH))
    # Palm, forearm and rolled sleeve share the body's two-pixel grid.
    arm=(
        'ww#pss#',
        'mwwph#',
        'meee#',
        '.###',
    )
    colors={'#':INK,'s':c('edbeb6'),'p':c('f2dad2'),'h':c('cd917e'),
            'w':c('fff8e8'),'m':c('d6cfc1'),'e':c('aca495')}
    for f in range(8):
        im=dye(keep(C.folk("Village Woman","Walk",f),42,56),(40,36,60,48),(-20,25),215,1.1,1.0,.32)
        k=big(im);d=ImageDraw.Draw(k)
        shoulder=k.getbbox()[1]+20
        # Remove the old basket and close the skirt below the raised arm.
        k.paste((0,0,0,0),(48,shoulder-2,FW,FH))
        d.rectangle((48,shoulder+8,49,65),fill=INK)
        y=shoulder-6
        # Tuck the elbow into the apron, with the palm under the middle mug.
        d.rectangle((44,shoulder+6,47,shoulder+7),fill=colors['m'])
        for j,row in enumerate(arm):
            for i,ch in enumerate(row):
                if ch=='.': continue
                x0,y0=44+2*i,y+6+2*j
                d.rectangle((x0,y0,x0+1,y0+1),fill=colors[ch])
        d.rectangle((46,y,67,y+3),fill=INK)
        d.rectangle((48,y+4,65,y+5),fill=INK)
        d.rectangle((48,y+2,65,y+3),fill=c('8893a2'))
        for x in (48,54,60):
            d.rectangle((x,y-8,x+7,y+1),fill=INK)
            d.rectangle((x+2,y-6,x+5,y-1),fill=MP['b'])
            d.rectangle((x+2,y-4,x+3,y-1),fill=MP['h'])
            d.rectangle((x+2,y-6,x+5,y-5),fill=MP['W'])
            d.rectangle((x+2,y-8,x+3,y-7),fill=MP['w'])
        o.paste(k,(f*FW,0))
    return o
def everything(root):
    C=Cast(root);O={};mer=keep(C.folk("Merchant"),42,60,((40,30,44,50),))
    hair=dye(keep(C.pack("Swordsman"),42,58),(40,34,60,50),(-25,14),24,.85,.8,.3);[hair.putpixel((x,y),c(k)) for x,y,k in((49,46,'143028'),(50,46,'143028'),(53,46,'143028'),(50,47,'3f9a6c'),(53,47,'3f9a6c'))]                                 # a knight with her visor up, dark hair
    kn=dye(keep(C.pack("Knight"),44,56),(40,46,60,58),(-25,15),140,.8,.9,.35);O["p_knight"]=drinker(head(kn,hair,49),'7e8794',(46,53),(46,48),top=50)
    dw=keep(C.folk("Blacksmith"),40,55);dw=dye(dw,(38,45,58,55),(0,40),18,.75,.62,.5);O["p_dwarf"]=drinker(dw,'8a4a40',(46,50),(46,45),top=45)
    fa=dye(keep(C.folk("Villager"),43,60,((40,30,45,45),)),(40,34,60,45),(60,140),8,1.35,1.15,.1);O["p_farmer"]=drinker(fa,'e4dcd0',(45,52),(45,49),top=49)
    tr=dye(dye(mer,(40,34,60,46),(240,330),150,.9,.9,.1),(40,46,60,58),(150,220),18,1.0,1.1,.1);O["p_traveller"]=drinker(tr,'8a5a44',(45,51),(43,46))
    O["p_miller"]=breathe(dye(fa,(40,34,60,45),(-20,40),44,.5,1.3,.3))                       # on his feet, in a flour-pale cap
    O["p_veteran"]=drinker(keep(C.cast("Veteran"),38,60),'8a7a68',(46,50),(47,46));O["p_bard"]=bard(dye(dye(mer,(40,34,60,46),(240,330),350,1.2,1.2,.1),(40,46,60,58),(150,220),340,1.0,1.15,.1))
    O["p_maid"]=maid(C);O["p_templar"]=breathe(greaves(burly(dye(C.pack("Knight Templar"),(36,30,72,60),(-25,20),215,.95,1.0,.45),[43,50,'legs','legs'],[47,50],(58,61)),54,near=51,far=47,rag=0),neck=40);O["p_axeman"]=breathe(dye(C.pack("Armored Axeman"),(36,30,72,60),(150,260),32,1.5,1.05,.05))
    O["p_mage"]=breathe(dye(keep(C.pack("Wizard"),42,55),(38,34,60,58),(205,275),165,.8,.85,.2));O["p_elf"]=breathe(C.cast("Elf Ranger"));O["p_witch"]=breathe(C.cast("Witch"));O["p_recep"]=breathe(C.cast("Receptionist"))
    return O
def walker(C,get,n=8):
    """a walking sheet from any function frame -> 100x100 picture"""
    o=Image.new("RGBA",(FW*n,FH));[o.paste(big(get(f)),(f*FW,0)) for f in range(n)];return o
def townsfolk(root):
    C=Cast(root);O={};V=lambda a="Idle",f=0:keep(C.folk("Villager",a,f),43,60,((40,30,45,45),));W=lambda a="Idle",f=0:keep(C.folk("Village Woman",a,f),42,58)
    sm=Image.new("RGBA",(960,FH))
    for f in range(8): k=C.folk("Blacksmith","Forge",f).crop((30,24,90,60));k.paste((0,0,0,0),(0,33,60,36));sm.paste(hires.refine(k),(f*120,0))
    O["p_smith"]=sm;O["p_oldfarmer"]=breathe(V());O["p_merchant"]=breathe(C.folk("Merchant"));O["p_woman"]=breathe(W())
    O["p_woman_w"]=walker(C,lambda f:W("Walk",f))
    bk=lambda im:dye(dye(im,(40,30,60,46),(-20,60),30,.55,1.25,.2),(40,46,60,58),(60,360),36,.5,1.2,.08);O["p_baker"]=breathe(bk(W()));O["p_florist"]=breathe(dye(dye(W(),(40,30,60,42),(-25,9),128,.9,1.0,.3),(40,46,60,58),(70,180),325,.9,1.2,.1))
    gd=lambda im:dye(im,(36,30,72,60),(-30,20),214,1.0,1.0,.4);gb=lambda im,f=None:greaves(burly(gd(im),[46,50,'legs','legs'],[46,48],top=39,arm=55),53+im.getbbox()[1]-39,56,f);O["p_guard"]=breathe(gb(C.pack("Knight")),neck=40);O["p_guard_w"]=walker(C,lambda f:gb(C.pack("Knight","Walk",f),f))
    O["p_alch"]=breathe(dye(dye(C.pack("Priest"),(36,30,72,60),(0,70),285,1.1,.85,.42),(36,30,72,60),(180,260),130,.9,.9,.15));O["p_keeper"]=breathe(dye(C.pack("Wizard"),(36,30,72,60),(200,280),212,.45,1.5,.2))
    t=head(dye(C.pack("Knight"),(36,46,72,60),(-30,20),8,.9,.85,.3),C.cast("Veteran"),47);o=Image.new("RGBA",(600,100));[o.paste(t if f not in(2,3,4) else shift1(t),(f*100,0)) for f in range(6)];O["trainer_idle"]=o;O["p_trainer"]=breathe(t)
    return O
def shift1(im,y=52): o=im.copy();t=im.crop((0,0,100,y));o.paste((0,0,0,0),(0,0,100,y));o.alpha_composite(t,(0,1));return o
def sheets(O):
    """the player's spirits, standing and walking, for the 640x360 rooms"""
    R={}
    for s in("sw","soldier","archer","templar","wizard","lancer"):
        for a in("idle","walk","jump","dash"):
            im=O[f"{s}_{a}"].convert("RGBA");n=im.width//100;o=Image.new("RGBA",(FW*n,FH+4))
            for i in range(n):
                if s=="lancer" and a=="dash":
                    # Keep the lance upright in the narrower, non-combat hall.
                    im=O["lancer_walk"]
                    j=(4,7,0,1,2,3)[i]
                else:
                    j=i
                frame=im.crop((j*100+30,24,j*100+70,62))
                if s=="lancer":
                    # Keep the entire point within the shorter hall frame.
                    frame.paste(im.crop((j*100+56,18,j*100+59,27)),(26,0))
                o.paste(hires.refine(frame),(i*FW,0))
            R[f"h_{s}_{a}"]=o
    return R
