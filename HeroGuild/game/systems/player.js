// The hero: movement, combo, dash, skills, swapping spirits.
const P={x:40,y:100,vx:0,vy:0,hw:5,dir:1,on:null,hp:100,act:null,push:null,buffs:[],inv:0,dash:null,charges:2,recharge:0,air:1,coyote:0,step:0,comboT:0,cds:[],swapCd:0,flash:0,shield:0,anim:0,spirits:[],cur:0,dead:false,
  spirit(){return this.spirits[this.cur]},box(){return[this.x-5,this.y-17,this.x+5,this.y]}};
function statsOf(){const s={attack:0,skill:0,cdr:0,crit:.05,critDmg:.5,hp:0,def:0,speed:0,swap:0,gold:0},add=o=>{for(const k in o)s[k]+=o[k]};
  for(const u of DATA.stages.guild)if(u.stats)for(let i=0;i<(Save.data.guild[u.id]||0);i++)add(u.stats);const tags={};
  if(Game.run)for(const id of Game.run.gear){const it=ITEM(id);add(it.stats);for(const t of it.tags)tags[t]=(tags[t]||0)+1}
  s.tags=tags;s.set=(t,n)=>(tags[t]||0)>=n;if(s.set('crit',2))s.crit+=.15;if(s.set('crit',4))s.critDmg+=.6;if(s.set('gale',2))s.speed+=.12;s.haste=s.set('gale',2)?1.12:1;s.maxHp=100+s.hp;s.dashes=s.set('gale',4)?3:2;s.cdr=Math.min(.5,s.cdr);return s}
const ITEM=id=>DATA.items.items.find(i=>i.id===id);let ST=null;
const refresh=()=>{const was=ST?ST.maxHp:0;ST=statsOf();if(was&&ST.maxHp>was)P.hp+=ST.maxHp-was;P.hp=Math.min(P.hp,ST.maxHp)};
function healHero(n){const b=P.hp;P.hp=Math.min(ST.maxHp,P.hp+n);if(P.hp>b){number(P.x,P.y-26,'+'+Math.round(P.hp-b),'#80e890');spark(P.x,P.y-8,5,'#80e890',40,.5,-60)}}
/** returns true if the blow landed */
function hurtHero(n,dir,src){if(P.inv>0&&P.dash)Town.learn('dash');if(P.dead||P.inv>0||Game.god)return false;
  if(P.act&&P.act.def.parry&&P.act.i<P.act.def.parry.until){P.act.mul=P.act.def.parry.mul;P.act.i=P.act.def.parry.until;P.act.t=0;P.act.fresh=true;P.inv=.7;Town.learn('parry');Game.stop=.12;shake(4);spark(P.x+P.dir*10,P.y-12,18,['#ffffff','#add8ef','#54a5f4'],150,.35);number(P.x,P.y-30,'!','#ffffff',2);Sound.fx('parry');return false}
  if(ST.set('iron',4)&&P.shield<=0){P.shield=12;P.inv=.6;spark(P.x,P.y-10,14,['#eef2f6','#9aa8b8'],110);Sound.fx('parry');return false}
  n=Math.max(1,Math.round(n*(1-Math.min(.6,ST.def))*(ST.set('iron',2)?.85:1)*Game.mercy()));if(W.room==='yard')n=Math.min(n,Math.ceil(P.hp)-1);P.hp-=n;P.inv=.9;P.flash=.12;number(P.x,P.y-26,n,'#ff7070');shake(4);Game.stop=.06;Sound.fx('hurt');UI.hurt();
  if(P.hp<=0&&Game.run.potion==='revive'){Game.run.potion=null;P.hp=Math.round(ST.maxHp*.5);endAct(true);P.inv=2.6;P.push=null;P.stun=0;Game.stop=.2;shake(6);spark(P.x,P.y-10,50,['#90dcff','#ffffff','#4a9cf0'],170,.8,0,2);Sound.fx('shine');UI.toast('复生灵药生效了');return true}
  if(P.hp<=0){P.hp=0;endAct(true);P.dead=true;P.anim=0;P.vx=0;Sound.fx('die');Game.died();return true}
  if(!P.act||P.act.kind==='combo'){endAct(true);P.push={vx:dir*130,t:.12};P.stun=.18}return true}
