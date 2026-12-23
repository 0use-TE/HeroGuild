// The hero: movement, combo, dash, skills, swapping spirits.
const P={x:40,y:100,vx:0,vy:0,hw:5,dir:1,on:null,hp:100,act:null,push:null,buffs:[],inv:0,dash:null,charges:2,recharge:0,air:1,coyote:0,step:0,comboT:0,cds:[],swapCd:0,flash:0,shield:0,anim:0,spirits:[],cur:0,dead:false,
  spirit(){return this.spirits[this.cur]},box(){return[this.x-5,this.y-17,this.x+5,this.y]}};
/** everything that adds to the hero, in one place: what he has drunk at the alchemist's for good, and for this outing his card, his meal and what he wears.
 *  atk, crit, critd (crit damage), def, speed, cd, gold and heal are shares; hp, swap (seconds), clear (life after a room) and brk are amounts */
function statsOf(){const R=Game.run,G=R?R.gear:[],S={atk:0,hp:0,crit:.05,critd:0,def:0,speed:0,cd:0,swap:0,gold:0,heal:0,clear:0,brk:0,revive:0},n={},add=(o,k=1)=>{for(const i in o||{})S[i]+=o[i]*k};
  for(const b of DATA.town.brews){const l=Save.data.brew[b.id]||0;add(b.each,l);if(l>=DATA.town.brewCost.length)add(b.top)}
  if(R){add(R.card&&R.card.stat);if(R.meal)S.hp+=DATA.town.meal.hp;const T=R.tool&&TOOL(R.tool.id);if(T)add(T.stat)}
  for(const id of G){const i=ITEM(id);add(i.stat);for(const t of i.tags)n[t]=(n[t]||0)+1}for(const t in n)for(const s of DATA.items.tags[t].set)if(n[t]>=s.n)add(s.stat);
  return{...S,def:Math.min(.6,S.def),cd:Math.min(.5,S.cd),has:id=>G.includes(id),set:(t,k)=>(n[t]||0)>=k,tags:n,maxHp:Math.max(20,100+Save.data.rank*10+S.hp),dashes:G.includes('snowboot')?3:2}}
