"""Every sound the game and the opening ask for, by name. Steel, leather, stone and skin instead of beeps; the few pitched ones
are played by the same bells, harp and brass as the score, in D, so they always belong to the music under them.
They are written end to end into one file; a click at its very start tells the game how late the decoder runs."""
from synth import *
rg=np.random.default_rng(5);T=lambda d:np.arange(int(d*SR))/SR;X=np.exp
def ns(d,lo,hi,o=1): return filt(rg.standard_normal(int(d*SR)),'bandpass',(lo,hi),o)
def sweep(d,a,b,q=.55,shape=None):
    """wind: noise through a moving window"""
    n=int(d*SR);x=rg.standard_normal(n);o=np.zeros(n);K=14;t=np.arange(n)/n
    for i in range(K): c=a*(b/a)**(i/(K-1));o+=filt(x,'bandpass',(c*(1-q*.5),min(20000,c*(1+q*.6))),1)*np.maximum(0,1-abs(t*(K-1)-i))
    return o*(shape(t) if shape else np.sin(np.pi*t)**1.5)
def ring(d,f,ms,dec,v=1.): t=T(d);return v*sum(a*np.sin(6.283*f*r*t+rg.uniform(0,6))*X(-t/(dec*k)) for r,a,k in ms)
STEEL=((1,1,1),(1.42,.8,.8),(2.09,.9,.7),(2.93,.7,.5),(3.88,.5,.4),(5.12,.4,.25),(6.7,.3,.2))
def thud(d=.4,f=70,v=1.,dec=.09): t=T(d);return v*np.sin(6.283*np.cumsum(f*(1+1.3*X(-t/.02)))/SR)*X(-t/dec)
def mixd(d,*L):
    o=np.zeros((2,int(d*SR)))
    for x,at,g in L:
        x=np.asarray(x);x=np.stack([x,x])*.72 if x.ndim==1 else x;a=int(at*SR);e=min(o.shape[1],a+x.shape[1]);o[:,a:e]+=x[:,:e-a]*g
    return o
def cloth(d=.18,v=1.): t=T(d);return v*ns(d,500,3800)*np.sin(np.pi*t/d)**2
def gore(d=.3): t=T(d);return ns(d,250,1800)*X(-t/.05)+ns(d,1500,5000)*X(-t/.02)*.5
def scream(d,f,wob=.12,lo=250,hi=2600):
    t=T(d);p=np.cumsum(f*(1+.35*np.sin(np.pi*t/d))*(1+wob*np.interp(t,np.linspace(0,d,40),rg.normal(0,1,40))))/SR;s=np.tanh(6*((p%1)*2-1)*(.6+.4*np.sin(6.283*p*.5)))+rg.standard_normal(len(t))*.7;return filt(s,'bandpass',(lo,hi),1)*np.minimum(1,t/.05)*np.clip((d-t)/(d*.55),0,1)