const actShift=()=>P.act&&P.act.def.shift?DATA.shift[P.act.def.anim][P.act.def.frames[P.act.i]]*P.dir:0;
function endAct(cut){if(!P.act)return;const s=actShift();P.act=null;if(s){const d=sign(s);for(let i=0;i<Math.abs(s);i+=2){const nx=clamp(P.x+d*2,P.hw,W.w-P.hw);if(W.groundAt(nx+d*4)<P.y-3)break;P.x=nx}}}
function begin(def,kind){endAct();P.act={def,kind,i:0,t:0,fresh:true,mul:1};P.dash=null}
const msOf=d=>Array.isArray(d.ms)?d.ms:d.frames.map(()=>d.ms);
function stepAct(dt){const a=P.act;if(!a)return;const q=Q(P.spirit().q),up=P.buffs.reduce((s,b)=>s+(b.stat==='attack'?b.add:0),0);
  if(a.fresh){a.fresh=false;const k=q.attack*(1+ST.attack+up)*(a.kind==='combo'?1:(1+ST.skill)*(a.kind==='skill'?q.power:Math.max(.85,q.power)))*a.mul;for(const e of a.def.fx)if(e.at===a.i)FXS[e.type](P,e,k)}
  if(a.def.land!==undefined&&a.i===a.def.land-1&&a.t>.12){if(P.on){a.i++;a.t=0;a.fresh=true}return void(a.t+=dt)}
  a.t+=dt*(a.kind==='combo'?ST.haste:1);const ms=msOf(a.def)[a.i]/1000;if(a.t>=ms){a.t-=ms;if(a.i+1>=a.def.frames.length)return endAct();a.i++;a.fresh=true}}
function swapSpirit(){if(P.spirits.length<2||P.swapCd>0)return false;endAct();P.cds[P.cur]=P.cds[P.cur]||[0,0,0];P.cur^=1;P.swapCd=6/(1+ST.swap);P.step=0;P.inv=Math.max(P.inv,.3);begin(SP(P.spirit().id).swap,'swap');
  const c=Q(P.spirit().q).color;spark(P.x,P.y-9,26,[c,'#ffffff','#9cd4ff'],140,.45);W.zones.push({t:0,life:.28,draw(z){const r=z.t/.28*34;g.globalAlpha=1-z.t/.28;g.fillStyle=c;for(let i=0;i<28;i++){const a=i/28*6.283;g.fillRect(Math.round(P.x+Math.cos(a)*r),Math.round(P.y-9+Math.sin(a)*r),2,2)}g.globalAlpha=1}});Sound.fx('swap');return true}
function useSkill(i){const S=skillsOf(P.spirit()),s=S[i];if(!s){if(i<3)UI.toast('史诗品质才有第三个技能');return false}const c=P.cds[P.cur]||(P.cds[P.cur]=[0,0,0]);if(c[i]>0)return false;c[i]=s.cd*Q(P.spirit().q).cooldown*(1-ST.cdr);begin(s,'skill');
  if(ST.set('holy',4)){const f=W.foes.filter(e=>e.hp>0).sort((a,b)=>Math.abs(a.x-P.x)-Math.abs(b.x-P.x))[0];if(f)W.zones.push({t:0,life:.4,step(z){if(!z.d&&z.t>.12){z.d=1;hurtFoe(f,18*Q(P.spirit().q).attack,{kb:0,dir:1,skill:true});Sound.fx('shine')}},draw(z){const w=z.t<.12?1:Math.round(9*(1-z.t/.4));g.fillStyle='#f4d87c';g.fillRect(Math.round(f.x)-w,Math.round(cam.y),w*2,Math.round(f.y-cam.y));g.fillStyle='#fffbe0';g.fillRect(Math.round(f.x-w/2),Math.round(cam.y),Math.max(1,w),Math.round(f.y-cam.y))}})}return true}
