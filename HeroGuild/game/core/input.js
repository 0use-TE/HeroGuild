// Actions, not keys: the rest of the game only asks for "jump", "dash"... The first two keys of each action are the ones the player sees and may change (see Bind); a code that begins with @ is the action itself, pressed on the screen.
const KEYS={left:['KeyA','ArrowLeft'],right:['KeyD','ArrowRight'],down:['KeyS','ArrowDown'],jump:['Space'],dash:['ShiftLeft','Mouse2','KeyK','ShiftRight'],attack:['KeyJ','Mouse0'],
  skill1:['Digit1','KeyU'],skill2:['Digit2','KeyI'],skill3:['Digit3','KeyO'],swap:['KeyQ'],use:['KeyE'],alt:['KeyR'],tool:['KeyF'],pause:['Escape','KeyP'],up:['KeyW','ArrowUp']};
/** the player's own keys. What he changed is kept with the settings */
const Bind={first:JSON.parse(JSON.stringify(KEYS)),
  NAMES:{Space:'空格',ArrowUp:'↑',ArrowDown:'↓',ArrowLeft:'←',ArrowRight:'→',ShiftLeft:'Shift',ShiftRight:'右 Shift',Mouse0:'左键',Mouse1:'中键',Mouse2:'右键',Escape:'Esc',Enter:'回车',Backspace:'退格',Minus:'-',Equal:'=',BracketLeft:'[',BracketRight:']',Semicolon:';',Quote:"'",Comma:',',Period:'.',Slash:'/',Backslash:'\\',Backquote:'`',NumpadEnter:'小回车',NumpadAdd:'小 +',NumpadSubtract:'小 -',NumpadMultiply:'小 *',NumpadDivide:'小 /',NumpadDecimal:'小 .'},
  name(c){return c?this.NAMES[c]||c.replace(/^(Key|Digit)/,'').replace(/^Numpad/,'小 '):'—'},
  /** the key to show for an action */
  of(a){return this.name(KEYS[a][0])},
  /** keys the browser or the menus need for themselves */
  taken:c=>!c||/^(Control|Alt|Meta|OS|F\d|Tab|CapsLock|Escape|ContextMenu|Print|Scroll|Pause|NumLock|Audio|Media|Browser|Launch|Lang|Mouse[3-9])/.test(c),
  /** up is a direction, not a jump. Whoever wants the old way may still put both on one key */
  share:(a,b)=>a==='up'&&b==='jump'||a==='jump'&&b==='up',
  /** give key c to place i of action a. Whoever had it gets the old one in exchange; returns what went wrong, or '' */
  set(a,i,c){if(!c)return '认不出这个键，换一个';if(this.taken(c))return '这个键留给浏览器用，换一个';const L=KEYS[a].slice(0,2),old=L[i],same=L.indexOf(c);if(same===i)return '';if(same>=0){L[same]=old;L[i]=c;if(!old)return '这个键已经是它的了';KEYS[a]=L;return this.keep()}
    const O=Object.keys(KEYS).filter(b=>b!==a&&!this.share(a,b)&&KEYS[b].includes(c));free=b=>old&&!KEYS[b].includes(old)&&!Object.keys(KEYS).some(d=>d!==a&&d!==b&&!this.share(b,d)&&KEYS[d].includes(old));for(const b of O)if(!free(b)&&KEYS[b].length<2)return `「${this.ROWS.find(r=>r[0]===b)[1]}」只剩这个键了，先给它换一个`;
    for(const b of O)KEYS[b]=free(b)?KEYS[b].map(k=>k===c?old:k):KEYS[b].filter(k=>k!==c);L[Math.min(i,L.length)]=c;KEYS[a]=L;return this.keep()},
  ROWS:[['left','向左'],['right','向右'],['up','向上'],['down','向下'],['jump','跳跃'],['dash','冲刺'],['attack','攻击'],['pause','暂停'],['skill1','技能 1'],['skill2','技能 2'],['skill3','技能 3'],['swap','换英灵'],['tool','道具'],['use','互动'],['alt','分解']],
  keep(){const o={};for(const a in KEYS)if(KEYS[a].join()!==this.first[a].join())o[a]=[...KEYS[a]];Opt.put('keys',o);return ''},
  reset(){Opt.put('keys',{})},
  /** from the settings into the game */
  load(o){for(const a in this.first){const L=o&&Array.isArray(o[a])?o[a].filter(c=>typeof c==='string'&&(!this.taken(c)||a==='pause'&&c==='Escape')):[];KEYS[a]=L.length?L:[...this.first[a]]}}};
