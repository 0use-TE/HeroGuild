// What the player may set, and the pause menu where it is set.
const Opt={def:{mus:8,sfx:8,shake:2,nums:1,tclear:5,pads:{}},get(k){const v=(Save.data.set||{})[k];return v===undefined?this.def[k]:v},
  put(k,v){Save.data.set={...Save.data.set,[k]:v};Save.write();this.apply();if(k==='sfx')Sound.fx('blip')},
  /** an old save may still say "muted": that is both volumes at nothing */
  apply(){if(Save.data.muted){Save.data.muted=false;Save.data.set={...Save.data.set,mus:0,sfx:0}}Sound.sv=this.get('sfx')/8;if(Sound.mus)Sound.mus.gain.value=this.get('mus')*.1;cam.k=[0,.5,1][this.get('shake')];digits.off=!this.get('nums');if($('stick'))Touch.lay()},
  ROWS:()=>[['mus','音乐'],['sfx','音效'],['shake','画面震动',['关','弱','强']],['nums','伤害数字',['关','开']],...(Full.able?[['full','全屏',['关','开']]]:[]),...(Touch.on?[['tclear','按键透明度'],['tlay','按键布局','go']]:[])],
  val(k){return k==='full'?+Full.on:this.get(k)},
  set(k,v){if(k==='full'){if(!!v!==Full.on)Full.toggle()}else this.put(k,v)}};
