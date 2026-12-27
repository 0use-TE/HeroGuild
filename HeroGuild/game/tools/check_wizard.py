"""Wizard practice and campaign regression. Run after building game.html."""
import os
from check_templar import GAME, sync_playwright


PRACTICE = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  const tick=n=>{for(let i=0;i<n;i++)step();draw()};
  const until=(fn,n=130)=>{while(!fn()&&n-->0)step();draw();ok(fn(),'timeout: '+fn)};
  const tap=key=>{keyDown(key);tick(1);keyUp(key)};
  const cast=i=>{tap('Digit'+i);until(()=>!P.act)};
  const bolts=()=>W.zones.filter(z=>z.wizardBolt);
  const meteors=()=>W.zones.filter(z=>z.wizard==='meteor');
  const icon=name=>ok(UI.slots[2].icon===name,'expected '+name+', got '+UI.slots[2].icon);
  const hint=text=>{
    Studio.say();
    const message=$('st_wizard')?.textContent;
    ok(message?.includes(text),'expected wizard hint '+text+', got '+message)
  };
  const damage=n=>Math.round(n*Q('wizard').attack*(1+ST.atk));
  const drill=BENCH.drillFor('wizard');
  const reset=(...offsets)=>{
    Object.assign(drill,{foe:'goblin',life:0,n:offsets.length});
    Studio.sw.still=true;Studio.sw.free=false;
    Studio.start();ST.crit=0;
    W.foes.forEach((f,i)=>{f.x=P.x+offsets[i]});
    tick(1);icon('meteor')
  };
  ok(Studio.on&&P.spirit().id==='wizard'&&P.spirits[1].id==='sw','wizard practice party');
  const random=Math.random;
  try{
    // Flat practice room, fixed variance and no critical hits. Infinite-life
    // practice can refill a target every frame, so read damage from the run.
    Math.random=()=>.5;
    reset(42,92);hint('按 1');
    for(const i of [0,1,2]){
      const before=Game.stat.dmg,heavy=i===2;
      tap('KeyJ');
      ok(P.act?.def===SP('wizard').combo[i],'combo stage '+i);
      until(()=>bolts().length);
      const b=bolts()[0];
      ok(!b.echo&&b.kind===(heavy?'heavy':'bolt'),'bolt type '+i);
      until(()=>!P.act&&!bolts().length);
      ok(b.hit.size===(heavy?2:1)&&b.hit.has(W.foes[0]),'piercing '+i);
      ok(Game.stat.dmg-before===(heavy?2*damage(16):damage(9)),'bolt damage '+i)
    }
    reset(120);
    keyDown('KeyW');tap('KeyJ');until(()=>bolts().length);keyUp('KeyW');
    ok(bolts()[0].vy<0,'upward shot');

    const dive=()=>W.zones.find(z=>z.wizard==='plunge');
    const launch=()=>{
      keyDown('Space');tick(20);keyUp('Space');
      const y=P.y;
      keyDown('KeyS');tap('KeyJ');keyUp('KeyS');
      ok(P.act?.def===CHOPS.wizard&&dive()&&P.vy<0&&P.y<y,'down + attack recoil')
    };
    reset(-8,78);
    cast(1);
    const star=Wizard.core();
    launch();
    until(()=>!dive());
    ok(Game.stat.dmg===damage(18)+damage(7),'plunge and core pulse');
    ok(Wizard.core()===star&&!star.bound,'pulse consumed the star');
    until(()=>!P.act);
    keyDown('KeyS');tap('KeyJ');keyUp('KeyS');
    ok(!P.on&&P.act?.def===SP('wizard').combo[0]&&!dive(),'repeat recoil in midair');
    until(()=>P.on&&!P.act);
    launch();
    until(()=>!dive());
    cast(3);ok(meteors()[0]?.kind==='collapse','plunge broke the meteor link');

    // A falling star, like a normal bolt, passes through one-way platforms.
    reset(55);
    P.x=W.foes[0].x;P.y=W.plats[0].y;P.on=W.plats[0];
    const impact=()=>{
      launch();
      const shot=dive(),burst=WizardFx.burst;
      let ringY;
      try{
        WizardFx.burst=(x,y,t,kind,r)=>{
          if(kind==='plunge')ringY=y;
          burst(x,y,t,kind,r)
        };
        until(()=>!dive())
      }finally{WizardFx.burst=burst}
      return {shot,ringY}
    };
    const {shot,ringY}=impact();
    ok(shot.y>W.plats[0].y&&shot.y<W.groundAt(shot.x)&&Game.stat.dmg===damage(18),
       'the star missed the enemy below the ledge');
    ok(ringY===W.foes[0].y,'plunge ring floated above grounded target');
    until(()=>P.on&&!P.act);
    keyDown('KeyS');tap('KeyJ');until(()=>bolts().length);keyUp('KeyS');
    ok(bolts()[0].vy>0&&!dive(),'downward shot from a ledge');

    reset(55);
    const ledge=W.plats[0],foeOnLedge=W.foes[0];
    P.x=foeOnLedge.x;P.y=foeOnLedge.y=ledge.y;P.on=foeOnLedge.on=ledge;
    ok(impact().ringY===ledge.y,'plunge ring missed the platform');
    reset(100);
    const bat=spawn('bat',P.x+5,P.y-10,{born:1});
    const air=impact();
    ok(air.ringY===air.shot.y&&air.ringY<bat.y,'airborne impact snapped to ground');

    // Check actual draw order with a boss covering the star, with and without depth.
    const foe=drawFoe,orb=WizardFx.core,beam=WizardFx.rift,order=[];
    try{
      drawFoe=f=>{order.push('foe');foe(f)};
      WizardFx.core=(...args)=>{order.push('orb');orb(...args)};
      WizardFx.rift=(...args)=>{order.push('beam');beam(...args)};
      for(const deep of [false,true]){
        BENCH.kingDrill.target=deep?'sking2':'sking1';
        Studio.start();
        const king=Game.boss;
        P.x=king.x-78;
        if(deep)P.dz=king.dz-5;
        cast(1);cast(2);
        order.length=0;draw();
        ok(order.includes('foe')&&order.indexOf('beam')>order.lastIndexOf('foe')&&
           order.indexOf('orb')>order.indexOf('beam'),'occluded star '+deep)
      }
    }finally{
      BENCH.kingDrill.target='';
      drawFoe=foe;WizardFx.core=orb;WizardFx.rift=beam
    }

    reset(116);
    const far=W.foes[0],start=far.x;
    cast(1);icon('collapse');hint('按 2');
    ok(far.x<start,'core did not pull the target');
    tap('KeyJ');until(()=>bolts().length===3);
    ok(bolts().every(b=>b.kind==='shard'&&!b.echo),'three shards replace one bolt');
    until(()=>!bolts().length);
    ok(Game.stat.dmg===3*damage(9*.35),'homing shard damage');
    until(()=>!Wizard.core(),200);icon('meteor');
    ok(Game.stat.dmg===3*damage(9*.35)+damage(16),'expired core explosion');

    // The mirror aims back at its nearest enemy while the caster faces right.
    reset(-54,144);
    const x=P.x;
    cast(2);icon('twinstar');hint('按 1');
    ok(Wizard.mirror()?.x===x&&P.x===x+SP('wizard').skills[1].fx[0].reach&&P.inv>0&&!P.blink,'blink and mirror');
    tap('KeyJ');until(()=>bolts().length===2);
    const real=bolts().find(b=>!b.echo),echo=bolts().find(b=>b.echo);
    ok(real.vx>0&&echo.vx<0&&echo.dmg===real.dmg*.25,'independent mirror aim and power');
    until(()=>!bolts().length);
    ok(real.hit.has(W.foes[1])&&echo.hit.has(W.foes[0]),'mirror missed');
    ok(Game.stat.dmg===damage(9)+damage(9*.25),'mirror damage');
    until(()=>!Wizard.mirror(),200);icon('meteor');
    reset(90);P.x=30;
    keyDown('KeyA');cast(2);keyUp('KeyA');
    ok(P.x===P.hw&&P.y===W.groundAt(P.x)&&!P.blink,'blink through room edge');

    reset(150);
    cast(1);cast(2);
    keyDown('KeyA');tap('KeyJ');keyUp('KeyA');
    until(()=>bolts().some(b=>b.kind==='shard'));
    ok(bolts().filter(b=>!b.echo&&b.kind==='shard').length===3,'shot back through the core');
    until(()=>bolts().filter(b=>b.echo&&b.kind==='shard').length===3);
    ok(bolts().filter(b=>b.echo).every(b=>b.scale===.25*.35),'mirror shard stagger scale');

    // Swap out and back with the practice cooldown toggle. The new boss
    // receives the same nova as the goblin, without its immobilization.
    reset(155);
    Studio.sw.free=true;
    tap('KeyQ');until(()=>!P.act&&!P.veil&&P.swapCd===0);
    ok(P.spirit().id==='sw','swap out');
    const goblin=W.foes[0];goblin.x=P.x+24;
    const boss=spawn('sking',P.x-28,P.y,{born:2});
    tap('KeyQ');until(()=>goblin.freeze>0);
    ok(P.spirit().id==='wizard'&&Math.abs(goblin.freeze+1/60-1.5)<1e-6,'frost duration');
    ok(boss.hp<boss.max&&boss.freeze<=0,'boss frost immunity');
    until(()=>goblin.freeze<=0);

    for(const order of ['12','21']){
      reset(40);
      for(const i of order)cast(i);
      icon('apocalypse');hint('按 3');
      ok(Wizard.core()&&Wizard.mirror(),'missing rift ends '+order);
      ok(UI.slots[0].icon==='rift'&&UI.slots[1].icon==='rift','rift icons '+order);
      until(()=>Game.stat.dmg>=2*damage(1),35);
      ok(Game.stat.dmg===2*damage(1),'rift pulses '+order)
    }

    // Verify the preview, the actual drops and both impacts of each combo.
    for(const [prefix,preview,kinds,hits,offsets] of [
      ['','meteor','single',[40],[86]],
      ['1','collapse','collapse',[40,14],[78]],
      ['2','twinstar','single,small',[40,20],[168,86]],
      ['12','apocalypse','apocalypse',[64,16],[78]]
    ]){
      reset(...offsets);
      for(const i of prefix)cast(i);
      icon(preview);
      const before=Game.stat.dmg;
      tap('Digit3');
      if(preview==='apocalypse')hint('星界毁灭');
      ok(meteors().map(z=>z.kind).join()===kinds,'meteor variant '+preview);
      if(preview==='twinstar')
        ok(meteors().every((z,i)=>z.x===W.foes[i].x),'twin meteors should choose distinct targets');
      ok(!Wizard.core()&&!Wizard.mirror(),'spent summons still active '+preview);
      until(()=>!meteors().length);tick(25);icon('meteor');
      const expected=hits.reduce((total,n)=>total+damage(n),0);
      ok(Game.stat.dmg-before===expected,preview+' damage '+(Game.stat.dmg-before)+' expected '+expected)
    }
    // Blink through a lone target: both stones must still lock onto it.
    reset(42);cast(2);tap('Digit3');
    ok(meteors().length===2&&meteors().every(z=>z.x===W.foes[0].x),'single-target double drop');
    until(()=>!meteors().length);
    ok(Game.stat.dmg===damage(40)+damage(20),'double meteor missed after blinking past target');
    // A quick roll across the keys must retain the third press.
    reset(78);
    tap('Digit1');tick(3);tap('Digit2');tick(3);tap('Digit3');
    until(()=>meteors().length>0,45);
    ok(meteors()[0].kind==='apocalypse','fast spell sequence');
    ok(P.cds[0].every(cd=>cd>0),'cooldowns skipped');
    const x0=P.x;
    keyDown('KeyD');tick(10);keyUp('KeyD');
    ok(P.x>x0&&P.stride>=0,'caster locked during meteor');
    reset(150);cast(1);cast(2);tap('KeyJ');until(()=>bolts().length);
    ok(Wizard.core()&&Wizard.mirror(),'room cleanup setup')
  }finally{Math.random=random}

  Game.next('gear');tick(1);icon('meteor');
  ok(W.room!=='rest'&&!W.zones.some(z=>z.wizard||z.wizardBolt),'summons or projectiles crossed a door');
  // Reversed input order on a depth-enabled floor. The beam can damage
  // a boss on the way to the star without dragging it into the impact.
  reset(100);
  W.load('glade');Game.enter(96);
  const lord=spawn('sking',174,W.groundAt(174),{born:2});
  const mob=spawn('goblin',211,W.groundAt(211));
  View.open();View.k=1;P.dz=32;lord.dz=30;mob.dz=36;
  lord.hp=lord.max=1200;mob.hp=mob.max=900;
  const bx=lord.x;
  for(const key of ['Digit2','Digit1','Digit3']){tap(key);tick(3)}
  until(()=>meteors().length>0,45);
  ok(meteors()[0].kind==='apocalypse','reversed spell sequence');
  tick(85);
  ok(lord.x===bx&&lord.hp<lord.max&&mob.hp<mob.max&&Number.isFinite(mob.dz),'depth or boss pull');
  const links={amplify:'shard',echo:'echo',rift:'rift',collapse:'collapse',twinstar:'small',apocalypse:'apocalypse'};
  const demos=Back.demos('heroes').filter(d=>d.id==='wizard');
  for(const [part,kind] of Object.entries(links)){
    Studio.play(demos.find(d=>d.part===part));
    until(()=>kind==='rift'?Wizard.core()&&Wizard.mirror():W.zones.some(z=>kind==='echo'?z.echo:z.kind===kind),165);
    tick(65);
    ok(Game.stat.dmg>0,'demo missed '+part)
  }
  Back.open('heroes');
  const actions='.wizardLesson .wizardActions ';
  ok(document.querySelectorAll('.wizardSpells .card').length===3,'wizard spell cards');
  ok(document.querySelectorAll('.wizardLinks .card').length===6,'wizard combo cards');
  const plunge=[...document.querySelectorAll('.wizardBasicCards .card')].find(b=>b.textContent.includes('星落回跃'));
  ok(plunge?.querySelectorAll('kbd').length===3,'plunge controls');
  plunge.click();
  until(()=>P.act?.def===CHOPS.wizard,100);
  ok(Wizard.core(),'missing star in plunge demo');
  tick(20);ok(Game.stat.dmg>0&&Wizard.core(),'plunge demo missed');
  Back.open('heroes');
  document.querySelector(actions+'.go').click();
  ok(!Back.on&&Studio.scene.part==='practice','wizard practice button');hint('按 1');
  Back.open('heroes');
  document.querySelector(actions+'button:first-child').click();
  ok(!Back.on&&Studio.scene.part==='apocalypse','full wizard demo');
  tap('KeyD');
  ok(Studio.scene.part==='practice','take control of wizard demo');hint('按 1');
  return 'Wizard practice passed: plunge, star layers, bolts, shards, mirror, blink, frost, rift, four meteor forms, room transition, guide and hints'
}"""


CAMPAIGN = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  const tick=n=>{for(let i=0;i<n;i++)step();draw()};
  const tap=code=>{keyDown(code);tick(1);keyUp(code)};
  const use=t=>{
    ok(t,'missing interaction');
    P.x=t.x;P.y=t.y;draw();
    ok(UI.target===t,'unreachable '+(t.reward||t.spirit?.id));
    tap('KeyE')
  };
  const team=()=>P.spirits.map(s=>s.id).join();
  const pool=recruits(),i=pool.indexOf('wizard'),q=Q('wizard');
  ok(!Studio.on&&Save.ok&&OPEN().includes('wizard')&&i>=0&&SP('wizard').q===2&&q.odds>0,'campaign roster');
  UI.close();Game.camp();Town.go('yard');P.x=178;draw();tap('KeyE');
  ok($('t_wizard')&&$('t_templar')&&$('t_sw'),'training rack');
  $('t_wizard').click();tick(1);
  ok(P.spirit().id==='wizard'&&UI.slots.length===3,'trial wizard');
  tap('Digit1');tick(23);tap('Digit2');tick(20);
  ok(Wizard.core()&&Wizard.mirror()&&UI.slots[2].icon==='apocalypse','trial combo');
  Town.go('hall');tick(1);
  ok(team()==='sw'&&!Save.data.seen.includes('wizard')&&!Wizard.core()&&!Wizard.mirror(),'trial persisted');
  UI.altar();ok($('a_wizard')?.classList.contains('shut'),'undiscovered wizard');UI.close();

  // Use the real blue gate and pickups. Force only the draw within the wizard's weight.
  const weight=ids=>ids.reduce((s,id)=>s+Q(id).odds,0);
  const roll=(weight(pool.slice(0,i))+q.odds/2)/weight(pool);
  const drop=fn=>{
    const random=Math.random;
    try{Math.random=()=>roll;fn()}finally{Math.random=random}
    return W.things.find(t=>t.spirit?.id==='wizard')
  };
  Town.go('out');Game.cleared();tick(65);
  use(W.things.find(t=>t.door&&t.reward==='stone'));
  ok(Game.run.idx===1&&Game.run.reward==='stone','blue gate');
  const first=drop(()=>Game.cleared());
  ok(first&&!first.duplicate,'wizard statue');
  use(first);
  ok(team()==='sw,wizard'&&P.cur===0&&Save.data.seen.includes('wizard'),'recruit into reserve');
  const shards=Game.run.shards,dupe=drop(()=>Game.stone(P.x));
  ok(dupe?.duplicate,'duplicate wizard');
  use(dupe);
  ok(team()==='sw,wizard'&&Game.run.shards===shards+q.shards,'epic shards');
  tick(65);
  const target=spawn('goblin',P.x+18,P.y,{born:2});
  tap('KeyQ');tick(24);
  ok(P.spirit().id==='wizard'&&P.swapCd>0&&target.freeze>0,'frost nova on arrival');
  tap('Digit1');tick(22);
  ok(Wizard.core()&&P.cds[1][0]>0,'campaign core');
  use(W.things.find(t=>t.door));
  ok(Game.run.idx===2&&Game.kept()?.cur===1&&!Wizard.core(),'wizard checkpoint');
  return 'Campaign passed: wizard trial, blue gate, recruitment, duplicate, frost nova and checkpoint'
}"""


