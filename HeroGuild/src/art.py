"""Everything drawn for the opening, written as PNGs into the folder given on the command line."""
import sys,os,random,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
SRC=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(SRC));OUT=sys.argv[1];sys.path.insert(0,SRC)
import cast,sets
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))+(255,)
def new_(w,h): im=Image.new("RGBA",(w,h));return im,ImageDraw.Draw(im)
def box(d,x,y,w,h,c): d.rectangle((x,y,x+w-1,y+h-1),fill=hx(c))
def demon(name):
    im=Image.open(f"{ROOT}/BaseAsset/Characters(100x100 split)/Necromancer/Necromancer/Necromancer_{name}.png").convert("RGBA")
    import colorsys
    px=im.load();o=im.copy();q=o.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if not a or r+g+b<20: continue
            h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
            if g>r and g>b and s>.2: h2,s2,v2=.0,.88,min(1,v*2.1)                    # green face and magic -> burning red
            elif .55<h<.8 and s>.15: h2,s2,v2=.95,min(1,s*1.75+.2),min(1,v*1.18)       # cloak -> dark crimson
            else: continue
            q[x,y]=tuple(round(c*255) for c in colorsys.hsv_to_rgb(h2,s2,v2))+(a,)
    return o
def fiend():
    """the demon king as a colossus, 130x126: horned helm, spiked plate, ragged cloak, embers in the seams"""
    im,d=new_(130,126);cloak=[(65,24),(48,34),(30,40),(16,62),(6,96),(2,125),(14,116),(22,125),(34,114),(44,125),(56,116),(65,125),(75,116),(86,125),(97,114),(108,125),(116,116),(128,125),(124,96),(114,62),(100,40),(82,34)]
    d.polygon(cloak,fill=hx('1a0a20'))
    for k in range(7,125,7):                                                          # folds fan out from the shoulders
        x0=65+(k-65)*.42;d.line((x0,46,k,122),fill=hx('0c0412'));d.line((x0+1,50,k+1,120),fill=hx('34142e'))
    f=lambda s,x,y:(65+s*x,y)
    for s in(-1,1):
        L=s<0;P=lambda pts,c:d.polygon([f(s,*p) for p in pts],fill=hx(c))
        P([(8,28),(20,21),(28,9),(27,0),(35,10),(32,22),(22,32),(9,35)],'2c1830');P([(10,29),(21,22),(29,10),(28,3),(31,10),(27,21),(20,28)],'6a4458' if L else '4a2c44')
        for k in range(5): a=12+k*4;d.line((*f(s,a,30-k*3),*f(s,a+3,33-k*4)),fill=hx('180a1c'))
        P([(12,44),(30,36),(46,46),(44,58),(26,60),(12,54)],'2c1a34');P([(14,44),(30,38),(43,46),(30,47)],'6a3c58' if L else '4c2a46')
        for a,b in((24,38),(34,38),(42,44)): P([(a-3,b+3),(a+5,b-13),(a+4,b+5)],'3c2440');P([(a-1,b),(a+5,b-13),(a+1,b+2)],'8a5668' if L else '5a3850')
        P([(32,58),(44,60),(50,82),(44,92),(38,80)],'241430');P([(34,60),(40,60),(46,80),(43,84)],'50304c')
        P([(42,88),(52,86),(58,96),(56,104),(53,97),(51,106),(48,98),(45,104),(43,96)],'3c2440')
    d.polygon([(49,52),(81,52),(78,84),(65,92),(52,84)],fill=hx('24142e'));d.polygon([(51,54),(64,54),(64,72),(54,70)],fill=hx('50304c'));d.polygon([(66,54),(79,54),(76,70),(66,72)],fill=hx('3a2240'))
    d.polygon([(52,80),(78,80),(84,122),(65,112),(46,122)],fill=hx('200e28'));box(d,50,80,30,4,'6a4458');box(d,62,79,6,6,'c93a34');box(d,63,80,2,2,'ffb080')
    for a in((57,56,60,66),(60,66,56,74),(72,58,69,67),(69,67,74,75),(65,86,63,100),(63,100,67,110)): d.line(a,fill=hx('e8482c'));d.point(a[:2],fill=hx('ffc070'))
    d.polygon([(65,16),(78,24),(79,40),(72,50),(65,54),(58,50),(51,40),(52,24)],fill=hx('2c1830'));d.polygon([(64,17),(54,25),(53,38),(59,34),(64,38)],fill=hx('6a4458'));d.polygon([(66,17),(76,25),(77,38),(71,34),(66,38)],fill=hx('4a2c44'))
    d.polygon([(54,34),(63,38),(62,41),(55,39)],fill=hx('08020c'));d.polygon([(76,34),(67,38),(68,41),(75,39)],fill=hx('08020c'));[d.line((k,43,k,49),fill=hx('0c0412')) for k in range(60,72,3)]
    for k,h in((54,6),(59,8),(65,11),(71,8),(76,6)): d.polygon([(k-2,24),(k,24-h),(k+2,24)],fill=hx('b8763c'));d.point((k,24-h),fill=hx('ffe0a0'))
    box(d,52,23,27,2,'8a5230')
    a=np.array(im);o=a.copy();al=a[...,3]>0;pad=np.pad(al,1);edge=al&~(pad[:-2,1:-1]&pad[1:-1,:-2]&pad[1:-1,2:]);o[edge]=hx('b0405a');o[112:][al[112:]]=(o[112:][al[112:]]*[.7,.7,.7,1]).astype(np.uint8);return Image.fromarray(o)
