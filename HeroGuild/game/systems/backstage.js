// The backstage: game.html#dev, everything that is there for making the game and not for playing it. One page puts a fight together; the others are the catalogue: what each trinket, spirit, enemy, tool and film looks like, each shown on a click.
const devQuality=it=>`<span class="rarity" style="color:${Relic.q(it).color}">${Relic.q(it).name}</span>`;
// Dev cards and the running demonstration share the active and passive stats.
function devToolDetails(t,plain=false){
  const burn=BASE_BURN,fire=`燃烧 ${burn.seconds} 秒，额外伤害共 ${burn.dmg*burn.seconds*burn.rate} 点`;
  let stats;
  switch(t.id){
    case 'jawtrap':stats=`基础伤害 ${t.dmg}　削韧 ${t.brk}<br>本房间最多 ${t.limit} 个，超出替换最早的夹子`;break;
    case 'websac':stats=`半径 ${t.r}　束缚 ${t.t} 秒<br>首领减速 50%，持续 ${t.t/2} 秒`;break;
    case 'aegis':stats=`抵挡后无敌 ${t.inv} 秒`;break;
    case 'tempest':stats=`每道伤害 ${t.dmg}　合计 ${t.dmg*t.n}　间隔 ${t.t} 秒<br>锁定半径 ${t.r}，每道削韧 6`;break;
    case 'chalice':stats=`吸取直接攻击伤害的 ${Math.round(t.ratio*100)}%`;break;
    case 'javelin':stats=`伤害 ${t.dmg}　穿透距离 ${t.reach}`;break;
    case 'spring':stats=`伤害 ${t.dmg}　半径 ${t.r}　弹起速度 310`;break;
    case 'pepper':stats=`伤害 ${t.dmg}　眩晕 ${t.t} 秒　首领免控`;break;
    case 'buckler':stats=`伤害 ${t.dmg}　削韧 ${t.brk}　距离 ${t.r}<br>正面拦截 ${t.t} 秒　举盾时可移动`;break;
    case 'oil':case 'swords':stats=`每 ${t.interval} 秒伤害 ${t.dmg}　持续 ${t.t} 秒　半径 ${t.r}`;break;
    case 'hook':stats=`伤害 ${t.dmg}　距离 ${t.r}`;break;
    case 'glacier':stats=`伤害 ${t.dmg}　冻结 ${t.t} 秒　首领减半`;break;
    case 'mist':stats=`伤害 ${t.dmg}　距离 ${t.reach}　无敌 ${t.t} 秒`;break;
    case 'sun':stats=`每击 ${t.dmg}　共 ${t.n} 击　间隔 ${t.interval} 秒　半径 ${t.r}`;break;
    case 'horn':stats=`每骑伤害 ${t.dmg}　共 ${t.n} 骑　间隔 ${t.interval} 秒<br>冲锋距离 ${t.reach}`;break;
    case 'totem':stats=`每矛伤害 ${t.dmg}　持续 ${t.t} 秒　索敌半径 ${t.r}`;break;
    case 'abyss':stats=`伤害 ${t.dmg}　牵引 ${t.t} 秒　半径 ${t.r}`;break;
    case 'shade':stats=`追击伤害为普攻的 ${Math.round(t.ratio*100)}%　持续 ${t.t} 秒`;break;
    case 'gauntlet':stats=`伤害 ${t.dmg}　削韧 ${t.brk}　半径 ${t.r}<br>落拳延迟 ${t.t} 秒`;break;
    case 'starfall':stats=`基础伤害 ${t.dmg}　削韧 ${t.brk}<br>延迟 ${t.t} 秒　半径 ${t.r}`;break;
    case 'bomb':stats=`基础伤害 ${t.dmg}　半径 ${t.r}<br>击破 ${t.brk}　击退 ${t.kb}<br>${fire}`;break;
    case 'gust':stats=`持续 ${t.t} 秒　每 ${t.interval} 秒伤害 ${t.dmg}<br>结束时伤害 ${t.dmg*2}`;break;
    case 'scroll':stats=`最多 ${t.n} 道火焰，每个敌人只命中一次<br>基础伤害 ${t.dmg}<br>${fire}`;break;
    case 'frost':stats=`基础伤害 ${t.dmg}　半径 ${t.r}<br>冻结 ${t.t} 秒，首领 ${t.t/2} 秒`;break;
    case 'drum':stats=`基础伤害 ${t.dmg}　半径 ${t.r}<br>攻击 +${Math.round(t.add*100)}%，持续 ${t.t} 秒`;break;
    case 'clock':stats='立即重置当前角色技能和换人冷却，补满冲刺次数';break;
  }
  const active={bomb:'投掷炸弹，击飞敌人并破甲',drum:'震开身边的敌人',clock:''}[t.id]??t.desc;
  const use=active?active+'<br>':'';
  const salvage='分解　本局生命上限 +'+Tools.value(t);
  if(plain)return [Relic.q(t).name+'　'+t.name+'　冷却 '+t.cd+' 秒',(use+stats).replaceAll('<br>','\n'),'携带效果　'+t.keep,salvage].join('\n');
  return `${use}<span style="color:#ffd878">${stats||''}</span><br>携带效果　${t.keep}<br><span style="color:#ff9ca7">${salvage}</span>`
}
// The audition output bypasses the muted game master. Only the current request may start a source.
const DevAudio={
  volume:.5,job:null,
  music:{title:'标题',film:'开场动画',town:'城镇',tavern:'酒馆',field:'野外 · 主旋律',field2:'野外 · 加强层',boss:'Boss 战 · 主旋律',boss2:'Boss 战 · 加强层'},
  effects:{swing:'挥击',slash:'斩击',hit:'命中',parry:'格挡',dash:'冲刺',jump:'跳跃',land:'落地',hurt:'受伤',die:'阵亡',win:'胜利',clear:'清场',cardFlip:'塔罗翻牌',cardBell:'塔罗显现',spawn:'怪物现身',bones:'骷髅重组',windup:'蓄势',drawSteel:'拔刃',portal:'传送',revive:'复生',
    bow2:'射箭 · 轻弦',bow3:'射箭 · 紧弦',swing2:'挥击 · 短刃',swing3:'挥击 · 重刃',hit2:'命中 · 重击',hit3:'命中 · 钝击',armor:'击中护甲',armor2:'击中重甲',parry2:'格挡 · 金属',big:'重击',boom:'爆炸',door:'开门',roar:'咆哮',goblin:'哥布林',leap:'飞跃',splat:'溅射',bow:'射箭',swap:'切换英灵',shine:'闪光',soul:'灵魂',charge:'蓄力',whoosh:'破空',fly:'飞行',rumble:'震动',crack:'断裂',glass:'碎裂',puff:'烟雾',anvil:'锻造',coin:'金币',pick:'拾取',badge:'勋章',stamp:'盖章',blip:'确认',move:'选择',no:'拒绝',title:'标题',warDrum:'战鼓'},
  enter(on){
    if(!on&&!Sound.preview)return;
    this.stop();Sound.preview=on;Sound.mute(Save.data.muted);
    if(on){Sound.play(null,0);freshBus()}else Sound.play('calm')
  },
  html(){
    const button=(type,id,name,info)=>`<button type="button" data-listen="${type}" data-id="${id}" title="${id}" aria-pressed="false"><span>${name}</span><small>${info}</small></button>`;
    const section=(label,buttons)=>`<h3>${label} · ${buttons.length}</h3><div class="tracks">${buttons.join('')}</div>`;
    const music=Object.keys(AUDIO.at).filter(k=>k!=='sfx').map(k=>{
      const [a,z]=AUDIO.at[k],s=Math.round(z-a);
      return button('music',k,this.music[k]||k,Math.floor(s/60)+':'+String(s%60).padStart(2,'0'))
    });
    const entrances=[
      ['Onslaught-Strings','突袭 · 弦乐'],['Hunt-Clean','狼猎 · 纯净版'],
      ['Charge-Clean','破阵 · 纯净版'],['Frenzy-Clean','狂袭 · 纯净版']
    ].map(([id,name])=>button('intro','Boss-'+id+'.mp3',name,'4 秒'));
    const fx=[...Object.keys(AUDIO.at.sfx),'warDrum'].map(k=>button('fx',k,this.effects[k]||k,k));
    return `<div class="tabs_ player"><strong>音乐音效</strong><span id="listen_status" role="status">选择试听</span>
      <label>音量 <input type="range" min="0" max="100" value="${Math.round(this.volume*100)}"></label>
      <button type="button" id="listen_stop" class="go" disabled>停止</button></div>`+
      section('游戏配乐',music)+section('Boss 出场',entrances)+section('音效',fx)
  },
  bind(e){
    $('listen_stop').onclick=()=>this.stop();
    e.querySelector('input').oninput=ev=>{
      this.volume=ev.target.value/100;
      if(this.job?.out)this.job.out.gain.setTargetAtTime(this.volume,ac.currentTime,.01)
    };
    for(const b of e.querySelectorAll('[data-listen]'))b.onclick=()=>this.listen(b)
  },
  stop(message='选择试听'){
    const j=this.job;if(!j)return;
    this.job=null;j.abort.abort();
    if(j.src){j.src.onended=null;j.src.stop()}
    j.out?.disconnect();j.button.classList.remove('on');j.button.setAttribute('aria-pressed','false');
    $('listen_status').textContent=message;$('listen_stop').disabled=true
  },
  async listen(button){
    const again=this.job?.button===button;this.stop();if(again)return;
    const {listen:type,id}=button.dataset,j=this.job={button,abort:new AbortController()};
    button.classList.add('on');button.setAttribute('aria-pressed','true');
    $('listen_stop').disabled=false;$('listen_status').textContent='加载中…';
    try{
      Sound.start();if(ac.state==='suspended')await ac.resume();
      if(this.job!==j)return;
      let buffer;
      if(type==='intro'){
        const r=await fetch('music/entrance/'+id,{signal:j.abort.signal});
        if(!r.ok)throw Error(r.status);
        buffer=await ac.decodeAudioData(await r.arrayBuffer())
      }else buffer=await Sound.load(type==='fx'?'sfx':id);
      if(this.job!==j)return;
      const out=j.out=ac.createGain();out.gain.value=this.volume;out.connect(ac.destination);
      if(type==='fx')j.src=FX[id](ac.currentTime,1,out);
      else{
        const [a,z]=type==='music'?AUDIO.at[id]:[0,buffer.duration];
        const s=j.src=ac.createBufferSource();s.buffer=buffer;s.connect(out);s.start(0,a,z-a)
      }
      j.src.onended=()=>{if(this.job===j)this.stop()};
      $('listen_status').textContent='正在试听 · '+button.firstElementChild.textContent
    }catch(err){if(this.job===j){console.warn('Preview',id,err);this.stop('试听失败，请重试')}}
  }
};
const Back={on:false,page:'fight',tops:{},qual:'',sort:'',note:'',pics:{},
  PAGES:{fight:'打一场',tune:'角色调参',audio:'音乐音效',items:'饰品',heroes:'英灵',foes:'敌人',tools:'道具',fortune:'占卜',gates:'门',films:'过场'},
  /** the page the address asks for: #dev/foes. The older addresses still lead somewhere: #items to the trinkets, #studio and #test to the fight */
  asked(){const k=location.hash==='#items'?'items':location.hash.split('/')[1];return this.PAGES[k]?k:'fight'},
  route(){
    const page=this.asked(),[,section,id,move,from]=location.hash.split('/');
    this.heroId=page==='heroes'&&this.heroesForDemo().includes(id)?id:null;
    this.open(page);
    if(page==='films'&&['opening','guild','gate','plains'].includes(id)){
      this.close();UI.fit();
      if(id!=='plains')return Opening.play(({guild:54,gate:71})[id]||0);
      return Passage.preview(from==='view')
    }
    if(['tools','items','fortune'].includes(page)&&id){
      const d=this.demos(page).find(d=>d.id===id);
      if(d)return Studio.play(d,move==='play');
    }
    if(section==='court')return Court.play(id);
    if(Studio.tombPreview&&section==='crypt')return Crypt.play(id);
    if(Studio.tombPreview&&section==='tomb')return Tomb.play(id);
    if(this.heroId&&move){
      const demos=this.demos(page).filter(d=>d.id===id);
      Studio.play(demos.find(d=>this.heroKey(d)===move)||demos[0]);
      return;
    }
    if(page==='foes'&&id){
      const demo=this.demos(page).find(d=>d.id===id&&(move==='play'?d.k==='entry':!move||d.move===move)&&(d.from||'')===(from||''));
      if(demo)Studio.play(demo);
    }
  },
  /** over everything; the game stands still under it (main.js) */
  open(page=this.page){if(Entry.on)Entry.off();UI.close();Input.clear();this.on=true;this.note='';this.page=page;Studio.over=0;Studio.plan=null;$('studio').hidden=$('rail').hidden=true;$('dev').hidden=false;if(page!=='audio')Sound.play('calm');this.go(page)},
  close(){if(!this.on)return;DevAudio.enter(false);this.tops[this.page]=$('dev_main')?.scrollTop||0;this.on=false;Input.clear();$('dev').hidden=true},
  audio(){return DevAudio.html()},
  go(page){DevAudio.enter(page==='audio');if(page==='tune'){this.page='fight';Tuning.open();return}if($('dev_main'))this.tops[this.page]=$('dev_main').scrollTop;this.page=page;history.replaceState(null,'','#dev'+(page==='fight'?'':'/'+page));this.draw();$('dev_main').scrollTop=this.tops[page]||0;$('dev_go')?.focus({preventScroll:true})},
  draw(){const acts=this.acts=[],P_=this.PAGES,nav=(k,c='')=>`<button type="button" data-p="${k}" class="${c}${k===this.page?' on':''}">${P_[k]}</button>`,old=$('dev_main'),f=document.activeElement?.dataset?.n,at=old?old.scrollTop:0,html=this[this.page]();
    $('dev').innerHTML=`<nav><h2>后台</h2>${nav('fight')}${nav('tune')}${nav('audio')}<p>图鉴</p>${Object.keys(P_).slice(3).map(k=>nav(k,'sub')).join('')}</nav><div id="dev_main" class="${this.page}">${html}</div>`;const e=$('dev_main');e.scrollTop=at;
    if(this.page==='audio')DevAudio.bind(e);
    for(const x of $('dev').querySelectorAll('[data-p]'))x.onclick=()=>{Sound.start();this.heroId=null;this.go(x.dataset.p)};
    for(const x of e.querySelectorAll('[data-n]'))x.onclick=ev=>{
      const selection=getSelection();
      if(ev.detail&&!selection.isCollapsed&&selection.containsNode(x,true))return;
      Sound.start();Sound.fx('blip');this.note='';acts[+x.dataset.n]();if(this.on)this.draw()};if(f!==undefined)e.querySelector(`[data-n="${f}"]`)?.focus({preventScroll:true})},
  b(label,on,fn,cls='',tip=''){return`<button type="button" data-n="${this.acts.push(fn)-1}" class="${on?'on ':''}${cls}"${tip?` title="${esc(tip)}"`:''}>${label}</button>`},
  // ---- a fight
  prepare(id){
    const C=Studio.cfg;
    if(id){
      C.team=[id,C.team[1]===id?C.team[0]:C.team[1]];
      Studio.keep()
    }
    this.tops.fight=0;this.open('fight')
  },
  balancePreview(cfg){
    const stage=Studio.chapters[cfg.stage],node=stage.path[cfg.i];
    if(node.type==='shop')return '';
    const room=Balance.room(stage,cfg.i),boss=node.type==='boss';
    const ids=boss?[node.boss]:[...new Set((node.waves[cfg.set]||node.waves).flat(2))];
    const rows=ids.map(id=>{
      const d=FOE(id),hp=Balance.hp(d,room);
      const damage=[d.dmg,...Object.values(d.skillDmg||{})];
      if(d.volley)damage.push(d.volley.dmg);
      const range=list=>Math.min(...list)===Math.max(...list)?list[0]:Math.min(...list)+'～'+Math.max(...list);
      const hit=def=>range(damage.map(n=>Balance.incoming(n,room,{d},def)));
      return `<tr><th>${d.name}</th><td>${hp}${d.revive?' / '+Math.round(hp*d.revive):''}</td><td>${range(damage)}</td><td>${hit(0)}</td><td>${hit(ST.def)}</td></tr>`;
    });
    const profile=room.boss||room.mob;
    const mob=DATA.balance.mob;
    const detail=boss?'':`　重甲和盾兵 ×${+(profile.damage*mob.armoredScale).toFixed(3)}　小怪单次最多 ${mob.maxHit}　清场回复 ${room.clearHeal}`;
    return `<div class="balance"><h3>本关数值</h3><p>生命 ×${+profile.hp.toFixed(3)}　伤害 ×${+profile.damage.toFixed(3)}${detail}</p>
      <table><thead><tr><th>敌人</th><th>生命</th><th>基础伤害</th><th>本关伤害</th><th>预计扣血</th></tr></thead><tbody>${rows.join('')}</tbody></table>
      <p class="dim">按单次命中计算。预计扣血计入当前减伤和占卜，不含护盾和站立等条件效果。</p></div>`;
  },
  fight(){const S=Studio,C=S.cfg,N=S.path()[C.i],D=DATA.spirits.spirits,level=C.what==='level',put=o=>()=>{Object.assign(C,o);S.keep()},row=(h,...x)=>`<div class="line"><h4>${h}</h4><div>${x.join('')}</div></div>`,pick=(h,k,L)=>row(h,...L.map(([v,n])=>this.b(n,C[k]===v,put({[k]:v})))),fresh={set:-1,room:'',from:''};
    const crowd=w=>Object.entries(w.reduce((o,id)=>({...o,[id]:(o[id]||0)+1}),{})).map(([id,n])=>FOE(id).name+(n>1?'×'+n:'')).join('、');
    const tomb=S.tombPreview&&C.what==='tomb'&&Tomb.PARTS.find(([id])=>id===C.tomb);
    const second=S.tombPreview&&Tomb.PARTS.map(([id,name,kind],i)=>this.b(`<small>2-${i+1}</small>${name}`,tomb&&C.tomb===id,put({what:'tomb',tomb:id}),kind)).join('');
    const what=S.chapters.map((s,k)=>`<h3>第${'一二三四五六'[k]}章　${s.name}</h3><div class="levels">${s.path.map((n,i)=>this.b(`<small>${S.code(k,i)||'小摊'}</small>${S.called(k,i)}`,level&&C.stage===k&&C.i===i,put({what:'level',stage:k,i,...fresh}),n.type)).join('')}${this.b('<small>从头连打</small>整章',C.what==='whole'&&C.stage===k,put({what:'whole',stage:k}))}${k?'':this.b('<small>三波小怪</small>残堡混战',C.what==='keep',put({what:'keep'}))}</div>`).join('')
      +(second?`<h3>第二章　沉眠墓宫</h3><div class="levels">${second}</div>`:'');
    const how=tomb?'<p class="dim">从选中关卡开始，通关后自动进入下一关。</p>':!level?'':N.type==='fight'?`<h3>${S.code(C.stage,C.i)} ${N.name}</h3>`+row('敌人',this.b('随机',C.set<0,put({set:-1})),...N.waves.map((_,i)=>this.b('甲乙丙丁'[i]+'组',C.set===i,put({set:i}))))+(N.rooms.length>1?row('地图',this.b('随机',!C.room,put({room:''})),...N.rooms.map((r,i)=>this.b('地图 '+(i+1),C.room===r,put({room:r})))):'')+`<p class="dim">${C.set<0?'每次从几组里随机抽一组。想反复测同一组，就选定它':N.waves[C.set].map((w,i)=>`第 ${i+1} 波：${crowd(w)}`).join('<br>')}</p>`
      :N.type==='boss'?`<h3>${S.code(C.stage,C.i)} ${FOE(N.boss).name}</h3>`+pick('从哪开始','from',[['','从头打'],['half','半血'],...(FOE(N.boss).rage||['sking','wking'].includes(N.boss)?[['raged','第二阶段']]:[])])+(S.met(N.boss).length?'<p class="dim">想只看某一招，去“敌人”那一页</p>':''):`<h3>${N.name}</h3><p class="dim">走出大门，测试就结束。金币在下面给</p>`;
    const gear=`<h3>饰品　${C.gear.length} / ${DATA.items.slots}</h3><div class="chips">${C.gear.map((id,i)=>this.b(ITEM(id).name+' ×',false,()=>{C.gear.splice(i,1);S.keep()})).join('')}</div><p>点击图标可重复装备，点击上方名称摘下一件</p><div class="chips">${this.b('随机四件',false,()=>{C.gear=DATA.items.items.map(i=>i.id).sort(()=>Math.random()-.5).slice(0,4);S.keep()})}${this.b('全部摘下',false,put({gear:[]}))}</div><div class="grid">${[...DATA.items.items].sort((a,b)=>a.q-b.q).map(it=>this.b(art('ic_'+it.id)+devQuality(it),C.gear.includes(it.id),()=>{if(C.gear.length>=DATA.items.slots)return void(this.note=`最多带 ${DATA.items.slots} 件，先摘下一件`);else C.gear=[...C.gear,it.id];S.keep()},'cell',`${it.name}（${DATA.spirits.qualities[it.q].name}）：${it.desc}`)).join('')}</div>`;
    const who=`<h3>角色和道具</h3>`+row('先出战',...OPEN().map(id=>this.b(D[id].name,C.team[0]===id,()=>{C.team=[id,C.team[1]===id?C.team[0]:C.team[1]];S.keep()})))+row('替补',...OPEN().map(id=>this.b(D[id].name,C.team[1]===id,()=>{C.team=[C.team[0]===id?C.team[1]:C.team[0],id];S.keep()})))+row('道具',...DATA.tools.tools.map(t=>this.b(art('tl_'+t.id),C.tool===t.id,put({tool:t.id}),'cell',devToolDetails(t,true))));
    const state=`<h3>状态</h3>`+pick('生命','hp',[[100,'满血'],[75,'75%'],[50,'50%'],[25,'25%'],[0,'1 点']])+pick('等级','rank',[[-1,'按章节'],[0,'F'],[1,'E'],[2,'D']])+pick('金币','gold',[[0,'0'],[300,'300'],[1000,'1000']])+DATA.town.brews.map(w=>row(w.name,...[0,1,2,3,4,5].map(n=>this.b(n,(C.brew[w.id]||0)===n,()=>{C.brew={...C.brew,[w.id]:n};S.keep()})))).join('')+row('占卜',this.b('不抽',!C.card,put({card:''})),...DATA.town.cards.map(c=>this.b(c.name,C.card===c.id,put({card:c.id}))))+row('面包',this.b('吃了再去',C.meal,()=>{C.meal=!C.meal;S.keep()}));
    // what he would be like with all this on
    S.scene={k:C.what,from:level&&N.type==='boss'?C.from:''};
    if(tomb){S.scene.title='第二章　'+tomb[1];Tomb.dress(C)}
    else S.dress(C,C.what==='keep'?0:C.stage);
    const p=v=>(v>0?'+':'')+Math.round(v*100)+'%',num=[['攻击',ST.atk],['暴击',ST.crit],['减伤',ST.def],['移速',ST.speed],['冷却',-ST.cd]].filter(o=>o[1]).map(([n,v])=>`${n} ${p(v)}`);
    return`<div class="two_"><section>${what}${how}${level?this.balancePreview(C):''}</section><section>${gear}${who}${state}</section></div><footer><button type="button" id="dev_go" data-n="${this.acts.push(()=>S.fight())-1}" class="go">开打</button><div><b>${S.name()}</b>　生命 ${P.hp}/${ST.maxHp}　${num.join('　')}${this.note?`<p class="lose">${this.note}</p>`:''}</div><div class="log">${S.results()||'<p>打完一场，结果会记在这里。不影响存档</p>'}</div></footer>`},
  // ---- the catalogue. Everything that can be shown is one entry: what the studio needs for it, and the words and the picture for its card and for the rail
  same:(a,b)=>['k','id','part','move','from'].every(k=>(a[k]||'')===(b[k]||'')),
  heroesForDemo:()=>OPEN(),
  heroKey(d){return SP(d.id).skills[d.part]?.icon||d.part},
  wizardDemos(o,K,face){
    const up=esc(Bind.of('up')),down=esc(Bind.of('down'));
    return [
      {...o,part:'practice',title:'自由练习',pic:face},
      {...o,part:'combo',title:'奥术飞弹',keys:['attack'],pic:face,
        desc:`按住普攻连续射击，第三发能穿透敌人。按 ${up} 斜向上射，站在平台上时按 ${down} 斜向下射。`},
      {...o,part:'plunge',title:CHOPS.wizard.name,keys:['jump','down','attack'],pic:art('sk_plunge'),
        desc:`空中按住 ${down} 再普攻，向下发射星弹并借力跃起。星核会同时震击周围敌人，仍可接陨星。`,
        how:'落地后可再用'},
      ...K.skills.map((s,i)=>({...o,part:i,title:s.name,keys:['skill'+(i+1)],pic:art('sk_'+s.icon),desc:s.desc,how:`冷却 ${s.cd} 秒`})),
      {...o,part:'swap',title:K.swap.name,keys:['swap'],pic:face,desc:'法师在后备时，按换人键切到法师。'+K.swap.desc},
      ...BENCH.wizardLinks.map(([part,title,icon,desc,keys])=>({...o,part,title,keys,pic:art('sk_'+icon),desc,link:true}))
    ]
  },
  lancerDemos(o,K,face){
    const key=a=>esc(Bind.of(a)),skill=n=>key('skill'+n);
    const pair=(part,enhanced,title,keys,desc,boost,i)=>{
      const s=K.skills[i],pic=ready=>s?art('sk_'+s.icon+(ready?'_ready':'')):face;
      const base={...o,part,title,keys,pic:pic(false),desc,enhanced,how:s?`冷却 ${s.cd} 秒`:''};
      return [base,{...o,part:enhanced,normal:part,title:'强化 · '+title,keys,pic:pic(true),
        desc:boost,how:'先跑满战意再出招'}]
    };
    return [
      {...o,part:'practice',title:'自由练习',pic:face},
      ...pair('combo','charge','普通攻击',['attack'],'按住普攻，直刺、横扫、重刺。','挺枪突进，推开敌人。'),
      ...pair('plunge','crash',CHOPS.lancer.name,['jump','down','attack'],
        `跳起后按住 ${key('down')} 再按 ${key('attack')}，垂直下砸，落地震击两侧。`,'落地时震击更大范围。'),
      {...o,part:'dash',title:K.dash.name,keys:['right','dash'],pic:face,
        desc:`先跑过第一只，再按 ${key('dash')} 撞飞后两只。冲撞消耗 ${Lancer.ramCostText} 战意，空条也能用，期间仍会受伤。`},
      ...pair(0,'cleave',K.skills[0].name,['skill1'],'横扫两侧，打断并击飞普通小怪。命中回 25% 战意，扫中多人也只回一次。','前冲聚怪，重劈震起一排岩刺，打断小怪并大幅削韧。',0),
      ...pair(1,'upper',K.skills[1].name,['skill2'],'原地挑飞前方小怪，解除减速并获得加速。','保留加速，贴地前冲聚怪，上挑范围更大，击飞更高。',1),
      ...pair(2,'army',K.skills[2].name,['skill3'],`带两骑冲锋，撞飞沿途小怪。${K.valor.rallySeconds} 秒内跑动 ${K.valor.rallyRunSeconds} 秒蓄满战意，一、二技能冷却恢复速度翻倍。`,'带三名骑兵冲锋，伤害和削韧更高。出招后保留半条战意。',2),
      {...o,part:'swap',title:K.swap.name,keys:['swap'],pic:face,desc:'在后备时，换长枪骑士上场。'+K.swap.desc},
      {...o,part:'chain',title:'骑兵冲阵',keys:['skill3','skill1','attack'],pic:art('sk_'+K.skills[2].icon+'_ready'),
        desc:`跑满按 ${skill(3)} 领队冲锋。向前跑满按 ${skill(1)} 重劈，再转身跑满按 ${key('attack')} 挺枪突进。`}
    ]
  },
  guideKeys(d){
    const key=a=>`<kbd data-action="${a}">${esc(Bind.of(a))}</kbd>`;
    if(d.part==='plunge'||d.part==='crash')return key('jump')+' → '+key('down')+' + '+key('attack');
    if(d.id==='lancer'&&d.part==='chain')return '跑满 '+key('skill3')+' → 跑满 '+key('skill1')+' → 折返跑满 '+key('attack');
    return d.keys.map(a=>(a==='attack'&&d.part!=='charge'?'按住 ':'')+key(a)).join(' → ')
  },
  demos(page){
    if(page==='items')return this.groups().flatMap(([,L])=>L).map(id=>{const it=ITEM(id);return{k:'charm',id,page,title:it.name,q:it.q,sub:gem(it)+' '+devQuality(it),desc:it.desc,how:BENCH[id]?.how,pic:art('it_'+id)}});
    if(page==='heroes')return this.heroesForDemo().flatMap(id=>{const K=SP(id),face=`<img src="${portrait(id)}" alt="">`,o={k:'skill',id,page,sub:K.name};
      if(id==='wizard')return this.wizardDemos(o,K,face);
      if(id==='lancer')return this.lancerDemos(o,K,face);
      return[{...o,part:'practice',title:'自由练习',pic:face,desc:id==='archer'?'普攻和散射留下箭矢，第三招召回。':K.style,how:id==='templar'?`普攻只有第三击命中才加一层圣光。按 ${esc(Bind.of('skill1'))} 格挡，普通和完美格挡都加一层。头像最多亮三格。圣光越多，冲锋和裁决越强。按 ${esc(Bind.of('skill2'))} 冲锋或 ${esc(Bind.of('skill3'))} 裁决都会消耗全部圣光。`:'敌人会靠近并还手，可以换敌人、数量和生命'},{...o,part:'combo',title:'普通攻击',desc:id==='templar'?'三连击的最后一击命中获得一层圣光，击中多个敌人也只加一层。':`一套 ${K.combo.length} 下`,pic:face},...(['archer','templar'].includes(id)?[{...o,part:'plunge',title:CHOPS[id].name,pic:face,desc:id==='templar'?'举盾向下猛砸，落地时震开身边的敌人。':'向前斜下方射出三箭，每次腾空限用一次。落地后恢复，箭可用万箭归宗召回。',how:'空中按住下方向键，再按普攻'}]:[]),...K.skills.map((s,i)=>({...o,part:i,title:s.name,desc:s.desc,how:`冷却 ${s.cd} 秒`+(id==='archer'?['　5 支箭，每箭 5 伤害','　蓄力 0.9 秒，24～50 伤害','　每箭 5 伤害，巨箭 10 伤害起'][i]:''),pic:art('sk_'+s.icon)})),{...o,part:'swap',title:K.swap.name,desc:K.swap.desc,how:'换他上场时放出来',pic:face}]});
    if(page==='fortune')return Tarot.demos();
    if(page==='tools')return DATA.tools.tools.map(t=>({k:'tool',id:t.id,page,title:t.name,q:t.q,sub:`${devQuality(t)}　冷却 ${t.cd} 秒`,desc:devToolDetails(t),how:BENCH.tools[t.id].how,pic:art('tb_'+t.id)}));
    if(page==='foes')return Object.keys(DATA.enemies).filter(id=>id[0]!=='_'&&Studio.met(id).length).flatMap(id=>{
      const D=FOE(id),o={id,page,pic:this.pic(id)},L=BENCH.moves[id];
      if(!D.boss){
        const base={...o,k:'beast',title:D.name,desc:`生命 ${D.hp}　伤害 ${D.dmg}`};
        return [{...base,sub:'自由对战',how:'按实战规则出招。下方可切换为单招演示。'},...BENCH.attacks(id).map(a=>({...base,...a}))];
      }
      const moves=(L||[]).filter(([move])=>D.moves?.[move]?.enabled!==false).map(([move,n,ph=0])=>({...o,k:'move',move,from:ph?'raged':'',title:n,sub:D.name+(move==='turn'?'　转阶段':ph?'　第二阶段':'　第一阶段'),
        desc:BENCH.bossTip(id,move,ph)||'只演示这一招',how:'可手动开启无敌，观察完整招式。'}));
      return [...moves,{...o,k:'entry',title:D.name,sub:'自由对战',desc:'从首领出场开始，按实战规则出招。'}];
    });
    return Object.keys(Entry.WAYS).filter(id=>Studio.met(id).length).map(id=>({k:'entry',id,page,title:FOE(id).name+'出场',sub:'首领出场',desc:'看完可以接着打',pic:this.pic(id)}))},
  show(d){return()=>Studio.play(d)},
  gearCard(d,foot){
    return `<div class="gearCard">${this.b(`${d.pic}<div><b style="color:${DATA.spirits.qualities[d.q].color}">${d.title}</b>　${d.sub}<p>${d.desc}</p><small>${foot}</small></div>`,false,this.show(d),'card')}
      <div>${this.b('自动演示',false,this.show(d),'go')}${this.b('亲自试玩',false,()=>Studio.play(d,true))}</div></div>`;
  },
  card(d,foot=''){return this.b(`${d.pic}<div><b${d.q===undefined?'':` style="color:${DATA.spirits.qualities[d.q].color}"`}>${d.title}</b>${d.sub?`<span class="gt">${d.sub}</span>`:''}<p>${d.desc}</p><small>${foot}${foot?'　':''}<u>点击看演示</u></small></div>`,false,this.show(d),'card')},
  /** somebody standing still, cut out of his sheet */
  pic(id,z=FOE(id).boss?1:2){if(this.pics[id])return this.pics[id];const k=FOE(id).sheet+'_idle',G=GEO(k),h=IMG[k].height,c=document.createElement('canvas'),x=c.getContext('2d',{willReadFrequently:true});c.width=G.w;c.height=h;x.drawImage(IMG[k],0,0,G.w,h,0,0,G.w,h);const D=x.getImageData(0,0,G.w,h).data;let a=G.w,b=h,A=0,B=0;for(let j=0;j<h;j++)for(let i=0;i<G.w;i++)if(D[(j*G.w+i)*4+3]>40){a=Math.min(a,i);A=Math.max(A,i+1);b=Math.min(b,j);B=Math.max(B,j+1)}c.width=A-a;c.height=B-b;x.drawImage(IMG[k],a,b,A-a,B-b,0,0,A-a,B-b);z=Math.min(z,55/c.width,54/c.height);return this.pics[id]=`<span class="foe"><i class="px" style="--w:${Math.round(c.width*z)};--h:${Math.round(c.height*z)};background-image:url(${c.toDataURL()})"></i></span>`},
  tabs(k,L){return`<div class="chips tabs_">${L.map(([v,n])=>this.b(n,this[k]===v,()=>{this[k]=v;$('dev_main').scrollTop=0})).join('')}</div>`},
  /** how each trinket is set off: the groups of the test bench, and before them the ones that only add to a number */
  groups(){const seen=BENCH.groups.flatMap(([,L])=>L);return[['直接加数值',DATA.items.items.filter(i=>!seen.includes(i.id)).map(i=>i.id)],...BENCH.groups]},
  items(){const I=DATA.items.items,show=this.demos('items'),from=it=>it.cost?`铁匠铺修好才会出现，要 ${it.cost} 功勋`:'一开始就会出现';
    return this.tabs('qual',[['',`全部 ${I.length}`],...DATA.spirits.qualities.map((q,i)=>[i,`${q.name} ${I.filter(x=>x.q===i).length}`])])
      +this.groups().map(([h,L])=>{const X=L.map(ITEM).filter(i=>this.qual===''||i.q===this.qual).sort((a,b)=>a.q-b.q);return X.length?`<h3>${h}</h3><div class="cards">${X.map(it=>{const d=show.find(d=>d.id===it.id);return this.gearCard(d,from(it))}).join('')}</div>`:''}).join('')},
  selectHero(id){
    this.heroId=id;
    $('dev_main').scrollTop=0;
  },
  stepHero(delta){
    const ids=this.heroesForDemo();
    this.selectHero(ids[(ids.indexOf(this.heroId)+delta+ids.length)%ids.length]);
  },
  heroSkills(id){
    return SP(id).skills;
  },
  heroGuide(id,moves,profile){
    const find=part=>moves.find(d=>d.part===part);
    const key=a=>`<kbd>${esc(Bind.of(a))}</kbd>`;
    const lancer=id==='lancer',combo=find(lancer?'chain':'apocalypse');
    const compare=d=>{
      const boost=find(d.enhanced);
      return `<div class="card lancePair">
        <span class="spellTitle">${d.pic}<b>${d.title}</b><span class="spellKeys">${this.guideKeys(d)}</span></span>
        <span>${d.desc}</span><span class="lanceBoost"><b>满战意</b>　${boost.desc}</span>
        <small>${d.how}</small><div class="lanceActions">
          ${this.b('普通演示',false,this.show(d),'',d.title)}
          ${this.b('满战意演示',false,this.show(boost),'',boost.title)}
        </div></div>`
    };
    const card=d=>this.b(`<span class="spellTitle">${d.pic}<b>${d.title}</b>
        <span class="spellKeys">${this.guideKeys(d)}</span></span>
      <span class="spellTip">${d.desc}</span>
      <span class="spellMore">${d.how||''}<u>看演示 →</u></span>`,false,this.show(d),'card');
    return `<div class="wizardGuide">
      <div class="heroHead">${profile}
        <div class="wizardBasics"><span>${key('left')} ${key('right')} 移动和转身</span>
        <span>按住 ${key('attack')} ${lancer?'三连击':'连射飞弹'}</span>
        <span>${lancer?`连续跑动 ${Lancer.valor.runSeconds} 秒，战意条蓄满至红色末端`:'技能只需等冷却，无需法力'}</span></div>
        ${this.b('设为首发',false,()=>this.prepare(id))}</div>
      ${lancer?`<div class="lanceRules">
        <div><b>骑马碰撞</b>　跑动撞飞小怪，打断攻击。撞到首领会削韧，破韧后才能打断。</div>
        <div><b>边跑边蓄</b>　转身保留战意，停下 0.8 秒后逐渐减少。${key('dash')} 冲撞扣 ${Lancer.ramCostText}，不足扣到零。</div>
        <div><b>越跑越快</b>　半条移速 +15%，满条 +30%。满条强化普攻、下砸和技能，出招后保留半条。</div>
      </div>`:''}
      <section class="wizardLesson">
        ${combo.pic}
        <div class="wizardSteps">
          ${lancer?`<div><b>新手连招 · ${combo.title}</b>
            <span>跑满 ${key('skill3')} 领队冲锋</span> → <span>跑满 ${key('skill1')} 冲锋重劈</span> → <span>转身跑满 ${key('attack')} 突进</span>
          </div>
          开大后 ${Lancer.valor.rallySeconds} 秒内，跑动 ${Lancer.valor.rallyRunSeconds} 秒蓄满战意，一、二技能冷却恢复速度翻倍。紫金战旗展开，技能图标变紫，满战意时可用的技能镶金边。强化出招后<span class="wizardFinish">再跑约 ${Lancer.valor.rallyRunSeconds/2} 秒</span>就能蓄满。`:
          `<div><b>新手连招 · ${combo.title}</b>
            <span>${key('skill1')} 聚怪</span> → <span>${key('skill2')} 留下幻影</span> → <span>${key('skill3')} 召唤巨陨石</span>
          </div>
          面向敌人，3 秒内依次点按。星核和幻影连成光束后，看到紫金色的第三招图标就<span class="wizardFinish">按 ${key('skill3')}。</span>`}
        </div>
        <div class="wizardActions">${this.b('看完整演示',false,this.show(combo))}${this.b('自由练习',false,this.show(find('practice')),'go')}</div>
      </section>
      <h3>技能操作 <small>${lancer?'选普通或满战意演示':'点卡片看演示'}，演示中按移动键就能接手。</small></h3>
      <div class="cards wizardSpells">${moves.filter(d=>typeof d.part==='number').map(lancer?compare:card).join('')}</div>
      ${lancer?'':`<h3>魔法联动 <small>按箭头顺序出招。星核和幻影各持续 3 秒，在图标下方的亮条消失前接招。</small></h3>
      <div class="cards wizardLinks">${moves.filter(d=>d.link).map(card).join('')}</div>`}
      <h3>${lancer?'普攻、下砸、冲撞与换人':'普攻与换人'}</h3>
      <div class="cards wizardBasicCards${lancer?' lancerBasics':''}">
        ${['combo','plunge'].map(part=>(lancer?compare:card)(find(part))).join('')}
        ${lancer?card(find('dash')):''}${card(find('swap'))}
      </div>
    </div>`;
  },
  heroes(){
    const ids=this.heroesForDemo(),id=this.heroId,i=ids.indexOf(id);
    history.replaceState(null,'','#dev/heroes'+(i<0?'':'/'+id));
    const face=k=>`<img src="${portrait(k)}" alt="">`;
    const title=k=>`<b>${SP(k).name}</b><span style="color:${Q(k).color}">${Q(k).name}</span>`;
    if(i<0)return `<h3>选择英灵</h3><div class="heroGrid">${ids.map(k=>this.b(
      `<span class="heroProfile">${face(k)}<span>${title(k)}</span></span>
       <span>${SP(k).style}</span>
       <span class="heroIcons">${this.heroSkills(k).map(s=>art('sk_'+s.icon)).join('')}<u>详情 →</u></span>`,
      false,()=>this.selectHero(k),'card heroCard')).join('')}</div>`;
    const prev=ids[(i+ids.length-1)%ids.length],next=ids[(i+1)%ids.length];
    const strip=`<div class="heroNav">${this.b('返回列表',false,()=>this.selectHero(null),'go')}
      ${this.b('← '+SP(prev).name,false,()=>this.stepHero(-1),'','上一位英灵')}
      ${this.b(SP(next).name+' →',false,()=>this.stepHero(1),'','下一位英灵')}</div>`;
    const moves=this.demos('heroes').filter(d=>d.id===id);
    if(id==='wizard'||id==='lancer')return strip+this.heroGuide(id,moves,`<span class="heroProfile">${face(id)}<span>${title(id)}</span></span>`);
    const active=this.heroSkills(id),skills=moves.filter(d=>typeof d.part==='number'&&active.includes(SP(id).skills[d.part]));
    const practice=moves.find(d=>d.part==='practice');
    const extra=moves.filter(d=>d!==practice&&!skills.includes(d)).map(d=>this.b((d.part==='swap'?'上场 · ':'')+d.title,false,this.show(d),'',d.desc)).join('');
    return strip+`<div class="heroHead">${face(id)}<div>${title(id)}<br>${SP(id).style}</div>${practice?this.b('自由练习',false,this.show(practice),'go'):''}${this.b('设为首发',false,()=>this.prepare(id))}</div>
      <div class="cards heroSkills">${skills.map((d,i)=>this.card({...d,sub:Bind.of('skill'+(i+1))},d.how)).join('')}</div>
      <h3>其他演示</h3><div class="chips">${extra}</div>`;
  },
  foeNav(demos,current,button){
    const ids=[...new Set(demos.map(d=>d.id))].filter(id=>!this.sort||!!FOE(id).boss===(this.sort==='boss'));
    const index=ids.indexOf(current.id);
    if(index<0||ids.length<2)return '';
    const link=delta=>{
      const id=ids[(index+delta+ids.length)%ids.length],moves=demos.filter(d=>d.id===id);
      // Stay in free combat, basic attack or skill preview when the next foe supports it.
      const kind=current.k==='move'?'技能':current.kind;
      const target=moves.find(d=>!current.move?!d.move:d.kind===kind)||moves.find(d=>d.move)||moves[0];
      return button(`${delta<0?'← ':''}<b>${FOE(id).name}</b>${delta>0?' →':''}`,false,this.show(target));
    };
    return `<nav class="foeNav" aria-label="切换敌人">${link(-1)}${link(1)}</nav>`;
  },
  foeButtons(list,button,selected){
    const groups=list[0]?.k==='move'?[['第一阶段',d=>!d.from&&d.move!=='turn'],['转阶段',d=>d.move==='turn'],['第二阶段',d=>d.from]]:
      ['普攻','技能','被动'].map(kind=>[kind,d=>d.kind===kind]);
    return groups.map(([label,match])=>{
      const moves=list.filter(match);
      return moves.length?`<div class="moveLine"><span>${label}</span><div>${moves.map(d=>button(d.k==='move'?d.title:d.sub,!!selected&&this.same(d,selected),this.show(d))).join('')}</div></div>`:'';
    }).join('');
  },
  foes(){
    const S=Studio,L=this.demos('foes'),all=[...new Set(L.map(d=>d.id))];
    const card=id=>{
      const D=FOE(id),places=S.met(id),[k,i]=places[0],stage=DATA.stages.stages[k],M=L.filter(d=>d.id===id);
      const hp=D.boss?Balance.hp(D,Balance.room(stage,i)):D.hp;
      const stats='生命 '+hp+(D.revive?' / '+Math.round(hp*D.revive):'')+(D.boss?'':'　伤害 '+D.dmg)+(D.shield?'　盾牌 '+D.shield:'');
      const action=this.b('自由对战',false,this.show(M.find(d=>!d.move)));
      const codes=places.map(([a,b])=>`<span class="code">${S.code(a,b)}</span>`).join('、');
      return `<div class="card roster"><div class="portrait">${this.pic(id)}${action}</div><div class="details">
        <b>${D.name}</b><span class="gt">${stats}</span>
        ${this.foeButtons(M,this.b.bind(this))}
        <small>出现在 ${codes}</small></div></div>`;
    };
    const section=(boss,label)=>`<h3>${label}</h3><div class="cards wide">${all.filter(id=>!!FOE(id).boss===boss).map(card).join('')}</div>`;
    return this.tabs('sort',[['','全部'],['small','小怪'],['boss','首领']])
      +(this.sort==='boss'?'':section(false,'小怪<small>　点击招式单独演示，生命和伤害为基础值</small>'))
      +(this.sort==='small'?'':section(true,'首领<small>　点击招式查看对应阶段</small>'));
  },
  toolQuality:'',
  tools(){
    const odds=b=>Tools.odds(b,0).map((v,i)=>`<span style="color:${DATA.spirits.qualities[i].color}">${DATA.spirits.qualities[i].name} ${v}%</span>`).join('　');
    const all=this.demos('tools'),qualities=DATA.spirits.qualities;
    const filters=this.tabs('toolQuality',[['','全部 '+all.length],...qualities.map((q,i)=>[i,q.name+' '+all.filter(d=>d.q===i).length])]);
    return`<h3>第一章 · 主动道具</h3><p>商店　${odds(false)}<br>首领　${Math.round(DATA.stages.bossTool*100)}% 几率掉一件：${odds(true)}</p><h3>分解后，本局只能再分解更高品质的道具</h3>${filters}<div class="cards">${all.filter(d=>this.toolQuality===''||d.q===this.toolQuality).map(d=>this.gearCard(d,Tools.isStarter(d)?'杂货店免费选用':'冒险途中获得')).join('')}</div>`},
  // ---- the gates between rooms, drawn by the game's own hand (Gate in run.js), each on a little stage of its own
  GATES:[['stone','英灵门','清场后招募英灵','蓝火，头盔、剑和旗'],['gear','饰品门','清场后三件饰品选一件','紫火，水晶和首饰'],['gold','金币门','清场后得一箱金币','橙火，钱袋和金币'],['boss','首领门','门后就是首领','红火，带角骷髅、尖木桩和头骨'],['shop','商店门','门后是行商的摊子','绿火，红白棚子、药水和招牌']],
  GROUNDS:{field:['黄昏田野','room_slime',20,160],rampart:['夜里城墙','room_rest',250,150],grove:['迷雾森林','room_glade',170,160],plain:['纯色']},
  gateView:{act:'loop',rate:1,ground:'field',zoom:3,W:104,H:90,LOOP:6.5,at:{},dust:{}},
  gates(){const V=this.gateView,row=(h,k,L)=>`<div class="line"><h4>${h}</h4><div>${L.map(([v,n])=>this.b(n,V[k]===v,()=>{V[k]=v;if(k==='act')V.at={}})).join('')}</div></div>`;
    requestAnimationFrame(()=>this.gateLoop());
    return row('动画','act',[['loop','循环播放'],['shut','关着'],['open','开着']])+row('速度','rate',[[1,'正常'],[.5,'一半'],[.25,'四分之一']])+row('背景','ground',Object.entries(this.GROUNDS).map(([k,v])=>[k,v[0]]))+row('大小','zoom',[[2,'两倍'],[3,'三倍'],[4,'四倍']])
      +`<div class="line"><h4></h4><div>${this.b('全部重播',false,()=>{V.act='loop';V.at={}},'go')}</div></div>
      <div class="gates" style="--z:${V.zoom}">${this.GATES.map(([k,n,what,look])=>this.b(`<canvas data-gate="${k}" width="${V.W}" height="${V.H}"></canvas><b>${n}</b><span>${what}</span><small>${look}</small>`,false,()=>{V.act='loop';V.at[k]=0},'card gateCard','点一下重播')).join('')}</div>`},
  /** runs only while the page is up; a redraw of the page starts a new one and the old one stops */
  gateLoop(){const id=this.gateRun=(this.gateRun||0)+1,V=this.gateView;let was=performance.now();
    const turn=now=>{if(id!==this.gateRun||!this.on||this.page!=='gates')return;const dt=Math.min(.1,(now-was)/1000)*V.rate;was=now;this.gatePaint(dt);requestAnimationFrame(turn)};turn(was)},
  gatePaint(dt){const V=this.gateView,[,room,sx,floor]=this.GROUNDS[V.ground],y=76,keep=g;V.now=(V.now||0)+dt;
    for(const c of $('dev').querySelectorAll('[data-gate]')){const k=c.dataset.gate,x=c.getContext('2d'),D=V.dust[k]=V.dust[k]||[];let t=V.at[k]=(V.at[k]||0)+dt;
      if(V.act==='shut')t=.7;else if(V.act==='open')t=2;else{if(t>V.LOOP)t=V.at[k]=0;t-=.3}
      x.imageSmoothingEnabled=false;x.globalAlpha=1;x.fillStyle='#423f60';x.fillRect(0,0,V.W,V.H);
      if(room){for(let i=0;i<3;i++)x.drawImage(IMG[`bg_${V.ground}_${i}`],40,150-y,V.W,V.H,0,0,V.W,V.H);x.drawImage(IMG[room],sx,floor-y,V.W,V.H,0,0,V.W,V.H)}
      else{x.fillStyle='#2a2740';x.fillRect(0,y,V.W,V.H-y)}
      if(t<0)continue;
      try{g=x;Gate.draw(k,V.W/2,y,t,V.now,(a,b)=>D.push({x:a,y:b-rnd(0,4),vx:rnd(-14,14),vy:rnd(-30,-8),l:.4}))}finally{g=keep}
      x.globalAlpha=1;for(const p of D){p.x+=p.vx*dt;p.y+=p.vy*dt;p.l-=dt;x.fillStyle='#c8b0a0';x.fillRect(Math.round(p.x),Math.round(p.y),2,2)}V.dust[k]=D.filter(p=>p.l>0)}},
  fortune(){return Tarot.page()},
  films(){const film=(n,desc,fn)=>this.b(`<div><b>${n}</b><p>${desc}</p><small><u>点击播放</u></small></div>`,false,()=>{this.close();UI.fit();fn()},'card');
    const chapters=Studio.chapters;
    const endings=chapters.map(({id,name},k)=>FILM.ends[id]?film(
      `第${'一二三四五六'[k]}章结尾`,name+'打完以后',
      ()=>id==='plains'?Passage.preview():Finale.play(()=>this.open('films'),id,!chapters[k+1])
    ):'').join('');
    return`<h3>短片</h3><div class="cards">${film('开场动画','观看冒险开始前的故事',()=>Opening.play())}${endings}${film('旧矿道','直接查看战后的地下入口',()=>Passage.preview(true))}</div><h3>首领出场</h3><div class="cards">${this.demos('films').map(d=>this.card({...d,sub:''})).join('')}</div>`},
  /** the opening has been left: here it leads back to the page, not to the main menu */
  filmed(){Opening.done();this.open('films')}};
$('rail').onpointerdown=e=>e.preventDefault();$('rail').onclick=()=>Studio.fold();
addEventListener('hashchange',()=>{const on=/^#(dev|studio|test|items)\b/.test(location.hash);if(on!==Studio.on)location.reload();else if(on){if(Finale.on||Opening.mode)location.reload();else{Studio.scene={k:'level'};Back.route()}}});

addEventListener('keydown',e=>{
  if(!Back.on||Back.page!=='heroes'||!Back.heroId||e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;
  e.preventDefault();
  Back.stepHero(e.key==='ArrowLeft'?-1:1);
  Back.draw();
});
