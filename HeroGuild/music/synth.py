"""An orchestra made of arithmetic. Sections are many slightly wrong players, never one perfect wave: each has its own tuning,
vibrato, bow noise and seat on the stage. Everything ends up in one large stone hall."""
import numpy as np
from scipy.signal import butter,sosfilt,lfilter,fftconvolve
SR=44100;N=2048
_n=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def midi(s): a=1+(s[1] in'#b');return _n[s[0]]+(0 if a==1 else 1 if s[1]=='#' else -1)+12*(int(s[a:])+1)
hz=lambda m:440*2**((m-69)/12)
def filt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=-1).astype(np.float32)
def peaks(*P): return lambda f:sum(a*np.exp(-((f-c)/w)**2) for c,w,a in P)
# how each family colours its harmonics
BODY=dict(
 violin=lambda f:.35+peaks((290,70,.6),(480,110,.9),(1050,260,.7),(2600,700,.8))(f),
 cello=lambda f:.3+peaks((110,40,.7),(220,60,.9),(420,120,.8),(900,250,.5),(2000,600,.35))(f),
 bass=lambda f:.3+peaks((70,30,.9),(130,50,.9),(300,120,.6),(800,300,.25))(f),
 horn=lambda f:.15+peaks((340,200,1.),(750,300,.5))(f),
 bone=lambda f:.2+peaks((250,150,.7),(520,220,1.),(1200,500,.6))(f),
 aah=lambda f:.015+peaks((690,110,1.),(1130,130,.6),(2650,220,.22),(3400,300,.12))(f),
 aahm=lambda f:.02+peaks((610,100,1.),(1020,120,.55),(2450,220,.2),(3000,300,.1))(f),
 ooh=lambda f:.012+peaks((340,110,1.),(780,130,.35),(2500,260,.05))(f))
KIND=dict(  # players, tilt, dark cut, bright cut, vibrato cents, rate, attack, release, noise, noise band, detune cents, width
 violin=dict(n=9,tilt=1.0,cut=(1500,4200),vib=11,rate=5.6,att=.16,rel=.30,air=.020,band=(2200,6500),det=7,wide=.75,seat=-.35),
 viola=dict(n=7,tilt=1.0,cut=(1100,3200),vib=10,rate=5.3,att=.18,rel=.32,air=.018,band=(1700,5000),det=7,wide=.6,seat=.1,body='cello'),
 cello=dict(n=7,tilt=1.0,cut=(800,2600),vib=10,rate=5.1,att=.17,rel=.34,air=.018,band=(1200,4200),det=6,wide=.5,seat=.35),
 bass=dict(n=5,tilt=1.05,cut=(450,1500),vib=5,rate=4.6,att=.20,rel=.36,air=.020,band=(600,2600),det=5,wide=.35,seat=.45),
 solo=dict(n=1,tilt=1.0,cut=(1000,3200),vib=17,rate=5.4,att=.13,rel=.28,air=.014,band=(1500,5000),det=2,wide=.05,seat=.12,body='cello'),
 fiddle=dict(n=1,tilt=1.0,cut=(1600,4600),vib=17,rate=5.8,att=.10,rel=.25,air=.014,band=(2200,6500),det=2,wide=.05,seat=-.15,body='violin'),
 horn=dict(n=4,tilt=1.15,cut=(500,2100),vib=3,rate=4.8,att=.10,rel=.25,air=.006,band=(400,1800),det=5,wide=.45,seat=-.25),
 bone=dict(n=4,tilt=.95,cut=(500,3400),vib=2,rate=4.6,att=.07,rel=.2,air=.006,band=(500,2500),det=5,wide=.45,seat=.3),
 aah=dict(n=11,tilt=.75,cut=(2600,4600),vib=22,rate=5.2,att=.30,rel=.5,air=.030,band=(1500,6000),det=12,wide=.9,seat=0),
 aahm=dict(n=10,tilt=.75,cut=(2200,4000),vib=16,rate=4.8,att=.26,rel=.45,air=.024,band=(1200,5000),det=11,wide=.8,seat=0),
 ooh=dict(n=9,tilt=.95,cut=(1600,2600),vib=18,rate=5.0,att=.45,rel=.7,air=.034,band=(900,4000),det=11,wide=.9,seat=0))
