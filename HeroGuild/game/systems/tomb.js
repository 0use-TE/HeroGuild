// The second chapter, 沉眠墓宫: rooms to walk about in, seen from above and in front (data/tomb.json), the bone centipede (centipede.js), the bone giant (giant.js) and the way up (climb.js).
// Until the chapter is opened it lives in the backstage only and never touches the save. Everything here sleeps unless Tomb.active.
const Tomb={
  PARTS:[['mine','旧矿场'],['centipede','骨蜈蚣','boss'],['palace','沉眠墓宫'],['giant','骷髅巨人','boss'],['climb','向上逃生']],
  /** how wide the light of a soul fire falls */
  RX:70,RZ:33,REVIVE:3,
  part:'',id:'',room:null,S:null,state:{},clears:0,bones:[],solids:[],walls:null,told:new Set,
  get active(){return Studio.on&&!!Studio.scene.tomb&&W.room==='tomb'},
  /** in one of the rooms of a map */
  get deep(){return this.active&&!!this.room},
  get maps(){return DATA.tomb.maps},
  /** a boss of this chapter, or null */
  get lord(){return this.active?({centipede:Centipede,giant:Giant})[this.part]||null:null},
  Z:y=>y-84,Y:z=>z+84,
  // ---- in and out
  play(id){
    if(!Studio.on)return;
    const [part,name]=this.PARTS.find(p=>p[0]===id)||this.PARTS[0];
    Object.assign(Studio.cfg,{what:'tomb',tomb:part});Studio.keep();
    Studio.play({k:'level',tomb:part,title:'第二章　'+name})
  },
  buttons(b){return this.PARTS.map(([id,name],i)=>b(`${i+1} ${name}`,this.active&&this.part===id,()=>this.play(id))).join('')},
  panel(b){const tip={mine:'找路往下走。右上角是走过的房间。',centipede:'土包停下就离开它；红线亮了就跳。它撞上墙会晕。',palace:'砍灭三盏大魂火，王墓的门就开。',giant:'手拍在地上时砍手腕的火。',climb:'只要跑和跳。亮边的是下一块平台。'}[this.part]||'';
    return `<section><h3>第二章　沉眠墓宫</h3><p>${tip}</p><p>${Bind.of('up')} / ${Bind.of('down')} 前后走　${Bind.of('jump')} 跳　${Bind.of('use')} 互动。倒下后从这一间重来。</p>${this.buttons(b)}</section>`},
  dress(C){Studio.dress({...C,rank:C.rank<0?1:C.rank},0)},
  start(C,id){
    this.dress(C);Game.run.idx=0;Game.node=null;Game.boss=null;this.state={};this.bones=[];this.fires=0;
    this.clears=({mine:0,centipede:4,palace:4,giant:8,climb:8})[id]??0;this.go(id)},
  go(part){
    this.part=part;this.room=null;this.walls=null;Studio.scene.tomb=part;Studio.scene.title='第二章　'+this.PARTS.find(p=>p[0]===part)[1];history.replaceState(null,'','#dev/tomb/'+part);
    const M=this.maps[part];if(M)this.enter(M.start,null,M);else({centipede:Centipede,giant:Giant,climb:Climb})[part].start();
    if(!Back.on&&!$('studio').hidden)Studio.panel()},
  /** he went down: the same room once more, with his breath back */
  again(){Object.assign(P,{dead:false,act:null,push:null,dash:null,stun:0,flash:0});P.hp=ST.maxHp;P.cds=[];P.swapCd=0;Studio.over=0;
    if(this.room){const S=this.S;if(!S.cleared)S.wave=0;S.ambush=false;for(const f of S.fires)if(!f.saved)f.out=false,f.hp=2;this.enter(this.id,this.from)}else this.go(this.part)},
  /** an empty stage of this size, everything of the last one put away */
  stage(w,h=180,ground=140,plats=[]){DATA.rooms.tomb={w,h,theme:'set',ground:[[0,w,ground]],platforms:plats};W.load('tomb',false);View.reset();Game.phase='tomb';Game.boss=null;Game.stop=0;UI.target=null;$('banner').className='';UI.fade();this.bones=[];this.solids=[];this.axes=[]},
  /** keys that are down stay down when he walks through a door */
  keeping(fn){const h={...held},d=[...down];fn();Object.assign(held,h);for(const k of d)down.add(k)},
  floor(min,max){View.flat=true;View.min=min;View.max=max;View.open();View.k=1},
  // ---- how strong everybody is: by the fights already won, like the rooms of any other chapter
  balance(){const {mob,boss}=DATA.balance;if(this.lord){const s=this.part==='giant'?boss.final:boss.mid;return{mob:s,boss:s,clearHeal:0}}
    const at=v=>{const x=Math.min(1,this.clears/(DATA.tomb.firstClears-1))*(v.length-1),i=Math.floor(x);return x===i?v[i]:v[i]+(v[i+1]-v[i])*(x-i)};return{mob:{hp:at(mob.hp),damage:at(mob.damage)},boss:null,clearHeal:0}},
  // ---- a room
  enter(id,from,spot){
    if(this.room)this.leave();const R=DATA.tomb.rooms[id];this.from=from;
    const S=this.state[id]||(this.state[id]={wave:0,cleared:!R.waves,open:0,fires:(R.fires||[]).map(([x,y,big])=>({x,z:this.Z(y),big:!!big,hp:2,out:false}))}),fresh=!S.seen;S.seen=true;
    this.keeping(()=>{
      this.stage(R.w);Object.assign(this,{room:R,id,S,pause:.9,fight:!S.cleared,doorT:.35,tipT:0,field:null,gateAt:W.t});
      this.solids=(R.props||[]).filter(([k])=>k!=='dead').map(([k,x,y])=>({x,z:this.Z(y)-2,rx:({cart:17,rocks:13,pillar:11,casket:26})[k],rz:({cart:5,rocks:5,pillar:4,casket:6})[k]}));
      for(const f of S.fires)if(!f.carrier)this.solids.push({x:f.x,z:f.z-2,rx:8,rz:4});
      for(const[x,y]of R.coffins||[])this.solids.push({x,z:this.Z(y)-6,rx:12,rz:9});
      this.axes=(R.axes||[]).map((x,i)=>({x,phase:i*1.25}));
      this.walls=(x,z)=>this.blocked(x,z);
      const D=from&&R.doors[from];let x=160,y=140;
      if(D)[x,y]=({n:[D.at,80],s:[D.at,158],w:[34,D.at],e:[R.w-34,D.at]})[from];else if(spot)x=spot.x,y=spot.y;
      Game.enter(x);P.dz=this.Z(y);P.dir=from==='e'?-1:1;this.floor(-16,86);
      if(R.shop!==undefined)this.shop(R,S);
      if(R.chest&&S.cleared&&!S.paid)this.pay();
      if(S.kept)for(const z of S.kept)W.zones.push(z);if(S.things&&R.shop===undefined)W.things.push(...S.things);S.kept=null;
      this.coffins()});
    Sound.play(R.shop!==undefined?'calm':'field');if(fresh)UI.banner(R.name,R.sub||this.maps[R.map].name);
    this.tip=fresh&&R.tip?R.tip:''},
  /** what is still lying about waits for him */
  leave(){Chest.collect();const S=this.S;S.kept=W.zones.filter(z=>z.heart&&z.t<z.life);S.things=W.things.filter(t=>!t.coffin&&!t.stay)},
  open(d){const D=this.room.doors[d];return !!D&&!this.fight&&(!D.need||(D.need==='fires'?this.fires>=3:!!this.state[D.need]?.cleared))},
  blocked(x,z,r=5){const R=this.room,D=R.doors;
    if(x<20&&!(this.open('w')&&Math.abs(z-this.Z(D.w.at))<17))return true;if(x>R.w-20&&!(this.open('e')&&Math.abs(z-this.Z(D.e.at))<17))return true;
    if(z<View.min||z>View.max)return true;return this.solids.some(s=>Math.abs(x-s.x)<s.rx+r&&Math.abs(z-s.z)<s.rz+3)},
  /** go from where he was to where he wants to be, in short steps, and slide along whatever is in the way */
  slide(o,x0,z0){const x1=o.x,z1=o.dz;if(x1===x0&&z1===z0)return;if(this.walls(x0,z0))return;const n=Math.max(1,Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(z1-z0))/3)),a=(x1-x0)/n,b=(z1-z0)/n;let x=x0,z=z0;
    for(let i=0;i<n;i++){if(a&&!this.walls(x+a,z))x+=a;if(b&&!this.walls(x,z+b))z+=b}o.x=x;o.dz=z;return x!==x1&&Math.abs(x-x1)>.01},
  doors(dt){if((this.doorT-=dt)>0||P.dead)return;const R=this.room,h=a=>Input.held(a),y=this.Y(P.dz);
    for(const d in R.doors){const D=R.doors[d],at=d==='n'?P.dz<=View.min+4&&Math.abs(P.x-D.at)<16&&h('up'):d==='s'?P.dz>=View.max-3&&Math.abs(P.x-D.at)<20&&h('down'):Math.abs(y-D.at)<20&&(d==='w'?P.x<(this.open(d)?12:27)&&h('left'):P.x>R.w-(this.open(d)?12:27)&&h('right'));
      if(!at)continue;if(!this.open(d)){if(!this.fight&&D.say){UI.no(D.say);this.doorT=1.6}return}
      if(D.boss)return this.go(D.to);return this.enter(D.to,({n:'s',s:'n',w:'e',e:'w'})[d])}},
  // ---- the dead who will not stay down
  lit(){return this.S.fires.filter(f=>!f.out&&!(f.big&&this.room.waves?.[0]?.includes('lamper')))},
  shines(x,z){return this.lights().some(f=>((x-f.x)/this.RX)**2+((z-f.z)/this.RZ)**2<1)},
  /** every fire that burns, the carried one among them */
  lights(){const L=this.S.fires.filter(f=>!f.out),b=W.foes.find(e=>e.id==='lamper'&&e.hp>0);if(b)L.push({x:b.x,z:b.dz,big:true,carrier:b});return L},
  spot(far=88){for(let i=0;i<80;i++){const x=rnd(42,this.room.w-42),z=rnd(-4,76);if(Math.hypot(x-P.x,(z-P.dz)*1.6)<far||this.blocked(x,z,10)||W.foes.some(f=>f.hp>0&&Math.abs(f.x-x)<16&&Math.abs(f.dz-z)<9))continue;return[x,z]}return[P.x<this.room.w/2?this.room.w-46:46,40]},
  foe(id,x,z,o={}){const e=spawn(id,x,id==='bat'?100:140,{dz:z,cd:rnd(.6,1.3),...o});View.tag(z,x);return e},
  wave(L){for(const id of L)this.foe(id,...this.spot());Sound.fx('spawn')},
  bury(){for(const f of W.foes)if(f.hp<=0&&!f.buried){f.buried=true;if(f.id==='lamper'){this.douse({x:f.x,z:f.dz,big:true});continue}if(['skel','sksh','skar'].includes(f.id)&&this.shines(f.x,f.dz))this.bones.push({x:f.x,z:f.dz,id:f.id,t:this.REVIVE})}},
  raise(dt){this.bones=this.bones.filter(b=>{if(!this.shines(b.x,b.z)){Feel.bones(b.x,140,8,0);View.tag(b.z,b.x);return false}if((b.t-=dt)>0)return true;const e=this.foe(b.id,b.x,b.z,{rise:.62});e.cryptRevenant=true;e.hp=Math.ceil(e.max*.5);Sound.fx('bones');return false})},
  /** a blade went through here */
  cut(B,z,cast){if(!this.deep)return;for(const f of this.S.fires)if(!f.out&&f.cast!==cast&&Math.abs(f.z-z)<22&&overlap(B,[f.x-10,140-34,f.x+10,142])){f.cast=cast;f.hp--;f.hit=.15;spark(f.x,118,12,['#fbeeff','#c48cff','#8a3ce0'],120,.4);View.tag(f.z,f.x);Sound.fx('hit');if(f.hp<=0){f.out=true;if(f.big||this.S.cleared)f.saved=true;this.douse(f)}}},
  douse(f){Sound.fx('glass');Sound.fx('soul');shake(4);spark(f.x,116,34,['#fbeeff','#c48cff','#8a3ce0','#4a1c86'],170,.8,-60,2);View.tag(f.z,f.x);
    if(!f.big||this.S.counted)return;this.S.counted=true;for(const o of this.S.fires)if(o.big)o.saved=true;this.fires++;if(this.fires>=3){Sound.fx('rumble');UI.toast('三盏大魂火都灭了，王墓的门开了')}else UI.toast(`大魂火灭了，还有 ${3-this.fires} 盏`)},
  // ---- finding the way: how many steps it is to the hero from every tile
  CELL:12,
  way(){const C=this.CELL,w=Math.ceil(this.room.w/C),h=Math.ceil((View.max-View.min)/C),cx=clamp(P.x/C|0,0,w-1),cz=clamp((P.dz-View.min)/C|0,0,h-1),F=this.field;if(F&&F.cx===cx&&F.cz===cz&&F.shut===this.fight)return F;
    const d=new Int16Array(w*h).fill(-1),q=[cz*w+cx];d[q[0]]=0;const free=F&&F.w===w&&F.shut===this.fight?F.free:Array.from({length:w*h},(_,i)=>!this.blocked((i%w+.5)*C,View.min+((i/w|0)+.5)*C,5.5));
    for(let i=0;i<q.length;i++){const c=q[i],x=c%w,z=c/w|0;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Zz=z+b,n=Zz*w+X;if(X<0||Zz<0||X>=w||Zz>=h||d[n]>=0||!free[n])continue;d[n]=d[c]+1;q.push(n)}}
    return this.field={cx,cz,w,h,d,free,shut:this.fight}},
  clear(x,z,X,Zz){const n=Math.ceil(Math.max(Math.abs(X-x),Math.abs(Zz-z))/2);for(let i=1;i<=n;i++)if(this.blocked(lerp(x,X,i/n),lerp(z,Zz,i/n)))return false;return true},
  step1(x,z,X,Zz){if(this.clear(x,z,X,Zz))return[X-x,Zz-z];const F=this.way(),C=this.CELL,cx=clamp(x/C|0,0,F.w-1),cz=clamp((z-View.min)/C|0,0,F.h-1);let best=null,b=1e9;
    // the next tile has to be in reach from where he really stands, not only from the middle of his own
    for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++){const u=cx+i,v=cz+j;if(u<0||v<0||u>=F.w||v>=F.h||F.d[v*F.w+u]<0)continue;const a=(u+.5)*C,q=View.min+(v+.5)*C,l=Math.hypot(a-x,q-z),k=F.d[v*F.w+u]+l/C*.9;if(l>1&&k<b&&this.clear(x,z,a,q)){b=k;best=[a-x,q-z]}}
    return best||[X-x,Zz-z]},
  /** the brains only know left and right; here somebody who is not busy walks to the hero's side instead */
  steer(e,x0,z0,dt){if(e.hp<=0||e.d.boss)return;const busy=e.stun>0||e.act||e.air||e.freeze>0||e.web>0||e.born<.45||e.rise>0||P.dead||Studio.still;if(busy){e.dz=z0;return}
    // the brain has already taken its step to the side; what counts is where he stood
    if(!flies(e)&&e.d.brain!=='archer')e.x=x0;const v=e.d.speed,off=(e.max*7%9)-4;
    if(flies(e)){e.dz=z0+clamp(P.dz-z0,-60*dt,60*dt);return}
    if(e.d.brain==='archer'){e.dz=z0+clamp(P.dz-z0,-44*dt,44*dt);return}
    if(e.id==='lamper'){const far=Math.hypot(x0-P.x,(z0-P.dz)*1.6);if(near(e,23)){e.dz=z0;return}if(far>150){e.x=x0;e.dz=z0;e.vx=0;return}
      if(!e.flee2||(e.fleeT-=dt)<0||Math.hypot(e.flee2[0]-x0,e.flee2[1]-z0)<8){let b=-1;for(let i=0;i<12;i++){const X=rnd(34,this.room.w-34),Zz=rnd(-8,78);if(this.blocked(X,Zz,10))continue;const s=Math.hypot(X-P.x,(Zz-P.dz)*1.6)-.5*Math.hypot(X-x0,Zz-z0)-(this.clear(x0,z0,X,Zz)?0:90);if(s>b||b<0){b=s;e.flee2=[X,Zz]}}e.fleeT=1.1}
      if(!e.flee2)return;return this.move(e,x0,z0,e.flee2[0]-x0,e.flee2[1]-z0,v,dt,sign(e.flee2[0]-x0))}
    if(near(e,e.d.attack.range)){e.x=x0;e.dz=z0+clamp(P.dz-z0,-24*dt,24*dt);return}
    if(e.d.brain==='shield'&&!e.bare&&e.turn>0){e.x=x0;e.dz=z0;return}
    let s=sign(x0-P.x)||1,X=P.x+s*18;let Zz=clamp(P.dz+off,View.min+1,View.max-1);if(this.blocked(X,Zz)){X=P.x-s*18;if(this.blocked(X,Zz)){X=P.x+s*18;Zz=P.dz;if(this.blocked(X,Zz))X=P.x}}
    if(Math.abs(X-x0)<3&&Math.abs(Zz-z0)<3){e.x=x0;e.dz=z0;return}
    // round a corner he first finishes the stretch he has begun, or he would change his mind at every step
    let w=e.goal;if(w&&((w.t-=dt)<0||Math.hypot(w.x-x0,w.z-z0)<1))w=e.goal=null;
    if(!w){const[a,b]=this.step1(x0,z0,X,Zz);if(Math.abs(x0+a-X)+Math.abs(z0+b-Zz)<.01)return this.move(e,x0,z0,a,b,v,dt,sign(P.x-x0));w=e.goal={x:x0+a,z:z0+b,t:.7}}
    this.move(e,x0,z0,w.x-x0,w.z-z0,v,dt,sign(P.x-x0))},
  move(e,x0,z0,dx,dz,v,dt,dir){const l=Math.hypot(dx,dz)||1,s=Math.min(l,v*dt);e.x=x0+dx/l*s;e.dz=z0+dz/l*s*.85;e.dir=dir;e.vx=dir*6;
    for(const f of W.foes)if(f!==e&&f.hp>0&&Math.abs(f.x-e.x)<13&&Math.abs(f.dz-e.dz)<7){const a=sign(e.x-f.x||e.max%2-.5),b=sign(e.dz-f.dz||.5);e.x+=a*14*dt;e.dz+=b*14*dt}},
  // ---- things he can use
  thing(x,z,label,use,o={}){const t={x,y:140,z,r:15,stay:true,label,use,draw(){},at:()=>[x-cam.x,Tomb.Y(z)-cam.y-46],...o};W.things.push(t);return t},
  shop(R,S){const n=R.shop,C=DATA.stages.prices,k=C.rise;if(S.things)W.things=S.things;else{Game.gearSet(150,3,C.gear[n]*k);Tools.put(Tools.any(),236,Math.round(C.tool[n]*k));for(const t of W.things)t.z=56}
    W.things.unshift({x:88,y:140,z:56,r:0,stay:true,draw(){sprite('npc_merchant',(W.t*6|0)%6,88,140)}});this.solids.push({x:88,z:54,rx:8,rz:4})},
  pay(){const S=this.S,[x,y]=this.room.chest;S.paid=true;const z=Chest.put(x,(a,b)=>Chest.spill(a,b,Math.round(rnd(105,135)*(1+ST.gold))));z.dz=this.Z(y)},
  /** the first lid is safe. Greed wakes the watch, and the second time the better part of it */
  coffins(){const R=this.room,S=this.S;(R.coffins||[]).forEach(([x,y],i)=>{S.lids??=[0,0,0];if(S.lids[i])return;
    const t=this.thing(x,this.Z(y)+6,()=>['石棺',S.open?'再拿一份（会惊醒守墓人）':'打开'],()=>{if(this.fight||S.lids[i])return;S.lids[i]=1;t.r=0;W.things=W.things.filter(o=>o!==t);const n=S.open++;Sound.fx('door');shake(3);spark(x,116,14,['#fff2b8','#c98a30','#ffffff'],90,.5);View.tag(this.Z(y),x);
      if(!n){const had=new Set(W.things);Game.gearSet(x,1,0);for(const o of W.things)if(!had.has(o))o.z=56}
      else{const c=Chest.put(x,(a,b)=>Chest.spill(a,b,Math.round(rnd(80,100)*(1+ST.gold))));c.dz=56;c.h=0;UI.toast('他们醒了');this.fight=true;this.gateAt=W.t;S.ambush=true;this.wave([['skel','skel','sksh'],['gske','aske','skel']][n-1])}},{coffin:true})})},
  // ---- one step of the world
  step(dt){
    if(this.lord)return this.lord.step(dt);if(this.part==='climb')return Climb.step(dt);if(!this.room||P.dead)return;
    const R=this.room,S=this.S;for(const e of W.foes)if(e.rise>0)e.rise-=dt;for(const f of S.fires)if(f.hit>0)f.hit-=dt;
    if(this.tip&&(this.tipT+=dt)>1.9){UI.toast(this.tip);this.tip=''}
    this.bury();this.raise(dt);this.swing(dt);this.shots();
    if(this.fight){const busy=W.foes.some(f=>f.hp>0)||this.bones.length;
      if(S.ambush){if(!busy){S.ambush=false;this.won()}}
      else if(this.pause>0){if((this.pause-=dt)<=0)this.wave(R.waves[S.wave++])}
      else if(!busy){if(S.wave<R.waves.length)this.pause=.7;else{S.cleared=true;this.clears++;this.won();if(R.chest)this.pay()}}}
    this.doors(dt)},
  won(){this.fight=false;this.gateAt=W.t;Sound.fx('door');Sound.fx('win')},
  /** the axes swing from wall to wall across the corridor; they do not care whom they meet */
  swing(dt){for(const a of this.axes){a.phase+=dt*2.05;const s=Math.sin(a.phase),pass=Math.floor(a.phase/Math.PI+.5);a.z=35+56*s;a.high=26*s*s;if(a.pass!==pass){a.pass=pass;a.hit=new Set;Sound.fx('swing')}
      if(a.high>20)continue;const on=o=>Math.abs(o.x-a.x)<17&&Math.abs(o.dz-a.z)<9&&o.y>140-34;
      if(!a.hit.has(P)&&on(P)){a.hit.add(P);hurtHero(8,sign(P.x-a.x)||1,null)}
      for(const f of W.foes)if(f.hp>0&&!a.hit.has(f)&&on(f)){a.hit.add(f);hurtFoe(f,36,{by:'left',brk:8,kb:150,dir:sign(f.x-a.x)||1});View.tag(f.dz,f.x);Sound.fx('slash')}}},
  shots(){for(const s of W.shots)if(s.dz!==undefined&&this.solids.some(o=>Math.abs(s.x-o.x)<o.rx&&Math.abs(s.dz-o.z)<o.rz+2)){s.life=0;spark(s.x,s.y,5,['#ffffff','#8482a4'],70,.25);View.tag(s.dz,s.x)}const b=P.blade;if(b&&b.st==='out'&&b.dz!==undefined&&this.solids.some(o=>Math.abs(b.x-o.x)<o.rx+4&&Math.abs(b.dz-o.z)<o.rz+2))b.far=b.gone;
    if(b)this.cut([b.x-b.e.r,b.y-b.e.r,b.x+b.e.r,b.y+b.e.r],b.dz??P.dz,b.st==='stay'?Math.floor(b.t/.4)+'s':b.st);for(const s of W.shots)if(s.team==='hero')this.cut(shotBox(s),s.dz??P.dz,s)},
  /** a lord of this chapter goes down his own way */
  slain(e){this.lord?.slain(e)},
  end(){Studio.end(true)},
  // ---- drawing
  cell(k,w,h,i,x,y,cols=8){g.drawImage(IMG[k],i%cols*w,(i/cols|0)*h,w,h,Math.round(x),Math.round(y),w,h)},
  pool(){if(this.poolIm)return this.poolIm;const w=this.RX*2+2,h=this.RZ*2+2,c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){const a=(i-this.RX)/this.RX,b=(j-this.RZ)/this.RZ,r=Math.hypot(a,b);if(r>1)continue;const rim=r>1-1.5/(Math.abs(a)>Math.abs(b)?this.RX:this.RZ);if(rim){if(((Math.atan2(b,a)*57.3+360)%15)<10){x.fillStyle='rgba(190,130,255,.85)';x.fillRect(i,j,1,1)}}else{x.fillStyle=`rgba(138,60,224,${.14+.09*Math.floor((1-r)*4)})`;x.fillRect(i,j,1,1)}}return this.poolIm=c},
  draw(){
    g.save();g.translate(-cam.x,-cam.y);g.nudge(-cam.fx,-cam.fy);
    if(this.lord)return this.lord.draw();if(this.part==='climb')return Climb.draw();if(!this.room)return;
    const R=this.room,S=this.S,t=W.t;g.drawImage(IMG['tb_'+this.id],0,0);
    if(R.king){const x=R.doors.n.at;if(this.open('n')){g.fillStyle='#07060e';for(let y=12;y<64;y++){const w=y<32?Math.round(27*Math.sqrt(1-((32-y)/22)**2))||0:27;g.fillRect(x-w,y,w*2+1,1)}g.fillStyle='#3c1a70';g.fillRect(x-20,58,41,4)}
      [[-21,12],[0,5],[21,12]].forEach(([a,b],i)=>{if(i<this.fires){View.disc(x+a,b,7,7,'#60e0d0',.25);View.disc(x+a,b,2,2,'#8affea')}})}
    for(const d of['n','w','e'])if(R.doors[d]&&!(d==='n'&&R.king)){const D=R.doors[d],u=clamp((t-this.gateAt)*3,0,1),k=this.open(d)?1-u:1;if(k<=0)continue;if(d==='n')g.drawImage(IMG.tb_gn,0,0,44,Math.max(1,Math.round(42*k)),D.at-22,22,44,Math.max(1,Math.round(42*k)));else{const h=Math.max(1,Math.round(48*k));g.drawImage(IMG.tb_ge,0,0,10,h,d==='w'?8:R.w-18,D.at-24,10,h)}}
    for(const f of this.lights()){const y=this.Y(f.z);g.drawImage(this.pool(),Math.round(f.x-this.RX-1),Math.round(y-this.RZ-1))}
    for(const a of this.axes){const y0=66,y1=170;for(let y=y0;y<y1;y+=5){g.fillStyle=Math.abs(this.Y(a.z)-y)<16?'#ff6a4a':'#8c2a3a';g.fillRect(a.x-1,y,2,3)}}
    for(const b of this.bones){const x=Math.round(b.x),y=Math.round(this.Y(b.z));View.disc(x,y,9,3,'#4a1c86',.5);for(let i=0;i<6;i++){g.fillStyle='#0e0a14';g.fillRect(x-9+i*3,y-3-i%3,5,4);g.fillStyle=i%2?'#d9d1c2':'#b9b0a8';g.fillRect(x-8+i*3,y-2-i%3,3,2)}g.fillStyle='#0e0a14';g.fillRect(x-9,y-12,18,4);g.fillStyle='#4a2c6e';g.fillRect(x-8,y-11,16,2);g.fillStyle='#e0a0ff';g.fillRect(x-8,y-11,Math.round(16*(1-b.t/this.REVIVE)),2)}},
  /** whatever stands on the floor, to be sorted with the people: [depth, x, picture] */
  layers(L){
    if(this.lord)return this.lord.layers?.(L);const R=this.room;if(!R)return;const S=this.S,t=W.t,put=(k,x,y,w,h)=>L.push([this.Z(y),x,()=>g.drawImage(IMG[k],x-(w>>1),144-h)]);
    for(const[k,x,y]of R.props||[]){const im=IMG['tp_'+k];put('tp_'+k,x,y,im.width,im.height)}
    (R.coffins||[]).forEach(([x,y],i)=>L.push([this.Z(y),x,()=>this.cell('tp_coffin'+i,48,42,S.lids?.[i]?1:0,x-18,103)]));
    for(const f of S.fires)L.push([f.z,f.x,()=>{g.drawImage(IMG.tp_brazier,f.x-13,122);if(f.out){for(let i=0;i<4;i++){const u=(t*.4+i/4)%1;g.globalAlpha=.5*(1-u);g.fillStyle='#8482a4';g.fillRect(Math.round(f.x+Math.sin(i*2+u*5)*3),Math.round(124-u*22),2,1)}g.globalAlpha=1;return}const n=(t*9+f.x|0)%6,z=f.hp<2||f.hit>0;if(f.big&&!z)this.cell('tb_flame2',44,58,n,f.x-22,72);else this.cell('tb_flame',32,42,n,f.x-16,87)}]);
    const b=W.foes.find(e=>e.id==='lamper'&&e.hp>0);if(b)L.push([b.dz+.1,b.x,()=>{const x=b.x-b.dir*6,y=b.y;g.fillStyle='#0e0a14';g.fillRect(Math.round(x)-1,y-34,3,30);g.fillStyle='#74402f';g.fillRect(Math.round(x),y-33,1,28);this.cell('tb_flame2',44,58,(t*9|0)%6,x-22,y-84)}]);
    for(const a of this.axes)if(a.z!==undefined)L.push([a.z,a.x,()=>{const y=140-a.high,top=140-this.Y(a.z)-8;for(let Y=top;Y<y-38;Y+=6){g.fillStyle='#0e0a14';g.fillRect(a.x-2,Math.round(Y),5,6);g.fillStyle='#958079';g.fillRect(a.x-1,Math.round(Y),2,4)}g.fillStyle='rgba(10,6,16,.45)';g.fillRect(a.x-16,139,32,3);g.drawImage(IMG.tb_axe,a.x-26,Math.round(y)-40)}]);
    this.goods(L);
    if(R.doors.s){const D=R.doors.s,u=clamp((t-this.gateAt)*3,0,1),k=this.open('s')?1-u:1;if(k>0)L.push([90,D.at,()=>g.drawImage(IMG.tb_gs,0,0,45,Math.max(1,Math.round(13*k)),D.at-22,124,45,Math.max(1,Math.round(13*k)))]);else L.push([90,D.at,()=>{for(let i=-1;i<=1;i++){g.fillStyle='#ffe8a0';g.globalAlpha=.4+.3*Math.sin(t*5);g.fillRect(D.at+i*8-1,128+(i?0:2),3,2);g.globalAlpha=1}}])}},
  /** what can be picked up or used, only from close by */
  goods(L){for(const o of W.things){const z=o.z??56;L.push([z,o.x,()=>{o.R??=o.r;o.r=o.R;if(o.coffin){if((W.t*2|0)%2){g.fillStyle='#ffe48c';g.fillRect(o.x-1,96,2,2)}}else o.draw();if(Math.abs(z-P.dz)>16)o.r=0}])}},
  status(){if(this.part==='climb')return Climb.status();if(this.lord)return '';const n=this.PARTS.find(p=>p[0]===this.part)?.[1]||'',R=this.room;return`<strong class="cryptTask">${n}${R?'　·　'+R.name:''}${this.part==='palace'?`　·　魂火 ${this.fires}/3`:''}</strong>`},
  /** the rooms he has walked through, the doors he has only seen, and himself */
  map(e){const on=!!this.room;if(e.hidden===on)e.hidden=!on;if(!on)return;const all=DATA.tomb.rooms,L=Object.keys(all).filter(k=>all[k].map===this.room.map),K=12,H=9,X0=Math.min(...L.map(k=>all[k].at[0])),Y0=Math.min(...L.map(k=>all[k].at[1])),cols=Math.max(...L.map(k=>all[k].at[0]))-X0+1,rows=Math.max(...L.map(k=>all[k].at[1]))-Y0+1,w=cols*(K+4)+5,h=rows*(H+4)+5,lit=(W.t*2|0)%2;
    const key=[this.id,this.fight,lit,this.fires,L.map(k=>this.state[k]?(this.state[k].cleared?2:1):0)].join();if(this.mapKey===key&&e.width===w)return;this.mapKey=key;if(e.width!==w||e.height!==h){e.width=w;e.height=h;e.style.width=`calc(var(--p)*${w})`;e.style.height=`calc(var(--p)*${h})`}
    const x=e.getContext('2d'),R=(c,a,b,m,n)=>{x.fillStyle=c;x.fillRect(a,b,m,n)},at=k=>[(all[k].at[0]-X0)*(K+4)+4,(all[k].at[1]-Y0)*(H+4)+4];x.clearRect(0,0,w,h);R('rgba(14,10,20,.8)',0,0,w,h);const seen=k=>!!this.state[k],known=k=>seen(k)||Object.values(all[k].doors).some(d=>all[d.to]&&seen(d.to));
    for(const k of L)if(seen(k))for(const d in all[k].doors){const[a,b]=at(k),D=all[k].doors[d],c=D.boss?'#ff6a4a':this.id===k||!D.need||(D.need==='fires'?this.fires>=3:this.state[D.need]?.cleared)?'#b8aec8':'#8c4a3a';({n:()=>R(c,a+5,b-4,2,4),s:()=>R(c,a+5,b+H,2,4),w:()=>R(c,a-4,b+3,4,2),e:()=>R(c,a+K,b+3,4,2)})[d]()}
    for(const k of L)if(known(k)){const[a,b]=at(k),r=all[k],s=seen(k);R(s?'#8c8498':'#3c364c',a,b,K,H);R(s?'#4c4662':'#1e1c2c',a+1,b+1,K-2,H-2);if(s&&r.shop!==undefined)R('#ffd860',a+4,b+3,4,3);if(s&&(r.fires?.some(f=>f[2])&&!this.state[k].fires.every(f=>!f.big||f.out)||r.waves?.[0].includes('lamper')&&!this.state[k].cleared))R('#c48cff',a+5,b+2,2,4)}
    const[a,b]=at(this.id);if(lit)R('#ffffff',a+4,b+3,4,3)}
};
// ---- the parts of the game that need to know about it, wrapped so that everywhere else runs exactly the code it always ran
{const hero=stepHero,foes=stepFoes,hit=FXS.hit,chop=FXS.chop,now=Balance.current,killed=Game.killed,foe=drawFoe,reset=View.reset,scale=View.scale;
  View.reset=function(a){View.flat=false;View.min=7;View.max=58;return reset.call(View,a)};
  View.scale=d=>View.flat?1:scale.call(View,d);
  stepHero=dt=>{if(!Tomb.active||!Tomb.walls)return hero(dt);const x=P.x,z=P.dz;hero(dt);if(!P.dead)Tomb.slide(P,x,z)};
  stepFoes=dt=>{if(!Tomb.deep)return foes(dt);const at=new Map(W.foes.map(e=>[e,[e.x,e.dz]]));foes(dt);for(const e of W.foes){const o=at.get(e);if(!o)continue;Tomb.steer(e,...o,dt);if(flies(e)){e.x=clamp(e.x,24,W.w-24);continue}if(Tomb.slide(e,...o)&&e.air)e.wall=true}};
  FXS.hit=(p,e,k)=>{if(Tomb.deep)Tomb.cut(boxOf(p,e.box),p.dz,p.act);return hit(p,e,k)};
  FXS.chop=(p,...a)=>{if(Tomb.deep)Tomb.cut([p.x-24,p.y-26,p.x+24,p.y+4],p.dz,p.act);return chop(p,...a)};
  Balance.current=()=>Tomb.active?Tomb.balance():now.call(Balance);
  Game.killed=function(e){return Tomb.active&&e.d.boss?Tomb.slain(e):killed.call(Game,e)};
  BRAIN.lamper=e=>{e.vx=0;e.dir=sign(P.x-e.x);if(near(e,23)&&e.cd<=0&&!Feel.waits())startAttack(e)};
  drawFoe=e=>{if(e.d.self&&Tomb.active)return;if(e.rise>0&&e.hp>0&&IMG.skel_rise)return sprite('skel_rise',Math.min(4,(1-e.rise/.62)*5|0),e.x,e.y-1,{flip:e.dir<0});foe(e)}}
