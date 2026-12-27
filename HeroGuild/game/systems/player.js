// The hero: movement, combo, dash, skills, swapping spirits.
const P={x:40,y:100,vx:0,vy:0,hw:5,dir:1,on:null,hp:100,act:null,push:null,buffs:[],inv:0,dash:null,charges:2,recharge:0,air:1,coyote:0,step:0,comboT:0,cds:[],swapCd:0,flash:0,shield:0,anim:0,spirits:[],cur:0,dead:false,
  wardT:0,spirit(){return this.spirits[this.cur]},box(){return[this.x-5,this.y-17,this.x+5,this.y]}};
// Test values belong to a single practice run. Other runs always use these defaults.
const HERO_BASE=Object.freeze({
  charges:2,recharge:.9,dashSpeed:285,duration:.2,inv:.18,
  jump:268,airJump:240,air:1,swapTime:12,swapInv:.35,
  health:Balance.hero.health,hitInv:Balance.hero.hitInv,attack:0,crit:5,critDamage:150,def:0,breakPower:0,cd:0,
  comboSpeed:100,skillPower:100
});
const heroSpeed=()=>(ST.base.heroes?.[P.spirit().id]?.speed??SP(P.spirit().id).speed)*(1+ST.speed)*(P.spirit().id==='lancer'?Lancer.speed():1);
const skillTime=(i,s)=>ST.base.heroes?.[P.spirit().id]?.['cd'+i]??s.cd;
/** everything that adds to the hero, in one place: what he has drunk at the alchemist's for good, and for this outing his card, his meal and what he wears.
 *  atk, crit, def, speed, cd, gold and heal are shares; hp, swap (seconds), clear (life after a room) and brk are amounts */
function statsOf(gear){const R=Game.run,G=gear??R?.gear??[],base=R?.tuning||HERO_BASE,
  S={atk:base.attack/100,hp:0,crit:base.crit/100,def:base.def/100,speed:0,cd:base.cd/100,swap:0,gold:0,heal:0,clear:0,brk:base.breakPower/100,revive:0,tool:0},copies={},count=id=>copies[id]||0,add=(o,k=1)=>{for(const i in o||{})S[i]+=o[i]*k};
  for(const b of DATA.town.brews){const l=Save.data.brew[b.id]||0;add(b.each,l);if(l>=DATA.town.brewCost.length)add(b.top)}
  if(R){S.hp+=R.toolHp||0;if(!Tarot.mute){add(R.card&&R.card.stat);if(Tarot.is('wheel'))add(R.turn&&R.turn.stat)}if(R.meal)S.hp+=DATA.town.meal.hp;const T=R.tool&&TOOL(R.tool.id);if(T)add(T.stat)}
  for(const id of G){copies[id]=count(id)+1;add(ITEM(id).stat)}
  return{...S,base,def:Math.min(Balance.hero.defenceLimit,S.def),cd:Math.min(.5,S.cd),count,has:id=>count(id)>0,maxHp:Math.max(20,base.health+Save.data.rank*Balance.hero.hpPerRank+S.hp),dashes:base.charges+count('snowboot')}}
