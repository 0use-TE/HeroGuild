// Playing with thumbs: a stick on the left, buttons on the right, and the whole screen. Shown only where a finger has touched the page.
// Every button stands for an action, so the rest of the game cannot tell the difference. Places are counted in hundredths of the screen's shorter side, from the bottom right corner.
const root=document.documentElement;
const Full={
  get able(){
    if(this.on)return true;
    if(this.app)return false;
    return !!(root.requestFullscreen&&document.fullscreenEnabled!==false||
      root.webkitRequestFullscreen&&document.webkitFullscreenEnabled!==false);
  },
  get on(){return!!(document.fullscreenElement||document.webkitFullscreenElement)},
  /** opened from the home screen: there is nothing left to hide */
  get app(){return navigator.standalone===true||matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches&&!this.on},
  async toggle(){
    if(!this.able)return;
    try{
      if(this.on)return await(document.exitFullscreen||document.webkitExitFullscreen).call(document);
      if(root.requestFullscreen&&document.fullscreenEnabled!==false)await root.requestFullscreen({navigationUI:'hide'});
      else await root.webkitRequestFullscreen();
      if(this.on&&screen.orientation?.lock)await screen.orientation.lock('landscape').catch(()=>{});
    }catch{if(!this.on)UI.toast('全屏不可用，可以直接横屏玩')}
  }};
