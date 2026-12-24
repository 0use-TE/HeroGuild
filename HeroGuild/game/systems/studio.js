// The studio: it sets up one fight or one demonstration in the real game (same rooms, waves, bosses, rules) and never touches the save. What to set up is chosen on the pages of systems/backstage.js (game.html#dev); beside the picture stands one rail, the same for all of them.
// A fight goes by cfg, which is kept. A demonstration goes by what it is given: k charm (one trinket), skill (one thing a spirit does), tool, beast (one enemy), move (one blow of a boss), entry (how a boss arrives).
const Studio={on:/^#(dev|studio|test|items)\b/.test(location.hash),speed:1,over:0,stage:0,scene:{k:'level'},plan:null,bare:false,marks:[],log:[],KEY:'heroguild.trial',
  cfg:{what:'level',foe:'goblin',stage:1,i:1,set:-1,room:'',from:'',team:['sw','soldier'],gear:[],tool:'bomb',hp:100,rank:-1,meal:false,card:'',gold:0,brew:{},god:false,free:false,still:false,boxes:false,again:false},
  /** the switches of a demonstration are its own, so that looking something up never changes the next fight */
  quick:{god:false,free:false,still:false,boxes:false},
  PLAIN:{team:['soldier','sw'],gear:[],tool:'bomb',hp:100,rank:0,meal:false,card:'',gold:0,brew:{}},
  FIGHTS:['level','foe','keep','whole'],
  get demo(){return!this.FIGHTS.includes(this.scene.k)},get sw(){return this.demo?this.quick:this.cfg},
  // ---- what the rest of the game asks for
  get still(){return this.on&&this.sw.still},
  /** a level as it is in the game, with its name shown when he walks in */
  get real(){return this.scene.k==='level'||this.scene.k==='whole'},
  /** the space left for the picture: the rail goes beside it on a wide window, under it on a tall one */
  area(){const s=$('studio');if(!this.on||s.hidden)return[innerWidth,innerHeight];const wide=innerWidth>innerHeight*1.25;s.className=wide?'side':'under';if(wide){s.style.width='320px';s.style.height='';return[innerWidth-320,innerHeight]}const h=Math.min(Math.round(innerWidth*9/16),Math.round(innerHeight*.55));s.style.width='';s.style.height=innerHeight-h+'px';return[innerWidth,h]},
  key(e){if(!this.on||UI.modal||Opening.mode||Finale.on||!['KeyT','Tab'].includes(e.code)&&!(this.demo&&e.code==='Escape'))return false;if(!e.repeat)e.code==='KeyT'?this.start():e.code==='Tab'?this.fold():Back.open();return true},
  mark(b,c){if(this.on&&this.sw.boxes)this.marks.push({b,c,t:.18})},
  /** the one blow a boss is to keep to, if one is being shown and he has it */
  choose(L){return this.on&&L.includes(this.scene.move)?this.scene.move:''},
  get only(){return this.scene.move||''},
  // ---- the levels
  path(k=this.cfg.stage){return DATA.stages.stages[k].path},
  /** 2-1 is the first fight of the second chapter; markets have no number */
  code(k,i){return this.path(k)[i].type==='shop'?'':`${k+1}-${this.path(k).slice(0,i+1).filter(n=>n.type!=='shop').length}`},
  called(k,i){const N=this.path(k)[i];return N.type==='boss'?FOE(N.boss).name:N.name},
  /** where an enemy is met: [chapter, place on its path] each time */
  met(id){return DATA.stages.stages.flatMap((s,k)=>s.path.flatMap((N,i)=>N.boss===id||N.waves&&N.waves.flat(2).includes(id)?[[k,i]]:[]))},
  name(){const S=this.scene,C=this.cfg;return S.title||(S.k==='whole'?`第${'一二三四五六'[C.stage]}章整章`:S.k==='keep'?'残堡混战':S.k==='foe'?'单挑 '+FOE(C.foe).name:`${this.code(C.stage,C.i)} ${this.called(C.stage,C.i)}`.trim()+({half:'（半血）',raged:'（第二阶段）'}[S.from]||''))},
  // ---- setting up
  open(){Save.write=()=>{};try{Object.assign(this.cfg,JSON.parse(localStorage.getItem(this.KEY)||'{}'))}catch{}const C=this.cfg,D=DATA.stages.stages;
    if(!D[C.stage]||!this.path()[C.i])Object.assign(C,{stage:1,i:1,set:-1,room:'',from:''});if(!FOE(C.foe))C.foe='goblin';if(!this.FIGHTS.includes(C.what))C.what='level';C.gear=C.gear.filter(id=>ITEM(id)).slice(0,DATA.items.slots);if(!TOOL(C.tool))C.tool='bomb';if(C.team.some(id=>!OPEN().includes(id)))C.team=['sw','soldier'];
    Object.assign(Save.data,{seen:Object.keys(DATA.spirits.spirits),runs:1,wins:0,run:null});Back.open(Back.asked())},
  keep(){try{localStorage.setItem(this.KEY,JSON.stringify(this.cfg))}catch{}},
  /** the fight that has been put together on the first page */
  fight(){const C=this.cfg,boss=C.what==='level'&&this.path()[C.i].type==='boss';this.play({k:C.what,from:boss?C.from:''})},
  play(S){this.scene=S;this.bare=false;if(this.demo)Object.assign(this.quick,{free:false,god:['beast','move','entry'].includes(S.k),still:S.k==='charm'?!BENCH[S.id].hurts:['skill','tool'].includes(S.k)});Back.close();$('studio').hidden=!!this.folded;$('rail').hidden=!this.folded;UI.fit();this.start();this.panel()},
  /** he puts on what was chosen */
  dress(C,stage){Object.assign(Save.data,{team:[...C.team],brew:{...C.brew},rank:C.rank<0?stage:C.rank,tool:C.tool});this.stage=stage;Game.mode='run';Game.boss=null;Game.fresh();Game.god=this.sw.god;const R=Game.run;R.gear=[...C.gear];R.meal=C.meal;R.card=DATA.town.cards.find(c=>c.id===C.card);R.gold=C.gold;Tools.give(C.tool);refresh();P.hp=Math.max(1,Math.round(ST.maxHp*C.hp/100))},
  start(){const S=this.scene,C=this.cfg;UI.close();this.over=0;this.plan=null;this.marks=[];Game.stop=0;Object.assign(P,{dead:false,act:null,push:null,dash:null,stun:0,flash:0});View.reset();
    if(S.k==='level')this.enter(C,C.stage,C.i,S.from,{room:C.room||undefined,waves:this.path()[C.i].waves?.[C.set]});
    else if(S.k==='whole'){this.dress(C,C.stage);Game.run.idx=-1;Game.next('gear')}
    else if(S.k==='keep'){this.dress(C,0);Game.run.idx=5;Game.begin({type:'fight',rooms:['keep'],waves:[KEEP]},{mirror:false})}
    else if(S.k==='foe')this.duel(C,C.foe);
    else if(S.k==='beast')this.duel(this.PLAIN,S.id);
    else if(S.k==='move'||S.k==='entry')this.enter(this.PLAIN,...this.met(S.id)[0],S.from);
    else this.bench(S.k==='charm'?{...BENCH[S.id],gear:this.bare?[]:[S.id]}:S.k==='tool'?{...BENCH.tools[S.id],tool:S.id}:BENCH.part(S.id,S.part));
    this.say()},
  enter(C,k,i,from,o={}){const N=this.path(k)[i];this.dress(C,k);Game.run.idx=i;Game.begin(N,N.type==='fight'?o:{});if(N.type==='boss'&&from)this.late(from)},
  duel(C,id){const k=this.met(id)[0]?.[0]||0,r=k?'grove':FOE(id).bony?'keep':'farm';this.dress(C,k);Game.run.idx=0;Game.begin({type:'fight',rooms:[r],waves:[[[id]]]},{mirror:false})},
  /** one thing by itself: the right people round him, and he does by himself what sets it off */
  bench(C){this.dress({...this.PLAIN,...C.team&&{team:C.team},...C.gear&&{gear:C.gear},...C.tool&&{tool:C.tool}},0);Game.run.idx=0;Game.begin({type:'fight',rooms:['farm'],waves:[[['goblin']]]},{mirror:false});BENCH.set(C.foes,C);if(C.life)P.hp=Math.round(ST.maxHp*C.life);if(C.luck)Game.run.luck=C.luck;this.plan=C.do.map(([t,a,hold])=>({t,a,hold}))},
  /** the boss of this room, but from half his life or from his second phase */
  late(from){const b=Game.boss;if(from==='half'||b.id==='sking'||b.id==='wking')b.hp=Math.round(b.max*.5);if(b.id==='wking'&&from==='raged'){b.raged=true;P.dz=40;b.dz=24;View.open();View.k=1;return}if(b.id==='sking'&&from==='raged'){b.hp--;b.phase=1;P.dz=40;b.dz=24;View.open();View.k=1}else if(from==='half');else Object.assign(b,{raged:true,max:Math.round(b.max*.72),hp:Math.round(b.max*.72),st:{n:'rest',t:.9,last:'crown'}})},
  // ---- the end of it
  /** true: the studio has taken note, the game need not go on to doors, rewards or the summary */
  end(win){if(!this.on)return false;if(this.scene.k==='whole'&&win&&Game.run.idx<STAGE().path.length-1)return false;if(this.over)return true;Game.phase=win?'done':'dead';this.over=this.demo?1.4:1.8;if(this.demo)return true;
    const s=Game.stat;this.log.unshift({win,name:this.name(),t:Game.run.time.toFixed(1),hurt:s.hurt||0,swaps:s.swaps||0,breaks:s.breaks||0,hp:Math.max(0,Math.ceil(P.hp))});this.log.length=Math.min(5,this.log.length);UI.toast(win?'打赢了':'倒下了');if(win)Sound.fx('win');this.panel();return true},
  /** walking out of a market ends the test of it: true if that is what happened */
  leave(){return this.on&&this.scene.k==='level'&&this.end(true)},
  step(dt){if(!this.on)return;
    if(this.plan){for(const q of[...this.plan])if((q.t-=dt)<=0){q.on=true;if(q.up)Input.release(q.up);else{Input.press(q.a);if(q.hold)this.plan.push({t:q.hold,up:q.a});else Input.release(q.a)}}this.plan=this.plan.filter(q=>!q.on)}
    if(this.scene.k==='charm'&&!this.over)BENCH.step(dt);this.marks=this.marks.filter(m=>(m.t-=dt)>0);if(this.sw.free){P.swapCd=0;P.cds=[];if(Game.run.tool)Game.run.tool.cd=0}
    if(this.over>0&&(this.over-=dt)<=0){this.over=0;if(this.demo||this.cfg.again)this.start();else return Back.open('fight')}if((this.tick=(this.tick||0)+dt)>.2){this.tick=0;this.say()}},
  draw(){if(!this.on||!this.sw.boxes)return;const box=(b,c)=>{const[x,y,X,Y]=b.map(Math.round);g.fillStyle=c;g.fillRect(x,y,X-x,1);g.fillRect(x,Y,X-x,1);g.fillRect(x,y,1,Y-y);g.fillRect(X,y,1,Y-y+1)};box(P.box(),'#60a8ff');for(const e of W.foes)if(e.hp>0)box(boxOf(e,e.d.body),'#ffd860');for(const s of W.shots){if(SHOT[s.kind])box(shotBox(s),s.team==='hero'?'#7cf0a0':'#ff6060')}for(const m of this.marks)box(m.b,m.c)},
  // ---- the rail
  fold(){this.folded=!this.folded;$('studio').hidden=this.folded;$('rail').hidden=!this.folded;UI.fit()},
  say(){const s=Game.stat,t=Game.run.time,e=$('st_num');if(e)e.innerHTML=[['用时',t.toFixed(1)+' 秒'],['每秒伤害',t>.5?Math.round(s.dmg/t):0],['受到伤害',s.hurt||0],['换人',s.swaps||0],['击破',s.breaks||0],['敌人',W.foes.filter(f=>f.hp>0).length]].map(([a,b])=>`<div>${a}<b>${b}</b></div>`).join('')},
  results(){return this.log.map(l=>`<p class="${l.win?'win':'lose'}">${l.win?'胜':'负'}　${l.name}　${l.t} 秒　受伤 ${l.hurt}　剩 ${l.hp}　换人 ${l.swaps}　击破 ${l.breaks}</p>`).join('')},
  panel(){const S=this.scene,W_=this.sw,acts=[],b=(label,on,fn,cls='')=>`<button type="button" data-n="${acts.push(fn)-1}" class="${on?'on ':''}${cls}">${label}</button>`,flip=(k,n)=>b(n,W_[k],()=>{W_[k]=!W_[k];if(k==='god')Game.god=W_.god;if(!this.demo)this.keep()}),row=(h,...x)=>`<section><h3>${h}</h3>${x.join('')}</section>`;
    let top;if(this.demo){const L=Back.demos(S.page).filter(d=>d.k!=='move'||d.id===S.id),i=L.findIndex(d=>Back.same(d,S)),to=(d,n)=>b(`${n}　${d.title}`,false,()=>this.play(d));
      top=`<section>${b('返回图鉴（Esc）',false,()=>Back.open(),'go')}${b('收起（Tab）',false,()=>this.fold())}</section><section class="shown">${S.pic}<div><b>${S.title}</b><br>${S.sub||''}</div></section><section><p class="told">${S.desc||''}</p>${S.how?`<p>${S.how}</p>`:''}</section><section>${b('再演示一次（T）',false,()=>this.start())}${S.k==='charm'?b(this.bare?'戴回去':'摘下对比',this.bare,()=>{this.bare=!this.bare;this.start()}):''}</section>${L.length>1&&i>=0?`<section>${to(L[(i+L.length-1)%L.length],'上一个')}${to(L[(i+1)%L.length],'下一个')}</section>`:''}`}
    else top=`<section>${b('返回后台',false,()=>Back.open('fight'),'go')}${b('重来（T）',false,()=>this.start())}${b('收起（Tab）',false,()=>this.fold())}</section><section><p><b>${this.name()}</b></p>${S.k==='foe'?b('再来一个',false,()=>{const id=this.cfg.foe,x=clamp(P.x+P.dir*90,20,W.w-20);if(!this.over)spawn(id,x,W.groundAt(x)-(id==='bat'?60:id==='wisp'?45:0))}):''}</section>`;
    const e=$('studio'),at=e.scrollTop;e.innerHTML=top+row('开关',flip('god','无敌'),flip('still','敌人不动'),flip('free','无冷却'),flip('boxes','判定框'),this.demo?'':flip('again','打完自动重来'))+row('速度',...[[1,'正常'],[.5,'一半'],[.25,'四分之一']].map(([v,l])=>b(l,this.speed===v,()=>this.speed=v)))+`<section>${b('回满血',false,()=>{if(!P.dead)P.hp=ST.maxHp})}</section><section><div class="num" id="st_num"></div></section>${this.demo?'':`<section><div class="log">${this.results()}</div></section>`}`;e.scrollTop=at;
    // the keyboard stays with the hero: no button here ever takes it
    for(const x of e.querySelectorAll('[data-n]')){x.tabIndex=-1;x.onpointerdown=v=>v.preventDefault();x.onclick=()=>{Sound.start();acts[+x.dataset.n]();if(!Back.on)this.panel()}}this.say()}};
// a crowd of weak ones with clear jobs, until the chapter has its keep
const KEEP=[['skel','skel','skel','skel','skar'],['sksh','skel','skel','skel','skel','skar'],['sksh','sksh','skel','skel','skel','skel','skar','skar']];
