// Actions, not keys: the rest of the game only asks for "jump", "dash"... Rebinding means editing KEYS.
const KEYS={left:['KeyA','ArrowLeft'],right:['KeyD','ArrowRight'],down:['KeyS','ArrowDown'],jump:['Space','KeyW','ArrowUp'],dash:['ShiftLeft','ShiftRight','KeyK','Mouse2'],attack:['KeyJ','Mouse0'],
  skill1:['Digit1','KeyU'],skill2:['Digit2','KeyI'],skill3:['Digit3','KeyO'],swap:['KeyQ'],use:['KeyE'],alt:['KeyR'],tool:['KeyF'],pause:['Escape','KeyP'],up:['KeyW','ArrowUp']};
const PAD={jump:[0],attack:[2],dash:[7,5],skill1:[3],skill2:[1],skill3:[6],swap:[4],use:[12],alt:[8],tool:[10,11],pause:[9],left:[14],right:[15],down:[13],up:[]};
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
const actionOf=c=>View.on&&KEYS.up.includes(c)?'up':Object.keys(KEYS).find(a=>KEYS[a].includes(c));
const keyDown=c=>{const a=actionOf(c);if(!a)return false;if(!down.has(c)){down.add(c);Input.press(a)}return true},keyUp=c=>{down.delete(c);const a=actionOf(c);if(a&&!KEYS[a].some(k=>down.has(k)))Input.release(a)};
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;if(Finale.key(e)||Studio.key(e)||Opening.key(e)){e.preventDefault();return}if(UI.key(e)){e.preventDefault();return}if(UI.modal)return;if(keyDown(e.code))e.preventDefault()});
addEventListener('keyup',e=>keyUp(e.code));addEventListener('blur',()=>{Input.clear();if(Game.playing())UI.pause()});
cv.addEventListener('mousedown',e=>{if(!UI.modal)keyDown('Mouse'+e.button)});addEventListener('mouseup',e=>keyUp('Mouse'+e.button));cv.addEventListener('contextmenu',e=>e.preventDefault());