const PAD={jump:[0],attack:[2],dash:[7,5],skill1:[3],skill2:[1],skill3:[6],swap:[4],use:[12],alt:[8],tool:[10,11],pause:[9],left:[14],right:[15],down:[13],up:[]};
/** is any key of this action down? */
const pressed=a=>down.has('@'+a)||KEYS[a].some(k=>down.has(k));
const down=new Set,edge={},held={},padWas={};
const Input={
  held:a=>!!held[a],
  /** true once per press; stays available for `keep` seconds so early presses still count */
  hit(a,keep=.12){if(edge[a]!==undefined&&edge[a]<=keep){delete edge[a];return true}return false},
  playerPress(a){
    if(Studio.on&&!Back.on&&!UI.modal&&a!=='pause')Studio.takeControl();
    this.press(a)
  },
  press(a){edge[a]=0;held[a]=true},release(a){held[a]=false},clear(){for(const k in edge)delete edge[k];for(const k in held)held[k]=false;down.clear()},
  // Keep skill presses long enough for a short sequence of cast animations.
  skillBuffer:.55,
  step(dt){
    for(const k in edge)if((edge[k]+=dt)>(k.startsWith('skill')?this.skillBuffer:.3))delete edge[k];
    this.pad()
  },
  pad(){const p=navigator.getGamepads&&[...navigator.getGamepads()].find(x=>x&&x.connected);if(!p){for(const a in padWas)if(padWas[a]){padWas[a]=false;SkipHold.release('pad:'+a);this.release(a)}return}for(const a in PAD){let on=PAD[a].some(b=>p.buttons[b]&&p.buttons[b].pressed);if(a==='left')on=on||p.axes[0]<-.4;if(a==='right')on=on||p.axes[0]>.4;if(a==='down')on=on||p.axes[1]>(View.on?.35:.6);if(a==='up')on=on||p.axes[1]<(View.on?-.35:-.55);
    if(on&&!padWas[a]){if(!SkipHold.press('pad:'+a))this.playerPress(a);Game.padUsed=true}else if(!on&&padWas[a]){SkipHold.release('pad:'+a);this.release(a)}padWas[a]=on}}};