function drinkPotion(){const R=Game.run,p=R.potion&&POTION(R.potion);if(!p)return;if(p.auto)return UI.toast('这瓶会在倒下时自动生效');if(p.heal&&P.hp>=ST.maxHp)return UI.no('生命已满');R.potion=null;Sound.fx('pick');if(p.heal)healHero(p.heal);if(p.add){P.buffs.push({stat:'attack',add:p.add,t:p.t});spark(P.x,P.y-10,24,['#ffc850','#ff8040'],110,.5);Sound.fx('roar')}UI.toast('喝下'+p.name)}
function stepHero(dt){if(P.dead){P.anim+=dt;P.vx=0;moveBody(P,dt);return}
  P.anim+=dt;P.inv-=dt;P.flash-=dt;P.shield-=dt;P.swapCd-=dt;P.comboT-=dt;P.stun=(P.stun||0)-dt;P.buffs=P.buffs.filter(b=>(b.t-=dt)>0);for(const c of P.cds)if(c)for(let i=0;i<3;i++)c[i]=Math.max(0,c[i]-dt);
  if(W.room==='yard'){P.hp=Math.min(ST.maxHp,P.hp+dt*20);for(const c of P.cds)if(c)for(let i=0;i<3;i++)c[i]=Math.max(0,c[i]-dt*2)}
  if(P.charges<ST.dashes){P.recharge+=dt;if(P.recharge>.85){P.recharge=0;P.charges++}}else P.charges=ST.dashes;
  const mv=(Input.held('right')?1:0)-(Input.held('left')?1:0),free=P.stun<=0,locked=P.act&&P.act.def.shift;
  if(free&&!locked){
    if(P.charges>0&&Input.hit('dash')){endAct();if(mv)P.dir=mv;P.dash={t:0};P.charges--;P.recharge=0;P.inv=Math.max(P.inv,.24);P.push=null;puff(P.x-P.dir*6,P.y,5,-P.dir);Sound.fx('dash')}
    if(Input.hit('swap'))swapSpirit();if(Game.mode==='run'&&Input.hit('potion'))drinkPotion();
    for(let i=0;i<3;i++)if(!P.dash&&(!P.act||P.act.kind==='combo')&&Input.hit('skill'+(i+1))){if(mv)P.dir=mv;useSkill(i)}}
  P.coyote=P.on?.09:P.coyote-dt;if(P.on)P.air=1;
  if(free&&(!P.act||P.act.kind==='combo')&&Input.hit('jump')){if(P.on&&P.on!=='ground'&&Input.held('down')){P.drop=.18;P.on=null;P.vy=60}
    else if(P.coyote>0||P.air>0){const second=P.coyote<=0;if(second){P.air--;puff(P.x,P.y,4)}else puff(P.x,P.y,3);endAct();P.dash=null;P.vy=second?-240:-268;P.coyote=0;P.on=null;P.jumpT=0;Sound.fx('jump')}}
  if(P.vy<-90&&!Input.held('jump')&&!P.act&&!P.push)P.vy+=900*dt;
  if(free&&!P.dash&&!P.act&&(Input.hit('attack',.2)||Input.held('attack'))){const C=SP(P.spirit().id).combo;if(P.comboT<=0)P.step=0;if(mv)P.dir=mv;begin(C[P.step%C.length],'combo');P.step=(P.step+1)%C.length;P.comboT=.75}
  stepAct(dt);const sp=SP(P.spirit().id).speed*(1+ST.speed);
  if(P.dash){P.dash.t+=dt;P.vx=P.dir*285;P.vy=Math.min(P.vy,0)*0;if(P.dash.t>.2){P.dash=null;P.vx=P.dir*sp}}
  else if(P.push){P.vx=P.push.vx;if((P.push.t-=dt)<=0)P.push=null}
  else if(P.act)P.vx=mv*sp*(P.act.def.parry||P.act.def.shift?0:P.on?.22:.75);
  else{P.vx=mv*sp;if(mv)P.dir=mv}
  if(P.stun>0&&!P.push)P.vx=0;const hang=P.act&&!P.on&&P.act.kind!=='swap'&&P.act.def.land===undefined&&P.vy>0;moveBody(P,dt,P.dash?0:hang?GRAV*.35:GRAV);if(P.landed&&P.fell>150){puff(P.x,P.y,4);Sound.fx('land');P.landT=.1}P.landT=(P.landT||0)-dt}
function drawHero(){const id=P.spirit().id;let k=id+'_idle',f=(P.anim*8|0)%6;
  if(P.dead){k=id+'_death';f=Math.min(3,P.anim*5|0)}
  else if(P.act){k=P.act.def.anim;f=P.act.def.frames[P.act.i]}
  else if(P.dash){k=id+'_dash';f=Math.min(5,1+(P.dash.t/.2*5|0))}
  else if(P.stun>0){k=id+'_hurt';f=2}
  else if(!P.on){k=id+'_jump';f=P.vy<-60?2:P.vy<80?3:4}
  else if(Math.abs(P.vx)>5){k=id+'_walk';f=(P.anim*11|0)%8}
  else if(P.landT>0){k=id+'_jump';f=5}
  if(P.inv>0&&!P.act&&!P.dash&&(P.anim*20|0)%2)return;g.fillStyle='rgba(20,16,28,.28)';if(P.on)g.fillRect(Math.round(P.x)-7,Math.round(P.y),14,2);
  sprite(k,f,P.x,P.y+1,{flip:P.dir<0,flash:P.flash>0,color:'#ff6060',over:P.buffs.length?.18+.12*Math.sin(P.anim*12):0,overColor:'#ffb040'});
  if(ST.set('iron',4)&&P.shield<=0){g.fillStyle='rgba(200,220,240,.7)';for(let i=0;i<14;i++){const a=i/14*6.283+P.anim;g.fillRect(Math.round(P.x+Math.cos(a)*13),Math.round(P.y-9+Math.sin(a)*13),1,1)}}}
