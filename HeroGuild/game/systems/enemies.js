// Enemies and bosses. Numbers live in data/enemies.json; a "brain" is a function here.
const FOE=id=>DATA.enemies[id];
/** what has wings, or never needed any */
const flies=e=>e.d.brain==='fly'||e.d.brain==='wisp';
/** a king once the crown has stood him up again wears another skin */
const skin=e=>e.raged?e.id+'2':e.id;
function spawn(id,x,y,o={}){const d=FOE(id),e={id,d,x,y,vx:0,vy:0,hw:d.boss?22:7,dir:x>P.x?-1:1,on:null,max:d.hp,hp:d.hp,anim:rnd(0,1),act:null,stun:0,flash:0,cd:rnd(.2,.8),born:0,burn:0,freeze:0,think:0,phase:0,...o};
  e.max=e.hp=Balance.hp(d,Balance.current());W.foes.push(e);if(!d.boss){puff(x,y,8);spark(x,y-8,8,['#c8b0ff','#8a70d0'],60,.4)}return e}
// Remember a shooter beyond sight. This only extends pursuit, never attack range.
const RANGED_ALERT_SECONDS=5;
const seesHero=e=>!P.dead&&(Math.abs(P.x-e.x)<e.d.sight||e.alertUntil>W.t);
const BASE_BURN={seconds:3,rate:2,dmg:2};
/** by: combo | skill | swap | left. brk: how hard the blow is on armour. fire: sets alight. */
function hurtFoe(e,dmg,{kb=0,hitStun=.24,ranged=false,dir=1,by='',brk=0,guardScale=1,fire=false,dot=false,pin=0,cast,shieldDamage}={}){
  if(e.hp<=0||e.born<.3&&e.d.boss||e.hpGate&&e.hp<=e.hpGate)return;
  if(ranged&&!e.d.boss&&!e.d.dummy)e.alertUntil=W.t+RANGED_ALERT_SECONDS;
  // A blocked hit also stops its caller from applying a pin or stun.
  if(Feel.block(e,dir,by,cast,dot,shieldDamage))return false;
  if(e.fall)return;
  const open=e.broken>0,iron=e.d.armor&&!e.d.dummy&&!open;let shard=false,crit=false;if(brk)brk*=1+ST.brk;
  if(!dot){const E=hitPower(e,by,dir);crit=E[1];dmg*=(Tarot.even?1:rnd(.94,1.06))*E[0];if(fire)e.burn=Math.max(e.burn||0,BASE_BURN.seconds*(by==='combo'?Math.max(1,ST.count('ember')):1));if(e.freeze>0&&ST.has('icebook')){e.freeze=0;dmg+=20*ST.count('icebook');shard=true;spark(e.x,e.y-10,24,['#ffffff','#e4f8ff','#7cc4f0'],150,.45,240,2);Sound.fx('glass')}
    if(open)dmg*=1.35;else if(iron&&!brk)dmg*=.4;
    // Scale copied hits after the fallback so the armour-breaking flag stays intact.
    if(e.d.boss&&!open)e.guard=(e.guard||0)+guardScale*(brk||(by==='skill'?4:by==='combo'?1.5:.8));}
  const had=e.hp;dmg=Math.max(1,Math.round(dmg));if(e.hpGate)dmg=Math.min(dmg,e.hp-e.hpGate);e.hp-=dmg;
  if(!dot&&by==='combo'){
    // Only the combo finisher grants light, once even if it hits a crowd.
    if(dmg>0&&cast?.last&&cast===P.act&&!cast.lightGranted&&P.spirit().id==='templar'){
      cast.lightGranted=true;Templar.gain()
    }
    Arsenal.echo(e,dmg)
  }
  if(!dot)onHit(e,by);if(!dot&&ST.has('axe')&&Charm.axe(e))e.hp=0;Game.stat.dmg+=had-Math.max(0,e.hp);if(!dot&&by!=='left'&&!e.d.dummy)Tools.leech(had-Math.max(0,e.hp));if(e.d.dummy){
    e.hp=e.max;kb=0;
    if(!dot&&!e.act){e.swayUntil=W.t+.21;e.swayDir=-dir}
  }
  const top=e.d.dummy?-34:e.d.body[1];
  e.flash=.08;const big=!dot&&(open||shard||crit);if(by===MARK)tally(e,e.x,e.y+top-10,dmg,open?'#ffd850':'#a8dcff',big?2:1,big?'!':'');else number(e.x,e.y+top-4,dmg+(big?'!':''),dot?'#ffa050':shard?'#a8e8ff':crit?'#ff8c70':open?'#ffd850':iron&&!brk?'#9aa8b8':by==='combo'?'#ffffff':'#a8dcff',big?2:1);if(!dot){spark(e.x-dir*3,e.y+e.d.body[1]/2,5,iron&&!brk?['#c8d4e0','#ffffff']:['#ffffff','#ffe8b0'],110,.25);Sound.fx(iron?'armor':'hit')}
  if(e.hp>0&&(iron&&brk||e.d.boss&&!open&&staggerReady(e)&&!slimeSliding(e)))crack(e);
  // A close hit interrupts a shooter even after aim lock or between throws.
  // Projectiles that already left the hand stay in flight.
  const pressured=!dot&&(e.d.brain==='archer'||e.d.brain==='slinger')&&near(e,44);
  if(pressured){
    e.act=null;e.aim=null;e.warn=0;e.combo=0;e.poise=0;
    const recovery=.6;
    e.cd=Math.max(e.cd,recovery);
    // The archer's retreat shot uses its own timer.
    if(e.d.moves)e.specialCd=Math.max(e.specialCd||0,recovery);
  }
  // pin: a blow out of a whirl. Whoever is light enough is held in it, however often he has been hit
  if(pin&&!e.d.boss&&!e.d.dummy&&!iron){e.act=null;e.warn=0;e.stun=Math.max(e.stun,pin);e.kick={vx:clamp((P.x+(sign(e.x-P.x)||1)*21-e.x)*6,-70,70),t:.1};if(flies(e))e.vy=clamp((P.y-14-e.y)*4,-60,60)}
  else if(!e.d.boss&&!dot){
    const set=e.act&&!e.act.dive&&!e.act.until&&e.act.i>=1&&kb<180;
    if(!e.d.dummy&&!iron&&!set&&(kb>=180||!(e.poise>0))){
      e.act=null;e.stun=Math.max(e.stun,hitStun);
      if(!pressured&&(e.combo=(e.combo||0)+1)>=2){e.combo=0;e.poise=1.3;e.cd=Math.min(e.cd,.1)}
    }
    e.kick={vx:dir*kb*(iron||set?.35:1),t:.12};
    if(flies(e))e.vy=-40
  }
  if(e.hp<=0){if(e.d.rage&&!e.raged)return Crown.fall(e);e.hp=0;e.act=null;e.dead=0;e.vx=0;if(e.burn>0&&ST.has('lava')){Fire.burst(e.x,e.y);Sound.fx('boom');Feel.still=true;for(const f of [...W.foes])if(f!==e&&f.hp>0&&Math.hypot(f.x-e.x,f.y-e.y)<50)hurtFoe(f,14*ST.count('lava'),{kb:120,dir:sign(f.x-e.x),by:'left',fire:true});Feel.still=false}if(ST.has('soul'))Charm.tooth();Game.killed(e)}
  if(e.d.boss)Heart.boss(e);if(!dot)Feel.struck(e,dir,kb,by,cast)}
