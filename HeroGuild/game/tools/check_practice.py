"""Check all four heroes’ moving attacks, poses and skill layers after a build."""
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
  return 'Four heroes passed: jump/drop, moving attacks, stops, backpedal and both judgment layers'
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
        assert not errors, errors
        browser.close()
