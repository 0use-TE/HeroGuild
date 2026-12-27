"""Check all heroes’ moving attacks, poses and skill layers after a build."""
from check_templar import GAME, sync_playwright


STRIDE = """() => {
  const ok=(v,msg)=>{if(!v)throw Error(msg)};
  const demos=Back.demos('heroes').filter(d=>d.part==='practice');
  const tick=n=>{for(let i=0;i<n;i++)step();draw()};
  const start=d=>{Studio.play(d);Studio.sw.still=true;tick(25)};
  for(const d of demos){
    start(d);
    ok(!Game.run.tuning,'party leaked into hero demo');
    keyDown('KeyD');keyDown('Space');tick(40);
    ok(P.on===W.plats[0]&&P.on,'platform '+d.id);
    keyUp('Space');keyUp('KeyD');keyDown('KeyS');keyDown('Space');tick(1);
    keyUp('Space');keyUp('KeyS');tick(26);
    ok(P.on==='ground','drop '+d.id);
    Studio.start();tick(25);
    const phases=new Set(),key=d.id==='templar'?'Digit1':'KeyJ';
    keyDown('KeyD');keyDown(key);
    for(let i=0;i<78;i++){
      tick(1);
      if(P.stride>=0){
        const sheet=IMG[P.act.def.anim+'_stride'];
        ok(sheet?.height===128,'missing footfall band '+d.id);
        phases.add(P.stride)
      }
    }
    ok(phases.size===8,'stride '+d.id+' '+[...phases]);
    keyUp('KeyD');tick(1);ok(P.stride===-1,'feet still walking '+d.id);
    keyUp(key);
    if(d.id==='archer'||d.id==='soldier'){
      Studio.start();tick(12);
      keyDown('KeyD');keyDown(d.id==='archer'?'Digit2':'Digit1');tick(25);
      ok(P.vx===0&&P.stride<0,'stationary charge '+d.id)
    }
  }
  // A high shot leaves the entire boot area visible. Check all eight steps
  // against the actual walk art, including each frame's vertical motion.
  const sample=document.createElement('canvas');
  sample.width=8;sample.height=3;
  const ctx=sample.getContext('2d'),boots=(sheet,x,y)=>{
    ctx.clearRect(0,0,8,3);
    ctx.drawImage(sheet,x,y,8,3,0,0,8,3);
    return ctx.getImageData(0,0,8,3).data.join()
  };
  for(let i=0;i<8;i++){
    const walking=boots(IMG.archer_walk,i*100+47,55+DATA.shift.archer_walk[i]);
    ok(boots(IMG.archer_up1_stride,246,i*16+11)===walking,'walking shot art '+i)
  }
  start(demos.find(d=>d.id==='archer'));
  keyDown('KeyD');tick(13);
  const walkPace=P.pace;
  keyDown('KeyJ');tick(6);
  const shooting=P.pace;
  ok(P.stride===Math.floor(shooting/2)&&Math.abs((shooting-walkPace+16)%16-2.2)<1e-6,
     'walk to shot changed cadence');
  keyUp('KeyD');keyDown('KeyA');tick(6);
  ok(P.dir===1&&Math.abs(P.pace-walkPace)<1e-6,'archer backpedal');
  keyUp('KeyA');keyUp('KeyJ');
  start(demos.find(d=>d.id==='templar'));
  keyDown('Digit1');keyDown('KeyD');tick(32);
  const facing=P.dir,pace=P.pace;
  keyUp('KeyD');keyDown('KeyA');tick(8);
  ok(P.dir===facing&&(pace-P.pace+16)%16<3&&P.pace!==pace,'shield backpedal');
  keyUp('KeyA');keyUp('Digit1');
  // Record actual draw calls rather than assuming a particular zone list order.
  const foe=drawFoe,blade=TemplarFx.verdict,log=[];
  drawFoe=f=>{log.push('enemy');foe(f)};
  TemplarFx.verdict=function(...args){log.push('blade');blade.apply(this,args)};
  try{
    for(const deep of [false,true]){
      Studio.start();tick(30);
      if(deep){
        W.load('glade');Game.enter(132);spawn('skar',148,160);
        View.open();View.k=1;P.dz=W.foes[0].dz=32
      }
      log.length=0;
      TemplarFx.judge(W.foes[0].x,P.y,84,3,32);draw();
      ok(log.includes('enemy')&&log.at(-1)==='blade','judgment order '+deep)
    }
  }finally{drawFoe=foe;TemplarFx.verdict=blade}
  return demos.length+' heroes passed: jump/drop, moving attacks, stops, backpedal and both judgment layers'
}"""