/** armour bursts, or a boss loses his footing: for a moment he does nothing and takes more */
/** a boss: how much it takes to stagger him, the first time and the next, and how often in one fight */
const STAGGER={most:2,need:[100,180]};
const staggerReady=e=>e.staggerNeed?e.guard>=e.staggerNeed:(e.cracks||0)<STAGGER.most&&e.guard>=STAGGER.need[e.cracks||0];
function crack(e){if(e.d.boss)e.cracks=(e.cracks||0)+1;e.broken=e.d.stagger??(e.d.boss?2.6:2.4);e.brokenMax=e.broken;e.guard=0;e.act=null;e.warn=0;e.vx=0;e.stun=e.d.boss?0:1.3;if(e.d.boss)e.st=null;Game.stat.breaks=(Game.stat.breaks||0)+1;Game.stop=Math.max(Game.stop,.13);shake(6);Sound.fx('glass');Sound.fx('parry');const y=e.y+(e.d.body[1])/2;spark(e.x,y,34,['#ffffff','#c8d4e0','#ffd860'],190,.55,320,2);W.zones.push({t:0,life:.25,draw(q){const r=q.t/.25;g.globalAlpha=1-r;dotRing(e.x,y,10+r*46,'#ffd860',40,.8);g.globalAlpha=1}});}
const near=(e,r)=>!View.off(e,P,10)&&Math.abs(P.x-e.x)<r&&Math.abs(P.y-e.y)<30;
/** where the slime king comes down in his three slams: at the hero, but never close to where he took off; with a wall at his nose he goes the other way */
const slamSpot=(e,far)=>{const room=s=>s>0?W.w-40-e.x:e.x-40;let d=sign(P.x-e.x)||e.dir;if(room(d)<80)d=-d;return e.x+d*Math.min(room(d),clamp(Math.abs(P.x-e.x),90,far))};
const strike=(e,b,dmg=e.d.dmg)=>{Studio.mark(boxOf(e,b),'#ff6060');if(!View.off(e,P,13)&&overlap(boxOf(e,b),P.box()))hurtHero(dmg,sign(P.x-e.x)||e.dir,e)};
function startAttack(e){const A=e.d.attack;e.dir=sign(P.x-e.x);e.act={A,i:0,t:0,name:e.bare?'skel_attack01':A.anim};e.cd=A.cd*rnd(.8,1.3);e.vx=0;e.warn=.35}
function stepAttack(e,dt){
  const a=e.act,A=a.A;
  if(a.special)return Troop.step(e,dt);
  if(a.dive)return BatDive.step(e,dt);
  a.t+=dt*1000;
  if(e.d.brain==='archer')aimBow(e);else if(e.d.brain==='slinger')return stepSlinger(e);
  if(a.t<A.ms[a.i])return;
  a.t=0;a.i++;
  if(a.i===A.hit){
    // Count a bite once on its first active frame, even when the hero dodges.
    if(e.d.dive)e.bites=(e.bites||0)+1;
    e.kick={vx:e.dir*A.lunge,t:.13};if(flies(e))e.vy=30;
    Sound.fx('swing');strike(e,A.box)
  }else if(a.i===A.hit+1&&!P.dead)strike(e,A.box);
  if(a.i>=A.ms.length)e.act=null
}
const BatDive={
  fly(e){
    const A=e.d.dive,dx=P.x-e.x,gap=Math.abs(dx),height=P.y-e.y;
    e.dir=sign(dx);
    // Roll once per bat. Only the opener can skip the two bites.
    e.openDive??=Math.random()<A.openChance;
    if(e.restUntil>W.t){e.vx=e.vy=0;return}
    const dive=e.openDive||e.bites>=A.bites;
    if(e.cd<=0&&!Feel.waits()){
      if(dive&&gap>=38&&gap<=A.range&&height>=28&&height<=100){
        this.start(e);return
      }
      if(!dive&&near(e,e.d.attack.range)&&Math.abs(height)<=16){
        startAttack(e);e.vy=40;return
      }
    }
    // Stay in sword reach between bites. Climb only to line up a dive.
    const side=P.x-e.dir*82,perch=side<12||side>W.w-12?P.x+e.dir*82:side;
    const x=dive?perch:P.x-e.dir*(e.cd>0?38:10);
    const y=P.y-(dive?60:11)+Math.sin(W.t*3+e.max)*(dive?5:3);
    e.vx=clamp((x-e.x)*3,-e.d.speed,e.d.speed);e.vy=clamp((y-e.y)*4,-92,64);
  },
  start(e){
    const A=e.d.dive,dx=P.x-e.x,dy=P.y-1-e.y;
    e.openDive=false;e.bites=0;
    e.act={A,dive:true,t:0,i:1,name:e.d.attack.anim,dx,dy,flight:Math.hypot(dx,dy)/A.speed};
    e.vx=e.vy=0;e.cd=A.cd;
  },
  step(e,dt){
    const a=e.act,A=a.A,u=(a.t+=dt)-A.windup;
    if(u<0){e.vx=e.vy=0;a.i=u<-.18?1:2;return}
    if(a.name!=='bat_walk')Sound.fx('swing');
    const past=u-a.flight;
    if(past>=A.pass){e.act=null;e.vx=e.vy=0;e.restUntil=W.t+A.rest;return}
    a.name='bat_walk';a.i=past<0?1:3;
    e.vx=past<0?a.dx/a.flight:e.dir*A.speed*(1-past/A.pass);
    e.vy=past<0?a.dy/a.flight*Math.min(1,-past/dt):0;
    if(!a.hit){
      const box=boxOf(e,A.box);Studio.mark(box,'#ff6060');
      if(overlap(box,P.box()))a.hit=hurtHero(e.d.dmg,e.dir,e);
    }
  },
  trail(e){
    const a=e.act;
    if(a.t<a.A.windup)return;
    for(let i=2;i>=1;i--)sprite(a.name,a.i,e.x-e.vx*i*.035,e.y-lift(a.name)-e.vy*i*.035,
      {flip:e.dir<0,alpha:i===2?.22:.46,flash:true,color:i===2?'#573577':'#a966bd'});
  },
  eyes(e){
    const a=e.act,t=a.t/a.A.windup,d=e.dir,x=Math.round(e.x)+d*2,y=Math.round(e.y)-(t<1?(a.i===1?14:15):a.i===1?12:14);
    const w=t<1?3+Math.floor(5*t):4;
    g.fillStyle='#ae123c';g.fillRect(x-3,y-1,6,3);
    g.fillStyle='#ff3344';g.fillRect(x-w,y,w*2,1);
    g.fillStyle='#fff2ab';g.fillRect(x-2,y,1,1);g.fillRect(x+1,y,1,1);
    if(t>.68&&t<1){g.fillStyle='#ffb47c';g.fillRect(x+d,y-2,1,5);g.fillStyle='#fff';g.fillRect(x+d-1,y,3,1)}
  }
};
const BRAIN={
  // straw men stay where they were planted; one of them swings a stick
  dummy(e){e.vx=0;e.x=e.home;if(e.d.attack&&e.cd<=0&&near(e,e.d.attack.range+6))startAttack(e)},
  walk(e,dt){const see=seesHero(e);if(see){e.dir=sign(P.x-e.x);if(near(e,e.d.attack.range)){e.vx=0;if(e.cd<=0&&!Feel.waits())startAttack(e);return}const gap=Math.abs(P.x-e.x);e.vx=gap<8?0:e.dir*e.d.speed;const o=e.on&&e.on!=='ground'?e.on:null;if(o&&gap>54&&P.y>e.y+24&&(e.dir>0?e.x>o.x+o.w-7:e.x<o.x+7))e.vx=0;   // he keeps his floor until the hero is under it

      if(e.on&&(e.wall&&e.vx||P.y<e.y-24&&gap<70&&P.on&&!e.d.armor&&Math.random()<dt*1.2))e.vy=-275;else if(e.on&&e.on!=='ground'&&P.y>e.y+20&&gap<60)e.drop=.2}
    else{if((e.think-=dt)<0){e.think=rnd(1,2.4);e.go=pick([-1,0,0,1])}e.vx=(e.go||0)*e.d.speed*.5;if(e.go)e.dir=e.go;if(e.wall)e.go=-e.go;if(e.on&&e.on!=='ground'&&(e.x<e.on.x+4||e.x>e.on.x+e.on.w-4)){e.go=e.x<e.on.x+4?1:-1;e.dir=e.go}}},
  hop(e,dt){const see=seesHero(e);if(see&&near(e,e.d.attack.range)&&e.on){e.vx=0;if(e.cd<=0&&!Feel.waits())startAttack(e);else e.dir=sign(P.x-e.x);return}
    if(e.on){e.vx=0;if((e.think-=dt)<0){e.think=rnd(.5,1.1);e.dir=see?sign(P.x-e.x):pick([-1,1]);e.vy=e.wall||see&&P.y<e.y-20?-270:-150;e.hopV=e.dir*e.d.speed*1.7;if(see&&e.on!=='ground'&&P.y>e.y+20){e.drop=.2;e.vy=20}}}else e.vx=e.hopV||0},
  fly(e,dt){const ty=P.y-26+Math.sin(W.t*2.4+e.max+e.x*.01)*9,see=seesHero(e);if(see&&Game.run.stage===0&&e.d.dive)return BatDive.fly(e);e.dir=sign(P.x-e.x);if(see&&near(e,e.d.attack.range)&&e.cd<=0){startAttack(e);e.vy=40;return}
    const want=see?P.x-e.dir*(e.cd>0?38:10):e.x+Math.sin(W.t+e.max)*20;e.vx=clamp((want-e.x)*2.5,-e.d.speed,e.d.speed);e.vy=clamp((ty+(e.cd<=0?16:0)-e.y)*3,-60,60)},
  // ---- slime king: three slams across the room, quick, slow, quick; a high slam that sends a wave both ways, a volley of slime, spouts out of the ground, his crown thrown out and back, a slide across the room; calls for help twice
  slimeKing(e,dt){const S=e.st||(e.st={n:'rest',t:.9,last:''}),hot=e.hp<e.max*.5,sp=hot?1.25:1;S.t-=dt*sp;const next=(n,t)=>{S.n=n;S.t=t;S.f=0;S.u=0};
    if(e.phase<2&&e.hp<e.max*(e.phase?.33:.66)){e.phase++;for(const s of[-1,1])spawn('slime',clamp(e.x+s*50,14,W.w-14),e.y);Sound.fx('splat')}
    if(S.n==='rest'){e.pose=['sking_idle',(W.t*7|0)%6];e.vx=0;e.dir=sign(P.x-e.x);if(S.t<0){const o=(Math.abs(P.x-e.x)<84?['blade','blade','hop','slam','spit','spout','crown']:['hop','slam','spit','spout','crown','dash','dash']).filter(k=>k!==S.last&&k!==S.old),k=Studio.choose(['hop','slam','blade','spit','spout','crown','dash'])||pick(o);S.old=S.last;S.last=k;S.left=k==='hop'?3:1;next(k,k==='slam'?.62:k==='hop'?.3:k==='spit'?.5:9);S.c=null;if(k==='slam')e.warn=.55;if(k==='dash'||k==='crown'){e.warn=.6;Sound.fx('windup')}if(k==='spout'){e.warn=.4;Sound.fx('roar')}if(k==='blade'){e.warn=.75;Sound.fx('drawSteel')}}}
    // the arm he has learned to grow: up, back, down. The blade sticks in the ground, and that is the moment to hit him
    else if(S.n==='blade'){const u=S.u+=dt*sp,i=[.2,.36,.82,.92,1.75,1.95].findIndex(t=>u<t);e.vx=0;if(u<.36)e.dir=sign(P.x-e.x);if(i<0)return next('rest',.45);e.pose=['sking_blade',i];if(i===3||i===4&&S.f<2){if(!S.f){e.kick={vx:e.dir*130,t:.1};shake(6);Sound.fx('swing');Sound.fx('door');puff(e.x+e.dir*50,e.y,10,e.dir);Goo.splash(e.x+e.dir*56,e.y,false);shoot({x:e.x+e.dir*62,y:e.y,vx:e.dir*150,kind:'wave',goo:true,team:'foe',dmg:e.d.skillDmg.wave,life:.95})}if(S.f<2){S.f++;strike(e,[2,-52,66,4],e.d.skillDmg.blade)}}}
    // he presses himself into the ground, and it comes up where the hero stands or is going
    else if(S.n==='spout'){const u=S.u+=dt*sp,n=5,q=(u-.45)/.36;e.vx=0;e.pose=['sking_jump',u<.2?0:q>=0&&q<n&&q%1>.55?0:1];if(q>=S.f&&S.f<n){Goo.spout(clamp(P.x+(S.f%2?P.vx*.3:0),12,W.w-12),undefined,e.d.skillDmg.spout);S.f++;shake(2);puff(e.x-30,e.y,2,-1);puff(e.x+30,e.y,2,1)}if(q>n+1.6)next('rest',.7)}
    // without his crown he can only wait for it, and that is the moment to hit him
    else if(S.n==='crown'){const u=S.u+=dt*sp;e.vx=0;if(u<.6){e.dir=sign(P.x-e.x);e.pose=['sking_spit',u<.3?0:1]}else{if(!S.c)S.c=Goo.crown(e,e.d.skillDmg.crown);e.pose=['sking_spit',u<.85?2:3];if(S.c.done)next('rest',.6)}}
    // flat on the ground and across the room. Jump over him or dash through; at the wall he needs a moment
    else if(S.n==='dash'){const u=S.u+=dt*sp;if(u<.7){e.vx=0;if(u<.3)e.dir=sign(P.x-e.x);e.pose=['sking_jump',u<.22?0:(u*22|0)%3?1:5];if(u>.3&&Math.random()<.4)puff(e.x-e.dir*36,e.y,1,-e.dir)}
      else{if(!S.f){S.f=1;S.x=e.x;S.k=e.x;Sound.fx('dash');Sound.fx('splat');shake(4);Goo.splash(e.x-e.dir*20,e.y,false);Goo.bow(e,()=>e.st===S&&S.n==='dash')}e.vx=e.dir*250;e.pose=['sking_jump',5];strike(e,[-40,-18,52,2],e.d.skillDmg.dash);if(Math.abs(e.x-S.k)>24){S.k=e.x;Goo.trail(e.x-e.dir*20,W.groundAt(e.x));puff(e.x-e.dir*30,e.y,2,-e.dir)}
        if(u>.78&&(e.wall||Math.abs(e.x-S.x)>300||u>2.4)){e.vx=0;e.kick={vx:-e.dir*90,t:.12};shake(7);Sound.fx('door');Goo.splash(e.x+e.dir*34,e.y,false);next('land',.26);S.left=0;S.big=true}}}
    else if(S.n==='hop'||S.n==='slam'){const big=S.n==='slam';e.pose=['sking_jump',S.t>.25?0:1];e.vx=0;if(S.t<0){const slow=!big&&S.left===2,v=slow?340:225,to=big?0:slamSpot(e,slow?180:130);e.vy=big?-430:-v;e.on=null;e.dir=sign((big?P.x:to)-e.x)||e.dir;e.vx=big?clamp((P.x-e.x)/1.05,-190,190):(to-e.x)/(v/400);S.big=big;S.slow=slow;Sound.fx('leap');next('air',9)}}
    else if(S.n==='air'){e.pose=['sking_jump',e.vy<-60?2:e.vy<60?3:4];if(S.big&&e.vy>-40&&!S.f){S.f=1;e.vx*=.2;e.vy=120}if(e.vy>40)strike(e,[-26,-34,26,2]);
      if(e.on){e.vx=0;shake(S.big?6:S.slow?5:3);Sound.fx('splat');Goo.splash(e.x,e.y,S.big);strike(e,[-36,-16,36,2]);if(S.big)for(const s of[-1,1])shoot({x:e.x+s*30,y:e.y,vx:s*140,kind:'wave',goo:true,team:'foe',dmg:e.d.skillDmg.wave,life:1.5});S.left--;next('land',S.big?.26:.42)}}
    else if(S.n==='land'){e.pose=['sking_jump',S.t>.12?5:6];if(S.t<0){if(S.left>0){const slow=S.left===2;next('hop',slow?.55:.26);if(slow)e.warn=.45}else next('rest',S.big?1.15:.7)}}
    else if(S.n==='spit'){e.pose=['sking_spit',S.t>.25?0:1];if(S.t<0&&!S.f){S.f=1;S.t=.55;e.dir=sign(P.x-e.x);const n=hot?7:5;for(let i=0;i<n;i++)shoot({x:e.x+e.dir*14,y:e.y-34,vx:e.dir*rnd(.55,1.35)*Math.max(60,Math.abs(P.x-e.x)*.9),vy:rnd(-230,-150),grav:420,kind:'ball',team:'foe',dmg:e.d.skillDmg.spit,life:4});Sound.fx('splat')}if(S.f){e.pose=['sking_spit',S.t>.2?2:4];if(S.t<0)next('rest',.8)}}},
  goblinKing(e,dt){if(e.court&&e.raged)Court.step(e,dt);else Royal.step(e,dt)}
};
// ---- the crown on the goblin king's head. It does not care for him, only for a body that stands up
const Crown={
  /** the first time he goes down: his people run, he begs, it answers. Nothing touches him until he is on his feet again */
  fall(e){e.hp=1;e.raged=true;Object.assign(e,{act:null,vx:0,broken:0,guard:0,burn:0,freeze:0,warn:0,st:null,cuts:0,fall:{t:0}});e.kick=null;P.home=null;W.shots=W.shots.filter(s=>s.team==='hero');if(e.id==='gking')CourtShift.begin(e);Game.stop=e.court?.09:.25;shake(e.court?4:7);Sound.fx('big');spark(e.x,e.y-20,40,['#fff2b8','#ffc850','#ffffff'],180,.6,160,2);for(const f of W.foes)if(f!==e&&f.hp>0){f.act=null;f.flee=true}},
  step(e,dt){const Z=e.fall,N=Game.node||{};Z.t+=dt;e.vx=0;P.inv=Math.max(P.inv,.2);if(Z.t<1.1){e.pose=Z.t<.16?[e.id+'_hurt',1]:[e.id+'_death',Math.min(3,Z.t*5|0)];return}
    if(!Z.told){Z.told=true;if(N.turn&&!P.dead&&Game.tells('turn '+e.id)){UI.tale(N.turn,()=>{},'……');return}}
    if(!Z.up){Z.up=true;Sound.fx('roar');Sound.fx('revive');hush(1.7,.55)}
    const u=clamp((Z.t-1.1)/1.5,0,1);e.pose=u>.6?[e.id+'2_idle',(W.t*9|0)%6]:[(W.t*20|0)%2?e.id+'_death':e.id+'2_death',3-Math.min(3,u*6|0)];e.hp=Math.max(1,Math.round(e.max*e.d.revive*u));if((W.t*60|0)%3===0)spark(e.x,e.y-34,3,['#b45cf0','#f0c0ff','#6c2ca8'],130,.5);shake(2);
    if(u===1){e.fall=null;e.max=Math.round(e.max*e.d.revive);e.hp=e.max;e.guard=0;Game.stop=.12;shake(9);Sound.fx('boom');spark(e.x,e.y-30,60,['#b45cf0','#f0c0ff','#ffffff'],240,.7,60,2);if(Math.abs(P.x-e.x)<70)P.push={vx:sign(P.x-e.x)*230,t:.16};e.st={n:'rest',t:.9,last:'crown'};UI.banner(e.d.name,'不肯放手的王冠',true)}},
  /** light out of the ground in an even row: between two rings there is always room to stand. A second row, if there is one, comes up in the gaps of the first */
  pillars(rows,dmg){const GAP=64,T=1,x0=P.x;for(let r=0;r<rows;r++)for(let i=-3;i<=3;i++){const x=x0+(i+r*.5)*GAP;if(x<10||x>W.w-10)continue;const y=W.groundAt(x),off=()=>!Game.boss||Game.boss.hp<=0;
      W.zones.push({t:-r*.85,life:T,back:true,draw(z){if(z.t<0||off())return;const u=z.t/T;g.globalAlpha=Math.min(1,u*5);Goo.cell('fx_rune',52,(z.t*(8+u*14)|0)%8,x,y+1,26,6);g.globalAlpha=1;g.fillStyle=u>.75&&(W.t*18|0)%2?'#ffffff':'#d890ff';for(let j=0;j<4;j++){const h=(z.t*46+j*11)%(12+u*30);g.fillRect(Math.round(x-15+j*10),Math.round(y-3-h),1,2+u*3|0)}}});
      W.zones.push({t:-r*.85-T,life:.46,step(z){if(z.t<0||z.hit||off())return;z.hit=true;if(i===0||x>P.x-GAP/2&&x<P.x+GAP/2){Sound.fx('boom');shake(4)}W.zones.push({t:0,life:.4,glow:'w',x,y:y-24});const B=[x-11,y-110,x+11,y+3];Studio.mark(B,'#ff6060');if(overlap(B,P.box()))hurtHero(dmg,sign(P.x-x)||1,null)},draw(z){if(z.t>=0&&!off())Goo.cell('fx_beam',60,Math.min(7,z.t/.058|0),x,y+1,30,126)}})}}};
