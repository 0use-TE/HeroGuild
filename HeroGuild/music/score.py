"""The music. One motif runs through all of it (D  A Bb A  F D): the title sings it, the town hums it, the boss turns it into a threat.
Every piece is original and in or around D, so the short calls in sfx.py fit on top of any of them."""
from synth import *
Q=lambda m,v=.9: None
def pad(M,t,b,ch,v=.35,g=1.,kinds=('violin','viola','cello'),rev=.45,**k):
    """chords as 'low+..+high:beats', dealt out from the bottom"""
    for w in ch.split():
        c,d=w.split(':');d=float(d)*b
        if c!='z':
            n=c.split('+')
            for i,q in enumerate(n): kd=kinds[-1] if i<len(n)/3 else kinds[len(kinds)//2] if i<2*len(n)/3 else kinds[0];M.add(section(kd,midi(q),d+.12,v,M.rng,**k),t,g,rev)
        t+=d
def harp(M,t,b,notes,v=.5,g=1.,rev=.5,seat=-.35,soft=.5,dur=3.2):
    for w in notes.split():
        n,_,d=w.partition(':')
        if n!='z':
            for q in n.split('+'): M.add(pluck(midi(q),dur,v*M.rng.uniform(.85,1.1),M.rng,seat,soft),t+M.rng.uniform(-.006,.008),g,rev)
        t+=float(d or 1)*b
big=lambda M,f=46,s=.45,d=2.6,seat=0.: lambda v: drum(f*M.rng.uniform(.98,1.02),d,v,M.rng,1.15,s,seat)
tom=lambda M,f=84,s=.6,seat=.2: lambda v: drum(f*M.rng.uniform(.98,1.02),1.2,v,M.rng,.62,s,seat)
def title(ir):
    b=60/84;M=Mix(96*b,11)
    M.add(drone(26,48*b+2,.55,M.rng),-.0,1,.2);M.add(drone(38,48*b+2,.3,M.rng),0,1,.3)
    pad(M,0,b,'D3+A3+D4+F4:6 D3+Bb3+D4+F4:6 D3+G3+Bb3+D4:6 C#3+A3+C#4+E4:6',.26,.9)
    pad(M,24*b,b,'D3+A3+D4+F4:6 C3+A3+C4+F4:6 Bb2+G3+Bb3+D4:6 A2+A3+C#4+E4:6',.36,.95)
    M.line('bass',0,b,'D2:6 D2:6 D2:6 C#2:6 D2:6 C2:6 Bb1:6 A1:6',.5,1.1,.25)
    T1='D4:3 A4:2 Bb4 A4:2 F4 D4:3 G4:3 Bb4:2 A4 E4:5 z';T2='D4:2 F4 A4:3 C5:3 A4:2 G4 Bb4:2 A4 G4:3 A4:6'
    M.line('solo',0,b,T1.replace('4','3').replace('Bb3','Bb3'),.72,2.5,.55,port=1)
    M.line('horn',24*b,b,T2,.55,1.05,.6);M.line('ooh',24*b,b,'A4:6 A4:6 G4:6 E4:6',.55,.8,.7);M.line('ooh',24*b,b,'F4:6 F4:6 D4:6 C#4:6',.5,.7,.7)
    harp(M,0,b,'D3 A3 D4 F4 D4 A3 D3 Bb3 D4 F4 D4 Bb3 D3 G3 Bb3 D4 Bb3 G3 C#3 A3 C#4 E4 C#4 A3 '+'D3 A3 D4 F4 D4 A3 C3 A3 C4 F4 C4 A3 Bb2 G3 Bb3 D4 Bb3 G3 A2 E3 A3 C#4 E4 A4',.36,1.15,.6)
    M.hits(0,b,'X-----------o-----------X-----------o-----x---',big(M),1.,.5)
    M.add(metal(4,.42,3*b,M.rng),45*b,1,.6);M.add(metal(5,.34,0,M.rng),0,1,.7)
    for t in(0,24): M.add(bell(50,8,.42,M.rng,-.2),t*b,1,.7)
    # 48-96: the menu opens here. Horns and trombones carry the tune, strings gallop under it, and it ends in D major, not minor
    a=48*b;up=lambda s,k:' '.join('+'.join(q[:-1]+str(int(q[-1])+k) if q!='z' else q for q in w.partition(':')[0].split('+'))+''.join(w.partition(':')[1:]) for w in s.split())
    H='D4 A4:2 Bb4 A4:2 F4 D4 F4 Bb4:3 A4:2 C5:2 Bb4 A4 G4:3 E4 G4:2 Bb4:2 A4 G4 A4 Bb4 D5:3 C5 Bb4:2 C5:2 D5 E5:3 D5:5.5 z:.5'
    CH='D3+A3+D4+F4:6 Bb2+F3+Bb3+D4:6 F3+C4+F4+A4:6 C3+G3+C4+E4:6 G2+D3+Bb3+D4:6 Bb2+F3+D4+F4:6 C3+G3+E4+G4:6 D3+A3+D4+F#4:6'
    M.line('horn',a,b,H,.95,2.1,.42);M.line('bone',a,b,H,.8,1.0,.4);M.line('violin',a,b,up(H,1),.95,1.7,.4,bright=1);M.line('aah',a,b,H,.9,1.25,.55);M.line('aah',a+24*b,b,up(' '.join(H.split()[17:]),0),.8,.6,.6)
    pad(M,a,b,CH,.7,.8,kinds=('violin','viola','cello'));M.line('aahm',a,b,'D3+A3:6 Bb2+F3:6 F3+C4:6 C3+G3:6 G2+D3:6 Bb2+F3:6 C3+G3:6 D3+A3:6',.85,.9,.55);M.line('bone',a,b,'D2+A2:3! A2:3! Bb2+F3:3! F2:3! F2+C3:3! C3:3! C2+G2:3! G2:3! G2+D3:3! D3:3! Bb2+F3:3! F2:3! C2+G2:3! C3+G3:3! D2+A2+D3:5.5 z:.5',.9,1.1,.4)
    for i,(r,q) in enumerate(((38,3),(34,4),(41,4),(36,4),(31,3),(34,4),(36,4),(38,4))):
        for k in range(24):
            n=r+12+(0,0,7,0,q,0,7,12)[k%8]+(12 if i>5 and k>11 else 0);v=1. if k%4==0 else .7;M.add(section('cello',n,b*.17,v,M.rng,.018,.07,bright=1),a+(i*6+k*.25)*b,1.7,.25);k%2==0 and M.add(section('viola',n+12,b*.3,v*.8,M.rng,.02,.08,bright=1),a+(i*6+k*.25)*b,1.1,.28)
        M.add(section('bass',r,6*b,.8,M.rng),a+i*6*b,1.2,.25)
    M.hits(a,b/2,('X--x--X--x-x'+'X--x--X-x-xx')*3+'X-xX-xX-xXxx'+'X-----------',big(M,50,.75,2.),1.05,.4);M.hits(a,b/4,('X--ox-x-X--ox-xxX-o-x-oo')*7,tom(M,92),.5,.32)
    for t,g in((0,.75),(24,.6),(42,.75)): M.add(metal(4.5,g,0,M.rng),a+t*b,1.,.5)
    for t,d in((21,3),(39,3)): M.add(metal(3.5,.6,d*b,M.rng),a+t*b,.9,.5)
    for t,n in((0,50),(12,53),(24,50),(36,48),(42,50)): M.add(bell(n,6,.5,M.rng,.15),a+t*b,.9,.6)
    x=M.render(ir,air=.9,sub=.35);n=x.shape[1];q=np.interp(np.arange(n)/SR/b,[0,2,22,26,44,48,94,96],[1,1.7,1.7,1.5,1.5,1,1,1]);return level(x*q.astype(np.float32),-16)   # the quiet two thirds are lifted: a menu is no place to strain your ears
def town(ir):
    b=60/70;M=Mix(64*b,12);C='D3+A3+F4 G3+B3+D4 A3+C4+E4 D3+A3+D4 F3+A3+C4 C3+G3+E4 G3+B3+D4 D3+A3+F4 Bb2+F3+D4 F3+A3+C4 G3+Bb3+D4 D3+A3+D4 Bb2+F3+D4 C3+G3+E4 D3+A3+F4 D3+A3+E4'.split()
    ar=dict(D='D3 A3 D4 F4 A4 F4 D4 A3',G='G2 D3 G3 B3 D4 B3 G3 D3',A='A2 E3 A3 C4 E4 C4 A3 E3',F='F2 C3 F3 A3 C4 A3 F3 C3',C='C3 G3 C4 E4 G4 E4 C4 G3',B='Bb2 F3 Bb3 D4 F4 D4 Bb3 F3',g='G2 D3 G3 Bb3 D4 Bb3 G3 D3')
    for i,k in enumerate('DGADFCGDBFgDBCDD'): harp(M,i*4*b,b/2,ar[k],.46,1.5,.4,soft=.75)
    pad(M,0,b,' '.join(c+':4' for c in C),.24,.62,rev=.5)
    for i,n in enumerate('D2 G1 A1 D2 F1 C2 G1 D2 Bb1 F1 G1 D2 Bb1 C2 D2 D2'.split()): M.add(section('bass',midi(n),4*b,.3,M.rng),i*4*b,.8,.25)
    A='A4:1.5 B4:.5 A4 F4 G4:3 D4 E4:1.5 F4:.5 E4 C4 D4:3.5 z:.5 F4 A4 C5:2 G4:1.5 A4:.5 G4 E4 B4 A4 G4:2 A4:3.5 z:.5';B='D5:2 C5 Bb4 A4:1.5 Bb4:.5 C5:2 Bb4 A4 G4 F4 D4:3 z F4 G4 A4 Bb4 G4:2 C5 Bb4 A4:4 z:4'
    dn=lambda s:s.replace('4','3').replace('5','4') if 0 else ' '.join((lambda n,d:n[:-1]+str(int(n[-1])-1)+d if n!='z' else n+d)(w.partition(':')[0],''.join(w.partition(':')[1:])) for w in s.split())
    M.line('solo',0,b,dn(A),.6,2.6,.5,port=1);M.line('fiddle',32*b,b,B,.55,2.2,.55,port=1);M.line('ooh',32*b,b,'F4+D4:4 F4+C4:4 G4+D4:4 F4+D4:4 F4+D4:4 G4+E4:4 F4+D4:4 E4+D4:4',.36,.5,.7)
    M.add(bell(62,7,.16,M.rng,.4),0,1,.9);M.add(bell(57,7,.12,M.rng,.4),32*b,1,.9)
    return level(M.render(ir),-21)
def tavern(ir):
    """what the bard in the guild hall plays: a round dance in D for two lutes, a recorder and a hand on the table. No bowed strings, no voices, hardly any hall"""
    b=60/126;M=Mix(96*b,21);LA='A4 D5 F#5 E5:.5 D5:.5 A4:2 B4 D5 G5 F#5:.5 E5:.5 C#5:2 D5 F#5 A5 F#5:.5 E5:.5 D5 B4 C#5 E5 A4 D5:3';LB='B4:1.5 C#5:.5 D5 A4 F#4:2 B4 D5 G5 E5:3 F#5:1.5 E5:.5 D5 B4 D5 B4 A4 B4 C#5 D5:3'
    CH=dict(D='D3 A3+D4+F#4',G='G2 B3+D4+G4',A='A2 A3+C#4+E4',B='B2 B3+D4+F#4');FA='DDGADBAD';FB='GDGABGAD'
    def play(notes,t,make,g,rev,swing=1.):
        i=0.
        for w in notes.split():
            n,_,d=w.partition(':');d=float(d or 1);v=swing*(1. if i%3==0 else .84)*M.rng.uniform(.93,1.05);M.add(make(midi(n),d*b,v),t+i*b+M.rng.uniform(-.006,.008),g,rev);i+=d
    lead=lambda m,d,v:lute(m,max(1.,d+.7),v*.8,M.rng,.12);pipe=lambda m,d,v:recorder(m,d*.94,v*.7,M.rng,-.3)
    for s,(tune,ch,who) in enumerate(((LA,FA,'l'),(LA,FA,'lr'),(LB,FB,'rl'),(LA,FA,'lr'))):
        t=s*24*b
        if who[0]=='l': play(tune,t,lead,1.,.10)
        else: play(tune,t,pipe,.62,.16);play(tune,t,lambda m,d,v:lute(m-12,max(1.,d+.6),v*.55,M.rng,.12),.8,.10)
        if who=='lr': play(tune,t,pipe,.30,.16)
        for i,c in enumerate(ch):
            lo,hi=CH[c].split();T=t+i*3*b;M.add(lute(midi(lo),1.5,.72,M.rng,-.18),T+M.rng.uniform(-.004,.006),.9,.08)
            for q in(1,2):
                for j,n in enumerate(hi.split('+')): M.add(lute(midi(n),.75,.34 if q==1 else .29,M.rng,-.18),T+q*b+j*.011+M.rng.uniform(-.004,.004),.8,.08)
            if s: M.add(drum(73.4,.35,.30,M.rng,.4,.25,.05),T,.55,.06)
            if s in(1,3): M.add(drum(146.8,.2,.16,M.rng,.3,.7,.1),T+2*b,.5,.06)
    return level(M.render(ir,sub=0.),-22,-2)
def field(ir,fight):
    b=60/88;M=Mix(64*b,13+fight);ch=[('D',2),('Bb',2),('G',2),('A',2),('D',2),('Eb',2),('G',2),('A',2)]
    if not fight:
        M.add(drone(38,64*b+3,.4,M.rng),0,1,.3)
        pad(M,0,b,'D3+A3+D4+F4:8 Bb2+F3+Bb3+D4:8 G2+D3+G3+Bb3:8 A2+E3+A3+C#4:8 D3+A3+D4+F4:8 Eb3+Bb3+Eb4+G4:8 G2+D3+Bb3+D4:8 A2+E3+A3+E4:8',.3,.8)
        for i,(r,f) in enumerate((('D2','A2'),('Bb1','F2'),('G1','D2'),('A1','E2'),('D2','A2'),('Eb2','Bb2'),('G1','D2'),('A1','E2'))): M.line('bass',i*8*b,b,f'{r}:3 {f} {r}:3 {f}',.42,.95,.25)
        M.line('solo',0,b,'D3:2 A3:3 Bb3 A3 F3 D3:5 z:3 G3:2 Bb3:3 A3 G3 F3 E3:5 z:3',.62,2.2,.55,port=1);M.line('horn',32*b,b,'A3:3 D4 F4:3 E4 Eb4:4 Bb3:3 z D4:3 Bb3 G3:3 A3 C#4:4 A3:4',.55,1.5,.65)
        harp(M,0,b,' '.join(f'{a} z {c} {d} z {c} {a} z' for a,c,d in(('D3','A3','F4'),('Bb2','F3','D4'),('G2','D3','Bb3'),('A2','E3','C#4'),('D3','A3','F4'),('Eb3','Bb3','G4'),('G2','D3','Bb3'),('A2','E3','C#4'))),.4,1.2,.5)
        M.hits(0,b,'x---o-o-'*8,big(M,50,.3),.55,.45)
    else:
        fig=dict(D='D3 D3 A3 D3 Bb3 D3 A3 F3',Bb='Bb2 Bb2 F3 Bb2 D3 Bb2 F3 D3',G='G2 G2 D3 G2 Bb2 G2 D3 Bb2',A='A2 A2 E3 A2 F3 A2 E3 C#3',Eb='Eb3 Eb3 Bb3 Eb3 G3 Eb3 Bb3 G3')
        for i,(k,_) in enumerate(ch):
            for r in range(2):
                for j,n in enumerate(fig[k].split()): M.add(section('cello',midi(n),b*.30,.95 if j in(0,3,6) else .68,M.rng,.022,.10,bright=1),(i*8+r*4+j*.5)*b,2.1,.28);j%2==0 and M.add(section('viola',midi(n)+12,b*.26,.6,M.rng,.024,.1,bright=1),(i*8+r*4+j*.5)*b,1.6,.3)
        M.hits(0,b/2,('X--x--x-X--x-xxx'+'X--x--x-x-X-x-x-')*4,big(M,52,.7,1.8),.85,.32);M.hits(0,b/2,('--o--o-o--o--oxo'+'-o-o-x-o-o-ox-xx')*4,tom(M),.45,.3)
        M.line('bone',0,b,'D3:3 z:4 A2 Bb2:3 z:5 G2:3 z:4 D3 A2:3 E3:4 z D3+A3:3! z:5 Eb3+Bb3:3! z:5 G2+D3:3! z:5 A2+E3:3! A2+E3:4! z',.85,1.7,.45);M.line('aahm',32*b,b,'D3+A3:6 z:2 Eb3+Bb3:6 z:2 D3+G3:6 z:2 E3+A3:7 z',.65,.75,.6)
        M.add(metal(3.5,.4,2*b,M.rng),30*b,1,.5);M.add(metal(3.5,.4,2*b,M.rng),62*b,1,.5)
    return M.render(ir,air=1.5 if fight else .8,sub=.55 if fight else .35)
def boss(ir,rage):
    b=60/126;M=Mix(128*b,15+rage);R='D D Eb D Bb G Eb A D F Eb D G Bb C# A'.split();lo=dict(D=38,Eb=39,Bb=34,G=31,A=33,F=41);lo['C#']=37;q3=dict(D=(0,3,7),Eb=(0,4,7),Bb=(0,4,7),G=(0,3,7),A=(0,4,7),F=(0,4,7));q3['C#']=(0,3,6)
    if not rage:
        for i,k in enumerate(R):
            r=lo[k]+12
            for a in range(2):
                for j,s in enumerate((0,0,1,0,3,0,1,-2) if k!='C#' else (0,0,3,0,6,0,3,0)): M.add(section('cello',r+s,b*.30,1. if j in(0,3,6) else .72,M.rng,.020,.09,bright=1),(i*8+a*4+j*.5)*b,2.1,.26);j in(0,3,6) and M.add(section('bass',r-12+(0 if j!=6 else s),b*.42,.95,M.rng,.03,.1),(i*8+a*4+j*.5)*b,1.5,.2)
            pad(M,i*8*b,b,'+'.join(['z'])+':8',.1)
            for s in q3[k]: M.add(section('violin',r+24+s,8*b,.42,M.rng,swell=.35),i*8*b,.55,.45)
        M.hits(0,b/2,('X--X--X-x--X--xx'+'X--X--X-X-xxX-xx')*8,big(M,48,.75,1.8),.9,.3);M.hits(0,b/2,'--xo-x-o-xo-x-ox'*16,tom(M,92),.4,.28)
        M.line('bone',0,b,'D3:3 A3:3 Bb3:2 A3:4 F3:2 D3:2 Eb3:3 G3:3 Bb3:2 A3:7 z D4:3 Bb3:3 F3:2 G3:4 Bb3:4 G3:3 Eb3:3 Bb2:2 A2:4 C#3:4',.92,1.9,.42)
        M.line('bone',64*b,b,'D3+A3:6 z:2 F3+C4:6 z:2 Eb3+Bb3:6 z:2 D3+A3:4 A3:2 Bb3:2 G3+D4:6 z:2 Bb3+F4:6 z:2 C#3+G3:6! z:2 A2+E3+C#4:7! z',.92,1.6,.45)
        ch=lambda r:' '.join(f'{n}:1! z:.5 {n}:1! z:.5 {n}:1 {m}:3 z' for n,m in r);M.line('aahm',0,b,ch((('D3+A3','F3+A3'),('D3+A3','C3+A3'),('Eb3+Bb3','G3+Bb3'),('D3+A3','F3+A3'),('Bb2+F3','D3+F3'),('G2+D3','Bb2+D3'),('Eb3+Bb3','G3+Bb3'),('A2+E3','C#3+E3'))),.88,1.5,.5,legato=.02)
        for t in(0,64): M.add(metal(5,.6,0,M.rng),t*b,1,.6)
        M.add(metal(4,.5,4*b,M.rng),60*b,1,.5);M.add(metal(4,.5,4*b,M.rng),124*b,1,.5)
    else:
        M.line('aah',0,b,'D5:3 A5:3 Bb5:2 A5:4 F5:2 D5:2 Eb5:3 G5:3 Bb5:2 A5:7 z F5:6 D5:2 D5:4 G5:4 G5:3 Bb5:3 G5:2 E5:4 C#5:4 D5:4 F5:4 A5:4 C6:4 Bb5:4 G5:4 A5:8 G5:4 Bb5:4 F5:8 E5:4 G5:4 A5:4 C#5:4',.9,.95,.6)
        M.line('aah',0,b,'A4:8 A4:8 Bb4:8 A4:8 Bb4:8 Bb4:8 Bb4:8 A4:8 A4:8 A4:8 G4:8 F4:8 D5:8 D5:8 C#5:8 A4:8',.75,.7,.6);M.line('violin',0,b/4,' '.join(f'{x} {x} {y} {x}' for k in R for x,y in[(lambda r:('%s%d'%(['C','C#','D','Eb','E','F','F#','G','G#','A','Bb','B'][r%12],r//12-1),'%s%d'%(['C','C#','D','Eb','E','F','F#','G','G#','A','Bb','B'][(r+1)%12],(r+1)//12-1)))(lo[k]+36)]*8),.5,.6,.35,legato=.01,att=.03,rel=.07)
        M.hits(0,b/2,('X-x-X-x-X-x-X-xx')*16,big(M,60,.8,1.4,.3),.5,.3)
        for i in range(0,16,2): M.add(bell(50 if i%4==0 else 45,7,.6,M.rng,.1),i*8*b,1,.5)
    return M.render(ir,air=1.4 if not rage else .5,sub=.6)
def film(ir):
    """scored to the opening, second by second; the last bar lands with the title at 87.0"""
    M=Mix(92,17);m=M;D=big(M)
    # 0-14  a hundred years ago: march, the seven strike, the last blow at 9.45, eight souls rise
    m.add(drone(26,14,.8,m.rng),0,1,.3);b=.5;pad(m,0,b,'D3+A3+D4:5 D3+Bb3+D4:5',.4,.9,att=.8);m.line('solo',.7,b,'D3:3 A3:3 Bb3 A3',.7,2.3,.5,port=1);m.hits(0,.625,'X--o x--o',D,1,.5)
    m.add(metal(3,.7,1.6,m.rng),3.5,1,.5);m.add(drum(38,3,1,m.rng,1.4,.6),5.12,1.2,.6);m.line('bone',5.12,.4,'D2+A2+Eb3:3!',1.,1.4,.5)
    for i in range(16): m.add(section('cello',38+[0,0,1,0,3,0,1,0][i%8]+12,.10,.95,m.rng,.022,.08),5.5+i*.125,1.4,.3)
    m.hits(5.5,.125,'X--X--X-X-X-XXXX',tom(m,80),.7,.35);m.line('aahm',6.3,.3,'D3+A3! z Eb3+Bb3! z',.9,1.,.5);m.line('aah',7.5,.5,'A4+D5:2 Bb4+Eb5:1.8',.95,1.1,.6,swell=.5);m.line('violin',7.5,.125,'D5 Eb5 '*7,.7,.8,.4,att=.03,rel=.06);m.add(metal(5,.9,1.9,m.rng),7.55,1.1,.6)
    m.add(drum(36,4,1,m.rng,1.6,.7),9.45,1.4,.7);m.line('bone',9.45,1,'D2+A2+D3+F3:1.6!',1.,1.2,.6);m.line('aah',9.45,1,'D4+A4+D5:2',.9,1.,.7);m.line('ooh',11,1,'A4+D5:2.4',.6,1.,.8);m.line('fiddle',11,.45,'D5 F5 A5:3',.5,2,.8,port=1)
    for i in range(8): m.add(pluck([62,65,69,74,77,81,86,89][i],3.5,.5,m.rng,-.6+i*.17),11+i*.13,1.3,.9)
    # 14-33  the cathedral: a low choir and one bell; the seal cracks; he comes; her answer
    m.add(drone(26,10,.6,m.rng),14,1,.4);m.line('aahm',14.6,1,'D3+A3:2 D3+Bb3:2 C3+G3:1.4',.45,1.1,.8);m.line('ooh',14.6,1,'F4:2 G4:2 E4:1.4',.5,1.2,.85)
    for t in(14.4,17.4): m.add(bell(50,7,.5,m.rng),t,1,.9)
    b=.5;m.add(drum(40,3,.7,m.rng,1.2,.3),19.4,1,.6);pad(m,19.6,1,'E2+F3+B3:4',.35,.9,swell=.6)
    m.hits(20,.5,'x---x---',D,.6,.5);m.add(metal(4,.7,1.4,m.rng),22.1,1,.6);m.add(drum(36,4,1,m.rng,1.5,.6),23.55,1.3,.7);m.line('bone',24.1,1,'D2+Ab2+Eb3:3.4!',.95,1.3,.6,swell=.4);m.line('aahm',24.1,1,'D3+Eb3+Ab3:3.6',.9,1.2,.7,swell=.5)
    m.hits(24,.5,'X--xX--x',D,.9,.5);m.line('violin',28.35,.25,'A4 D5 F5 A5:4',.7,1.1,.6);m.line('aah',28.4,1,'D4+A4:1 F4+D5:1.2',.85,1.2,.7,swell=.4);m.add(metal(4,.7,1.9,m.rng),28.7,1,.6);m.add(drum(38,3.5,1,m.rng,1.4,.5),30.6,1.1,.7);m.line('bass',30.7,1,'Bb1:2.2',.7,1.3,.4)
    # 33-40  the star: harp and high voices, always climbing
    harp(m,33,.25,'D3 A3 D4 F4 A4 D5 A4 F4 C3 G3 C4 E4 G4 C5 G4 E4 Bb2 F3 Bb3 D4 F4 Bb4 D5 F5 A5 D6',.5,1.5,.7);m.line('ooh',33,1,'A4+D5:2 G4+E5:2 F4+F5:2.6',.7,1.3,.8);pad(m,33,1,'D3+A3+F4:2 C3+G3+E4:2 Bb2+F3+D4+A4:2.6',.5,1,swell=.4)
    # 40-54  morning: lute, fiddle, no drums, and silence after the stone falls at 47
    b=.42;harp(m,40.1,b/2,'D3 A3 D4 F#4 A4 F#4 D4 A3 G2 D3 G3 B3 D4 B3 G3 D3 A2 E3 A3 C#4 E4 C#4 A3 E3 D3 A3 D4 F#4 A4',.6,1.8,.35,soft=.8);m.line('fiddle',40.1,b,'A4:1.5 B4:.5 A4 F#4 G4:2 B4 D5 C#5:1.5 B4:.5 A4 E4 F#4:3',.6,2.2,.45,port=1);pad(m,40.1,b,'D3+A3+F#4:4 G2+D3+B3:4 A2+E3+C#4:4 D3+A3+F#4:3.2',.25,.6)
    m.add(drum(40,3,.9,m.rng,1.3,.5),47,1.1,.6);m.line('ooh',49.8,1,'A4+D5:3.6',.5,1.1,.85);harp(m,49.8,.3,'D4 F4 A4 D5 F5:3 A4 D5 F5 A5',.45,1.4,.8);m.line('cello',49.8,1,'D3+A3:3.6',.4,.9,.5)
    # 54-71  the guild: warm and broad; the door bursts open at 64.2
    b=.6;pad(m,54.1,b,'D3+A3+F#4:4 G2+D3+B3+G4:4 A2+E3+C#4+A4:4 D3+A3+D4+F#4:4',.42,.9);m.line('cello',54.1,b,'D3:2 F#3 A3 B3:2 A3 G3 E3:2 A3 C#4 D4:3.6',.62,1.3,.45);harp(m,54.1,b/2,'D3 A3 D4 F#4 A4 F#4 D4 A3 G2 D3 G3 B3 D4 B3 G3 D3 A2 E3 A3 C#4 E4 C#4 A3 E3 D3 A3 D4 F#4',.5,1.5,.4,soft=.7);m.line('horn',59.72,.3,'A3 D4 F#4:3',.6,1.1,.6)
    m.add(drum(38,3,1,m.rng,1.3,.7),64.2,1.2,.6);m.line('bone',64.2,1,'D2+Eb3:1.2!',.85,1.1,.6);m.line('bass',64.8,.5,'D2:2 D2:2 Eb2:2 D2:2 F2:2 Eb2:1.6',.6,1.4,.3)
    for i in range(24): m.add(section('cello',50+[0,0,1,0][i%4],.12,.5+i*.018,m.rng,.03,.08),64.8+i*.25,1.1,.3)
    m.add(metal(3,.6,1.6,m.rng),69.4,1,.5)
    # 71-81.5  the gate
    b=.36;t=71.1
    for i in range(48): m.add(section('cello',50+[0,0,1,0,3,0,1,-2][i%8],.12,1. if i%8 in(0,3,6) else .7,m.rng,.024,.08),t+i*b/2,1.25,.28)
    m.hits(71.1,b/2,'X--X--X-x--X--xxX--X--X-X-xxX-xxX--X--X-XXXXXXXX',D,.75,.35);m.line('bone',71.1,b,'D3:3 A3:3 Bb3:2 A3:4 F3:2 D3:2 Eb3:3 G3:3',.8,1.,.45)
    m.line('ooh',75.8,1,'D4+A4:1.7',.7,1.1,.7);m.line('horn',75.8,b,'D4:2 A4:3',.6,1.1,.6);m.add(metal(4,.8,1.3,m.rng),78.8,1,.5);m.line('aah',78.75,.45,'A4+D5 Bb4+F5 C#5+G5',.95,1.2,.6);m.line('violin',78.7,.11,'A4 Bb4 C#5 D5 E5 F5 G5 A5 Bb5 C#6 D6 E6',.8,.9,.4,att=.025,rel=.06)
    m.add(drum(36,4,1,m.rng,1.6,.7),80.15,1.35,.65);m.line('bone',80.15,1,'D2+A2+D3+F#3:1.5!',1.,1.2,.6);m.line('aah',80.15,1,'D4+A4+D5+F#5:1.7',.9,1.,.7)
    # 81.5-87  the long climb through the clouds
    harp(m,81.8,.29,'D3 A3 D4 F4 A4 D5 Bb2 F3 Bb3 D4 F4 Bb4 C4 G4 C5 E5 G5 C6',.5,1.5,.7);m.line('ooh',81.7,1,'A4+D5:1.8 Bb4+D5:1.7',.6,1.1,.8);pad(m,81.7,1,'D3+A3+D4+F4:1.8 Bb2+F3+D4+F4:1.7 A2+E3+A3+C#4+E4:1.85',.55,1.,swell=.45);m.line('horn',81.8,.44,'D4:3 A4:2 Bb4 A4:2 F4',.55,1.1,.6);m.line('aah',85.1,1,'A4+C#5+E5:1.85',.85,1.1,.65,swell=.6);m.add(metal(1.2,.85,1.9,m.rng,dec=.35),85.1,1.05,.5);m.hits(85.6,.175,'oooxxxXX',D,.7,.4)
    return level(M.render(ir,False,.9,.4)[:,:int(90*SR)]*np.clip((90-np.arange(int(90*SR))/SR)/2.5,0,1),-19)
