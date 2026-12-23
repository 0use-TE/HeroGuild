// One expedition: rooms, waves, doors, rewards, shop, dying, winning. Everything it hands out comes from data/.
const STAGE=()=>DATA.stages.stages[0];
/** trinkets that can turn up: the ones that were always there and the ones the smith has mended */
const RELICS=()=>DATA.items.items.filter(i=>!i.cost||Studio.on||Save.data.relics.includes(i.id));
const Game={run:null,mode:'title',phase:'idle',stop:0,stat:{},god:false,silent:false,wave:0,waves:[],t:0,
  playing(){return(this.mode==='camp'||this.mode==='run')&&!UI.modal&&!P.dead},
  /** enemies grow along the path: hp, and how hard they hit. The first rooms are for warming up, the second half of the chapter asks for a real build */
  scale(){return 1+(this.run?this.run.idx:0)*.1},
  bite(){return this.mode==='run'?1+this.run.idx*.145:1},
  mercy(){return 1-Math.min(.2,(Save.data.runs-Save.data.wins)*.02)},
  // ---- camp in front of the guild
  camp(){this.mode='camp';this.phase='idle';this.fresh();const o=Save.data.run;if(o&&o.run.idx<0){for(const k of['meal','card'])if(o.run[k])this.run[k]=o.run[k];refresh();P.hp=ST.maxHp}Town.hall();UI.banner('冒险家协会',`冒险者等级 ${DATA.stages.ranks[Save.data.rank]}`)},
  /** straight back to the first room, with the same two spirits and the same tool */
  again(){this.mode='camp';this.phase='idle';this.fresh();this.next('gear');Town.arrive()},
  /** a new outing: empty pockets, full life, the two chosen spirits */
  fresh(){this.run={idx:-1,gold:0,merit:0,kills:0,time:0,gear:[],tool:{id:Tools.own().some(t=>t.id===Save.data.tool)?Save.data.tool:'bomb',cd:0}};this.stat={dmg:0,hurt:0,swaps:0,breaks:0};P.spirits=Save.data.team.map(id=>({id}));P.cur=0;ST=null;refresh();P.hp=ST.maxHp;P.cds=[];P.buffs=[];P.swapCd=0;P.shield=0;P.charges=2},
  enter(x=24){Object.assign(P,{blink:null,home:null,blade:null,chain:null,x,y:W.groundAt(x),vx:0,vy:0,dir:1,on:'ground',act:null,push:null,dash:null,stun:0,inv:.6,dead:false,drop:0});cam.x=clamp(P.x-VW/2,0,Math.max(0,W.w-VW));cam.look=18;cam.floor=P.y;cam.y=clamp(P.y-112,0,W.h-VH);cam.shake=0;Input.clear()},
  // ---- an outing outlives the page: it is written down at every door, and struck out when it ends (bank). What comes back is the moment he walked in
  keep(){if(this.silent||Studio.on)return;Save.data.run=JSON.parse(JSON.stringify({len:STAGE().path.length,run:this.run,stat:this.stat,hp:P.hp,spirits:P.spirits,cur:P.cur,cds:P.cds,swapCd:P.swapCd}));Save.write()},
  /** the outing waiting to be taken up again, if there is one that still fits the game as it is now */
  kept(){const o=Save.data.run;if(!o||!o.run||!(o.run.idx>=0))return null;if(o.len===STAGE().path.length&&o.hp>0&&o.spirits.length&&o.spirits.every(s=>DATA.spirits.spirits[s.id]))return o;Save.data.merit+=o.run.merit||0;Save.data.run=null;Save.write();return null},
  where(o){const N=STAGE().path[o.run.idx];return N.type==='boss'?FOE(N.boss).name:N.name},
  resume(){const o=this.kept();if(!o)return this.camp();const c=JSON.parse(JSON.stringify(o)),has=(L,id)=>L.some(x=>x.id===id);this.fresh();Object.assign(this.run,c.run);this.stat={...this.stat,...c.stat};this.run.gear=this.run.gear.filter(id=>has(DATA.items.items,id));if(!this.run.tool||!has(DATA.tools.tools,this.run.tool.id))this.run.tool={id:'bomb',cd:0};
    P.spirits=c.spirits;P.cur=Math.min(c.cur||0,P.spirits.length-1);P.cds=(c.cds||[]).map(x=>x||[0,0,0]);P.swapCd=c.swapCd||0;refresh();P.hp=Math.min(c.hp,ST.maxHp);this.mode='run';this.begin(STAGE().path[this.run.idx])},
  // ---- moving on
  next(reward){if(this.mode==='camp'){this.mode='run';P.hp=ST.maxHp;this.stat.dmg=0;P.charges=2;Save.data.runs++;Save.write()}const R=this.run;R.idx++;R.reward=reward;this.begin(STAGE().path[R.idx])},
  /** walk into a room of the path. o: room, waves, mirror to have them chosen instead of drawn */
  begin(N,o={}){const R=this.run;this.node=N;let r=o.room||pick(N.rooms);if(!o.room&&N.rooms.length>1)while(r===R.lastRoom)r=pick(N.rooms);R.lastRoom=r;W.load(r,o.mirror??(N.type==='fight'&&Math.random()<.5));this.boss=null;this.enter();UI.fade();this.keep();
    if(N.type==='fight'){this.waves=(o.waves||pick(N.waves)).map(w=>[...w]);this.wave=0;this.phase='fight';this.pause=.7;Sound.play('field');if(!Studio.on)UI.banner(N.name||STAGE().name,N.sub||'')}
    else if(N.type==='boss'){this.phase='boss';const e=spawn(N.boss,W.w*.68,W.groundAt(W.w*.68));e.dir=-1;this.boss=e;Sound.play('boss');const hail=()=>UI.banner(e.d.name,N.title,true);if(N.before&&this.tells('before '+N.boss))UI.tale(N.before,hail,'开战');else hail()}
    else{this.phase='idle';this.shop();this.gates(9);Sound.play('calm');UI.banner(N.name,N.sub)}},
  /** a scene is told once; the studio and the automatic player never stop for one */
  tells(k){if(Studio.on||this.silent||Save.data.told.includes(k))return false;Save.data.told.push(k);Save.write();return true},
  step(dt){const R=this.run;this.t+=dt;if(this.mode==='run'&&!P.dead&&this.phase!=='won')R.time+=dt;if(this.phase==='fight'&&!P.dead){if(this.pause>0){if((this.pause-=dt)<=0)this.spawnWave()}else if(!W.foes.some(e=>e.hp>0)){if(this.wave<this.waves.length)this.pause=.6;else this.cleared()}}},
  /** nobody turns up behind his back: the first group waits along the way, the next one between him and the door. Only when he is already standing at the door do they come from the open side */
  spawnWave(){const L=this.waves[this.wave++],first=this.wave===1,near=P.x>W.w-140,[a,b]=!W.tiles?[20,W.w-20]:first?[140,W.w*.62]:near?[P.x-190,P.x-75]:[Math.max(P.x+75,W.w*.55),W.w-18];
    // every floor has its people: those who shoot stand high, the heavy ones stay below, and at least one of each group is on the ground
    const S=W.plats.filter(p=>p.x+p.w/2>a-20&&p.x+p.w/2<b+24&&(Math.abs(p.x+p.w/2-P.x)>70||P.y-p.y>70)).map(p=>({p,room:p.w>100?2:1})),G=W.h>220?.6:.25;let low=0;
    for(const[i,id]of L.entries()){let x,y,n=0;do{x=clamp(a+(i+rnd(.15,.85))*(b-a)/L.length,18,W.w-18);if(!W.tiles)x=rnd(a,b);n++}while(Math.abs(x-P.x)<70&&n<30);y=W.groundAt(x);const D=FOE(id),up=['slinger','archer'].includes(D.brain),free=S.filter(s=>s.room>0&&(up||!D.armor&&D.brain!=='shield'||y-s.p.y<60));
      if(id==='bat')y-=rnd(50,110);else if(free.length&&(up?Math.random()<.95:(low||L.slice(i+1).some(k=>k!=='bat'))&&Math.random()<G)){free.sort((q,r)=>q.p.y-r.p.y);const s=up?free[Math.random()*Math.min(2,free.length)|0]:pick(free);s.room--;x=clamp(s.p.x+s.p.w*(s.p.w>100?rnd(.15,.85):.5)+rnd(-10,10),s.p.x+8,s.p.x+s.p.w-8);y=s.p.y}else low++;spawn(id,x,y)}},
  killed(e){const R=this.run;if(!R)return;R.kills++;if(!e.d.boss)Heart.from(e);const n=Math.round(e.d.gold*rnd(.8,1.2)*(1+ST.gold));R.gold+=n;number(e.x,e.y-26,'+'+n,'#ffd860');R.merit+=e.d.boss?0:1;
    if(e.d.boss){if(!Save.data.slain.includes(e.id)){Save.data.slain.push(e.id);Save.write()}for(const f of W.foes)if(f!==e&&f.hp>0){f.hp=0;f.dead=0}this.stop=.25;shake(8);Sound.fx('big');spark(e.x,e.y-24,60,['#fff2b8','#ffc850','#ffffff'],200,.8,120,2);const last=R.idx===STAGE().path.length-1;R.merit+=last?40:15;if(P.dead)return;this.phase='wait';W.zones.push({t:0,life:1.6,step:z=>{if(z.t>1.5&&!z.d&&!P.dead){z.d=1;const N=this.node,go=()=>last?this.won():this.cleared();if(N.after&&this.tells('after '+N.boss))UI.tale(N.after,go,'继续');else go()}}})}},
  cleared(){if(Studio.end(true))return;this.phase='clear';Sound.fx('win');this.gates();const R=this.run,x=this.spot();if(this.node.type==='boss'){this.drop('gear',x);this.stone(x-64)}else this.drop(R.reward,x);const boss=this.node.type==='boss',n=boss?3:1,X=boss?W.w*.5:clamp(P.x+P.dir*34,20,W.w-20);for(let i=0;i<n;i++)Heart.drop(X+(i-(n-1)/2)*18,W.groundAt(X)-24,(boss?12:8)+(i?0:ST.clear),View.active?36:undefined,0)},
  // ---- what comes next. The gates come up out of the ground at the far end once everybody is beaten: two before a fight, one before a lord or the market. Nothing is written on them; the light behind them has a colour
  gates(t=0){const N=STAGE().path[this.run.idx+1];if(!N)return;if(N.type==='fight'){const a=['stone','gear','gear','gold','tool'].filter(k=>k!=='stone'||OPEN().some(i=>!P.spirits.some(s=>s.id===i))).sort(()=>Math.random()-.5).filter((k,i,L)=>L.indexOf(k)===i).slice(0,2);a.forEach((k,i)=>this.gate(W.w-98+i*62,k,()=>this.next(k),t))}
    else this.gate(W.w-36,N.type==='boss'?'boss':'shop',()=>this.next(null),t);if(!t)Sound.fx('door')},
  /** what was won always lies right before the gates */
  spot(){return Math.min(W.w,...W.things.filter(t=>t.door).map(t=>t.x))-68},
  gate(x,k,go,t){const y=W.groundAt(x),c={stone:'#b4e4ff',gear:'#d8b4f8',gold:'#fce08c',tool:'#b0f0b4',boss:'#fc9450',shop:'#fce08c'}[k];W.things.unshift({x,y,r:0,door:true,t,draw(){this.t+=1/60;const u=this.t,f=u<.75?0:u<.95?1:2,h=Math.round(70*(1-(1-clamp(u/.55,0,1))**2));if(f===2)this.r=14;
      if(u<.55&&(u*60|0)%3===0)for(const s of[-1,1])puff(x+s*rnd(8,28),y,2);g.drawImage(IMG[`gate_${k}_${f}`],0,0,72,h,x-36,y+2-h,72,h);
      if(f===2){g.fillStyle=c;for(let i=0;i<7;i++){const u=(W.t*.35+i/7)%1;g.globalAlpha=(1-u)*.9;g.fillRect(Math.round(x+Math.sin(i*2.4+W.t)*(5+u*8)),Math.round(y-7-u*36),1,1)}g.globalAlpha=1}},label:()=>['大门','进去'],use:go})},
  // ---- rewards
  drop(kind,x){const R=this.run,G=x=>W.groundAt(x);if(kind==='stone')this.stone(x);else if(kind==='tool')Tools.put(Tools.any(),x);else if(kind==='gear')this.gearSet(x,3,0);
    else{const n=Math.round(rnd(55,75)*(1+ST.gold));W.things.push({x,y:G(x),r:18,draw(){stamp('rw_'+kind,x-6,G(x)-16+Math.sin(W.t*3)*2)},label:()=>[DATA.stages.rewards[kind]+' +'+n,'拾取'],use(){R[kind]+=n;Sound.fx('coin');spark(x,G(x)-8,14,['#ffd860','#ffffff'],80);Game.take(this)}})}},
  take(t){W.things=W.things.filter(x=>x!==t)},
  /** which spirit lies here: one you are not carrying; the better ones turn up less often */
  stone(x,price=0){const have=P.spirits.map(s=>s.id),L=OPEN().filter(i=>!have.includes(i));if(!L.length)return price||this.drop('gold',x);let r=Math.random()*L.reduce((a,i)=>a+Q(i).odds,0);this.put({id:L.find(i=>(r-=Q(i).odds)<0)||L[0]},x,price)},
  put(s,x,price=0){const y=W.groundAt(x),R=this.run,c=Q(s.id).color;W.things.push({x,y,r:16,spirit:s,draw(){const b=Math.sin(W.t*2.6+x)*2;g.globalAlpha=.16+.06*Math.sin(W.t*4);g.fillStyle=c;for(let i=1;i<4;i++)g.fillRect(Math.round(x-i*4),Math.round(y-24-i*2+b),i*8,14+i*4);g.globalAlpha=1;stamp('rw_stone',x-6,y-20+b);g.fillStyle=c;g.fillRect(x-6,y-3,12,1)},
      label:()=>UI.spiritCard(s,price),
      use(){if(price){if(R.gold<price)return UI.no('金币不够');R.gold-=price;price=0}const same=P.spirits.findIndex(k=>k.id===s.id);Game.take(this);endAct();if(!Save.data.seen.includes(s.id)){Save.data.seen.push(s.id);Save.write()}
        const slot=same>=0?same:P.spirits.length<2?P.spirits.length:P.cur,old=P.spirits[slot];P.spirits[slot]=s;P.cds[slot]=[0,0,0];P.step=0;if(old)Game.put(old,x);Sound.fx('swap');spark(x,y-12,22,[c,'#ffffff'],110,.5);UI.toast(`获得英灵：${Q(s.id).name}·${SP(s.id).name}`)},
      alt:price?null:function(){Game.take(this);R.gold+=Q(s.id).shatter;Sound.fx('glass');spark(x,y-14,24,[c,'#ffffff','#9cd4ff'],130,.5,200);UI.toast(`打碎英灵石，金币 +${Q(s.id).shatter}`)}})},
  gearSet(x,n,price){const R=this.run,pool=RELICS().filter(i=>!R.gear.includes(i.id)).sort(()=>Math.random()-.5).slice(0,n),group=[];pool.forEach((it,i)=>{const X=Math.round(x+(i-(pool.length-1)/2)*28),y=W.groundAt(X),cost=price?Math.round(price*rnd(.85,1.2)):0;const t={x:X,y,r:12,draw(){stamp('rw_plinth',X-12,y-12);stamp(`ic_${it.icon}_${it.tag}`,X-6,y-26+Math.sin(W.t*2.4+i)*1.5)},label:()=>UI.gearCard(it,cost),
      use(){if(R.gold<cost)return UI.no('金币不够');const got=()=>{R.gold-=cost;R.gear.push(it.id);refresh();if(!Save.data.found.includes(it.id)){Save.data.found.push(it.id);Save.write()}Sound.fx('pick');spark(X,y-14,16,DATA.items.tags[it.tag].color,90);UI.toast('获得饰品：'+it.name);if(cost)Game.take(t);else group.forEach(k=>Game.take(k))};if(R.gear.length>=DATA.items.slots)UI.replaceGear(it,got);else got()}};group.push(t);W.things.push(t)})},
  shop(){const y=150,R=this.run;W.things.push({x:78,y,r:0,draw(){sprite('npc_merchant',(W.t*6|0)%6,78,y)}});this.gearSet(135,3,60);
    for(const x of[182,200])Heart.drop(x,y-20,16,undefined,0);
    Tools.put(Tools.any(),222,45);this.stone(255,75)},
  bank(){Save.data.run=null;Save.data.merit+=this.run.merit;Save.data.best=Math.max(Save.data.best,this.run.idx+1);Save.write()},
  died(){if(Studio.end(false))return;this.phase='dead';this.bank();W.zones.push({t:0,life:1.7,step:z=>{if(z.t>1.6&&!z.d){z.d=1;UI.summary(false)}}});Sound.play(null)},
  won(){if(Studio.end(true))return;this.phase='won';this.run.merit+=20;const up=Save.data.rank<STAGE().rank;if(up)Save.data.rank=STAGE().rank;Save.data.wins++;this.bank();const tell=()=>{Sound.play('calm');Sound.fx('win');UI.summary(true,up)};if(this.silent)tell();else Finale.play(tell)}};