def title():
    f=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",47,index=2);m=Image.new("L",(228,74));d=ImageDraw.Draw(m);d.fontmode="1"
    for i,ch in enumerate("勇者协会"): d.text((8+i*54,2),ch,fill=255,font=f)
    p=m.load();im=Image.new("RGBA",m.size);q=im.load();W,H=m.size
    on=lambda x,y:0<=x<W and 0<=y<H and p[x,y]>0
    for y in range(H):
        for x in range(W):
            if on(x,y):
                t=(y-12)/49;c_='fff6cc' if t<.22 else 'ffdf82' if t<.48 else 'f0b244' if t<.52 else 'e89a34' if t<.78 else 'c46a28'
                if not on(x,y-1) or not on(x-1,y): c_='ffffff' if t<.5 else 'ffd070'
                elif not on(x,y+1): c_='8c3f1c'
                q[x,y]=hx(c_)
            else:
                r=min((max(abs(a),abs(b)) for a in range(-3,4) for b in range(-4,3) if on(x+a,y+b)),default=9)
                if r<=2: q[x,y]=hx('2a0f18')
                elif r<=3: q[x,y]=hx('7a2430')
    return im
def badge():
    im,d=new_(52,60);S_=[(26,1),(48,8),(48,32),(40,46),(26,57),(12,46),(4,32),(4,8)];d.polygon(S_,fill=hx('2a1410'))
    k=lambda s:[(26+(x-26)*s,29+(y-29)*s) for x,y in S_]
    d.polygon(k(.93),fill=hx('e0a468'));d.polygon(k(.84),fill=hx('8a4e2c'));d.polygon(k(.79),fill=hx('b8703f'));d.polygon([(26,7),(9,13),(9,30),(26,30)],fill=hx('c98350'))
    for x,y,w,h in((18,16,18,5),(18,16,6,28),(18,28,14,5)): box(d,x+1,y+1,w,h,'5a2c18')
    for x,y,w,h in((18,16,18,5),(18,16,6,28),(18,28,14,5)): box(d,x,y,w,h,'ffe6b8')
    for x,y in((9,11),(42,11),(25,51)): box(d,x,y,2,2,'ffe6b8')
    return im
def stone():
    """a spirit stone: fits in a palm"""
    im,d=new_(7,9);d.polygon([(3,0),(6,3),(5,7),(3,8),(1,7),(0,3)],fill=hx('10203c'));d.polygon([(3,1),(5,3),(4,6),(3,7),(2,6),(1,3)],fill=hx('54a5f4'));d.line((3,1,3,4),fill=hx('e8f8ff'));d.line((2,2,2,3),fill=hx('add8ef'));d.point((4,5),fill=hx('2f6fc0'));return im
