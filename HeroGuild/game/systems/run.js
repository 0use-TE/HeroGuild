// One expedition: rooms, waves, doors, rewards, shop, dying, winning. Everything it hands out comes from data/.
const Gate={W:116,H:84,FIRE:{stone:['#58b8f8','#b4ecff'],gear:['#c868f0','#f0b4ff'],gold:['#fc9428','#fcd85c']},
  /** up out of the ground, the leaves fold back, both fires catch, and then they burn */
  /** `now` and `dust` are the world's, unless the backstage shows a gate outside any room */
  draw(k,x,y,t,now=W.t,dust=puff){(Gate.FIRE[k]?Gate.pays:Gate.old)(k,x,y,t,now,dust)},
  pays(k,x,y,t,now,dust){const w=Gate.W,up=clamp(t/.55,0,1),lost=Math.round((1-up)**2*82),f=t<.8?0:t<1?1+Math.min(1,(t-.8)*10|0):3+(now*10|0)%8,h=Gate.H-lost;
    if(up<1&&(t*60|0)%2===0)for(const s of[-1,1])dust(x+s*rnd(10,52),y,2);
    if(h>0)g.drawImage(IMG['gate_'+k],f*w,0,w,h,x-58+(up<1?(t*20|0)%2:0),y-80+lost,w,h);
    if(t>1){for(const s of[-1,1])for(let i=0;i<4;i++){const u=(now*.6+i/4+(s+1)*.13)%1;g.globalAlpha=1-u*.8;g.fillStyle=Gate.FIRE[k][u>.5?0:1];g.fillRect(Math.round(x+s*31+Math.sin(i*2.4+u*6)*4),Math.round(y-40-u*30),1,1)}g.globalAlpha=1}},
  old(k,x,y,t,now,dust){const f=t<.75?0:t<.95?1:2,h=Math.round(70*(1-(1-clamp(t/.55,0,1))**2));if(t<.55&&(t*60|0)%3===0)for(const s of[-1,1])dust(x+s*rnd(8,28),y,2);
    g.drawImage(IMG[`gate_${k}_${f}`],0,0,72,h,x-36,y+2-h,72,h);
    if(f===2){g.fillStyle=k==='boss'?'#fc9450':'#fce08c';for(let i=0;i<7;i++){const u=(now*.35+i/7)%1;g.globalAlpha=(1-u)*.9;g.fillRect(Math.round(x+Math.sin(i*2.4+now)*(5+u*8)),Math.round(y-7-u*36),1,1)}g.globalAlpha=1}}};
