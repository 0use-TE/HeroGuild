// The studio: it sets up one fight or one demonstration in the real game (same rooms, waves, bosses, rules) and never touches the save. What to set up is chosen on the pages of systems/backstage.js (game.html#dev); beside the picture stands one rail, the same for all of them.
// A fight goes by cfg, which is kept. A demonstration goes by what it is given: k charm (one trinket), skill (one thing a spirit does), tool, beast (one enemy), move (one blow of a boss), entry (how a boss arrives).
const Studio={on:/^#(dev|studio|test|items)\b/.test(location.hash),speed:1,over:0,stage:0,scene:{k:'level'},plan:null,bare:false,marks:[],log:[],KEY:'heroguild.trial',
  cfg:{what:'level',tomb:'mine',stage:0,i:0,set:-1,room:'',from:'',team:['sw','soldier'],gear:[],tool:'bomb',hp:100,rank:-1,meal:false,card:'',gold:0,brew:{},god:false,free:false,still:false,boxes:false,again:false},
  /** the switches of a demonstration are its own, so that looking something up never changes the next fight */
  quick:{god:false,free:false,still:false,boxes:false},
  previewLight:3,
  PLAIN:{team:['soldier','sw'],gear:[],tool:'bomb',hp:100,rank:0,meal:false,card:'',gold:0,brew:{}},
  // Unreleased tomb rooms are playable only from a local file, loopback or a private LAN.
  tombPreview:location.protocol==='file:'||/^(?:localhost|\[::1\]|0\.0\.0\.0|(?:127|10)\.\d+\.\d+\.\d+|(?:192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d+\.\d+)$/.test(location.hostname),
  FIGHTS:['level','tomb','keep','whole'],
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
  name(){const S=this.scene,C=this.cfg;return S.title||(S.k==='whole'?`第${'一二三四五六'[C.stage]}章整章`:S.k==='keep'?'残堡混战':`${this.code(C.stage,C.i)} ${this.called(C.stage,C.i)}`.trim()+({half:'（半血）',raged:'（第二阶段）'}[S.from]||''))},
  // ---- setting up
  open(){Save.write=()=>{};try{Object.assign(this.cfg,JSON.parse(localStorage.getItem(this.KEY)||'{}'))}catch{}const C=this.cfg;
    // Restore the loadout, but discard a room from a hidden chapter.
    if(!this.chapters[C.stage]?.path[C.i]){
      Object.assign(C,{stage:0,i:0,set:-1,room:'',from:''});
      if(C.what==='whole')C.what='level';
    }
    if(!this.tombPreview&&C.what==='tomb')Object.assign(C,{what:'level',stage:0,i:0,set:-1,room:'',from:''});
    if(!Tomb.PARTS.some(([id])=>id===C.tomb))C.tomb='mine';
    if(!this.FIGHTS.includes(C.what))C.what='level';C.gear=C.gear.filter(id=>ITEM(id)).slice(0,DATA.items.slots);if(!TOOL(C.tool))C.tool='bomb';if(C.team.some(id=>!OPEN().includes(id)))C.team=['sw','soldier'];
    Object.assign(Save.data,{seen:Object.keys(DATA.spirits.spirits),runs:1,wins:0,run:null});Back.route()},
  keep(){try{localStorage.setItem(this.KEY,JSON.stringify(this.cfg))}catch{}},
  /** the fight that has been put together on the first page */
  fight(){const C=this.cfg;if(C.what==='tomb')return Tomb.play(C.tomb);const boss=C.what==='level'&&this.path()[C.i].type==='boss';this.play({k:C.what,from:boss?C.from:''})},
  takeControl(){
    const S=this.scene,hero=S.k==='skill'&&S.page==='heroes';
    const foe=S.page==='foes'&&S.move;
    const court=S.court&&S.from&&S.from!=='raged';
    if(this.manual||Tarot.on||(!hero&&!foe&&!court&&!['tool','charm','card'].includes(S.k))||S.part==='practice')return;
    // Discard scripted presses before queuing the first real action. Keep the live fight.
    this.plan=null;
    for(const a in edge)delete edge[a];
    for(const a in held)held[a]=false;
    if(foe||court){
      // Keep active attacks and projectiles, but stop forcing the next move or looping the take.
      this.repeat=0;
      for(const f of W.foes)if(f.demoMove){delete f.demoMove;delete f.played}
      const boss=Game.boss;
      if(boss&&!P.dead&&Game.phase==='boss'){
        this.over=0;
        if(S.move==='call'&&S.id==='sking'&&boss.st?.n==='rest'){
          if(boss.st.t===60)boss.st.t=.5;
          if(boss.st.wait===60)boss.st.wait=.5
        }
        if(boss.previewTime&&boss.st?.wait===Infinity)boss.st.wait=.5
      }
      if(court){
        const from=boss?.raged?'raged':'';
        this.scene={...S,from};
        history.replaceState(null,'',from?'#dev/court':'#dev/court/full')
      }else{
        this.scene=Back.demos('foes').find(d=>d.id===S.id&&!d.move);
        this.quick.still=false;
        this.foeRoute(this.scene)
      }
    }else if(hero){
      if(['templar','wizard','lancer'].includes(S.id))this.quick.still=false;
      this.scene=Back.demos('heroes').find(d=>d.id===S.id&&d.part==='practice');
      history.replaceState(null,'','#dev/heroes/'+S.id+'/practice')
    }else{
      this.manual=true;
      this.quick.still=false;
      for(const f of W.foes){
        if(f.max===9999&&f.hp>0){
          f.max=f.d.hp;
          f.hp=Math.ceil(f.max*f.hp/9999)
        }
        if(f.freeze>90)f.freeze=0
      }
      if(S.k==='card')Tarot.fair();
      history.replaceState(null,'','#dev/'+S.page+'/'+S.id+'/play')
    }
    this.panel()
  },
  foeRoute(S){
    history.replaceState(null,'',['#dev/foes',S.id,S.k==='entry'?'play':S.move,S.from].filter(Boolean).join('/'))
  },
  play(S,manual=false){
    if(!this.tombPreview&&(S.tomb||S.crypt))return Back.open('fight');
    Input.clear();
    this.manual=manual;
    if(S.page==='heroes')Back.heroId=S.id;
    this.scene=S;this.bare=false;
    if(S.k==='tool'||S.k==='charm')history.replaceState(null,'','#dev/'+S.page+'/'+S.id+(this.manual?'/play':''));
    if(S.page==='foes')this.foeRoute(S);
    if(S.k==='skill'&&S.page==='heroes')history.replaceState(null,'','#dev/heroes/'+S.id+'/'+Back.heroKey(S));
    else if(S.page==='heroes')history.replaceState(null,'','#dev/heroes');
    if(this.demo)Object.assign(this.quick,{free:false,god:false,still:this.manual?false:S.k==='charm'?!BENCH[S.id]?.hurts:S.k==='tool'?!BENCH.tools[S.id].hurts:S.k==='card'?!Tarot.STAGE[S.id]?.hurts:S.k==='skill'&&S.part!=='practice'});Back.close();$('studio').hidden=!!this.folded;$('rail').hidden=!this.folded;UI.fit();this.start();this.panel()},
  /** he puts on what was chosen */
  dress(C,stage){Object.assign(Save.data,{team:[...C.team],brew:{...C.brew},rank:C.rank<0?stage:C.rank,tool:C.tool});this.stage=stage;Game.mode='run';Game.boss=null;Game.fresh();Game.god=this.sw.god;const R=Game.run;R.gear=[...C.gear];R.meal=C.meal;R.card=DATA.town.cards.find(c=>c.id===C.card);R.gold=C.gold;Tools.give(C.tool);refresh();P.hp=Math.max(1,Math.round(ST.maxHp*C.hp/100))},
  start(){const S=this.scene,C=this.cfg;if(Entry.on)Entry.off();UI.close();this.over=0;this.plan=null;this.marks=[];Game.stop=0;Object.assign(P,{dead:false,act:null,push:null,dash:null,stun:0,flash:0});View.reset();
    if(Game.boss?.drill)$('toast').classList.remove('on');
    this.wizardResult=null;
    Tarot.on=Tarot.mute=false;Tarot.say('');
    if(S.crypt)Crypt.start(C,S.crypt);
    else if(S.k==='card')Tarot.start(S);
    else if(S.tomb)Tomb.start(C,S.tomb);
    else if(S.court)Court.start(C,S.from);
    else if(S.k==='tune')Tuning.enter();
    else if(S.k==='level')this.enter(C,C.stage,C.i,S.from,{room:C.room||undefined,waves:this.path()[C.i].waves?.[C.set]});
    else if(S.k==='whole'){this.dress({...C,team:['sw']},C.stage);Game.run.idx=-1;Game.next('gear')}
    else if(S.k==='keep'){this.dress(C,0);Game.run.idx=5;Game.begin({type:'fight',rooms:['keep'],waves:[KEEP]},{mirror:false})}
    else if(S.k==='beast')this.duel(this.PLAIN,S.id);
    else if(S.k==='move'||S.k==='entry'){
      this.enter(this.PLAIN,...this.met(S.id)[0],S.from);
      if(S.k==='move')this.setupMove(S);
    }
    else if(S.k==='skill'&&S.part==='practice'){
      const drill=BENCH.practice(S.id),king=BENCH.kingDrill;
      if(king.target){
        this.dress({...this.PLAIN,team:drill.team},0);
        this.practiceKing(king.target,king.life)
      }else this.bench({...drill,room:'rest',startX:132});
    }
    else if(S.k==='skill'&&['archer','templar','wizard','lancer'].includes(S.id)){
      const test=BENCH[S.id](S.part);
      this.bench({room:'rest',startX:132,...test});
      if(S.id==='templar'){
        if(S.part===0)startAttack(W.foes[0]);
        if(S.part===1||S.part===2)P.spirit().light=this.previewLight
      }
      Game.run.tool=null;refresh();
    }
    else if(this.manual&&['charm','tool'].includes(S.k)){
      const hp=FOE('goblin').hp;
      this.bench({tool:S.k==='tool'?S.id:'bomb',gear:S.k==='charm'&&!this.bare?[S.id]:[],
        foes:[[52,hp],[82,hp],[116,hp]],...(S.k==='tool'&&BENCH.tools[S.id].practice),do:[]});
      this.plan=null;
    }
    else this.bench(S.k==='charm'?{...(BENCH[S.id]||BENCH.statDemo),gear:this.bare?[]:[S.id]}:S.k==='tool'?{...BENCH.tools[S.id],tool:S.id}:BENCH.part(S.id,S.part));
    // This ledge belongs to the hero practice room, never the campaign's rest stop.
    if(S.k==='skill'&&W.room==='rest'){
      const ledge={x:160,y:114,w:80,draw(){drawPracticePlatform(this.x,this.y)}};
      W.plats.push(ledge);W.things.push(ledge)
    }
    if(S.k==='tool'&&this.testSalvage){Object.assign(Game.run,this.testSalvage);refresh()}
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
  bench(C){this.dress({...this.PLAIN,...C.team&&{team:C.team},...C.gear&&{gear:C.gear},...C.tool&&{tool:C.tool}},0);Game.run.idx=0;Game.begin({type:'fight',rooms:[C.room||'farm'],waves:[[['goblin']]]},{mirror:false});BENCH.set(C.foes,C);if(C.life)P.hp=Math.round(ST.maxHp*C.life);if(C.luck)Game.run.luck=C.luck;this.plan=C.do.map(([t,a,hold,when])=>({t,a,hold,when}))},
  // Both Dev practice panels use the real boss room, with no entrance or phase transition.
  practiceKing(target,life=1){
    const [stage,i]=this.met('sking')[0];
    Game.run.idx=i;
    Game.begin(this.path(stage)[i],{skipEntry:true});
    Object.assign(P,{step:0,comboT:0,air2:null,hunt:null,core:0,bolts:0,beats:0});
    const boss=Game.boss;
    boss.max*=life||1;
    boss.hp=boss.max;
    boss.born=1.1;
    boss.heart=true;
    if(target==='sking2')this.late('raged');
    else View.armed=false;
    boss.drill={title:BENCH.kingTitle(target),hp:boss.hp,life};
    // Stop exactly at the boundary, even on a lethal hit or a multi-hit skill.
    if(target==='sking1')boss.hpGate=Math.ceil(boss.max/2);
    else if(!life)boss.hpGate=1;
  },
  kingHint(){
    const b=Game.boss;
    if(!b?.drill)return '';
    const controls=View.on?`用 ${esc(Bind.of('up'))} / ${esc(Bind.of('down'))} 前后移动`:'横版战斗，练到半血';
    return controls+(b.drill.life?'，结束后重练本阶段。':'，首领生命会自动恢复。')
  },
  stepKingDrill(b){
    if(!b.hpGate||b.hp>b.hpGate)return;
    if(!b.drill.life){
      b.hp=b.drill.hp;
      return
    }
    P.inv=2;
    W.shots=[];
    UI.toast('一阶段完成，准备再来');
    this.end(true)
  },
  /** the boss of this room, but from half his life or from his second phase */
  late(from){const b=Game.boss;if(b.court&&!this.scene.court&&from==='raged'){b.raged=true;b.max=b.hp=Math.round(b.max*b.d.revive);Court.open(b);View.k=1;return}if(from==='half'||b.id==='sking'||b.id==='wking')b.hp=Math.round(b.max*.5);if(b.id==='wking'&&from==='raged'){b.raged=true;P.dz=40;b.dz=24;View.open();View.k=1;return}if(b.id==='sking'&&from==='raged'){b.hp--;b.phase=1;P.dz=40;b.dz=24;View.open();View.k=1}else if(from==='half');else Object.assign(b,{raged:true,max:Math.round(b.max*b.d.revive),hp:Math.round(b.max*b.d.revive),st:{n:'rest',t:.9,last:'crown'}})},
  // ---- the end of it
  /** true: the studio has taken note, the game need not go on to doors, rewards or the summary */
  end(win){if(!this.on)return false;if(this.scene.k==='card'){if(win)return true;Tarot.fell=true}if(this.scene.k==='whole'&&win&&Game.run.idx<STAGE().path.length-1)return false;if(this.over)return true;if(this.scene.tomb&&!win){Game.phase='dead';this.over=1.6;UI.toast('倒下了，从这里再来');return true}Game.phase=win?'done':'dead';this.over=this.scene.move==='spore'?3.25:this.demo?1.4:1.8;if(this.demo)return true;
    const s=Game.stat;this.log.unshift({win,name:this.name(),t:Game.run.time.toFixed(1),hurt:s.hurt||0,swaps:s.swaps||0,breaks:s.breaks||0,hp:Math.max(0,Math.ceil(P.hp))});this.log.length=Math.min(5,this.log.length);if(win)Sound.fx('win');else UI.toast('倒下了');this.panel();return true},
  /** walking out of a market ends the test of it: true if that is what happened */
  leave(){return this.on&&this.scene.k==='level'&&this.end(true)},
  step(dt){if(!this.on)return;
    if(this.scene.crypt&&!this.over)Crypt.step(dt);
    if(this.scene.k==='card'&&!this.over)Tarot.tick(dt);
    if(this.scene.tomb&&!this.over)Tomb.step(dt);
    if(this.scene.court&&this.scene.from==='turn')Court.preview(dt);
    if(!this.over&&this.scene.k==='beast'&&this.scene.move)this.nextTake(dt);
    if(!this.over&&this.scene.k==='move')this.moveStep();
    if(this.plan){for(const q of[...this.plan])if((q.t-=dt)<=0&&(!q.when||q.when())){q.on=true;if(q.up)Input.release(q.up);else{Input.press(q.a);if(q.hold)this.plan.push({t:q.hold,up:q.a});else Input.release(q.a)}}this.plan=this.plan.filter(q=>!q.on)}
    if(this.scene.k==='skill'&&['wizard','lancer'].includes(this.scene.id)&&this.scene.part!=='practice'&&!this.over&&W.t>(BENCH.o?.demoTime??4.3))this.over=.5;
    const drill=Game.boss?.drill;
    if(drill&&!this.over&&Game.phase==='boss')this.stepKingDrill(Game.boss);
    const endless=!drill&&this.scene.k==='skill'&&this.scene.part==='practice'&&BENCH.o.endless;
    if(!this.over&&(endless||this.scene.k==='charm'&&!this.manual))BENCH.step(dt);
    this.marks=this.marks.filter(m=>(m.t-=dt)>0);if(this.sw.free){
      P.swapCd=0;
      for(const timers of P.cds)timers?.fill(0);
      if(Game.run.tool)Game.run.tool.cd=0
    }
    if(this.over>0&&(this.over-=dt)<=0){this.over=0;if(this.scene.tomb&&P.dead)return Tomb.again();if(this.demo||this.cfg.again)this.start();else return Back.open('fight')}if((this.tick=(this.tick||0)+dt)>.2){this.tick=0;this.say()}},
  draw(){if(!this.on||!this.sw.boxes)return;const box=(b,c)=>{const[x,y,X,Y]=b.map(Math.round);g.fillStyle=c;g.fillRect(x,y,X-x,1);g.fillRect(x,Y,X-x,1);g.fillRect(x,y,1,Y-y);g.fillRect(X,y,1,Y-y+1)};box(P.box(),'#60a8ff');for(const e of W.foes)if(e.hp>0)box(boxOf(e,e.d.body),'#ffd860');for(const s of W.shots){if(SHOT[s.kind])box(shotBox(s),s.team==='hero'?'#7cf0a0':'#ff6060')}for(const m of this.marks)box(m.b,m.c)},
  // ---- the rail
  fold(){this.folded=!this.folded;$('studio').hidden=this.folded;$('rail').hidden=!this.folded;UI.fit()},
  // Read the actual summons, including reversed casts and taking over a demo.
  wizardHint(){
    if(P.spirit()?.id!=='wizard')return [P.swapCd>0?'换人冷却中，稍后切回法师。':`按 ${Bind.of('swap')} 换回法师，冰冻周围的小怪。`];
    const c=Wizard.core(),m=Wizard.mirror(),cd=P.cds[P.cur]||[];
    const meteor=W.zones.find(z=>z.wizard==='meteor'&&z.kind!=='small');
    if(meteor)this.wizardResult={form:meteor.form,until:W.t+1.6};
    if(!c&&!m&&this.wizardResult?.until>W.t){
      const {form}=this.wizardResult;
      if(form==='apocalypse')return ['星界毁灭施放成功！巨陨石落下后还有一道冲击波。'];
      return [`放出了${Wizard.names[form]}。下次等星核与幻影连成光束，再按 ${Bind.of('skill3')}。`]
    }
    const remaining=Math.min(c?c.life-c.t:Infinity,m?m.life-m.t:Infinity);
    const wait=Math.max(0,c?0:cd[0]||0,m?0:cd[1]||0,cd[2]||0);
    if(wait>0&&(!c&&!m||wait>=remaining)){
      const reset=Math.ceil(Math.max(...cd));
      return [`按住 ${Bind.of('attack')} 连射，${reset} 秒后再练整套。开启「无冷却」也能直接再练。`]
    }
    if(wait>0)return [`技能还在冷却，再等 ${Math.ceil(wait)} 秒。`];
    if(!c&&!m)return [`面向敌人按 ${Bind.of('skill1')} 聚怪，再用闪现留下幻影。3 秒内完成三步。`,'skill1'];
    const left=`还剩 ${(Math.ceil(remaining*10)/10).toFixed(1)} 秒`;
    if(c&&m)return [`快按 ${Bind.of('skill3')}！紫金图标已亮，释放星界毁灭。${left}`,'skill3'];
    if(c)return [`按 ${Bind.of('skill2')} 闪现，让幻影与星核连成光束。星核${left}`,'skill2'];
    return [`按 ${Bind.of('skill1')} 投出星核，与幻影连成光束。幻影${left}`,'skill1']
  },
  lancerHint(){
    const {ratio,full,burst,idle,haste}=Lancer.ready(),cd=P.cds[P.cur]||[];
    const time=s=>(Math.ceil(s*10-1e-8)/10).toFixed(1)+'秒';
    const {runSeconds,rallyRate,rallySeconds,speedBonus}=Lancer.valor;
    const states=[full?'满战意':('战意 '+Math.min(99,Math.floor(ratio*100+1e-8))+'%')];
    if(ratio>0)states.push('移速 +'+Math.round(ratio*speedBonus*100)+'%');
    if(burst>0)states.push('号令 '+time(burst));
    if(haste>0)states.push('升龙挑加速 '+time(haste));
    if(ratio>0&&idle>.8)states.push('衰减中');
    const next=(text,k)=>[states.join('　')+'\n'+text,k];
    const key=a=>Bind.of(a);
    if(P.act?.def.icon==='cavalry')return next(`带队冲锋！${rallySeconds} 秒内蓄战意和一、二技能冷却恢复速度翻倍。`);
    if(P.dash)return next(`冲撞扣 ${Lancer.ramCostText} 战意，跑动可补回。冲撞期间会受伤。`);
    if(!P.on&&!P.plungeUsed)
      return next(key('down')+'+'+key('attack')+(full?' 扩大落地震击范围。':' 落地震击两侧。'));
    if(!full){
      if(idle>.8)return next('按 '+key('left')+' 或 '+key('right')+' 跑动，遇墙转身。');
      const seconds=(1-ratio)*runSeconds;
      return next(burst>0?'继续跑，约 '+time(seconds-Math.min(burst,seconds/rallyRate)*(rallyRate-1))+' 蓄满。':'跑动撞飞小怪，强化出招留半条战意。')
    }
    if(burst<=0&&!(cd[2]>0))return next('按 '+key('skill3')+' 带队冲锋，再跑约 '+time(runSeconds/2/rallyRate)+' 蓄满。','skill3');
    if(!(cd[0]>0))return next('按 '+key('skill1')+' 冲锋重劈，转身继续跑。','skill1');
    return next('按 '+key('attack')+' 挺枪突进，推开敌人。','attack')
  },
  lancerButtons(S,list,b){
    const find=part=>list.find(d=>d.part===part);
    const show=(d,label)=>b(label,Back.same(d,S),Back.show(d),'',d.title);
    const row=(label,boost)=>`<div class="lanceRow"><b>${label}</b>${['combo','plunge',0,1,2].map(part=>{
      const base=find(part),d=boost?find(base.enhanced):base;
      const keys=part==='plunge'?base.keys.slice(1):base.keys;
      return show(d,keys.map(k=>esc(Bind.of(k))).join('+'))
    }).join('')}</div>`;
    return show(find('chain'),'完整连招')+row('普通演示',false)+row('满战意',true)+
      ['dash','swap'].map(part=>{
        const d=find(part);return show(d,esc(Bind.of(part))+' · '+d.title)
      }).join('')
  },
  heroCoach(S,list){
    if(S.part==='practice'){
      const combo=list.find(d=>d.part===(S.id==='lancer'?'chain':'apocalypse'));
      return `<div class="wizardCoach"><b>${combo.title}</b>　${Back.guideKeys(combo)}
        <div id="st_${S.id}"></div></div>`
    }
    return `<div class="wizardCoach"><b>自动演示</b>　${Back.guideKeys(S)}
      <div>${S.desc}</div><span>${S.how?S.how+' · ':''}按移动键接手练习</span></div>`
  },
  say(){
    if(this.scene.k==='tune')return Tuning.readout();
    const lancer=this.scene.id==='lancer',hint=$(lancer?'st_lancer':'st_wizard');
    if(hint&&this.scene.part==='practice'&&(lancer||this.scene.id==='wizard')){
      const visible=!lancer||P.spirit()?.id==='lancer';
      hint.parentElement.hidden=!visible;
      const [message,next]=!visible?['']:lancer?this.lancerHint():this.wizardHint();
      if(hint.textContent!==message)hint.textContent=message;
      for(const k of hint.parentElement.querySelectorAll('kbd'))k.toggleAttribute('data-next',k.dataset.action===next)
    }
    const hp=$('st_tool_hp');
    if(hp)hp.textContent='生命 '+Math.ceil(P.hp)+'/'+ST.maxHp+'　分解累计 +'+Game.run.toolHp;
    const meter=$('st_shield'),foe=W.foes[0];
    if(meter&&foe?.d.shield){
      const n=Feel.shieldLeft(foe);
      meter.textContent='盾牌 '+n+'/'+foe.d.shield+(n===0?'　已破盾':n<=foe.d.shield/2?'　已开裂':'');
    }
    const s=Game.stat,t=Game.run.time,e=$('st_num');if(e)e.innerHTML=[['用时',t.toFixed(1)+' 秒'],['每秒伤害',t>.5?Math.round(s.dmg/t):0],['受到伤害',s.hurt||0],['换人',s.swaps||0],['击破',s.breaks||0],['敌人',W.foes.filter(f=>f.hp>0).length]].map(([a,b])=>`<div>${a}<b>${b}</b></div>`).join('')},
  results(){return this.log.map(l=>`<p class="${l.win?'win':'lose'}">${l.win?'胜':'负'}　${l.name}　${l.t} 秒　受伤 ${l.hurt}　剩 ${l.hp}　换人 ${l.swaps}　击破 ${l.breaks}</p>`).join('')},
  demoPanel(S,b){
    const demos=Back.demos(S.page),foes=S.page==='foes',hero=S.page==='heroes';
    const list=foes||hero?demos.filter(d=>d.id===S.id):demos;
    const i=list.findIndex(d=>Back.same(d,S));
    const step=n=>{const d=list[(i+n+list.length)%list.length];return b(n<0?'← '+d.title:d.title+' →',false,Back.show(d))};
    const nav=foes?Back.foeNav(demos,S,b):list.length>1&&i>=0?step(-1)+step(1):'';
    const free=list.find(d=>hero?d.part==='practice':foes&&!d.move);
    const practice=free?b(foes?'自由对战':free.title,Back.same(free,S),Back.show(free)):'';
    const shield=S.k==='beast'&&FOE(S.id).shield?'<div id="st_shield"></div>':'';
    const skills=hero&&S.id==='lancer'?this.lancerButtons(S,list,b):hero?list.filter(d=>d!==free).map(d=>{
      const prefix=typeof d.part==='number'?Bind.of('skill'+(d.part+1)):d.part==='swap'?'上场':
        S.id==='wizard'&&d.part==='plunge'?esc(Bind.of('down'))+'+'+esc(Bind.of('attack')):'';
      return b((prefix?prefix+' · ':'')+d.title,Back.same(d,S),Back.show(d))
    }).join(''):'';
    return `<section class="labNav">${b('返回图鉴 Esc',false,()=>Back.open(),'go')}${b('收起 Tab',false,()=>this.fold())}${nav}</section>
      <div class="labInfo"><div class="shown">${S.pic}<div><b>${S.title}</b><br>${S.sub||''}${shield}</div></div>
      ${hero&&(S.id==='wizard'||S.id==='lancer')?this.heroCoach(S,list):`<div class="demoText">${S.desc||''}${S.how?`<div>${S.how}</div>`:''}</div>`}
      <section>${practice}${b('重来 T',false,()=>this.start())}${skills}</section></div>
      ${foes?`<section class="moveList">${Back.foeButtons(list,b,S)}</section>`:''}`
  },
  gearPanel(S,b){
    const L=Back.demos(S.page),i=L.findIndex(d=>d.id===S.id),tool=S.k==='tool';
    const step=n=>{const d=L[(i+n+L.length)%L.length];return b(n<0?'← '+d.title:d.title+' →',false,()=>this.play(d,this.manual))};
    const mode=(name,m)=>b(name,this.manual===m,()=>this.play(S,m));
    const compare=()=>{this.bare=!this.bare;
      if(this.manual){Game.run.gear=this.bare?[]:[S.id];refresh()}
      else this.start()
    };
    const info=tool?devToolDetails(TOOL(S.id),true).split('\n').slice(1):[S.desc];
    return `<section class="labNav">${b('返回图鉴 Esc',false,()=>Back.open(),'go')}${b('收起 Tab',false,()=>this.fold())}${step(-1)}${step(1)}</section>
      <div class="labInfo"><div class="shown">${S.pic}<div><b>${S.title}</b><br>${S.sub}</div></div>
      <div class="gearStats">${info.map(x=>`<span>${esc(x)}</span>`).join('')}</div>
      <section>${mode('自动演示',false)}${mode('亲自试玩',true)}${b('重来 T',false,()=>this.start())}
      ${tool?'':b(this.bare?'重新佩戴':'摘下对比',this.bare,compare)}
      <span>${this.manual?(tool?Bind.of('tool')+' 使用道具':'手动战斗 · '+(this.bare?'已摘下':'已佩戴')):S.how||((this.bare?'已摘下':'已佩戴')+' · '+BENCH.statComparison(S.id))}</span></section></div>`;
  },
  panel(){$('studio').toggleAttribute('data-lab',this.scene.k!=='tune');if(this.scene.k==='tune')return Tuning.render();const S=this.scene,W_=this.sw,acts=[],b=(label,on,fn,cls='',tip='')=>`<button type="button" data-n="${acts.push(fn)-1}" class="${on?'on ':''}${cls}"${tip?` title="${esc(tip)}"`:''}>${label}</button>`,flip=(k,n)=>b(n,W_[k],()=>{W_[k]=!W_[k];if(k==='god')Game.god=W_.god;if(!this.demo)this.keep()}),row=(h,...x)=>`<section><h3>${h}</h3>${x.join('')}</section>`;
    const gear=S.k==='charm'||S.k==='tool';
    let top;
    if(this.demo)top=gear?this.gearPanel(S,b):this.demoPanel(S,b);
    else top=`<section class="labNav">${b('返回后台',false,()=>Back.open('fight'),'go')}${b('收起 Tab',false,()=>this.fold())}
      <b>${this.name()}</b>${b('重来 T',false,()=>this.start())}</section>`;
    if(S.k==='tool'){
      const D=TOOL(S.id);
      top+=row('测试',b('立即使用',false,()=>{
        this.takeControl();Game.run.tool.cd=0;Tools.use()
      }),b('生命减半',false,()=>{if(!P.dead)P.hp=Math.ceil(ST.maxHp/2)}),
      Tools.canSalvage(D)?b('分解副本 + '+Tools.value(D),false,()=>{
        if(P.dead||!Tools.canSalvage(D))return;
        Tools.put(S.id,P.x).alt();
        this.testSalvage={toolHp:Game.run.toolHp,toolGrade:Game.run.toolGrade}
      }):`<button disabled>${Tools.salvageHint()}</button>`,b('重置分解',false,()=>{
        this.testSalvage=null;Game.run.toolGrade=-1;Game.run.toolHp=0;refresh()
      }),'<span id="st_tool_hp"></span>')
    }
    if(S.k==='skill'&&S.part==='practice'){
      if(S.id==='lancer'){
        top+='<section class="valorOptions"><h3>战意条样式</h3>'+valorBars.map(style=>
          b(valorBar(style)+style.name,style===Lancer.meterStyle,()=>{
            this.cfg.valorStyle=style.id;this.keep();
            if(P.spirit().id==='lancer'){
              const {ratio,full}=Lancer.ready();Lancer.meter(P,ratio,full)
            }
          })).join('')+'</section>'
      }
      if(W.room==='rest')top+=`<section>按 ${esc(Bind.of('right'))} + ${esc(Bind.of('jump'))} 跳上木台，${esc(Bind.of('down'))} + ${esc(Bind.of('jump'))} 跳下。</section>`;
      const D=BENCH.drillFor(S.id),king=BENCH.kingDrill;
      const boss=Game.boss?.drill;
      const targets=BENCH.DRILL.foe.map(([v,label])=>b(label,!boss&&D.foe===v,()=>{
        king.target='';D.foe=v;this.start()
      }));
      top+=row('敌人',...targets);
      top+=row(FOE('sking').name,...Object.entries(BENCH.kingTargets).map(([v,label])=>b(label,!!boss&&king.target===v,()=>{
        king.target=v;this.start()
      })));
      if(boss)top+=`<section class="kingHint">${this.kingHint()}</section>`;
      const settings=boss?king:D;
      for(const k of boss?['life']:['n','life'])
        top+=row(k==='n'?'数量':'生命',...BENCH.DRILL[k].map(([v,label])=>b(label,settings[k]===v,()=>{
          settings[k]=v;this.start()
        })))
    }
    if(S.k==='skill'&&S.id==='templar'&&(S.part===1||S.part===2)){
      top+=row('起始圣光',...[0,1,2,3].map(n=>b(n+' 层',this.previewLight===n,()=>{
        this.previewLight=n;this.start()
      })))
    }
    if(S.crypt)top+=Crypt.panel(b);
    if(S.k==='card')top+=Tarot.panel(b);
    if(S.tomb)top+=Tomb.panel(b);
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
    const e=$('studio'),at=e.scrollTop;e.innerHTML=top+'<div class="labControls">'+row('开关',flip('god','无敌'),flip('still','敌人不动'),flip('free','无冷却'),flip('boxes','判定框'),this.demo?'':flip('again','打完自动重来'))+row('速度',...[[1,'正常'],[.5,'一半'],[.25,'四分之一']].map(([v,l])=>b(l,this.speed===v,()=>this.speed=v)),b('回满血',false,()=>{if(!P.dead)P.hp=ST.maxHp}))+`</div><section><div class="num" id="st_num"></div></section>${this.demo?'':`<section><div class="log">${this.results()}</div></section>`}`;e.scrollTop=at;
    // the keyboard stays with the hero: no button here ever takes it
    for(const x of e.querySelectorAll('[data-n]')){x.tabIndex=-1;x.onpointerdown=v=>v.preventDefault();x.onclick=()=>{Sound.start();acts[+x.dataset.n]();if(!Back.on)this.panel()}}this.say()}};
// a crowd of weak ones with clear jobs, until the chapter has its keep
const KEEP=[['skel','skel','skel','skel','skar'],['sksh','skel','skel','skel','skel','skar'],['sksh','sksh','skel','skel','skel','skel','skar','skar']];
