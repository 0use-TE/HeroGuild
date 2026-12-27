// All text lives in the page, not on the canvas, so it stays sharp at any size.
const $=i=>document.getElementById(i),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const art=(k,z=1)=>`<i class="px" style="--w:${IMG[k].width*z};--h:${IMG[k].height*z};background-image:url(${SRC[k]})"></i>`,itemArt=it=>art('it_'+it.id),gem=it=>art('ui_gem'+it.q),named=it=>`<b style="color:${Relic.q(it).color}">${it.name}</b>`,keycap=k=>`<kbd>${k.replace(/[↑↓]/,a=>`<i class="turned" style="--t:${a==='↑'?-90:90}deg">→</i>`)}</kbd>`,tc=k=>art('tc_'+k,.5);
const QBG=[['#8a8498','#2c2838'],['#3c78c0','#101c3c'],['#8050c0','#1c1038'],['#e0a040','#3c1c10']],faces={};
/** a bust of the spirit on a dithered backdrop in its quality colour */
function portrait(id){const q=SP(id).q,k=id;if(faces[k])return faces[k];const c=document.createElement('canvas');c.width=c.height=42;const x=c.getContext('2d');x.imageSmoothingEnabled=false;const[a,b]=QBG[q];x.fillStyle=b;x.fillRect(0,0,42,42);x.fillStyle=a;for(let j=0;j<21;j++)for(let i=0;i<21;i++){const d=Math.hypot(i-10,j-11)/13;if(d<BAYER[(j%4)*4+i%4]/16*.8+.2)x.fillRect(i*2,j*2,2,2)}
  const top=id==='lancer'?27:37;
  x.drawImage(tinted(id+'_idle','#0e0a14'),40,top,21,21,2,3,42,42);x.drawImage(IMG[id+'_idle'],40,top,21,21,0,1,42,42);return faces[k]=c.toDataURL()}
