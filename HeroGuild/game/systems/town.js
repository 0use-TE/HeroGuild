// The town: doors between its places, the training yard, and what its people offer. Who stands where is in data/town.json.
const NPCS=()=>DATA.town.npcs;
const Town={offers:[],lesson:null,
  place(id,x,y){this.warp=null;Object.assign(W,{room:id,w:DATA.places[id].w,h:VH,theme:'set',mirror:false,foes:[],shots:[],things:[],zones:[],ground:[[0,9999,127]],plats:[]});parts=[];nums=[];Input.clear();Object.assign(P,{dead:false,push:null,stun:0,inv:0,dir:x>DATA.places[id].w*.6?-1:1});Hall.open(id,x,y);this.music()},
  /** the bard has the hall to himself until he is asked to stop; everywhere else, and then here too, it is the town's own music */
  music(){Sound.play(W.room==='hall'&&!Save.data.quiet?'tavern':'calm')},
  hall(){this.place('hall')},
  /** doors: `to` is a place, "street" (then `from` says whose door you come out of), "yard" or "out" of town */
  go(to,from){if(to==='out')return Game.next('gear');if(to==='ways')return UI.ways(from);Sound.fx('door');if(W.room==='yard')this.leaveYard();
    if(to==='yard')this.yard();else if(to==='street'){const d=DATA.places.town.doors.find(d=>d.to===from);this.place('town',d.x,d.y+5)}else if(to==='hall')this.place('hall',31,122);else this.place(to);UI.fade()},
  /** from any door straight to any other; the grocer and the fortune teller have no room of their own, so he comes out beside them */
  WAYS:[['hall','冒险家协会','接委托，从石阵出发'],['alchemy','炼金店','永久强化'],['smithy','铁匠铺','修好旧饰品'],['grocer','杂货店','买道具，选一件带上'],['shrine','英灵祭坛','换出战的英灵'],['yard','训练场','练招式，学躲闪'],['fortune','占卜帐篷','抽一张牌，管这一趟'],['street','到街上走走','']],
  to(id,from){if(id==='street')return this.go('street',from);if(id==='hall'){Sound.fx('door');if(W.room==='yard')this.leaveYard();this.place('hall');return UI.fade()}if(id==='grocer'||id==='fortune'){Sound.fx('door');if(W.room==='yard')this.leaveYard();this.place('town',id==='grocer'?690:985,130);return UI.fade()}this.go(id)},
  // ---- the ring of stones in the hall: he steps on it, turns to light, and is on the plain
  warp:null,
  leave(){if(this.warp)return;this.warp={t:0};Input.clear();P.vx=P.vy=0;P.dash=null;P.trail=[];P.moving=false;Sound.fx('rise')},
  warping(dt){const q=this.warp;Input.clear();P.anim+=dt;const[x,y]=DATA.places.hall.ring,k=Math.min(1,dt*9);P.x=lerp(P.x,x,k);P.y=lerp(P.y,y,k);P.z=P.sup=0;if(q.t<.55&&(q.t+=dt)>=.55){Sound.fx('soul');shake(3)}else q.t+=dt;if(q.t>=1.05){this.warp=null;Game.next('gear');this.arrive()}},
  /** the same light, setting him down */
  arrive(){const x=P.x,y=P.y;spark(x,y-10,26,['#ffffff','#a8dcff','#54a5f4'],120,.6,60);W.zones.push({t:0,life:.55,draw(z){const u=1-z.t/.55,w=Math.round(13*u);for(const[c,k,a]of[['#54a5f4',1,.35],['#a8dcff',.6,.5],['#ffffff',.25,.8]]){g.globalAlpha=a*u;g.fillStyle=c;const m=Math.max(1,Math.round(w*k));g.fillRect(Math.round(x)-m,0,m*2,Math.round(y))}g.globalAlpha=1}})},
  // ---- training yard: the real fight controls, nothing can go wrong
  yard(){this.team=P.spirits.map(s=>({...s}));this.lesson=null;W.load('yard');Game.enter(40);for(const[id,x]of[['dummy',218],['dummy',312],['dummy2',364]]){const e=spawn(id,x,150,{home:x});e.born=1;e.max=e.hp=9999}parts=[];
    const n=NPCS().find(n=>n.id==='trainer');W.things.push({x:20,y:150,r:14,draw(){arrowMark(20,104)},label:()=>['出口','出门'],use:()=>this.go('ways','yard')},
      {x:n.x,y:150,r:15,draw(){g.fillStyle='rgba(20,16,28,.28)';g.fillRect(n.x-8,150,16,2);sprite('trainer_idle',(W.t*7|0)%6,n.x,151,{flip:P.x<n.x});bubble(n.x,118,'…',1)},label:()=>[n.name,'交谈、请教'],use:()=>UI.talk(n)},
      {x:178,y:150,r:18,draw(){},label:()=>['兵器架','换英灵练手'],use:()=>UI.trial()})},
  leaveYard(){P.spirits=this.team;if(Game.run.tool)Game.run.tool.cd=0;P.cur=0;P.cds=[];P.buffs=[];P.swapCd=0;this.lesson=null;refresh();P.hp=ST.maxHp},
  teach(k){this.lesson={k,have:0,n:3};UI.close();UI.toast('站到挥棒的稻草人面前，它抡下来的一瞬间'+(Touch.on?'点「冲」':'按 Shift ')+'冲过去')},
  learn(k){const l=this.lesson;if(W.room!=='yard'||!l||l.k!==k||W.t-(l.at||-9)<.5)return;l.at=W.t;l.have++;if(l.have>=l.n){this.lesson=null;Sound.fx('win');UI.toast('教官：漂亮。冲刺的时候，什么都碰不到你。')}else{Sound.fx('pick')}},
  /** a warm loaf before setting out */
  eat(n){const M=DATA.town.meal,R=Game.run;if(R.meal)return UI.talk(n,'再吃你就跑不动了。先去把那群哥布林赶走！');if(Save.data.merit<M.cost)return UI.talk(n,`先赊着？不行不行，上次那位勇者也这么说。${M.cost} 点功勋，少一点都不卖。`);Save.data.merit-=M.cost;R.meal=true;Game.keep();refresh();Sound.fx('pick');UI.talk(n,`趁热吃！这一趟你的生命上限多 ${M.hp} 点。`)},
  /** called when a new day starts at the guild: fresh notices on the board */
  dawn(){this.offers=[...DATA.town.bounties].sort(()=>Math.random()-.5).slice(0,3)}};