/** what one blow is multiplied by, and whether it was a lucky one */
function hitPower(e,by,dir){let k=1+ST.atk+Relic.power(e,by,dir)+Tarot.power(e,by),c=Tarot.crit(by,Math.random()<ST.crit);if(e.d.boss&&e.hp<e.max*.3&&ST.has('axe'))k+=.2*ST.count('axe');if(P.hp<ST.maxHp*.5&&ST.has('mask'))k+=.25*ST.count('mask');if(by==='skill'||by===MARK)k*=ST.base.skillPower/100;return[c?k*(ST.base.critDamage/100):k,c]}
/** what the things he wears do to somebody he has just hit */
function onHit(e,by){if(e.hp<=0||e.d.dummy)return;Relic.hit(e,by===MARK?'skill':by);const sk=by==='skill'||by===MARK;if(sk&&ST.has('tinder'))e.burn=3*ST.count('tinder');if(ST.has('thunder')&&by&&by!=='left')Charm.thunder(e,by);if(ST.has('frostcore')&&!(P.core>W.t)&&by){P.core=W.t+5/ST.count('frostcore');chill(e,1.4)}}
const ITEM=id=>DATA.items.items.find(i=>i.id===id);let ST=null;
const refresh=()=>{const was=ST?ST.maxHp:0;ST=statsOf();if(was&&ST.maxHp>was)P.hp+=ST.maxHp-was;P.hp=Math.min(P.hp,ST.maxHp)};
function healHero(n){const b=P.hp;n*=1+ST.heal;Tarot.healed(n);P.hp=Math.min(ST.maxHp,P.hp+n);if(P.hp>b){number(P.x,P.y-26,'+'+Math.round(P.hp-b),'#80e890');spark(P.x,P.y-8,5,'#80e890',40,.5,-60)}}
/** returns true if the blow landed */
function hurtHero(n,dir,src){
  if(P.inv>0&&P.dash&&!P.dash.ram)Town.learn('dash');if(P.dead||P.inv>0)return false;
  const guard=P.act?.guard!==undefined&&dir!==P.dir?P.act.aegis:null;
  if(guard&&P.act.guard<=guard.window+1e-8){Templar.parry(guard,src);return false}
  if(Game.god)return false;
  if(P.wardT>0){Templar.absorb();return false}
  if(Tools.block())return false;
  if(ST.has('guard')&&P.shield<=0){P.shield=12/ST.count('guard');P.inv=.6;Relic.show('fx_ward',7,P.x,P.y-17,55,{on:P,dy:-17});spark(P.x,P.y-10,14,['#c4e8ff','#6cb4f4'],110);Sound.fx('parry');return false}
  n=Balance.incoming(n,Balance.current(),src,ST.def,ST.has('stoneboot')&&P.on&&!P.dash&&Math.abs(P.vx)<5?.8**ST.count('stoneboot'):1);
  if(guard)n=Math.max(1,Math.round(n*(1-guard.reduce)));
  if(P.dash?.ram)P.dash=null;
  if(W.room==='yard')n=Math.min(n,Math.ceil(P.hp)-1);P.hp-=n;Game.stat.hurt=(Game.stat.hurt||0)+n;P.inv=ST.base.hitInv+.5*ST.count('bandage');
  const hitY=P.y-26;
  if(guard){Templar.gain();Templar.block();number(P.x,hitY,n,'#ffdb70')}
  else{P.flash=.12;number(P.x,hitY,n,'#ff7070');shake(4);Game.stop=.06;Sound.fx('hurt');UI.hurt()}
  if(P.hp<=0&&Relic.saved())return true;
  if(P.hp<=0&&ST.revive&&!Game.run.risen){Game.run.risen=true;P.hp=Math.round(ST.maxHp*.4);endAct(true);P.inv=2.6;P.push=null;P.stun=0;Game.stop=.2;shake(6);spark(P.x,P.y-10,50,['#90dcff','#ffffff','#4a9cf0'],170,.8,0,2);Sound.fx('shine');UI.toast('星尘盐让你又站了起来');return true}
  if(P.hp<=0&&Tarot.rise())return true;
  if(P.hp<=0){P.hp=0;endAct(true);P.dead=true;P.anim=0;P.vx=0;Sound.fx('die');Game.died();return true}
  // Read the direct hit before retaliation can interrupt the attacker.
  const launch=src?.act?.m?.launch;
  Tarot.hurt();
  if(ST.has('thorn')){blast(P.x,P.y-9,42,16*ST.count('thorn'),{kb:130});Relic.show('fx_thorns',7,P.x,P.y-9,50,{ay:50});spark(P.x,P.y-9,12,['#b8e070','#6cb04c'],150,.3)}if(ST.has('frostmail')){Relic.rime(P.x,under(P.x,P.y),true);Sound.fx('glass')}if(ST.has('frostmail'))for(const f of W.foes)if(f.hp>0&&Math.hypot(f.x-P.x,f.y-P.y)<52+f.d.body[2])chill(f,1.5*ST.count('frostmail'));
  if(!P.act||P.act.kind==='combo'||drawing()){
    endAct(true);
    if(launch){
      P.on=null;P.coyote=0;P.vy=launch.vy;
      P.push={vx:dir*launch.vx,t:launch.stun,showHit:true};P.stun=launch.stun;
    }else{P.push={vx:dir*130,t:.12};P.stun=.18}
  }
  return true
}
const actShift=()=>P.act&&P.act.def.shift?DATA.shift[P.act.def.anim][P.act.def.frames[P.act.i]]*P.dir:0;
function endAct(cut){if(!P.act)return;const s=actShift();P.act=null;if(s){const d=sign(s);for(let i=0;i<Math.abs(s);i+=2){const nx=clamp(P.x+d*2,P.hw,W.w-P.hw);if(W.groundAt(nx+d*4)<P.y-3)break;P.x=nx}}}
// The ward and queued actions end with the active hero. Light stays on the spirit.
function endSpirit(){endAct();P.chain=P.home=null;P.wardT=0;P.stride=-1}
function begin(def,kind){endAct();P.act={def,kind,i:0,t:0,fresh:true};if(P.spirit().id==='lancer')Lancer.prepare(P.act);if(def.aim&&!View.on)P.act.aim=aimed();P.dash=null}
const msOf=d=>Array.isArray(d.ms)?d.ms:d.frames.map(()=>d.ms);
/** what potions add to every blow */
const powerUp=()=>1+P.buffs.reduce((s,b)=>s+(b.stat==='attack'?b.add:0),0)+(P.hunt&&P.hunt.t>0?P.hunt.n*.06:0);
/** a blow that goes round for as long as the key is down: its first `loop` frames again and again, once at least and `most` seconds at most, then the same turn is finished with the frames after them. The wait for the next one starts when he stops */
function turn(a){const L=a.def.loop,n=(a.i+1)%L,done=!n&&a.spun>=a.def.most;if(!n)a.round=true;a.fresh=true;
  if(a.round&&n<7&&(done||!Input.held('skill'+(a.slot+1)))){a.i=L+n;a.u=done?1:clamp(a.spun/a.def.most,0,.95)}else a.i=n}