P=lambda n,d=2.,v=.7,s=.5:pluck(midi(n),d,v,rg,0,s)
B=lambda n,d=3.,v=.6:bell(midi(n),d,v,rg)
SEC=lambda k,n,d,v=.9,**o:section(k,midi(n),d,v,rg,**o)
def stab(ns_,d,k='bone',v=1.): return sum((SEC(k,n,d,v)[:, :int((d+.15)*SR)] for n in ns_.split()))
def bank():
    D=drum;t=T(.5)
    # name: (length, wetness, loudness of the peak, picture)
    return dict(
     swing=(.34,.10,.42,mixd(.34,(sweep(.24,700,2600),0,1),(cloth(.16),.02,.25))),
     slash=(.55,.16,.62,mixd(.55,(sweep(.22,1200,5200),0,1.),(ring(.5,2350,STEEL,.09),.05,.10),(gore(.2),.07,.5))),
     hit=(.42,.12,.75,mixd(.42,(thud(.3,85),0,1.),(gore(.3),0,.85),(ring(.3,1700,STEEL,.03),0,.10))),
     parry=(1.5,.35,.80,mixd(1.5,(ring(1.4,1180,STEEL,.30),0,.42),(ring(1.4,1660,STEEL,.22),.004,.25),(ns(.06,3000,12000)*X(-T(.06)/.012),0,1.),(thud(.3,95),0,.5),(B('D5',1.4,.5),0,.6))),
     dash=(.40,.12,.42,mixd(.4,(sweep(.34,350,1700,.8),0,1),(cloth(.2),.03,.7),(thud(.15,60,1,.04),0,.35))),
     jump=(.28,.08,.30,mixd(.28,(cloth(.2),0,1),(thud(.12,75,1,.03),0,.5),(sweep(.2,400,1100),.02,.4))),
     land=(.30,.10,.42,mixd(.3,(thud(.25,62,1,.06),0,1),(ns(.2,200,1500)*X(-T(.2)/.035),0,.8),(ring(.2,900,STEEL,.03),.01,.05))),
     hurt=(.60,.20,.78,mixd(.6,(thud(.4,58,1,.12),0,1.1),(gore(.3),0,1.),(ring(.5,760,STEEL,.07),0,.12),(filt(rg.standard_normal(int(.35*SR)),'bandpass',(300,900),1)*X(-T(.35)/.09),.03,.5))),
     die=(6.,.75,.85,mixd(6,(D(36,5,1,rg,1.8,.5),0,1.),(stab('D2 A2 Eb3',2.4),.05,.75),(SEC('aahm','D3',3,.8,swell=.4),.3,.9),(SEC('ooh','A4',3,.6,swell=.4),.9,.8),(B('D3',5.5,.8),.05,.8),(sweep(3,300,80,1.2),.2,.5))),
     win=(5.,.65,.75,mixd(5,(D(48,2.4,.9,rg,1.2,.5),0,.7),(stab('D3 A3 D4 F#4',2.,'horn',.95),0,1.4),(SEC('aah','A4',2.4,.85,swell=.3),.05,1.),(SEC('aah','D5',2.4,.85,swell=.3),.35,.8),(B('D4',4.5,.6),0,.6),*[(P(n,3,.6),.12+i*.09,.9) for i,n in enumerate('D4 F#4 A4 D5 F#5 A5'.split())])),
     clear=(2.8,.60,.55,mixd(2.8,(D(50,1.6,.6,rg,1.,.3),0,.6),(stab('D3 A3',.35,'horn',.7),0,1.1),(stab('F3 D4',1.2,'horn',.8),.38,1.2),(P('D4',2.2,.6),.38,.8),(P('A4',2.2,.6),.46,.8),(P('D5',2.2,.5),.54,.8))),
     big=(3.4,.60,.95,mixd(3.4,(D(38,3,1,rg,1.5,.9),0,1.3),(D(60,1.4,.9,rg,.8,1.),.01,.6),(metal(2.4,.7,0,rg,dec=.6),0,.8),(ns(1.2,60,900)*X(-T(1.2)/.25),0,.8))),
     boom=(1.8,.40,.85,mixd(1.8,(D(46,1.6,1,rg,1.1,.9),0,1.2),(ns(.7,120,1600)*X(-T(.7)/.12),0,.9))),
     door=(1.7,.45,.70,mixd(1.7,(D(58,1.2,.9,rg,.7,.8),0,1.),(ns(.3,200,1400)*X(-T(.3)/.05),0,.9),(ring(.7,310,((1,1,1),(1.7,.6,.7),(2.8,.4,.4)),.10),.02,.25))),
     roar=(1.9,.40,.80,mixd(1.9,(scream(1.6,74),0,.9),(scream(1.5,98,.2),.02,.55),(scream(1.6,41,.1,60,500),0,.9))),
     goblin=(.55,.15,.38,mixd(.55,(scream(.2,270,.2,600,3400),0,.8),(scream(.26,340,.25,700,3800),.2,.8))),
     leap=(.42,.14,.42,mixd(.42,(cloth(.16),0,.42),(sweep(.36,300,1500),.02,1.))),
     splat=(.60,.15,.62,mixd(.6,(thud(.3,66,1,.07),0,.8),(gore(.5),0,1.),(ns(.45,300,1400)*(.5+.5*np.sin(6.283*17*T(.45)))**3*X(-T(.45)/.12),.03,1.3))),
     bow=(.50,.12,.48,mixd(.5,(P('D3',.4,.9,.2),0,.7),(sweep(.24,2500,900),.02,.9),(ns(.03,800,5000)*X(-T(.03)/.006),0,.8))),
     swap=(1.6,.55,.50,mixd(1.6,(sweep(.5,400,2400,.8),0,.8),(P('D5',1.5,.6),.03,.8),(P('A5',1.5,.6),.08,.6))),
     shine=(2.4,.70,.48,mixd(2.4,*[(P(n,2.2,.7,.35),i*.06,.8) for i,n in enumerate('D5 A5 D6 F6'.split())],(B('D6',2.2,.35),.1,.5))),
     soul=(1.9,.80,.42,mixd(1.9,(sweep(1.2,600,2400,.4),0,.35),(P('D6',1.4,.4),.1,.6))),
     charge=(1.9,.45,.62,mixd(1.9,(metal(.6,.7,1.1,rg,dec=.2),0,.9),(SEC('violin','A4',1.1,.8,att=.9,swell=.5),0,.7),(SEC('violin','Bb4',1.1,.8,att=.9,swell=.5),0,.7),(sweep(1.15,120,1800,1.,lambda q:q**2),0,.7))),
     whoosh=(1.2,.35,.52,mixd(1.2,(sweep(1.,220,1700,.9),0,1),)), fly=(6.6,.35,.30,mixd(6.6,(sweep(6.4,350,1500,.9,lambda q:np.sin(np.pi*q)**.7),0,1),)),
     rumble=(3.4,.35,.70,mixd(3.4,(ns(3.2,25,130,2)*np.sin(np.pi*T(3.2)/3.2),0,1.6),(ns(3,90,500)*np.sin(np.pi*T(3)/3)**2*(rg.random(int(3*SR))>.5),.1,.12))),
     crack=(.60,.35,.62,mixd(.6,(ns(.05,900,9000)*X(-T(.05)/.008),0,1.),(ns(.05,900,7000)*X(-T(.05)/.01),.07,.6),(ns(.03,900,7000)*X(-T(.03)/.006),.11,.4),(thud(.2,120,1,.03),0,.5))),
     glass=(2.2,.50,.68,mixd(2.2,(ns(.1,2500,14000)*X(-T(.1)/.02),0,1.),*[(ring(.9,rg.uniform(1900,6200),((1,1,1),(1.53,.5,.6),(2.31,.3,.4)),rg.uniform(.04,.2)),rg.uniform(0,.55)**1.4,.16) for _ in range(26)])),
     puff=(.60,.20,.30,mixd(.6,(sweep(.45,900,300,.9,lambda q:(1-q)**2*np.minimum(1,q*12)),0,1),)),
     anvil=(1.6,.40,.50,mixd(1.6,(ring(1.5,1320,STEEL,.26),0,.5),(ns(.02,2000,10000)*X(-T(.02)/.004),0,1.),(thud(.15,140,1,.03),0,.5))),
     coin=(.80,.25,.36,mixd(.8,*[(ring(.6,f,((1,1,1),(1.51,.6,.7),(2.43,.5,.5),(3.6,.3,.3)),.07),a,.4) for f,a in((3150,0),(3620,.055),(2890,.12),(3900,.16))])),
     pick=(1.6,.50,.46,mixd(1.6,(P('A4',1.5,.7),0,.9),(P('D5',1.5,.7),.07,.9),(P('F5',1.5,.6),.14,.7),(cloth(.12),0,.3))),
     badge=(3.,.60,.60,mixd(3,(stab('D3 A3 D4',.9,'horn',.8),0,1.2),(B('D5',2.8,.45),0,.6),*[(P(n,2.4,.7),i*.09,.8) for i,n in enumerate('D4 A4 D5 F#5'.split())])),
     stamp=(.45,.18,.55,mixd(.45,(thud(.3,95,1,.05),0,1.),(ns(.12,250,2200)*X(-T(.12)/.018),0,.9))),
     blip=(.09,.03,.13,mixd(.09,(ns(.05,900,3600)*X(-T(.05)/.007),0,1.),(thud(.05,210,1,.012),0,.5))),
     move=(.12,.05,.16,mixd(.12,(ns(.08,1400,5200)*X(-T(.08)/.012),0,1.),(ring(.1,2600,STEEL,.012),0,.1))),
     no=(.50,.25,.45,mixd(.5,(D(74,.45,.8,rg,.35,.3),0,1.),(P('D2',.45,.8,.8),0,.7),(P('Eb2',.45,.8,.8),0,.7))),
     title=(6.,.70,.95,mixd(6,(D(36,5,1,rg,1.7,.8),0,1.2),(metal(4.5,.7,0,rg,dec=1.3),0,.9),(stab('D2 A2 D3 A3 D4',1.8),0,.8),(SEC('aah','D5',2.2,.95,att=.05,swell=.2),0,.9),(SEC('aah','A4',2.2,.95,att=.05,swell=.2),0,.9),(B('D3',5.6,.8),0,.9))))
