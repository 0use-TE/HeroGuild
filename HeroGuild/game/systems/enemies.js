// Enemies and bosses. Numbers live in data/enemies.json; a "brain" is a function here.
const FOE=id=>DATA.enemies[id];
function spawn(id,x,y,o={}){const d=FOE(id),e={id,d,x,y,vx:0,vy:0,hw:d.boss?22:7,dir:x>P.x?-1:1,on:null,max:d.hp,hp:d.hp,anim:rnd(0,1),act:null,stun:0,flash:0,cd:rnd(.2,.8),born:0,burn:0,freeze:0,think:0,phase:0,...o};
  e.max=e.hp=Math.round(d.hp*Game.scale());W.foes.push(e);if(!d.boss){puff(x,y,8);spark(x,y-8,8,['#c8b0ff','#8a70d0'],60,.4)}return e}
/** by: combo | skill | swap | left. brk: how hard the blow is on armour. fire: sets alight */
function hurtFoe(e,dmg,{kb=0,dir=1,by='',brk=0,fire=false,dot=false}={}){if(e.hp<=0||e.born<.3&&e.d.boss||Feel.block(e,dir,by,brk,dot))return;const open=e.broken>0,iron=e.d.armor&&!e.d.dummy&&!open;let shard=false;
  if(!dot){dmg*=rnd(.94,1.06);if(fire)e.burn=3;if(e.freeze>0&&ST.has('icebook')){e.freeze=0;dmg+=32;shard=true;spark(e.x,e.y-10,24,['#ffffff','#e4f8ff','#7cc4f0'],150,.45,240,2);Sound.fx('glass')}
    if(open)dmg*=1.35;else if(iron&&!brk)dmg*=.4;
    if(e.d.boss&&!open)e.guard=(e.guard||0)+(brk||(by==='skill'?4:by==='combo'?1.5:.8));if(HASTE[by])P.swapCd=Math.max(0,P.swapCd-HASTE[by])}
  dmg=Math.max(1,Math.round(dmg));e.hp-=dmg;if(e.d.dummy){e.hp=e.max;kb=0}e.flash=.08;const big=!dot&&(open||shard);if(by===MARK)tally(e,e.x,e.y+e.d.body[1]-10,dmg,open?'#ffd850':'#a8dcff',big?2:1,big?'!':'');else number(e.x,e.y+e.d.body[1]-4,dmg+(big?'!':''),dot?'#ffa050':shard?'#a8e8ff':open?'#ffd850':iron&&!brk?'#9aa8b8':by==='combo'?'#ffffff':'#a8dcff',big?2:1);if(!dot){spark(e.x-dir*3,e.y+e.d.body[1]/2,5,iron&&!brk?['#c8d4e0','#ffffff']:['#ffffff','#ffe8b0'],110,.25);Sound.fx('hit');Game.stat.dmg+=dmg}
  if(e.hp>0&&(iron&&brk||e.d.boss&&!open&&e.guard>=100))crack(e);
  if(!e.d.boss&&!dot){const set=e.act&&e.act.i>=1;if(!e.d.dummy&&!iron&&(kb>=170||!set&&!(e.poise>0))){e.act=null;e.stun=Math.max(e.stun,.24);if((e.combo=(e.combo||0)+1)>=3){e.combo=0;e.poise=1.1}}e.kick={vx:dir*kb*(iron?.35:1),t:.12};if(e.d.brain==='fly')e.vy=-40}
  if(e.hp<=0){e.hp=0;e.act=null;e.dead=0;e.vx=0;if(e.burn>0&&ST.has('lava')){spark(e.x,e.y-8,30,['#ffd070','#f0803c','#a83c28'],160,.4,0,2);Sound.fx('boom');for(const f of [...W.foes])if(f!==e&&f.hp>0&&Math.hypot(f.x-e.x,f.y-e.y)<50)hurtFoe(f,25,{kb:120,dir:sign(f.x-e.x),by:'left',fire:true})}Game.killed(e)}
  if(!dot)Feel.struck(e,dir,kb,by)}