const ACTIONS={forge:()=>UI.forge(),bounty:()=>UI.bounties(),brew:()=>UI.brews(),tools:()=>UI.tools(),fortune:()=>UI.fortune(),codex:()=>UI.codex(),meal:(n)=>Town.eat(n),altar:()=>UI.altar(),dash:()=>Town.teach('dash'),trial:()=>UI.trial(),none:()=>{},hush:(n,m)=>{Save.data.quiet=!Save.data.quiet;Save.write();Town.music();UI.talk(n,m.reply)}};
// ---- bounty progress
const Bounty={
  kill(e){const b=Game.run.bounty;if(!b||b.done||b.kill!==(e.d.kin||e.id))return;b.have++;if(b.have>=b.n)this.pay(b)},
  win(){const b=Game.run.bounty;if(!b||b.done)return;if(b.time&&Game.run.time<=b.time||b.frugal&&!Game.run.bought)this.pay(b)},
  pay(b){b.done=true;Game.run.merit+=b.merit;UI.toast(`委托完成：${b.name}，功勋 +${b.merit}`);Sound.fx('badge')},
  text(b){return b.done?'已完成':b.n?`${b.have}/${b.n}`:b.time?`${Math.max(0,Math.ceil((b.time-Game.run.time)/60))} 分钟内`:Game.run.bought?'已失败':'进行中'}};
// ---- little marks over people and doors
/** ph: this mark's own bobbing phase; it must not depend on the screen position, or it jumps whenever the camera moves */
function bubble(x,y,s,ph=x){y=Math.round(y+Math.sin(W.t*3+ph)*1.2);x=Math.round(x);g.fillStyle='#14101c';g.fillRect(x-6,y-9,13,9);g.fillRect(x-1,y,3,2);g.fillStyle='#fffaf0';g.fillRect(x-5,y-8,11,7);g.fillRect(x,y-1,1,2);g.fillStyle='#5a2a38';if(s==='!'){g.fillRect(x,y-7,1,3);g.fillRect(x,y-3,1,1)}else for(const a of[-3,0,3])g.fillRect(x+a,y-5,1,2)}
function arrowMark(x,y){y+=Math.round(Math.sin(W.t*4)*2);for(const[c,o]of[['#14101c',1],['#ffd860',0]]){g.fillStyle=c;for(let i=0;i<5;i++)g.fillRect(x-4+i-o,y+i-o,9-i*2+o*2,1+o*2)}}
