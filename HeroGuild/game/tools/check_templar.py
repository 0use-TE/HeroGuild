"""Templar regression for dev practice, guild training and a saved run. Run after building game.html."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

GAME = (Path(__file__).resolve().parents[2] / 'game.html').as_uri()

PRACTICE = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  const tick=n=>{for(let i=0;i<n;i++)step();draw()};
  const until=(fn,n=240)=>{while(!fn()&&n-->0)step();draw();ok(fn(),'timeout: '+fn)};
  const tap=code=>{keyDown(code);tick(1);keyUp(code)};
  const shot=()=>W.shots.find(s=>s.team==='foe');
  const lightIs=n=>{
    const meter=TemplarFx.meter;
    return (P.spirit().light||0)===n&&!meter.hidden&&document.getElementById('who').contains(meter)
      &&meter.title.endsWith(n+' / 3')
  };
  const drill=BENCH.drillFor('templar');
  ok(Studio.on&&P.spirit().id==='templar'&&P.spirits[1].id==='sw','dev roster');
  ok(drill!==BENCH.drill&&drill.life===0&&W.foes.length===1&&W.foes[0].id==='skar','archer drill');

  // Check the packed sprites, not just the source art. The old pale cloak
  // used to show above the shaft, below it and underneath the shield.
  const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d');
  for(const key of ['templar_idle','templar_walk']){
    const sheet=IMG[key];
    canvas.width=sheet.width;canvas.height=sheet.height;ctx.drawImage(sheet,0,0);
    const px=ctx.getImageData(0,0,sheet.width,sheet.height).data;
    const opaque=(x,y)=>px[4*(y*sheet.width+x)+3]>0;
    for(let x=0;x<sheet.width;x+=100){
      if(key==='templar_idle'){
        for(const [u,v] of [[54,49],[55,49],[54,54],[54,55],[54,56],[45,56],[46,56]])
          ok(!opaque(x+u,v),'old mantle at '+[key,x+u,v])
      }
      ok([43,44,45,46,47,48,49,50,51,52,53,54].some(u=>opaque(x+u,56)),'missing boot '+[key,x])
    }
  }

  // Reach the practice ledge from spawn without a double jump.
  keyDown('KeyD');keyDown('Space');
  until(()=>W.plats.includes(P.on),55);
  keyUp('Space');keyUp('KeyD');
  ok(P.y===P.on.y&&P.y<W.groundAt(P.x),'land on practice platform');
  keyDown('KeyS');tap('Space');keyUp('KeyS');
  ok(!P.on&&P.vy>0,'drop through practice platform');
  until(()=>P.on==='ground',35);

  // No hits or hit stop during this exact 60 Hz timing check.
  Studio.sw.still=true;Studio.start();
  const guarding=()=>P.act?.guard!==undefined,cd=()=>P.cds[P.cur][0];
  keyDown('Digit1');tick(89);
  ok(guarding()&&Math.abs(P.act.guard-89/60)<1e-8,'shield expired early');
  tick(1);
  ok(!guarding()&&cd()===1.2,'shield timeout and cooldown start');
  tick(71);ok(cd()>0&&!guarding(),'cooldown ended early');
  tick(1);ok(cd()<1e-8,'cooldown longer than 1.2 seconds');
  tick(20);ok(Input.held('skill1')&&!guarding(),'holding automatically raised shield again');
  keyUp('Digit1');keyDown('Digit1');tick(18);
  ok(guarding(),'new press did not raise shield');
  keyUp('Digit1');tick(8);tap('Digit1');
  ok(!guarding()&&cd()>0,'release bypassed cooldown');

  // Walk toward an actual incoming arrow and block it after the perfect window.
  Studio.sw.still=false;Studio.start();
  until(()=>shot());
  const walkStart=P.x;
  keyDown('Digit1');keyDown('KeyD');until(()=>Game.stat.hurt>0);
  ok(guarding()&&P.x>walkStart+3&&P.vx>0,'shield walk');
  ok(Game.stat.hurt===2&&lightIs(1)&&!W.shots.length,'walking guard');
  hurtHero(8,-1,null);draw();
  ok(Game.stat.hurt===2&&lightIs(1),'invulnerable frame gained light');
  keyUp('KeyD');keyUp('Digit1');
  Studio.start();
  const archer=W.foes[0];
  for(const expected of [1,2,3,3]){
    until(()=>shot()&&shot().x<P.x+42);
    tap('Digit1');
    until(()=>W.shots.some(s=>s.team==='hero'&&s.vx>0),15);
    ok(lightIs(expected)&&P.hp===ST.maxHp,'perfect guard '+expected);
    const damage=Game.stat.dmg;
    until(()=>!W.shots.length);
    ok(Game.stat.dmg>damage&&archer.hp===9999,'reflected arrow missed');
    ok(lightIs(expected),'reflected arrow gained extra light');
    // Follow the archer after knockback, keeping outside its retreat range.
    until(()=>archer.on&&!archer.air&&archer.stun<=0);
    P.x=archer.x-90;
  }
  Studio.sw.still=true;
  tap('KeyQ');ok(P.spirit().id==='sw'&&TemplarFx.meter.hidden,'swap out');
  ok(ST.base.swapTime===12&&P.swapCd>11.9&&P.swapCd<=12,'12 second swap cooldown');
  until(()=>P.swapCd===0,760);
  tap('KeyQ');until(()=>P.wardT>0);
  ok(P.spirit().light===3,'swap erased light');
  until(()=>P.inv<=0&&!P.act);
  hurtHero(10,-1,null);
  ok(!P.wardT&&P.hp===ST.maxHp,'arrival shield');
  tick(8);
  const before=Game.stat.dmg;
  tap('Digit3');until(()=>P.spirit().light===0);
  ok(Game.stat.dmg-before>=Math.round(100*(1+ST.atk)*.94),'empowered judgment missed the archer');
  ok(lightIs(0),'light meter');

  // Freeze damage variance and disable crits. Each impact rounds separately.
  const random=Math.random;
  drill.foe='goblin';
  try{
    Math.random=()=>.5;
    // Practice equips the starter bomb, which passively boosts attack.
    const scale=base=>Math.round(base*Q('templar').attack*(1+ST.atk));
    for(const light of [0,1,2,3]){
      Studio.start();ST.crit=0;
      P.spirit().light=light;W.foes[0].x=P.x+30;
      tap('Digit3');ok(lightIs(light),'judgment spent light before impact');
      until(()=>Game.stat.dmg>0,60);
      ok(Game.stat.dmg===scale(46+18*light)&&lightIs(0),'judgment damage or cost '+light)
    }
    // Cancelling the windup is free. Once launched, even a miss spends light.
    Studio.start();P.spirit().light=3;
    tap('Digit2');tap('ShiftLeft');
    ok(P.dash&&lightIs(3),'rush spent light before launch');
    Studio.start();P.spirit().light=3;W.foes[0].x=W.w-20;
    tap('Digit2');until(()=>!P.act,75);
    ok(!Game.stat.dmg&&lightIs(0),'missed rush did not spend light');
    for(const light of [0,1,2,3])for(const wall of [false,true])for(const n of [1,3]){
      drill.n=n;Studio.start();ST.crit=0;
      P.spirit().light=light;
      if(wall)P.x=W.w-132;
      W.foes.forEach((f,i)=>{f.x=P.x+44+24*i});
      tap('Digit2');ok(lightIs(light),'rush windup cost');
      until(()=>P.act?.rush,15);
      ok(P.act.rush.light===light&&lightIs(0)&&!Game.stat.dmg,'rush snapshot and launch cost');
      // New light must survive both impacts and recovery without boosting this cast.
      const extra=light===2&&n===3?1:0;
      if(extra)Templar.gain();
      until(()=>!P.act?.rush,75);
      const hit=scale(31+6*light),crash=scale(24+4*light);
      ok(Game.stat.dmg===n*(hit+(wall?crash:0)),'rush damage '+[light,wall,n,Game.stat.dmg]);
      if(wall)ok(W.foes.every(f=>f.stun>.5&&f.x>W.w-14),'wall impact');
      until(()=>!P.act,40);
      ok(lightIs(extra),'rush changed light after launch');
      if(light===3&&wall&&n===1){
        const dmg=Game.stat.dmg;
        tap('Digit3');until(()=>Game.stat.dmg>dmg,60);
        ok(Game.stat.dmg-dmg===scale(46)&&lightIs(0),'judgment reused spent rush light')
      }
    }
  }finally{Math.random=random;drill.n=1}
  Studio.start();
  const melee=W.foes[0];melee.x=P.x+20;startAttack(melee);
  until(()=>melee.act?.i===2);
  tap('Digit1');until(()=>Game.stat.dmg>0,20);
  ok(P.hp===ST.maxHp&&lightIs(1),'melee parry and counter should grant one light total');

  // Each row gives the target count for all three swings. Only a landed
  // finisher earns light, regardless of earlier hits or the size of the group.
  for(const series of [[0,0,0],[1,1,1],[1,1,0],[0,0,1],[3,0,0],[0,3,0],[0,0,3]]){
    drill.n=Math.max(1,...series);Studio.start();
    for(const [i,hits] of series.entries()){
      const damage=Game.stat.dmg;
      W.foes.forEach((f,j)=>{f.x=P.x+(hits?8+12*j:120+12*j)});
      tap('KeyJ');
      ok(P.act?.def===SP('templar').combo[i]&&lightIs(0),'combo windup '+i);
      until(()=>Game.stat.dmg>damage||!P.act,60);
      ok(hits?W.foes.every(f=>f.flash>0):Game.stat.dmg===damage,'combo targets '+[i,hits]);
      const expected=i===2&&hits>0?1:0;
      until(()=>!P.act,60);
      ok(lightIs(expected),'light after swing '+[i,hits,expected])
    }
  }
  // A descending shield and its landing hit the same enemy in one attack.
  drill.n=1;Studio.start();W.foes[0].x=P.x+4;
  keyDown('Space');tick(17);keyUp('Space');
  keyDown('KeyS');tap('KeyJ');keyUp('KeyS');
  ok(P.act?.def===CHOPS.templar,'shield plunge did not start');
  until(()=>Game.stat.dmg>0,40);
  ok(!P.on&&lightIs(0),'shield plunge descent should hit without granting light');
  const descent=Game.stat.dmg;
  until(()=>P.on&&Game.stat.dmg>descent,40);
  until(()=>!P.act,60);
  ok(lightIs(0),'shield plunge landing should not grant light');

  // The demo buttons must replay each tier and leave free practice empty.
  const demos=Back.demos('heroes').filter(d=>d.id==='templar');
  const play=part=>Studio.play(demos.find(d=>d.part===part));
  const judge=TemplarFx.judge;
  let impact;
  TemplarFx.judge=function(...args){impact=args;judge.apply(this,args)};
  try{
    for(const part of [1,2]){
      play(part);
      for(const n of [0,1,2,3]){
        impact=null;
        const button=[...document.querySelectorAll('#studio button')].find(b=>b.textContent===n+' 层');
        ok(button,'missing preview tier '+n);
        button.click();tick(1);
        ok(lightIs(n),'preview start '+n);
        if(part===1){
          until(()=>P.act?.rush,80);
          ok(P.act.rush.light===n&&lightIs(0),'preview rush snapshot and cost '+n)
        }else{
          until(()=>impact,90);
          ok(impact[2]===42+14*n&&impact[3]===n&&lightIs(0),'preview judgment '+n)
        }
      }
    }
    play('practice');tick(1);
    ok(lightIs(0),'starting light leaked into practice')
  }finally{TemplarFx.judge=judge}
  return 'Dev practice passed: platform, combo, plunge, hold, parry, reflection, light, swap, ward, judgment and charge'
}"""

