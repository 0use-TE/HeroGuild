// How the studio tries out one trinket: who stands there, what the hero does by himself, and what to look for.
// foes: [distance, life (none: cannot fall), kind]. do: [second, key, how long it is held]. hurts: they strike back. life: part of his own life he starts with.
const BENCH={
  groups:[['冲刺',['phoenix','knifeboot','snowboot','dragonfang','twinmirror']],['跳起来',['feather','sling','hammer','icespike']],['普攻',['whetstone','candle','icicle','catpaw','ember','galeblade','thunder','frostcore','axe','icebook','chisel','storm','shadow']],['放技能',['tinder','saintpin','watch','meteor','winter']],['换人',['frostring','jack','whistle','snowcloud']],['打倒敌人',['lava','soul','fang','soulbadge','furnace']],['受伤',['frostmail','thorn','guard','mask','stoneboot','bandage','angel']],['跟着你走',['lantern','egg']]],
  phoenix:{how:'在地上冲刺穿过敌人，看身后的火烧他们。空中冲刺没有火',foes:[[26],[44],[62]],do:[[.5,'dash']]},
  knifeboot:{how:'冲刺，三把刀各找一个敌人扎上去',foes:[[90],[125],[160]],do:[[.5,'dash']]},
  snowboot:{how:'连按三次冲刺，不戴只能连冲两次',foes:[[150]],do:[[.5,'dash'],[.8,'dash'],[1.1,'dash']]},
  hammer:{how:'跳起来按下加攻击，看砸地的范围',foes:[[14],[42],[-40]],do:[[.5,'jump',.3],[.8,'down',.35],[.85,'attack']]},
  ember:{how:'打完一套普攻，最后一击点燃敌人',foes:[[24],[34]],do:[[.5,'attack',.9]]},
  galeblade:{how:'打完一套普攻，最后一击甩出剑气',foes:[[24],[70],[105]],do:[[.5,'attack',.9]]},
  thunder:{how:'一直打，每打中 8 下劈一道雷。连刺三下才算一下',foes:[[24],[32]],do:[[.5,'attack',3.4]]},
  frostcore:{how:'打一下就冻住，过 5 秒又能冻一次',foes:[[24]],do:[[.5,'attack']]},
  axe:{how:'打残血的重甲兵，一碰就倒。残血首领多受的两成，去「首领」页带着它打',foes:[[26,30,'heavy'],[70]],do:[[.5,'attack',.5]]},
  icebook:{how:'敌人已经冻住，打一下看冰块碎掉。碎了会再冻上',foes:[[24],[34]],ice:true,do:[[.5,'attack']]},
  tinder:{how:'放任意技能，打中的敌人都会着火',foes:[[28],[46],[64]],do:[[.5,'skill1']]},
  saintpin:{how:'放任意技能，看落下来的圣光',foes:[[40]],do:[[.5,'skill1']]},
  watch:{how:'放三次技能，看第 3 次的图标马上又亮了',foes:[[40]],do:[[.5,'skill1'],[3.2,'skill2'],[5,'skill3']]},
  frostring:{how:'换人，看身边的敌人被冻住',foes:[[-34],[28],[52]],do:[[.5,'swap']]},
  jack:{how:'换人，看蹦出来的三颗小炸弹',foes:[[-50],[28],[70]],do:[[.5,'swap']]},
  whistle:{how:'见习剑士下场，留下的剑炸两回，不戴只炸一回',foes:[[24],[36]],team:['sw','soldier'],do:[[.5,'swap']]},
  lava:{how:'着火的敌人倒下就爆炸，炸伤旁边的人',foes:[[24,24],[40,60],[56,60],[90]],burn:true,do:[[.5,'attack',1.2]]},
  soul:{how:'打倒三个，看头上的加成，再看后面那个受的伤害变高',foes:[[20,1],[26,1],[32,1],[38]],do:[[.5,'attack',2.4]]},
  fang:{how:'打倒一片小怪，会掉一颗爱心。平时平均 20 个掉一颗，这里为了好看提前了；不戴，普通小怪不掉',luck:.85,foes:[[18,1],[22,1],[26,1],[30,1],[34,1],[38,1],[90]],life:.4,do:[[.5,'attack',.6]]},
  frostmail:{how:'让敌人打一下，看他们被冻住',foes:[[20],[-24]],hurts:true,do:[]},
  thorn:{how:'让敌人打一下，看他们被刺伤',foes:[[20],[-24]],hurts:true,do:[]},
  guard:{how:'第一下会被挡掉，之后 12 秒才能再挡一次',foes:[[20]],hurts:true,do:[]},
  mask:{how:'现在生命不到一半，看打出来的数字，再摘下来比一比',foes:[[24]],life:.45,do:[[.5,'attack',.9]]},
  // ---- the second lot (systems/relics.js)
  whetstone:{how:'打完一套普攻，最后一击的数字更大',foes:[[24]],do:[[.5,'attack',.9]]},
  candle:{how:'现在生命是满的，看打出来的数字',foes:[[24]],do:[[.5,'attack',.9]]},
  icicle:{how:'第一下打的是满血敌人，数字更大',foes:[[24]],do:[[.5,'attack',.5]]},
  sling:{how:'跳起来打，看空中的数字',foes:[[20]],do:[[.5,'jump',.04],[.72,'attack',.3]]},
  feather:{how:'跳起来以后还能再跳两次，不戴只能再跳一次',foes:[[150]],do:[[.5,'jump',.25],[.95,'jump',.25],[1.4,'jump',.25]]},
  stoneboot:{how:'站着让敌人打，再走动着挨打，比一比掉的血',foes:[[20],[-24]],hurts:true,do:[]},
  bandage:{how:'让敌人打一下，看身上闪多久',foes:[[20],[-24]],hurts:true,do:[]},
  lantern:{how:'站着就行，萤火虫自己会去撞',foes:[[50],[-60]],do:[]},
  icespike:{how:'跳起来按下加攻击，看两边冒出来的冰刺',foes:[[34],[56],[-36]],do:[[.5,'jump',.3],[.8,'down',.35],[.85,'attack']]},
  dragonfang:{how:'先冲刺，再打一下普攻，火球就飞出去',foes:[[100],[135]],do:[[.5,'dash'],[1,'attack']]},
  snowcloud:{how:'换人，看雪云追着敌人下冰雹',foes:[[40],[80]],do:[[.5,'swap']]},
  chisel:{how:'换人破掉重甲兵的甲，看炸开的那一下',foes:[[26,,'heavy'],[56]],do:[[.5,'swap']]},
  catpaw:{how:'敌人背对着你，看三道爪痕和变大的数字',foes:[[24]],back:true,do:[[.5,'attack',.9]]},
  twinmirror:{how:'冲刺，留下的镜影过一会儿碎开',foes:[[-14],[22]],do:[[.5,'dash']]},
  meteor:{how:'技能打中就砸下流星，10 秒后才有下一颗',foes:[[34],[52]],do:[[.5,'skill1']]},
  soulbadge:{how:'打倒前面的，看魂魄飞去撞后面的',foes:[[22,1],[28,1],[100]],do:[[.5,'attack',.6]]},
  storm:{how:'打完一套普攻，闪电在三个敌人之间跳',foes:[[24],[76],[126]],do:[[.5,'attack',.9]]},
  angel:{how:'现在只剩一点生命，让敌人打倒你，看天使接住你',foes:[[20]],hurts:true,frail:true,life:.03,do:[]},
  shadow:{how:'一直打，每一下后面影子都跟着砍一下',foes:[[24],[34]],do:[[.5,'attack',2]]},
  furnace:{how:'点燃前面的，他倒下后火跳到后面的人身上，一直不灭',foes:[[26,40],[80],[120]],do:[[.5,'attack',.9]]},
  winter:{how:'技能冻住敌人；冻住的倒下，旁边的也冻住',foes:[[30,30],[58],[74]],do:[[.5,'skill1'],[1.6,'attack',.9]]},
  egg:{how:'站着就行，小火龙自己会喷火',foes:[[80],[115]],do:[]},
  // ---- the other things that can be shown by themselves (systems/backstage.js)
  tools:{
    bomb:{how:'往前扔，看它炸翻一片',foes:[[52],[68],[84]],do:[[.5,'tool']]},gust:{how:'看小怪被卷上天，最后甩出去',foes:[[34],[52],[70]],do:[[.5,'tool']]},scroll:{how:'火焰贴着地面一路烧过去',foes:[[34],[62],[90]],do:[[.5,'tool']]},
    frost:{how:'身边的敌人都会冻住',foes:[[-40],[30],[56]],do:[[.5,'tool']]},drum:{how:'先震开敌人，再看打出来的数字变大',foes:[[24],[34],[-30]],do:[[.5,'tool'],[1.5,'attack',2]]},clock:{how:'先放两个技能，用了沙漏图标马上又亮了',team:['sw','soldier'],foes:[[40]],do:[[.5,'skill1'],[2,'skill2'],[4,'tool']]}},
  /** the blows a boss can be kept to: [name in his brain, what it is called, only after the crown has stood him up] */
  moves:{wking:[0,1].flatMap(p=>[['cut','三连斩'],['leap','扑杀'],['rush','疾斩'],['moon','月牙刀气'],['pack','狼群过境']].map(m=>[...m,p])),
    sking:[['hop','快慢三连砸'],['slam','重压冲击波'],['blade','大剑'],['spit','吐黏液'],['spout','黏液喷泉'],['crown','王冠回旋'],['dash','滑冲'],['hop','快慢三连砸',1],['slam','重压冲击波',1],['blade','大剑',1],['spit','吐黏液',1],['spout','黏液喷泉',1],['crown','王冠回旋',1],['dash','滑冲',1]],
    gking:[['sweep','横扫'],['spin','旋风斧'],['leap','跳劈冲击波'],['bombs','火石雨'],['sweep','横扫',1],['spin','旋风斧',1],['leap','跳劈冲击波',1],['arcs','斧气',1],['crown','王冠光柱',1]]},
  /** one thing a spirit does: his three blows, skill 0 to 2, how he arrives, what he leaves. What can be drawn back is shown right back, until a moment after the blade has lit up */
  part(id,part){const other=OPEN().find(i=>i!==id),near=[[-32],[28],[52]];if(part==='combo')return{team:[id,other],foes:[[24],[34]],do:[[.5,'attack',1.6]]};if(part==='swap')return{team:[other,id],foes:near,do:[[.5,'swap']]};if(part==='leave')return{team:[id,other],foes:near,do:[[.5,'swap']]};
    const s=SP(id).skills[part],a='skill'+(part+1),drawn=s.hold!==undefined;return{team:[id,other],foes:drawn?s.recall?[[38],[66],[128]]:[[34],[52],[76]]:[[s.reach||30]],do:drawn||s.loop?[[.5,a,(s.full??s.most)+.45],...(s.recall?[[3.1,a]]:[])]:[[.5,a],...(s.chain||[]).map((_,i)=>[1.05+i*.5,a])]}},
  /** puts him on level ground with these people round him */
  set(foes,o={}){const flat=x=>{const y=W.groundAt(x-45);for(let i=-45;i<=130;i+=5)if(W.groundAt(x+i)!==y)return false;return true},open=x=>!W.plats.some(p=>p.x<x+70&&p.x+p.w>x-30),L=[...Array(80)].map((_,i)=>55+i*5).filter(x=>x<W.w-140&&flat(x)),x=L.find(open)||L[0]||130;endAct();
    Object.assign(P,{x,y:W.groundAt(x),vx:0,vy:0,dir:1,push:null,dash:null,chain:null,veil:0,blade:null,home:null,blink:null,hunt:null,buffs:[],cds:[],step:0,comboT:0,swapCd:0,shield:0,inv:0,stun:0,core:0,bolts:0,beats:0,charges:ST.dashes});Input.clear();
    Game.phase='fight';Game.pause=0;Game.waves=[];W.foes=[];this.at=x;this.foes=foes;this.o=o;this.t=0;foes.forEach((_,i)=>this.foe(i))},
  foe(i){const[dx,hp,id='goblin']=this.foes[i],x=clamp(this.at+dx,14,W.w-14),f=spawn(id,x,W.groundAt(x));f.born=1;f.cd=.4;f.at=x;f.dir=(dx<0?1:-1)*(this.o.back?-1:1);f.weak=!!hp;if(!hp)f.hp=f.max=9999;else f.hp=hp;if(this.o.burn&&hp)f.burn=99;if(this.o.ice)f.freeze=99},
  /** what has been used up comes back, so that he can go on trying */
  step(dt){const o=this.o;if(!o.hurts)for(const f of W.foes)if(f.at!==undefined){f.x=f.at;if(o.back)f.dir=1}if(o.hurts&&!(o.frail&&!Game.run.angel)&&P.hp<ST.maxHp*.4&&!P.dead)P.hp=ST.maxHp;const gone=this.foes.some(f=>f[1])&&!W.foes.some(f=>f.weak&&f.hp>0),thawed=o.ice&&W.foes.every(f=>!(f.freeze>0));if(!gone&&!thawed){this.t=0;return}if((this.t+=dt)<2)return;this.t=0;if(gone)this.foes.forEach((f,i)=>f[1]&&this.foe(i));if(thawed)for(const f of W.foes)f.freeze=99}};