def table(f0,body,tilt,cut,rng):
    h=np.arange(1,max(2,min(90,int(15000/f0)))+1);f=h*f0;a=h**-tilt*BODY[body](f)/np.sqrt(1+(f/cut)**4);X=np.zeros(N//2+1,complex);X[h]=a*np.exp(1j*rng.uniform(0,6.283,len(h)));t=np.fft.irfft(X,N);return np.append(t,t[0]).astype(np.float32)/np.sqrt((t*t).mean()+1e-9)*.25
def section(kind,m,dur,v=.7,rng=None,att=None,rel=None,swell=.12,slide=None,bright=None):
    """a held note by a whole section, stereo. v 0..1 is how hard they play; swell shapes long notes; slide = midi note to arrive from"""
    K=KIND[kind];rng=rng or np.random.default_rng();att=att or K['att']*(1.25-.5*v);rel=rel or K['rel'];n=int((dur+rel)*SR);t=np.arange(n,dtype=np.float32)/SR;f0=hz(m);body=K.get('body',kind);out=np.zeros((2,n),np.float32);br=bright if bright is not None else v
    arc=np.maximum(0,np.sin(np.pi*np.clip(t/max(dur,.1),0,1)))**.8;c0,c1=K['cut'];k=K['n']
    for i in range(k):
        lag=rng.uniform(0,.035) if k>1 else 0;a=att*rng.uniform(.8,1.3);cents=rng.normal(0,K['det']) if k>1 else 0
        rate=K['rate']*rng.uniform(.92,1.08);dep=K['vib']*rng.uniform(.7,1.3)*np.clip((t-.18)/.5,0,1);drift=np.interp(t,np.linspace(0,n/SR,max(3,int(dur*2)+2)),rng.normal(0,3,max(3,int(dur*2)+2)))
        p=cents+dep*np.sin(6.283*rate*t+rng.uniform(0,6.28))+drift
        if slide is not None: p=p+(slide-m)*100*np.exp(-t/.05)
        ph=np.cumsum(f0*2**(p/1200))/SR+rng.random();q=(ph%1)*N;j=q.astype(np.int32);fr=(q-j).astype(np.float32);T0,T1=(table(f0*(1+rng.normal(0,.012)),body,K['tilt'],c,rng) for c in(c0*(.6+.6*br),c1*(.45+.75*br)))
        s0,s1=T0[j]*(1-fr)+T0[j+1]*fr,T1[j]*(1-fr)+T1[j+1]*fr;w=np.clip(.25+.55*br+.25*(arc-.5),0,1);s=s0*(1-w)+s1*w
        e=np.clip((t-lag)/a,0,1);e=e*e*(3-2*e);z=np.clip((dur+rel-t)/rel,0,1);e=e*z*z*(1-swell+swell*2*arc)*(1+.05*np.sin(6.283*rate*t+i))*(1+.06*np.interp(t,np.linspace(0,n/SR,12),rng.normal(0,1,12)))
        air=filt(rng.standard_normal(n),'bandpass',K['band'],1)*K['air']*(1+1.6*np.exp(-t/.09));s=(s+air)*e;pan=np.clip(K['seat']+K['wide']*((i+.5)/k-.5)*2,-1,1) if k>1 else K['seat'];out[0]+=s*np.cos((pan+1)*.7854);out[1]+=s*np.sin((pan+1)*.7854)
    return out*(v**1.3)/np.sqrt(k)
def pluck(m,dur=3,v=.7,rng=None,seat=-.3,soft=.5):
    """harp and lute: a string that is let go"""
    rng=rng or np.random.default_rng();f=hz(m);n=int(dur*SR);t=np.arange(n)/SR;h=np.arange(1,min(40,int(12000/f))+1);x=np.zeros(n)
    for k in h: a=np.sin(np.pi*k*.21)/k**(1.1+soft);x+=a*np.sin(6.283*f*k*np.sqrt(1+.00012*k*k)*t+rng.uniform(0,.4))*np.exp(-t*(1.1+f/420+k*(.55+soft*.5)))
    x+=filt(rng.standard_normal(n),'bandpass',(900,4000),1)*np.exp(-t/.006)*.25;x*=np.minimum(1,t/.0015)*v*.30*np.clip((dur-t)/.2,0,1);return np.stack([x*np.cos((seat+1)*.7854),x*np.sin((seat+1)*.7854)]).astype(np.float32)
def lute(m,dur=1.5,v=.7,rng=None,seat=0.):
    """a course of two gut strings: noise going round a loop of exactly one period, losing its top a little every time, through a small wooden body"""
    rng=rng or np.random.default_rng();n=int(dur*SR);out=np.zeros(n)
    for c in(-1.6,1.6):
        P=SR/(hz(m)*2**(c/1200));M=int(P-1);a=P-1-M;g=10**(-3*(P/SR)/(3.4*(220/hz(m))**.3));s=.05   # a stays in 0..1: outside it the loop feeds itself
        x=np.zeros(n);k=int(P);e=filt(rng.standard_normal(k+400),'low',1500+3800*v,1)[400:];e=e-e.mean();x[:k]=e;h=max(1,int(P*.16));x[h:h+k]-=.85*e                      # plucked near the bridge
        den=np.zeros(M+4);den[0]=1;den[M:M+4]-=g*np.convolve([1-a,a],[s,1-2*s,s]);out+=lfilter([1.],den,x)
    y=out+.7*filt(out,'bandpass',(170,330),1)+.35*filt(out,'bandpass',(380,700),1);y=filt(y,'high',70,1);y=y/np.sqrt((y[:SR//5]**2).mean()+1e-9)*.10*v;y*=np.minimum(1,np.arange(n)/(.0012*SR))*np.clip((n-np.arange(n))/(.18*SR),0,1);return np.stack([y*np.cos((seat+1)*.7854),y*np.sin((seat+1)*.7854)]).astype(np.float32)
def recorder(m,dur,v=.6,rng=None,seat=0.):
    """a wooden pipe: nearly a pure tone, a chiff of breath, and only the faintest waver"""
    rng=rng or np.random.default_rng();n=int((dur+.09)*SR);t=np.arange(n)/SR;f=hz(m)*2**((7*np.sin(6.283*4.8*t)*np.clip((t-.25)/.4,0,1)-14*np.exp(-t/.03))/1200);p=6.283*np.cumsum(f)/SR
    x=np.sin(p)+.16*np.sin(2*p+.4)+.13*np.sin(3*p+1.)+.03*np.sin(5*p);x+=filt(rng.standard_normal(n),'bandpass',(hz(m)*.9,min(9000,hz(m)*5)),1)*(.05+.35*np.exp(-t/.025));e=np.clip(t/.035,0,1);z=np.clip((dur+.09-t)/.09,0,1);x*=e*e*(3-2*e)*z*z*v*.2
    return np.stack([x*np.cos((seat+1)*.7854),x*np.sin((seat+1)*.7854)]).astype(np.float32)
def drum(f=52,dur=2.2,v=.9,rng=None,tone=1.,snap=.5,seat=0.):
    """a great skin drum: modes of a round membrane, a falling pitch, the slap of the stick"""
    rng=rng or np.random.default_rng();n=int(dur*SR);t=np.arange(n)/SR;x=np.zeros(n);bend=1+.55*np.exp(-t/.022)+.08*np.exp(-t/.16)
    for r,a,d in((1,1,.62),(1.593,.55,.30),(2.136,.38,.2),(2.296,.3,.17),(2.653,.24,.13),(3.156,.16,.1),(3.6,.12,.07)): x+=a*np.sin(6.283*np.cumsum(f*r*rng.uniform(.99,1.01)*bend)/SR)*np.exp(-t/(d*tone))
    x+=filt(rng.standard_normal(n),'bandpass',(180,2600),1)*np.exp(-t/.018)*1.6*snap+filt(rng.standard_normal(n),'low',220,2)*np.exp(-t/.12)*1.5;x=np.tanh(x*1.2)*v*.8;return np.stack([x*np.cos((seat+1)*.7854),x*np.sin((seat+1)*.7854)]).astype(np.float32)
def bell(m,dur=7,v=.6,rng=None,seat=0.,bright=1.):
    """a cast church bell: hum, prime, tierce, quint, nominal and the rest"""
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m);x=np.zeros(n)
    for r,a,d in((.5,.7,4.5),(1,.8,3.2),(1.19,.75,2.6),(1.5,.3,2.),(2,.9,1.9),(2.52,.35,1.1),(2.67,.3,1.),(3.01,.35,.8),(4.1,.3,.55),(5.43,.2,.35),(6.8,.14,.22)): x+=a*bright**(r>2)*(np.sin(6.283*f*r*t)+.6*np.sin(6.283*f*r*1.0017*t+1))*np.exp(-t/d)
    x*=np.minimum(1,t/.002)*v*.2*np.clip((dur-t)/.5,0,1);return np.stack([x*np.cos((seat+1)*.7854),x*np.sin((seat+1)*.7854)]).astype(np.float32)
def metal(dur=4,v=.5,rise=0.,rng=None,low=300,high=9000,dec=1.4):
    """cymbal or gong; rise = seconds of roll before the crest"""
    rng=rng or np.random.default_rng();n=int((rise+dur)*SR);t=np.arange(n)/SR;o=[]
    e=np.where(t<rise,(t/max(rise,1e-3))**2.6,np.exp(-np.maximum(t-rise,0)/dec))*np.clip((rise+dur-t)/.3,0,1)*(np.minimum(1,t/.004))
    fr=np.exp(rng.uniform(np.log(low),np.log(high),70));ph=rng.uniform(0,6.28,70);am=rng.uniform(.3,1,70)*(low/fr)**.25;c=sum(a*np.sin(6.283*f*t+p) for f,p,a in zip(fr,ph,am))/14
    for _ in(0,1): o.append((c*.5+filt(rng.standard_normal(n),'bandpass',(low,high),1)*.8)*e*v*.32)
    return np.stack(o).astype(np.float32)
def drone(m,dur,v=.5,rng=None):
    """breath under everything: fifths, slowly beating"""
    rng=rng or np.random.default_rng();n=int(dur*SR);t=np.arange(n)/SR;o=np.zeros((2,n))
    for c in(0,1):
        for r,a in((1,1),(2,.45),(3,.22),(4,.1)):
            for _ in range(2): o[c]+=a*np.sin(6.283*hz(m)*r*(1+rng.normal(0,.0012))*t+rng.uniform(0,6.28))*(1+.3*np.sin(6.283*rng.uniform(.05,.13)*t+rng.uniform(0,6)))
        o[c]+=filt(rng.standard_normal(n),'bandpass',(90,420),1)*.5
    return (o*v*.12*np.clip(t/1.5,0,1)*np.clip((dur-t)/1.5,0,1)).astype(np.float32)
def hall(sec=4.2,pre=.028,seed=7):
    """impulse of a big stone church: early walls, then a tail whose treble dies first"""
    rng=np.random.default_rng(seed);n=int((sec+pre)*SR);t=np.arange(n)/SR-pre;ir=np.zeros((2,n))
    for c in(0,1):
        for lo,hi,rt in((30,250,1.05),(250,1000,1.),(1000,3000,.72),(3000,7000,.40),(7000,14000,.2)): ir[c]+=filt(rng.standard_normal(n),'bandpass',(lo,hi),2)*np.exp(-6.9*np.maximum(t,0)/(sec*rt))*(t>0)*(1-np.exp(-np.maximum(t,0)/.03))
        for _ in range(9): d=int((pre+rng.uniform(.004,.075))*SR);ir[c,d]+=rng.choice([-1,1])*rng.uniform(2,6)
    return (ir/np.sqrt((ir**2).sum(1,keepdims=True))).astype(np.float32)
def wet(x,ir): return np.stack([fftconvolve(x[c],ir[c]) for c in(0,1)]).astype(np.float32)
class Mix:
    """a stage. add() seats a sound at a time; render() puts the hall around it"""
    def __init__(s,length,seed=1): s.L=length;s.n=int(round(length*SR));s.dry=np.zeros((2,s.n+9*SR),np.float32);s.send=np.zeros_like(s.dry);s.rng=np.random.default_rng(seed)
    def add(s,x,t,g=1.,rev=.35):
        a=int(round(t*SR));b=0
        if a<0: b=-a;a=0
        e=min(s.dry.shape[1],a+x.shape[1]-b)
        if e>a: s.dry[:,a:e]+=x[:,b:b+e-a]*g;s.send[:,a:e]+=x[:,b:b+e-a]*g*rev
    def line(s,kind,t,beat,notes,v=.6,g=1.,rev=.4,legato=.06,**k):
        """'D4:3 A4 z:2 D4+F4:4' in beats; a trailing ! is an accent"""
        prev=None
        for w in notes.split():
            w,ac=(w[:-1],1.25) if w[-1]=='!' else (w,1.);a,_,d=w.partition(':');d=float(d or 1)*beat
            if a!='z':
                for q in a.split('+'):
                    m=midi(q);x=section(kind,m,d+legato,min(1,v*ac*s.rng.uniform(.95,1.05)),s.rng,slide=prev if k.get('port') and prev and abs(prev-m)<8 else None,**{i:j for i,j in k.items() if i!='port'});s.add(x,t+s.rng.uniform(-.006,.010),g,rev)
                prev=m
            else: prev=None
            t+=d
        return t
    def hits(s,t,beat,pat,make,g=1.,rev=.4,v=.9):
        """x = hit, o = soft, - = rest"""
        for i,c in enumerate(pat.replace(' ','')):
            if c!='-': s.add(make(v*(1. if c=='X' else .72 if c=='x' else .42)),t+i*beat+s.rng.uniform(-.004,.006),g,rev)
    def render(s,ir,loop=True,air=.6,sub=.25):
        w=wet(s.send,ir)[:,:s.dry.shape[1]];x=s.dry+w*1.25;x=filt(x,'high',28,2);x=x+air*filt(x,'high',1500,1)-sub*filt(x,'low',75,1)   # open the top, keep the drums from sitting on everyone
        if loop:                                                           # what rings past the end belongs to the beginning
            y=x[:,:s.n].copy();r=x[:,s.n:];k=min(r.shape[1],s.n);y[:,:k]+=r[:,:k];x=y
        return x
def level(x,rms=-19,peak=-1.2):
    """even loudness, soft ceiling"""
    m=filt(x,'high',90,1);b=SR//2;q=np.sqrt((m[:,:m.shape[1]//b*b].reshape(2,-1,b)**2).mean((0,2)));loud=np.sqrt((np.sort(q)[len(q)//3:]**2).mean());x=x*10**(rms/20)/loud;c=10**(peak/20);return np.where(np.abs(x)>c*.6,np.sign(x)*(c*.6+c*.4*np.tanh((np.abs(x)-c*.6)/(c*.4))),x).astype(np.float32)
