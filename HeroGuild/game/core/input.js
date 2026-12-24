// Actions, not keys: the rest of the game only asks for "jump", "dash"... The first two keys of each action are the ones the player sees and may change (see Bind); a code that begins with @ is the action itself, pressed on the screen.
const KEYS={left:['KeyA','ArrowLeft'],right:['KeyD','ArrowRight'],down:['KeyS','ArrowDown'],jump:['Space','KeyW','ArrowUp'],dash:['ShiftLeft','Mouse2','KeyK','ShiftRight'],attack:['KeyJ','Mouse0'],
  skill1:['Digit1','KeyU'],skill2:['Digit2','KeyI'],skill3:['Digit3','KeyO'],swap:['KeyQ'],use:['KeyE'],alt:['KeyR'],tool:['KeyF'],pause:['Escape','KeyP'],up:['KeyW','ArrowUp']};
/** the player's own keys. What he changed is kept with the settings */
const Bind={first:JSON.parse(JSON.stringify(KEYS)),
  NAMES:{Space:'空格',ArrowUp:'↑',ArrowDown:'↓',ArrowLeft:'←',ArrowRight:'→',ShiftLeft:'Shift',ShiftRight:'右 Shift',Mouse0:'左键',Mouse1:'中键',Mouse2:'右键',Escape:'Esc',Enter:'回车',Backspace:'退格',Minus:'-',Equal:'=',BracketLeft:'[',BracketRight:']',Semicolon:';',Quote:"'",Comma:',',Period:'.',Slash:'/',Backslash:'\\',Backquote:'`',NumpadEnter:'小回车',NumpadAdd:'小 +',NumpadSubtract:'小 -',NumpadMultiply:'小 *',NumpadDivide:'小 /',NumpadDecimal:'小 .'},
  name(c){return c?this.NAMES[c]||c.replace(/^(Key|Digit)/,'').replace(/^Numpad/,'小 '):'—'},
  /** the key to show for an action */
  of(a){return this.name(KEYS[a][0])},
  /** keys the browser or the menus need for themselves */
  taken:c=>!c||/^(Control|Alt|Meta|OS|F\d|Tab|CapsLock|Escape|ContextMenu|Print|Scroll|Pause|NumLock|Audio|Media|Browser|Launch|Lang|Mouse[3-9])/.test(c),
  /** walking up and jumping may share a key: up is only asked for where there is depth to walk into */
  share:(a,b)=>a==='up'&&b==='jump'||a==='jump'&&b==='up',
  /** give key c to place i of action a. Whoever had it gets the old one in exchange; returns what went wrong, or '' */
  set(a,i,c){if(!c)return '认不出这个键，换一个';if(this.taken(c))return '这个键留给浏览器用，换一个';const L=KEYS[a].slice(0,2),old=L[i],same=L.indexOf(c);if(same===i)return '';if(same>=0){L[same]=old;L[i]=c;if(!old)return '这个键已经是它的了';KEYS[a]=L;return this.keep()}
    const O=Object.keys(KEYS).filter(b=>b!==a&&!this.share(a,b)&&KEYS[b].includes(c));free=b=>old&&!KEYS[b].includes(old)&&!Object.keys(KEYS).some(d=>d!==a&&d!==b&&!this.share(b,d)&&KEYS[d].includes(old));for(const b of O)if(!free(b)&&KEYS[b].length<2)return `「${this.ROWS.find(r=>r[0]===b)[1]}」只剩这个键了，先给它换一个`;
    for(const b of O)KEYS[b]=free(b)?KEYS[b].map(k=>k===c?old:k):KEYS[b].filter(k=>k!==c);L[Math.min(i,L.length)]=c;KEYS[a]=L;return this.keep()},
  ROWS:[['left','向左'],['right','向右'],['up','向上'],['down','向下'],['jump','跳跃'],['dash','冲刺'],['attack','攻击'],['pause','暂停'],['skill1','技能 1'],['skill2','技能 2'],['skill3','技能 3'],['swap','换英灵'],['tool','道具'],['use','互动'],['alt','打碎']],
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
  press(a){edge[a]=0;held[a]=true},release(a){held[a]=false},clear(){for(const k in edge)delete edge[k];for(const k in held)held[k]=false;down.clear()},
  step(dt){for(const k in edge)if((edge[k]+=dt)>.3)delete edge[k];this.pad()},
  pad(){const p=navigator.getGamepads&&[...navigator.getGamepads()].find(x=>x&&x.connected);if(!p){for(const a in padWas)if(padWas[a]){padWas[a]=false;this.release(a)}return}for(const a in PAD){let on=PAD[a].some(b=>p.buttons[b]&&p.buttons[b].pressed);if(a==='left')on=on||p.axes[0]<-.4;if(a==='right')on=on||p.axes[0]>.4;if(a==='down')on=on||p.axes[1]>(View.on?.35:.6);if(a==='up')on=on||p.axes[1]<-.35;
    if(on&&!padWas[a]){this.press(a);Game.padUsed=true}else if(!on&&padWas[a])this.release(a);padWas[a]=on}}};
/** on an open floor W walks away from the lens, and only the space bar jumps */
const actionOf=c=>c[0]==='@'?c.slice(1):View.on&&KEYS.up.includes(c)?'up':Object.keys(KEYS).find(a=>KEYS[a].includes(c));
const keyDown=c=>{const a=actionOf(c);if(!a)return false;if(!down.has(c)){down.add(c);Input.press(a)}return true},keyUp=c=>{down.delete(c);const a=actionOf(c);if(a&&!pressed(a))Input.release(a)};
/** some keyboards, input methods and remote desktops send a key without saying which one it is: `code` is empty, for the right Shift above all (the left one always has its name). Then it is worked out from what else is known, once, before anybody asks */
const nameless=e=>{if(e.code&&e.code!=='Unidentified')return;const k=e.key||'',n=e.keyCode,c=k==='Shift'||n===16?'ShiftRight':n>=65&&n<=90?'Key'+String.fromCharCode(n):n>=48&&n<=57?'Digit'+(n-48):n>=96&&n<=105?'Numpad'+(n-96):k===' '||n===32?'Space':/^(Arrow\w+|Enter|Escape|Backspace|Home|End|PageUp|PageDown|Insert|Delete)$/.test(k)?k:'';Object.defineProperty(e,'code',{value:c})};
addEventListener('keydown',nameless,true);addEventListener('keyup',nameless,true);
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;if(Back.on)return;if(Finale.key(e)||Studio.key(e)||Opening.key(e)){e.preventDefault();return}if(UI.key(e)){e.preventDefault();return}if(UI.modal)return;if(keyDown(e.code))e.preventDefault()});
addEventListener('keyup',e=>keyUp(e.code));addEventListener('blur',()=>{Input.clear();if(Game.playing()&&!Back.on)UI.pause()});
cv.addEventListener('mousedown',e=>{if(!UI.modal)keyDown('Mouse'+e.button)});addEventListener('mouseup',e=>keyUp('Mouse'+e.button));cv.addEventListener('contextmenu',e=>e.preventDefault());
