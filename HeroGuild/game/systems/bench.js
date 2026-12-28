// How the studio tries out one trinket: who stands there, what the hero does by himself, and what to look for.
// foes: [distance, life (none: cannot fall), kind]. do: [second, key, how long it is held]. hurts: they strike back. life: part of his own life he starts with.
const BENCH={
  statDemo:{foes:[[24],[34]],do:[[.5,'attack',1.2]]},
  statComparison(id){
    const a=statsOf([]),b=statsOf([id]);
    const labels={atk:'攻击加成',crit:'暴击率',def:'减伤',hp:'生命上限',speed:'移速加成',swap:'换人冷却',cd:'冷却缩减',gold:'金币加成'};
    const value=(s,k)=>k==='hp'?s.maxHp:k==='swap'?(s.base.swapTime-s.swap)+' 秒':Math.round(s[k]*100)+'%';
    return Object.keys(ITEM(id).stat||{}).map(k=>labels[k]+' '+value(a,k)+' → '+value(b,k)).join('　');
  },
  groups:[['冲刺',['phoenix','knifeboot','snowboot','dragonfang','twinmirror']],['跳起来',['feather','sling','hammer','icespike']],['普攻',['whetstone','candle','icicle','catpaw','ember','galeblade','thunder','frostcore','axe','icebook','chisel','storm','shadow']],['放技能',['tinder','saintpin','watch','meteor','winter']],['换人',['frostring','jack','snowcloud']],['打倒敌人',['lava','soul','fang','soulbadge','furnace']],['受伤',['frostmail','thorn','guard','mask','stoneboot','bandage','angel']],['跟着你走',['lantern','egg']]],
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
  lava:{how:'着火的敌人倒下就爆炸，炸伤旁边的人',foes:[[24,24],[40,60],[56,60],[90]],burn:true,do:[[.5,'attack',1.2]]},
  soul:{how:'打倒三个，看头上的加成，再看后面那个受的伤害变高',foes:[[20,1],[26,1],[32,1],[38]],do:[[.5,'attack',2.4]]},
  fang:{how:'普通小怪累积 5%，重甲和盾兵累积 8%。每件狼牙额外加 5 个百分点。攒满后掉一颗爱心，回复 6 点生命。演示从 85% 开始。',luck:.85,foes:[[18,1],[22,1],[26,1],[30,1],[34,1],[38,1],[90]],life:.4,do:[[.5,'attack',.6]]},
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
    jawtrap:{how:'放下猎齿夹，后退引敌踩中',hurts:true,get foes(){return [[94,FOE('goblin').hp]]},do:[[.35,'tool'],[.58,'left',.42]]},
    websac:{how:'看蛛网展开后，范围内的小怪停在原地',foes:[[32],[57],[81]],do:[[.5,'tool']]},
    aegis:{how:'等哥布林挥斧，护盾自动挡住第一击',hurts:true,foes:[[23]],do:[[.18,'tool']]},
    tempest:{how:'击倒史莱姆后，剩余落雷会转向哥布林',get foes(){return [[30,FOE('slime').hp,'slime'],[99,FOE('goblin').hp]]},do:[[.5,'tool']]},
    chalice:{how:'半血起手，观察普攻吸血和 15 点上限',life:.5,foes:[[18],[30],[42]],do:[[.5,'tool'],[.85,'attack',2.5]]},
    javelin:{how:'短矛贯穿三名敌人',foes:[[30],[78],[125]],do:[[.5,'tool']]},
    spring:{how:'腾空时也能再次起跳',foes:[[-26],[22]],do:[[.5,'tool']]},
    pepper:{how:'观察敌人的攻击被打断',hurts:true,foes:[[38],[57]],do:[[.56,'tool']]},
    buckler:{how:'箭飞到面前时挥盾击碎。可切换试玩，用圆盾挡箭或碎石。',hurts:true,
      room:'rest',startX:110,foes:[[142,0,'skar']],
      practice:{room:'rest',startX:110,get foes(){return [[124,FOE('skar').hp,'skar'],[178,FOE('slinger').hp,'slinger']]}},
      do:[[0,'tool',0,()=>W.shots.some(s=>s.team==='foe'&&s.vx<0&&s.x>P.x&&s.x-P.x<TOOL('buckler').r+22)]]},
    oil:{how:'火焰留在原地，离开后仍可造成伤害',foes:[[19],[48],[64]],do:[[.4,'tool'],[.85,'left',.4]]},
    hook:{how:'拉近后接一套普攻',hurts:true,foes:[[119,0,'skar']],do:[[.5,'tool'],[1.05,'attack',1.1]]},
    glacier:{how:'冰晶将小怪挑起，落地时冻结。首领不会被击飞。',room:'rest',startX:122,foes:[[25],[59],[96]],do:[[.5,'tool']]},
    swords:{how:'飞剑绕身护卫，来回穿过敌阵可反复切割',room:'rest',startX:112,foes:[[52],[86],[123]],do:[[.4,'tool'],[1.25,'right',1.48],[3,'left',1.38]]},
    mist:{how:'穿过敌人，落在他们身后',foes:[[26],[49],[75]],do:[[.5,'tool']]},
    sun:{room:'rest',startX:124,how:'圣印留在原地，目标倒下后自动转火',foes:[[62,45],[100,45],[143]],do:[[.5,'tool']]},
    horn:{room:'rest',startX:104,how:'每名骑兵都能穿过整排敌人',foes:[[44],[98],[151],[211]],do:[[.45,'tool']]},
    totem:{room:'rest',startX:170,how:'离开图腾后，它仍会自动攻击',foes:[[56,30],[-90],[115]],do:[[.4,'tool'],[.8,'left',.5]]},
    abyss:{room:'rest',startX:138,how:'黑洞聚怪时可以继续追击',foes:[[-17],[75],[101],[116]],do:[[.45,'tool']]},
    shade:{room:'rest',startX:156,how:'观察普攻后紧随而来的紫色追击',foes:[[20],[31]],do:[[.4,'tool'],[.8,'attack',1.25],[2.25,'right',.48],[2.8,'attack',2]]},
    gauntlet:{room:'rest',startX:148,how:'金色落点锁定后，石拳从上方砸下，震飞周围小怪',foes:[[25],[42],[60]],do:[[.5,'tool']]},
    starfall:{room:'rest',startX:156,how:'落点锁定后，陨石砸中一整群小怪',foes:[[32],[52],[73]],do:[[.5,'tool']]},
    bomb:{how:'往前扔，看它炸翻一片',foes:[[52],[68],[84]],do:[[.5,'tool']]},gust:{how:'看小怪被卷上天，最后甩出去',foes:[[34],[52],[70]],do:[[.5,'tool']]},scroll:{how:'火焰贴着地面一路烧过去',foes:[[34],[62],[90]],do:[[.5,'tool']]},
    frost:{how:'身边的敌人都会冻住',foes:[[-40],[30],[56]],do:[[.5,'tool']]},drum:{how:'鼓声震退敌人，赤金火光持续期间飞剑也能获得增伤',room:'rest',startX:177,foes:[[24],[48],[-35]],do:[[.5,'tool'],[1,'skill1',.85],[3.15,'skill1']]},clock:{how:'先放两个技能，用了沙漏图标马上又亮了',team:['sw','soldier'],foes:[[40]],do:[[.5,'skill1'],[2,'skill2'],[4,'tool']]}},
  // [action, label, second phase]. "turn" starts on the last hit of phase one.
  moves:{
    wking:[0,1].flatMap(p=>[['cut','三连斩'],['leap','扑杀'],['rush',p?'三连疾斩':'疾斩'],['moon','月牙刀气'],['pack','狼群过境']].map(m=>[...m,p])).concat([['turn','月下变身']]),
    sking:[0,1].flatMap(p=>[['hop','快慢三连砸'],['slam','重压冲击波'],['blade','大剑'],['spit','吐黏液'],['spout','黏液喷泉'],['crown','王冠回旋'],['dash','滑冲'],['call',p?'四方召援':'召唤史莱姆']].map(m=>[...m,p])).concat([['turn','砸开地面']]),
    gking:[['sweep','回身双扫'],['spin','旋风追击'],['leap','跳劈冲击波'],['axe','回旋飞斧'],['bombs','火石雨'],['call','两翼增援'],['turn','王冠复生'],
      ['sweep','回身双扫',1],['spin','旋风追击',1],['leap','三连跳劈',1],['arcs','高低斧气',1],['crown','王冠光柱',1],['lock','王冠封场',1],['dash','暗影折返',1],['fury','低血狂暴',1]],
    bking:[['swipe','双爪连扫'],['slam','震地冲击波'],['charge','冲撞落木'],['drop','摇树落物'],['turn','王冠复生'],
      ['swipe','双爪连扫',1],['slam','双重震地',1],['charge','连续冲撞',1],['drop','摇树落物',1],['roots','树根突刺',1]]
  },
  // Each small monster gets one card. These distances only set up the demonstration.
  basic:{
    slime:['近身冲撞',18],goblin:['挥斧',18],slinger:['单发投石',116],heavy:['重锤挥击',22],
    bat:['撕咬',18],skel:['挥剑',18],sksh:['持盾斩击',19],skar:['瞄准射击',116],
    wolf:['近身横斩',20],bear:['挥爪',22],shroom:['近身冲撞',18],wisp:['幽火弹',104]
  },
  foeSkills:{
    slime:[['jump','蓄力弹跳',84,'蓄力后向目标扑击一次，落地后短暂停顿。']],
    goblin:[['pounce','飞身跳斩',92,'拉开距离会引来跳斩。落空后有 0.6 秒可以反击。']],
    slinger:[['volley','三连投石',116,'每第三轮连续投掷三次。每次举石时会标出下一颗的落点。']],
    heavy:[['charge','重甲冲锋',68,'引它撞墙，会晕 1.5 秒。'],['smash','重锤震地',34,'重锤直击会把你震飞。两侧地波可以跳过。'],['armor','重甲减伤',20,'护甲完好时，普通攻击只造成四成伤害。','被动']],
    bat:[['dive','红眼俯冲',100,'首招有 50% 概率俯冲。之后每撕咬两次，才会再次俯冲。红眼亮起时锁定位置。']],
    skel:[['thrust','滑步突刺',74,'红线亮起后不再转向，越过它再回身攻击。']],
    sksh:[['bash','举盾撞击',49,'正面举盾推进，撞完露出 0.8 秒破绽。'],['block','正面格挡',19,'旋风斩先消耗 6 点耐久，再用全力一斩破盾。绕后可直接攻击。','被动']],
    skar:[['retreat','后跳射击',38,'近身时向后跳射，落地短暂停顿。']],
    wolf:[['rush','突进斩',92,'压低身体，向前突进后挥刀。']],
    bear:[['slam','双拳砸地',20,'双拳同时砸地，身后也有攻击判定。'],['armor','重甲减伤',20,'护甲完好时，普通攻击只造成四成伤害。','被动']],
    shroom:[['spore','死亡毒雾',18,'倒下后留下毒雾，0.6 秒后开始造成伤害。','被动']]
  },
  attacks(id){
    const D=FOE(id),[name,dx]=this.basic[id];
    return [['basic',name,dx,'','普攻'],...(this.foeSkills[id]||[])].filter(([move])=>D.moves?.[move]?.enabled!==false).map(([move,sub,dx,how,kind='技能'])=>{
      const a=move==='basic'?D.attack:move==='rush'?D.rushes:move==='slam'?D.slams:move==='dive'?D.dive:D.moves?.[move];
      const wind=a?.wind??a?.windup,damage=move==='volley'?D.volley.dmg:move==='spore'?D.skillDmg.spore:D.dmg;
      const desc=[kind,kind!=='被动'||move==='spore'?(move==='volley'?'每颗 ':move==='spore'?'每次 ':'基础伤害 ')+damage:'',
        a?.wave?'地波 '+a.wave:'',wind?'蓄力 '+wind+' 秒':'',a?.cd?'冷却 '+a.cd+' 秒':''].filter(Boolean).join('　');
      return {move,sub,dx,how,kind,desc};
    });
  },
  bossTip(id,move,phase){
    if(id==='sking'&&move==='dash')return '滑冲时有霸体，仍会受伤。打满削韧后，冲完就会倒地。';
    if(move==='turn')return FOE(id).revive?'第一条血耗尽后，王冠令它复生，恢复 '+Math.round(100*FOE(id).revive)+'% 生命。':'生命降到一半时切换战场，进入第二阶段。';
    if(id==='sking'&&move==='call')return phase?'生命低于 28% 时，从四个方向召来史莱姆。':'生命低于 66% 时，在两侧各召来一只史莱姆。';
    if(id==='gking'){
      if(move==='leap'&&phase)return '第一跳瞄准当前位置，第二跳预判走向，第三跳震出两道紫色地波。';
      if(move==='fury')return '生命降至 30% 时狂暴。这里用旋风追击演示加速效果。';
      return this.kingTips[move];
    }
    if(id==='bking')return {swipe:'前爪连扫两次，第二击会重新瞄准。',slam:phase?'砸地后连续扩散两圈冲击波。':'避开脚下的红圈，再跳过冲击波。',charge:'离开冲撞路线。它撞晕后，留意头顶落物。',drop:'落点依次亮起，走出标记范围。',roots:'树根呈扇形刺出，移动到两列之间。'}[move];
  },
  kingTips:{
    sweep:'第一斧挥完会重新确认方向。绕背时留意第二斧。',
    spin:`预警 ${Royal.spin.wind} 秒，旋转追击 ${KingSpin.turns} 圈（约 ${Royal.spin.duration.toFixed(2)} 秒）。等它停下再靠近。`,
    axe:'先跳过低飞的斧头，留意回程和接斧后的横扫。',
    call:'实战在七成和三成半血量召援。清掉第一批后演示第二批。',
    lock:'紫墙向内收拢，墙外会受伤。留在中间，躲开追击。',
    dash:'先看紫线，冲过后还会沿原路折返。',
    arcs:'低斧气跳过，高斧气留在地面。演示从狂暴开始。'
  },
  /** one thing a spirit does: his three blows, skill 0 to 2, how he arrives. What can be drawn back is shown right back, until a moment after the blade has lit up */
  // Free practice: who stands there, how many, and how much they can take. Real numbers unless told otherwise.
  DRILL:{foe:[['goblin','哥布林'],['sksh','盾兵'],['heavy','重甲'],['slinger','投石'],['skar','骷髅弓手'],['bat','蝙蝠']],n:[[1,'一只'],[3,'三只']],life:[[1,'正常'],[3,'三倍'],[0,'打不死']]},
  kingTargets:{sking1:'一阶段',sking2:'二阶段'},
  kingTitle(target){return FOE('sking').name+'·'+this.kingTargets[target]},
  kingDrill:{target:'',life:1},
  drill:{foe:'goblin',n:3,life:1},
  templarDrill:{foe:'skar',n:1,life:0},
  wizardDrill:{foe:'goblin',n:3,life:0},
  lancerDrill:{foe:'goblin',n:1,life:0},
  drillFor(id){return this[id+'Drill']||this.drill},
  practice(id){
    const D=this.drillFor(id),hp=FOE(D.foe).hp*D.life;
    const spacing=D.foe==='skar'?[130,158,186]:id==='lancer'?[38,67,96]:[73,102,131];
    return {team:[id,OPEN().find(i=>i!==id)],hurts:true,do:[],endless:D!==this.drill&&!D.life,
      foes:spacing.slice(0,D.n).map(dx=>[dx,hp,D.foe])}
  },
  lancer(part){
    const team=['lancer','sw'],near=[[-25],[28]];
    if(part==='swap')return {team:team.reverse(),foes:near,do:[[.48,'swap']]};
    if(part==='dash')return {team,startX:90,foes:[[34],[111],[146]],do:[[.38,'right',.85],[1.55,'dash']]};
    if(part==='combo')return {team,foes:[[31]],do:[[.42,'attack',.85]]};
    if(part==='plunge')return {team,foes:near,do:[[.32,'jump',.36],[.63,'down',.25],[.67,'attack']]};
    if(part===2)return {team,startX:85,foes:[[44],[105],[173]],do:[[.45,'skill3']]};
    if(typeof part==='number')return {team,foes:part===1?[[16],[36]]:[[-54],[54]],do:[[.45,'skill'+(part+1)]]};
    // Ride back first so the full run fits on the practice floor.
    const {runSeconds,rallyRunSeconds}=SP('lancer').valor;
    const chain=part==='chain',crash=part==='crash';
    // The chain needs room for two more runs. Land the plunge beyond the platform.
    const startX=chain?335:crash?196:230;
    const back=runSeconds*(chain ? .93 : crash ? .425 : .565);
    const ride=[[.24,'left',back],[.26+back,'right',runSeconds-back+.04]];
    const first=.43+runSeconds,refill=rallyRunSeconds*.5+.04;
    const second=first+.68+refill,last=second+.73+refill;
    const [targets,actions]={
      charge:[[254,286,312],[[first,'attack']]],
      cleave:[[260,288,336],[[first,'skill1']]],
      upper:[[256,287,318],[[first,'skill2']]],
      army:[[264,311,341],[[first,'skill3']]],
      crash:[[226,309],[[first,'jump',.38],[first+.3,'down',.25],[first+.33,'attack']]],
      chain:[[147,286,312],[[first,'skill3'],[first+.62,'right',refill],[second,'skill1'],
        [second+.67,'left',refill],[last,'attack']]]
    }[part];
    return {team,startX,foes:targets.map(x=>[x-startX]),do:ride.concat(actions),
      demoTime:chain?last+1:first+1.5}
  },
  // The same input sequences drive the catalogue and the on-stage combo guide.
  wizardLinks:[
    ['amplify','奥术增幅','orbit','对着星核按住普攻。飞弹穿过星核后，分裂成 3 枚追踪弹。',['skill1','attack']],
    ['echo','双重施法','mirror','闪现后按住普攻。幻影会瞄准离它最近的敌人跟射，造成 25% 伤害。',['skill2','attack']],
    ['rift','空间裂隙','rift','让敌人留在星核与幻影之间，光束会持续造成伤害。也能先闪现再放星核。',['skill1','skill2']],
    ['collapse','星核坍缩','collapse','等小怪聚在一起，再用陨石砸星核。爆炸半径扩大 40%，还会再炸一次。',['skill1','skill3']],
    ['twinstar','双星坠落','twinstar','闪现后召唤陨石。幻影会多砸一颗，伤害减半，优先瞄准另一个敌人。',['skill2','skill3']],
    ['apocalypse','星界毁灭','apocalypse','看见光束就放陨石。巨型陨石砸向星核，再用冲击波扫清周围的敌人。',['skill1','skill2','skill3']]
  ],
  wizard(part){
    const team=['wizard','sw'];
    if(part==='swap')return {team:team.reverse(),foes:[[-31],[15],[38]],do:[[.45,'swap']]};
    if(part==='plunge')return {team,foes:[[-8],[70],[94]],do:[
      [.3,'skill1'],[.95,'jump',.32],[1.23,'down',.19],[1.27,'attack']
    ]};
    const link=this.wizardLinks.find(([key])=>key===part);
    const keys=link?link[4]:[part==='combo'?'attack':'skill'+(part+1)];
    const foes=part==='echo'||part==='twinstar'||part===1?[[37],[123],[146]]:
      part==='amplify'?[[97],[120],[137]]:[[47],[84],[125]];
    return {team,foes,do:keys.map((key,i)=>[.42+i*.68,key,key==='attack'?.88:.075])}
  },
  templar(part){
    const team=['templar','sw'];
    if(part===0)return {team,foes:[[116,0,'skar']],do:[
      [0,'skill1',.38,()=>W.shots.some(s=>s.team==='foe'&&s.x>P.x&&s.x-P.x<48)]
    ]};
    if(part===1)return {team,startX:275,foes:[[43],[77]],do:[[.45,'skill2']]};
    if(part===2)return {team,foes:[[-52],[28],[84]],do:[[.6,'skill3']]};
    if(part==='plunge')return {team,foes:[[23]],do:[[.35,'jump',.3],[.68,'down',.28],[.72,'attack']]};
    return this.part('templar',part)
  },
  archer(part){
    const team=['archer','sw'],foes=[[73],[102],[131]];
    if(part==='swap')return {team:[...team].reverse(),
      foes:[[49],[79],[107]],do:[[.4,'swap']]};
    if(part==='plunge')return {team,foes:[[32],[60],[105]],do:[
      [.35,'jump',.31],[.68,'jump',.28],[.91,'down',.28],[.96,'attack']
    ]};
    const actions={
      combo:[[.4,'attack',.9]],
      0:[[.5,'skill1']],
      1:[[.4,'skill2',1.08]],
      2:[[.35,'attack',.9],[1.6,'skill1'],[2.6,'skill3']]
    };
    // Straw targets stay put. These two need foes that can be thrown and come close.
    const hp=FOE('goblin').hp;
    if(part==='combo')return {team,foes:[[60,hp],[102,hp]],hurts:true,do:actions.combo};
    if(part===0)return {team,foes:[[30,hp],[84,hp]],hurts:true,do:actions[0]};
    return {team,foes,do:actions[part]};
  },
  part(id,part){const other=OPEN().find(i=>i!==id),near=[[-32],[28],[52]];if(part==='combo')return{team:[id,other],foes:[[24],[34]],do:[[.5,'attack',1.6]]};if(part==='swap')return{team:[other,id],foes:near,do:[[.5,'swap']]};
    const s=SP(id).skills[part],a='skill'+(part+1),drawn=s.hold!==undefined;return{team:[id,other],foes:s.icon==='whirl'?[[-43],[24],[61]]:drawn?s.recall?[[38],[66],[128]]:[[34],[52],[76]]:[[s.reach||30]],do:drawn||s.loop?[[.5,a,(s.full??s.most)+.45],...(s.recall?[[3.1,a]]:[])]:[[.5,a],...(s.chain||[]).map((_,i)=>[1.05+i*.5,a])]}},
  /** puts him on level ground with these people round him */
  set(foes,o={}){const flat=x=>{const y=W.groundAt(x-45);for(let i=-45;i<=130;i+=5)if(W.groundAt(x+i)!==y)return false;return true},open=x=>!W.plats.some(p=>p.x<x+70&&p.x+p.w>x-30),L=[...Array(80)].map((_,i)=>55+i*5).filter(x=>x<W.w-140&&flat(x)),x=o.startX||L.find(open)||L[0]||130;endAct();
    Object.assign(P,{x,y:W.groundAt(x),vx:0,vy:0,dir:1,push:null,dash:null,chain:null,veil:0,blade:null,home:null,blink:null,hunt:null,buffs:[],cds:[],step:0,comboT:0,swapCd:0,shield:0,inv:0,stun:0,core:0,bolts:0,beats:0,charges:ST.dashes});Input.clear();
    Game.phase='fight';Game.pause=0;Game.waves=[];W.foes=[];this.at=x;this.foes=foes;this.o=o;this.t=0;foes.forEach((_,i)=>this.foe(i))},
  foe(i){const[dx,hp,id='goblin']=this.foes[i],x=clamp(this.at+dx,14,W.w-14),f=spawn(id,x,W.groundAt(x)-(id==='bat'?64:0));f.born=1;f.cd=.4;f.at=x;f.dir=(dx<0?1:-1)*(this.o.back?-1:1);f.weak=!!hp;if(!hp)f.hp=f.max=9999;else{f.hp=hp;f.max=Math.max(f.max,hp)}if(this.o.burn&&hp)f.burn=99;if(this.o.ice)f.freeze=99},
  /** what has been used up comes back, so that he can go on trying */
  step(dt){const o=this.o;if(o.hurts)for(const f of W.foes)if(f.max===9999&&f.hp>0)f.hp=9999;if(!o.hurts)for(const f of W.foes)if(f.at!==undefined){f.x=f.at;if(o.back)f.dir=1}if(o.hurts&&!(o.frail&&!Game.run.angel)&&P.hp<ST.maxHp*.4&&!P.dead)P.hp=ST.maxHp;const gone=this.foes.some(f=>f[1])&&!W.foes.some(f=>f.weak&&f.hp>0),thawed=o.ice&&W.foes.every(f=>!(f.freeze>0));if(!gone&&!thawed){this.t=0;return}if((this.t+=dt)<2)return;this.t=0;if(gone)this.foes.forEach((f,i)=>f[1]&&this.foe(i));if(thawed)for(const f of W.foes)f.freeze=99}};
