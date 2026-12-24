// How the studio tries out one trinket: who stands there, what the hero does by himself, and what to look for.
// foes: [distance, life (none: cannot fall), kind]. do: [second, key, how long it is held]. hurts: they strike back. life: part of his own life he starts with.
const BENCH={
  groups:[['冲刺',['phoenix','knifeboot','snowboot']],['普攻',['hammer','ember','galeblade','thunder','frostcore','axe','icebook']],['放技能',['tinder','saintpin','watch']],['换人',['frostring','jack','whistle']],['打倒敌人',['lava','soul','fang']],['受伤',['frostmail','thorn','guard','mask']]],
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
  /** puts him on level ground with these people round him */
  set(foes,o={}){const flat=x=>{const y=W.groundAt(x-45);for(let i=-45;i<=130;i+=5)if(W.groundAt(x+i)!==y)return false;return true},x=[...Array(50)].map((_,i)=>55+i*5).find(flat)||130;endAct();
    Object.assign(P,{x,y:W.groundAt(x),vx:0,vy:0,dir:1,push:null,dash:null,chain:null,veil:0,blade:null,home:null,blink:null,hunt:null,buffs:[],cds:[],step:0,comboT:0,swapCd:0,shield:0,inv:0,stun:0,core:0,bolts:0,beats:0,charges:ST.dashes});Input.clear();
    Game.phase='fight';Game.pause=0;Game.waves=[];W.foes=[];this.at=x;this.foes=foes;this.o=o;this.t=0;foes.forEach((_,i)=>this.foe(i))},
  foe(i){const[dx,hp,id='goblin']=this.foes[i],x=clamp(this.at+dx,14,W.w-14),f=spawn(id,x,W.groundAt(x));f.born=1;f.cd=.4;f.at=x;f.dir=dx<0?1:-1;f.weak=!!hp;if(!hp)f.hp=f.max=9999;else f.hp=hp;if(this.o.burn&&hp)f.burn=99;if(this.o.ice)f.freeze=99},
  /** what has been used up comes back, so that he can go on trying */
  step(dt){const o=this.o;if(!o.hurts)for(const f of W.foes)if(f.at!==undefined)f.x=f.at;if(o.hurts&&P.hp<ST.maxHp*.4&&!P.dead)P.hp=ST.maxHp;const gone=this.foes.some(f=>f[1])&&!W.foes.some(f=>f.weak&&f.hp>0),thawed=o.ice&&W.foes.every(f=>!(f.freeze>0));if(!gone&&!thawed){this.t=0;return}if((this.t+=dt)<2)return;this.t=0;if(gone)this.foes.forEach((f,i)=>f[1]&&this.foe(i));if(thawed)for(const f of W.foes)f.freeze=99}};