function stepFoes(dt){sweep('foes',e=>{e.anim+=dt;e.flash-=dt;e.cd-=dt;if(e.specialCd>0)e.specialCd-=dt;e.born+=dt;e.warn=(e.warn||0)-dt;e.freeze-=dt;e.poise=(e.poise||0)-dt;e.held=(e.held||0)-dt;e.down=(e.down||0)-dt;if(e.freeze<=0)e.broken=(e.broken||0)-dt;
    if(e.hp<=0){e.dead+=dt;if(flies(e))moveBody(e,dt);else moveBody(e,dt);return e.dead<(e.d.boss?2.2:.9)}
    if(e.burn>0){const b=e.burn;e.burn-=dt;if(Math.ceil(b*BASE_BURN.rate)!==Math.ceil(e.burn*BASE_BURN.rate)){hurtFoe(e,BASE_BURN.dmg*Math.max(1,ST.count('furnace')),{dot:true});if(e.hp<=0)return true}if(Math.random()<.15)spark(e.x+rnd(-6,6),e.y-12,1,Fire.COL,20,.4,-80)}
    if(e.web>0)e.web-=dt;
    if((e.freeze>0||e.web>0)&&!e.d.boss){e.vx=0;if(!flies(e))moveBody(e,dt);return true}const k=e.freeze>0||e.web>0?dt*.5:dt;
    if(e.fall)(e.id==='gking'?CourtShift:Crown).step(e,dt);else if(e.flee){e.vx=sign(e.x-P.x)*95;e.dir=sign(e.vx);if(e.x<14||e.x>W.w-14)return false}else if(e.d.boss){if(e.broken>0){e.vx=0;e.pose=IMG[e.id+'_hurt']?[skin(e)+'_hurt',e.brokenMax-e.broken<.25?1:2]:[e.id+'_jump',6]}else if(e.born>1.1&&!P.dead&&!Studio.still)BRAIN[e.d.brain](e,k);else{e.vx=0;e.pose=[skin(e)+'_idle',(W.t*7|0)%6]}}
    else if(e.air){e.stun-=dt;e.vx=e.air.vx;Feel.fly(e)}else if(e.stun>0){e.stun-=dt;e.vx=0}else if(e.act){e.vx=0;stepAttack(e,k)}else if(Studio.still)e.vx=0;else if(e.demoMove)Studio.rehearse(e);else if(e.born>.45&&!Troop.start(e))BRAIN[e.d.brain](e,k);
    // A slide protects the motion, not HP. Resolve accumulated stagger as soon as it ends.
    if(e.id==='sking'&&e.hp>0&&staggerReady(e)&&!slimeSliding(e))crack(e);
    const v=e.vx;if(e.kick){e.vx+=e.kick.vx;if((e.kick.t-=dt)<=0)e.kick=null}
    if(flies(e)){e.x=clamp(e.x+e.vx*dt,8,W.w-8);e.y=clamp(e.y+e.vy*dt,24,W.groundAt(e.x));if(e.stun>0||e.act&&!e.act.dive)e.vy*=.94}else moveBody(e,dt);
    if(e.freezeOnLanding&&e.on){
      e.air=null;e.vx=0;e.stun=0;
      chill(e,e.freezeOnLanding);e.freezeOnLanding=0;
      spark(e.x,e.y-2,8,Glacier.colors,65,.24,150)
    }
    const w=e.wall;e.vx=e.freeze>0?0:v;e.wall=w;return true});Feel.apart(dt)}