/** on an open floor W walks away from the lens, and only the space bar jumps */
const actionOf=c=>c[0]==='@'?c.slice(1):View.on&&KEYS.up.includes(c)?'up':Object.keys(KEYS).find(a=>KEYS[a].includes(c));
const keyDown=c=>{const a=actionOf(c);if(!a)return false;if(!down.has(c)){down.add(c);Input.playerPress(a)}return true},keyUp=c=>{down.delete(c);const a=actionOf(c);if(a&&!pressed(a))Input.release(a)};
/** some keyboards, input methods and remote desktops send a key without saying which one it is: `code` is empty, for the right Shift above all (the left one always has its name). Then it is worked out from what else is known, once, before anybody asks */
const nameless=e=>{if(e.code&&e.code!=='Unidentified')return;const k=e.key||'',n=e.keyCode,c=k==='Shift'||n===16?'ShiftRight':n>=65&&n<=90?'Key'+String.fromCharCode(n):n>=48&&n<=57?'Digit'+(n-48):n>=96&&n<=105?'Numpad'+(n-96):k===' '||n===32?'Space':/^(Arrow\w+|Enter|Escape|Backspace|Home|End|PageUp|PageDown|Insert|Delete)$/.test(k)?k:'';Object.defineProperty(e,'code',{value:c})};
addEventListener('keydown',nameless,true);addEventListener('keyup',nameless,true);
// A hold belongs to the scene where it started. Measure real time, even in a slow Dev preview.
const SkipHold={
  ms:600,starts:new Map(),target:null,keys:new Set(),
  scene(){
    if(Back.on||document.hidden)return null;
    if(Opening.mode==='film')return Opening;
    if(Finale.on)return Finale;
    if(CourtShift.skippable)return Game.boss.fall;
    return Entry.on&&!UI.modal&&Game.boss===Entry.e?Entry.q:null;
  },
  press(id){
    const target=this.scene();
    if(!target)return false;
    if(target!==this.target)this.reset();
    // Boss entrances consume one fresh press. Other films still require a hold.
    if(target===Entry.q){Entry.end();return true}
    this.target=target;
    if(!this.starts.has(id))this.starts.set(id,performance.now());
    this.update();
    return true;
  },
  release(id){
    if(this.starts.delete(id)&&!this.starts.size)this.reset();
  },
  reset(){
    this.target=null;this.starts.clear();
    $('skip').hidden=true;
  },
  update(){
    if(!this.target)return;
    const target=this.target;
    if(this.scene()!==target)return this.reset();
    const progress=(performance.now()-this.starts.values().next().value)/this.ms;
    if(progress<1){
      const el=$('skip');el.hidden=false;
      el.style.setProperty('--fill',Math.floor(progress*60)/60);
      return;
    }
    this.reset();
    if(target===Opening)Opening.dash();
    else if(target===Finale)Finale.close();
    else CourtShift.skip();
  }
};
addEventListener('keydown',e=>{
  if(e.ctrlKey||e.metaKey||e.altKey||Back.on)return;
  const id=e.code||e.key;
  if(SkipHold.keys.has(id)){e.preventDefault();return}
  if(SkipHold.scene()){
    if(!e.repeat){
      SkipHold.keys.add(id);SkipHold.press('key:'+id);
      if(Opening.mode==='film'&&e.code==='KeyM')Sound.start();
    }
    e.preventDefault();return;
  }
  if(Studio.key(e)||Opening.key(e)){e.preventDefault();return}
  if(UI.key(e)){e.preventDefault();return}
  if(!UI.modal&&keyDown(e.code))e.preventDefault();
});
addEventListener('keyup',e=>{
  const id=e.code||e.key;
  SkipHold.keys.delete(id);SkipHold.release('key:'+id);keyUp(e.code);
});
addEventListener('pointerdown',e=>{
  const hit=e.target;
  if(hit!==document.body&&hit!==document.documentElement&&!hit.closest('#stage,#touch'))return;
  if(hit.closest('#menu button,#unmute')||!SkipHold.press('pointer:'+e.pointerId))return;
  e.preventDefault();e.stopPropagation();
  if(hit.hasPointerCapture?.(e.pointerId)===false&&e.isTrusted)hit.setPointerCapture(e.pointerId);
},true);
for(const type of ['pointerup','pointercancel','lostpointercapture'])
  addEventListener(type,e=>SkipHold.release('pointer:'+e.pointerId),true);
document.addEventListener('visibilitychange',()=>{if(document.hidden)SkipHold.reset()});
addEventListener('blur',()=>{
  SkipHold.reset();SkipHold.keys.clear();Input.clear();
  if(Game.playing()&&!Back.on)UI.pause();
});
cv.addEventListener('mousedown',e=>{if(!UI.modal)keyDown('Mouse'+e.button)});addEventListener('mouseup',e=>keyUp('Mouse'+e.button));cv.addEventListener('contextmenu',e=>e.preventDefault());