function stepAct(dt){const a=P.act;if(!a)return;const q=Q(P.spirit().id);
  if(a.fresh){a.fresh=false;const k=q.attack*powerUp();for(const e of a.def.fx)if(e.at===a.i){FXS[e.type](P,e,k);if(a.kind==='combo'&&(e.type==='hit'||e.type==='rideOut'))Relic.swing(a,e,k);if(e.type==='hit'&&a.last&&a.kind==='combo'&&ST.has('galeblade'))shoot({x:P.x+P.dir*16,y:P.y,kind:'crescent',team:'hero',dmg:8*k*ST.count('galeblade'),vx:P.dir*230,life:.55,pierce:4,kb:30,by:'left'})}}
  if(a.guard!==undefined&&Templar.hold(a,dt))return;
  // a bow: the string goes back for as long as the key is down, and he may turn meanwhile. The skill only counts as used once the arrow is off
  if(drawing()){const mv=(Input.held('right')?1:0)-(Input.held('left')?1:0);if(mv)P.dir=mv;a.pull+=dt;
    if(a.def.recall||a.def.aim){
      const n=aimed();
      // Keep the last aim if the direction and skill keys come up together.
      if(n){a.aim=n;a.aimX=mv;a.aimT=.12;if(!View.on&&KEYS.jump.some(k=>KEYS.up.includes(k)))Input.hit('jump',.3)}
      else if((a.aimT=(a.aimT||0)-dt)<=0||View.on&&mv)a.aim=0;
    }
    const E=EDGE[a.def.anim];
    if(a.def.burnAt&&!a.ignited&&drawn(a)>=a.def.burnAt){
      a.ignited=true;
      spark(P.x+P.dir*E.tip[0],P.y+E.tip[1],7,Fire.COL,58,.24,-45)
    }
    if(!a.full&&a.pull>=a.def.full){a.full=true;a.lit=0;Sound.fx('shine');const[x,y]=E?E.tip:[11,-7];spark(P.x+P.dir*x,P.y+y,8,E?E.c:['#ffffff','#fff2b8'],E?90:70,.3)}if(a.full)a.lit+=dt;
    // embers off the part of the blade that is alight
    if(E&&a.pull>.15){const u=a.full?1:drawn(a);if(Math.random()<.06+.2*u){const q=rnd(0,u);parts.push({x:P.x+P.dir*lerp(E.grip[0],E.tip[0],q)+rnd(-1,1),y:P.y+lerp(E.grip[1],E.tip[1],q)-2,vx:rnd(-9,9),vy:-rnd(26,60),t:.4,life:.4,c:pick(E.c),grav:0,size:1})}}
    if(a.i===a.def.hold){if(!Input.held('skill'+(a.slot+1))){a.loosed=true;a.i++;a.t=0;a.fresh=true;cooling(a.slot,a.def);blessing()}return}}
  if(a.def.land!==undefined&&a.i===a.def.land-1&&a.t>.12){if(P.on){a.i++;a.t=0;a.fresh=true}return void(a.t+=dt)}
  a.t+=dt*(a.kind==='combo'?ST.base.comboSpeed/100:1);const ms=msOf(a.def)[a.i]/1000;
  if(a.def.loop&&a.i<a.def.loop)a.spun=(a.spun||0)+dt;
  if(a.t>=ms){a.t-=ms;if(a.def.loop&&a.i<a.def.loop)return turn(a);if(a.i+1>=a.def.frames.length)return endAct();a.i++;a.fresh=true}}