CAMPAIGN = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  const tick=n=>{for(let i=0;i<n;i++)step();draw()};
  const tap=code=>{keyDown(code);tick(1);keyUp(code)};
  const use=t=>{
    ok(t,'missing campaign interaction');
    P.x=t.x;P.y=t.y;draw();
    ok(UI.target===t,'unreachable '+(t.reward||t.spirit?.id));
    tap('KeyE')
  };
  const roster=()=>P.spirits.map(s=>s.id).join();
  const pool=recruits(),index=pool.indexOf('templar');
  ok(!Studio.on&&Game.mode==='title'&&Save.ok,'campaign startup');
  ok(OPEN().includes('templar')&&index>=0&&SP('templar').q===2&&Q('templar').odds>0,'epic recruit pool');
  UI.close();Game.camp();
  ok(roster()==='sw'&&!Save.data.seen.includes('templar'),'starter party');
  Town.go('yard');
  if(W.foes.map(f=>f.id).join()!=='dummy,dummy,dummy2'||W.zones.length)
    throw Error('unexpected practice equipment');
  P.x=121;
  for(let i=0;i<300;i++){
    step();
    if(W.shots.length||W.foes.some(f=>f.mobile))throw Error('dev drill leaked into yard');
  }
  P.x=178;draw();tap('KeyE');
  ok($('t_sw')&&$('t_templar'),'training rack roster');
  $('t_templar').click();tick(1);
  ok(P.spirit().id==='templar'&&!TemplarFx.meter.hidden,'training rack selection');
  keyDown('Digit1');tick(5);
  ok(P.act?.guard>0,'training guard');
  tap('KeyE');keyUp('Digit1');$('t_archer').click();tick(1);
  ok(P.spirit().id==='archer'&&!P.act&&TemplarFx.meter.hidden,'guard carried through rack switch');
  Town.go('hall');
  ok(roster()==='sw'&&!Save.data.seen.includes('templar'),'training changed campaign party or discoveries');
  UI.altar();
  ok($('a_templar')?.classList.contains('shut'),'unseen altar entry');
  UI.close();

  // Skip the first two battles but use their actual doors, rewards and pickups.
  // Pick the midpoint of the knight's weighted interval only during the drop.
  const weight=ids=>ids.reduce((sum,id)=>sum+Q(id).odds,0);
  const roll=(weight(pool.slice(0,index))+Q('templar').odds/2)/weight(pool);
  const drop=fn=>{
    const random=Math.random;
    try{Math.random=()=>roll;fn()}finally{Math.random=random}
    const statue=W.things.find(t=>t.spirit?.id==='templar');
    ok(statue,'weighted Templar drop');
    return statue
  };
  Town.go('out');Game.cleared();tick(65);
  use(W.things.find(t=>t.door&&t.reward==='stone'));
  ok(Game.run.idx===1&&Game.run.reward==='stone','blue gate');
  const first=drop(()=>Game.cleared());
  ok(!first.duplicate,'first statue counted as a duplicate');
  use(first);
  ok(roster()==='sw,templar'&&P.cur===0&&Save.data.seen.includes('templar'),'recruit into reserve');
  const shards=Game.run.shards,duplicate=drop(()=>Game.stone(P.x));
  ok(duplicate.duplicate,'duplicate statue');
  use(duplicate);
  ok(Game.run.shards===shards+Q('templar').shards&&roster()==='sw,templar','epic shard reward');
  tick(65);
  tap('KeyQ');
  for(let i=0;i<180&&(P.act||P.inv>0);i++)step();
  ok(P.spirit().id==='templar'&&P.wardT>0&&!P.act&&P.inv<=0,'campaign arrival shield');
  tap('Digit1');hurtHero(8,-P.dir,null);tick(30);
  ok(P.spirit().light===1&&P.cds[P.cur][0]>0,'campaign guard and cooldown');
  use(W.things.find(t=>t.door));
  ok(Game.run.idx===2&&Game.kept()?.cur===1,'room checkpoint');
  return 'Campaign passed: temporary trial, blue gate, epic recruitment, duplicate shards, swap and guard'
}"""

RESUME = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  ok(!Studio.on&&Save.data.team.join()==='sw'&&Save.data.seen.includes('templar'),'saved discovery');
  UI.close();Game.resume();draw();
  ok(Game.mode==='run'&&Game.run.idx===2&&P.cur===1&&P.spirit().id==='templar'&&P.spirits[0].id==='sw','resume party');
  ok(P.spirit().light===1&&P.cds[P.cur][0]>0&&P.swapCd>0&&!TemplarFx.meter.hidden,'resume light and cooldowns');
  // Bring a member of the first wave within reach before the spawn animation ends.
  for(let i=0;i<90&&!W.foes.length;i++)step();
  const foe=W.foes.find(f=>f.id==='goblin'),before=Game.stat.dmg;
  ok(foe,'campaign wave');
  foe.x=P.x+24;foe.y=P.y;
  keyDown('Digit3');step();keyUp('Digit3');
  for(let i=0;i<60&&P.spirit().light;i++)step();
  draw();
  ok(P.spirit().light===0&&Game.stat.dmg>before&&foe.hp<foe.max,'resumed judgment');
  UI.altar();
  ok($('a_templar')&&!$('a_templar').classList.contains('shut'),'discovered altar entry');
  $('a_templar').click();
  const kit=SP('templar');
  ok([...kit.skills,kit.swap].every(s=>$('peek').textContent.includes(s.name)),'altar skill list');
  return 'Reload passed: discoveries, active Templar, light, cooldowns, campaign damage and altar'
}"""

if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL'),
                                     args=['--mute-audio', '--disable-webgl'])
        for route, scenarios in [('#dev/heroes/templar/practice', [PRACTICE]),
                                 ('', [CAMPAIGN, RESUME])]:
            page = browser.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(GAME + route)
            for i, scenario in enumerate(scenarios):
                if i:
                    page.reload()
                page.wait_for_function("typeof g!=='undefined' && !!g")
                page.evaluate("Game.hold=true")
                print(page.evaluate(scenario))
                assert not errors, errors
            page.close()
        browser.close()
