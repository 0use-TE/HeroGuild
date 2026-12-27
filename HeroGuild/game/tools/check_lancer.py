"""Validate lancer combat, demos, guild trials and campaign saves in game.html."""
import os
from check_templar import GAME, sync_playwright


PRACTICE = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  const tick=n=>{for(let i=0;i<n;i++)step();draw()};
  const until=(fn,n=120)=>{while(!fn()&&n-->0)step();draw();ok(fn(),'timeout: '+fn)};
  const hold=(key,n)=>{keyDown(key);tick(n);keyUp(key)};
  const tap=key=>hold(key,1);
  const cast=key=>{tap(key);until(()=>!P.act)};
  const dmg=()=>Game.stat.dmg,ready=()=>Lancer.ready(),near=(a,b)=>Math.abs(a-b)<.001;
  const speed=(ratio,haste=0)=>{
    ok(near(ready().ratio,ratio)&&near(heroSpeed(),94*(1+.3*ratio+haste)),
      'speed at '+ratio+' valor: '+heroSpeed())
  };
  const icons=(first='',second='',ult='')=>{
    const suffix=[first,second,ult];
    ok(UI.slots.length===3&&UI.slots.every((slot,i)=>slot.icon===slot.s.icon+suffix[i]&&
       slot.art===slot.icon),'skill icons: '+UI.slots.map(s=>s.icon))
  };
  // Keep the gradient anchored to the entire track. Half a bar ends at orange.
  const heat=(fill,id,span)=>{
    const style=getComputedStyle(fill),vertical=id==='vertical',center=id==='center';
    const yellow='rgb(255, 223, 100)',orange='rgb(255, 146, 47)',red='rgb(255, 61, 56)';
    const colors=center?[red,orange,yellow,orange,red]:[yellow,orange,red];
    const direction=vertical?'top':'right',size=style.backgroundSize.split(' ')[vertical?1:0];
    ok(style.backgroundImage==='linear-gradient(to '+direction+', '+colors.join(', ')+')','heat gradient '+id);
    ok(size.endsWith('px')&&Math.abs(parseFloat(size)-span)<.1,'fixed gradient span '+id);
    ok(vertical?style.backgroundPositionY==='100%':style.backgroundPositionX===(center?'50%':'0%'),'gradient origin '+id)
  };
  const portrait=ratio=>{
    const hud=$('lancerHud'),fill=hud.querySelector('i');
    const track=hud.getBoundingClientRect(),bar=fill.getBoundingClientRect();
    heat(fill,'portrait',track.width);
    ok(track.width>0&&getComputedStyle(fill).transform==='none'&&
       near(track.left,bar.left)&&Math.abs(bar.width-track.width*ratio)<.1,'portrait fill at '+ratio)
  };
  const pose=(name,frame=P.pace>>1)=>{
    const sheet=IMG['lancer_'+name],paint=g.drawImage;
    let found=false;
    try{
      g.drawImage=function(im,sx,sy,w,...rest){
        if(im===sheet&&sx===frame*w&&this.a*P.dir>0)found=true;
        return paint.call(this,im,sx,sy,w,...rest)
      };
      draw()
    }finally{g.drawImage=paint}
    ok(found,'mounted pose '+name+' frame '+frame)
  };
  const flag=visible=>{
    const standard=LancerFx.standard;
    let shown=false;
    try{
      LancerFx.standard=(p,t)=>{shown=p===P&&t>0;standard(p,t)};
      draw()
    }finally{LancerFx.standard=standard}
    ok(shown===visible,'rally standard visible: '+visible)
  };
  const reset=(...offsets)=>{
    Input.clear();
    Object.assign(BENCH.lancerDrill,{foe:'goblin',life:0,n:offsets.length});
    Studio.sw.still=true;Studio.start();ST.crit=ST.atk=0;
    offsets.forEach((dx,i)=>{W.foes[i].x=P.x+dx});
    tick(1);
    ok(!ready().ratio&&!ready().burst,'reset clears form')
  };
  // Split at the quarter marks. Later strides are longer, so ride left for
  // 62 and 50 frames and right for 50 and 54 to return beside the target.
  const halfway=()=>{
    hold('KeyA',54);speed(.25);pose('canter2');
    hold('KeyA',8);hold('KeyD',46);speed(.5);pose('canter4')
  };
  const run=()=>{
    const start=P.x;
    speed(0);icons();portrait(0);halfway();
    const m=$('valor'),bar=m.querySelector('.valorBar i');
    ok(!m.closest('#plate')&&bar&&m.offsetWidth>0,'single overhead mark');
    ok(m.getAttribute('aria-valuenow')==='50'&&!m.classList.contains('full'),'half charge');
    portrait(.5);
    ok($('dash').hidden&&$('ramCount').textContent==='2','portrait shows both rams');
    hold('KeyD',4);hold('KeyA',50);speed(.75);pose('canter6');
    hold('KeyD',53);ok(!ready().full,'not full after 215 frames');icons();
    hold('KeyD',1);speed(1);pose('gallop');
    ok(ready().full&&Math.abs(P.x-start)<.1&&P.dir===1,'3.6 s charge and return');
    icons('_ready','_ready','_ready');
    ok(m.offsetWidth>0&&m.getAttribute('aria-valuenow')==='100','visible meter');
    portrait(1);
  };
  ok(Studio.on&&OPEN().includes('lancer')&&P.spirit().id==='lancer','practice party');
  Math.random=()=>.5;
  // Verify the hoof cycle follows distance, including the turn across mid-charge.
  reset(125);
  for(const [key,n] of [['KeyA',54],['KeyA',54],['KeyD',54],['KeyD',54]]){
    const x=P.x,pace=P.pace||0;
    hold(key,n);
    const advance=Math.abs(P.x-x)*2*WALK_FPS/94;
    ok(near(P.pace,(pace+advance)%16),'hoof cycle follows distance '+key)
  }
  reset(36);
  halfway();
  const stage=$('stage').getBoundingClientRect(),mark=$('valor'),foe=W.foes[0],at=P.x;
  const buttons=()=>document.querySelectorAll('.valorOptions button');
  ok(buttons().length===3&&mark.dataset.mark==='horizontal','horizontal by default');
  Studio.cfg.valorStyle='wings';draw();
  ok(mark.dataset.mark==='horizontal','saved icons fall back to yellow bar');
  for(const i of [1,2,0]){
    buttons()[i].click();
    const {w,h,id}=valorBars[i];
    ok(mark.dataset.mark===id&&buttons()[i].classList.contains('on'),'select '+id);
    ok(foe===W.foes[0]&&P.x===at&&Math.abs(ready().ratio-.5)<.001,'change without resetting '+id);
    const vertical=id==='vertical',dot=UI.zoom/UI.r;
    const bar=mark.querySelector('.valorBar i'),fill=()=>bar.getBoundingClientRect();
    const size=()=>vertical?fill().height:fill().width;
    const half=size(),bounds=mark.getBoundingClientRect();
    heat(bar,id,half*2);
    if(!vertical)ok(Math.abs(half-11*dot)<.1&&Math.abs(fill().height-2*dot)<.1,'22x2 track '+id);
    const expected=vertical?bounds.bottom-dot:id==='center'?bounds.left+bounds.width/2:bounds.left;
    const actual=vertical?fill().bottom:id==='center'?fill().left+half/2:fill().left;
    ok(Math.abs(expected-actual)<.1,'fill origin '+id);
    for(const x of [0,W.w]){
      Lancer.meter({x,y:0},0,false);
      const box=mark.getBoundingClientRect();
      ok(box.left>=stage.left&&box.right<=stage.right&&box.top>=stage.top,'mark inside viewport');
      ok(Math.abs(box.width-w*dot)<.1&&Math.abs(box.height-h*dot)<.1,'bar size '+id)
    }
    ok(size()===0,'empty bar '+id);
    Lancer.meter(P,1,true);
    ok(half>0&&Math.abs(size()-2*half)<.1,'continuous fill '+id);
    heat(bar,id,size());
    draw()
  }
  reset(36);
  for(const n of [10,12,17]){
    const before=dmg();cast('KeyJ');
    ok(dmg()===before+n,'standard combo '+n)
  }
  reset(25);P.x=P.hw;hold('KeyA',100);ok(!ready().ratio,'wall farming');
  P.x=P.hw+94*DT/2;tap('KeyA');
  ok(near(ready().ratio,.5/216),'half a stride at the wall earns only half a frame');
  // Follow the same charging clock through pauses, fill/decay and refills.
  for(const i of [1,2,0]){
    reset(125);buttons()[i].click();
    run();
    const bar=mark.querySelector('i'),vertical=valorBars[i].id==='vertical';
    const offset=()=>parseFloat(getComputedStyle(bar,'::before')[vertical?'top':'right']);
    const first=offset();
    tick(9);
    const middle=offset();
    ok(first>middle&&middle>0,'sweep advances '+i);
    Game.stop=DT*3;tick(2);ok(offset()===middle,'hit stop freezes sweep');Game.stop=0;
    tick(19);
    const pulse=getComputedStyle(bar).filter;
    ok(offset()<0&&pulse!=='none','sweep leaves the fill '+i);
    tick(18);ok(getComputedStyle(bar).filter!==pulse&&offset()<0,'pulse without repeated sweep');
    tick(10);ok(!ready().full&&offset()===0&&getComputedStyle(bar).filter==='none','decay follows the fill');
    hold('KeyA',24);ok(ready().full&&offset()>0,'fresh sweep on refill');
  }
  reset(25);run();tick(48);ok(ready().full,'idle grace');pose('brace',7);
  tick(18);speed(.75);icons();pose('brace',5);
  tick(66);speed(0);pose('idle',(P.anim*8|0)%6);

  for(const key of ['KeyD','ShiftLeft']){
    reset(18);
    const f=W.foes[0],y=P.y;
    startAttack(f);f.act.i=1;f.poise=1;
    tap(key);
    ok(!f.act&&f.warn<=0&&f.stun>0&&f.vy<0&&f.y<y&&P.on&&P.y===y,'interrupt and launch '+key);
    tick(9);ok(y-f.y>=(key==='KeyD'?10:16)&&P.hp===100,'visible launch '+key);
    tick(31);ok(f.on&&P.on&&!f.act&&P.hp===100,'interrupted attack stays cancelled '+key);
    reset(15);
    const shield=W.foes[0];shield.id='sksh';shield.d=FOE(shield.id);
    tap(key);ok(shield.on&&shield.wear>0&&!dmg(),'front shield blocks launch '+key);
    reset(15);
    const heavy=W.foes[0];heavy.id='aske';heavy.d=FOE(heavy.id);
    tap(key);ok(heavy.broken>0&&heavy.vy<0&&dmg()>0,'break then lift armour '+key)
  }
  reset(32,61,90);run();hold('KeyD',70);
  ok(dmg()===15&&ready().full&&P.charges===2&&!P.act,'ride through three foes without attacking');
  hold('KeyA',70);ok(dmg()===30,'return pass hits again');
  reset(10);tick(40);ok(!dmg(),'stationary contact');
  hold('KeyD',5);tick(45);hold('KeyA',4);
  ok(dmg()===5,'overlap does not re-arm with time or a turn');
  reset(12);hold('KeyD',2);hold('KeyA',10);hold('KeyD',9);
  ok(dmg()===5,'short back-and-forth cannot spam contact');
  reset(1);P.x=P.hw;W.foes[0].x=P.x+6;hold('KeyA',40);
  ok(!dmg(),'blocked movement does not hit');
  reset(10);hold('Space',10);hold('KeyD',18);
  ok(!P.on&&!dmg(),'no airborne contact');

  // Sample identical hoof and lance poses at empty and full valor, away from hit stop.
  const ramCycle=()=>{
    tap('ShiftLeft');pose('dash',0);
    for(let i=1;i<6;i++){tick(2);pose('dash',i)}
    until(()=>!P.dash)
  };
  reset(125);ramCycle();
  reset(125);tap('ShiftLeft');tick(4);
  keyDown('KeyA');tap('ShiftLeft');keyUp('KeyA');
  ok(P.dash?.ram&&P.dir===-1&&!P.charges&&!ready().ratio,'reverse ram on second press');
  pose('dash',0);
  tap('Space');ok(!P.dash&&!P.on&&P.vy<0,'jump cancels ram');

  reset(28,53,76);
  P.inv=0;tap('ShiftLeft');
  ok(P.dash?.ram&&P.inv<=0&&P.charges===1,'ram without invincibility');
  ok($('ramCount').textContent==='1','portrait shows remaining ram count');
  until(()=>!P.dash);
  ok(dmg()===27&&!ready().ratio,'empty bar can ram three targets without gaining valor');
  reset(54);keyDown('KeyD');tap('ShiftLeft');until(()=>!P.dash);hold('KeyD',14);
  ok(dmg()===9,'riding out of a ram does not double hit');
  reset(125);run();ramCycle();
  speed(.5);icons();
  ok(P.charges===1&&$('valor').getAttribute('aria-valuenow')==='50','one ram costs 50%');
  tap('ShiftLeft');
  ok(P.dash?.ram&&!P.charges&&!ready().ratio,'two rams empty a full bar');
  reset(125);run();
  P.inv=0;tap('ShiftLeft');
  ok(hurtHero(6,1,null)&&P.hp<100&&!P.dash,'a hit can interrupt the ram');
  ok(near(ready().ratio,.5),'interruption does not charge twice');
  reset(-115);hold('KeyD',54);speed(.25);tap('ShiftLeft');until(()=>!P.dash);
  ok(!ready().ratio&&P.charges===1,'ram at 25% spends only the remaining valor');
  reset(-115);hold('KeyD',108);P.charges=0;P.recharge=0;tap('ShiftLeft');
  ok(!P.dash&&Math.abs(ready().ratio-.5)<.001,'rejected ram costs nothing');

  reset(35,64);
  run();cast('KeyJ');
  ok(ready().ratio===.5&&dmg()===78&&W.foes.every(f=>f.x>P.x),'charge retains half');
  hold('KeyA',54);hold('KeyD',53);ok(!ready().full,'half needs 1.8 s');
  hold('KeyD',1);ok(ready().full,'normal refill from half');
  // The ordinary sweep interrupts committed attacks on both sides, but
  // earns valor only once, on the first target that actually takes damage.
  reset(-55,55);
  for(const f of W.foes){startAttack(f);f.act.i=1;f.poise=1}
  tap('Digit1');tick(4);
  ok(!dmg()&&!ready().ratio,'no sweep damage or valor during wind-up');
  until(()=>dmg()>0,3);
  ok(dmg()===88&&near(ready().ratio,.25),'two hits around 100 ms earn one quarter bar');
  ok(W.foes.every(f=>!f.act&&f.stun>=.4),'sweep interrupts both committed swings');
  tick(12);
  ok(W.foes[0].x<P.x-55&&W.foes[1].x>P.x+55,'sweep knocks both enemies outward');
  until(()=>!P.act);speed(.25);
  reset(-72,72);cast('Digit1');
  ok(!dmg()&&!ready().ratio,'missed sweep earns nothing');
  for(const behind of [false,true]){
    reset(...(behind?[38,-55]:[38]));
    const shield=W.foes[0];shield.id='sksh';shield.d=FOE(shield.id);shield.dir=-1;
    cast('Digit1');
    ok(shield.wear>0&&dmg()===(behind?44:0)&&near(ready().ratio,behind?.25:0),
       'blocked sweep only earns valor from an unguarded target')
  }
  reset(55);
  Object.assign(P.spirit(),{valor:.8,rodeAt:Lancer.now});
  cast('Digit1');
  ok(dmg()===44&&ready().ratio===1,'sweep caps at full without changing its own form');
  icons('','_ready','_ready');
  tap('KeyJ');
  ok(P.act?.charged&&P.act.def===SP('lancer').charge&&ready().ratio===.5,'sweep primes the next attack');
  reset(34,126,190);run();cast('Digit1');
  ok(ready().ratio===.5&&dmg()===12+54*3&&W.foes[2].stun>0,'gather and long-range cleave stun');
  hold('KeyA',54);hold('KeyD',54);
  ok(ready().full&&!useSkill(0)&&ready().full,'cooldown does not consume meter');
  icons('','_ready','_ready');

  let x;
  for(const boosted of [false,true]){
    reset(...(boosted?[23,65,90]:[16,34]));
    if(boosted)run();
    x=P.x;const y=P.y;
    View.slow=1;tap('Digit2');
    ok(View.slow<=0&&ready().haste>1.9,'cleanse and haste');
    let up=false;
    for(let n=0;P.act&&n<100;n++){
      ok(P.on&&P.y===y&&P.vy===0,'rider must stay planted');
      if(W.foes.every(f=>f.vy<0&&f.y<y))up=true;
      tick(1)
    }
    ok(!P.act&&up&&(boosted?P.x>x+50:P.x===x),'grounded uppercut '+boosted);
    ok(ready().ratio===(boosted?.5:0)&&dmg()===(boosted?3*54:2*23),'uppercut damage '+dmg())
  }
  reset(-115);cast('Digit2');
  speed(0,.3);hold('KeyD',54);speed(.25,.3);
  until(()=>!ready().haste);speed(.25);
  for(const boosted of [false,true]){
    reset(-25,60);
    if(boosted)run();
    const rideDamage=dmg();
    x=P.x;hold('Space',17);
    keyDown('KeyS');tap('KeyJ');keyUp('KeyS');
    ok(P.act?.def.anim==='lancer_plunge'&&!!P.act.charged===boosted,'plunge form');
    while(!P.on&&W.t<5){ok(dmg()===rideDamage&&P.x===x,'no airborne damage');tick(1)}
    ok(P.on&&dmg()-rideDamage===(boosted?48:24)&&ready().ratio===(boosted?.5:0),'landing radius');
    until(()=>!P.act);ok(P.on&&P.x===x,'no rebound')
  }
  reset(38,94,160);
  x=P.x;tap('Digit3');
  ok(!ready().ratio&&ready().burst>5.9,'open with empty meter');
  until(()=>!P.act);
  ok(P.x>x+75&&P.on&&!ready().ratio,'lead from the front without self-refund');
  tick(40);ok(dmg()===3*26,'ordinary cavalry also reaches distant targets');
  hold('KeyA',107);ok(!ready().full,'not full after 107 rally frames');
  hold('KeyA',1);ok(ready().full,'burst 1.8 s');
  icons('_rally_ready','_rally_ready','_rally');
  tick(370);ok(!ready().burst&&!ready().ratio,'burst expires');
  icons();
  reset(110);hold('KeyD',54);cast('Digit3');
  ok(Math.abs(ready().ratio-.25)<.001,'ordinary rally keeps partial meter');
  reset(38,94,160);
  run();x=P.x;cast('Digit3');
  ok(P.x>x+75&&P.on&&ready().ratio===.5&&$('valor').getAttribute('aria-valuenow')==='50','charged army leads with half left');
  portrait(.5);
  tick(10);ok(dmg()===102&&ready().burst>0,'three riders count as one wave');
  hold('KeyA',53);ok(!ready().full,'not refilled in 53 frames');
  hold('KeyA',1);ok(ready().full,'burst refills half in 0.9 s');
  tap('KeyQ');tick(28);
  ok(P.spirit().id==='sw'&&!$('valor').offsetWidth&&!$('lancerHud').offsetWidth&&
    !$('dash').hidden,'regular HUD after swap');
  P.swapCd=0;tap('KeyQ');tick(35);ok(P.spirit().id==='lancer'&&$('valor').offsetWidth,'restored meter');

  reset(-115);run();cast('Digit3');tap('ShiftLeft');until(()=>!P.dash);
  ok(!ready().ratio&&ready().burst>0,'ram spends the half bar left by a charged rally');
  hold('KeyA',54);speed(.5);
  // Turn to leave room for the next empowered cleave.
  hold('KeyD',24);hold('KeyA',29);ok(!ready().full,'not full after 107 running frames post-ram');
  hold('KeyA',1);ok(ready().full&&!UI.slots[2].icon.endsWith('_ready'),'cooling ultimate stays dim at full valor');
  icons('_rally_ready','_rally_ready','_rally');
  cast('Digit1');hold('KeyD',54);speed(1);
  icons('_rally','_rally_ready','_rally');

  // Expiry changes the artwork even if the meter stays full.
  reset(-115);cast('Digit3');tick(193);hold('KeyA',108);
  icons('_rally_ready','_rally_ready','_rally');flag(true);
  until(()=>!ready().burst);flag(false);
  ok(ready().full,'meter survives rally expiry');icons('_ready','_ready','');

  // Already cooling skills and casts made during the buff use the same clock.
  reset(-115);cast('Digit1');cast('Digit2');tap('Digit3');
  const c=P.cds[0];
  const initial=c.slice();ok(initial[2]===18&&initial[0]>3&&initial[1]>6,'cooldowns at rally start');
  icons('_rally','_rally','_rally');
  ok(UI.slots.slice(0,2).every(slot=>slot.e.classList.contains('rally'))&&
    UI.slots[2].num.textContent==='6'&&UI.slots[2].e.classList.contains('rallying'),'accelerated slot hints');
  tick(60);
  ok(UI.slots[2].num.textContent==='5','rally countdown ticks once per second');
  ok(near(c[0],initial[0]-2)&&near(c[1],initial[1]-2)&&near(c[2],17),'only the first two cooldowns accelerate');
  tick(150);ok(!c[0]&&!c[1],'earlier casts ready again');
  tap('Digit2');tick(60);ok(near(c[1],5),'new cast accelerates');
  tick(87);ok(UI.slots[2].num.textContent==='1'&&ready().burst>0,'last frame of rally');
  icons('_rally','_rally','_rally');
  tick(1);ok(!ready().burst&&!UI.slots[2].bar&&!UI.slots[2].num.textContent&&
    !UI.slots.some(s=>s.e.classList.contains('rally')||s.e.classList.contains('rallying')),'rally ends at six seconds');
  icons();
  const normal=c.slice();
  tick(60);ok(near(c[1],normal[1]-1)&&near(c[2],normal[2]-1),'no permanent boost');
  reset(-115);cast('Digit1');cast('Digit3');
  const a=P.cds[0],remaining=a[0],beforeSwap=Game.run.time;
  P.cds[1]=[4,4,4];tap('KeyQ');tick(59);
  const active=Game.run.time-beforeSwap; // Swapping briefly freezes combat.
  ok(P.cur===1&&active>.8&&near(a[0],remaining-2*active)&&P.cds[1].every(t=>near(t,4-active)),'rally stays with the rider after swap');

  for(const stage of [1,2]){
    BENCH.kingDrill.target='sking'+stage;
    reset();
    const king=Game.boss,origin=king.x;
    P.x=origin-55;P.dz=king.dz;cast('Digit1');
    ok(dmg()===44&&king.guard===6&&king.on&&king.x===origin&&near(ready().ratio,.25),
       'ordinary sweep chips boss guard and earns valor without launching the boss '+stage);
    reset();
    if(stage===2){
      const boss=Game.boss;
      P.x=boss.x-52;P.dz=View.min;boss.dz=View.max;
      hold('KeyD',20);ok(!dmg(),'no contact across lanes');
      P.dz=boss.dz;hold('KeyD',8);
      ok(dmg()===5&&boss.guard===1&&boss.on&&!(boss.broken>0),'ride chips boss guard without launch');
      hold('KeyD',6);ok(boss.guard===1,'no duplicate guard damage');
      tap('ShiftLeft');ok(boss.guard===3&&boss.on&&!(boss.broken>0),'ram chips two more guard');
      reset();
      const weak=Game.boss;
      P.x=weak.x-28;P.dz=weak.dz;weak.guard=STAGGER.need[0]-1;
      tap('KeyD');ok(weak.broken>0&&weak.on&&weak.cracks===1,'threshold stagger without launch');
      reset()
    }
    const b=Game.boss;
    ok(b.id==='sking'&&!!View.on===(stage===2),'phase '+stage);
    P.x=b.x-36;P.dz=b.dz;P.dir=1;
    const start=b.x;
    Object.assign(P.spirit(),{valor:1,rodeAt:Game.run.time});
    cast('Digit3');
    ok(b.guard===9&&b.on&&P.x<b.x,'one army stagger despite overlapping riders');
    // Turn back while charging, but stay out of contact range until the cleave.
    hold('KeyA',38);hold('KeyD',16);ok(ready().full,'recharge before cleave');
    P.dir=1;cast('Digit1');tick(40);
    ok(b.x===start&&b.on&&P.x<b.x,'boss stays on the ground in front');
    ok(dmg()===34+12+54&&b.guard===23,'single wave, charge, cleave and stagger '+stage);
    Object.assign(P.spirit(),{valor:1,rodeAt:Game.run.time});
    cast('Digit2');
    ok(P.on&&b.on&&b.x===start&&P.x<b.x&&dmg()===34+12+54+54,'boss ignores launch '+stage)
  }
  return 'Lancer passed: movement, decay, collisions, Shift, both forms, burst, HUD, swap, both boss phases'
}"""


CHAIN = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  ok(Studio.scene.part==='chain','demo route');
  Math.random=()=>.5;
  const demos=Back.demos('heroes').filter(d=>d.id==='lancer'&&d.part!=='practice');
  ok(demos.length===13,'all demo routes');
  const {runSeconds,rallyRate}=SP('lancer').valor,runFrames=60*runSeconds;
  for(const d of demos){
    Studio.play(d);ST.crit=0;
    const actions=[];
    let last,ridden=0;
    for(let i=0;i<600&&!Studio.over;i++){
      const x=P.x,before=Game.stat.dmg,full=Lancer.ready().full;
      step();if(i%8===0)draw();
      ok(P.x>16&&P.x<W.w-16,'rode into wall '+d.part);
      // Count moving frames only up to full valor, skipping hit stop and forced motion.
      if(!full&&P.spirit().riding&&x!==P.x)ridden++;
      if(d.part==='dash'&&i===80)ok(Game.stat.dmg===5&&P.charges===2,'demo rides through first foe');
      if(P.act&&P.act!==last){
        actions.push({anim:P.act.def.anim,charged:!!P.act.charged,dir:P.dir,ridden,dmg:0});
        ridden=0
      }
      // A charge can connect on its first frame. Exclude trample damage between casts.
      if(P.act)actions.at(-1).dmg+=Game.stat.dmg-before;
      last=P.act
    }
    ok(Studio.over>0,'demo timeout '+d.part);
    for(const [i,a] of actions.entries()){
      ok(a.dmg>0,'missed '+d.part+' '+a.anim);
      if(a.charged)ok(a.ridden===Math.ceil(i?runFrames*.5/rallyRate:runFrames),'charge timing '+d.part+' '+a.anim)
    }
    if(d.part==='chain'){
      ok(actions.map(a=>a.anim).join()==='lancer_banner,lancer_cleave,lancer_charge','chain moves');
      ok(actions.every(a=>a.charged)&&actions.map(a=>a.dir).join()==='1,1,-1','charged return')
    }else if(d.part==='dash'){
      ok(Game.stat.dmg===5+9*2,'demo then rams two foes')
    }else{
      ok(actions.length&&actions[0].charged===(d.normal!==undefined),'form '+d.part);
      if(d.part===0)ok(actions[0].dmg===88,'ordinary sweep demo hits both targets')
    }
    ok(Game.stat.dmg>0,'missed demo '+d.part)
  }
  return 'Lancer passed: all 13 demos including the charged turn and return'
}"""