/** out goes one spirit, leaving something behind; in comes the other with a blow that breaks armour. His skills have gone on cooling down while he rested */
function swapSpirit(){if(P.spirits.length<2||P.swapCd>0)return false;endSpirit();Blade.call();leave(P.spirit());P.cur^=1;const V=SP(P.spirit().id).swap.sword;P.swapCd=Math.max(0,ST.base.swapTime-ST.swap);P.step=0;P.stun=0;P.push=null;P.calm=P.inv=Math.max(P.inv,ST.base.swapInv+(V?V.veil:0));if(V){P.veil=V.veil;P.y=under(P.x,P.y);P.vx=P.vy=0;P.dash=null;const z={t:0,x:P.x,y:P.y,k:Q(P.spirit().id).attack};swordFall(V,z);W.zones.push(z)}else begin(SP(P.spirit().id).swap,'swap');Game.stat.swaps=(Game.stat.swaps||0)+1;Game.stop=Math.max(Game.stop,.05);
  const c=Q(P.spirit().id).color,x=P.x,y=P.y-9,ice=ST.has('frostring'),r1=ice?64:34;spark(x,y,26,[c,'#ffffff','#9cd4ff'],140,.45);if(ice)Relic.rime(P.x,under(P.x,P.y),true);else W.zones.push({t:0,life:.28,draw(z){const r=z.t/.28*r1;g.globalAlpha=1-z.t/.28;g.fillStyle=ice?'#7cc4f0':c;for(let i=0;i<28;i++){const a=i/28*6.283;g.fillRect(Math.round(x+Math.cos(a)*r),Math.round(y+Math.sin(a)*r),2,2)}g.globalAlpha=1}});
  if(ice)for(const e of W.foes)if(e.hp>0&&!e.d.dummy&&Math.hypot(e.x-x,e.y-9-y)<64+e.d.body[2]){e.freeze=(e.d.boss?1.2:1.8)*ST.count('frostring');spark(e.x,e.y-8,10,['#e4f8ff','#7cc4f0'],70,.4)}for(let i=0;i<ST.count('jack');i++)Charm.jack(i);Relic.swap();Tarot.swapped();Sound.fx('swap');return true}
/** may this skill be pressed a second time, although it is cooling down? */
const canReturn=i=>!!nextOf(i);
/** what a second press would do: go back to where he came from, or strike the next blow of a chain. A chain waits `window` seconds after each blow */
const nextOf=i=>{const s=equippedSkills(P.spirit())[i],c=P.chain;return !s?null:s.recall?P.blade&&P.blade.st!=='back'?s:null:s.again&&P.home&&P.home.slot===P.cur?s.again:s.chain&&c&&c.slot===P.cur&&c.skill===i?s.chain[c.n]:null};
/** from now on this skill has to be waited for */
function cooling(i,s){const c=P.cds[P.cur]||(P.cds[P.cur]=[0,0,0]);c[i]=skillTime(i,s)*(1-ST.cd);if(ST.has('watch')&&(P.beats=(P.beats||0)+ST.count('watch'))>=3){P.beats%=3;c[i]=.45;Sound.fx('shine');spark(P.x,P.y-12,14,['#fff2b8','#f0c860'],90,.4,-40)}}
/** a blow that can be drawn back: the light on its blade (n frames climbing, then a loop of six), its colours, where the blade begins and ends seen from his feet, and where the bar hangs */
const EDGE={soldier_throw:{k:'soldier_charge0',c:['#ffffff','#c4e8ff','#6cb4f4','#3070c0'],grip:[8,-11],tip:[8,-23],bar:[-5,25]},soldier_slash:{k:'soldier_charge1',c:['#ffffff','#ffe48c','#f49038','#c04c28'],grip:[-3,-3],tip:[-15,-3],bar:[0,24]},soldier_whirl:{k:'soldier_whirl',c:['#ffffff','#d0fff0','#70d8c0','#2c8c88'],bar:[0,33]}};
const BOWBAR={k:'bow',c:['#ffffff','#c8f6ff','#5cc8e8'],bar:[0,25]};
/** how far it is drawn, 0..1; a mere tap counts for nothing */
const drawn=a=>clamp((a.pull-.15)/(a.def.full-.15),0,1);
/** the thin bar over his head: it fills in the colour of the skill and blinks once it is full. Each state is painted once, 18x4, and kept */
const BARS={};
function chargeBar(E,u,lit,burnAt){const w=16,on=lit>=0,n=on?w:Math.floor(w*u),hot=on&&(lit<.3?(lit*20|0)%2===0:(lit*5|0)%2===0),key=E.k+n+on+hot;let im=BARS[key];
  if(!im){im=BARS[key]=document.createElement('canvas');im.width=w+2;im.height=4;const x=im.getContext('2d'),[a,b,c]=E.c,r=(k,X,Y,W,H)=>{x.fillStyle=k;x.fillRect(X,Y,W,H)};r('#0e0a14',0,0,w+2,4);r('#3c3452',1,1,w,2);if(n){r(hot?a:b,1,1,n,1);r(hot?a:c,1,2,n,1)}}
  const x=Math.round(P.x)+E.bar[0]*P.dir-9,y=Math.round(P.y)-E.bar[1];
  g.drawImage(im,x,y);
  if(burnAt){g.fillStyle=u>=burnAt?'#fff2a4':'#ff682c';g.fillRect(x+Math.round(w*burnAt),y-1,1,6)}
}
/** is he standing there with the bow drawn, or the sword? */
const drawing=()=>!!(P.act&&P.act.pull!==undefined&&!P.act.loosed);
function useSkill(i){const s=equippedSkills(P.spirit())[i];if(!s)return false;if(P.blade&&P.blade.slot===P.cur){Blade.call();return true}const next=nextOf(i);if(next){begin(next,'skill');if(s.chain){P.act.link=i;const c=P.chain;c.queued=false;c.t=s.window;if(++c.n>=s.chain.length)P.chain=null}return true}const c=P.cds[P.cur]||(P.cds[P.cur]=[0,0,0]);if(c[i]>0)return false;
  begin(s,'skill');P.act.slot=i;if(s.hold!==undefined){P.act.pull=0;return true}cooling(i,s);if(s.chain){P.act.link=i;P.chain={slot:P.cur,skill:i,n:0,t:s.window}}blessing();return true}
