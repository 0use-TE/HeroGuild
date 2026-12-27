// Run from any directory with node HeroGuild/game/tools/balance.test.js
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const DATA={
  balance:require('../data/balance.json'),
  stages:require('../data/stages.json'),
  enemies:require('../data/enemies.json')
};
const B=vm.runInNewContext(fs.readFileSync(__dirname+'/../systems/balance.js','utf8')+'\nBalance',{DATA});
const valid=n=>Number.isFinite(n)&&n>0;
// Design baselines are deliberately independent of data/balance.json.
assert.deepEqual(B.hero,{health:100,hpPerRank:10,defenceLimit:.6,hitInv:.9});
assert.deepEqual(B.hearts,{normal:.05,armored:.08,perFang:.05,small:6,halfBoss:6,halfBossById:{anubisSun:15},midBoss:25,endBoss:55});
assert.deepEqual(DATA.balance.mob,{
  hp:[1,1.065,1.13,1.325,1.39,1.455],
  damage:[1,1.055,1.11,1.275,1.33,1.385],
  armoredScale:.85,maxHit:12
});
assert.deepEqual(DATA.balance.boss,{mid:{hp:1.195,damage:.99025},final:{hp:1.585,damage:1.27075}});
const plains=DATA.stages.stages[0],E=DATA.enemies;
const baseDamage={bat:5,slime:6,skel:7,skar:8,slinger:8,goblin:9,sksh:10,heavy:10};
for(const [id,dmg] of Object.entries(baseDamage))assert.equal(E[id].dmg,dmg,id);
const {qualities,spirits}=require('../data/spirits.json');
for(const q of qualities)assert.equal(q.attack,1,`${q.name} quality cannot boost attacks`);
// Flash consumes marks on the outward pass. No new marks before returning.
const flash=spirits.sw.skills[1];
const pass=(fx,n)=>fx.dmg+(fx.cuts+2*n)*fx.each+fx.last+n*fx.per;
assert.equal(flash.cd,9);
assert.equal(pass(flash.again.fx[0],0),11);
assert.deepEqual([0,1,2,3].map(n=>pass(flash.fx[0],n)+11),[30,36,42,48]);
// A cooldown reset between two frames of Whirl must not stop the game loop.
{
  const {P,tickSkillCooldowns,stepAct}=vm.runInNewContext(
    fs.readFileSync(__dirname+'/../systems/player.js','utf8')+'\n({P,tickSkillCooldowns,stepAct})',
    {Balance:B,Q:()=>({attack:1})});
  const def=spirits.soldier.skills[1];
  assert.equal(def.frames.length,def.ms.length);
  const finish=def.fx.filter(e=>['windSweep','driveSweep','sweep'].includes(e.type));
  assert.deepEqual(finish.map(e=>e.type),['windSweep','driveSweep','sweep']);
  const [coil,drive,cut]=finish;
  assert.equal(drive.at,coil.at+1);
  assert.equal(cut.at,drive.at+1);
  assert.equal(cut.at,def.frames.length-1);
  assert.equal(def.ms[coil.at]+def.ms[drive.at],350);
  assert.equal(cut.forward,true);
  assert.deepEqual([cut.box[0],cut.box[2],cut.dmg,cut.top,cut.brk,cut.hard,def.cd],[0,58,16,30,10,22,8]);
  P.spirits=[{id:'soldier'}];
  P.act={def,kind:'skill',slot:1,i:0,t:0,fresh:false};
  P.cds=[[2,def.cd,0],[0,4,0]];
  tickSkillCooldowns(.25);
  assert.deepEqual(P.cds,[[1.75,def.cd,0],[0,3.75,0]]);
  P.cds=[];
  stepAct(1/60);
  P.cds=[[0,0,0]];
  stepAct(1/60);
  assert.equal(P.cds[0][1],0);
  P.act.i=def.loop;
  P.cds[0][1]=def.cd;
  tickSkillCooldowns(.25);
  assert.equal(P.cds[0][1],def.cd-.25);
}
const attacks=d=>[d.dmg,...Object.values(d.skillDmg||{}),...Object.values(d.court||{}),...(d.volley?[d.volley.dmg]:[])];
for(const [id,d] of Object.entries(E)){
  if(id.startsWith('_')||d.dummy)continue;
  assert(valid(d.hp)&&attacks(d).every(valid),id);
  if(!d.boss)assert(Math.max(...attacks(d))<=10,id+' exceeds 10 base damage');
}
for(const stage of DATA.stages.stages){
  const fights=stage.path.filter(n=>n.type==='fight');
  const bosses=stage.path.filter(n=>n.type==='boss');
  const noShop={...stage,path:stage.path.filter(n=>n.type!=='shop')};
  for(const [i,node] of stage.path.entries()){
    const room=B.room(stage,i);
    assert.equal(room.clearHeal,0);
    if(node.type==='shop')continue;
    assert.deepEqual(room,B.room(noShop,noShop.path.indexOf(node)));
    if(node.type==='boss'){
      const d=E[node.boss];
      assert(d.boss,node.boss);
      assert.deepEqual(room.boss,DATA.balance.boss[node===bosses.at(-1)?'final':'mid']);
      assert.deepEqual(room.mob,room.boss);
      assert.equal(B.hp(d,room),Math.round(d.hp*room.boss.hp));
      for(const dmg of attacks(d)){
        assert(B.incoming(dmg,room,{d},0)<=15,node.boss+' exceeds 15 unmodified damage');
      }
      continue;
    }
    for(const key of ['hp','damage']){
      const curve=DATA.balance.mob[key];
      assert(valid(room.mob[key]));
      if(fights.length===curve.length)assert.equal(room.mob[key],curve[fights.indexOf(node)]);
      if(node===fights[0])assert.equal(room.mob[key],curve[0]);
      if(node===fights.at(-1)&&fights.length>1)assert.equal(room.mob[key],curve.at(-1));
    }
    for(const id of node.waves.flat(2)){
      const d=E[id];
      assert(valid(B.hp(d,room))&&valid(B.incoming(d.dmg,room,{d},0)),id);
      for(const dmg of attacks(d)){
        assert(B.incoming(dmg,room,{d},-.1)<=12,id+' exceeds 12 with vulnerability');
      }
    }
  }
}
// An unseen chapter needs no entry in the balance table.
const stageWith=n=>({path:Array.from({length:n},()=>({type:'fight'}))});
assert.equal(B.room(stageWith(1),0).mob.hp,1);
assert.equal(B.room(stageWith(3),1).mob.damage,(1.11+1.275)/2);
assert.equal(B.room(stageWith(8),7).mob.hp,1.455);
// Only shielded and armored units retain the reduction in regular fights.
for(const [i,node] of plains.path.entries()){
  const room=B.room(plains,i);
  assert.equal(room.clearHeal,0);
  if(node.type==='shop')continue;
  const ids=node.boss?(node.boss==='sking'?['slime']:['goblin','slinger','heavy']):node.waves.flat(2);
  for(const id of new Set(ids)){
    const d=E[id];
    assert.equal(B.hp(d,room),Math.round(d.hp*(1+i*.065)));
    const reduced=node.boss||id==='heavy'||id==='sksh';
    const scale=(1+i*.055)*(reduced ? .85 : 1);
    for(const dmg of attacks(d))assert.equal(B.incoming(dmg,room,{d},0),Math.min(12,Math.round(dmg*scale)),id);
  }
}
const roomFor=id=>B.room(plains,plains.path.findIndex(n=>n.boss===id));
for(const id of ['sking','gking']){
  const d=E[id],room=roomFor(id);
  const hits=attacks(d).map(n=>B.incoming(n,room,{d},0));
  const old=id==='sking'?1.165:1.495;
  assert.deepEqual(hits,attacks(d).map(n=>Math.round(n*old*.85)));
  assert.equal(Math.max(...hits),13);
}
const last=roomFor('gking');
assert.equal(B.incoming(10,last,null,0),13);
assert.equal(B.incoming(10,last,null,-.1),14);
assert.equal(B.hp(E.sking,roomFor('sking')),1494);
assert.equal(B.hp(E.gking,last),1268);
assert.equal(Math.round(B.hp(E.gking,last)*E.gking.revive),1014);
assert.equal(B.incoming(10,last,{d:E.heavy},0),12);
assert.equal(B.incoming(8,last,{d:E.slinger},0),10);
const camp=B.room(plains,plains.path.findIndex(n=>n.name==='哥布林营地'));
assert.equal(B.incoming(9,camp,{d:E.goblin},-.1),12);
assert.equal(B.incoming(9,camp,{d:E.goblin},.2),10);
assert.equal(B.incoming(10,camp,{d:E.heavy},.2),9);
assert.equal(B.incoming(10,camp,{d:E.sksh,shield:0},.2),9);
assert.equal(B.incoming(10,camp,null,-.1),12);
assert.equal(B.incoming(10,null,{d:E.heavy},0),10);
assert.equal(B.incoming(10,null,{d:E.heavy},.2,.8),6);
assert.equal(B.heartOdds(E.slime,0),.05);
assert.equal(B.heartOdds(E.slime,1),.10);
assert.equal(B.heartOdds(E.sksh,0),.08);
assert.equal(B.heartOdds(E.sksh,1),.13);
assert.equal(B.heartOdds(E.heavy,0),.08);
// Check actual drops, including the existing suppression in Anubis's first two phases.
{
  const W={room:'slime',w:320,zones:[]};
  const heart=vm.runInNewContext(fs.readFileSync(__dirname+'/../systems/tools.js','utf8')+'\nHeart',{
    Balance:B,W,Game:{run:{luck:.95}},ST:{count:()=>0},rnd:lo=>lo,clamp:x=>x
  });
  heart.from({d:E.slime,x:50,y:100});
  assert.deepEqual(W.zones.map(z=>z.heart),[6]);
  for(const [id,reward] of [['sking',6],['gking',6],['anubis',null],['anubisSun',15]]){
    W.zones.length=0;
    const boss={id,x:100,y:100,max:100,hp:51,heart:id==='anubis'};
    heart.boss(boss);
    assert.equal(W.zones.length,0);
    boss.hp=50;
    heart.boss(boss);
    heart.boss(boss);
    assert.deepEqual(W.zones.map(z=>z.heart),reward===null?[]:[reward],id);
  }
}
console.log('Chapter curves, shops, bosses, summons, defence and healing OK');