/** what one blow is multiplied by, and whether it was a lucky one */
function hitPower(e){let k=1+ST.atk,c=Math.random()<ST.crit;if(e.d.boss&&e.hp<e.max*.3&&ST.has('axe'))k+=.2;if(P.hp<ST.maxHp*.5&&ST.has('mask'))k+=.25;if(e.burn>0&&ST.set('fire',3))k+=.2;if(e.freeze>0&&ST.set('ice',2))k+=.2;return[c?k*(1.5+ST.critd):k,c]}
/** what the things he wears do to somebody he has just hit */
function onHit(e,by){if(e.hp<=0||e.d.dummy)return;const sk=by==='skill'||by===MARK;if(sk&&ST.has('tinder'))e.burn=3;if(ST.has('thunder')&&by&&by!=='left')Charm.thunder(e,by);if(ST.has('frostcore')&&!(P.core>W.t)&&by){P.core=W.t+5;chill(e,1.4)}else if(by==='skill'&&ST.set('ice',3)&&Math.random()<.34)chill(e,1)}
/** changing over takes SWAP seconds; every blow that lands takes some off, so attacking is what brings the partner back */
const SWAP=8,HASTE={combo:.4,skill:.8};
const ITEM=id=>DATA.items.items.find(i=>i.id===id);let ST=null;
const refresh=()=>{const was=ST?ST.maxHp:0;ST=statsOf();if(was&&ST.maxHp>was)P.hp+=ST.maxHp-was;P.hp=Math.min(P.hp,ST.maxHp)};
function healHero(n){const b=P.hp;n*=1+ST.heal;P.hp=Math.min(ST.maxHp,P.hp+n);if(P.hp>b){number(P.x,P.y-26,'+'+Math.round(P.hp-b),'#80e890');spark(P.x,P.y-8,5,'#80e890',40,.5,-60)}}
/** returns true if the blow landed */
function hurtHero(n,dir,src){if(P.inv>0&&P.dash)Town.learn('dash');if(P.dead||P.inv>0||Game.god)return false;
  if(ST.has('guard')&&P.shield<=0){P.shield=12;P.inv=.6;spark(P.x,P.y-10,14,['#eef2f6','#9aa8b8'],110);Sound.fx('parry');return false}
  n=Math.max(1,Math.round(n*Game.bite()*(1-ST.def)*(P.hp<ST.maxHp/3&&ST.set('holy',3)?.65:1)));if(W.room==='yard')n=Math.min(n,Math.ceil(P.hp)-1);P.hp-=n;Game.stat.hurt=(Game.stat.hurt||0)+n;P.inv=.9;P.flash=.12;number(P.x,P.y-26,n,'#ff7070');shake(4);Game.stop=.06;Sound.fx('hurt');UI.hurt();
  if(P.hp<=0&&ST.revive&&!Game.run.risen){Game.run.risen=true;P.hp=Math.round(ST.maxHp*.4);endAct(true);P.inv=2.6;P.push=null;P.stun=0;Game.stop=.2;shake(6);spark(P.x,P.y-10,50,['#90dcff','#ffffff','#4a9cf0'],170,.8,0,2);Sound.fx('shine');UI.toast('星尘盐让你又站了起来');return true}
  if(P.hp<=0){P.hp=0;endAct(true);P.dead=true;P.anim=0;P.vx=0;Sound.fx('die');Game.died();return true}
  if(ST.has('thorn')){blast(P.x,P.y-9,42,16,{kb:130});dotRing(P.x,P.y-9,40,'#9aa8b8',30,.8);spark(P.x,P.y-9,16,['#eef2f6','#9aa8b8'],170,.3)}if(ST.has('frostmail'))for(const f of W.foes)if(f.hp>0&&Math.hypot(f.x-P.x,f.y-P.y)<52+f.d.body[2])chill(f,1.5);
  if(!P.act||P.act.kind==='combo'||drawing()){endAct(true);P.push={vx:dir*130,t:.12};P.stun=.18}return true}
const actShift=()=>P.act&&P.act.def.shift?DATA.shift[P.act.def.anim][P.act.def.frames[P.act.i]]*P.dir:0;
function endAct(cut){if(!P.act)return;const s=actShift();P.act=null;if(s){const d=sign(s);for(let i=0;i<Math.abs(s);i+=2){const nx=clamp(P.x+d*2,P.hw,W.w-P.hw);if(W.groundAt(nx+d*4)<P.y-3)break;P.x=nx}}}
function begin(def,kind){endAct();P.act={def,kind,i:0,t:0,fresh:true};P.dash=null}
const msOf=d=>Array.isArray(d.ms)?d.ms:d.frames.map(()=>d.ms);
/** what potions add to every blow */
const powerUp=()=>1+P.buffs.reduce((s,b)=>s+(b.stat==='attack'?b.add:0),0)+(P.hunt&&P.hunt.t>0?P.hunt.n*.06:0);
function stepAct(dt){const a=P.act;if(!a)return;const q=Q(P.spirit().id);
  if(a.fresh){a.fresh=false;const k=q.attack*powerUp();for(const e of a.def.fx)if(e.at===a.i){FXS[e.type](P,e,k);if(e.type==='hit'&&a.last&&a.kind==='combo'&&ST.has('galeblade'))shoot({x:P.x+P.dir*16,y:P.y,kind:'crescent',team:'hero',dmg:8*k,vx:P.dir*230,life:.55,pierce:4,kb:30,by:'left'})}}
  // a bow: the string goes back for as long as the key is down, and he may turn and creep along meanwhile. The skill only counts as used once the arrow is off
  if(drawing()){const mv=(Input.held('right')?1:0)-(Input.held('left')?1:0);if(mv)P.dir=mv;a.pull+=dt;const E=EDGE[a.def.anim];if(!a.full&&a.pull>=a.def.full){a.full=true;a.lit=0;Sound.fx('shine');const[x,y]=E?E.tip:[11,-7];spark(P.x+P.dir*x,P.y+y,E?12:8,['#ffffff','#fff2b8'],E?110:70,.3)}if(a.full)a.lit+=dt;
    // what light there is runs into the blade
    else if(E&&a.pull>.15&&Math.random()<.35){const q=rnd(0,6.28),r=rnd(16,26),x=P.x+P.dir*E.mid[0],y=P.y+E.mid[1];parts.push({x:x+Math.cos(q)*r,y:y+Math.sin(q)*r,vx:-Math.cos(q)*r*3.4,vy:-Math.sin(q)*r*3.4,t:.27,life:.27,c:pick(['#ffffff','#fff2b8','#add8ef']),grav:0,size:1})}
    if(a.i===a.def.hold){if(!Input.held('skill'+(a.slot+1))){a.loosed=true;a.i++;a.t=0;a.fresh=true;cooling(a.slot,a.def);blessing()}return}}
  if(a.def.land!==undefined&&a.i===a.def.land-1&&a.t>.12){if(P.on){a.i++;a.t=0;a.fresh=true}return void(a.t+=dt)}
  a.t+=dt;const ms=msOf(a.def)[a.i]/1000;if(a.t>=ms){a.t-=ms;if(a.i+1>=a.def.frames.length)return endAct();a.i++;a.fresh=true}}