function drawFoe(e){const s=e.bare?'skel':e.d.sheet;drawAim(e);Troop.cue(e);if(e.id==='gking')Royal.draw(e);let k=s+'_idle',f=(e.anim*7|0)%frames(s+'_idle'),alpha=1;
  if(e.hp<=0){k=(e.d.boss?skin(e):s)+'_death';f=Math.min(e.d.falls?frames(k)-1:3,e.dead*(e.d.falls||(e.d.boss?2.4:7))|0);alpha=clamp((e.d.boss?2.2:.9)*2-e.dead*2,0,1)}
  else if(e.d.boss){if(e.pose)[k,f]=e.pose}else if(e.act?.special==='jump'){k='slime_jump';f=Troop.jumpPose(e)}else if(e.act){k=e.act.name;f=e.act.i}else if(e.air){k=s+'_hurt';f=2}else if(e.down>0&&e.stun>.12&&e.d.bony){k='skel_death';if(s==='skar')k='skar_death';f=e.stun>.24?2:1}else if(e.held>0){k='sksh_block';f=1}else if(e.stun>0){k=s+'_hurt';f=2}else if(Math.abs(e.vx)>4||flies(e)){k=s+'_walk';f=(e.anim*9|0)%frames(k)}
  // Let the post flex without interrupting a committed swing or moving its hit box.
  const sway=e.d.dummy&&!e.act&&e.swayUntil>W.t;
  if(sway){k=s+'_hurt';f=clamp(2-Math.floor((e.swayUntil-W.t)/.07),0,2)}
  if(e.demoMove==='jump'&&k==='slime_idle')f=0;
  const shield=e.hp>0&&e.d.shield&&!e.bare?Feel.shieldLeft(e):0;
  if(shield&&shield<=e.d.shield/2&&IMG[k+'_cracked'])k+='_cracked';
  if(e.born<.4&&!e.d.boss)alpha=e.born/.4;if(e.hp>0&&!flies(e)&&!(e.swirl>W.t)){g.fillStyle='rgba(20,16,28,.28)';const gy=W.groundAt(e.x),w=e.d.boss?e.d.body[2]+4:9;g.fillRect(Math.round(e.x)-w,Math.round(e.on?e.y:gy),w*2,2)}
  if(e.act?.dive)BatDive.trail(e);
  if(e.id==='gking'&&e.fall&&e.fall.t>=CourtShift.down&&e.fall.t<CourtShift.ready)return CourtShift.drawKing(e,e.fall.t);
  if(e.burn>0&&e.hp>0)Fire.on(e);
  // While the axe is away, draw just the running body and clenched hand.
  if(e.hp>0&&e.st?.axe&&(e.st.n==='axe'||e.st.n==='hurl'&&k==='gking2_idle')){
    g.save();g.translate(e.x,e.y-lift(k));if(e.dir<0)g.scale(-1,1);
    g.drawImage(IMG[k],f*200+60,54,52,62,-40,-58,52,62);
    g.fillStyle='#140e1a';g.fillRect(10,-14,5,6);g.fillStyle='#87964c';g.fillRect(11,-13,3,3);g.restore();
  }else if(e.d.dummy){
    sprite(k,f,e.x,e.y-lift(k),{flip:(sway?e.swayDir:e.dir)<0,alpha,over:e.flash>0?.5:0,overColor:'#fff5ca'})
  }else sprite(k,f,e.x+(e.flash>0&&Game.stop>0?(Game.stop*60&1)*2-1:0),e.y-lift(k),{flip:e.dir<0,flash:e.flash>0&&!e.d.boss,alpha,over:e.freeze>0?.55:e.d.boss&&e.flash>0?.2:e.burn>0?.18+.06*Math.sin(W.t*16):0,overColor:e.freeze>0?'#7cc4f0':e.burn>0?'#ff7030':'#ffffff'});
  if(e.court&&e.fury&&e.hp>0)Pit.eyes(e);
  if(e.web>0&&e.hp>0){
    for(let i=0;i<4;i++)dotRing(e.x,e.y-3-i*3,9-i,'#d2e3ed',22,.4,i*.24)
  }
  if(e.act?.dive)BatDive.eyes(e);
  if(e.burn>0&&e.hp>0)Fire.on(e,true);drawCuts(e);
  if(e.warn>0&&e.hp>0){const x=Math.round(e.x),y=Math.round(e.y+e.d.body[1]-(e.d.boss?26:e.d.armor||shield?18:12));g.fillStyle='#14101c';g.fillRect(x-2,y-8,4,11);g.fillStyle='#ff5040';g.fillRect(x-1,y-7,2,6);g.fillRect(x-1,y,2,2)}
  if((e.broken>0||e.stun>0&&e.id==='heavy')&&e.hp>0&&!e.d.boss)for(let i=0;i<3;i++){const a=W.t*5+i*2.09,x=Math.round(e.x+Math.cos(a)*9),y=Math.round(e.y+e.d.body[1]-12+Math.sin(a)*3);g.fillStyle='#14101c';g.fillRect(x-2,y-1,5,3);g.fillRect(x-1,y-2,3,5);g.fillStyle='#ffd860';g.fillRect(x-1,y,3,1);g.fillRect(x,y-1,1,3)}
  if(shield){
    const x=Math.round(e.x)-8,y=Math.round(e.y+e.d.body[1])-10;
    g.fillStyle='#14101c';g.fillRect(x-1,y-1,18,4);
    g.fillStyle='#263858';g.fillRect(x,y,16,2);
    // Three four-point sections, separated by two dark pixels.
    for(let j=0;j<3;j++){
      const n=clamp(shield-j*4,0,4);
      g.fillStyle='#b2eeff';g.fillRect(x+j*6,y,n,1);
      g.fillStyle='#429df5';g.fillRect(x+j*6,y+1,n,1);
    }
  }
  if(e.d.armor&&!e.d.dummy&&!(e.broken>0)&&e.hp>0){const x=Math.round(e.x)-8,y=Math.round(e.y+e.d.body[1])-10;g.fillStyle='#14101c';g.fillRect(x-1,y-1,18,4);g.fillStyle='#c8dcf0';g.fillRect(x,y,16,2);g.fillStyle='#7c98b8';g.fillRect(x+5,y,1,2);g.fillRect(x+10,y,1,2)}
  if(!e.d.boss&&e.hp>0&&e.hp<e.max){const x=Math.round(e.x)-8,y=Math.round(e.y+e.d.body[1])-6;g.fillStyle='#14101c';g.fillRect(x-1,y-1,18,4);g.fillStyle='#5a2430';g.fillRect(x,y,16,2);g.fillStyle='#e8505c';g.fillRect(x,y,Math.ceil(16*e.hp/e.max),2)}}