/** a trinket that answers every skill */
function blessing(){if(ST.has('saintpin')){const f=W.foes.filter(e=>e.hp>0).sort((a,b)=>Math.abs(a.x-P.x)-Math.abs(b.x-P.x))[0];if(f)W.zones.push({t:0,life:.45,step(z){if(!z.d&&z.t>.12){z.d=1;hurtFoe(f,18*ST.count('saintpin'),{kb:0,dir:1,by:'left'});Sound.fx('shine')}},x:f.x,ox:f.x,dz:f.dz,draw(z){cell('fx_holy',9,Math.min(8,z.t/.05),f.x,Math.max(f.y,under(f.x,f.y-4))+1,{ay:168})}})}}
// Pause only the held skill's timer. A reset from the studio or hourglass
// must stay in effect instead of restoring the cooldown from the start of the cast.
function tickSkillCooldowns(dt){
  const a=P.act,heldSlot=a?.guard!==undefined||a?.def.loop&&a.i<a.def.loop?a.slot:-1;
  for(let slot=0;slot<P.cds.length;slot++){
    const c=P.cds[slot],hero=P.spirits[slot];
    if(!c)continue;
    // The rider keeps the bonus in reserve. Use the same cutoff as the HUD.
    const rally=hero?.id==='lancer'&&Lancer.burst(hero)>0;
    for(let i=0;i<c.length;i++){
      if(i===heldSlot&&slot===P.cur)continue;
      const elapsed=rally&&i<2?2*dt:dt;
      c[i]=c[i]<=elapsed+1e-8?0:c[i]-elapsed
    }
  }
}
// Advance only on ground movement after wall collisions and depth movement.
// Keep ranged casts in phase with the normal walking cycle.
const WALK_FPS=11;
function moveHero(dt){
  const x=P.x,z=P.dz;
  stepHero(dt);
  const dx=P.x-x,dz=View.on?P.dz-z:0,a=P.act;
  P.stride=-1;
  if(P.spirit().id==='lancer'){
    Lancer.move(P,dx,dz,dt);
    if(a?.ride||a?.def.icon==='lanceupper'||a?.def.slam)return
  }
  if(!P.on||P.dead||P.stun>0||P.dash||P.blink||P.push||a?.rush||a?.kind==='swap'||drawing())return;
  const distance=Math.hypot(dx,dz);
  if(!(distance>.001&&distance<7))return;
  const backwards=Math.abs(dx)>.001&&dx*P.dir<0;
  const id=P.spirit().id;
  let advance=distance;
  if(id==='lancer'){
    // A moving strike shortens each step. Keep a trot even at 22% travel speed.
    const stride=a?Math.max(distance,dt*heroSpeed()*.65):distance;
    advance=stride*WALK_FPS*2/SP(id).speed
  }else if(id==='archer'||id==='wizard')advance=dt*WALK_FPS*2;
  P.pace=((P.pace||0)+(backwards?-advance:advance)+16)%16;
  if(a)P.stride=Math.floor(P.pace/2)
}
function stepHero(dt){if(P.home&&(P.home.t-=dt)<=0&&!P.blink)P.home=null;if(P.dead){P.blink=P.home=P.blade=null;const a=P.anim;P.anim+=dt;P.vx=0;P.flash=P.inv=0;moveBody(P,dt);if(a<.3&&P.anim>=.3){if(P.on)for(const s of[-1,1])puff(P.x+s*6,P.y,4,s);spark(P.x,P.y-5,9,['#ffffff','#add8ef','#54a5f4'],22,1.1,-45)}return}
  P.anim+=dt;P.inv-=dt;P.calm-=dt;P.flash-=dt;P.shield-=dt;P.swapCd=P.swapCd<=dt+1e-8?0:P.swapCd-dt;P.comboT-=dt;if(P.chain&&P.act?.link===undefined&&(P.chain.t-=dt)<=0)P.chain=null;P.stun=(P.stun||0)-dt;if(P.hunt)P.hunt.t-=dt;Tools.step(dt);Relic.step(dt);P.buffs=P.buffs.filter(b=>(b.t-=dt)>0);
  if(P.wardT>0)P.wardT=P.spirit().id==='templar'?Math.max(0,P.wardT-dt):0;
  tickSkillCooldowns(W.room==='yard'?3*dt:dt);
  if(W.room==='yard')P.hp=Math.min(ST.maxHp,P.hp+dt*20);
  if(P.charges<ST.dashes){P.recharge+=dt;if(P.recharge+1e-8>=ST.base.recharge){P.recharge=0;P.charges++}}else P.charges=ST.dashes;
  // he is still inside the light of the sword: it goes off, he steps out of it and strikes
  if(P.veil>0){P.vx=P.vy=0;P.act=P.push=null;if((P.veil-=dt)>0)return;P.veil=0;const d=(Input.held('right')?1:0)-(Input.held('left')?1:0);if(d)P.dir=d;begin(SP(P.spirit().id).swap,'swap')}
  const mv=(Input.held('right')?1:0)-(Input.held('left')?1:0),free=P.stun<=0,locked=P.act&&P.act.def.shift;
  if(free&&!locked){
    if(P.charges>0&&Input.hit('dash')){endAct();if(mv)P.dir=mv;P.dash={t:0};if(P.chain)P.chain.queued=false;P.charges--;P.recharge=0;
      if(P.spirit().id==='lancer')Lancer.startRam(P);
      else P.inv=Math.max(P.inv,ST.base.inv);
      P.push=null;
      if(!P.dash.ram)puff(P.x-P.dir*6,P.y,5,-P.dir,P.spirit().id==='templar'?1:2);
      Sound.fx('dash');if(ST.has('phoenix'))fireTrail();for(let i=0;i<ST.count('knifeboot');i++)Charm.knives(i);Relic.dash();Tarot.dashed()}
    if(P.swapCd<=0&&Input.hit('swap',.28))swapSpirit();if((Game.mode==='run'||W.room==='yard')&&Input.hit('tool'))Tools.use();
    // pressed while the last blow is still falling: remembered, and struck right after it
    if(P.chain&&P.act?.link===P.chain.skill&&Input.hit('skill'+(P.chain.skill+1),.3))P.chain.queued=true;if(P.chain&&P.chain.queued&&!P.act&&!P.dash){if(mv)P.dir=mv;useSkill(P.chain.skill)}
    // Fast 1-2-3 inputs can arrive before the first cast has finished.
    const buffer=['wizard','lancer'].includes(P.spirit().id)?Input.skillBuffer:.22;
    for(let i=0;i<3;i++)if(!P.dash&&(!P.act||P.act.kind==='combo'&&!P.act.charged)&&Input.hit('skill'+(i+1),buffer)){if(mv)P.dir=mv;useSkill(i)}}
  P.coyote=P.on?.09:P.coyote-dt;if(P.on){P.air=ST.base.air+ST.count('feather');P.plungeUsed=false}
  // a press that cannot be answered yet is left waiting, so one made just before landing still jumps
  if(free&&(!P.act||P.act.kind==='combo')&&(P.coyote>0||P.air>0)&&Input.hit('jump',.15)){if(P.on&&P.on!=='ground'&&Input.held('down')){P.drop=.18;P.on=null;P.vy=60}
    else if(P.coyote>0||P.air>0){const second=P.coyote<=0;if(second)P.air--;puff(P.x,P.y,second?4:3,0,P.spirit().id==='templar'?1:2);endAct();P.dash=null;P.vy=second?-ST.base.airJump:-ST.base.jump;P.coyote=0;P.on=null;P.jumpT=0;Sound.fx('jump')}}
  if(P.vy<-90&&!Input.held('jump')&&!P.act&&!P.push&&!P.buffs.some(b=>b.spring))P.vy+=900*dt;
  // the sword is out there: a fresh press calls it back, a key still held down from before does not
  if(P.blade&&P.blade.slot===P.cur){if(free&&!P.act&&Input.hit('attack',.2))Blade.call()}
  else if(free&&!P.dash&&!P.act&&(Input.hit('attack',.2)||Input.held('attack'))){const C=SP(P.spirit().id).combo;if(P.comboT<=0)P.step=0;if(mv)P.dir=mv;if(!Feel.chop()){begin(C[P.step%C.length],'combo');P.act.last=!P.act.charged&&P.step%C.length===C.length-1;P.step=P.act.charged?0:(P.step+1)%C.length;P.comboT=.75}}
  // Keep the last horizontal input through the wind-up, then commit to that side.
  if(mv&&P.act?.def.icon==='whirl'&&!P.act.wind?.committed)P.dir=mv;
  Feel.hero();stepAct(dt);const sp=heroSpeed();
  if(P.dash){P.dash.t+=dt;P.vx=P.dir*ST.base.dashSpeed;P.vy=0;if(P.dash.t>ST.base.duration){P.dash=null;P.vx=P.dir*sp}}
  else if(P.act?.ride)P.vx=P.act.i<P.act.ride.end?P.dir*P.act.ride.speed:0;
  else if(P.act?.def.icon==='lanceupper')P.vx=0;
  else if(P.act?.def.slam?.groundOnly||P.act?.def.icon==='cavalry')P.vx=0;
  else if(P.act?.rush)P.vx=P.dir*P.act.rush.def.speed;
  else if(P.push){P.vx=P.push.vx;if((P.push.t-=dt)<=0)P.push=null}
  else if(P.act&&P.spirit().id==='wizard')P.vx=mv*sp*(P.act.def.icon==='mirror'?0:P.act.kind==='combo'?.54:.7);
  else if(P.act)P.vx=mv*sp*(P.act.def.shift?0:P.spirit().id==='archer'&&P.act.kind==='combo'?.3:drawing()?P.on?0:.3:P.on?.22:.75);   // to draw a blow back he plants his feet: he can turn, or dash out of it
  else{P.vx=mv*sp;if(mv)P.dir=mv}
  if(P.stun>0&&!P.push)P.vx=0;const float=P.act&&(P.act.i<P.act.def.float||P.act.i===P.act.def.float&&P.act.fresh);if(float)P.vx=P.vy=0;const hang=P.act&&!P.on&&P.act.kind!=='swap'&&P.act.def.land===undefined&&!P.act.def.freeFall&&P.vy>0&&!drawing();if(P.blink){const b=P.blink,u=Math.min(1,(b.t+=dt)/.1);P.x=lerp(b.x0,b.x1,u);P.y=lerp(b.y0,b.y1,u);P.vx=P.vy=0;P.landed=false;if(u===1){P.blink=null;if(b.turn)P.dir*=-1}}else moveBody(P,dt,P.dash||float?0:hang?GRAV*.35:GRAV);if(P.landed&&P.fell>150){puff(P.x,P.y,4,0,P.spirit().id==='templar'?1:2);Sound.fx('land');P.landT=.1}P.landT=(P.landT||0)-dt
  // Resolve the landing strike on the collision frame, before another input can interrupt it.
  if(P.on&&P.act?.def.slam?.groundOnly&&P.act.i<P.act.def.land){
    P.act.i=P.act.def.land;P.act.t=0;P.act.fresh=true;stepAct(0)
  }
  if(P.dash?.ram)Lancer.ram(P);
  if(P.act?.ride)Lancer.drive(P,dt);
  if(P.act?.rush)Templar.drive(P,dt)
}
function drawHero(){if(P.veil>0&&!P.dead)return;
  if(!P.dead&&P.buffs.length){const beat=P.buffs.find(b=>b.drum);if(beat)Tools.drumAura(beat)}
  if(P.home&&!P.dead&&(P.home.t>.4||(P.home.t*16|0)%2)){sprite(P.spirit().id+'_idle',(P.anim*8|0)%6,P.home.x,P.home.y-1,{flip:P.dir<0,flash:1,color:'#54a5f4',alpha:.4});dotRing(P.home.x,P.home.y,12,'#add8ef',Math.ceil(20*P.home.t/1.5),.3)}const id=P.spirit().id;let k=id+'_idle',f=(P.anim*8|0)%6;
  const mount=id==='lancer'&&!P.dead?Lancer.ready():null;
  if(P.dead){k=id+'_death';f=Math.min(3,P.anim*10|0)}
  else if(P.act){
    k=P.act.def.anim;f=P.act.def.frames[P.act.i];if(P.act.def.poses)[k,f]=P.act.def.poses[P.act.i];
    if(k==='lancer_plunge'&&f===1&&under(P.x,P.y)-P.y<15)f=2;
    // The bow follows the aim, and stays where the arrow went once it is off.
    const way=id==='archer'&&P.act.def.aim?P.act.sent??slope(P):0;
    if(way)k=(way<0?'archer_up':'archer_down')+k.at(-1)
  }
  else if(P.dash){
    k=id+'_dash';
    // The first simulation tick has already advanced the dash timer.
    f=P.dash.ram?clamp(Math.floor((P.dash.t-DT)*6/ST.base.duration+1e-8),0,5):
      Math.min(5,1+(P.dash.t/ST.base.duration*5|0))
  }
  else if(P.stun>0){k=id+'_hurt';f=2}
  else if(!P.on){k=id+'_jump';f=P.vy<-60?2:P.vy<80?3:4}
  else if(mount){
    // Preserve the hoof cycle as the rider leans into the gallop.
    const level=Math.floor(mount.ratio*8+1e-8);
    if(P.spirit().riding){
      k=level===8?'lancer_gallop':level?'lancer_canter'+level:'lancer_walk';
      f=(P.pace||0)>>1
    }else if(level){k='lancer_brace';f=level-1}
    else if(P.landT>0){k='lancer_jump';f=5}
  }
  else if(Math.abs(P.vx)>5){k=id+'_walk';f=id==='archer'||id==='wizard'?(P.pace||0)>>1:(P.anim*WALK_FPS|0)%8}
  else if(P.landT>0){k=id+'_jump';f=5}
  if(P.inv>0&&!(P.calm>0)&&!(Game.boss?.court&&Game.boss.fall)&&!P.act&&!P.dash&&!P.push?.showHit&&(P.anim*20|0)%2)return;g.fillStyle='rgba(20,16,28,.28)';if(P.on)g.fillRect(Math.round(P.x)-7,Math.round(P.y),14,2);
  const stride=P.act?P.stride:-1;
  const poseY=P.y+(id==='archer'&&stride>=0?DATA.shift.archer_walk[stride]:0);
  if(mount?.burst>0)LancerFx.standard(P,mount.burst);
  if(!P.dead&&P.act?.rush?.light)HolyRush.behind(P);
  if(!P.dead&&P.buffs.some(b=>b.shade)){
    const ghost=k==='soldier_whirl'?id+'_idle':k;
    sprite(ghost,f,P.x-P.dir*13,poseY-lift(ghost),{flip:P.dir<0,over:.85,overColor:'#9945ff',alpha:.6,stride})
  }
  if(k==='soldier_whirl')Whirl.draw(P);
  else sprite(k,f,P.x,poseY-lift(k),{flip:P.dir<0,stride,flash:P.flash>0||drawing()&&P.act.full&&P.act.lit<.07,color:P.flash>0?'#ff6060':'#ffffff',over:P.buffs.length||P.hunt&&P.hunt.t>0?.18+.12*Math.sin(P.anim*12):0,overColor:'#ffb040'});
  const E=drawing()&&P.act.i===P.act.def.hold&&EDGE[k];
  // the light climbs the blade and the bar fills with it; when it is full a ring goes out and the blade burns until he lets go
  if(mount){
    const {ratio,burst}=mount;
    if(P.act?.ride?.type==='cavalry'&&P.act.i<P.act.ride.end)LancerFx.lead(P,!!P.act.charged);
    else LancerFx.ride(P,ratio,burst>0,!!(P.spirit().riding||P.act?.ride&&P.vx),k,f)
  }
  if(id==='archer'&&drawing()){
    const f=drawn(P.act),m=slope(P),x=Math.round(P.x+P.dir*13*(m?SLANT[0]:1)),y=Math.round(P.y-10+13*m*SLANT[1]);
    if(P.act.pull>.15)bowWay(P);
    g.fillStyle='#83deff';g.fillRect(x-3,y,7,1);g.fillRect(x,y-3,1,7);
    g.fillStyle='#fff';g.fillRect(x-1,y-1,3,3);
    for(let j=0;j<6;j++){
      const a=W.t*5+j*Math.PI/3;
      g.fillRect(x+Math.round(Math.cos(a)*(18-13*f)),y+Math.round(Math.sin(a)*(16-11*f)),2,2);
    }
    if(P.act.pull>.15)chargeBar(BOWBAR,f,P.act.full?P.act.lit:-1);
  }
  if(P.act&&P.act.loosed&&P.act.full&&k==='soldier_slash'&&f===1)sprite(EDGE[k].k,6+(P.act.t*12|0)%6,P.x-P.dir,P.y-lift(k),{flip:P.dir<0});   // still alight as he steps into it
  if(E&&P.act.pull>.15){const a=P.act,u=drawn(a);if(a.def.recall)Blade.way(a);sprite(E.k,a.full?6+(a.lit*12|0)%6:Math.min(5,u*6|0),P.x,P.y-lift(k),{flip:P.dir<0});
    if(a.ignited){
      g.save();g.translate(Math.round(P.x+P.dir*E.tip[0]),Math.round(P.y+E.tip[1]));g.scale(P.dir*.6,.6);
      Fire.draw([[0,1,'s',0],[7,1,'s',3,5]],W.t);g.restore()
    }
    if(a.full&&a.lit<.24){const q=a.lit/.24,r=6+20*(1-(1-q)**2),y=P.y-9;dotRing(P.x,y,r,E.c[2],Math.round(r*(q<.6?4:1.6)),.8);if(q<.7)dotRing(P.x,y,r-1.5,E.c[0],Math.round(r*3),.8)}chargeBar(E,u,a.full?a.lit:-1,a.def.burnAt)}
  else if(P.act&&P.act.def.loop&&P.act.spun>.1){const a=P.act;chargeBar(EDGE[k],Math.min(1,a.spun/a.def.most),a.u===1?(a.i-a.def.loop)*.03:-1)}
  else if(drawing()&&P.act.full&&(P.anim*5|0)%2){const x=Math.round(P.x+P.dir*11),y=Math.round(P.y)-7;g.fillStyle='#fff2b8';g.fillRect(x-2,y,5,1);g.fillRect(x,y-2,1,5);g.fillStyle='#ffffff';g.fillRect(x-1,y,3,1);g.fillRect(x,y-1,1,3)}
  if(id==='templar'&&!P.dead)TemplarFx.body(P);
  Tools.drawWard();
  if(ST.has('guard')&&P.shield<=0)cell('fx_guard',1,0,P.x-P.dir*14,P.y-20+Math.sin(P.anim*3)*1.5)}
