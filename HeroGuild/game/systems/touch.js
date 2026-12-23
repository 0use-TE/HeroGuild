// Playing with thumbs: a stick on the left, buttons on the right, and the whole screen. Shown only where a finger has touched the page.
// Every button stands for a key, so the rest of the game cannot tell the difference. Places are counted in hundredths of the screen's shorter side, from the bottom right corner.
const root=document.documentElement;
const Full={
  get able(){return!!(root.requestFullscreen||root.webkitRequestFullscreen)},get on(){return!!(document.fullscreenElement||document.webkitFullscreenElement)},
  /** opened from the home screen: there is nothing left to hide */
  get app(){return navigator.standalone===true||matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches&&!this.on},
  async go(){if(!this.able)return this.tell();try{await(root.requestFullscreen?root.requestFullscreen({navigationUI:'hide'}):root.webkitRequestFullscreen());if(screen.orientation&&screen.orientation.lock)await screen.orientation.lock('landscape').catch(()=>{})}catch{if(!this.on)this.tell()}},
  toggle(){if(this.on)(document.exitFullscreen||document.webkitExitFullscreen).call(document);else this.go()},
  tell(){$('fulltip').hidden=false}};
const Touch={on:false,asked:false,stick:null,keys:new Set,was:'',icons:[],
  //      name     key       from the right, from the bottom, how wide, picture (tc_*; a rim is laid over what changes)
  PADS:[['attack','KeyJ',20,20,26,'attack'],['jump','Space',45,13,20,'jump'],['dash','ShiftLeft',43,34,20,'dash'],['s0','Digit1',25,48,19,'rim'],['s1','Digit2',45,56,19,'rim'],['s2','Digit3',64,31,19,'rim'],['tool','KeyF',65,11,16,'rim2'],['swap','KeyQ',8.5,38,14,'rim2'],['use','KeyE',21,69,20,'hand'],['alt','KeyR',42,75,17,'break']],
  setup(){const t=$('touch');t.innerHTML=`<div id="thumb"></div><div id="stick" style="background-image:url(${SRC.tc_stick})"><i style="background-image:url(${SRC.tc_knob})"></i></div>`+this.PADS.map(([n,,r,b,d,w])=>`<div class="tb" id="t_${n}" style="right:calc(${r-d/2}*var(--u) + env(safe-area-inset-right));bottom:calc(${b-d/2}*var(--u));width:calc(${d}*var(--u));height:calc(${d}*var(--u))">${w.startsWith('rim')?n==='swap'?'<img alt="">':'<canvas width="26" height="26"></canvas>':''}<u style="background-image:url(${SRC['tc_'+w]})"></u>${n==='swap'?`<s style="background-image:url(${SRC.tc_turn})"></s>`:''}<b></b></div>`).join('');
    for(const[n,key]of this.PADS){const e=$('t_'+n);const up=v=>{v.preventDefault();e.classList.remove('in');keyUp(key)};e.addEventListener('pointerdown',v=>{v.preventDefault();e.setPointerCapture(v.pointerId);e.classList.add('in');keyDown(key)});for(const k of['pointerup','pointercancel','lostpointercapture'])e.addEventListener(k,up)}
    // the stick comes to wherever the thumb lands on the left of the screen
    const z=$('thumb'),end=v=>{if(!this.stick||v.pointerId!==this.stick.id)return;this.stick=null;this.lean(0,0);$('stick').style.transform='';$('stick').classList.remove('in');$('stick').firstChild.style.transform=''};
    z.addEventListener('pointerdown',v=>{v.preventDefault();if(this.stick)return;z.setPointerCapture(v.pointerId);const b=$('stick'),q=b.getBoundingClientRect(),x=Math.max(v.clientX,q.width/2),y=Math.min(v.clientY,innerHeight-q.height/2);this.stick={id:v.pointerId,x,y,r:q.width*.36};b.style.transform=`translate(${x-q.left-q.width/2}px,${y-q.top-q.height/2}px)`;b.classList.add('in');this.pull(v)});
    z.addEventListener('pointermove',v=>{if(this.stick&&v.pointerId===this.stick.id)this.pull(v)});for(const k of['pointerup','pointercancel','lostpointercapture'])z.addEventListener(k,end);
    for(const k of['pause','full'])$('t_'+k).style.backgroundImage=`url(${SRC['tc_'+k]})`;
    $('t_pause').addEventListener('pointerdown',v=>{v.preventDefault();Input.press('pause');Input.release('pause')});
    for(const id of['t_full','turnfull'])$(id).addEventListener('click',()=>Full.toggle());$('fulltip').addEventListener('click',()=>{$('fulltip').hidden=true});
    // a touch must not also arrive as a mouse click on the picture, which would swing the sword
    cv.addEventListener('touchstart',e=>e.preventDefault(),{passive:false});for(const k of['gesturestart','dblclick'])document.addEventListener(k,e=>e.preventDefault());$('touch').addEventListener('contextmenu',e=>e.preventDefault());
    addEventListener('pointerdown',e=>{if(e.pointerType==='touch')this.show(true)},true);addEventListener('keydown',e=>{if(e.isTrusted&&actionOf(e.code))this.show(false)},true);
    // phones only let sound begin when the finger is lifted
    addEventListener('pointerup',e=>{if(e.pointerType!=='touch')return;Sound.start();if(!this.asked&&Full.able&&!Full.on&&!Full.app){this.asked=true;Full.go()}},true);
    $('film').addEventListener('pointerdown',()=>{if(!Finale.on||Finale.t<.5)return;if(Finale.t>FILM.TEASE||performance.now()-(this.leave||0)<2500)Finale.leave();else{this.leave=performance.now();$('skip').textContent='再点一下跳过'}});
    for(const k of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(k,()=>{UI.fit();Opening.fit()});
    if(matchMedia('(pointer:coarse)').matches)this.show(true)},
  show(v){if(v===this.on||v&&Studio.on)return;this.on=v;document.body.classList.toggle('touch',v);UI.sized=null;$('skip').textContent=v?'点一下跳过':'按任意键跳过';if(!v)this.free()},
  pull(v){const s=this.stick,dx=v.clientX-s.x,dy=v.clientY-s.y,l=Math.hypot(dx,dy)||1,k=Math.min(1,s.r/l);$('stick').firstChild.style.transform=`translate(${dx*k}px,${dy*k}px)`;this.lean(dx/s.r,dy/s.r)},
  /** in the houses and the street there is depth to walk into; in a fight up means nothing, so that nobody jumps by accident */
  lean(x,y){const K=this.keys=new Set;if(x<-.28)K.add('KeyA');if(x>.28)K.add('KeyD');if(y>(View.on?.35:.55))K.add('KeyS');if(y<-.4&&(Hall.on()||View.on))K.add('KeyW');this.hold()},
  hold(){for(const c of['KeyA','KeyD','KeyS','KeyW']){const w=this.keys.has(c);if(w&&!down.has(c))keyDown(c);else if(!w&&down.has(c))keyUp(c)}},
  free(){this.stick=null;this.keys=new Set;for(const[,k]of this.PADS)keyUp(k);for(const c of['KeyA','KeyD','KeyS','KeyW'])keyUp(c);for(const e of $('touch').querySelectorAll('.in'))e.classList.remove('in');$('stick').style.transform='';$('stick').firstChild.style.transform=''},
  /** every frame: which buttons mean something just now, and how long the skills still need */
  step(){if(!this.on)return;const turn=innerHeight>innerWidth;if($('turn').hidden===turn)$('turn').hidden=!turn;if(turn&&Game.playing())UI.pause();
    const film=Opening.mode==='film'||Finale.on,play=!turn&&!film&&!Opening.mode&&Game.mode!=='title'&&!UI.modal,home=Hall.on(),R=Game.run,T=R&&R.tool,t=UI.target;if($('touch').hidden===play){$('touch').hidden=!play;if(!play)this.free()}
    $('t_pause').hidden=!play;$('t_full').hidden=Full.app||turn;if(this.wide!==Full.on){this.wide=Full.on;$('t_full').style.backgroundImage=`url(${SRC[Full.on?'tc_unfull':'tc_full']})`}if(!play)return;if(this.stick)this.hold();
    const see=[home,!!t,!!(t&&t.alt),!!(T&&!home),!!P.spirits[1]&&!home].join();if(see!==this.was){this.was=see;for(const n of['attack','s0','s1','s2'])$('t_'+n).hidden=home;$('t_use').hidden=!t;$('t_alt').hidden=!(t&&t.alt);$('t_tool').hidden=!T||home;$('t_swap').hidden=!P.spirits[1]||home}
    // the same button is a door, a word with somebody, the ring of stones or simply a hand
    const kind=!t?this.kind:t.ring?'warp':t.door||t.way?'door':t.n?'talk':'hand';if(kind!==this.kind){this.kind=kind;$('t_use').children[0].style.backgroundImage=`url(${SRC['tc_'+kind]})`}
    if(home)return;const ink=(n,k,draw,num)=>{const e=$('t_'+n);if(e.look===k)return;e.look=k;const x=e.firstChild.getContext('2d');x.clearRect(0,0,26,26);draw(x);e.lastChild.textContent=num;e.classList.toggle('wait',!!num)};
    UI.slots.forEach((o,i)=>ink('s'+i,o.s.icon+o.last+o.num.textContent,x=>x.drawImage(o.x.canvas,0,0),o.num.textContent));
    if(T){const n=T.cd>0?Math.ceil(T.cd):'';ink('tool',T.id+n,x=>{const im=IMG['tb_'+T.id];x.drawImage(im,13-im.width/2|0,13-im.height/2|0)},n)}
    const O=P.spirits[P.cur^1];if(O){const e=$('t_swap');if(e.who!==O.id){e.who=O.id;e.firstChild.src=portrait(O.id)}const n=P.swapCd>0?String(Math.ceil(P.swapCd)):'';if(e.lastChild.textContent!==n){e.lastChild.textContent=n;e.classList.toggle('wait',!!n)}}}};