const STAGE=()=>DATA.stages.stages[Game.run&&Game.run.stage||0];
/** how far the road is open: a chapter is reached once the one before it has been won, and once it belongs to the story ("open" in stages.json) */
const REACHED=()=>{const S=DATA.stages.stages;let n=0;while(n<Math.min(S.length,DATA.stages.open)-1&&Save.data.slain.includes(S[n].path.at(-1).boss))n++;return n};
/** where the next outing goes: as far as he has come, unless he asked at the desk for an earlier place */
const BOUND=()=>Studio.on?Studio.stage:Math.min(REACHED(),Save.data.goal??9);
/** trinkets that can turn up: the ones that were always there and the ones the smith has mended */
const RELICS=()=>DATA.items.items.filter(i=>!i.cost||Studio.on||Save.data.relics.includes(i.id));
const Game={run:null,mode:'title',phase:'idle',stop:0,stat:{},god:false,silent:false,wave:0,waves:[],t:0,
  playing(){return(this.mode==='camp'||this.mode==='run')&&!UI.modal&&!P.dead},
  // ---- camp in front of the guild
  camp(){this.mode='camp';this.phase='idle';View.reset();this.fresh();const o=Save.data.run;if(o&&o.run.idx<0){for(const k of['meal','card'])if(o.run[k])this.run[k]=o.run[k];refresh();P.hp=ST.maxHp}Town.hall();UI.banner('冒险家协会',`冒险者等级 ${DATA.stages.ranks[Save.data.rank]}`)},
  /** straight back to the first room, with the starting hero and the same tool */
  again(){const s=this.run.stage;this.mode='camp';this.phase='idle';this.fresh();this.run.stage=s;this.next('gear');Town.arrive()},
  /** a new outing: empty pockets, full life, the starting hero */
  fresh(){this.run={stage:BOUND(),idx:-1,gold:0,shards:0,recruitRoomCleared:false,toolHp:0,toolGrade:-1,offeredTools:[],merit:0,kills:0,time:0,gear:[],tool:{id:Tools.own().some(t=>t.id===Save.data.tool)?Save.data.tool:'bomb',cd:0}};this.stat={dmg:0,hurt:0,swaps:0,breaks:0};P.spirits=Save.data.team.map(id=>({id}));P.cur=0;ST=null;refresh();P.hp=ST.maxHp;P.cds=[];P.buffs=[];P.swapCd=0;P.shield=0;P.charges=2;P.recharge=0},
  enter(x=24){Object.assign(P,{veil:0,blink:null,home:null,blade:null,chain:null,x,y:W.groundAt(x),vx:0,vy:0,dir:1,on:'ground',act:null,push:null,dash:null,stun:0,inv:.6,dead:false,drop:0});cam.x=clamp(P.x-VW/2,0,Math.max(0,W.w-VW));cam.look=18;cam.floor=P.y;cam.y=clamp(P.y-112,0,W.h-VH);cam.shake=0;Input.clear()},
  // ---- an outing outlives the page: it is written down at every door, and struck out when it ends (bank). What comes back is the moment he walked in
  keep(){if(this.silent||Studio.on)return;Save.data.run=JSON.parse(JSON.stringify({len:STAGE().path.length,run:this.run,stat:this.stat,hp:P.hp,spirits:P.spirits,cur:P.cur,cds:P.cds,swapCd:P.swapCd}));Save.write()},
  /** the outing waiting to be taken up again, if there is one that still fits the game as it is now */
  kept(){const o=Save.data.run;if(!o||!o.run||!(o.run.idx>=0))return null;const S=DATA.stages.stages[o.run.stage||0];if(S&&(o.run.stage||0)<DATA.stages.open&&o.len===S.path.length&&o.hp>0&&o.spirits.length&&o.spirits.every(s=>DATA.spirits.spirits[s.id]))return o;Save.data.merit+=o.run.merit||0;Save.data.run=null;Save.write();return null},
  where(o){const N=DATA.stages.stages[o.run.stage||0].path[o.run.idx];return N.type==='boss'?FOE(N.boss).name:N.name},
  resume(){const o=this.kept();if(!o)return this.camp();const c=JSON.parse(JSON.stringify(o)),has=(L,id)=>L.some(x=>x.id===id);this.fresh();this.run.stage=0;Object.assign(this.run,c.run);this.stat={...this.stat,...c.stat};this.run.gear=this.run.gear.filter(id=>has(DATA.items.items,id));if(!this.run.tool||!has(DATA.tools.tools,this.run.tool.id))this.run.tool={id:'bomb',cd:0};
    P.spirits=c.spirits;P.cur=Math.min(c.cur||0,P.spirits.length-1);P.cds=(c.cds||[]).map(x=>x||[0,0,0]);P.swapCd=c.swapCd||0;refresh();P.hp=Math.min(c.hp,ST.maxHp);this.mode='run';this.begin(STAGE().path[this.run.idx])},
  // ---- moving on
  /** straight from one chapter into the next, with everything he carries and his breath back */
  onward(){const R=this.run;Object.assign(R,{banked:false,stage:R.stage+1,idx:-1,merit:0,time:0,kills:0,lastRoom:null});this.stat={dmg:0,hurt:0,swaps:0,breaks:0};P.hp=ST.maxHp;P.dead=false;this.phase='idle';this.boss=null;this.next('gear')},
  next(reward){if(Studio.leave())return;if(this.mode==='camp'){this.mode='run';P.hp=ST.maxHp;this.stat.dmg=0;P.charges=2;Save.data.runs++;Save.write()}const R=this.run;R.idx++;R.reward=reward;this.begin(STAGE().path[R.idx])},
  /** walk into a room of the path. o: room, waves, mirror to have them chosen instead of drawn */
  begin(N,o={}){const R=this.run;this.node=N;this.balance=Balance.room(STAGE(),R.idx);let r=o.room||pick(N.rooms);if(!o.room&&N.rooms.length>1)while(r===R.lastRoom)r=pick(N.rooms);R.lastRoom=r;const deep=!!DATA.rooms[r].deep;W.load(r,!deep&&(o.mirror??(N.type==='fight'&&Math.random()<.5)));this.boss=null;View.reset(N.boss==='sking');this.enter();if(deep){View.open();View.k=1;P.dz=34;if(N.type==='fight'&&!Save.data.told.includes('deep'))setTimeout(()=>{if(View.on&&Game.node===N&&Game.tells('deep'))UI.toast(Touch.on?'这里地面很宽，摇杆上下可以前后走':`这里地面很宽：${Bind.of('up')} / ${Bind.of('down')} 可以前后走`)},2800)}UI.fade();this.keep();
    if(N.type==='fight'){this.waves=(o.waves||pick(N.waves)).map(w=>[...w]);this.wave=0;this.phase='fight';this.pause=.7;Sound.play('field');if(!Studio.on||Studio.real)UI.banner(N.name||STAGE().name,N.sub||'')}
    else if(N.type==='boss'){this.phase='boss';const e=spawn(N.boss,W.w*.68,W.groundAt(W.w*.68));e.dir=-1;this.boss=e;if(N.boss==='gking'&&(!Studio.on||Studio.real))e.court=true;const talk=()=>N.before&&this.tells('before '+N.boss)&&(UI.tale(N.before,()=>{},'开战'),true);if(!Entry.go(e,N.title,talk)){Sound.play('boss');if(!talk())UI.banner(e.d.name,N.title,true)}}
    else{this.phase='idle';this.shop();this.gates(9);Sound.play('calm');UI.banner(N.name,N.sub)}},
  /** a scene is told once; the studio and the automatic player never stop for one */
  tells(k){if(Studio.on||this.silent||Save.data.told.includes(k))return false;Save.data.told.push(k);Save.write();return true},
  step(dt){const R=this.run;this.t+=dt;if(this.mode==='run'&&!P.dead&&this.phase!=='won')R.time+=dt;if(this.phase==='fight'&&!P.dead){if(this.pause>0){if((this.pause-=dt)<=0)this.spawnWave()}else if(!W.foes.some(e=>e.hp>0)){if(this.wave<this.waves.length)this.pause=.6;else this.cleared()}}},
  /** nobody turns up behind his back: the first group waits along the way, the next one between him and the door. Only when he is already standing at the door do they come from the open side */
  spawnWave(){const L=this.waves[this.wave++],first=this.wave===1,near=P.x>W.w-140,[a,b]=!W.tiles?[20,W.w-20]:first?[140,W.w*.62]:near?[P.x-190,P.x-75]:[Math.max(P.x+75,W.w*.55),W.w-18];
    // every floor has its people: those who shoot stand high, the heavy ones stay below, and at least one of each group is on the ground
    const S=W.plats.filter(p=>p.x+p.w/2>a-20&&p.x+p.w/2<b+24&&(Math.abs(p.x+p.w/2-P.x)>70||P.y-p.y>70)).map(p=>({p,room:p.w>100?2:1})),G=W.h>220?.6:.25;let low=0;
    for(const[i,id]of L.entries()){let x,y,n=0;do{x=clamp(a+(i+rnd(.15,.85))*(b-a)/L.length,18,W.w-18);if(!W.tiles)x=rnd(a,b);n++}while(Math.abs(x-P.x)<70&&n<30);y=W.groundAt(x);const D=FOE(id),up=['slinger','archer'].includes(D.brain),free=S.filter(s=>s.room>0&&(up||!D.armor&&D.brain!=='shield'||y-s.p.y<60));
      if(id==='bat')y-=rnd(50,110);else if(id==='wisp')y-=rnd(30,60);else if(free.length&&(up?Math.random()<.95:(low||L.slice(i+1).some(k=>k!=='bat'&&k!=='wisp'))&&Math.random()<G)){free.sort((q,r)=>q.p.y-r.p.y);const s=up?free[Math.random()*Math.min(2,free.length)|0]:pick(free);s.room--;x=clamp(s.p.x+s.p.w*(s.p.w>100?rnd(.15,.85):.5)+rnd(-10,10),s.p.x+8,s.p.x+s.p.w-8);y=s.p.y}else low++;spawn(id,x,y)}},
  killed(e){const R=this.run;if(!R||e.cryptRevenant)return;Relic.kill(e);R.kills++;if(e.d.spore)Forest.spore(e);if(!e.d.boss)Heart.from(e);const n=Math.round(e.d.gold*rnd(.8,1.2)*(1+ST.gold));R.gold+=n;number(e.x,e.y-26,'+'+n,'#ffd860');R.merit+=e.d.boss?0:1;
    if(e.d.boss){if(!Save.data.slain.includes(e.id)){Save.data.slain.push(e.id);Save.write()}for(const f of W.foes)if(f!==e&&f.hp>0){f.hp=0;f.dead=0}// The king has a dedicated defeat shot. Do not also play the generic boss explosion.
      if(e.id==='gking'&&!P.dead&&Passage.eligible&&R.idx===STAGE().path.length-1){
        R.merit+=40;this.phase='wait';W.shots=[];this.stop=.08;
        W.zones.push({t:0,life:.2,step:z=>{if(!z.sent&&!P.dead){z.sent=true;Game.won()}}});
        return
      }
      const falls=!P.dead&&Fall.lord(e),T=falls?Fall.LORD:1.5;this.stop=falls?.3:.25;shake(falls?4:8);Sound.fx('big');if(!falls)spark(e.x,e.y-24,60,['#fff2b8','#ffc850','#ffffff'],200,.8,120,2);const last=R.idx===STAGE().path.length-1;R.merit+=last?40:15;if(P.dead)return;
      // the chapter ends right after its last boss, so that heart cannot wait to be fetched
      this.phase='wait';W.zones.push({t:0,life:T+.1,step:z=>{if(last&&!z.h&&z.t>T-1.5){z.h=1;Heart.drop(e.x,e.y-26,Heart.LAST+ST.clear,e.dz,0,999)}if(z.t>T&&!z.d&&!P.dead){z.d=1;const N=this.node,go=()=>last?this.won():this.cleared();if(N.after&&this.tells('after '+N.boss))UI.tale(N.after,go,'继续');else go()}}})}},
  cleared(){if(Studio.end(true))return;if(View.on){View.close();W.shots=[];this.phase='fold';W.zones.push({t:0,life:.8,step:z=>{if(z.t>.74&&!z.d&&!P.dead){z.d=1;View.reset();this.cleared()}}});return}this.phase='clear';Sound.fx('win');this.gates();const R=this.run,x=this.spot();this.pay(x);const boss=this.node.type==='boss',X=boss?W.w*.4:clamp(P.x+P.dir*34,20,W.w-20);const n=(boss?Heart.MID:Balance.current()?.clearHeal||0)+ST.clear;if(n)Heart.drop(X,W.groundAt(X)-24,n,View.active?36:undefined,0)},
  // ---- what comes next. The gates come up out of the ground at the far end once everybody is beaten: two before a fight, one before a lord or the market. Nothing is written on them: the fires and the heap at the foot say what they pay
  gates(t=0){const N=STAGE().path[this.run.idx+1];if(!N)return;if(N.type==='fight'){const a=this.offer();a.forEach((k,i)=>this.gate(W.w-158+i*104,k,()=>this.next(k),t))}
    else this.gate(W.w-36,N.type==='boss'?'boss':'shop',()=>this.next(null),t);if(!t)Sound.fx('door')},
  // Keep the 40% gear chance. Show the blue gate after the farm, then vary the pair.
  offer(){
    const gear=Math.random()<.4;
    const blue=recruits().length&&(this.run.idx===0||!gear);
    const pair=[gear?'gear':'gold',blue?'stone':'gold'];
    return Math.random()<.5?pair:pair.reverse()
  },
  /** what was won always lies right before the gates */
  spot(){const D=W.things.filter(t=>t.door).sort((a,b)=>a.x-b.x)[0];return D?D.x-(Gate.FIRE[D.reward]?88:68):W.w-68},
  /** the three that pay have fires and a heap of what they pay at their feet; the lord's and the merchant's keep the old arch */
  gate(x,k,go,t){const y=W.groundAt(x);W.things.unshift({x,y,r:0,door:true,top:76,reward:k,from:W.t-t,draw(){const u=W.t-this.from;if(u>1)this.r=14;Gate.draw(k,x,y,u)},label:()=>[],use(){Chest.collect();go()}})},
  // ---- rewards
  pay(x){
    const R=this.run,gold=x=>Chest.put(x,(c,y)=>Chest.spill(c,y,Math.round(rnd(55,75)*(1+ST.gold))));
    if(this.node.type==='boss'){
      this.gearSet(x,3,0,true);Tools.put(Tools.any(true),x-98);
      if(R.recruitRoomCleared&&!this.stone(x-64))gold(x-64);
      return
    }
    if(R.reward==='stone'&&this.node.type==='fight'&&R.idx>0){
      R.recruitRoomCleared=true;
      if(!this.stone(x))gold(x);
      return
    }
    if(R.reward==='gear')this.gearSet(x,3,0);else gold(x);
  },
  take(t){W.things=W.things.filter(x=>x!==t)},
  stone(x,price=0){
    // Shops never sell a duplicate. Free drops can always be dismantled.
    const pool=recruits().filter(id=>!price||!P.spirits.some(s=>s.id===id));
    if(!pool.length)return false;
    let r=Math.random()*pool.reduce((sum,id)=>sum+Q(id).odds,0);
    this.put({id:pool.find(id=>(r-=Q(id).odds)<0)||pool[0]},x,price);
    return true
  },
  statue(id,x,y){
    // A fixed plinth and a stone effigy. Only the inlay and motes move.
    const k=id+'_idle',t=W.t,ink='#171423',glow=Math.sin(4*t)>0?'#a8faff':'#57cafa';
    g.save();g.translate(Math.round(x),Math.round(y));
    const block=(u,v,w,h,c)=>{g.fillStyle=c;g.fillRect(u,v,w,h)};
    block(-15,-1,30,2,'#352334');
    for(let i=0;i<6;i++){
      const p=(t*.44+i/6)%1;
      g.globalAlpha=1-p;
      block(Math.round((i%2?1:-1)*(9+3*Math.sin(i+t))),-8-Math.floor(p*26),1,1,glow)
    }
    g.globalAlpha=1;
    block(-13,-4,26,5,ink);block(-12,-3,24,2,'#605573');
    block(-10,-10,20,8,ink);block(-9,-9,18,6,'#45415e');
    block(-8,-7,2,4,'#888599');block(6,-7,2,4,'#696884');
    block(-12,-11,24,4,ink);block(-11,-10,22,2,'#8a8598');
    block(-10,-10,20,1,'#d3c4bc');block(-6,-6,12,1,'#b57d40');
    for(let i=-3;i<=3;i++){
      const w=3-Math.abs(i);block(-w,-5+i,2*w+1,1,ink);
      if(w)block(1-w,-5+i,2*w-1,1,w===3?'#edffff':glow)
    }
    sprite(k,0,0,-10-lift(k),{flip:true,over:.42,overColor:'#8999ae'});
    g.restore()
  },
  put(s,x,price=0){
    const y=W.groundAt(x),R=this.run,q=Q(s.id),c=q.color;
    const t={x,y,r:16,spirit:s,
      get duplicate(){return P.spirits.some(k=>k.id===s.id)},
      draw(){Game.statue(s.id,x,y)},
      label(){return UI.spiritCard(s,price,this.duplicate)},
      use(){
        if(!W.things.includes(this))return;
        if(this.duplicate)return this.alt?.();
        if(price){if(R.gold<price)return UI.no('金币不够');R.gold-=price}
        Game.take(this);endAct();
        if(!Save.data.seen.includes(s.id)){Save.data.seen.push(s.id);Save.write()}
        const slot=P.spirits.length<2?P.spirits.length:P.cur,old=P.spirits[slot];
        P.spirits[slot]=s;P.cds[slot]=[0,0,0];P.step=0;
        if(old)Game.put(old,x);
        Sound.fx('swap');spark(x,y-12,22,[c,'#ffffff'],110,.5);
        UI.toast('获得英灵：'+SP(s.id).name)
      },
      alt:price?null:function(){
        if(!W.things.includes(this))return;
        Game.take(this);R.shards+=q.shards;Sound.fx('glass');
        spark(x,y-14,24,['#ffffff','#9cd4ff'],130,.5,200);
        UI.toast('英灵碎片 +'+q.shards)
      }};
    W.things.push(t)
  },
  gearSet(x,n,price,boss){const R=this.run,pool=Relic.draw(n,boss),when=Relic.order(pool),group=[];pool.forEach((it,i)=>{const X=Math.round(x+(i-(pool.length-1)/2)*28),y=W.groundAt(X),cost=price?Math.round(price*DATA.stages.gear.price[it.q]*rnd(.93,1.08)/5)*5:0,S=Relic.stand(it,X,y,i,price?undefined:when[i]);const t={x:X,y,r:12,draw(){S.draw();this.r=S.seen()?12:0},label:()=>UI.gearCard(it,cost),
      use(){if(R.gold<cost)return UI.no('金币不够');const got=()=>{R.gold-=cost;R.gear.push(it.id);refresh();if(!Save.data.found.includes(it.id)){Save.data.found.push(it.id);Save.write()}Sound.fx('pick');spark(X,y-14,16,Relic.q(it).color,90);UI.toast('获得饰品：'+it.name);if(cost)Game.take(t);else group.forEach(k=>Game.take(k))};if(R.gear.length>=DATA.items.slots)UI.replaceGear(it,got);else got()}};if(!cost)t.free=it.id;group.push(t);W.things.push(t)})},
  shop(){const y=150,R=this.run,gift=this.node.gift&&!R.gear.length,at=gift?52:78;W.things.push({x:at,y,r:0,draw(){sprite('npc_merchant',(W.t*6|0)%6,at,y)}});
    // whoever begins a later chapter straight from the hall has nothing on him yet: here he may choose, three times
    if(gift){for(const x of[112,196,280])this.gearSet(x,3,0);return}
    const C=DATA.stages.prices,second=STAGE().path.findIndex(n=>n.type==='shop')<R.idx?1:0,k=C.rise**R.stage;this.gearSet(135,3,C.gear[second]*k);
    // no hearts here, neither given nor sold
    Tools.put(Tools.any(),222,Math.round(C.tool[second]*k));if(R.recruitRoomCleared)this.stone(255,Math.round(C.stone*k))},
  bank(){if(this.run.banked)return;this.run.banked=true;Save.data.run=null;Save.data.merit+=this.run.merit;Save.data.best=Math.max(Save.data.best,this.run.idx+1);Save.write()},
  died(){this.stop=.12;spark(P.x,P.y-9,16,['#ffffff','#ff9080','#e04048'],130,.4,160);if(Studio.end(false))return;this.phase='dead';this.bank();W.zones.push({t:0,life:1.7,step:z=>{if(z.t>1.6&&!z.d){z.d=1;UI.summary(false)}}});Sound.play(null)},
  won(){if(Studio.on&&Passage.eligible){
    Studio.scene={k:'level',passage:true};Studio.plan=null;Studio.over=0;
    $('studio').hidden=$('rail').hidden=true;UI.fit();
    return Passage.start(()=>Back.open('films'))
  }if(Studio.end(true))return;const R0=this.run;this.phase='won';this.run.merit+=20;const up=Save.data.rank<STAGE().rank;if(up)Save.data.rank=STAGE().rank;if(R0.stage<DATA.stages.stages.length-1)delete Save.data.goal;Save.data.wins++;this.bank();const tell=()=>{Sound.play('calm');Sound.fx('win');UI.summary(true,up)};if(this.silent)tell();else if(STAGE().id==='plains')Passage.start(tell);else Finale.play(tell,STAGE().id)}};
