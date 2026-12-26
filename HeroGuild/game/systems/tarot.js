// The fortune card he carries: drawing it in the tent, and the card that stands up behind him when it does something. What it does can be read on the page of the hero in the pause menu; nothing of it stays on the screen.
// In the tent in town he chooses one of three (tent); in the backstage (#dev/fortune) any of the twenty-two can be watched from the drawing to the fight.
const Tarot={
  on:false,real:false,T:0,t:0,C:0,
  // when each part of the drawing begins: the three are dealt, one is lifted, turned, held up, the tent opens onto the fight, the card flies to him
  AT:{deal:.35,lift:1.5,turn:2.15,rise:2.7,show:3.1,open:5.9,fly:6.35,end:7},
  SLOT:[36,124,212],
  /** the whole deck in its order: what the card stands for, the colour of its light */
  DECK:{fool:['什么都不怕的新旅程','gold'],magician:['意志与创造','red'],priestess:['直觉与秘密','blue'],empress:['丰收与照料','green'],emperor:['秩序与威严','red'],hierophant:['信仰与祝福','gold'],lovers:['相遇与选择','rose'],chariot:['一往无前','gold'],strength:['以柔克刚的勇气','red'],hermit:['独自寻找答案','blue'],wheel:['命运在转','violet'],
    justice:['公平与裁决','gold'],hanged:['换个角度看世界','blue'],death:['结束与新生','rose'],temperance:['调和与分寸','green'],devil:['欲望与束缚','red'],tower:['突然的崩塌','violet'],star:['希望','blue'],moon:['影子和幻觉','blue'],sun:['生命与喜悦','gold'],judgement:['醒来，再来一次','violet'],world:['圆满','green']},
  HUE:{gold:'#ffd070',rose:'#f0c0b8',blue:'#7cb8e8',red:'#f08058',green:'#88cc7c',violet:'#b090f0'},
  tone(id){return this.HUE[this.DECK[id][1]]},
  // what the wheel can stop at
  LUCK:[['攻击 +15%',{atk:.15}],['暴击率 +10%',{crit:.1}],['受到的伤害 -12%',{def:.12}],['移动速度 +12%',{speed:.12}],['技能冷却 -15%',{cd:.15}]],
  card:id=>DATA.town.cards.find(c=>c.id===id),
  /** `mute`: a demonstration shows how things are without the card */
  is(id){return !this.mute&&Game.run?.card?.id===id},
  /** a demonstration is running: no dice, so that two rounds can be compared */
  get even(){return this.demo&&!Studio.manual&&!!this.script},
  get demo(){return Studio.on&&Studio.scene.k==='card'},
  ids(){return Object.keys(this.DECK)},
  // ---- the demonstrations. Each is a script: `yield 1.5` waits so many seconds, `yield()=>...` until that is so (8 seconds at most). foes and the rest: see BENCH
  STAGE:{lovers:{foes:[[24],[36]],team:['sw','soldier']},fool:{foes:[[24,1],[34,1],[44,1]]},moon:{foes:[[86],[100]]},hierophant:{foes:[[24,1],[34,1]]},emperor:{foes:[[22]],hurts:true},tower:{foes:[[22],[-26]],hurts:true},judgement:{foes:[[22]],hurts:true,frail:true},justice:{foes:[[24]]},sun:{foes:[[24]]},chariot:{foes:[[150]]},magician:{foes:[[70],[84]]}},
  press(a,hold=.05){(Studio.plan||(Studio.plan=[])).push({t:0,a,hold})},
  off(v){this.mute=v;refresh();P.hp=ST.maxHp},
  *hits(a='attack',hold=.85,rest=.7){Object.assign(P,{x:132,vx:0,dir:1,step:0,comboT:0});const d=Game.stat.dmg;this.press(a,hold);yield hold+rest;return Game.stat.dmg-d},
  /** the same thing twice, without the card and with it. what: a script that gives back a number */
  *twice(what,tell){this.off(true);this.say('先看没有这张牌的时候');yield 1;const a=yield*what.call(this);yield .5;this.off(false);this.cue(this.now.id);this.say('现在算上这张牌，同样再来一次');yield 1.3;const b=yield*what.call(this);this.say(tell(a,b));yield 3.6},
  PLAY:{
    *fool(){this.say('生命上限少了 15，左下角的血条变短');yield 1.2;this.say('打倒敌人，看掉的金币');yield .2;this.press('attack',.8);yield 4;this.press('attack',.8);yield 3},
    *magician(){yield*this.twice(function*(){const T=Game.run.tool;T.cd=0;this.press('tool');yield()=>T.cd>0;const v=T.cd;yield 1.8;T.cd=0;return v},(a,b)=>`道具冷却：${a.toFixed(1)} 秒 → ${b.toFixed(1)} 秒`)},
    *priestess(){const L=[];yield*this.twice(function*(){P.cds=[];const s=yield*this.hits('skill3',.1,2),c=yield*this.hits();L.push(s,c);return s},()=>`技能 ${L[0]} → ${L[2]}，普攻 ${L[1]} → ${L[3]}`)},
    *empress(){yield*this.twice(function*(){P.hp=Math.round(ST.maxHp*.4);yield*this.heart(Heart.N);return this.got},(a,b)=>`一颗爱心：回 ${a} → 回 ${b}`)},
    *emperor(){yield*this.twice(function*(){P.inv=0;const h=Game.stat.hurt||0;yield()=>(Game.stat.hurt||0)>h;const v=Game.stat.hurt-h;P.inv=2;yield .8;return v},(a,b)=>`挨同样一下：掉 ${a} 血 → 掉 ${b} 血`)},
    *hierophant(){this.say('把这间房的敌人打完');yield .8;this.press('attack',.8);yield()=>!W.foes.some(f=>f.hp>0);P.hp=Math.round(ST.maxHp*.5);yield .5;const n=(Balance.current()?.clearHeal||0)+ST.clear;this.cue('hierophant');yield*this.heart(n);this.say(`清完房掉的爱心回了 ${this.got} 血，每间房都有`);yield 3.4},
    *lovers(){this.say('换人，头顶出现爱心');yield .8;this.press('swap');yield 1.15;const a=yield*this.hits('attack',.85,.5);this.say('等 3 秒过去，再打一次');yield()=>!(P.love>W.t);yield .6;const b=yield*this.hits('attack',.85,.5);this.say(`同一个英灵打一套：平时 ${b}，换人后 3 秒内 ${a}`);yield 3.6},
    *chariot(){yield*this.twice(function*(){P.x=132;const x=P.x;this.press('right',.7);yield .72;const v=Math.round(P.x-x);yield .8;P.x=132;P.dir=1;return v},(a,b)=>`跑同样的时间：${a} 步 → ${b} 步。换人也从 ${ST.base.swapTime} 秒变成 ${ST.base.swapTime-ST.swap} 秒`)},
    *strength(){yield*this.twice(this.hits,(a,b)=>`打一套：${a} → ${b}。代价是受到的伤害 +10%`)},
    *hermit(){yield*this.twice(function*(){P.cds=[];this.press('skill1');yield()=>P.cds[P.cur]?.[0]>0;const v=P.cds[P.cur][0];yield 1.6;return v},(a,b)=>`技能冷却：${a.toFixed(1)} 秒 → ${b.toFixed(1)} 秒。代价是走得慢一点`)},
    *wheel(){for(let i=0;i<3;i++){this.room(i*2);this.say(`第 ${i+1} 间房，命运之轮停在：${Game.run.turn.name}`);yield 1;yield*this.hits('attack',.85,.9)}this.say('每进一间新房重新转一次，这里连转三次给你看');yield 3},
    *justice(){const f=W.foes[0];f.hp=f.max=90;P.hp=ST.maxHp;this.say('这个敌人的血比你少');yield 1;const a=yield*this.hits();yield .5;f.hp=f.max=9999;this.say('现在换成血比你多的');yield 1.2;const b=yield*this.hits();this.say(`打一套：血比你少的 ${a}，血比你多的 ${b}`);yield 3.6},
    *hanged(){this.say('先满血打一套');yield .8;const a=yield*this.hits();P.hp=Math.round(ST.maxHp*.45);number(P.x,P.y-26,'生命不到一半','#ff7070');this.say('生命降到一半以下，再打一套');yield 1.3;const b=yield*this.hits();this.say(`打一套：平时 ${a}，生命低于一半 ${b}`);yield 3.6},
    *death(){this.say('暴击率 +14%，暴击时牌会站出来');yield 1.2;this.press('attack',3);yield 4;P.hp=Math.round(ST.maxHp*.5);this.say('代价：爱心只回一半');yield*this.heart(Heart.N);this.say(`爱心回了 ${this.got}，平时回 ${Math.round(Heart.N)}`);yield 3},
    *temperance(){yield*this.twice(this.hits,(a,b)=>`打一套：${a} → ${b}。受伤和技能冷却也各少 5%`)},
    *devil(){yield*this.twice(this.hits,(a,b)=>`打一套：${a} → ${b}。代价是生命上限 -30`)},
    *tower(){this.say('站着让敌人打一下');P.inv=0;const h=Game.stat.hurt||0;yield()=>(Game.stat.hurt||0)>h;this.say('一受伤，身边的敌人全被震开');yield 2.6;this.say('过 10 秒才能再震一次');yield 2.6},
    *star(){this.say('暴击率 +8%，暴击时牌会站出来');yield 1.2;this.press('attack',3);yield 4;this.say(`暴击率：${Math.round((ST.crit-.08)*100)}% → ${Math.round(ST.crit*100)}%`);yield 3},
    *moon(){this.say('先闪避一次');yield 1;this.press('dash');yield .35;this.say('头顶亮起月牙，下一击必定暴击');yield .95;this.press('attack');yield 2;this.say('没有闪避，就是普通的一击');yield .3;this.press('attack');yield 2},
    *sun(){this.cue('sun');this.say(`生命上限 ${ST.maxHp-12} → ${ST.maxHp}，左下角的血条变长`);yield 1.4;yield*this.hits();yield 2.4},
    *judgement(){P.hp=3;this.say('只剩一点血，让敌人打倒你');P.inv=0;yield()=>Game.run.judged;this.say(`站起来了，带着 ${P.hp} 点生命。一次出门只有一回`);P.inv=9;yield 3.8;BENCH.o.frail=false},
    *world(){this.say('还没打倒首领');yield .8;const a=yield*this.hits();yield .4;this.lord();yield .9;this.lord();this.say('假设已经打倒了两个首领');yield 1.3;const b=yield*this.hits();this.say(`打一套：${a} → ${b}，打倒的首领越多越高`);yield 3.6}
  },
  /** a heart falls beside him and comes to him; `got` is what it gave */
  *heart(n){this.got=null;Heart.drop(P.x-26,P.y-10,n,undefined,0,60);yield()=>this.got!==null;yield .7},
  start(S){const fell=this.fell;this.fell=false;if(!fell)Studio.manual=false;const c=this.card(S.id);this.now=c;this.blows=0;this.t=0;this.mute=false;this.cued=null;P.love=P.quake=0;history.replaceState(null,'','#dev/fortune/'+S.id);
    Studio.bench({foes:[[24],[36]],do:[],...this.STAGE[S.id],room:'rest',startX:132});Game.run.luck=-9;Studio.plan=[];this.script=this.PLAY[S.id].call(this);this.wait=0;if(Studio.manual){Studio.plan=null;this.fair()}
    P.moon=0;this.on=true;this.taken=false;this.T=fell?this.AT.open:0;this.say('')},
  // ---- the tent in town: three of the twenty-two, face down, and he takes one before each outing
  tent(){const R=Game.run;if(R.card)return UI.toast(`今天已经抽过了：${R.card.name}`);this.three=[...DATA.town.cards].sort(()=>Math.random()-.5).slice(0,3);Object.assign(this,{real:true,on:true,T:0,sel:1,chosen:false,kept:false,now:this.three[1]});Input.clear();
    const e=document.createElement('div');e.id='deal';e.innerHTML='<button type="button">先不抽</button>';$('stage').append(e);document.body.classList.add('tent');
    const at=v=>{const r=cv.getBoundingClientRect(),x=(v.clientX-r.x)/r.width*320,y=(v.clientY-r.y)/r.height*180;return y<12||y>150?-1:this.SLOT.findIndex(q=>x>=q-4&&x<=q+76)};
    e.onpointermove=v=>{const i=at(v);if(i>=0)this.point(i)};e.onpointerdown=v=>{v.stopPropagation();v.preventDefault();if(v.target!==e)return;if(this.chosen)return this.yes();const i=at(v);if(i>=0){this.point(i);this.yes()}};
    e.firstChild.onclick=()=>this.away();
    this.say(`<i>抽一张，它会跟着你走完这一趟</i><i>${Touch.on?'点一张牌翻开':`${Bind.of('left')} ${Bind.of('right')} 选牌　${Bind.of('attack')} 翻开　Esc 先不抽`}</i>`,'tent low')},
  point(i){if(this.chosen||i===this.sel)return;this.sel=i;this.now=this.three[i];Sound.fx('blip')},
  yes(){const A=this.AT;if(!this.chosen){if(this.T<A.lift)return;this.chosen=true;this.T=A.lift+.3;this.say('');$('deal').firstChild.remove();
      // kept at once: whoever starts the game anew finds the same card
      Game.run.card={...this.now};Game.keep();refresh();P.hp=Math.min(P.hp,ST.maxHp)}
    else if(this.T>=A.show+.3)this.kept=true},
  away(){$('deal')?.remove();document.body.classList.remove('tent');this.on=this.real=false;this.say('');Input.clear()},
  asks(dt){const A=this.AT,hit=['jump','attack','use'].map(a=>Input.hit(a)).some(Boolean);if(!this.chosen){if(Input.hit('pause')){this.away();return true}if(Input.hit('left'))this.point(Math.max(0,this.sel-1));if(Input.hit('right'))this.point(Math.min(2,this.sel+1))}else Input.hit('pause');
    if(hit)this.yes();if(!this.chosen&&this.T+dt>A.lift+.3)this.T=A.lift+.3-dt;if(this.chosen&&!this.kept&&this.T+dt>=A.open)this.T=A.open-dt*1.5;if(this.kept&&this.T<A.open-dt*2)this.T=A.open-dt*.5},
  skip(){if(this.on&&this.T<this.AT.open)this.T=this.AT.open},
  /** from here on they fight back and can fall, and new ones come */
  fair(){if(this.mute)this.off(false);const hp=FOE('goblin').hp;BENCH.o={...BENCH.o,hurts:true};this.script=null;BENCH.foes=[[52,hp],[82,hp],[116,hp]];if(this.t||!this.on)this.say('轮到你了。按 T 从头重看')},
  /** the drawing: the fight waits underneath */
  step(dt){this.C+=dt;if(this.real&&this.asks(dt))return;const A=this.AT,was=this.T,c=this.now,past=t=>was<t&&this.T>=t;this.T+=dt;
    for(let i=0;i<3;i++)if(past(A.deal+i*.22))Sound.fx('blip');
    if(past(A.turn))Sound.fx('rise');if(past(A.rise)){Sound.fx('shine');this.say(`<b>${c.name}</b><i>${this.DECK[c.id][0]}</i><span>${c.good}</span>${c.bad?`<em>${c.bad}</em>`:''}${this.real?`<u>${Touch.on?'点一下收下':'按任意动作键收下'}</u>`:''}`,'tent')}
    if(this.real){if(past(A.open))this.say('')}else if(past(A.open)||!this.taken&&this.T>=A.open){this.taken=true;this.say('');Game.run.card=c;this.room();refresh();P.hp=ST.maxHp}
    if(this.T>=A.end){if(this.real){this.away();this.stow();return}this.on=false;this.taken=false;this.stow();if(c.stat.hp)number(P.x,P.y-30,'生命上限 '+(c.stat.hp>0?'+':'')+c.stat.hp,c.stat.hp<0?'#ff7070':'#80e890')}},
  /** the demonstration itself, once the card is in its place */
  tick(dt){this.t+=dt;BENCH.step(dt);if(Studio.manual||!this.script||this.on)return;
    const w=this.wait;if(typeof w==='function'){if(!w()&&(this.waited+=dt)<8)return}else if((this.wait-=dt)>0)return;
    const q=this.script.next();this.waited=0;this.wait=q.done?0:q.value;if(q.done){this.script=null;this.say('轮到你了，随便打。按 T 从头重看')}},
  // ---- what the rest of the game tells it
  /** may turn a blow into a lucky one; `c` is what the dice said */
  crit(by,c){
    if(P.moon&&this.is('moon')&&by&&by!=='left'){
      if(P.moon===1){P.moon=2;P.moonAt=W.t;this.cue('moon')}
      if(W.t-P.moonAt<.03)return true;P.moon=0}
    const id=this.is('death')?'death':this.is('star')?'star':'';
    // while a demonstration runs the dice are put away: every fourth blow for these two, none for the others, so that two rounds can be compared
    if(this.demo&&!Studio.manual)c=!!id&&by==='combo'&&++this.blows%4===0;
    if(c&&id)this.cue(id,2.2);
    return c},
  /** what is added to a blow, as a share */
  power(e,by){const c=!this.mute&&Game.run?.card?.id;if(!c)return 0;
    if(c==='priestess'){const s=by==='skill'||by===MARK;if(s)this.cue(c,5);return s?.18:by==='combo'?-.08:0}
    if(c==='lovers')return this.runs(P.love,3)?.2:0;
    if(c==='justice'){if(e.hp<=P.hp)return 0;this.cue(c,6);return .15}
    if(c==='hanged'){if(P.hp>=ST.maxHp*.5)return 0;this.cue(c,6);return .25}
    return c==='world'?.06*(Game.run.lords||0):0},
  /** is this still going on? The clock of a room starts anew in the next one */
  runs:(end,long)=>end>W.t&&end<=W.t+long,
  /** a new room */
  room(i=Math.random()*this.LUCK.length|0){P.love=P.quake=P.moon=0;if(!this.is('wheel'))return;const[name,stat]=this.LUCK[i];Game.run.turn={name,stat};if(!ST)return;refresh();if(this.on)return;this.cue('wheel');if(!this.script)UI.toast('命运之轮：'+name)},
  lord(){if(!this.is('world'))return;const R=Game.run;R.lords=(R.lords||0)+1;this.cue('world');if(!this.script)UI.toast(`世界：攻击 +${R.lords*6}%`)},
  hurt(){this.is('emperor')&&this.cue('emperor',6);if(!this.is('tower')||this.runs(P.quake,10))return;P.quake=W.t+10;this.cue('tower');Sound.fx('big');shake(5);blast(P.x,P.y-9,64,6,{kb:320});spark(P.x,P.y-6,26,['#f0e4ff','#b090f0','#ffd070'],190,.5,60,2);
    const x=P.x,y=P.y;W.zones.push({t:0,life:.32,get ox(){return P.x},get dz(){return P.dz},draw:z=>{const r=z.t/.32*64;g.globalAlpha=1-z.t/.32;for(let i=0;i<40;i++){const a=i/40*6.283;g.fillStyle=i%2?'#ffd070':'#f0e4ff';g.fillRect(Math.round(x+Math.cos(a)*r),Math.round(y-7+Math.sin(a)*r*.45),3,2)}g.globalAlpha=1}})},
  /** the last trumpet: he gets up again, once in an outing */
  rise(){const R=Game.run;if(!this.is('judgement')||R.judged)return false;R.judged=true;P.hp=Math.round(ST.maxHp*.3);endAct(true);Object.assign(P,{inv:2.6,push:null,stun:0});Game.stop=.2;shake(5);this.cue('judgement');Sound.fx('rise');spark(P.x,P.y-10,44,['#f0e4ff','#ffffff','#ffd070'],160,.8,0,2);return true},
  swapped(){if(this.is('chariot'))this.cue('chariot',4);if(!this.is('lovers'))return;const fresh=!this.runs(P.love,3);P.love=W.t+3;this.cue('lovers',3);if(fresh)W.zones.push({t:0,life:1e9,get ox(){return P.x},get dz(){return P.dz},step:z=>{if(!this.runs(P.love,3)||P.dead)z.t=2e9},draw:()=>{const left=P.love-W.t;if(left<.8&&(W.t*10|0)%2)return;stamp('rw_heart',Math.round(P.x)-6,Math.round(P.y)-40+Math.round(Math.sin(W.t*6)))}})},
  cast(){if(this.is('hermit'))this.cue('hermit',5)},
  tool(){if(this.is('magician'))this.cue('magician',3)},
  dashed(){if(!this.is('moon')||P.moon===1)return;P.moon=1;Sound.fx('soul');
    W.zones.push({t:0,life:1e9,get ox(){return P.x},get dz(){return P.dz},step:z=>{if(P.moon!==1||P.dead||!this.is('moon'))z.t=2e9},draw:z=>{const x=Math.round(P.x)-3,y=Math.round(P.y)-37+Math.round(Math.sin(W.t*4)),R=['.xxx..','xxx...','xx....','xx....','xxx..x','.xxxx.'];
      for(const[c,d]of[['#0e0a14',1],['#fff4c4',0]]){g.fillStyle=c;R.forEach((r,j)=>[...r].forEach((q,i)=>{if(q==='x')g.fillRect(x+i-d,y+j-d,1+d*2,1+d*2)}))}
      if((W.t*5|0)%2){g.fillStyle='#e0f8ff';g.fillRect(x+6,y-1,1,1);g.fillRect(x-3,y+4,1,1)}}})},
  gold(e,n){if(!this.is('fool'))return;const m=Math.max(1,Math.round(n/(1+ST.gold)));this.cue('fool',2.6);
    for(let i=0;i<4;i++)W.zones.push({t:-i*.06,life:.75,get ox(){return P.x},get dz(){return P.dz},draw:z=>{if(z.t<0)return;const u=z.t/.75,x=Math.round(lerp(e.x+i*4-6,P.x,u*u)),y=Math.round(lerp(e.y-8,P.y-12,u*u)-34*Math.sin(u*3.14));g.fillStyle='#0e0a14';g.fillRect(x-2,y-2,5,5);g.fillStyle='#ffd070';g.fillRect(x-1,y-1,3,3);g.fillStyle='#fff8d0';g.fillRect(x-1,y-1,1,2)}});
    if(this.demo&&!Studio.manual){this.sum=this.t-(this.sumAt??-9)<1?this.sum+n:n;this.raw=this.t-(this.sumAt??-9)<1?this.raw+m:m;this.sumAt=this.t;this.say(`这次捡到 ${this.sum} 金币，没有这张牌只有 ${this.raw}`)}},
  healed(n){this.got=Math.round(n);if(this.is('empress'))this.cue('empress',4)},
  /** the card stands up behind him for a moment; not again before `rest` seconds are over */
  cue(id,rest=0){if(!this.script)rest=Math.max(8,rest*2);if(!IMG['ta_'+id]||(this.cued?.id===id&&W.t-this.cued.at<rest&&W.t>=this.cued.at))return;this.cued={id,at:W.t};Sound.fx('shine');const im=this.fine('ta_'+id);
    W.zones.push({t:0,life:.95,back:true,get ox(){return P.x},get dz(){return P.dz},draw:z=>{const t=z.t,x=Math.round(P.x)-36,up=Math.round(10*(1-Math.min(1,t/.14))**2),y=Math.round(P.y)-145+up,a=t>.62?1-(t-.62)/.33:1;
      g.globalAlpha=.55*a;g.flat=g.color(this.tone(id))[0];for(const[i,j]of[[-2,0],[2,0],[0,-2],[0,2]])g.drawImage(im,x+i,y+j,72,122);
      g.globalAlpha=a;g.flat=t<.07?g.color('#ffffff')[0]:null;g.drawImage(im,x,y,72,122);g.flat=null;g.globalAlpha=1}})},
  // ---- the picture
  /** the cards are twice as fine as the art; where a dot of the art is an odd number of screen dots they are smoothed, so that no line of theirs gets lost */
  fine(k,odd=g.s%2>0){const im=IMG[k];if(!g.webgl||im.soft===odd)return im;im.soft=odd;const F=Phaser.Textures.FilterMode;g.scene.textures.get(g.key(im)).setFilter(odd?F.LINEAR:F.NEAREST);return im},
  say(html,c=''){let e=$('omen');if(!e){e=document.createElement('div');e.id='omen';$('hud').after(e)}if(e.innerHTML!==html||e.className!==c){e.innerHTML=html;e.className=c}},
  hud(){if($('omen')?.innerHTML&&!this.real&&(!this.demo||Back.on))this.say('');if(!this.demo)this.mute=false;$('hud').classList.toggle('omens',this.on&&this.T<this.AT.open)},
  /** the card goes to the hero, who puts it away */
  place:()=>[P.x-cam.x-5,P.y-cam.y-19,10,17],
  stow(){Sound.fx('pick');spark(P.x,P.y-10,14,['#ffffff',this.tone(this.now.id),'#fff2b8'],80,.45,-20)},
  draw(){if(!this.on)return;for(const k of['ta_back','ta_'+this.now.id])this.fine(k,g.s%2>0||this.T>=this.AT.fly);const A=this.AT,T=this.T,C=this.C,id=this.now.id,me=this.real?this.sel:this.ids().indexOf(id)%3,ease=(a,b)=>{const u=clamp((T-a)/(b-a),0,1);return u*u*(3-2*u)},out=clamp((T-A.open)/(A.fly-A.open),0,1);
    if(out<1){g.globalAlpha=1-out;g.drawImage(IMG.ta_tent,0,0);
      // the flames of the candles
      for(const x of[58,262])for(let i=0;i<5;i++){const h=[5,8,4][i%3],j=(C*7+i*1.7+x|0)%3;g.fillStyle='#ffb23c';g.fillRect(x+(i-2)*5-1,137-h-j,2,1);g.globalAlpha=(1-out)*.12;g.fillStyle='#ffa050';g.fillRect(x+(i-2)*5-4,132-h-j,8,8);g.globalAlpha=1-out}
      g.globalAlpha=1}
    const lit=ease(A.rise,A.show),X=lerp(this.SLOT[me],124,lit);
    if(lit>0&&out<1){g.globalAlpha=lit*(1-out)*.6;g.drawImage(IMG['ta_r_'+this.DECK[id][1]],((C*9|0)%6)*200,0,200,200,60,-32,200,200);g.globalAlpha=1}
    const put=(i,x,y,face,w=1)=>{const k=Math.max(2,Math.round(72*w/2)*2);g.drawImage(IMG[face],0,0,144,244,Math.round(x)+36-k/2,Math.round(y),k,122)};
    for(let i=0;i<3;i++){const a=A.deal+i*.22;if(T<a)continue;const u=ease(a,a+.4),x=lerp(124,this.SLOT[i],u),y=lerp(-128,24,u)+(u===1?Math.sin(C*2.4+i)*1.2:0);if(u>0&&u<1||i!==me){if(i===me&&T>=A.lift)continue;const f=clamp((T-A.rise)/.45,0,1);if(f<1){g.globalAlpha=1-f;put(i,x,y+f*f*70,'ta_back');g.globalAlpha=1}}
      else if(T<A.show||out<1||T<A.end){
        const lift=ease(A.lift,A.lift+.3)*9,turn=clamp((T-A.turn)/(A.rise-A.turn),0,1),w=Math.abs(Math.cos(turn*Math.PI)),face=turn<.5?'ta_back':'ta_'+id,cy=lerp(y-lift,6,lit);
        if(T>=A.fly){const[fx,fy,fw,fh]=this.place(),v=clamp((T-A.fly)/(A.end-A.fly),0,1),q=v*v,W_=Math.round(lerp(72,fw,q)),H_=Math.round(lerp(122,fh,q));g.drawImage(IMG['ta_'+id],0,0,144,244,Math.round(lerp(124,fx,q)),Math.round(lerp(6,fy,q)-Math.sin(v*3.14)*14),W_,H_);continue}
        if(T>=A.lift&&T<A.show){g.flat=g.color('#ffe48c')[0];g.globalAlpha=T<A.turn?.5+.5*((C*6|0)%2):1;const k=Math.max(2,Math.round(36*w)*2);for(const[p,q]of[[-2,0],[2,0],[0,-2],[0,2]])g.drawImage(IMG[face],0,0,144,244,Math.round(X)+36-k/2+p,Math.round(cy)+q,k,122);g.flat=null;g.globalAlpha=1}
        if(T>=A.rise&&T<A.rise+.07)g.flat=g.color('#ffffff')[0];put(i,X,cy,face,w);g.flat=null}}
    if(T>A.rise&&T<A.rise+.9){const u=(T-A.rise)/.9;for(let i=0;i<22;i++){const a=i*2.4,r=(30+(i*37%60))*(1-(1-u)**2)+26;g.fillStyle=i%3?this.tone(id):'#ffffff';g.globalAlpha=1-u;g.fillRect(Math.round(X+36+Math.cos(a)*r),Math.round(70+Math.sin(a)*r),i%4?1:2,i%4?1:2)}g.globalAlpha=1}},
  // ---- the page of the backstage
  page(){return`<h3>大阿卡纳　二十二张</h3><p>点一张牌，从占卜帐篷抽牌开始，一直演示到战斗里生效。演示完可以自己接着打。</p><div class="fates">${Back.demos('fortune').map(d=>{const c=this.card(d.id);return Back.b(`<span class="mini">${art('ta_'+d.id,.5)}</span><div><b>${c.name}</b><p class="lit">${c.good}</p>${c.bad?`<p class="lose">${c.bad}</p>`:''}</div>`,false,Back.show(d),'card')}).join('')}</div>`},
  demos(){return this.ids().map(id=>{const c=this.card(id);return{k:'card',id,page:'fortune',title:c.name,sub:this.DECK[id][0],desc:c.good+(c.bad?`<br>${c.bad}`:''),how:id==='death'||id==='star'?'演示里每四下必有一次暴击，好让你看清楚；自己打的时候按真实几率':'演示里报的数字都是当场打出来的',pic:`<span class="mini">${art('ta_'+id,.4)}</span>`}})},
  panel(b){return`<section>${b('跳过抽牌',false,()=>this.skip())}</section>`}
};
