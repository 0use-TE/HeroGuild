// The studio: it sets up one fight or one demonstration in the real game (same rooms, waves, bosses, rules) and never touches the save. What to set up is chosen on the pages of systems/backstage.js (game.html#dev); beside the picture stands one rail, the same for all of them.
// A fight goes by cfg, which is kept. A demonstration goes by what it is given: k charm (one trinket), skill (one thing a spirit does), tool, beast (one enemy), move (one blow of a boss), entry (how a boss arrives).
const Studio={on:/^#(dev|studio|test|items)\b/.test(location.hash),speed:1,over:0,stage:0,scene:{k:'level'},plan:null,bare:false,marks:[],log:[],KEY:'heroguild.trial',
  cfg:{what:'level',foe:'goblin',stage:0,i:0,set:-1,room:'',from:'',team:['sw','soldier'],gear:[],tool:'bomb',hp:100,rank:-1,meal:false,card:'',gold:0,brew:{},god:false,free:false,still:false,boxes:false,again:false},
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
  key(e){if(this.on&&this.scene.passage&&!Back.on&&!UI.modal&&!Opening.mode&&!Finale.on){
      if(e.code==='Escape'){Back.open('films');return true}
      if(e.code==='KeyT'){if(!e.repeat)Passage.preview();return true}
      return false
    }
    if(!this.on||UI.modal||Opening.mode||Finale.on||!['KeyT','Tab'].includes(e.code)&&!(this.demo&&e.code==='Escape'))return false;if(!e.repeat)e.code==='KeyT'?this.start():e.code==='Tab'?this.fold():Back.open();return true},
  mark(b,c){if(this.on&&this.sw.boxes)this.marks.push({b,c,t:.18})},
  /** the one blow a boss is to keep to, if one is being shown and he has it */
  choose(L){return this.on&&L.includes(this.scene.move)?this.scene.move:''},
  get only(){return this.scene.move||''},
  // ---- the levels
  get chapters(){return DATA.stages.stages.slice(0,DATA.stages.open)},
  path(k=this.cfg.stage){return this.chapters[k].path},
  /** 2-1 is the first fight of the second chapter; markets have no number */
  code(k,i){return this.path(k)[i].type==='shop'?'':`${k+1}-${this.path(k).slice(0,i+1).filter(n=>n.type!=='shop').length}`},
  called(k,i){const N=this.path(k)[i];return N.type==='boss'?FOE(N.boss).name:N.name},
  /** where an enemy is met: [chapter, place on its path] each time */
  met(id){return this.chapters.flatMap((s,k)=>s.path.flatMap((N,i)=>N.boss===id||N.waves&&N.waves.flat(2).includes(id)?[[k,i]]:[]))},
  name(){const S=this.scene,C=this.cfg;return S.title||(S.k==='whole'?`第${'一二三四五六'[C.stage]}章整章`:S.k==='keep'?'残堡混战':S.k==='foe'?'单挑 '+FOE(C.foe).name:`${this.code(C.stage,C.i)} ${this.called(C.stage,C.i)}`.trim()+({half:'（半血）',raged:'（第二阶段）'}[S.from]||''))},
  // ---- setting up
  open(){Save.write=()=>{};try{Object.assign(this.cfg,JSON.parse(localStorage.getItem(this.KEY)||'{}'))}catch{}const C=this.cfg;
    // Restore the loadout, but discard a room or opponent from a hidden chapter.
    if(!this.chapters[C.stage]?.path[C.i]){
      Object.assign(C,{stage:0,i:0,set:-1,room:'',from:''});
      if(C.what==='whole')C.what='level';
    }
    if(!FOE(C.foe)||FOE(C.foe).boss||!this.met(C.foe).length){
      C.foe='goblin';
      if(C.what==='foe')C.what='level';
    }
    if(!this.FIGHTS.includes(C.what))C.what='level';C.gear=C.gear.filter(id=>ITEM(id)).slice(0,DATA.items.slots);if(!TOOL(C.tool))C.tool='bomb';if(C.team.some(id=>!OPEN().includes(id)))C.team=['sw','soldier'];
    Object.assign(Save.data,{seen:Object.keys(DATA.spirits.spirits),runs:1,wins:0,run:null});Back.route()},
  keep(){try{localStorage.setItem(this.KEY,JSON.stringify(this.cfg))}catch{}},
  /** the fight that has been put together on the first page */
  fight(){const C=this.cfg,boss=C.what==='level'&&this.path()[C.i].type==='boss';this.play({k:C.what,from:boss?C.from:''})},
  play(S){this.scene=S;this.bare=false;
    if(S.page==='foes')history.replaceState(null,'',['#dev/foes',S.id,S.move,S.from].filter(Boolean).join('/'));
    if(S.k==='skill'&&S.page==='heroes')history.replaceState(null,'','#dev/heroes/'+S.id+'/'+Back.heroKey(S));
    else if(S.page==='heroes')history.replaceState(null,'','#dev/heroes');
    if(this.demo)Object.assign(this.quick,{free:false,god:false,still:S.k==='charm'?!BENCH[S.id].hurts:['skill','tool'].includes(S.k)});Back.close();$('studio').hidden=!!this.folded;$('rail').hidden=!this.folded;UI.fit();this.start();this.panel()},
  /** he puts on what was chosen */
  dress(C,stage){Object.assign(Save.data,{team:[...C.team],brew:{...C.brew},rank:C.rank<0?stage:C.rank,tool:C.tool});this.stage=stage;Game.mode='run';Game.boss=null;Game.fresh();Game.god=this.sw.god;const R=Game.run;R.gear=[...C.gear];R.meal=C.meal;R.card=DATA.town.cards.find(c=>c.id===C.card);R.gold=C.gold;Tools.give(C.tool);refresh();P.hp=Math.max(1,Math.round(ST.maxHp*C.hp/100))},
  start(){const S=this.scene,C=this.cfg;UI.close();this.over=0;this.plan=null;this.marks=[];Game.stop=0;Object.assign(P,{dead:false,act:null,push:null,dash:null,stun:0,flash:0});View.reset();
    if(S.crypt)Crypt.start(C,S.crypt);
    else if(S.court)Court.start(C,S.from);
    else if(S.k==='tune')Tuning.enter();
    else if(S.k==='level')this.enter(C,C.stage,C.i,S.from,{room:C.room||undefined,waves:this.path()[C.i].waves?.[C.set]});
    else if(S.k==='whole'){this.dress(C,C.stage);Game.run.idx=-1;Game.next('gear')}
    else if(S.k==='keep'){this.dress(C,0);Game.run.idx=5;Game.begin({type:'fight',rooms:['keep'],waves:[KEEP]},{mirror:false})}
    else if(S.k==='foe')this.duel(C,C.foe);
    else if(S.k==='beast')this.duel(this.PLAIN,S.id);
    else if(S.k==='move'||S.k==='entry'){
      this.enter(this.PLAIN,...this.met(S.id)[0],S.from);
      if(S.k==='move')this.setupMove(S);
    }
    else if(S.k==='skill'&&S.id==='archer'){
      const test=BENCH.archer(S.part,S.loadout);
      this.bench({...test,room:'rest',startX:132});
      Game.run.tool=null;refresh();
      P.spirits.find(s=>s.id==='archer').loadout=test.loadout;
    }
    else this.bench(S.k==='charm'?{...BENCH[S.id],gear:this.bare?[]:[S.id]}:S.k==='tool'?{...BENCH.tools[S.id],tool:S.id}:BENCH.part(S.id,S.part));
    this.say()},
  enter(C,k,i,from,o={}){const N=this.path(k)[i];this.dress(C,k);Game.run.idx=i;Game.begin(N,N.type==='fight'?o:{});if(N.type==='boss'&&from)this.late(from)},
  duel(C,id){const k=this.met(id)[0]?.[0]||0,r=k?'grove':FOE(id).bony?'keep':'farm';this.dress(C,k);Game.run.idx=0;Game.begin({type:'fight',rooms:[r],waves:[[[id]]]},{mirror:false});
    const S=this.scene;
    if(S.k==='beast'&&S.move)this.placeBeast();
    else if(id==='bat'){Game.enter(W.w-135);Game.pause=0;Game.wave=1;spawn(id,P.x+100,P.y-64,{cd:.8})}
    else if(S.k==='beast'){
      Game.enter(W.w-164);Game.pause=0;Game.wave=1;
      const x=P.x+(id==='skar'?42:90);
      spawn(id,x,W.groundAt(x)-(id==='wisp'?40:0));
    }},
  // A rehearsal uses the combat animations, attacks and collision checks. Reset
  // the spacing between takes without reloading the room or changing the loadout.
  placeBeast(){
    const {id,move,dx}=this.scene,wall=move==='charge',d=wall?-1:1;
    Game.enter(W.w-(wall?26:164));P.dir=d;
    const x=P.x+d*dx,alt=move==='dive'?64:id==='bat'?13:id==='wisp'?40:0;
    Game.pause=0;Game.wave=1;W.foes=[];
    const f=spawn(id,x,W.groundAt(x)-alt,{cd:.7,demoMove:move});
    // Reset HP between single-move takes so the last hit doesn't carry over.
    P.hp=ST.maxHp;
    if(move==='block'){P.cds=[];P.swapCd=0}
    if(move==='volley')f.throws=f.d.volley.every-1;
    this.repeat=0;
  },
  rehearse(e){
    const key=e.demoMove;
    e.vx=0;
    if(e.cd>0||e.played||P.dead)return;
    e.played=true;e.dir=sign(P.x-e.x);
    if(key==='block'){
      // A spin cracks the shield. Leave time to see the damage before the heavy cut.
      this.plan=[{t:.1,a:'skill2',hold:.08},{t:1.8,a:'skill3',hold:.08}];return;
    }
    if(key==='armor'){this.plan=[{t:.1,a:'attack',hold:.24}];return}
    if(key==='spore'){hurtFoe(e,e.hp,{dot:true});return}
    if(key==='dive'){BatDive.start(e);return}
    if(e.d.moves?.[key]){Troop.start(e,key);return}
    startAttack(e);
    if(key==='rush'||key==='slam'){
      const A=key==='rush'?e.d.rushes:e.d.slams;
      e.act={A,i:0,t:0,name:A.anim};e.warn=key==='rush'?.42:.5;
    }
    if(e.id==='bat')e.vy=40;
    if(e.id==='skar')e.warn=0;
  },
  nextTake(dt){
    const f=W.foes[0];
    if(!f?.played||f.hp<=0||f.act||f.stun>0||W.shots.length||P.dead||this.still)return;
    if(f.demoMove==='block'&&(this.plan?.length||P.act))return;
    const delay=['armor','block'].includes(f.demoMove)?2:1.25;
    if((this.repeat+=dt)>delay)this.placeBeast();
  },
  setupMove(S){
    const b=Game.boss;
    const gap=({gking:{sweep:52},bking:{swipe:52,slam:52},sking:{blade:62},wking:{cut:62}})[S.id]?.[S.move]??136;
    Game.enter(Math.min(160,W.w-gap-38));b.x=P.x+gap;b.dir=-1;
    if(View.active){P.dz=34;b.dz=34}
    if(S.move==='turn'){
      if(!b.d.revive)b.hp=Math.floor(b.max*.49);
      else b.hp=1;
    }
    if(S.id==='sking'&&S.move==='call'){
      b.hp=Math.floor(b.max*(S.from?.26:.64));
      if(!S.from)b.st={n:'rest',t:60};
    }
    if(S.id==='gking'&&['arcs','fury'].includes(S.move))b.hp=Math.round(b.max*.25);
  },
  moveStep(){
    const S=this.scene,b=Game.boss;
    if(!b||b.hp<=0||P.dead||this.still)return;
    if(S.move==='turn'){
      if(b.d.revive&&!b.raged&&b.born>.85)hurtFoe(b,b.hp,{dot:true});
      if(b.d.revive?b.raged&&!b.fall:View.on){
        if(S.id==='bking')b.st={bear:true,n:'rest',t:0,wait:2};
        this.over=.75;
      }
    }else if(S.move==='call'&&S.id==='sking'){
      if(b.st?.n==='rest'&&(S.from?b.phase===3:b.phase===1)){
        b.st.wait=60;this.over=4;
      }
    }else if(S.move==='fury'&&b.fury){
      b.st={n:'spin',t:0};this.over=3.85;
    }
  },
  /** one thing by itself: the right people round him, and he does by himself what sets it off */
  bench(C){this.dress({...this.PLAIN,...C.team&&{team:C.team},...C.gear&&{gear:C.gear},...C.tool&&{tool:C.tool}},0);Game.run.idx=0;Game.begin({type:'fight',rooms:[C.room||'farm'],waves:[[['goblin']]]},{mirror:false});BENCH.set(C.foes,C);if(C.life)P.hp=Math.round(ST.maxHp*C.life);if(C.luck)Game.run.luck=C.luck;this.plan=C.do.map(([t,a,hold])=>({t,a,hold}))},
  /** the boss of this room, but from half his life or from his second phase */
  late(from){const b=Game.boss;if(b.court&&!this.scene.court&&from==='raged'){b.raged=true;b.max=b.hp=Math.round(b.max*b.d.revive);Court.open(b);View.k=1;return}if(from==='half'||b.id==='sking'||b.id==='wking')b.hp=Math.round(b.max*.5);if(b.id==='wking'&&from==='raged'){b.raged=true;P.dz=40;b.dz=24;View.open();View.k=1;return}if(b.id==='sking'&&from==='raged'){b.hp--;b.phase=1;P.dz=40;b.dz=24;View.open();View.k=1}else if(from==='half');else Object.assign(b,{raged:true,max:Math.round(b.max*b.d.revive),hp:Math.round(b.max*b.d.revive),st:{n:'rest',t:.9,last:'crown'}})},
  // ---- the end of it
  /** true: the studio has taken note, the game need not go on to doors, rewards or the summary */
  end(win){if(!this.on)return false;if(this.scene.k==='whole'&&win&&Game.run.idx<STAGE().path.length-1)return false;if(this.over)return true;Game.phase=win?'done':'dead';this.over=this.scene.move==='spore'?3.25:this.demo?1.4:1.8;if(this.demo)return true;
    const s=Game.stat;this.log.unshift({win,name:this.name(),t:Game.run.time.toFixed(1),hurt:s.hurt||0,swaps:s.swaps||0,breaks:s.breaks||0,hp:Math.max(0,Math.ceil(P.hp))});this.log.length=Math.min(5,this.log.length);if(win)Sound.fx('win');else UI.toast('倒下了');this.panel();return true},
  /** walking out of a market ends the test of it: true if that is what happened */
  leave(){return this.on&&this.scene.k==='level'&&this.end(true)},
  step(dt){if(!this.on)return;
    if(this.scene.crypt&&!this.over)Crypt.step(dt);
    if(this.scene.court&&this.scene.from==='turn')Court.preview(dt);
    if(!this.over&&this.scene.k==='beast'&&this.scene.move)this.nextTake(dt);
    if(!this.over&&this.scene.k==='move')this.moveStep();
    if(this.plan){for(const q of[...this.plan])if((q.t-=dt)<=0){q.on=true;if(q.up)Input.release(q.up);else{Input.press(q.a);if(q.hold)this.plan.push({t:q.hold,up:q.a});else Input.release(q.a)}}this.plan=this.plan.filter(q=>!q.on)}
    if(this.scene.k==='charm'&&!this.over)BENCH.step(dt);this.marks=this.marks.filter(m=>(m.t-=dt)>0);if(this.sw.free){
      P.swapCd=0;
      for(const timers of P.cds)timers?.fill(0);
      if(Game.run.tool)Game.run.tool.cd=0
    }
    if(this.over>0&&(this.over-=dt)<=0){this.over=0;if(this.demo||this.cfg.again)this.start();else return Back.open('fight')}if((this.tick=(this.tick||0)+dt)>.2){this.tick=0;this.say()}},
  draw(){if(!this.on||!this.sw.boxes)return;const box=(b,c)=>{const[x,y,X,Y]=b.map(Math.round);g.fillStyle=c;g.fillRect(x,y,X-x,1);g.fillRect(x,Y,X-x,1);g.fillRect(x,y,1,Y-y);g.fillRect(X,y,1,Y-y+1)};box(P.box(),'#60a8ff');for(const e of W.foes)if(e.hp>0)box(boxOf(e,e.d.body),'#ffd860');for(const s of W.shots){if(SHOT[s.kind])box(shotBox(s),s.team==='hero'?'#7cf0a0':'#ff6060')}for(const m of this.marks)box(m.b,m.c)},
  // ---- the rail
  fold(){this.folded=!this.folded;$('studio').hidden=this.folded;$('rail').hidden=!this.folded;UI.fit()},
  say(){
    if(this.scene.k==='tune')return Tuning.readout();
    const meter=$('st_shield'),foe=W.foes[0];
    if(meter&&foe?.d.shield){
      const n=Feel.shieldLeft(foe);
      meter.textContent='盾牌 '+n+'/'+foe.d.shield+(n===0?'　已破盾':n<=foe.d.shield/2?'　已开裂':'');
    }
    const s=Game.stat,t=Game.run.time,e=$('st_num');if(e)e.innerHTML=[['用时',t.toFixed(1)+' 秒'],['每秒伤害',t>.5?Math.round(s.dmg/t):0],['受到伤害',s.hurt||0],['换人',s.swaps||0],['击破',s.breaks||0],['敌人',W.foes.filter(f=>f.hp>0).length]].map(([a,b])=>`<div>${a}<b>${b}</b></div>`).join('')},
  results(){return this.log.map(l=>`<p class="${l.win?'win':'lose'}">${l.win?'胜':'负'}　${l.name}　${l.t} 秒　受伤 ${l.hurt}　剩 ${l.hp}　换人 ${l.swaps}　击破 ${l.breaks}</p>`).join('')},
  panel(){if(this.scene.k==='tune')return Tuning.render();const S=this.scene,W_=this.sw,acts=[],b=(label,on,fn,cls='')=>`<button type="button" data-n="${acts.push(fn)-1}" class="${on?'on ':''}${cls}">${label}</button>`,flip=(k,n)=>b(n,W_[k],()=>{W_[k]=!W_[k];if(k==='god')Game.god=W_.god;if(!this.demo)this.keep()}),row=(h,...x)=>`<section><h3>${h}</h3>${x.join('')}</section>`;
    let top;if(this.demo){const demos=Back.demos(S.page),L=S.page==='foes'?demos.filter(d=>d.id===S.id):demos,i=L.findIndex(d=>Back.same(d,S)),to=(d,n)=>b(`${n}　${d.title}`,false,()=>this.play(d));
      top=`<section>${b('返回图鉴（Esc）',false,()=>Back.open(),'go')}${b('收起（Tab）',false,()=>this.fold())}${S.page==='foes'?Back.foeNav(demos,S,b):''}</section><section class="shown">${S.pic}<div><b>${S.title}</b><br>${S.sub||''}${S.k==='beast'&&FOE(S.id).shield?'<div id="st_shield"></div>':''}</div></section><section><p class="told">${S.desc||''}</p>${S.how?`<p>${S.how}</p>`:''}</section><section>${b(S.loadout?'重新练习（T）':'再演示一次（T）',false,()=>this.start())}${S.k==='charm'?b(this.bare?'戴回去':'摘下对比',this.bare,()=>{this.bare=!this.bare;this.start()}):''}</section>${S.page==='foes'?`<section class="moveList">${S.k==='beast'?b('自由对战',!S.move,Back.show(L[0])):''}${Back.foeButtons(L,b,S)}</section>`:L.length>1&&i>=0?`<section>${to(L[(i+L.length-1)%L.length],'上一个')}${to(L[(i+1)%L.length],'下一个')}</section>`:''}`}
    else top=`<section>${b('返回后台',false,()=>Back.open('fight'),'go')}${b('重来（T）',false,()=>this.start())}${b('收起（Tab）',false,()=>this.fold())}</section><section><p><b>${this.name()}</b></p>${S.k==='foe'?b('再来一个',false,()=>{const id=this.cfg.foe,x=clamp(P.x+P.dir*90,20,W.w-20);if(!this.over)spawn(id,x,W.groundAt(x)-(id==='bat'?60:id==='wisp'?45:0))}):''}</section>`;
    if(S.k==='skill'&&S.id==='archer'){
      const tests=Back.demos('heroes').filter(d=>d.id==='archer');
      const selected=P.spirits.find(s=>s.id==='archer').loadout;
      const buttons=tests.filter(d=>typeof d.part==='number').map(d=>b(d.title,!S.loadout&&S.part===d.part,()=>this.play(d)));
      const choose=loadout=>{
        const d=tests.find(d=>d.part===0);
        this.play({...d,title:'自由练习',desc:'普攻留下箭矢，按 '+Bind.of('skill1')+' 召回。绿色数字表示可召回的箭数。',how:'第 1 格固定为万箭归宗。选择下方搭配可重新开始。',loadout});
      };
      const pairs=[[1],[2],[3],[1,2],[1,3],[2,3]];
      top+=row('技能演示',...buttons);
      top+=row('自由练习 · 固定万箭归宗',...pairs.map(ids=>{
        const slots=[0,...ids];
        return b(ids.map(i=>['','散射','贯星箭','箭阵'][i]).join(' ＋ '),S.loadout&&slots.join()===selected.join(),()=>choose(slots));
      }));
    }
    if(S.crypt)top+=Crypt.panel(b);
    if(S.court){
      const tip=S.from==='turn'?'循环播放砸塌庭院、坠入矿井和落地。按 T 从头重看。':
        S.from==='ram'?'大王连续冲两次。红色箭头出现时方向已锁定，向侧面躲开。':
        S.from==='fury'?'从 35% 生命开始。大王连续斜冲三次，每次都会重新瞄准。':
        S.from==='axe'?'飞斧沿弧线飞出，从另一侧绕回。去、回各能命中一次。':
        S.from==='quake'?'震荡波向外扩散，会震碎沿途的木箱。金色波峰靠近时跳起。':
        S.from==='spin'?`大王原地蓄力后旋转追击 ${KingSpin.turns} 圈（${Court.spinTime} 秒）。拉开距离，等它收斧再反击。`:
        S.from==='collapse'?'从 70% 生命开始。小碎石不会伤人，橙圈内的大块落石会造成伤害。':
        S.from==='combo'?'留意大王抬斧的动作。第二斧会重新转身，最后边转边追。':
        `${Bind.of('up')} / ${Bind.of('down')} 前后移动。木箱能打碎，支柱崩塌后躲开橙色落石圈。大王剩 35% 生命时狂暴。`;
      top+=`<section><h3>地下矿场 · 2.5D</h3><p>${tip}</p>${Court.buttons(b,S.from)}</section>`;
    }
    const e=$('studio'),at=e.scrollTop;e.innerHTML=top+row('开关',flip('god','无敌'),flip('still','敌人不动'),flip('free','无冷却'),flip('boxes','判定框'),this.demo?'':flip('again','打完自动重来'))+row('速度',...[[1,'正常'],[.5,'一半'],[.25,'四分之一']].map(([v,l])=>b(l,this.speed===v,()=>this.speed=v)))+`<section>${b('回满血',false,()=>{if(!P.dead)P.hp=ST.maxHp})}</section><section><div class="num" id="st_num"></div></section>${this.demo?'':`<section><div class="log">${this.results()}</div></section>`}`;e.scrollTop=at;
    // the keyboard stays with the hero: no button here ever takes it
    for(const x of e.querySelectorAll('[data-n]')){x.tabIndex=-1;x.onpointerdown=v=>v.preventDefault();x.onclick=()=>{Sound.start();acts[+x.dataset.n]();if(!Back.on)this.panel()}}this.say()}};
// a crowd of weak ones with clear jobs, until the chapter has its keep
const KEEP=[['skel','skel','skel','skel','skar'],['sksh','skel','skel','skel','skel','skar'],['sksh','sksh','skel','skel','skel','skel','skar','skar']];