KING_PRACTICE = """() => {
  const ok=(value,msg)=>{if(!value)throw Error(msg)};
  const tick=n=>{for(let i=0;i<n;i++)step();draw()};
  const practice=id=>Studio.play(Back.demos('heroes').find(d=>d.part==='practice'&&d.id===id));
  const click=name=>{
    const button=[...$('studio').querySelectorAll('button')].find(b=>b.textContent===name);
    ok(button,'missing control '+name);button.click()
  };
  const king=deep=>{
    tick(2);
    const e=Game.boss;
    ok(W.room==='slime'&&Game.phase==='boss'&&e?.id==='sking'&&!Entry.on,'king room');
    ok(View.on===deep&&View.k===Number(deep),'wrong floor');
    ok(e.hp===(deep?Math.round(e.max/2)-1:e.max),'starting HP');
    ok($('bossname').textContent==='史莱姆王·'+(deep?'二阶段':'一阶段'),'phase label');
    return e
  };
  const finish=e=>{hurtFoe(e,1e5,{dot:true});tick(1)};
  practice('wizard');
  click('一阶段');
  const first=king(false);
  P.hp=23;tick(12);ok(P.hp===23,'inherited endless target healing');
  finish(first);
  ok(first.hp===Math.ceil(first.max/2)&&Studio.over>0&&!View.active,'skip across half HP');
  tick(100);ok(king(false)!==first,'first phase did not restart');
  click('三倍');ok(king(false).max===first.max*3,'triple life');
  click('正常');
  click('二阶段');
  king(true);
  const z=P.dz;
  keyDown('KeyW');tick(8);keyUp('KeyW');
  ok(P.dz<z&&Game.boss.st.view,'second phase movement and AI');
  practice('templar');
  king(true);
  click('打不死');
  const endless=king(true),hp=endless.hp;
  finish(endless);
  ok(Game.boss===endless&&endless.hp===hp&&!Studio.over,'endless second phase');
  click('正常');
  const second=king(true);
  finish(second);tick(410);
  const retry=king(true);
  ok(retry!==second,'second phase did not restart');
  P.inv=0;P.hp=1;hurtHero(50,1,null);tick(140);
  ok(king(true)!==retry&&!P.dead&&P.hp===ST.maxHp,'retry on death');
  click('哥布林');tick(5);
  ok(!Game.boss&&!View.active&&W.room==='rest'&&W.plats.length,'restore practice room');
  ok(W.foes.length===1&&W.foes[0].id==='goblin'&&W.foes[0].max===9999,'restore mob settings');
  Tuning.open();
  const select=id=>{
    const list=$('tuner').querySelector('select');
    list.value=id;list.dispatchEvent(new Event('change'))
  };
  select('sking1');king(false);
  select('sking2');king(true);
  click('弓箭手');king(true);
  ok(P.spirit().id==='archer'&&Game.run.tuning===Tuning.values,'tuning on king');
  select('dummy');tick(3);
  ok(!Game.boss&&!View.active&&W.foes[0].id==='dummy','restore tuning target');
  return 'Slime King passed: phases, depth, retries, hero changes, life settings and tuning'
}"""

if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--mute-audio', '--disable-webgl'])
        page = browser.new_page(viewport={'width': 1440, 'height': 880})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_default_timeout(6000)
        page.goto(GAME+'#dev/heroes/archer/practice')
        page.wait_for_function("typeof g!=='undefined' && !!g && P.spirit()?.id==='archer'")
        page.evaluate('Game.hold=true')
        print(page.evaluate(STRIDE))
        print(page.evaluate(KING_PRACTICE))
        assert not errors, errors
        browser.close()