/** out goes one spirit, leaving something behind; in comes the other with a blow that breaks armour. His skills have gone on cooling down while he rested */
function swapSpirit(){if(P.spirits.length<2||P.swapCd>0)return false;endAct();P.chain=null;Blade.call();leave(P.spirit());P.cur^=1;P.swapCd=SWAP-ST.swap;P.home=null;P.step=0;P.stun=0;P.push=null;P.inv=Math.max(P.inv,.35);begin(SP(P.spirit().id).swap,'swap');Game.stat.swaps=(Game.stat.swaps||0)+1;Game.stop=Math.max(Game.stop,.05);
  const c=Q(P.spirit().id).color,x=P.x,y=P.y-9,ice=ST.has('frostring'),r1=ice?64:34;spark(x,y,26,[c,'#ffffff','#9cd4ff'],140,.45);W.zones.push({t:0,life:.28,draw(z){const r=z.t/.28*r1;g.globalAlpha=1-z.t/.28;g.fillStyle=ice?'#7cc4f0':c;for(let i=0;i<28;i++){const a=i/28*6.283;g.fillRect(Math.round(x+Math.cos(a)*r),Math.round(y+Math.sin(a)*r),2,2)}g.globalAlpha=1}});
  if(ice)for(const e of W.foes)if(e.hp>0&&!e.d.dummy&&Math.hypot(e.x-x,e.y-9-y)<64+e.d.body[2]){e.freeze=e.d.boss?1.2:1.8;spark(e.x,e.y-8,10,['#e4f8ff','#7cc4f0'],70,.4)}if(ST.has('jack'))Charm.jack();Sound.fx('swap');return true}