/** armour bursts, or a boss loses his footing: for a moment he does nothing and takes more */
function crack(e){e.broken=e.d.boss?2.6:2.4;e.brokenMax=e.broken;e.guard=0;e.act=null;e.warn=0;e.vx=0;e.stun=e.d.boss?0:1.3;if(e.d.boss)e.st=null;Game.stat.breaks=(Game.stat.breaks||0)+1;Game.stop=Math.max(Game.stop,.13);shake(6);Sound.fx('glass');Sound.fx('parry');const y=e.y+(e.d.body[1])/2;spark(e.x,y,34,['#ffffff','#c8d4e0','#ffd860'],190,.55,320,2);W.zones.push({t:0,life:.25,draw(q){const r=q.t/.25;g.globalAlpha=1-r;dotRing(e.x,y,10+r*46,'#ffd860',40,.8);g.globalAlpha=1}});if(ST.has('judge'))healHero(8)}
const near=(e,r)=>Math.abs(P.x-e.x)<r&&Math.abs(P.y-e.y)<30;
const strike=(e,b,dmg=e.d.dmg)=>{Studio.mark(boxOf(e,b),'#ff6060');if(overlap(boxOf(e,b),P.box()))hurtHero(dmg,sign(P.x-e.x)||e.dir,e)};
function startAttack(e){const A=e.d.attack;e.dir=sign(P.x-e.x);e.act={A,i:0,t:0,name:A.anim};e.cd=A.cd*rnd(.8,1.3);e.vx=0;e.warn=.35}
function stepAttack(e,dt){const a=e.act,A=a.A;a.t+=dt*1000;if(e.d.brain==='archer')aimBow(e);else if(e.d.brain==='slinger')throwStone(e);if(a.t<A.ms[a.i])return;a.t=0;a.i++;if(a.i===A.hit){e.kick={vx:e.dir*A.lunge,t:.13};if(e.d.brain==='fly')e.vy=30;Sound.fx('swing');strike(e,A.box)}else if(a.i===A.hit+1&&!P.dead)strike(e,A.box);if(a.i>=A.ms.length)e.act=null}
const BRAIN={
  // straw men stay where they were planted; one of them swings a stick
  dummy(e){e.vx=0;e.x=e.home;if(e.d.attack&&e.cd<=0&&near(e,e.d.attack.range+6))startAttack(e)},
  walk(e,dt){const see=Math.abs(P.x-e.x)<e.d.sight&&!P.dead;if(see){e.dir=sign(P.x-e.x);if(near(e,e.d.attack.range)){e.vx=0;if(e.cd<=0&&!Feel.waits())startAttack(e);return}const gap=Math.abs(P.x-e.x);e.vx=gap<8?0:e.dir*e.d.speed;
      if(e.on&&(e.wall&&e.vx||P.y<e.y-24&&gap<70&&P.on&&Math.random()<dt*1.4))e.vy=-275;else if(e.on&&e.on!=='ground'&&P.y>e.y+20&&gap<60)e.drop=.2}
    else{if((e.think-=dt)<0){e.think=rnd(1,2.4);e.go=pick([-1,0,0,1])}e.vx=(e.go||0)*e.d.speed*.5;if(e.go)e.dir=e.go;if(e.wall)e.go=-e.go;if(e.on&&e.on!=='ground'&&(e.x<e.on.x+4||e.x>e.on.x+e.on.w-4)){e.go=e.x<e.on.x+4?1:-1;e.dir=e.go}}},
  hop(e,dt){const see=Math.abs(P.x-e.x)<e.d.sight&&!P.dead;if(see&&near(e,e.d.attack.range)&&e.on){e.vx=0;if(e.cd<=0)startAttack(e);else e.dir=sign(P.x-e.x);return}
    if(e.on){e.vx=0;if((e.think-=dt)<0){e.think=rnd(.5,1.1);e.dir=see?sign(P.x-e.x):pick([-1,1]);e.vy=e.wall||see&&P.y<e.y-20?-270:-150;e.hopV=e.dir*e.d.speed*1.7;if(see&&e.on!=='ground'&&P.y>e.y+20){e.drop=.2;e.vy=20}}}else e.vx=e.hopV||0},
  fly(e,dt){const ty=P.y-26+Math.sin(W.t*2.4+e.max+e.x*.01)*9,see=!P.dead&&Math.abs(P.x-e.x)<e.d.sight;e.dir=sign(P.x-e.x);if(see&&near(e,e.d.attack.range)&&e.cd<=0){startAttack(e);e.vy=40;return}
    const want=see?P.x-e.dir*(e.cd>0?38:10):e.x+Math.sin(W.t+e.max)*20;e.vx=clamp((want-e.x)*2.5,-e.d.speed,e.d.speed);e.vy=clamp((ty+(e.cd<=0?16:0)-e.y)*3,-60,60)},
  // ---- slime king: short hops, a high slam that sends a wave both ways, a volley of slime, calls for help twice
  slimeKing(e,dt){const S=e.st||(e.st={n:'rest',t:.9,last:''}),hot=e.hp<e.max*.5,sp=hot?1.25:1;S.t-=dt*sp;const next=(n,t)=>{S.n=n;S.t=t;S.f=0;S.u=0};
    if(e.phase<2&&e.hp<e.max*(e.phase?.33:.66)){e.phase++;for(const s of[-1,1])spawn('slime',clamp(e.x+s*50,14,W.w-14),e.y);Sound.fx('splat')}
    if(S.n==='rest'){e.pose=['sking_idle',(W.t*7|0)%6];e.vx=0;e.dir=sign(P.x-e.x);if(S.t<0){const o=(Math.abs(P.x-e.x)<84?['blade','blade','hop','slam','spit']:['hop','slam','spit']).filter(k=>k!==S.last),k=pick(o);S.last=k;S.left=k==='hop'?3:1;next(k,k==='slam'?.62:k==='hop'?.3:k==='blade'?9:.5);if(k==='slam')e.warn=.55;if(k==='blade'){e.warn=.75;Sound.fx('rise')}}}
    // the arm he has learned to grow: up, back, down. The blade sticks in the ground, and that is the moment to hit him
    else if(S.n==='blade'){const u=S.u+=dt*sp,i=[.2,.36,.82,.92,1.75,1.95].findIndex(t=>u<t);e.vx=0;if(u<.36)e.dir=sign(P.x-e.x);if(i<0)return next('rest',.45);e.pose=['sking_blade',i];if(i===3||i===4&&S.f<2){if(!S.f){e.kick={vx:e.dir*130,t:.1};shake(6);Sound.fx('swing');Sound.fx('door');puff(e.x+e.dir*50,e.y,10,e.dir)}if(S.f<2){S.f++;strike(e,[2,-52,66,4],15)}}}
    else if(S.n==='hop'||S.n==='slam'){const big=S.n==='slam';e.pose=['sking_jump',S.t>.25?0:1];e.vx=0;if(S.t<0){e.vy=big?-430:-215;e.on=null;e.dir=sign(P.x-e.x);e.vx=clamp((P.x-e.x)/(big?1.05:.54),-190,190);S.big=big;Sound.fx('leap');next('air',9)}}
    else if(S.n==='air'){e.pose=['sking_jump',e.vy<-60?2:e.vy<60?3:4];if(S.big&&e.vy>-40&&!S.f){S.f=1;e.vx*=.2;e.vy=120}if(e.vy>40)strike(e,[-26,-34,26,2]);
      if(e.on){e.vx=0;shake(S.big?6:3);Sound.fx('splat');spark(e.x,e.y-3,S.big?26:12,['#a0c537','#63ab3f','#3b7d4f'],130,.45,260,2);strike(e,[-36,-16,36,2]);if(S.big)for(const s of[-1,1])shoot({x:e.x+s*30,y:e.y,vx:s*125,kind:'wave',team:'foe',dmg:9,life:1.1,pierce:1});S.left--;next('land',.26)}}
    else if(S.n==='land'){e.pose=['sking_jump',S.t>.12?5:6];if(S.t<0){if(S.left>0)next('hop',.22);else next('rest',S.big?1.15:.7)}}
    else if(S.n==='spit'){e.pose=['sking_spit',S.t>.25?0:1];if(S.t<0&&!S.f){S.f=1;S.t=.55;e.dir=sign(P.x-e.x);const n=hot?7:5;for(let i=0;i<n;i++)shoot({x:e.x+e.dir*14,y:e.y-34,vx:e.dir*rnd(.55,1.35)*Math.max(60,Math.abs(P.x-e.x)*.9),vy:rnd(-230,-150),grav:420,kind:'ball',team:'foe',dmg:8,life:4});Sound.fx('splat')}if(S.f){e.pose=['sking_spit',S.t>.2?2:4];if(S.t<0)next('rest',.8)}}},
  // ---- goblin king: sweep, spinning chase, leaping axe, and a horn call when he is losing
  goblinKing(e,dt){const S=e.st||(e.st={n:'rest',t:1,last:''}),hot=e.hp<e.max*.45,sp=hot?1.25:1;S.t-=dt*sp;const next=(n,t)=>{S.n=n;S.t=t;S.i=0;S.k=0},gap=Math.abs(P.x-e.x),anim=(k,ms)=>{S.k+=dt*1000*sp;while(S.k>ms[S.i]&&S.i<ms.length){S.k-=ms[S.i];S.i++;S.fresh=true}e.pose=[k,Math.min(S.i,ms.length-1)];return S.i>=ms.length};
    if(S.n==='rest'){const w=gap>46&&S.t<.7;e.dir=sign(P.x-e.x);e.vx=w?e.dir*e.d.speed*sp:0;e.pose=w?['gking_walk',(W.t*9|0)%8]:['gking_idle',(W.t*8|0)%6];
      if(e.phase<2&&e.hp<e.max*(e.phase?.3:.62)){e.phase++;next('call',1);e.vx=0;e.warn=.5;Sound.fx('roar');return}
      if(S.t<0){const o=(gap<62?['sweep','sweep','spin','leap']:['spin','leap','leap']).filter(k=>k!==S.last||k==='sweep'),k=pick(o);S.last=k;e.vx=0;e.warn=.4;next(k,9)}}
    else if(S.n==='sweep'){if(anim('gking_attack01',[150,170,190,80,80,110,140]))return next('rest',.75);if(S.fresh){S.fresh=false;if(S.i===3){e.kick={vx:e.dir*150,t:.12};Sound.fx('swing')}if(S.i===3||S.i===4)strike(e,[-14,-40,62,4])}}
    else if(S.n==='spin'){if(S.i<1){if(S.k>420)S.i=1;else S.k+=dt*1000*sp;e.pose=['gking_attack02',0];S.spin=0;S.tick=0;return}S.spin+=dt;const f=1+(S.spin*16|0)%9;e.pose=['gking_attack02',f];e.vx=clamp((P.x-e.x)*3,-105,105)*sp;if((S.tick-=dt)<0){S.tick=.16;strike(e,[-52,-28,52,4],10);Sound.fx('swing')}if(S.spin>1.7){e.vx=0;next('tired',1.2)}}
    else if(S.n==='tired'){e.pose=['gking_attack02',10];if(S.t<0)next('rest',.5)}
    else if(S.n==='leap'){if(!S.up){S.k+=dt*1000*sp;e.pose=['gking_attack03',S.k<160?0:1];if(S.k>430){S.up=1;e.vy=-330;e.on=null;e.dir=sign(P.x-e.x);e.vx=clamp((P.x-e.dir*24-e.x)/.8,-210,210);Sound.fx('leap')}}
      else if(S.up===1){e.pose=['gking_attack03',e.vy<0?2:3];if(e.on){S.up=2;S.k=0;e.vx=0;shake(6);Sound.fx('door');strike(e,[-20,-52,66,6],17);puff(e.x+e.dir*36,e.y,12);for(const s of hot?[-1,1]:[e.dir])shoot({x:e.x+s*34,y:e.y,vx:s*165,kind:'wave',team:'foe',dmg:10,life:1})}}
      else{S.k+=dt*1000;e.pose=['gking_attack03',Math.min(8,4+(S.k/110|0))];if(S.k>620){S.up=0;next('rest',.6)}}}
    else if(S.n==='call'){e.pose=['gking_attack03',1];if(S.t<.4&&!S.i){S.i=1;shake(3);for(const s of[-1,1])spawn(e.phase>1&&s>0?'heavy':'goblin',clamp(P.x+s*90,16,W.w-16),W.groundAt(clamp(P.x+s*90,16,W.w-16)))}if(S.t<0)next('rest',.6)}}};