const cost=(k,n,have)=>`<p class="cost${have<n?' short':''}">${art('ui_'+k)}${n}</p>`;
const UI={modal:null,cache:{},trail:0,slots:[],shown:'',
  set(id,html){if(this.cache[id]!==html){this.cache[id]=html;$(id).innerHTML=html}},
  zoom:4,vx:0,vy:0,lx:172,ly:98,
  /** The world is enlarged by a whole number of screen pixels, never a fraction. One size more is taken if that hides no more than a fourteenth of the picture at the edges.
      The interface has its own whole number (--p). lx, ly: the middle of the logo, in the menu picture's half pixels */
  fit(){const s=$('stage'),r=devicePixelRatio||1,[aw,ah]=Studio.area(),w=Math.floor(aw*r+.01),h=Math.floor(ah*r+.01),k=Math.min(w/320,h/180),z=this.zoom=Math.max(1,Math.floor(k/.93)),W=Math.min(w,320*z),H=Math.min(h,180*z),p=z<4?z/2:Math.floor(z/2),px=v=>v/r+'px',coarse=matchMedia('(pointer:coarse)').matches;
    // how many canvas dots one pixel of the art gets: what the screen shows if possible, or a whole fraction of it where that would be a very large canvas
    this.pix=z;for(let d=coarse?3:6;d>1;d--)if(z%d===0){this.pix=d;break}
    this.vx=-Math.floor((320*z-W)/2);this.vy=-Math.floor((180*z-H)/2);s.style.left=px(Math.floor((w-W)/2));s.style.top=px(Math.floor((h-H)/2));s.style.width=px(W);s.style.height=px(H);for(const[n,v]of[['p',p],['vw',320*z],['vh',180*z],['vx',this.vx],['vy',this.vy]])s.style.setProperty('--'+n,px(v));
    this.lz=2*p/z;this.lx=(171*p-this.vx)/z*2;this.ly=(98*p-this.vy)/z*2;this.r=r;this.sized=null},
  setup(){$('bossbg').innerHTML=art('ui_boss')+art('ui_bosst');const r=document.documentElement.style;for(const k of['boss','red','white','panel','tip','btn','btn_on','btn_off','row','row_on','key','banner','rule','pointer'])r.setProperty('--'+k,`url(${SRC['ui_'+k]})`);for(const k of['ui_plate'])r.setProperty('--'+k,`url(${SRC[k]})`);Opt.apply()},
  /** skills, tools and the change of hero all count out only their last three seconds */
  count3(s){return s>0&&s<=3?String(Math.ceil(s)):''},
  buildSkills(){const skills=equippedSkills(P.spirit());$('skills').innerHTML=skills.map((s,i)=>`<div class="sk"><canvas width="26" height="26"></canvas>${keycap(Bind.of('skill'+(i+1)))}<b></b></div>`).join('');
    this.slots=[...$('skills').children].map((e,i)=>({e,x:e.firstChild.getContext('2d'),num:e.lastChild,s:skills[i],last:-1}))},
  paintSkill(o,k){const x=o.x;x.clearRect(0,0,26,26);x.globalAlpha=1;x.drawImage(IMG['sk_'+o.icon],0,0);if(!o.rallyCount)this.shade(x,k);
    if(o.bar){x.fillStyle='#120d28';x.fillRect(1,22,24,3);x.fillStyle=o.barColor;x.fillRect(2,23,o.bar,1)}},
  /** the part of a cooldown still to go, as a dark wedge that closes clockwise */
  shade(x,k){if(k>0){x.fillStyle='rgba(14,10,20,.74)';for(let j=0;j<26;j++)for(let i=0;i<26;i++){let a=Math.atan2(i-12.5,12.5-j)/6.2832;if(a<0)a++;if(a>1-k)x.fillRect(i,j,1,1)}}},
  // ---- drawn every frame, but only written when something changed
  hud(){if(Entry.on&&Game.boss!==Entry.e)Entry.off();$('hud').classList.toggle('entry',Entry.on||CourtShift.active);Tarot.hud();const on=Game.mode!=='title';$('hud').hidden=!on||this.modal==='talk';$('hud').classList.toggle('home',Game.mode==='camp'&&W.room!=='yard');if(!on)return;const R=Game.run,hp=Math.ceil(P.hp),S=P.spirit(),O=P.spirits[P.cur^1];
    this.trail=this.trail<P.hp?P.hp:Math.max(P.hp,this.trail-Math.max(.25,(this.trail-P.hp)*.05));const wide=this.sized?0:$('hpbar').clientWidth;if(wide)this.sized=Math.round(wide/parseFloat($('stage').style.getPropertyValue('--p')))-2;const pct=v=>Math.round(clamp(v/ST.maxHp,0,1)*(this.sized||0));   // hidden in the hall, it has no width to measure yet
    $('hpfill').style.width=`calc(var(--p)*${P.hp>0?Math.max(1,pct(P.hp)):0})`;$('hptrail').style.width=`calc(var(--p)*${pct(this.trail)})`;this.set('hpnum',`${hp} / ${ST.maxHp}`);$('hpbar').classList.toggle('low',P.hp>0&&P.hp<ST.maxHp*.3);
    TemplarFx.hud(S);
    const id=S.id+'|'+(O?O.id:'');
    // new keys: only the caps change, nobody has stepped in
    const keys=['skill1','skill2','skill3','swap'].map(Bind.of,Bind).join();if(keys!==this.caps){this.caps=keys;if(id===this.shown){$('second').querySelector('kbd').textContent=Bind.of('swap');this.buildSkills()}}
    if(id!==this.shown){const swapped=this.shown&&Game.mode!=='title';this.shown=id;$('face1').src=portrait(S.id);if(O)$('face2').src=portrait(O.id);$('second').hidden=!O;$('second').querySelector('kbd').textContent=Bind.of('swap');this.buildSkills();if(swapped)this.replay('plate','swap')}
    const sc=Math.round(clamp(P.swapCd/ST.base.swapTime,0,1)*28);if(sc!==this.sc){this.sc=sc;$('swapcd').style.height=`calc(var(--p)*${sc})`;if(!sc)this.replay('second','ready')}this.set('swapnum',this.count3(P.swapCd));
    if(S.id==='wizard')Wizard.icons(this.slots);
    const mounted=S.id==='lancer';
    $('valor').hidden=$('lancerHud').hidden=!mounted||P.dead;
    if(mounted)Lancer.icons(this.slots);
    const c=P.cds[P.cur]||[0,0,0];this.slots.forEach((o,i)=>{o.icon??=o.s.icon;const back=canReturn(i),guard=P.act?.guard!==undefined&&P.act.slot===i,left=back||guard?0:c[i],full=skillTime(i,o.s),k=Math.ceil(clamp(left/full,0,1)*60)/60;o.e.classList.toggle('again',back);if(k!==o.last||o.art!==o.icon||o.bar!==o.paintedBar){o.art=o.icon;o.paintedBar=o.bar;if(o.last>0&&k===0){o.e.classList.remove('ready');void o.e.offsetWidth;o.e.classList.add('ready')}if(o.last===0&&k>.9){o.e.classList.remove('used');void o.e.offsetWidth;o.e.classList.add('used')}o.last=k;this.paintSkill(o,k)}
      // The gold skills recover twice as fast only until the charge ends.
      const n=o.rallyCount||this.count3(o.rally>0?left-Math.min(left/2,o.rally):left);
      if(o.num.textContent!==n)o.num.textContent=n
    });
    $('dash').hidden=mounted;
    if(mounted){
      this.set('ramCount',String(P.charges));
      $('ramCount').classList.toggle('empty',!P.charges)
    }else this.set('dash','<i class="on"></i>'.repeat(Math.max(0,P.charges))+'<i></i>'.repeat(Math.max(0,ST.dashes-P.charges)));
    const count=(k,v)=>{const o=this[k]===undefined?v:this[k];this[k]=o===v?v:o+Math.sign(v-o)*Math.max(1,Math.ceil(Math.abs(v-o)/8));return this[k]};
    this.set('purse',`<span>${art('ui_gold')}${count('cg',R.gold)}</span>${Game.mode==='run'?`<span title="英灵碎片">${art('ui_gem1')}${count('cs',R.shards)}</span>`:''}<span>${art('ui_merit')}${count('cm',Game.mode==='camp'?Save.data.merit:R.merit)}</span>`);
    this.map();this.set('gear',R.gear.map(id=>itemArt(ITEM(id))).join(''));
    const b=!Entry.on&&(Game.phase==='boss'||Game.phase==='wait')?Game.boss:null;$('boss').hidden=!b;if(b){if(this.bossOf!==b){this.bossOf=b;this.btrail=b.hp;$('bossname').textContent=b.drill?.title||b.d.name;this.replay('boss','in')}this.btrail=Math.max(b.hp,this.btrail-Math.max(.6,(this.btrail-b.hp)*.04));const w=Touch.on?208:288;$('bossfill').style.width=`calc(var(--p)*${Math.ceil(b.hp/b.max*w)})`;$('bosstrail').style.width=`calc(var(--p)*${Math.ceil(this.btrail/b.max*w)})`}
    const T=R.tool,tk=T&&T.cd>0?Math.ceil(clamp(T.cd/TOOL(T.id).cd,0,1)*60)/60:0;$('pot').hidden=!T||Game.mode==='camp'&&W.room!=='yard';if(T){const html=`${art('tb_'+T.id)}<canvas width="26" height="26"></canvas>${keycap(Bind.of('tool'))}<b>${this.count3(T.cd)}</b>`,was=this.tk;if(this.cache.pot!==html||was!==tk){this.set('pot',html);this.tk=tk;const x=$('pot').querySelector('canvas').getContext('2d');x.clearRect(0,0,26,26);this.shade(x,tk);$('pot').classList.toggle('wait',tk>0)}if(was&&!tk)this.replay('pot','ready')}
    const ls=W.room==='yard'&&Town.lesson;this.set('lesson',ls?`<span>${mounted?'冲撞稻草人':'冲刺躲闪'}　${ls.have}/${ls.n}</span>`:'');this.set('path',Tomb.active?Tomb.status():Crypt.active?Crypt.status():Game.mode==='run'?STAGE().path.map((n,i)=>n.type==='boss'&&i>=R.idx?`<span class="${i===R.idx?'now':'far'}">${art('ui_skull')}</span>`:art(`ui_node_${i<R.idx?'done':i===R.idx?'here':'off'}`)).join('<u></u>'):'');
    const far=k=>Math.abs(k.x-P.x)+(k.rd?Math.abs(k.y-P.y)*1.5:0);let t=null;if(!P.dead&&!this.modal&&!Town.warp)for(const k of W.things)if(k.r&&k.label&&Math.abs(k.x-P.x)<k.r+4&&Math.abs(k.y-P.y)<(k.rd||26)&&(!t||far(k)<far(t)))t=k;this.target=t;
    if(!t)this.set('tip','');else{const l=t.label(),k=(pad,key)=>Touch.on?'':keycap(Game.padUsed?pad:key),u=k('↑',Bind.of('use'));   // under the thumbs the button itself lights up with what it does
      const take=u||tc(t.duplicate?'break':'hand'),split=k('选择',Bind.of('alt'))||tc('break');
      const reward=t.alt?(t.tool?'本局生命上限 +'+Tools.value(TOOL(t.tool)):'英灵碎片 +'+Q(t.spirit.id).shards):'';
      const keys=t.duplicate?`${take} 分解，${reward}`:
        `${take} ${t.tool?'换上':'拿取'}${t.alt?`<span></span>${split} 分解，${reward}`:''}`;
      this.set('tip',Array.isArray(l)&&!l.length?(u?`<p class="mini">${u}</p>`:''):Array.isArray(l)&&!l[2]?`<p class="mini"><b>${esc(l[0])}</b> ${u} ${esc(l[1])}</p>`:Array.isArray(l)?`<h4>${esc(l[0])}</h4><p>${esc(l[1])}</p>${l[2]?cost('gold',l[2],R.gold):''}${u?`<p class="keys">${u}</p>`:''}`:l+`<p class="keys">${keys}</p>`);
      const e=$('tip'),Wd=$('stage').clientWidth,h=e.offsetHeight,w=e.offsetWidth,A=t.at?t.at():[t.x-cam.x,t.y-cam.y-(t.top||(t.door?76:30))],X=(A[0]*this.zoom+this.vx)/this.r,Y=(A[1]*this.zoom+this.vy)/this.r,m=12;let x=X-w/2,y=Y-h;
      if(mounted)y=Math.min(y,Lancer.meterTop-3*this.zoom/this.r-h);
      if(y<m){y=m;x=X+w+m*5<Wd?X+m*4:X-w-m*4}e.style.left=clamp(x,m,Wd-w-m)+'px';e.style.top=y+'px'}},
  replay(id,c){const e=$(id);e.classList.remove(c);void e.offsetWidth;e.classList.add(c)},
  act(){const t=this.target;if(!t)return;if(Input.hit('use')){t.use.call(t)}else if(t.alt&&Input.hit('alt'))t.alt.call(t)},
  /** skills, the blow it arrives with, and what it leaves behind */
  moves(id){const K=SP(id);return equippedSkills({id}).map(k=>`<div class="sl">${art('sk_'+k.icon)}<div><b>${k.name}</b><p>${k.desc}</p></div></div>`).join('')+`<p class="sw"><b>上场　${K.swap.name}</b><br>${K.swap.desc}</p>`},
  spiritCard(s,price,duplicate){
    const q=Q(s.id),K=SP(s.id);
    const header=`<div class="card q${K.q}"><img src="${portrait(s.id)}" alt=""><div><h4 style="color:${q.color}">${K.name}</h4><p>${art('ui_gem'+K.q)} ${q.name}　${duplicate?'已拥有':'英灵雕像'}</p></div></div>`;
    if(duplicate)return header;
    const skills=equippedSkills(s).map(k=>`<div class="sl">${art('sk_'+k.icon)}<b>${k.name}</b><small class="dim">${k.cd} 秒</small></div>`).join('');
    const replace=P.spirits.length>1?`<p class="dim">会换下${SP(P.spirit().id).name}</p>`:'';
    return header+`<p>${K.style}</p>${skills}${replace}${price?cost('gold',price,Game.run.gold):''}`
  },
  toolCard(D,c){const T=Game.run.tool;return`<div class="card">${art('tb_'+D.id)}<div><h4 style="color:${Relic.q(D).color}">${D.name}</h4><p>${gem(D)} ${Relic.q(D).name}</p><p class="lit">带着：${D.keep}</p><p>使用：${D.desc}</p></div></div><p class="dim">冷却 ${D.cd} 秒${T?`。会换下${TOOL(T.id).name}`:''}</p>${c?cost('gold',c,Game.run.gold):Tools.canSalvage(D)?'':`<p class="dim">${Tools.salvageHint()}</p>`}`},
  gearCard(it,c){return`<div class="card">${itemArt(it)}<div><h4 style="color:${Relic.q(it).color}">${it.name}</h4><p>${gem(it)} ${Relic.q(it).name}</p><p>${it.desc}</p></div></div>${c?cost('gold',c,Game.run.gold):'<p class="dim">只能从中选一件</p>'}`},
  toast(s){const e=$('toast');e.textContent=s;e.classList.remove('on');void e.offsetWidth;e.classList.add('on')},no(s){Sound.fx('no');this.toast(s)},
  banner(a,b,boss){const e=$('banner');e.innerHTML=`<b>${esc(a)}</b><p>${esc(b)}</p>`;e.className='';void e.offsetWidth;e.className='on'+(boss?' boss':'')},
  fade(){wipe=Opening.mode?0:1.15},hurt(){const e=$('pain');e.classList.remove('on');void e.offsetWidth;e.classList.add('on')},
  // ---- menus
  open(name,html){this.modal=name.split(' ')[0];Input.clear();$('menu').hidden=false;$('menu').className=name;$('menu').innerHTML=`<div class="box">${html}</div>`;
    // whatever can be left has a cross at its top right corner, which does what its "back" does. At the end of a journey "back" goes home, so there is none
    const back=$('back');if(back&&!['win','lose'].includes(this.modal)){const f=document.createElement('div'),x=document.createElement('div');f.className='frame';x.id='shut';x.setAttribute('role','button');x.setAttribute('aria-label','关闭');x.style.backgroundImage=`url(${SRC.tc_close})`;x.onclick=()=>$('back').click();f.append($('menu').firstChild,x);$('menu').append(f)}
    const b=$('menu').querySelector('button:not(:disabled)');if(b)b.focus()},
  close(){this.modal=null;this.asking=null;$('menu').hidden=true;$('menu').innerHTML='';Input.clear();if(document.activeElement)document.activeElement.blur()},
  on(id,fn){const e=$(id);if(e)e.onclick=()=>{Sound.fx('blip');fn()}},
  move(d){const B=[...$('menu').querySelectorAll('button:not(:disabled)')];if(B.length)B[(B.indexOf(document.activeElement)+d+B.length)%B.length].focus()},
  key(e){if(!this.modal)return false;const c=e.code;if(this.modal==='title'&&Title.busy){if(!e.repeat)Title.hurry();return true}if(e.repeat&&['Space','Enter','NumpadEnter'].includes(c))return true;if(this.modal==='pause')return this.sheetKey(c,e.repeat);if(['KeyW','ArrowUp','KeyA','ArrowLeft'].includes(c)){this.move(-1);return true}if(['KeyS','ArrowDown','KeyD','ArrowRight'].includes(c)){this.move(1);return true}if(['KeyE','KeyJ',...KEYS.use].includes(c)){if(!e.repeat&&document.activeElement.click)document.activeElement.click();return true}if(c==='Escape'&&['guild','gear','talk'].includes(this.modal)){this.close();return true}return false},
  pad(){if(!this.modal)return;if(Game.padUsed&&(Input.hit('pause')||Input.hit('skill2')))return void this.key({code:'Escape'});   // B and Start go back
    if(this.modal==='pause'){for(const[a,c]of[['down','ArrowDown'],['use','ArrowUp'],['left','ArrowLeft'],['right','ArrowRight']])if(Input.hit(a))this.sheetKey(c);if(Input.hit('jump'))document.activeElement.click?.();return}
    if(Input.hit('down')||Input.hit('right'))this.move(1);if(Input.hit('use')||Input.hit('left'))this.move(-1);if(Input.hit('jump')&&document.activeElement.click)document.activeElement.click()},
  get KEYS(){return`<dl class="keysheet">${[['=knob','移动'],['=attack','按住连打'],['=jump','可二段跳'],['=dash',P.spirit()?.id==='lancer'?'冲撞敌人':'能躲攻击'],['技能','变亮可用'],['头像','换英灵'],['摇杆↑↓','技能','斜着出招'],['摇杆↓','=attack','空中下劈'],['摇杆↓','=jump','落下平台'],['=hand','拿、说话、进门'],['=break','分解道具或英灵雕像']].map(r=>`<dt>${r.slice(0,-1).map(k=>k[0]==='='?tc(k.slice(1)):keycap(k)).join('')}</dt><dd>${r.at(-1)}</dd>`).join('')}</dl>`},
  title(intro,wait=0){Game.mode='title';Opening.bridged=wait>0;$('menu').style.setProperty('--wait',wait+'s');wipe=0;const kept=Game.kept();this.open('title',`<div class="logo">${art('ui_logo')}<i class="shine" style="-webkit-mask-image:url(${SRC.ui_logo});mask-image:url(${SRC.ui_logo})"></i></div><p class="motto">从 F 级，到勇者。</p><nav>${[['go',kept?`继续冒险<small>${Game.where(kept)}</small>`:Save.data.runs?'进入协会':'开始冒险'],['set','设置'],['again',Save.data.film?'重看开场':'开场动画']].map(([id,s],i)=>`<button id="${id}" type="button" style="--i:${i}">${s}</button>`).join('')}</nav>${Save.ok?'':'<p class="dim nosave">浏览器不允许存档，关掉页面后进度会丢失。</p>'}`);
    if(intro){if(document.activeElement)document.activeElement.blur()}else $('menu').classList.add('now');Title.enter(intro,wait);
    for(const b of $('menu').querySelectorAll('button'))b.onmouseenter=()=>{if(!Title.busy)b.focus()};
    this.on('go',()=>{Sound.start();Sound.play(null);freshBus();Opening.cut(cv);this.close();Game.resume()});this.on('again',()=>Opening.play());this.on('set',()=>{Sound.start();this.settings()})},
  untitle(){const fan=Title.fan;this.title();if(fan){Title.fan=fan;Sound.play(null)}$('set').focus()},
  /** the smith mends old relics; a mended one can turn up on every later journey */
  forge(){const list=DATA.items.items.filter(i=>i.cost).sort((a,b)=>a.q-b.q||a.cost-b.cost);const draw=foc=>{this.open('guild tight',`<h2>铁匠铺</h2><i class="rule"></i><p class="sub">${art('ui_merit')} 功勋 ${Save.data.merit}　修好的饰品，以后每次冒险都可能找到</p><div class="two">${list.map(x=>{const got=Save.data.relics.includes(x.id);return`<button type="button" class="up ware" id="f_${x.id}" ${got||x.cost>Save.data.merit?'disabled':''}>${itemArt(x)}${named(x)}<span>${x.desc}</span><strong>${got?'已修好':x.cost+art('ui_merit')}</strong></button>`}).join('')}</div><div class="row"><button id="back" type="button">离开</button></div>`);
      for(const x of list)this.on('f_'+x.id,()=>{Save.data.merit-=x.cost;Save.data.relics.push(x.id);Save.write();Sound.fx('anvil');this.toast('修好了：'+x.name);draw('f_'+x.id)});this.on('back',()=>this.close());if(foc&&$(foc)&&!$(foc).disabled)$(foc).focus()};draw()},
  // The altar records discoveries. Only a run can fill the second slot.
  altar(){
    const ids=OPEN(),seen=id=>Save.data.seen.includes(id);
    const peek=id=>{
      const K=SP(id);
      $('peek').innerHTML=seen(id)?`<h4>${K.name}</h4><p>${art('ui_gem'+K.q)} ${K.style}</p>${this.moves(id)}`:
        '<h4>？？？</h4><p>进入蓝色英灵门，清场后在雕像处招募同伴。</p>';
    };
    this.open('guild',`<h2>英灵祭坛</h2><i class="rule"></i><div class="cols altar"><div>${ids.map(id=>
      `<button type="button" class="pk${seen(id)?'':' shut'}" id="a_${id}"><img src="${portrait(id)}" alt=""><span><b>${seen(id)?SP(id).name:'？？？'}</b><em>${id==='sw'?'初始英灵':seen(id)?'已遇见':'尚未遇见'}</em></span></button>`
    ).join('')}<div class="row"><button id="back" type="button">离开</button></div></div><div id="peek"></div></div>`);
    for(const id of ids){
      const show=()=>peek(id);
      $('a_'+id).onfocus=$('a_'+id).onmouseenter=show;
      this.on('a_'+id,show)
    }
    this.on('back',()=>this.close());$('a_sw').focus();peek('sw')
  },
  /** four drinks that stay with him for good, five times each */
  brews(){const C=DATA.town.brewCost,draw=foc=>{this.open('guild',`<h2>炼金店</h2><i class="rule"></i><p class="sub">${art('ui_merit')} 功勋 ${Save.data.merit}　喝下去的，一直留在身上</p>${DATA.town.brews.map(b=>{const l=Save.data.brew[b.id]||0,full=l>=C.length;return`<button type="button" class="up ware" id="p_${b.id}" ${full||Save.data.merit<C[l]?'disabled':''}>${art('pot_'+b.pot)}<b>${b.name}<em class="pips">${C.map((_,i)=>`<i class="${i<l?'on':''}"></i>`).join('')}</em></b><span>每级${b.desc}<br><small class="${full?'lit':'dim'}">五级：${b.best}</small></span><strong>${full?'喝满了':C[l]+art('ui_merit')}</strong></button>`}).join('')}<div class="row"><button id="back" type="button">离开</button></div>`);
    for(const b of DATA.town.brews)this.on('p_'+b.id,()=>{const l=Save.data.brew[b.id]||0;Save.data.merit-=C[l];Save.data.brew={...Save.data.brew,[b.id]:l+1};Save.write();refresh();P.hp=ST.maxHp;Sound.fx('shine');this.toast(l+1===C.length?`${b.name}喝满了：${b.best}`:`${b.name} ${l+1} 级：${b.desc}`);draw('p_'+b.id)});this.on('back',()=>this.close());if(foc&&!$(foc).disabled)$(foc).focus()};draw()},
  tools(){
    const list=Tools.starters(),draw=foc=>{
      const cur=Game.run.tool?.id;
      this.open('guild tight',`<h2>杂货店</h2><i class="rule"></i><p class="sub">出门前免费挑一件普通道具，路上找到更好的可以换。</p>${list.map(t=>`<button type="button" class="up ware" id="o_${t.id}">${art('tb_'+t.id)}<b style="color:${Relic.q(t).color}">${t.name}<br><small>${Relic.q(t).name}</small></b><span>带着：${t.keep}<br>使用：${t.desc}</span><strong>${t.id===cur?'带着':'带上'}</strong></button>`).join('')}<div class="row"><button id="back" type="button">离开</button></div>`);
      for(const t of list)this.on('o_'+t.id,()=>{Save.data.tool=t.id;Save.write();Tools.give(t.id);draw('o_'+t.id)});
      this.on('back',()=>this.close());if(foc)$(foc).focus()
    };draw()
  },
  /** One entry per trinket, grouped by quality. */
  codex(){const qualities=DATA.spirits.qualities,ks=qualities.map((q,i)=>i),n=DATA.items.items.filter(i=>Save.data.found.includes(i.id)).length,draw=k=>{this.open('guild',`<h2>见闻录</h2><i class="rule"></i><p class="sub">出门 ${Save.data.runs} 次，通关 ${Save.data.wins} 次　饰品 ${n}/${DATA.items.items.length}</p><div class="tabs">${ks.map(t=>`<button type="button" id="k_${t}" class="${t===k?'in':''}">${qualities[t].name}</button>`).join('')}</div><div class="three">${DATA.items.items.filter(i=>i.q===k).map(i=>{const ok=Save.data.found.includes(i.id);return`<div class="mine${ok?'':' unk'}">${itemArt(i)}<div>${ok?named(i):'<b>？？？</b>'}<p>${ok?i.desc:i.cost&&!Save.data.relics.includes(i.id)?'要先请铁匠修好':'还没找到'}</p></div></div>`}).join('')}</div><div class="row"><button id="back" type="button">离开</button></div>`);
    for(const t of ks)this.on('k_'+t,()=>draw(t));this.on('back',()=>this.close());$('k_'+k).focus()};draw(ks[0])},
  /** training yard: any spirit, only while you are here */
  trial(){const D=DATA.spirits.spirits;this.open('guild',`<h2>兵器架</h2><i class="rule"></i><p class="sub">在这里随便试，离开训练场就换回原来的英灵</p>${OPEN().map(id=>`<button type="button" class="pk wide" id="t_${id}"><img src="${portrait(id)}" alt=""><span><b>${D[id].name}</b><em>${equippedSkills({id}).map(s=>s.name).join('、')}　上场：${D[id].swap.name}</em></span></button>`).join('')}<div class="row"><button id="back" type="button">离开</button></div>`);
      for(const id of OPEN())this.on('t_'+id,()=>{endSpirit();const o=P.spirits.find(s=>s.id!==id);P.spirits=o?[{id},o]:[{id}];P.cur=0;P.cds=[];P.step=0;this.close();Sound.fx('swap');spark(P.x,P.y-9,26,[Q(id).color,'#ffffff'],140,.45)});this.on('back',()=>this.close())},
  /** a conversation: text types itself out; the first press finishes it, the next one answers */
  talk(n,text){const line=text||pick(n.hushed&&Save.data.quiet?n.hushed:[...n.lines,...Object.entries(n.after||{}).flatMap(([k,l])=>heard(k)?[...l,...l]:[])]),M=((!text&&n.menu)||[]).filter(m=>(m.quiet===undefined||m.quiet===!!Save.data.quiet)&&met(m)&&(m.to===undefined||m.to!==BOUND()&&m.to<=REACHED())),id='npc'+n.id;if(!faces[id]){const c=document.createElement('canvas');c.width=c.height=48;const x=c.getContext('2d');x.imageSmoothingEnabled=false;x.fillStyle='#1c2c48';x.fillRect(0,0,48,48);x.fillStyle='#34588c';for(let j=0;j<24;j++)for(let i=0;i<24;i++)if(Math.hypot(i-12,j-12)/15<BAYER[(j%4)*4+i%4]/16*.8+.2)x.fillRect(i*2,j*2,2,2);n.sheet.startsWith('p_')?x.drawImage(IMG[n.sheet],n.px||16,n.id==='witch'?14:n.tall<22?28:['hall','yard'].includes(n.room)||n.id==='smith'?22:17,48,48,0,2,48,48):x.drawImage(IMG[n.sheet],38,35,24,24,0,2,48,48);faces[id]=c.toDataURL()}
    this.open('talk',`<div class="who"><img src="${faces[id]}" alt=""><h4>${n.name}</h4></div><div class="say"><p id="line"></p><div class="ask">${M.map((m,i)=>`<button type="button" id="m${i}">${m.do==='dash'&&P.spirit()?.id==='lancer'?'教我用冲撞攻击':m.say}</button>`).join('')}<button type="button" id="bye">${M.length?'先走了':'好'}</button></div></div>`);
    let k=0;const el=$('line');clearInterval(this.typing);el.innerHTML=`<span class="ghost">${esc(line)}</span>`;const put=()=>{el.innerHTML=esc(line.slice(0,k))+`<span class="ghost">${esc(line.slice(k))}</span>`};this.typing=setInterval(()=>{if(this.modal!=='talk'||k>=line.length)return clearInterval(this.typing);k++;put();if(k%3===1)Sound.fx('blip')},28);
    const tap=(id,fn)=>{$(id).onclick=()=>{if(k<line.length){k=line.length;put();return}Sound.fx('stamp');fn()}};M.forEach((m,i)=>tap('m'+i,()=>m.do==='none'?this.talk(n,m.reply):ACTIONS[m.do](n,m)));tap('bye',()=>this.close())},
  /** the two spirits talk on the way in: each line types itself out, Esc leaves the rest unsaid */
  who(id){if(DATA.spirits.spirits[id])return[SP(id).name,portrait(id)];const[n,k,x,y,z]=FACES[id];if(!faces[id]){const c=document.createElement('canvas');c.width=c.height=48;const q=c.getContext('2d');q.imageSmoothingEnabled=false;for(let j=0;j<24;j++)for(let i=0;i<24;i++){q.fillStyle=Math.hypot(i-12,j-12)/15<BAYER[(j%4)*4+i%4]/16*.8+.2?'#7a3040':'#2c1424';q.fillRect(i*2,j*2,2,2)}q.drawImage(IMG[k],x,y,z,z,0,0,48,48);faces[id]=c.toDataURL()}return[n,faces[id]]},
  tale(lines,done,end='出发',i=0){const[id,line]=lines[i],last=i===lines.length-1,[nm,face]=this.who(id);this.open('talk',`<div class="who"><img src="${face}" alt=""><h4>${nm}</h4></div><div class="say"><p id="line"></p><div class="ask">${last?'':'<button type="button" id="skiptale">跳过</button>'}<button type="button" id="bye">${last?end:'继续'}</button></div></div>`);$('bye').focus();
    let k=0;const el=$('line'),put=()=>{el.innerHTML=esc(line.slice(0,k))+`<span class="ghost">${esc(line.slice(k))}</span>`};put();clearInterval(this.typing);this.typing=setInterval(()=>{if(this.modal!=='talk'||k>=line.length)return clearInterval(this.typing);k++;put();if(k%3===1)Sound.fx('blip')},28);
    $('bye').onclick=()=>{if(k<line.length){k=line.length;put();return}Sound.fx('stamp');if(last){this.close();done()}else this.tale(lines,done,end,i+1)};if(!last)$('skiptale').onclick=()=>{this.close();done()}},
  // ---- the little map: the lie of the land, who is left, where the doors are
  map(){if(Tomb.deep)return Tomb.map($('map'));const e=$('map'),on=Game.mode==='run'&&!!W.tiles&&!['boss','wait'].includes(Game.phase);if(e.hidden===on)e.hidden=!on;if(!on)return;const K=6,top=62,w=Math.round(W.w/K),h=42,X=v=>Math.round(v/K),Y=v=>Math.round((v-top)/5),x=e.getContext('2d'),R=(c,a,b,m,n)=>{x.fillStyle=c;x.fillRect(a,b,m,n)};
    if(e.width!==w){e.width=w;e.height=h;e.style.width=`calc(var(--p)*${w})`;e.style.height=`calc(var(--p)*${h})`}x.clearRect(0,0,w,h);R('rgba(14,10,20,.74)',0,0,w,h);R('rgba(255,240,200,.14)',X(cam.x),0,X(VW),h);
    for(const[a,b,y]of W.ground){const l=X(a),n=X(b)-l;R('#5a3a2c',l,Y(y),n,h);R('#d09c3c',l,Y(y),n,1)}for(const p of W.plats)R('#b08668',X(p.x),Y(p.y),X(p.w),1);
    const dot=(c,o,a,b)=>{const l=clamp(X(o.x)-(a>>1),1,w-a-1),t=clamp(Y(o.y)-b,1,h-b);R('#0e0a14',l-1,t-1,a+2,b+1);R(c,l,t,a,b)};
    for(const t of W.things)if(t.r)dot(t.door?'#7cd0ff':'#ffd860',t,3,t.door?6:3);for(const f of W.foes)if(f.hp>0)dot('#ff5a48',f,f.d.armor?4:3,f.d.armor?5:3);dot('#ffffff',P,3,5)},
  replaceGear(it,done){const R=Game.run;this.open('gear',`<h2>饰品带满了</h2><i class="rule"></i><p class="sub">换下哪一件，给「${it.name}」腾位置？</p><div class="two">${R.gear.map((id,i)=>`<button type="button" class="up" id="g${i}">${itemArt(ITEM(id))}${named(ITEM(id))}<span>${ITEM(id).desc}</span></button>`).join('')}</div><div class="row"><button id="back" type="button">不换了</button></div>`);R.gear.forEach((_,i)=>this.on('g'+i,()=>{R.gear.splice(i,1);this.close();done()}));this.on('back',()=>this.close())},
  summary(win,up){const R=Game.run,after=DATA.stages.stages[R.stage+1]||{name:'亡者古墓'},next=R.stage+1<DATA.stages.open&&DATA.stages.stages[R.stage+1],nth='一二三四五六'[R.stage+1],m=Math.floor(R.time/60),s=Math.floor(R.time%60);this.open(win?'win':'lose',`<h1>${win?STAGE().name+'，通关':'你倒下了'}</h1><i class="rule"></i><p class="sub">${win?(up?`冒险者等级升到 ${DATA.stages.ranks[Save.data.rank]} 级`:'这条路，你已经走熟了'):`走到第 ${R.idx+1} 间，共 ${STAGE().path.length} 间`}</p><dl class="keysheet"><dt>用时</dt><dd>${m} 分 ${s} 秒</dd><dt>击败</dt><dd>${R.kills}</dd><dt>饰品</dt><dd>${R.gear.length} 件</dd><dt>英灵碎片</dt><dd>${R.shards}</dd><dt>功勋</dt><dd>+${R.merit}</dd></dl><p class="${win?'lit':'dim'}">${win?next?`前面是第${nth}章《${next.name}》。带着现在的饰品和道具，直接往前走？`:`第${nth}章《${STAGE().preview||after.name}》，敬请期待。`:'金币、饰品和道具留在了路上，功勋带回来了。'}</p><div class="row">${win?`${next?'<button id="on" type="button">继续前进</button>':''}<button id="back" type="button">回协会</button>${next?'':'<button id="again" type="button">再来一次</button>'}`:'<button id="again" type="button">再来一次</button><button id="back" type="button">回协会</button>'}</div>`);this.on('on',()=>{this.close();Game.onward()});this.on('back',()=>{this.close();Game.camp()});this.on('again',()=>{this.close();Game.again()})}};
/** who else has something to say: name, picture, and the square cut out of it */
const FACES={sking:['史莱姆王','sking_idle',40,48,48],gking:['哥布林大王','gking_idle',86,64,30],crown:['王冠里的声音','fm_fiend',45,14,44],crown2:['王冠里的声音','fm_fiend',45,14,44],bking:['熊人','bking_idle',84,70,34]};