def foley(base):
    """Edited stereo one-shots. Layer the transient and the tail before normalizing the final cue."""
    from pathlib import Path
    from scipy.io.wavfile import read
    samples={}
    for name in ('bow','swing','hit'):
        x=base[name][3]
        samples[name]=x/np.max(np.abs(x))
    for path in sorted(Path(__file__).with_name("foley").glob("*.wav")):
        sr,x=read(path)
        assert sr==SR and x.ndim==2 and x.shape[1]==2,path
        samples[path.stem]=x.T.astype(np.float32)/32768
    def sound(d,peak,*layers,room=.12):
        return d,room,peak,mixd(d,*[(samples[k],delay,gain) for k,delay,gain in layers])
    return dict(
        cardFlip=sound(.45,.48,('card',0,1),room=.04),
        cardBell=sound(1.45,.34,('crystal',0,1),('glitter',.12,.22),room=.25),
        spawn=sound(.44,.34,('dust',0,1)),
        bones=sound(.80,.48,('bones',0,1),('dust',.04,.18)),
        windup=sound(.84,.53,('surge',0,1),room=.18),
        drawSteel=sound(.68,.50,('plate',0,.75),('surge',.03,.46),('clink',.09,.18)),
        portal=sound(1.65,.45,('dust',0,.55),('glitter',.02,1),room=.28),
        revive=sound(1.60,.53,('crystal',0,.65),('glitter',.06,1),('dust',.02,.45),room=.32),
        bow2=sound(.37,.48,('string',0,.53),('bow',.01,.80)),
        bow3=sound(.36,.49,('snap',0,.57),('string',.02,.38),('bow',0,.86)),
        swing2=sound(.37,.47,('fast',.065,.29),('swing',0,.86)),
        swing3=sound(.41,.50,('heavy',.035,.26),('swing',0,.65),('dust',.01,.37)),
        hit2=sound(.40,.70,('wood',0,.7),('hit',.004,.76)),
        hit3=sound(.35,.65,('heavy',0,.32),('wood',.014,.45),('hit',0,.82)),
        armor=sound(.48,.62,('plate',0,1),('clink',.006,.28)),
        armor2=sound(.45,.65,('wood',0,.72),('plate',.012,.67)),
        parry2=sound(.60,.67,('clink',0,.90),('plate',.012,.43),room=.28),
    )

def write(mp3,ir):
    out=[np.zeros((2,int(.5*SR)),np.float32)];out[0][:,int(.1*SR)]=.95;at=.5;idx={}
    sounds=bank();sounds.update(foley(sounds))
    for n,(d,w,pk,x) in sounds.items():
        k=int(d*SR);x=x.astype(np.float32);y=(x*(1-w*.35)+wet(x,ir)[:,:x.shape[1]]*w*.9)[:,:k];f=np.clip((k-np.arange(k))/(min(.25,d*.3)*SR),0,1);y=filt(y,'high',30,2)*f;y=np.tanh(y/abs(y).max()*1.25)/np.tanh(1.25)*pk
        idx[n]=[round(at,4),d];out.append(y.astype(np.float32));out.append(np.zeros((2,int(.06*SR)),np.float32));at+=(k+int(.06*SR))/SR
    mp3(np.concatenate(out,1),'sfx','112k');return{'sfx':idx}