function stepFoes(dt){sweep('foes',e=>{e.anim+=dt;e.flash-=dt;e.cd-=dt;e.born+=dt;e.warn=(e.warn||0)-dt;e.freeze-=dt;e.poise=(e.poise||0)-dt;e.held=(e.held||0)-dt;e.down=(e.down||0)-dt;if(e.freeze<=0)e.broken=(e.broken||0)-dt;
    if(e.hp<=0){e.dead+=dt;if(e.d.brain==='fly')moveBody(e,dt);else moveBody(e,dt);return e.dead<(e.d.boss?2.2:.9)}
    if(e.burn>0){const b=e.burn;e.burn-=dt;if(Math.ceil(b*2)!==Math.ceil(e.burn*2)){hurtFoe(e,4,{dot:true});if(e.hp<=0)return true}if(Math.random()<.3)spark(e.x+rnd(-6,6),e.y-6,1,['#ffd070','#f0803c'],20,.4,-80)}
    if(e.freeze>0&&!e.d.boss){e.vx=0;if(e.d.brain!=='fly')moveBody(e,dt);return true}const k=e.freeze>0?dt*.5:dt;
    if(e.d.boss){if(e.broken>0){e.vx=0;e.pose=IMG[e.id+'_hurt']?[e.id+'_hurt',e.brokenMax-e.broken<.25?1:2]:[e.id+'_jump',6]}else if(e.born>1.1&&!P.dead&&!Studio.still)BRAIN[e.d.brain](e,k);else{e.vx=0;e.pose=[e.id+'_idle',(W.t*7|0)%6]}}
    else if(e.air){e.stun-=dt;e.vx=e.air.vx;Feel.fly(e)}else if(e.stun>0){e.stun-=dt;e.vx=0}else if(e.act){e.vx=0;stepAttack(e,k)}else if(Studio.still)e.vx=0;else if(e.born>.45)BRAIN[e.d.brain](e,k);
    const v=e.vx;if(e.kick){e.vx+=e.kick.vx;if((e.kick.t-=dt)<=0)e.kick=null}
    if(e.d.brain==='fly'){e.x=clamp(e.x+e.vx*dt,8,W.w-8);e.y=clamp(e.y+e.vy*dt,24,W.groundAt(e.x));if(e.stun>0||e.act)e.vy*=.94}else moveBody(e,dt);const w=e.wall;e.vx=v;e.wall=w;return true});Feel.apart(dt)}