FROZEN_SCORE = """() => {
  const tick=n=>{while(n-->0)step();draw()},tap=k=>{keyDown(k);tick(1);keyUp(k)};
  // Win freezes the score, but must not freeze cooldowns or rally time.
  Input.clear();Studio.sw.still=true;Studio.start();tick(1);
  W.foes=[];Game.phase='won';
  const score=Game.run.time;
  tap('Digit3');tick(358);
  if(UI.slots[2].num.textContent!=='1')throw Error('missing final second');
  tick(1);
  if(Game.run.time!==score||Lancer.ready().burst||UI.slots[2].bar)throw Error('frozen score extended rally');
  tap('Digit1');tick(60);
  if(Math.abs(P.cds[P.cur][0]-4)>.001)throw Error('accelerated after rally ended');
  return 'Frozen score passed: rally and cooldowns expire after combat ends'
}"""


CAMPAIGN = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  const tick=n=>{for(let i=0;i<n;i++)step();draw()};
  const hold=(code,n)=>{keyDown(code);tick(n);keyUp(code)};
  const tap=code=>hold(code,1);
  const use=t=>{
    ok(t,'missing interaction');
    P.x=t.x;P.y=t.y;draw();
    ok(UI.target===t,'unreachable '+(t.reward||t.spirit?.id));
    tap('KeyE')
  };
  const team=()=>P.spirits.map(s=>s.id).join();
  const pool=recruits(),i=pool.indexOf('lancer'),q=Q('lancer'),kit=SP('lancer');
  ok(!Studio.on&&Save.ok&&OPEN().includes('lancer')&&i>=0&&kit.q===2&&q.odds>0,'campaign roster');
  UI.close();Game.camp();Town.go('yard');P.x=178;draw();tap('KeyE');
  ok($('t_lancer')&&$('t_wizard')&&$('t_sw'),'training rack');
  $('t_lancer').click();tick(1);
  ok(P.spirit().id==='lancer'&&UI.slots.length===3&&$('valor').offsetWidth&&
     $('lancerHud').offsetWidth&&$('dash').hidden,'mounted trial HUD');
  // Account for the longer strides on the way back to the rack.
  hold('KeyA',62);hold('KeyD',50);hold('KeyA',50);hold('KeyD',54);
  const tip=$('tip').getBoundingClientRect(),meter=$('valor').getBoundingClientRect();
  ok(Math.abs(P.x-178)<.1&&tip.height&&tip.bottom<meter.top&&meter.width===22*UI.zoom/UI.r,
     'rack prompt clears the meter');
  ok(Lancer.ready().full&&UI.slots.every(s=>s.icon.endsWith('_ready')),'trial charge');
  tap('Digit1');
  ok(P.act?.def===kit.skills[0].charged&&Lancer.ready().ratio===.5,'trial cleave');
  tick(110);
  ok(Lancer.ready().ratio>0&&Lancer.ready().ratio<.5,'trial momentum decays');
  tick(50);
  ok(!Lancer.ready().ratio,'trial momentum expires');

  // Face the empty end of the yard so hit stop cannot extend either timer.
  P.x=150;P.dir=-1;
  tap('Digit2');
  ok(Lancer.ready().haste>1.9&&heroSpeed()>kit.speed,'trial haste starts');
  tick(60);ok(Math.abs(Lancer.ready().haste-1)<.05,'trial haste ticks');
  tick(60);ok(!Lancer.ready().haste&&heroSpeed()===kit.speed,'trial haste ends');
  tap('Digit3');
  ok(Lancer.ready().burst>5.9&&UI.slots.every(slot=>slot.icon===slot.s.icon+'_rally'),'trial rally starts');
  tick(180);ok(Math.abs(Lancer.ready().burst-3)<.05&&UI.slots[2].num.textContent==='3','trial rally ticks');
  tick(180);ok(!Lancer.ready().burst&&Game.run.time===0&&UI.slots.every(slot=>slot.icon===slot.s.icon),
     'trial rally ends without advancing run');

  // The two closest dummies can be struck during the same ram.
  Town.teach('dash');
  const [,dummy,club]=W.foes;
  P.x=dummy.x-30;P.dir=1;
  tap('ShiftLeft');
  const hits=P.dash?.ram.targets;
  ok(hits?.has(dummy)&&Town.lesson?.have===1,'first ram hit counts for the instructor');
  tick(24);
  ok(!P.dash&&hits.has(club)&&Town.lesson?.have===1,'second target does not count as another ram');
  Town.go('hall');tick(1);
  ok(team()==='sw'&&!Save.data.seen.includes('lancer')&&$('valor').hidden&&
     $('lancerHud').hidden,'leaving the yard restores the starting hero');
  UI.altar();
  ok($('a_lancer')?.classList.contains('shut'),'undiscovered lancer');
  UI.close();

  // Enter the blue gate and collect the real statue. Select the lancer's
  // interval in the weighted pool without changing the roster or save.
  const weight=ids=>ids.reduce((s,id)=>s+Q(id).odds,0);
  const roll=(weight(pool.slice(0,i))+q.odds/2)/weight(pool);
  const drop=fn=>{
    const random=Math.random;
    try{Math.random=()=>roll;fn()}finally{Math.random=random}
    return W.things.find(t=>t.spirit?.id==='lancer')
  };
  Town.go('out');Game.cleared();tick(65);
  use(W.things.find(t=>t.door&&t.reward==='stone'));
  ok(Game.run.idx===1&&Game.run.reward==='stone','blue gate');
  const first=drop(()=>Game.cleared());
  ok(first&&!first.duplicate,'lancer statue');
  use(first);
  ok(team()==='sw,lancer'&&P.cur===0&&Save.data.seen.includes('lancer'),'recruit into reserve');
  const shards=Game.run.shards,dupe=drop(()=>Game.stone(P.x));
  ok(dupe?.duplicate,'duplicate lancer');
  use(dupe);
  ok(team()==='sw,lancer'&&Game.run.shards===shards+q.shards,'duplicate epic shards');
  tick(65);
  const targets=[-18,18].map(dx=>spawn('goblin',P.x+dx,P.y,{born:2}));
  // Let the swap finish both targets so neither can interrupt the timed ride.
  for(const f of targets)f.hp=1;
  tap('KeyQ');
  ok(P.spirit().id==='lancer'&&P.act?.def===kit.swap&&P.swapCd>0,'lancer arrival');
  tick(35);
  ok(targets.every(f=>f.hp<=0),'arrival sweep hits both sides');
  tap('Digit3');tick(60);
  hold('KeyA',54);
  ok(Lancer.ready().burst>0&&Math.abs(Lancer.ready().ratio-.5)<.001&&P.cds[1][2]>0,'campaign rally');
  use(W.things.find(t=>t.door));
  ok(Game.run.idx===2&&Game.kept()?.cur===1,'lancer checkpoint');
  return 'Campaign passed: trial timers, ram lesson, blue gate, recruitment, duplicate, arrival sweep and rally'
}"""


RESUME = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  ok(!Studio.on&&Save.data.team.join()==='sw'&&Save.data.seen.includes('lancer'),'saved discovery');
  UI.close();Game.resume();draw();
  ok(Game.mode==='run'&&Game.run.idx===2&&P.cur===1&&P.spirit().id==='lancer'&&
     P.spirits[0].id==='sw','resumed party');
  ok(P.cds[1][2]>0&&P.swapCd>0&&Lancer.ready().burst>0&&Math.abs(Lancer.ready().ratio-.5)<.001,
     'cooldowns, rally and momentum restored');
  ok($('valor').getAttribute('aria-valuenow')==='50'&&$('lancerHud').offsetWidth&&
     $('dash').hidden,'resumed mounted HUD');
  for(let i=0;i<90&&!W.foes.length;i++)step();
  const foe=W.foes.find(f=>f.id==='goblin');
  ok(foe,'campaign wave');
  foe.x=P.x+28;foe.y=P.y;
  keyDown('KeyJ');step();keyUp('KeyJ');
  for(let i=0;i<18;i++)step();
  draw();ok(foe.hp<foe.max,'lancer attack after reload');
  UI.altar();
  ok($('a_lancer')&&!$('a_lancer').classList.contains('shut'),'discovered altar entry');
  $('a_lancer').click();
  const kit=SP('lancer');
  ok([...kit.skills,kit.swap].every(s=>$('peek').textContent.includes(s.name)),'lancer altar skills');
  return 'Reload passed: discovery, active lancer, cooldowns, rally, momentum, combat and altar'
}"""


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL'),
                                     args=['--mute-audio', '--disable-webgl'])
        for route, scenarios in [('#dev/heroes/lancer/practice', [PRACTICE]),
                                 ('#dev/heroes/lancer/chain', [CHAIN]),
                                 ('#dev/heroes/lancer/practice', [FROZEN_SCORE]), ('', [CAMPAIGN, RESUME])]:
            page = browser.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(GAME + route)
            for i, scenario in enumerate(scenarios):
                if i:
                    page.reload()
                page.wait_for_function("typeof g!=='undefined' && !!g")
                page.evaluate("Game.hold=true;Game.silent=Studio.on")
                print(page.evaluate(scenario))
                assert not errors, errors
            page.close()
        browser.close()