/** may this skill be pressed a second time, although it is cooling down? */
const canReturn=i=>!!nextOf(i);
/** what a second press would do: go back to where he came from, or strike the next blow of a chain. A chain waits `window` seconds after each blow */
const nextOf=i=>{const s=SP(P.spirit().id).skills[i],c=P.chain;return !s?null:s.recall?P.blade&&P.blade.st!=='back'?s:null:s.again&&P.home&&P.home.slot===P.cur?s.again:s.chain&&c&&c.slot===P.cur&&c.skill===i?s.chain[c.n]:null};
/** from now on this skill has to be waited for */
function cooling(i,s){const c=P.cds[P.cur]||(P.cds[P.cur]=[0,0,0]);c[i]=s.cd*(1-ST.cd);if(ST.has('watch')&&(P.beats=(P.beats||0)+1)>=3){P.beats=0;c[i]=.45;Sound.fx('shine');spark(P.x,P.y-12,14,['#fff2b8','#f0c860'],90,.4,-40)}}
/** where the blade is while a blow is drawn back: its frame in soldier_glow, its point and its middle, seen from his feet */
const EDGE={soldier_throw:{f:0,tip:[8,-22],mid:[8,-15]},soldier_slash:{f:1,tip:[-15,-2],mid:[-8,-3]}};
/** is he standing there with the bow drawn, or the sword? */
const drawing=()=>!!(P.act&&P.act.pull!==undefined&&!P.act.loosed);
function useSkill(i){const s=SP(P.spirit().id).skills[i];if(!s)return false;if(P.blade&&P.blade.slot===P.cur){Blade.call();return true}const next=nextOf(i);if(next){begin(next,'skill');if(s.chain){P.act.link=i;const c=P.chain;c.queued=false;c.t=s.window;if(++c.n>=s.chain.length)P.chain=null}return true}const c=P.cds[P.cur]||(P.cds[P.cur]=[0,0,0]);if(c[i]>0)return false;begin(s,'skill');P.act.slot=i;if(s.hold!==undefined){P.act.pull=0;return true}cooling(i,s);if(s.chain){P.act.link=i;P.chain={slot:P.cur,skill:i,n:0,t:s.window}}blessing();return true}
/** a trinket that answers every skill */
function blessing(){if(ST.has('saintpin')){const f=W.foes.filter(e=>e.hp>0).sort((a,b)=>Math.abs(a.x-P.x)-Math.abs(b.x-P.x))[0];if(f)W.zones.push({t:0,life:.4,step(z){if(!z.d&&z.t>.12){z.d=1;hurtFoe(f,18,{kb:0,dir:1,by:'left'});Sound.fx('shine')}},draw(z){const w=z.t<.12?1:Math.round(9*(1-z.t/.4));g.fillStyle='#f4d87c';g.fillRect(Math.round(f.x)-w,Math.round(cam.y),w*2,Math.round(f.y-cam.y));g.fillStyle='#fffbe0';g.fillRect(Math.round(f.x-w/2),Math.round(cam.y),Math.max(1,w),Math.round(f.y-cam.y))}})}}
function stepHero(dt){if(P.home&&(P.home.t-=dt)<=0&&!P.blink)P.home=null;if(P.dead){P.blink=P.home=P.blade=null;P.anim+=dt;P.vx=0;moveBody(P,dt);return}
  P.anim+=dt;P.inv-=dt;P.flash-=dt;P.shield-=dt;P.swapCd=Math.max(0,P.swapCd-dt);P.comboT-=dt;if(P.chain&&P.act?.link===undefined&&(P.chain.t-=dt)<=0)P.chain=null;P.stun=(P.stun||0)-dt;if(P.hunt)P.hunt.t-=dt;Tools.step(dt);P.buffs=P.buffs.filter(b=>(b.t-=dt)>0);for(const c of P.cds)if(c)for(let i=0;i<c.length;i++)c[i]=Math.max(0,c[i]-dt);
  if(W.room==='yard'){P.hp=Math.min(ST.maxHp,P.hp+dt*20);for(const c of P.cds)if(c)for(let i=0;i<c.length;i++)c[i]=Math.max(0,c[i]-dt*2)}
  if(P.charges<ST.dashes){P.recharge+=dt;if(P.recharge>.85){P.recharge=0;P.charges++}}else P.charges=ST.dashes;
  const mv=(Input.held('right')?1:0)-(Input.held('left')?1:0),free=P.stun<=0,locked=P.act&&P.act.def.shift;
  if(free&&!locked){
    if(P.charges>0&&Input.hit('dash')){endAct();if(mv)P.dir=mv;P.dash={t:0};if(P.chain)P.chain.queued=false;P.charges--;P.recharge=0;P.inv=Math.max(P.inv,.24);P.push=null;puff(P.x-P.dir*6,P.y,5,-P.dir);Sound.fx('dash');if(ST.has('phoenix'))fireTrail();if(ST.has('knifeboot'))Charm.knives()}
    if(P.swapCd<=0&&Input.hit('swap',.28))swapSpirit();if((Game.mode==='run'||W.room==='yard')&&Input.hit('tool'))Tools.use();
    // pressed while the last blow is still falling: remembered, and struck right after it
    if(P.chain&&P.act?.link===P.chain.skill&&Input.hit('skill'+(P.chain.skill+1),.3))P.chain.queued=true;if(P.chain&&P.chain.queued&&!P.act&&!P.dash){if(mv)P.dir=mv;useSkill(P.chain.skill)}
    for(let i=0;i<3;i++)if(!P.dash&&(!P.act||P.act.kind==='combo')&&Input.hit('skill'+(i+1),.22)){if(mv)P.dir=mv;useSkill(i)}}
  P.coyote=P.on?.09:P.coyote-dt;if(P.on)P.air=1;
  // a press that cannot be answered yet is left waiting, so one made just before landing still jumps
  if(free&&(!P.act||P.act.kind==='combo')&&(P.coyote>0||P.air>0)&&Input.hit('jump',.15)){if(P.on&&P.on!=='ground'&&Input.held('down')){P.drop=.18;P.on=null;P.vy=60}
    else if(P.coyote>0||P.air>0){const second=P.coyote<=0;if(second){P.air--;puff(P.x,P.y,4)}else puff(P.x,P.y,3);endAct();P.dash=null;P.vy=second?-240:-268;P.coyote=0;P.on=null;P.jumpT=0;Sound.fx('jump')}}
  if(P.vy<-90&&!Input.held('jump')&&!P.act&&!P.push)P.vy+=900*dt;
  // the sword is out there: a fresh press calls it back, a key still held down from before does not
  if(P.blade&&P.blade.slot===P.cur){if(free&&!P.act&&Input.hit('attack',.2))Blade.call()}
  else if(free&&!P.dash&&!P.act&&(Input.hit('attack',.2)||Input.held('attack'))){const C=SP(P.spirit().id).combo;if(P.comboT<=0)P.step=0;if(mv)P.dir=mv;if(!Feel.chop()){begin(C[P.step%C.length],'combo');P.act.last=P.step%C.length===C.length-1;P.step=(P.step+1)%C.length;P.comboT=.75}}
  Feel.hero();stepAct(dt);const sp=SP(P.spirit().id).speed*(1+ST.speed);
  if(P.dash){P.dash.t+=dt;P.vx=P.dir*285;P.vy=Math.min(P.vy,0)*0;if(P.dash.t>.2){P.dash=null;P.vx=P.dir*sp}}
  else if(P.push){P.vx=P.push.vx;if((P.push.t-=dt)<=0)P.push=null}
  else if(P.act)P.vx=mv*sp*(P.act.def.shift?0:P.on?.22:.75);
  else{P.vx=mv*sp;if(mv)P.dir=mv}
  if(P.stun>0&&!P.push)P.vx=0;const hang=P.act&&!P.on&&P.act.kind!=='swap'&&P.act.def.land===undefined&&P.vy>0&&!drawing();if(P.blink){const b=P.blink,u=Math.min(1,(b.t+=dt)/.1);P.x=lerp(b.x0,b.x1,u);P.y=lerp(b.y0,b.y1,u);P.vx=P.vy=0;P.landed=false;if(u===1){P.blink=null;if(b.turn)P.dir*=-1}}else moveBody(P,dt,P.dash?0:hang?GRAV*.35:GRAV);if(P.landed&&P.fell>150){puff(P.x,P.y,4);Sound.fx('land');P.landT=.1}P.landT=(P.landT||0)-dt}