def seal():
    """the sealing crystal, 17x24: a little taller than a person"""
    im,d=new_(17,24);d.polygon([(8,0),(16,7),(14,18),(8,23),(2,18),(0,7)],fill=hx('10203c'));d.polygon([(8,1),(15,7),(13,17),(8,22),(3,17),(1,7)],fill=hx('5b8fd8'));d.polygon([(8,1),(1,7),(8,10)],fill=hx('e2f2ff'));d.polygon([(8,10),(15,7),(13,17),(8,22)],fill=hx('355fa8'));d.polygon([(8,10),(1,7),(3,17),(8,22)],fill=hx('86b8f0'));d.line((8,1,8,22),fill=hx('c8e4fa'));d.line((4,8,5,13),fill=hx('ffffff'));return im
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True);[os.remove(OUT+"/"+f) for f in os.listdir(OUT) if f.endswith(".png")];g=sets.people(ROOT,None)
    I=dict(s1=sets.battlefield(),fiend=fiend(),s2=sets.church(g,'lit'),s2r=sets.church(g,'red'),s4=sets.town(g),s5=sets.guild(g),s6=sets.gate(g),counter=sets.key(sets.counter()),lamp=sets.key(sets.chandelier()),table=sets.key(sets.table(1)),title=title(),badge=badge(),stone=stone(),seal=seal())
    for n,day in(("n",False),("d",True)): I.update({k+n:v for k,v in sets.travel(day).items()})
    for k in("church","town","gate"): I["f_"+k]=sets.front(k)
    def strip(fr): s=Image.new("RGBA",(100*len(fr),100));[s.paste(f,(i*100,0)) for i,f in enumerate(fr)];return s
    I["saint"]=strip(cast.saint_strip(ROOT));I["recep"]=strip(cast.recep_strip(ROOT))
    def grounded(im):                                                                 # the pack's soft foot shadow under every frame
        o=Image.new("RGBA",im.size);d=ImageDraw.Draw(o)
        for X in range(0,im.width,100):
            for y,w in((55,4),(56,6),(57,7),(58,6),(59,4)): d.line((X+50-w,y,X+50+w,y),fill=(83,69,69,255))
        o.alpha_composite(im);return o
    for w in("elf","witch","veteran"): I[w+"_idle"]=grounded(strip(cast.living(ROOT,w)))
    SW=ROOT+"/BaseAsset/Characters(100x100 split)/Swordsman/Swordsman/Swordsman_"
    for a in("Idle","Walk"): I["old_"+a.lower()]=grounded(cast.gild(Image.open(SW+a+".png").convert("RGBA")))
    U=ROOT+"/NewAnimations/Swordsman/";rd=lambda p:Image.open(U+p).convert("RGBA");u=rd("Magic(projectile)/Swordsman_Ultimate_Effect_Back.png");u.alpha_composite(cast.gild(rd("Swordsman/Swordsman_Ultimate.png"),512,144));u.alpha_composite(rd("Magic(projectile)/Swordsman_Ultimate_Effect_Front.png"));I["ult"]=u
    # reusable sheets for the game itself
    for n,k in(("Saint","saint"),("Receptionist","recep"),("Elf Ranger","elf_idle"),("Witch","witch_idle"),("Veteran","veteran_idle"),("Hero of Old","old_idle"),("Hero of Old Walk","old_walk")):
        os.makedirs(ROOT+"/NewAnimations/GuildCast",exist_ok=True);I[k].save(f"{ROOT}/NewAnimations/GuildCast/{n}.png")
    for w,n in(("elf","Elf Ranger"),("witch","Witch")): grounded(strip(cast.living(ROOT,w,"Walk"))).save(f"{ROOT}/NewAnimations/GuildCast/{n} Walk.png")
    for n in("Idle","Attack01"): I["demon_"+n]=demon(n)
    for k,v in I.items(): v.save(f"{OUT}/{k}.png")
