// #dev/tune uses the normal player, combat and HUD. Only this run owns the overrides.
const Tuning={
  defaults(){
    const heroes={};
    for(const id of OPEN()){
      const s=SP(id);
      heroes[id]={speed:s.speed,...Object.fromEntries(s.skills.map((skill,i)=>['cd'+i,skill.cd]))};
    }
    return {...HERO_BASE,heroes}
  },
  // Field, label, lower/upper bounds, step, unit. The same bounds apply to typed input.
  groups:{
    闪避:[
      ['recharge','每次恢复',.1,4,.05,'秒'],['charges','可用次数',1,6,1,'次'],
      ['inv','无敌时间',0,1,.01,'秒'],['duration','持续时间',.05,.6,.01,'秒'],
      ['dashSpeed','闪避速度',80,600,5,'像素/秒']
    ],
    移动:[
      ['speed','移动速度',30,260,1,'像素/秒'],['jump','起跳速度',120,420,2,'像素/秒'],
      ['airJump','空中起跳',120,420,2,'像素/秒'],['air','空中跳跃',0,5,1,'次']
    ],
    攻防:[
      ['health','生命上限',20,1000,1,'点'],['attack','攻击加成',-90,400,1,'%'],
      ['comboSpeed','普攻速度',25,250,5,'%'],['crit','暴击率',0,100,1,'%'],
      ['critDamage','暴击伤害',100,400,5,'%'],['def','减伤',0,60,1,'%'],
      ['hitInv','受伤无敌',0,3,.05,'秒'],['breakPower','破甲加成',0,300,5,'%']
    ],
    技能:[
      ['skillPower','技能伤害',10,400,5,'%'],['cd','冷却缩减',0,50,1,'%'],
      ['swapTime','换人冷却',.1,20,.1,'秒'],['swapInv','换人无敌',0,2,.05,'秒']
    ]
  },
  open(){
    this.values=this.defaults();this.original=this.defaults();
    this.group='闪避';this.hero=OPEN()[0];this.foe='dummy';
    history.replaceState(null,'','#dev/tune');
    Studio.folded=false;Studio.play({k:'tune',title:'角色调参'});
  },
  enter(){
    const team=[this.hero,...OPEN().filter(id=>id!==this.hero)].slice(0,2);
    Studio.dress({...Studio.PLAIN,team,tool:null},0);
    Game.run.tuning=this.values;refresh();
    if(BENCH.kingTargets[this.foe])Studio.practiceKing(this.foe);
    else{
      Game.run.idx=0;
      Game.begin({type:'fight',rooms:['slime'],waves:[[[this.foe]]]},{mirror:false});
      Game.enter(117);Game.pause=0;Game.wave=1;
      const x=197;
      spawn(this.foe,x,W.groundAt(x)-(this.foe==='bat'?58:0),{home:x,cd:.9})
    }
    Object.assign(P,{hp:ST.maxHp,charges:ST.dashes,air:ST.base.air,step:0,comboT:0,air2:null,hunt:null});
    this.firstHit=null;
  },
  fields(){
    const rows=this.groups[this.group];
    if(this.group!=='技能')return rows;
    return [...equippedSkills({id:this.hero}).map((s,i)=>['cd'+i,(i+1)+' '+s.name,.1,40,.1,'秒']),...rows]
  },
  owner(values,key){return key in values.heroes[this.hero]?values.heroes[this.hero]:values},
  change(key,v){
    const base=this.values,owner=this.owner(base,key);
    if(owner[key]===v)return;
    const old=owner[key];owner[key]=v;
    refresh();
    if(key==='charges')P.charges=ST.dashes;
    if(key==='recharge'||key==='charges')P.recharge=0;
    if(key==='health'&&!P.dead)P.hp=ST.maxHp;
    if(key==='air')P.air=v;
    if(key==='swapTime')P.swapCd*=v/old;
    if(key==='cd'||/^cd\d+$/.test(key)){
      const factor=key==='cd'?(100-v)/(100-old):v/old;
      for(const [slot,list] of P.cds.entries())if(list)list.forEach((n,i)=>{
        if(key==='cd'||slot===P.cur&&key==='cd'+i)list[i]=n*factor
      });
    }
    this.readout()
  },
  readout(){
    const el=$('tuneStats');if(!el||Back.on)return;
    if(this.hero!==P.spirit().id){this.hero=P.spirit().id;this.render();return}
    const dmg=Game.stat.dmg;
    if(dmg>0&&this.firstHit===null)this.firstHit=Game.run.time;
    const dps=Math.round(dmg/Math.max(1,Game.run.time-this.firstHit));
    const cd=P.charges===ST.dashes?'已满':Math.max(0,ST.base.recharge-P.recharge).toFixed(1)+' 秒';
    const values=[P.charges+'/'+ST.dashes,cd,Math.round(dmg),dps];
    el.querySelectorAll('b').forEach((e,i)=>e.textContent=values[i])
  },
  render(){
    const el=$('studio'),hero=this.hero;
    const button=(key,label,active=false)=>'<button type="button" data-action="'+key+'" class="'+(active?'on':'')+'">'+label+'</button>';
    const foes=['dummy','dummy2',...Object.keys(DATA.enemies).filter(k=>Studio.met(k).length&&!FOE(k).boss&&!FOE(k).dummy)];
    const option=(id,name)=>`<option value="${id}" ${id===this.foe?'selected':''}>${name}</option>`;
    const kings=Object.keys(BENCH.kingTargets).map(id=>option(id,BENCH.kingTitle(id))).join('');
    const rows=this.fields().map(([key,label,min,max,step,unit])=>{
      const value=this.owner(this.values,key)[key],initial=this.owner(this.original,key)[key];
      const limits='min="'+min+'" max="'+max+'" step="'+step+'" value="'+value+'"';
      return '<div class="tuneRow" data-key="'+key+'" data-init="'+initial+'">'+
        '<label for="val_'+key+'">'+label+' <small>'+unit+'</small></label>'+
        '<input type="range" aria-label="'+label+'滑块" '+limits+'>'+
        '<input type="number" aria-label="'+label+'" id="val_'+key+'" '+limits+'>'+
        '<button class="reset" title="恢复默认值 '+initial+'" aria-label="恢复'+label+'">↺</button></div>'
    }).join('');
    el.innerHTML='<div id="tuner"><div class="tuneHead">'+button('back','返回后台')+
      '<strong>角色调参</strong>'+button('reset','全部还原')+button('fold','收起')+'</div>'+
      '<section>'+OPEN().map(id=>button('hero-'+id,SP(id).name,id===hero)).join('')+
      '<select aria-label="测试目标">'+foes.map(k=>option(k,FOE(k).name)).join('')+
      '<optgroup label="首领">'+kings+'</optgroup></select></section>'+
      (Game.boss?.drill?'<section class="kingHint">'+Studio.kingHint()+'</section>':'')+
      '<div id="tuneStats">'+['闪避','恢复','总伤害','秒伤'].map(s=>'<div>'+s+'<b>0</b></div>').join('')+'</div>'+
      '<section class="groups">'+Object.keys(this.groups).map(g=>button('group-'+g,g,g===this.group)).join('')+'</section>'+
      '<div class="tuneRows">'+rows+'</div>'+
      '<section class="testOptions">'+button('restart','重测 T')+button('heal','回满血')+
      [['god','无敌'],['free','无冷却'],['still','敌人不动'],['boxes','判定框']].map(([k,l])=>button(k,l,Studio.sw[k])).join('')+'</section>'+
      '<p>仅本次测试生效。移速和三招冷却按英灵分开调整，其余数值共用。</p></div>';
    const root=$('tuner');
    // Number keys edit a value here. Clicking the canvas or pressing Enter hands control back.
    root.onkeydown=e=>{
      if(!e.target.matches('input, select'))return;
      e.stopPropagation();
      if(e.target.matches('input')&&['Enter','Escape'].includes(e.code)){e.preventDefault();e.target.blur()}
    };
    root.onfocusin=e=>{if(e.target.matches('input,select'))Input.clear()};
    root.querySelectorAll('button').forEach(b=>b.onpointerdown=e=>{
      if(root.contains(document.activeElement))document.activeElement.blur();
      e.preventDefault()
    });
    const restart=()=>{Studio.start();this.render()};
    root.querySelector('select').onchange=e=>{this.foe=e.target.value;restart()};
    root.querySelectorAll('[data-action]').forEach(b=>b.onclick=()=>{
      const a=b.dataset.action;
      if(a==='back')return Back.open('fight');
      if(a==='fold')return Studio.fold();
      if(a==='restart')return restart();
      if(a==='reset'){this.values=this.defaults();return restart()}
      if(a.startsWith('hero-')){this.hero=a.slice(5);return restart()}
      if(a.startsWith('group-'))this.group=a.slice(6);
      else if(a==='heal'){if(!P.dead)P.hp=ST.maxHp}
      else{Studio.sw[a]=!Studio.sw[a];Game.god=Studio.sw.god}
      this.render()
    });
    root.querySelectorAll('.tuneRow').forEach(row=>{
      const {key,init}=row.dataset,[slider,num]=row.querySelectorAll('input');
      const paint=()=>{
        const v=this.owner(this.values,key)[key];
        slider.value=v;row.classList.toggle('changed',v!==+init);
        slider.style.setProperty('--fill',(v-slider.min)/(slider.max-slider.min)*100+'%')
      };
      const set=v=>{slider.value=v;this.change(key,+slider.value);num.value=slider.value;paint()};
      slider.oninput=()=>set(slider.value);
      slider.onpointerup=()=>slider.blur();
      num.oninput=()=>{if(num.validity.valid&&num.value!==''){this.change(key,+num.value);paint()}};
      num.onblur=()=>set(num.value===''?this.owner(this.values,key)[key]:num.value);
      row.querySelector('button').onclick=()=>set(init);
      paint()
    });
    this.readout()
  }
};
