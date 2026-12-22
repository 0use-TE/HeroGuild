"""Turns Noto Sans CJK into a true pixel font: each glyph is rasterised at a few pixels, snapped to black or white, and written out as squares in a small TTF."""
import struct
from PIL import Image,ImageDraw,ImageFont
U=100
def make(chars,size,path="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",cut=118,name="HG"):
    F=ImageFont.truetype(path,size,index=2);asc=size+1;chars=sorted(set(chars)|{' '},key=ord);G=[(b'',U*size//2,0,(0,0,0,0),0,0)]
    for ch in chars:
        adv=max(1,round(F.getlength(ch)));im=Image.new("L",(size*2,size*2));ImageDraw.Draw(im).text((2,asc),ch,font=F,fill=255,anchor="ls");p=im.load();R=[];open_={}
        for y in range(size*2+1):
            runs=set()
            if y<size*2:
                x=0
                while x<size*2:
                    if p[x,y]>cut:
                        a=x
                        while x<size*2 and p[x,y]>cut: x+=1
                        runs.add((a,x))
                    else: x+=1
            for k in [k for k in open_ if k not in runs]: R.append((k[0]-2,asc-y,k[1]-2,asc-open_.pop(k)))
            for k in runs: open_.setdefault(k,y)
        if not R: G.append((b'',adv*U,0,(0,0,0,0),0,0));continue
        pts=[];ends=[]
        for a,b,c,d in R: pts+=[(a,b),(a,d),(c,d),(c,b)];ends.append(len(pts)-1)
        xs=[x*U for x,_ in pts];ys=[y*U for _,y in pts];bb=(min(xs),min(ys),max(xs),max(ys))
        dl=lambda v:b''.join(struct.pack(">h",b-a) for a,b in zip([0]+v[:-1],v))
        d=struct.pack(">hhhhh",len(R),*bb)+b''.join(struct.pack(">H",e) for e in ends)+struct.pack(">H",0)+b'\x01'*len(pts)+dl(xs)+dl(ys)
        G.append((d+b'\0'*(-len(d)%4),adv*U,bb[0],bb,len(pts),len(R)))
    loca=[0];glyf=b''
    for q in G: glyf+=q[0];loca.append(len(glyf))
    n=len(G);X=[q[3] for q in G if q[0]];box=(min(b[0] for b in X),min(b[1] for b in X),max(b[2] for b in X),max(b[3] for b in X));up=round(size*1.0)*U;dn=round(size*.25)*U
    seg=[];
    for i,ch in enumerate(chars):
        c=ord(ch)
        if seg and seg[-1][1]==c-1: seg[-1][1]=c
        else: seg.append([c,c,i+1])
    seg.append([0xffff,0xffff,0]);k=len(seg);import math;e=int(math.log2(k));sr=2*2**e
    sub=struct.pack(">HHHH",k*2,sr,e,k*2-sr)+b''.join(struct.pack(">H",s[1]) for s in seg)+b'\0\0'+b''.join(struct.pack(">H",s[0]) for s in seg)+b''.join(struct.pack(">H",(s[2]-s[0])&0xffff if s[0]<0xffff else 1) for s in seg)+b'\0\0'*k
    sub=struct.pack(">HHH",4,len(sub)+6,0)+sub;cmap=struct.pack(">HHHHLHHL",0,2,0,3,20,3,1,20)+sub
    nm=[(1,name),(2,"Regular"),(3,name),(4,name),(5,"Version 1.0"),(6,name)];st=b'';rec=b''
    for i,s in nm: b=s.encode("utf-16-be");rec+=struct.pack(">HHHHHH",3,1,0x409,i,len(b),len(st));st+=b
    T={b'OS/2':struct.pack(">HhHHHhhhhhhhhhhh",4,U*size//2,400,5,0,600,600,0,100,600,600,0,400,60,300,0)+b'\0'*10+b'\0'*16+b'NONE'+struct.pack(">HHHhhhHHLLhhHHH",0x40,ord(chars[0]),min(0xffff,ord(chars[-1])),up,-dn,0,up,dn,1,0,size*50,size*75,0,32,1),
     b'cmap':cmap,b'glyf':glyf,b'head':struct.pack(">LLLLHHQQhhhhHHhhh",0x10000,0x10000,0,0x5F0F3CF5,3,U*size,3600000000,3600000000,*box,0,size,2,1,0),
     b'hhea':struct.pack(">LhhhHhhhhhhhhhhhH",0x10000,up,-dn,0,max(q[1] for q in G),0,0,box[2],1,0,0,0,0,0,0,0,n),b'hmtx':b''.join(struct.pack(">Hh",q[1],q[2]) for q in G),b'loca':b''.join(struct.pack(">L",v) for v in loca),
     b'maxp':struct.pack(">LHHHHHHHHHHHHHH",0x10000,n,max(q[4] for q in G),max(q[5] for q in G),0,0,2,0,0,0,0,0,0,0,0),b'name':struct.pack(">HHH",0,len(nm),6+12*len(nm))+rec+st,b'post':struct.pack(">LLhhLLLLL",0x30000,0,-100,50,0,0,0,0,0)}
    ck=lambda b:sum(struct.unpack(">%dL"%(len(b)//4),b))&0xffffffff;pad=lambda b:b+b'\0'*(-len(b)%4)
    m=len(T);e=int(math.log2(m));h=struct.pack(">LHHHH",0x10000,m,16*2**e,e,m*16-16*2**e);off=12+16*m;body=b''
    for t in sorted(T): d=T[t];h+=t+struct.pack(">LLL",ck(pad(d)),off+len(body),len(d));body+=pad(d)
    f=bytearray(h+body);adj=(0xB1B0AFBA-ck(pad(bytes(f))))&0xffffffff;i=0
    for j,t in enumerate(sorted(T)):
        if t==b'head': i=struct.unpack(">L",f[12+16*j+8:12+16*j+12])[0]
    f[i+8:i+12]=struct.pack(">L",adj);return bytes(f)
