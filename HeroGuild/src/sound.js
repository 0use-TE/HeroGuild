// Everything heard here is synthesised: small square/triangle/noise voices, scheduled a moment ahead.
let ac=null,bus=null,master=null,noiseBuf=null,muted=false,sched=0;
const NOTE={C:0,'C#':1,D:2,'D#':3,E:4,F:5,'F#':6,G:7,'G#':8,A:9,'A#':10,B:11};
const hz=n=>{const m=/^([A-G]#?)(\d)$/.exec(n);return 440*2**((NOTE[m[1]]+12*(+m[2]+1)-69)/12)};
function audioOn(){if(ac)return;const AC=self.AudioContext||self.webkitAudioContext;if(!AC)return;ac=new AC;master=ac.createGain();master.gain.value=muted?0:.5;const c=ac.createDynamicsCompressor();master.connect(c);c.connect(ac.destination);
  noiseBuf=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate);const d=noiseBuf.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}
const freshBus=()=>{if(!ac)return;if(bus){const b=bus;b.gain.setTargetAtTime(0,ac.currentTime,.02);setTimeout(()=>b.disconnect(),150)}bus=ac.createGain();bus.connect(master)};
const env=(w,d,v,a=.008,r=.06)=>{const e=ac.createGain(),p=e.gain;p.setValueAtTime(0,w);p.linearRampToValueAtTime(v,w+a);p.setValueAtTime(v,Math.max(w+a,w+d-r));p.linearRampToValueAtTime(0,w+d);e.connect(bus);return e};
function tone(w,f,d,v,type='square',f2,a,r){const o=ac.createOscillator();o.type=type;o.frequency.setValueAtTime(f,w);if(f2)o.frequency.exponentialRampToValueAtTime(f2,w+d);o.connect(env(w,d,v,a,r));o.start(w);o.stop(w+d+.02)}
function noise(w,d,v,f1,f2=f1,q=.8,type='lowpass'){const s=ac.createBufferSource(),f=ac.createBiquadFilter();s.buffer=noiseBuf;s.loop=true;f.type=type;f.Q.value=q;f.frequency.setValueAtTime(f1,w);f.frequency.exponentialRampToValueAtTime(f2,w+d);s.connect(f);const e=ac.createGain();e.gain.setValueAtTime(v,w);e.gain.exponentialRampToValueAtTime(.0005,w+d);f.connect(e);e.connect(bus);s.start(w,Math.random());s.stop(w+d+.02)}
const FX={
  boom:w=>{tone(w,130,.7,.5,'sine',32);noise(w,.8,.5,900,90)}, big:w=>{tone(w,170,1.3,.6,'sine',26);noise(w,1.6,.6,2600,70);noise(w,.2,.4,6000,1200)},
  roar:w=>{tone(w,92,1.1,.24,'sawtooth',44,.08,.4);tone(w,97,1.1,.2,'sawtooth',40,.08,.4);noise(w,1.1,.3,700,160,3)},
  rumble:w=>{noise(w,2.4,.4,130,60,1.5);tone(w,44,2.2,.25,'triangle',36,.4,.8)},
  slash:w=>{noise(w,.17,.34,5200,900,1.4,'bandpass');tone(w,1500,.08,.05,'square',500)}, charge:w=>{tone(w,140,1.1,.1,'square',900,.3,.1);tone(w,142,1.1,.12,'triangle',1200,.3,.1)},
  crack:w=>{noise(w,.1,.4,5000,1500,2,'highpass');tone(w,900,.07,.1,'square',200)}, puff:w=>noise(w,.22,.16,1600,250),
  glass:w=>{noise(w,.5,.4,7000,3500,1,'highpass');[2100,2700,3300,1800,3900].forEach((f,i)=>tone(w+i*.05,f,.22,.06,'triangle',f*.8))},
  shine:w=>[1047,1319,1568,2093].forEach((f,i)=>tone(w+i*.055,f,.22,.09,'triangle')), soul:w=>tone(w,620,.5,.07,'sine',1400,.05,.3),
  whoosh:w=>noise(w,.75,.3,350,3800,1.6,'bandpass'), fly:w=>noise(w,6.4,.2,500,2100,1.1,'bandpass'), hit:w=>{tone(w,220,.16,.25,'square',60);noise(w,.16,.32,2400,300)},
  anvil:w=>{tone(w,1850,.28,.06,'triangle',1800);tone(w,2790,.2,.04,'triangle')}, coin:w=>{tone(w,1319,.07,.06);tone(w+.07,1760,.2,.06)},
  door:w=>{tone(w,150,.25,.5,'sine',48);noise(w,.4,.5,1500,150)}, stamp:w=>{tone(w,190,.12,.34,'sine',70);noise(w,.07,.2,1200,300)}, badge:w=>[784,988,1175,1568].forEach((f,i)=>tone(w+i*.08,f,.26,.08)),
  goblin:w=>[0,.13,.26].forEach((o,i)=>tone(w+o,430+i*60,.1,.09,'sawtooth',250)), leap:w=>tone(w,240,.3,.12,'square',620), blip:w=>tone(w,620,.03,.03,'square')
};
// [start, eighth in seconds, stop, wave, volume, notes]
const TR=[
 [0,.375,13.6,'triangle',.26,'D2:8 A#1:8 G1:4 A1:4 D2:6 D2:7'],
 [0,.375,13.6,'square',.055,'D4:3 F4:1 A4:4 G4:3 F4:1 D4:4 A#3:3 D4:1 G4:2 E4:2 D4:6 A4:3 F5:4'],
 [0,.375,13.6,'triangle',.06,'D3+F3+A3:8 D3+F3+A#3:8 D3+G3+A#3:4 C#3+E3+A3:4 D3+F3+A3:6 D3+F#3+A3:7'],
 [14.6,.5,19.4,'triangle',.12,'A3+C4+E4:3 G3+C4+E4:3 F3+A3+C4:2 E3+G#3+B3:2'],
 [14.6,.5,19.4,'square',.028,'E5:2 D5:1 C5:2 E5:1 A4:2 B4:2'],[14.6,.5,19.4,'triangle',.2,'A2:3 C2:3 F2:2 E2:2'],
 [20,.5,32.2,'sawtooth',.045,'E2+F2:4 E2+F2:4 D#2+E2:4 D#2+A2:4 C2+F#2:4 B1+F2:4'],[23.6,.25,32.2,'triangle',.2,'E2 z E2 z F2 z E2 z E2 z E2 z G2 z F2 z E2 z E2 z A#2 z A2 z E2 E2 E2 E2'],
 [28.3,.25,30.6,'triangle',.14,'E4 G#4 B4 E5 G#5 B5 E6:3'],
 [33,.25,39.7,'triangle',.13,'C4 G4 C5 E5 G5 E5 C5 G4 D4 A4 D5 F#5 A5 F#5 D5 A4 E4 B4 E5 G5 B5 G5 E5 B4 G5 B5 D6'],
 [33,.25,39.7,'triangle',.09,'C3+E3+G3:8 D3+F#3+A3:8 E3+G3+B3:8 G3+B3+D4:3'],
 [40.2,.21,46.7,'square',.06,'D5 B4 G4 B4 D5:2 E5 D5 C5 A4 F#4 A4 C5:2 D5 C5 B4 G4 B4 D5 G5:2 F#5 E5 D5 C5 B4'],
 [40.2,.21,46.7,'triangle',.22,'G2:2 D3:2 G2:2 D3:2 D2:2 A2:2 D2:2 A2:2 G2:2 D3:2 B2:2 D3:2 C3:2 D3:2'],
 [40.2,.21,46.7,'triangle',.05,'z B3+D4 z B3+D4 z B3+D4 z B3+D4 z A3+C4 z A3+C4 z A3+C4 z A3+C4 z B3+D4 z B3+D4 z B3+D4 z B3+D4 z C4+E4 z C4+E4'],
 [49.8,.21,53.6,'triangle',.12,'G4 B4 D5 F#5 G5:3 z D5 B4 E4 G4 B4 D5 E5:3 z'],[49.8,.21,53.6,'triangle',.18,'G2:8 E2:8'],
 [54.2,.2,64,'square',.05,'D5:2 F#5 A5:2 F#5 G5:2 E5 C#5:2 A4 B4:2 D5 G5:2 F#5 E5:3 A4:3 D5:2 F#5 A5:2 B5 A5:2 F#5 D5:2 E5 F#5:2 E5 D5:2 C#5 D5:6'],
 [54.2,.2,64,'triangle',.22,'D2:3 A2:3 A2:3 E2:3 G2:3 D3:3 A2:3 E2:3 D2:3 A2:3 B2:3 F#2:3 G2:3 A2:3 D2:6'],
 [64.6,.25,70.6,'triangle',.2,'A1 z A1 A1 z A1 z z A1 z A1 A1 z A1 z z A#1 z A#1 A#1 z C2 z z'],
 [71.3,.19,79.4,'triangle',.24,'E2 E2 E3 E2 D3 E2 B2 E2 E2 E2 E3 E2 D3 E2 B2 D3 C2 C2 C3 C2 B2 C2 G2 C2 D2 D2 D3 D2 C3 D2 A2 B2 E2 E2 E3 E2 D3 E2 B2 E2'],
 [71.3,.19,75.6,'square',.045,'E4:3 G4:3 F#4:2 E4:6 z:2 C5:3 B4:3'],
 [75.8,.19,79.4,'triangle',.12,'E4 B4 E5 G5 F#5:2 E5:2 C4 G4 C5 E5 D5:2 E5 F#5'],
 [82.2,.24,88,'square',.07,'G4 C5 E5 G5:3 F5 E5 F5:2 A5:2 G5:3 E5 D5 E5 C5:6'],[82.2,.24,88,'triangle',.26,'C2:3 C2:3 C2:2 F2:4 G2:4 G1:2 C2:6'],
 [82.2,.24,88,'triangle',.08,'C4+E4+G4:8 F3+A3+C4:4 G3+B3+D4:6 C4+E4+G4:6']];
const EV=[];                                                               // [time, function(when)]
TR.forEach(([s,q,stop,type,v,str])=>{let t=s;str.trim().split(/\s+/).forEach(k=>{const[n,l]=k.split(':'),d=(+l||1)*q;if(n!=='z'&&t<stop)n.split('+').forEach(m=>{const f=hz(m),L=Math.min(d*.95,stop-t);EV.push([t,w=>tone(w,f,L,v,type,0,.01,Math.min(.1,L/3))])});t+=d})});
const DRUM=(a,b,q,pat)=>{for(let t=a,i=0;t<b;t+=q,i++){const c=pat[i%pat.length];if(c==='k')EV.push([t,w=>tone(w,140,.13,.34,'sine',45)]);if(c==='s')EV.push([t,w=>noise(w,.11,.17,3200,900)]);if(c==='h')EV.push([t,w=>noise(w,.03,.06,8000,8000,1,'highpass')]);if(c==='t')EV.push([t,w=>{tone(w,88,.5,.34,'sine',60);noise(w,.3,.08,300,90)}])}};
DRUM(0,6,.375,'t-------');DRUM(40.2,46.7,.21,'k-h-s-h-');DRUM(54.2,64,.2,'k-hs-h');DRUM(71.3,79.4,.19,'k-hks-h-');DRUM(82.2,86.4,.24,'t--t--t-');
const S=(o,l)=>l.forEach(([t,n])=>EV.push([o+t,w=>FX[n](w)]));
S(0,[[2.6,'rumble'],[5.1,'roar'],[5.14,'whoosh'],[5.25,'boom'],[5.6,'glass'],[6.18,'slash'],[6.3,'hit'],[6.45,'boom'],[6.56,'hit'],[6.66,'slash'],[6.74,'shine'],[6.8,'hit'],[7,'boom'],[7.5,'charge'],[7.6,'shine'],[8.2,'whoosh'],[8.75,'slash'],[8.82,'slash'],[8.9,'slash'],[8.97,'slash'],[9.04,'slash'],[9.3,'whoosh'],[9.45,'big'],...[0,1,2,3,4,5,6,7].map(i=>[11+i*.13,'soul']),[12.8,'shine']]);
S(14,[[5.3,'crack'],[5.4,'rumble'],...[0,1,2,3,4,5,6].map(i=>[6.2+i*.24,'puff']),[7.6,'crack'],[9.5,'glass'],[9.7,'shine'],[9.55,'boom'],[10.2,'roar'],[14.4,'shine'],[15.2,'shine'],[16,'whoosh'],...[0,1,2,3,4,5,6,7].map(i=>[16.04+i*.07,'soul']),[16.6,'glass'],[17.3,'slash'],[17.6,'rumble']]);
S(33,[[0,'fly'],[.3,'shine'],[3.4,'shine']]);
S(40,[...[0,1,2,3,4,5,6].map(i=>[.43+i*.84,'anvil']),[1.2,'coin'],[4.2,'coin'],[6.4,'whoosh'],[7,'big'],[10,'shine']]);
S(54,[[4.5,'stamp'],[4.9,'stamp'],[5.72,'badge'],[10.2,'door'],[11.7,'hit']]);
S(71,[[1.6,'goblin'],[2.7,'goblin'],[4.5,'shine'],[7.2,'charge'],[7.7,'boom'],[8.5,'leap'],[8.55,'leap'],[9.15,'big'],[9.17,'slash'],[9.3,'hit'],[9.45,'hit'],[10.7,'whoosh'],[11.2,'big'],[11.25,'shine']]);
EV.sort((a,b)=>a[0]-b[0]);
function cueSound(t){sched=t;freshBus()}
function runSound(t){if(!ac||!bus)return;const to=t+.14;for(const[e,f]of EV){if(e<sched)continue;if(e>=to)break;f(ac.currentTime+Math.max(0,e-t)+.02)}sched=Math.max(sched,to)}
// level check: renders the whole track offline and returns the peak of every second
async function measure(end){const k=[ac,bus,master,noiseBuf];ac=new OfflineAudioContext(1,end*22050,22050);bus=ac.createGain();const c=ac.createDynamicsCompressor(),m=ac.createGain();m.gain.value=.5;bus.connect(m);m.connect(c);c.connect(ac.destination);
  noiseBuf=ac.createBuffer(1,44100,22050);const d=noiseBuf.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  const o=ac;EV.forEach(([e,f])=>f(e+.02));[ac,bus,master,noiseBuf]=k;const b=(await o.startRendering()).getChannelData(0),r=[];for(let s=0;s<end;s++){let p=0;for(let i=s*22050;i<(s+1)*22050;i++)p=Math.max(p,Math.abs(b[i]));r.push(+p.toFixed(2))}return r}
