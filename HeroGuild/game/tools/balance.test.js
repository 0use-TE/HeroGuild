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
for(const stage of DATA.stages.stages){
  const cfg=DATA.balance.chapters[stage.id];
  assert(cfg,stage.id);
  const fights=stage.path.filter(n=>n.type==='fight');
  const noShop={...stage,path:stage.path.filter(n=>n.type!=='shop')};
  for(const [i,node] of stage.path.entries()){
    const room=B.room(stage,i);
    if(node.type==='shop'){
      assert.equal(room.clearHeal,0);
      continue;
    }
    assert.deepEqual(room,B.room(noShop,noShop.path.indexOf(node)));
    if(node.boss){
      const d=DATA.enemies[node.boss];
      assert(d.boss&&valid(room.boss.hp)&&valid(room.boss.damage),node.boss);
      assert.equal(room.clearHeal,0);
      assert.equal(B.hp(d,room),Math.round(d.hp*cfg.boss[node.boss].hp));
      continue;
    }
    for(const key of ['hp','damage']){
      assert(valid(room.mob[key]));
      if(node===fights[0])assert.equal(room.mob[key],cfg.mob[key][0]);
      if(node===fights.at(-1)&&fights.length>1)assert(Math.abs(room.mob[key]-cfg.mob[key][1])<1e-9);
    }
    for(const id of node.waves.flat(2)){
      const d=DATA.enemies[id];
      assert(valid(B.hp(d,room))&&valid(B.incoming(d.dmg,room,{d},0)),id);
    }
  }
}
const plains=DATA.stages.stages[0],E=DATA.enemies;
const roomFor=id=>B.room(plains,plains.path.findIndex(n=>n.boss===id));
for(const id of ['sking','gking']){
  const d=E[id],room=roomFor(id);
  const hits=[d.dmg,...Object.values(d.skillDmg)].map(n=>B.incoming(n,room,{d},0));
  assert.equal(Math.max(...hits),15);
}
const last=roomFor('gking');
assert.equal(B.incoming(10,last,null,0),15);
assert.equal(B.incoming(10,last,null,-.1),16);
assert.equal(B.incoming(10,last,{d:E.heavy},0),9);
assert.equal(B.incoming(8,last,{d:E.slinger},0),7);
assert.equal(B.incoming(10,null,{d:E.heavy},0),10);
assert.equal(B.incoming(10,null,{d:E.heavy},.2,.8),6);
assert.equal(B.heartOdds(E.slime,0),.02);
assert.equal(B.heartOdds(E.sksh,1),.10);
assert.equal(B.heartOdds(E.heavy,0),.05);
console.log('Chapter curves, shops, bosses, summons, defence and healing OK');