const Touch={on:false,stick:null,keys:new Set,was:'',icons:[],
  //      name     key       side, from there, from the bottom, how wide, picture (tc_*; a rim is laid over what changes), what it is called while it is being moved. The skills climb round the thumb: one lowest, three highest
  PADS:[['attack','@attack','r',16,16,20,'attack','攻击'],['jump','@jump','r',35.5,10.5,15.5,'jump','跳跃'],['dash','@dash','r',33.5,27,15.5,'dash','冲刺'],['s0','@skill1','r',50,24,15,'rim','技能 1'],['s1','@skill2','r',44,40,15,'rim','技能 2'],['s2','@skill3','r',29,45,15,'rim','技能 3'],['tool','@tool','r',51,8.5,13,'rim2','道具'],['swap','@swap','r',8.5,72,13,'rim2','换人'],['use','@use','r',17,55,16,'hand','互动'],['alt','@alt','r',33,60,14,'break','分解']],
  STICK:['l',21,21,30],
  // ---- where everything is: his own places are kept with the settings, whatever he never moved stays where it was meant to be
  el:n=>$(n==='stick'?n:'t_'+n),
  spot(n){return Opt.get('pads')[n]||(n==='stick'?this.STICK:this.PADS.find(p=>p[0]===n).slice(2,6))},
  lay(){const m=Math.min(innerWidth,innerHeight)/100,W=innerWidth/m,H=innerHeight/m;root.style.setProperty('--touch-unit',m+'px');for(const n of['stick',...this.PADS.map(p=>p[0])]){let[s,x,y,d]=this.spot(n);x=clamp(x,d/2,W-d/2);y=clamp(y,d/2,H-d/2);const e=this.el(n).style,far=`calc(${x-d/2}*var(--u) + env(safe-area-inset-${s==='l'?'left':'right'}))`;e.left=s==='l'?far:'auto';e.right=s==='l'?'auto':far;e.bottom=`calc(${y-d/2}*var(--u))`;e.width=e.height=`calc(${d}*var(--u))`;
      // the half of the screen where the thumb may land goes with the stick
      if(n==='stick'){const right=(s==='l'?x:W-x)>W/2,z=$('thumb').style;z.left=right?'auto':'0';z.right=right?'0':'auto'}}
    $('touch').style.setProperty('--a',1-Opt.get('tclear')*.085)},
  // ---- moving them about
  edit:null,
  /** back: what to do when he is done */
  editing(back){this.edit={back,n:null,drag:null};this.free();$('menu').hidden=true;$('touch').hidden=false;$('touch').classList.add('edit');for(const[n]of this.PADS)$('t_'+n).hidden=false;$('t_pause').hidden=$('t_full').hidden=true;$('tedit').hidden=false;this.choose(null)},
  choose(n){this.edit.n=n;for(const e of $('touch').querySelectorAll('.sel'))e.classList.remove('sel');if(n)this.el(n).classList.add('sel');$('te_say').textContent=n?(n==='stick'?'摇杆':this.PADS.find(p=>p[0]===n)[7])+'　拖动换位置，点加减调大小':'拖动按键换位置；没有选中时，加减会调全部'},
  move(n,s){Opt.put('pads',{...Opt.get('pads'),[n]:s})},
  /** one or all of them, a little wider or smaller; all together also draw closer or further apart */
  size(k){const E=this.edit;if(E.n){const[s,x,y,d]=this.spot(E.n);return this.move(E.n,[s,x,y,clamp(d*k,8,50)])}const L=['stick',...this.PADS.map(p=>p[0])],S=L.map(n=>this.spot(n));if(S.some(a=>a[3]*k<8||a[3]*k>50))return;Opt.put('pads',Object.fromEntries(L.map((n,i)=>[n,[S[i][0],...S[i].slice(1).map(v=>v*k)]])))},
  done(){const b=this.edit.back;this.edit=null;$('touch').classList.remove('edit');$('tedit').hidden=true;$('touch').hidden=true;this.was='';for(const e of $('touch').querySelectorAll('.sel'))e.classList.remove('sel');$('menu').hidden=false;b()},
  arrange(){const t=$('touch'),m=()=>Math.min(innerWidth,innerHeight)/100;
    t.addEventListener('pointerdown',v=>{const E=this.edit;if(!E||v.target.closest('#tedit'))return;v.preventDefault();v.stopPropagation();if(E.drag)return;const e=v.target.closest('.tb,#stick');if(!e)return this.choose(null);const n=e.id==='stick'?'stick':e.id.slice(2),r=e.getBoundingClientRect();t.setPointerCapture(v.pointerId);this.choose(n);E.drag={id:v.pointerId,dx:v.clientX-r.left-r.width/2,dy:v.clientY-r.top-r.height/2,x:v.clientX,y:v.clientY,e,far:false}},true);
    t.addEventListener('pointermove',v=>{const D=this.edit&&this.edit.drag;if(!D||v.pointerId!==D.id)return;if(!D.far&&Math.hypot(v.clientX-D.x,v.clientY-D.y)<6)return;D.far=true;D.e.style.transform=`translate(${v.clientX-D.x}px,${v.clientY-D.y}px)`},true);
    const end=v=>{const E=this.edit,D=E&&E.drag;if(!D||v.pointerId!==D.id)return;E.drag=null;D.e.style.transform='';if(!D.far||v.type==='pointercancel')return;const u=m(),d=this.spot(E.n)[3],W=innerWidth,cs=getComputedStyle($('tedit')),in_=s=>parseFloat(cs.getPropertyValue(s==='l'?'padding-left':'padding-right'))||0,x=v.clientX-D.dx,y=innerHeight-(v.clientY-D.dy),s=x<W/2?'l':'r';this.move(E.n,[s,clamp((s==='l'?x-in_(s):W-x-in_(s))/u,d/2,W/u-d/2),clamp(y/u,d/2,innerHeight/u-d/2),d])};
    for(const k of['pointerup','pointercancel'])t.addEventListener(k,end,true);
    const b=(id,fn)=>$(id).addEventListener('click',()=>{Sound.fx('blip');fn()});b('te_less',()=>this.size(1/1.1));b('te_more',()=>this.size(1.1));b('te_back',()=>{Opt.put('pads',{});this.choose(null)});b('te_done',()=>this.done());addEventListener('resize',()=>this.lay())},
  setup(){const t=$('touch');t.innerHTML=`<div id="tedit" hidden><p id="te_say"></p><div><button type="button" id="te_less" aria-label="小一点">－</button><button type="button" id="te_more" aria-label="大一点">＋</button><button type="button" id="te_back">恢复默认</button><button type="button" id="te_done">完成</button></div></div><div id="thumb"></div><div id="stick" style="background-image:url(${SRC.tc_stick})"><i style="background-image:url(${SRC.tc_knob})"></i></div>`+this.PADS.map(([n,,,,,,w,says])=>`<div class="tb" id="t_${n}" data-n="${says}">${w.startsWith('rim')?n==='swap'?'<img alt="">':'<canvas width="26" height="26"></canvas>':''}<u style="background-image:url(${SRC['tc_'+w]})"></u><b></b></div>`).join('');
    for(const[n,key]of this.PADS){const e=$('t_'+n);const up=v=>{v.preventDefault();e.classList.remove('in');keyUp(key)};e.addEventListener('pointerdown',v=>{v.preventDefault();e.setPointerCapture(v.pointerId);e.classList.add('in');keyDown(key)});for(const k of['pointerup','pointercancel','lostpointercapture'])e.addEventListener(k,up)}
    this.arrange();this.lay();
    // the stick comes to wherever the thumb lands on its side of the screen
    const z=$('thumb'),end=v=>{if(!this.stick||v.pointerId!==this.stick.id)return;this.stick=null;this.lean(0,0);$('stick').style.transform='';$('stick').classList.remove('in');$('stick').firstChild.style.transform=''};
    z.addEventListener('pointerdown',v=>{v.preventDefault();if(this.stick)return;z.setPointerCapture(v.pointerId);const b=$('stick'),q=b.getBoundingClientRect(),x=Math.max(v.clientX,q.width/2),y=Math.min(v.clientY,innerHeight-q.height/2);this.stick={id:v.pointerId,x,y,r:q.width*.36};b.style.transform=`translate(${x-q.left-q.width/2}px,${y-q.top-q.height/2}px)`;b.classList.add('in');this.pull(v)});
    z.addEventListener('pointermove',v=>{if(this.stick&&v.pointerId===this.stick.id)this.pull(v)});for(const k of['pointerup','pointercancel','lostpointercapture'])z.addEventListener(k,end);
    for(const k of['pause','full'])$('t_'+k).style.backgroundImage=`url(${SRC['tc_'+k]})`;
    $('t_pause').addEventListener('pointerdown',v=>{v.preventDefault();Input.press('pause');Input.release('pause')});
    $('t_full').addEventListener('click',()=>Full.toggle());
    // a touch must not also arrive as a mouse click on the picture, which would swing the sword
    cv.addEventListener('touchstart',e=>e.preventDefault(),{passive:false});for(const k of['gesturestart','dblclick'])document.addEventListener(k,e=>e.preventDefault());$('touch').addEventListener('contextmenu',e=>e.preventDefault());
    addEventListener('pointerdown',e=>{if(e.pointerType==='touch')this.show(true)},true);addEventListener('keydown',e=>{if(e.isTrusted&&actionOf(e.code))this.show(false)},true);
    // phones only let sound begin when the finger is lifted
    addEventListener('pointerup',e=>{if(e.pointerType==='touch')Sound.start()},true);
    for(const k of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(k,()=>{UI.fit();Opening.fit()});
    if(matchMedia('(pointer:coarse)').matches)this.show(true)},
  show(v){if(v===this.on||v&&Studio.on)return;this.on=v;document.body.classList.toggle('touch',v);UI.sized=null;if(!v)this.free();if(UI.modal==='pause'&&UI.at==='keys'&&!this.edit&&!UI.asking){UI.at=null;UI.page('keys')}},   // the page of the controls follows whichever he uses
  pull(v){const s=this.stick,dx=v.clientX-s.x,dy=v.clientY-s.y,l=Math.hypot(dx,dy)||1,k=Math.min(1,s.r/l);$('stick').firstChild.style.transform=`translate(${dx*k}px,${dy*k}px)`;this.lean(dx/s.r,dy/s.r)},
  /** in the houses and the street there is depth to walk into; in a fight up and down aim, and it takes a firm push so that nobody aims by accident while running */
  lean(x,y){this.tilt=[x,y];const K=this.keys=new Set;if(x<-.28)K.add('@left');if(x>.28)K.add('@right');if(y>(View.on?.35:.55))K.add('@down');if(y<(Hall.on()||View.on||drawing()?-.4:-.55))K.add('@up');this.hold()},
  hold(){for(const c of['@left','@right','@down','@up']){const w=this.keys.has(c);if(w&&!down.has(c))keyDown(c);else if(!w&&down.has(c))keyUp(c)}},
  free(){this.stick=this.tilt=null;this.keys=new Set;for(const[,k]of this.PADS)keyUp(k);for(const c of['@left','@right','@down','@up'])keyUp(c);for(const e of $('touch').querySelectorAll('.in'))e.classList.remove('in');$('stick').style.transform='';$('stick').firstChild.style.transform=''},
  /** every frame: which buttons mean something just now, and how long the skills still need */
  step(){if(!this.on)return;const turn=innerHeight>innerWidth;if($('turn').hidden===turn)$('turn').hidden=!turn;if(turn&&Game.playing())UI.pause();
    if(this.edit)return;
    const film=Opening.mode==='film'||Finale.on||Entry.on||CourtShift.active,play=!turn&&!film&&!Opening.mode&&Game.mode!=='title'&&!UI.modal,home=Hall.on(),R=Game.run,T=R&&R.tool,t=UI.target;if($('touch').hidden===play){$('touch').hidden=!play;if(!play)this.free()}
    $('t_pause').hidden=!play;$('t_full').hidden=turn||film||!Full.able;if(this.wide!==Full.on){this.wide=Full.on;$('t_full').style.backgroundImage=`url(${SRC[Full.on?'tc_unfull':'tc_full']})`}if(!play)return;if(this.stick)this.tilt?this.lean(...this.tilt):this.hold();
    const see=[home,!!t,!!(t&&t.alt&&!t.duplicate),!!(T&&!home),!!P.spirits[1]&&!home].join();if(see!==this.was){this.was=see;for(const n of['attack','s0','s1','s2'])$('t_'+n).hidden=home;$('t_use').hidden=!t;$('t_alt').hidden=!(t&&t.alt&&!t.duplicate);$('t_tool').hidden=!T||home;$('t_swap').hidden=!P.spirits[1]||home}
    // the same button is a door, a word with somebody, the ring of stones or simply a hand
    const kind=!t?this.kind:t.ring?'warp':t.door||t.way?'door':t.n?'talk':t.duplicate?'break':'hand';if(kind!==this.kind){this.kind=kind;$('t_use').children[0].style.backgroundImage=`url(${SRC['tc_'+kind]})`}
    if(home)return;const ink=(n,k,draw,num,busy=!!num)=>{const e=$('t_'+n);if(e.look===k)return;e.look=k;const x=e.firstChild.getContext('2d');x.clearRect(0,0,26,26);draw(x);e.lastChild.textContent=num;e.classList.toggle('wait',busy)};
    UI.slots.forEach((o,i)=>ink('s'+i,(o.icon||o.s.icon)+'/'+o.bar+'/'+o.last+o.num.textContent,x=>x.drawImage(o.x.canvas,0,0),o.num.textContent,o.last>0));
    if(T){const n=UI.count3(T.cd),k=UI.tk;ink('tool',T.id+k+'|'+n,x=>{const im=IMG['tb_'+T.id];x.drawImage(im,13-im.width/2|0,13-im.height/2|0);x.globalCompositeOperation='source-atop';UI.shade(x,k);x.globalCompositeOperation='source-over'},n,k>0)}
    const O=P.spirits[P.cur^1];if(O){const e=$('t_swap');if(e.who!==O.id){e.who=O.id;e.firstChild.src=portrait(O.id)}const n=UI.count3(P.swapCd);if(e.lastChild.textContent!==n)e.lastChild.textContent=n;e.classList.toggle('wait',P.swapCd>0)}}};