RESUME = """() => {
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  ok(!Studio.on&&Save.data.team.join()==='sw'&&Save.data.seen.includes('wizard'),'saved discovery');
  UI.close();Game.resume();draw();
  ok(Game.mode==='run'&&Game.run.idx===2&&P.cur===1&&P.spirit().id==='wizard'&&P.spirits[0].id==='sw','resumed party');
  ok(P.cds[1][0]>0&&P.swapCd>0&&!Wizard.core()&&UI.slots[2].icon==='meteor','cooldown and room state');
  for(let i=0;i<90&&!W.foes.length;i++)step();
  const foe=W.foes.find(f=>f.id==='goblin'),damage=Game.stat.dmg;
  ok(foe,'campaign wave');
  foe.x=P.x+54;foe.y=P.y;
  keyDown('KeyJ');for(let i=0;i<26;i++)step();keyUp('KeyJ');draw();
  ok(Game.stat.dmg>damage,'wizard attack after reload');
  UI.altar();
  ok($('a_wizard')&&!$('a_wizard').classList.contains('shut'),'discovered altar entry');
  $('a_wizard').click();
  const kit=SP('wizard');
  ok([...kit.skills,kit.swap].every(s=>$('peek').textContent.includes(s.name)),'wizard altar skills');
  return 'Reload passed: discovery, active wizard, cooldowns, campaign damage and altar'
}"""


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL'),
                                     args=['--mute-audio', '--disable-webgl'])
        for route, scenarios in [('#dev/heroes/wizard/practice', [PRACTICE]), ('', [CAMPAIGN, RESUME])]:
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
