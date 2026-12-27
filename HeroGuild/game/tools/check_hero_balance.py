"""Measure uninterrupted single-target damage in the built game at 60 Hz."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

GAME = (Path(__file__).resolve().parents[2] / 'game.html').as_uri()

CHECK = """() => {
  Game.hold=Game.silent=true;
  const ok=(yes,msg)=>{if(!yes)throw Error(msg)};
  const press=(key,on)=>{
    if(on&&!Input.held(key))Input.press(key);
    else if(!on&&Input.held(key))Input.release(key)
  };
  const start=(hero,gear=[])=>{
    Input.clear();
    Object.assign(Studio.cfg,{team:[hero,hero==='sw'?'soldier':'sw'],stage:0,rank:0,gear,
      i:Studio.path(0).findIndex(n=>n.boss==='sking'),still:true});
    Studio.fight();
    ok(P.spirit().id===hero&&P.hp===100,'starting hero or health');
    ST.crit=0;
    const boss=Game.boss;
    // Keep real hitboxes, hit stop and cooldowns, but prevent phase changes and stagger.
    boss.x=160;boss.hp=boss.max=1000000;boss.born=2;boss.staggerNeed=1e9;
    return boss
  };
  ok(Tuning.defaults().swapTime===12,'swap default');
  for(const [gear,seconds] of [[[],12],[['walker'],11]]){
    start('sw',gear);
    ok(swapSpirit()&&P.swapCd===seconds,'swap duration '+gear);
    for(let n=0;n<60*(seconds+1)&&P.swapCd>DT+1e-8;n++)step();
    ok(P.swapCd>0&&!swapSpirit(),'early swap');
    step();
    ok(P.swapCd===0&&swapSpirit(),'swap did not unlock')
  }
  function choose(hero,boss){
    const cd=P.cds[P.cur]||[],ready=i=>!(cd[i]>0);
    switch(hero){
      case 'sw':
        if(P.home)return 2;
        if(ready(0))return 1;
        if(cutsOn(boss)>=3)return ready(2)?3:ready(1)?2:0;
        break;
      case 'soldier':return ready(2)?3:ready(1)?2:ready(0)?1:0;
      case 'templar':
        // No incoming attacks to parry. Reserve light for the next judgment.
        if(ready(2)&&P.spirit().light===3)return 3;
        if(ready(1)&&cd[2]>4)return 2;
        break;
      case 'archer':return ready(0)?1:ready(2)?3:ready(1)?2:0;
      case 'lancer':
        if(ready(2))return 3;
        if(ready(0))return 1;
        if(ready(1))return 2;
        break;
      case 'wizard':
        if(ready(0))return 1;
        if(ready(1)&&Wizard.core())return 2;
        if(ready(2)&&Wizard.core()?.t>=1.85&&Wizard.mirror())return 3;
    }
    return 0
  }
  function measure(hero,mixed){
    const boss=start(hero),seconds=60,used=new Set();
    const range=hero==='lancer'?36:['archer','wizard'].includes(hero)?78:24;
    P.x=boss.x-range;
    for(let i=0;i<60*seconds;i++){
      const dx=boss.x-P.x,dist=Math.abs(dx),move=dist>range+2||dx*P.dir<0;
      press('left',move&&dx<0);press('right',move&&dx>0);
      const close=dist<=range+8;
      const skill=mixed&&close&&!P.act&&!P.blade&&Game.stop<=0?choose(hero,boss):0;
      press('attack',!skill&&close&&!P.blade);
      for(let k=1;k<=3;k++){
        const a=P.act;
        const keep=a?.slot===k-1&&(a.def.loop||a.def.hold!==undefined&&!a.full);
        press('skill'+k,k===skill||keep)
      }
      step();
      if(P.act?.kind==='skill'&&P.act.slot!==undefined)used.add(P.act.slot)
    }
    if(mixed)ok(used.size===(hero==='templar'?2:3),hero+' rotation');
    ok(!boss.cracks&&Game.phase==='boss'&&P.hp===100,'unexpected interruption');
    return {dps:(boss.max-boss.hp)/seconds,guard:boss.guard/seconds}
  }
  Math.random=()=>.5;
  const results=[];
  for(const hero of ['sw','soldier','templar','archer','wizard','lancer']){
    const basic=measure(hero,false),mixed=measure(hero,true);
    ok(basic.dps>0&&mixed.dps>basic.dps,hero+' skill rotation');
    ok(basic.guard>0&&basic.guard<6,hero+' basic stagger rate');
    results.push({hero,basic:basic.dps,mixed:mixed.dps,guard:basic.guard})
  }
  for(const key of ['basic','mixed']){
    const values=results.map(r=>r[key]);
    ok(Math.max(...values)<=Math.min(...values)*1.1,key+' damage spread '+values)
  }
  return results
}"""

if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL'),
                                     args=['--mute-audio', '--disable-webgl'])
        page = browser.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(GAME + '#dev')
        page.wait_for_function("typeof g!=='undefined' && !!g && Back.on")
        for row in page.evaluate(CHECK):
            print('{hero:8} basic {basic:.2f} DPS, mixed {mixed:.2f} DPS, '
                  'basic stagger/sec {guard:.2f}'.format(**row))
        assert not errors, errors
        browser.close()