Object.assign(UI,{
  /** at: which page to begin with; from the title there is nobody to show yet */
  pause(at='me'){if(this.modal)return;const t=Game.mode==='title';this.sheet(t?'set':at,()=>this.close(),t)},
  /** out to the main menu. The journey was kept when he came into this room, so "go on" begins the room again */
  home(){this.close();Town.warp=null;Game.boss=null;Game.phase='idle';Game.stop=0;cam.shake=cam.sx=cam.sy=0;this.title();$('go').focus()},
  settings(){const f=document.activeElement&&document.activeElement.id;this.sheet('set',()=>{this.untitle();if(f&&$(f))$(f).focus()},true)},
  sheet(at,out,title){this.out=out;const T=[...(title?[]:[['me','角色']]),['set','设置'],['keys','操作']],run=Game.mode==='run'&&!Studio.on&&!title;
    this.open('pause',`<div class="side"><h2>${title?'设置':'暂停'}</h2><nav><button id="back" type="button">${title?'返回':'继续'}</button>${T.map(([k,n])=>`<button type="button" data-p="${k}">${n}</button>`).join('')}${run?'<button id="quit" class="quit" type="button">回协会</button>':''}${title||Studio.on?'':'<button id="home" type="button">主菜单</button>'}</nav></div><div class="main" id="pg"></div>`);
    this.on('back',()=>this.out());this.on('home',()=>this.home());this.on('quit',()=>{Game.bank();this.close();Game.camp()});for(const b of $('menu').querySelectorAll('[data-p]')){b.onfocus=()=>this.page(b.dataset.p);b.onclick=()=>{Sound.fx('blip');b.focus();this.page(b.dataset.p);const f=$('pg').querySelector('button');if(f&&!Touch.on)f.focus()}}
    for(const b of $('menu').querySelectorAll('.side button'))b.onmouseenter=()=>b.focus();this.at=null;this.page(at);$('back').focus()},
  page(k){if(this.at===k)return;this.at=k;for(const b of $('menu').querySelectorAll('[data-p]'))b.classList.toggle('in',b.dataset.p===k);const e=$('pg');e.innerHTML=k==='set'?'<div id="opts"></div>':k==='keys'?this.KEYS:this.mine();
    if(k==='set')this.opts();if(k==='me')for(const b of e.querySelectorAll('[data-a]')){b.onfocus=b.onmouseenter=()=>{$('about').innerHTML=this.told[+b.dataset.a]}}},
  opts(){const f=document.activeElement?.dataset?.k;$('opts').innerHTML=Opt.ROWS().map(([k,n,L])=>`<button type="button" class="opt" data-k="${k}"><b>${n}</b>${L==='go'?'<span class="go">调位置和大小</span>':L?`<span class="seg">${L.map((s,i)=>`<u data-v="${i}" class="${Opt.val(k)===i?'on':''}">${s}</u>`).join('')}</span>`:`<span class="bar">${Array.from({length:10},(_,i)=>`<u data-v="${i+1}" class="${i<Opt.val(k)?'on':''}"></u>`).join('')}<em>${Opt.val(k)||'关'}</em></span>`}</button>`).join('');
    for(const b of $('opts').children)b.onclick=v=>{if(b.dataset.k==='tlay')return this.arrange();const u=v.target.closest('[data-v]');if(u){const n=+u.dataset.v;this.turn(b.dataset.k,b.querySelector('.bar')&&n===1&&Opt.val(b.dataset.k)===1?0:n)}else if(v.detail===0)this.nudge(b.dataset.k,1,true)};if(f)$('opts').querySelector(`[data-k=${f}]`)?.focus()},
  turn(k,v){Opt.set(k,v);Sound.fx('blip');if(k==='full')setTimeout(()=>{if(this.modal==='pause'&&this.at==='set')this.opts()},250);this.opts()},
  /** the buttons are laid out on the bare picture; afterwards he is back on this page */
  arrange(){Sound.fx('blip');Touch.editing(()=>$('opts').querySelector('[data-k=tlay]')?.focus())},
  nudge(k,d,round){if(k==='tlay')return round?this.arrange():undefined;const L=Opt.ROWS().find(r=>r[0]===k)[2],m=L?L.length-1:10,v=Opt.val(k)+d,n=round&&v>m?0:clamp(v,0,m);if(n!==Opt.val(k))this.turn(k,n)},
  /** who is with you and what you carry: pictures first, the words for the one you point at */
  mine(){const R=Game.run,told=this.told=[],b=(pic,name,desc)=>`<button type="button" data-a="${told.push(`<b>${name}</b><p>${desc}</p>`)-1}">${pic}</button>`,T=R.tool&&TOOL(R.tool.id),p=v=>(v>0?'+':'')+Math.round(v*100)+'%',S=[['攻击',ST.atk],['暴击',ST.crit],['减伤',ST.def],['移速',ST.speed],['冷却',-ST.cd]].filter(o=>o[1]);
    return P.spirits.map(s=>{const K=SP(s.id);return`<div class="hero"><img src="${portrait(s.id)}" alt=""><div><h4 style="color:${Q(s.id).color}">${K.name}</h4><p>${K.style}</p></div><div class="pick">${K.skills.map(k=>b(art('sk_'+k.icon),k.name,k.desc)).join('')}</div></div>`}).join('')
      +`<div class="things"><span>道具</span><div class="pick">${T?b(art('tb_'+T.id),T.name,T.desc):'<i></i>'}</div><span>饰品</span><div class="pick">${Array.from({length:DATA.items.slots},(_,i)=>{const it=R.gear[i]&&ITEM(R.gear[i]);return it?b(itemArt(it),it.name,it.desc):'<i></i>'}).join('')}</div></div><div class="about" id="about"><p>生命 ${Math.ceil(P.hp)}/${ST.maxHp}　${S.map(([n,v])=>`${n} ${p(v)}`).join('　')}</p>${this.setsOn()}${R.card?`<p>占卜　${R.card.name}：${[R.card.good,R.card.bad].filter(Boolean).join('，')}</p>`:''}</div>`},
  /** arrows go to whatever lies that way; on a setting, left and right change it */
  steer(dx,dy){const f=document.activeElement,m=$('menu');if(!m.contains(f))return void $('back').focus();if(dx&&f.dataset.k)return void this.nudge(f.dataset.k,dx);const c=e=>{const r=e.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2,r]},[x,y,r]=c(f),side=!!f.closest('.side');if(side&&dx>0)return void $('pg').querySelector('button')?.focus();let best=null,s=1e9;
    for(const e of m.querySelectorAll('button:not(:disabled)')){if(e===f||dy&&!!e.closest('.side')!==side)continue;const[X,Y]=c(e),a=dx?(X-x)*dx:(Y-y)*dy,b=dx?Math.abs(Y-y):Math.abs(X-x);if(a<4)continue;const q=a+b*(dx?e.closest('.side')?.2:4:side?0:.5);if(q<s){s=q;best=e}}
    if(!best&&dy&&side){const L=[...m.querySelectorAll('.side button')];best=dy>0?L[0]:L.at(-1)}if(best){if(best.closest('.side')&&!side)best=m.querySelector('.side .in')||best;best.focus();if(best.dataset.p)this.page(best.dataset.p)}},
  /** true if the key was for this menu */
  sheetKey(c,rep){if(Touch.edit){if(c==='Escape'&&!rep)Touch.done();return true}const D={KeyW:[0,-1],ArrowUp:[0,-1],KeyS:[0,1],ArrowDown:[0,1],KeyA:[-1,0],ArrowLeft:[-1,0],KeyD:[1,0],ArrowRight:[1,0]}[c];if(D){this.steer(...D);return true}
    if(['KeyE','KeyJ'].includes(c)){if(!rep)document.activeElement.click?.();return true}if(c==='Escape'){const f=document.activeElement,i=$('menu').querySelector('.side .in');if($('pg').contains(f)&&i)i.focus();else this.out();return true}return false}});