function drawFoe(e){const s=e.bare?'skel':e.d.sheet;drawAim(e);let k=s+'_idle',f=(e.anim*7|0)%frames(s+'_idle'),alpha=1;
  if(e.hp<=0){k=s+'_death';f=Math.min(3,e.dead*(e.d.boss?2.4:7)|0);alpha=clamp((e.d.boss?2.2:.9)*2-e.dead*2,0,1)}
  else if(e.d.boss){if(e.pose)[k,f]=e.pose}else if(e.act){k=e.act.name;f=e.act.i}else if(e.air){k=s+'_hurt';f=2}else if(e.down>0&&e.stun>.12&&e.d.bony){k='skel_death';if(s==='skar')k='skar_death';f=e.stun>.24?2:1}else if(e.held>0){k='sksh_block';f=1}else if(e.stun>0){k=s+'_hurt';f=2}else if(Math.abs(e.vx)>4||e.d.brain==='fly'){k=s+'_walk';f=(e.anim*9|0)%frames(k)}
  if(e.born<.4&&!e.d.boss)alpha=e.born/.4;if(e.hp>0&&e.d.brain!=='fly'){g.fillStyle='rgba(20,16,28,.28)';const gy=W.groundAt(e.x),w=e.d.boss?e.d.body[2]+4:9;g.fillRect(Math.round(e.x)-w,Math.round(e.on?e.y:gy),w*2,2)}
  sprite(k,f,e.x+(e.flash>0&&Game.stop>0?(Game.stop*60&1)*2-1:0),e.y+1,{flip:e.dir<0,flash:e.flash>0&&!e.d.boss,alpha,over:e.freeze>0?.55:e.d.boss&&e.flash>0?.2:0,overColor:e.freeze>0?'#7cc4f0':'#ffffff'});
  drawCuts(e);
  if(e.warn>0&&e.hp>0){const x=Math.round(e.x),y=Math.round(e.y+e.d.body[1]-(e.d.boss?26:12));g.fillStyle='#14101c';g.fillRect(x-2,y-8,4,11);g.fillStyle='#ff5040';g.fillRect(x-1,y-7,2,6);g.fillRect(x-1,y,2,2)}
  if(e.broken>0&&e.hp>0)for(let i=0;i<3;i++){const a=W.t*5+i*2.09,x=Math.round(e.x+Math.cos(a)*(e.d.boss?18:9)),y=Math.round(e.y+e.d.body[1]-(e.d.boss?8:12)+Math.sin(a)*3);g.fillStyle='#14101c';g.fillRect(x-2,y-1,5,3);g.fillRect(x-1,y-2,3,5);g.fillStyle='#ffd860';g.fillRect(x-1,y,3,1);g.fillRect(x,y-1,1,3)}
  if(e.d.armor&&!e.d.dummy&&!(e.broken>0)&&e.hp>0){const x=Math.round(e.x)-8,y=Math.round(e.y+e.d.body[1])-10;g.fillStyle='#14101c';g.fillRect(x-1,y-1,18,4);g.fillStyle='#c8dcf0';g.fillRect(x,y,16,2);g.fillStyle='#7c98b8';g.fillRect(x+5,y,1,2);g.fillRect(x+10,y,1,2)}
  if(!e.d.boss&&e.hp>0&&e.hp<e.max){const x=Math.round(e.x)-8,y=Math.round(e.y+e.d.body[1])-6;g.fillStyle='#14101c';g.fillRect(x-1,y-1,18,4);g.fillStyle='#5a2430';g.fillRect(x,y,16,2);g.fillStyle='#e8505c';g.fillRect(x,y,Math.ceil(16*e.hp/e.max),2)}}
