// Recorded music and effects (made by HeroGuild/music, kept in game/audio). Effects answer to the same names as the opening's little synth did,
// so FX.boom(when) still works everywhere; the music listens to the game: danger brings in a second layer, heavy blows push it down for a moment.
const NEAR={swing:.07,hit:.06,slash:.05,jump:.05,land:.07,dash:.05,blip:.12,move:.06,splat:.07,coin:.04,bow:.05,puff:.08,goblin:.1,leap:.08,hurt:.05,spawn:.12,bones:.12,armor:.06};   // how much the pitch may wander, so repeats never sound copied
// Only gameplay rotates takes. The sound browser always plays its selected recording.
const FX_TAKES={bow:['bow','bow2','bow3'],swing:['swing','swing2','swing3'],hit:['hit','hit2','hit3'],armor:['armor','armor2'],parry:['parry','parry2']};
const FX_GAP={bones:.24,spawn:.16,hit:.035,armor:.045,parry:.055,swing:.035,bow:.03};
const DUCK={big:[.35,1.1],boom:[.6,.5],roar:[.5,1.2],parry:[.5,.5],hurt:[.6,.35],glass:[.65,.5],title:[.85,.5],die:[.0,5],win:[.3,3.2],clear:[.55,1.3],badge:[.5,1.4]};      // how far the music steps back, and for how long
for(const n in AUDIO.at.sfx)FX[n]=(w,v=1,out=bus,group=n)=>{
  const b=Sound.buf.sfx;if(!b||!out)return;
  const [a,d]=AUDIO.at.sfx[n],s=ac.createBufferSource(),e=ac.createGain(),live=out===bus,q=live?NEAR[group]||0:0;
  s.buffer=b;s.playbackRate.value=1+(Math.random()*2-1)*q;
  e.gain.value=v*(live?Sound.sv:1)*(1-Math.random()*q*2);
  s.connect(e);e.connect(out);s.start(w,a+Sound.late,d);
  const k=DUCK[group];if(live&&k)Sound.duck(w,...k);return s
};
// A short mallet strike with the lower resonance of the drum head.
FX.warDrum=(w,v=1,out=bus)=>{
  const body=(start,gain)=>{
    const o=ac.createOscillator(),v=ac.createGain();
    o.frequency.setValueAtTime(170,start);o.frequency.exponentialRampToValueAtTime(66,start+.055);
    o.frequency.exponentialRampToValueAtTime(48,start+.42);
    v.gain.setValueAtTime(.0001,start);v.gain.linearRampToValueAtTime(gain*(out===bus?Sound.sv:1),start+.005);
    v.gain.exponentialRampToValueAtTime(.0001,start+.52);
    o.connect(v);v.connect(out);o.start(start);o.stop(start+.53);return o
  };
  body(w,.68*v);const tail=body(w+.14,.29*v);FX.hit(w,.38*v,out);if(out===bus)Sound.duck(w,.6,.45);return tail
};
const LAYER={field:'field2',boss:'boss2'},ALIAS={calm:'town'},SOLO={field:1.7,title:1.35,'Boss-Frenzy-Clean':10**(2/20)};   // SOLO: how loud the first layer is while it plays alone
const Sound={sv:1,song:null,buf:{},late:0,now:null,level:0,muff:0,
  start(){audioOn();if(!ac)return;if(ac.state==='suspended')ac.resume();
    if(!this.mus){const c=ac.createDynamicsCompressor();c.threshold.value=-5;c.knee.value=4;c.ratio.value=14;c.attack.value=.002;c.release.value=.16;master.disconnect();master.connect(c);c.connect(ac.destination);   // only a ceiling: an orchestra needs its quiet
      this.mus=ac.createGain();this.lp=ac.createBiquadFilter();this.lp.type='lowpass';this.lp.frequency.value=20000;this.lp.Q.value=.3;this.push=ac.createGain();this.mus.gain.value=Opt.get('mus')*.1;this.mus.connect(this.lp);this.lp.connect(this.push);this.push.connect(master);
      this.load('sfx').then(b=>{const x=b.getChannelData(0),n=Math.min(x.length,b.sampleRate*.45|0);let i=0;while(i<n&&Math.abs(x[i])<.4)i++;this.late=i<n?i/b.sampleRate-.1:0})}
    if(!bus)freshBus();this.mute(Save.data.muted);
    // what was asked for before the page was touched could not sound yet: now it can
    if(this.song&&this.song!=='film'&&!this.now)this.begin(this.song,.4)},
  // music is unpacked at 32 kHz: nothing audible is lost (the files are 96 kbit) and it takes a third less memory. Effects keep their own rate, their marks are exact
  desk(n){if(n==='sfx')return ac;try{return this.off=this.off||new(window.OfflineAudioContext||window.webkitOfflineAudioContext)(2,1,32000)}catch{return ac}},
  load(n){this.wait=this.wait||{};return this.wait[n]=this.wait[n]||this.desk(n).decodeAudioData(Uint8Array.from(atob(AUDIO.mp3[n]),c=>c.charCodeAt(0)).buffer).then(b=>this.buf[n]=b).catch(e=>{console.error('audio '+n,e);throw e})},
  lastFx:{},lastTake:{},
  fx(n){
    if(this.preview||Entry.on||Game.silent||!ac||ac.state!=='running'||!bus||!FX[n])return;
    if(n==='win'&&Game.phase!=='won'&&!(Game.mode==='run'&&Game.node&&Game.node.type==='boss'))n='clear';
    const t=ac.currentTime,group=n,takes=FX_TAKES[n];
    if(FX_GAP[n]){
      if(t-this.lastFx[n]<FX_GAP[n])return;
      this.lastFx[n]=t
    }
    if(takes){
      const last=this.lastTake[n],i=last===undefined?Math.floor(Math.random()*takes.length):(last+1+Math.floor(Math.random()*(takes.length-1)))%takes.length;
      this.lastTake[n]=i;n=takes[i]
    }
    FX[n](t+.003,1,bus,group)
  },
  // Disconnect any fading tracks and queued effects before the entrance cue starts.
  entrance(song){
    if(this.mus){
      bus?.disconnect();freshBus();
      const level=this.mus.gain.value;
      this.mus.disconnect();this.mus=ac.createGain();this.mus.gain.value=level;this.mus.connect(this.lp);
      this.push.gain.cancelScheduledValues(ac.currentTime);this.push.gain.value=1
    }
    // Without an unlocked audio context, run the silent animation and never start a late cue.
    if(!song||!ac){this.play(null,0);return null}
    const ready=this.play(song,0);
    if(!ready)return null;
    const cue={pending:true};
    ready.then(()=>{
      const o=this.now;
      if(o?.n===song){
        cue.duration=o.src[0][0].buffer.duration;
        cue.time=()=>(o.paused??ac.currentTime)-o.t0
      }
      cue.pending=false
    });
    return cue
  },
  mute(m){muted=m;if(master)master.gain.value=m||this.preview?0:.9},
  duck(w,to,len){if(!this.push)return;const p=this.push.gain;p.cancelScheduledValues(w);p.setTargetAtTime(to,w,.03);p.setTargetAtTime(1,w+len*.45,len*.35)},
  // ---- music
  drop(fade){const o=this.now;this.now=null;if(!o)return;const t=ac.currentTime;for(const[s,e]of o.src){const off=()=>{s.onended=null;s.disconnect();e.disconnect()};if(!fade||ac.state!=='running'){try{s.stop()}catch{}off();continue}   // a sleeping context never reaches the end of a fade, and would hold on to the whole piece
      s.onended=off;e.gain.cancelScheduledValues(t);e.gain.setTargetAtTime(0,t,fade/3);s.stop(t+fade*2+.1)}},
  /** name, or null for silence; `fade` in seconds */
  play(n,fade=1.4,from=0){n=this.preview?null:ALIAS[n]||n;if(this.song===n)return;this.song=n;if(!ac)return;this.drop(fade);if(n&&n!=='film')return this.begin(n,fade,from)},
  async begin(n,fade,from=0){const L=[n,LAYER[n]].filter(Boolean),old=this.now;try{await Promise.all(L.map(k=>this.load(k)))}catch(e){return}if(this.song!==n||this.now&&this.now!==old)return;
    const w=ac.currentTime+.05,[a,z]=AUDIO.at[n]||[0,0];this.level=0;this.now={n,t0:w-from,src:L.map((k,i)=>{const s=ac.createBufferSource(),e=ac.createGain();s.buffer=this.buf[k];if(z&&n!=='film'){s.loop=true;s.loopStart=a;s.loopEnd=z}e.gain.value=0;if(!i){const v=SOLO[n]||1;if(fade)e.gain.setTargetAtTime(v,w,fade/3);else e.gain.value=v}s.connect(e);e.connect(this.mus);s.start(w,a+from);return[s,e]})};
    // while he strolls about the hall the fights' music is made ready, one piece after another
    if((n==='tavern'||n==='town')&&!this.ahead){this.ahead=true;(async()=>{for(const k of['town','field','field2','boss','boss2'])try{await this.load(k)}catch(e){}})()}
    for(const k of['title','film'])if(this.buf[k]&&!L.includes(k)){delete this.buf[k];delete this.wait[k]}},                 // what a chapter needs is unpacked once and kept: doing it at every door cost a hitch and, piece by piece, the memory of the whole tab. Only the opening's two are let go
  /** the opening's score, held to the picture at second t */
  film(t){if(!ac||ac.state!=='running'||Game.silent)return;if(this.song!=='film'){this.play('film',.3);this.busy=false}if(bus)bus.gain.value=.7;const o=this.now;if(o&&o.n==='film'&&Math.abs(ac.currentTime-o.t0-t)<.15)return;if(this.busy)return;this.busy=true;if(o)this.drop(.15);this.load('film').then(()=>{const f=Opening.mode==='film'?Opening.t:Opening.mode==='bridge'?FILM_CUT+Title.m+BRIDGE:-1;if(f>=0&&this.song==='film')return this.begin('film',.12,f+.05)}).finally(()=>this.busy=false)},
  /** once a frame: how dangerous is it? */
  step(){if(!ac||!this.mus||Game.silent)return;const t=ac.currentTime,run=Game.mode==='run',o=this.now;
    // A pause menu (including focus loss) must freeze both the cue and its clock.
    if(Entry.on&&o&&o.n===Entry.song){
      const rate=o.src[0][0].playbackRate;
      if(UI.modal&&o.paused==null){o.paused=Math.max(t,o.t0);rate.value=0}
      if(!UI.modal&&o.paused!=null){o.t0+=Math.max(0,t-o.paused);delete o.paused;rate.value=1}
    }
    if(this.song==='boss'&&Game.phase==='clear')this.play('field',3);
    if(o&&o.src[1]){const B=Game.boss,hot=o.n==='boss'?!!(B&&B.hp>0&&B.hp<B.max*.55):run&&Game.phase==='fight'&&!P.dead;if(hot)this.hot=t;const v=hot||t-(this.hot||-9)<1.2?1:0;if(v!==this.level){this.level=v;if(SOLO[o.n])o.src[0][1].gain.setTargetAtTime(v?1:SOLO[o.n],t,.6);o.src[1][1].gain.setTargetAtTime(v,t,v?.35:1.1)}}
    const f=UI.modal==='pause'?520:run&&P.hp>0&&P.hp<ST.maxHp*.3?1500:20000;if(f!==this.muff){this.muff=f;this.lp.frequency.setTargetAtTime(f,t,.18)}}};
// moving through a menu clicks softly; opening one does not
document.addEventListener('focusin',e=>{const b=e.target,a=e.relatedTarget;if(b.tagName==='BUTTON'&&b.dataset.p!=='audio'&&a&&a.tagName==='BUTTON'&&a!==b)Sound.fx('move')});
// the game stands still in a hidden tab, so the sound does too
document.addEventListener('visibilitychange',()=>{if(!ac)return;if(document.hidden)ac.suspend();else ac.resume()});
