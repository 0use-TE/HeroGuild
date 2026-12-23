// The studio: open game.html#studio to go straight into any fight. It drives the real game (same rooms, waves, bosses, rules) and never touches the save.
const Studio={on:location.hash==='#studio',speed:1,still:false,boxes:false,free:false,god:false,half:false,again:true,marks:[],log:[],over:0,fps:60,
  team:['soldier','sw'],gear:[],tool:'bomb',scene:{k:'boss',i:3},room:'',set:0,
  // ---- what the rest of the game asks for
  /** the space left for the picture: the panel goes beside it on a wide window, under it on a tall one */
  area(){if(!this.on)return[innerWidth,innerHeight];const wide=innerWidth>innerHeight*1.25,s=$('studio');s.className=wide?'side':'under';if(wide){s.style.width='320px';s.style.height='';return[innerWidth-320,innerHeight]}const h=Math.min(Math.round(innerWidth*9/16),Math.round(innerHeight*.55));s.style.width='';s.style.height=innerHeight-h+'px';return[innerWidth,h]},
  key(e){if(!this.on||UI.modal||e.code!=='KeyT'&&e.code!=='KeyV')return false;if(e.code==='KeyV'){if(!e.repeat)this.tilt();return true}if(!e.repeat)this.start();return true},
  /** V: tilt the camera by hand, whenever the slime king's field is on */
  tilt(){if(W.room!=='slime'||Game.phase!=='boss')return UI.no('先选「视角样板」');View.on?View.close():View.open()},
  mark(b,c){if(this.on&&this.boxes)this.marks.push({b,c,t:.18})},
  // ---- a fight
  open(){Save.write=()=>{};Object.assign(Save.data,{seen:Object.keys(DATA.spirits.spirits),runs:0,wins:0,rank:0});this.speed=1;$('studio').hidden=false;UI.fit();this.start();this.panel()},
  nodes(){return STAGE().path.map((n,i)=>({n,i}))},
  start(){const S=this.scene,path=STAGE().path;UI.close();Save.data.team=[...this.team];Game.mode='run';Game.fresh();Game.god=this.god;Object.assign(P,{dead:false,act:null,push:null,dash:null,stun:0,flash:0});Game.run.gear=this.gear.slice(0,DATA.items.slots);Tools.give(this.tool);refresh();P.hp=ST.maxHp;this.over=0;this.marks=[];View.reset(S.k==='view');
    if(S.k==='whole'){Game.run.idx=-1;Game.next('stone')}
    else if(S.k==='keep'){Game.run.idx=5;Game.begin({type:'fight',rooms:['keep'],waves:[KEEP]},{room:'keep',waves:KEEP,mirror:false})}
    else if(S.k==='foe'){Game.run.idx=0;Game.begin({type:'fight',rooms:['farm'],waves:[[[S.id]]]},{room:this.room||(FOE(S.id).bony?'keep':'farm'),mirror:false})}
    else{Game.run.idx=S.i;const N=path[S.i];Game.begin(N,N.type==='fight'?{room:this.room||undefined,waves:N.waves[this.set]}:{});if(S.k==='view'){const b=Game.boss;b.hp=Math.round(b.max*(S.now?.5:.62));b.phase=1;if(S.now){P.dz=40;b.dz=24;View.open();View.k=1}}else if(this.half&&Game.boss){Game.boss.hp=Math.round(Game.boss.max*.5)}}
    this.say()},
  /** true: the studio has taken note, the game need not go on to doors, rewards or the summary */
  end(win){if(!this.on)return false;const whole=this.scene.k==='whole';if(whole&&win&&Game.run.idx<STAGE().path.length-1)return false;if(this.over)return true;Game.phase=win?'done':'dead';this.over=1.6;const R=Game.run,s=Game.stat;this.log.unshift({win,name:this.name(),t:R.time.toFixed(1),hurt:s.hurt||0,swaps:s.swaps||0,breaks:s.breaks||0});this.log.length=Math.min(5,this.log.length);UI.toast(win?'打赢了':'倒下了');if(win)Sound.fx('win');this.say();return true},
  name(){const S=this.scene;return S.k==='whole'?'整关':S.k==='keep'?'残堡混战':S.k==='foe'?FOE(S.id).name:S.k==='view'?'史莱姆王·变视角':S.k==='boss'?FOE(STAGE().path[S.i].boss).name:`第 ${this.nodes().filter(o=>o.n.type==='fight').findIndex(o=>o.i===S.i)+1} 战`},
  /** do skill i of whoever is out front, on a goblin who stands still and cannot fall */
  show(i){if(this.scene.k!=='foe'||this.scene.id!=='goblin'||P.dead||this.over){this.scene={k:'foe',id:'goblin'};this.start()}this.still=true;const s=SP(P.spirit().id).skills[i],flat=x=>{const y=W.groundAt(x-45);for(let i=-45;i<=130;i+=5)if(W.groundAt(x+i)!==y)return false;return true},x=[...Array(50)].map((_,i)=>55+i*5).find(flat)||130;endAct();Object.assign(P,{x,y:W.groundAt(x),dir:1,push:null,dash:null,chain:null,blade:null,cds:[],step:0});Game.phase='fight';Game.pause=0;Game.waves=[];W.foes=[];const f=spawn('goblin',x+(s.reach||30),W.groundAt(x+(s.reach||30)));f.born=1;f.hp=f.max=9999;f.dir=-1;
    this.plan=[.5,...(s.chain||s.recall&&[0]||[]).map((_,i)=>(s.recall?1.9:1.05)+i*.5)].map(t=>({t,a:'skill'+(i+1)}))},
  step(dt){if(!this.on)return;if(this.plan){for(const q of this.plan)if((q.t-=dt)<=0&&!q.on){q.on=true;Input.press(q.a);Input.release(q.a)}this.plan=this.plan.filter(q=>!q.on)}this.marks=this.marks.filter(m=>(m.t-=dt)>0);if(this.free){P.swapCd=0;P.cds=[];if(Game.run.tool)Game.run.tool.cd=0}if(this.over>0&&(this.over-=dt)<=0){this.over=0;if(this.again)this.start();else this.over=1e9}if((this.tick=(this.tick||0)+dt)>.2){this.tick=0;this.say()}},
  draw(){if(!this.on||!this.boxes)return;const box=(b,c)=>{const[x,y,X,Y]=b.map(Math.round);g.fillStyle=c;g.fillRect(x,y,X-x,1);g.fillRect(x,Y,X-x,1);g.fillRect(x,y,1,Y-y);g.fillRect(X,y,1,Y-y+1)};box(P.box(),'#60a8ff');for(const e of W.foes)if(e.hp>0)box(boxOf(e,e.d.body),'#ffd860');for(const s of W.shots){const b=SHOT[s.kind];box([s.x+b[0],s.y+b[1],s.x+b[2],s.y+b[3]],s.team==='hero'?'#7cf0a0':'#ff6060')}for(const m of this.marks)box(m.b,m.c)},
  // ---- the panel
  say(){const s=Game.stat,t=Game.run.time,e=$('st_num');if(!e)return;const N=[['用时',t.toFixed(1)+' 秒'],['每秒伤害',t>.5?Math.round(s.dmg/t):0],['受到伤害',s.hurt||0],['换人',s.swaps||0],['击破',s.breaks||0],['敌人',W.foes.filter(f=>f.hp>0).length]];e.innerHTML=N.map(([a,b])=>`<div>${a}<b>${b}</b></div>`).join('');$('st_log').innerHTML=this.log.map(l=>`<p class="${l.win?'win':'lose'}">${l.win?'胜':'负'}　${l.name}　${l.t} 秒　受伤 ${l.hurt}　换人 ${l.swaps}　击破 ${l.breaks}</p>`).join('')||'<p>打完一场，结果会记在这里</p>'},
  panel(){const S=this.scene,path=this.nodes(),fights=path.filter(o=>o.n.type==='fight'),bosses=path.filter(o=>o.n.type==='boss'),D=DATA.spirits.spirits,acts={};let n=0;
    const b=(label,on,fn,cls='')=>{const id='st_'+n++;acts[id]=fn;return`<button type="button" id="${id}" class="${on?'on ':''}${cls}">${label}</button>`},row=(h,...x)=>`<section><h3>${h}</h3>${x.join('')}</section>`,go=s=>()=>{this.scene=s;this.room='';this.set=0;this.start()},flip=(k,after)=>()=>{this[k]=!this[k];if(after)after()};
    const fight=S.k==='fight'&&path[S.i].n;
    $('studio').innerHTML='<section><div class="num" id="st_num"></div></section>'+row('看招式',...SP(P.spirit().id).skills.map((s,i)=>b(s.name,false,()=>this.show(i))))
      +row('首领',...bosses.map(o=>b(FOE(o.n.boss).name,S.k==='boss'&&S.i===o.i,go({k:'boss',i:o.i}))),b('从半血开始',this.half,flip('half',()=>S.k==='boss'&&this.start())))
      +row('视角样板',b('砸开地面（横版变 2.5D）',S.k==='view'&&!S.now,go({k:'view',i:bosses[0].i})),b('直接打 2.5D',S.k==='view'&&!!S.now,go({k:'view',i:bosses[0].i,now:true})),b('来回切视角（V）',false,()=>this.tilt()))
      +row('关卡',...fights.map((o,i)=>b(o.n.name||`第 ${i+1} 战`,S.k==='fight'&&S.i===o.i,go({k:'fight',i:o.i}))),b('残堡混战',S.k==='keep',go({k:'keep'})),b('结尾短片',false,()=>Finale.play(()=>this.start())),b('整关连打',S.k==='whole',go({k:'whole'})))
      +(fight?row('地图',b(fight.rooms.length>1?'随机':'换一张地图',fight.rooms.length>1&&!this.room,()=>{this.room='';this.start()}),...(fight.rooms.length>1?fight.rooms:[]).map(r=>b(r,this.room===r,()=>{this.room=r;this.start()})),...fight.waves.map((_,i)=>b('敌人 '+'甲乙丙丁'[i],this.set===i,()=>{this.set=i;this.start()}))):'')
      +row('单挑',...['slime','goblin','slinger','heavy','bat','skel','sksh','skar'].map(id=>b(FOE(id).name,S.k==='foe'&&S.id===id,go({k:'foe',id}))),b('再来一个',false,()=>{const id=S.k==='foe'?S.id:'goblin',x=clamp(P.x+P.dir*90,20,W.w-20);if(!this.over)spawn(id,x,W.groundAt(x)-(id==='bat'?60:0))}))
      +row('先出战',...OPEN().map(id=>b(D[id].name,this.team[0]===id,()=>{this.team=[id,this.team[1]===id?this.team[0]:this.team[1]];this.start()})),'<h3>　替补</h3>',...OPEN().map(id=>b(D[id].name,this.team[1]===id,()=>{this.team=[this.team[0]===id?this.team[1]:this.team[0],id];this.start()})))
      +row('饰品',...DATA.items.items.map(it=>`${b(`${art(`ic_${it.icon}_${it.tag}`)} ${it.name}`,this.gear.includes(it.id),()=>{const G=this.gear;if(G.includes(it.id))this.gear=G.filter(i=>i!==it.id);else if(G.length>=DATA.items.slots)return UI.no(`最多带 ${DATA.items.slots} 件`);else{G.push(it.id);UI.toast(it.name+'：'+it.desc)}Game.run.gear=[...this.gear];refresh()},'r')}`))
      +row('道具',...DATA.tools.tools.map(t=>b(`${art('tl_'+t.id)} ${t.name}`,this.tool===t.id,()=>{this.tool=t.id;Tools.give(t.id);UI.toast(t.name+'：'+t.desc)},'r')))
      +row('辅助',b('无敌',this.god,flip('god',()=>Game.god=this.god)),b('敌人不动',this.still,flip('still')),b('技能无冷却',this.free,flip('free')),b('显示判定框',this.boxes,flip('boxes')),b('打完自动重来',this.again,flip('again',()=>{if(this.again&&this.over>10)this.start()})))
      +row('速度',...[[1,'正常'],[.5,'一半'],[.25,'四分之一']].map(([v,l])=>b(l,this.speed===v,()=>this.speed=v)),b('回满血',false,()=>{if(!P.dead)P.hp=ST.maxHp}),b('重来（T）',false,()=>this.start(),'go'))
      +'<section><div class="log" id="st_log"></div></section>';
    for(const id in acts){const e=$(id);e.onpointerdown=v=>v.preventDefault();e.tabIndex=-1;e.onclick=()=>{Sound.start();const top=$('studio').scrollTop;acts[id]();this.panel();$('studio').scrollTop=top}}this.say()}};
// a crowd of weak ones with clear jobs, until the chapter has its keep
const KEEP=[['skel','skel','skel','skel','skar'],['sksh','skel','skel','skel','skel','skar'],['sksh','sksh','skel','skel','skel','skel','skar','skar']];
addEventListener('hashchange',()=>{if((location.hash==='#studio')!==Studio.on)location.reload()});