function drawHero(){if(P.home&&!P.dead&&(P.home.t>.4||(P.home.t*16|0)%2)){sprite(P.spirit().id+'_idle',(P.anim*8|0)%6,P.home.x,P.home.y-1,{flip:P.dir<0,flash:1,color:'#54a5f4',alpha:.4});dotRing(P.home.x,P.home.y,12,'#add8ef',Math.ceil(20*P.home.t/1.5),.3)}const id=P.spirit().id;let k=id+'_idle',f=(P.anim*8|0)%6;
  if(P.dead){k=id+'_death';f=Math.min(3,P.anim*5|0)}
  else if(P.act){k=P.act.def.anim;f=P.act.def.frames[P.act.i]}
  else if(P.dash){k=id+'_dash';f=Math.min(5,1+(P.dash.t/.2*5|0))}
  else if(P.stun>0){k=id+'_hurt';f=2}
  else if(!P.on){k=id+'_jump';f=P.vy<-60?2:P.vy<80?3:4}
  else if(Math.abs(P.vx)>5){k=id+'_walk';f=(P.anim*11|0)%8}
  else if(P.landT>0){k=id+'_jump';f=5}
  if(P.inv>0&&!P.act&&!P.dash&&(P.anim*20|0)%2)return;g.fillStyle='rgba(20,16,28,.28)';if(P.on)g.fillRect(Math.round(P.x)-7,Math.round(P.y),14,2);
  sprite(k,f,P.x,P.y-lift(k),{flip:P.dir<0,flash:P.flash>0,color:'#ff6060',over:P.buffs.length||P.hunt&&P.hunt.t>0?.18+.12*Math.sin(P.anim*12):0,overColor:'#ffb040'});
  const E=drawing()&&P.act.i===P.act.def.hold&&EDGE[k];
  // the blade gathers light, flares up once when it is full, and glows until he lets go
  if(E){const a=P.act,u=clamp((a.pull-.15)/(a.def.full-.15),0,1),q=a.full?a.lit:9,v=a.full?q<.14?1:.5+.22*Math.sin(q*9):u*.3;sprite('soldier_glow',E.f,P.x,P.y-lift(k),{flip:P.dir<0,alpha:v});
    if(q<.34){const w=q/.34,r=Math.round(13*(w<.3?w/.3:1-(w-.3)/.7)),s=Math.round(r*.4),x=Math.round(P.x+P.dir*E.tip[0]),y=Math.round(P.y+E.tip[1]);for(const[c,o]of[['#fff2b8',1],['#ffffff',0]]){g.fillStyle=c;g.fillRect(x-r+(o?0:2),y-o,Math.max(1,r*2+1-(o?0:4)),1+o*2);g.fillRect(x-o,y-r+(o?0:2),1+o*2,Math.max(1,r*2+1-(o?0:4)));for(let i=1;i<=s;i++)for(const[a,b]of[[1,1],[1,-1],[-1,1],[-1,-1]])g.fillRect(x+a*i,y+b*i,1,1)}}}
  else if(drawing()&&P.act.full&&(P.anim*5|0)%2){const x=Math.round(P.x+P.dir*11),y=Math.round(P.y)-7;g.fillStyle='#fff2b8';g.fillRect(x-2,y,5,1);g.fillRect(x,y-2,1,5);g.fillStyle='#ffffff';g.fillRect(x-1,y,3,1);g.fillRect(x,y-1,1,3)}
  if(ST.has('guard')&&P.shield<=0){g.fillStyle='rgba(200,220,240,.7)';for(let i=0;i<14;i++){const a=i/14*6.283+P.anim;g.fillRect(Math.round(P.x+Math.cos(a)*13),Math.round(P.y-9+Math.sin(a)*13),1,1)}}}
