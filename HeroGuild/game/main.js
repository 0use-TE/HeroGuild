// Fixed 60 Hz steps, so the game plays the same on any screen.
const DT=1/60;let acc=0,last=0;
// while a blow freezes the picture, keys pressed in that moment do not grow old
function step(){Input.step(Game.stop>0&&!UI.modal?0:DT);if(wipe>0)wipe-=DT*2.6;if(Game.mode==='title'){Title.step(DT);if(Title.busy)Input.clear();else UI.pad();return}if(UI.modal){UI.pad();if(Game.mode==='camp')W.t+=DT;return}
  if(Tarot.real){W.t+=DT;Tarot.step(DT);return}
  if(!Town.warp&&Input.hit('pause')){UI.pause();return}stepShake(DT);if(Game.stop>0){Game.stop-=DT;return}if(Fall.k&&!Fall.tick(DT))return;
  W.t+=DT;if(Hall.on()){if(Town.warp){Town.warping(DT);if(!Hall.on())return}else Hall.walk(DT);Hall.flock(DT);cam.x=lerp(cam.x,clamp(P.x+P.dir*14-160,0,Hall.w-320),.08);cam.y=0;stepFx(DT);if(!P.air2&&!Town.warp)UI.act();return}if(Tarot.on){Tarot.step(DT);return}if(Entry.on){Entry.step(DT);return}if(CourtShift.active)CourtShift.steady(DT);else moveHero(DT);stepFoes(DT);stepShots(DT);stepZones(DT);Game.step(DT);Studio.step(DT);
  if(Back.on||Finale.on)return;
  stepFx(DT);UI.act();
  // it looks ahead only when he really walks that way, not at every turn of a fight; and a hop does not lift it, only a new floor or a high leap
  if(!P.act&&!P.push&&Math.abs(P.vx)>20)cam.look=lerp(cam.look,sign(P.vx)*18,.04);cam.floor=P.on||P.y>cam.floor?P.y:Math.max(P.y,Math.min(cam.floor,P.y+58));
  const tx=CourtShift.camera(clamp(P.x+actShift()+cam.look-VW/2,0,Math.max(0,W.w-VW))),ty=clamp(cam.floor-112,0,W.h-VH);cam.x+=clamp((tx-cam.x)*.11,-6,6);cam.y+=clamp((ty-cam.y)*.09,-6,6)}
function paint(){if(Game.mode==='title'){Title.draw();drawWipe();UI.hud();return}if(Hall.on()){Hall.draw();if(Tarot.real){g.setTransform(2,0,0,2,0,0);Tarot.draw()}drawWipe();UI.hud();return}// where the camera is gets decided here, once: whole pixels in cam.x, the rest in cam.fx, and every layer and everybody goes by these
  const x=cam.x,y=cam.y,X=clamp(x+cam.sx,0,Math.max(0,W.w-VW)),Y=clamp(y+cam.sy,0,Math.max(0,W.h-VH));cam.x=Math.floor(X);cam.y=Math.floor(Y);cam.fx=X-cam.x;cam.fy=Y-cam.y;if(CourtShift.falling){
    CourtShift.fallFrame();cam.x=x;cam.y=y;cam.fx=cam.fy=0;UI.hud();return;
  }
  if(Crypt.active)Crypt.draw();else if(Tomb.active)Tomb.draw();else if(View.active)View.room();else drawRoom();
  Feel.back();Fall.behind();if(!View.active)drawZones(true);if(!Tomb.active||!View.active)for(const t of W.things)t.draw();if(View.active){View.people();View.fx()}else{for(const e of W.foes)drawFoe(e);drawHero();for(const s of W.shots)drawShot(s);drawZones();drawFx()}if(Tomb.active&&Tomb.part==='climb')Climb.front();Feel.front();Feel.lens();Studio.draw();View.active?View.nums():drawNums();g.restore();cam.x=x;cam.y=y;cam.fx=cam.fy=0;Tarot.draw();drawWipe();UI.hud()}
const draw=()=>{g.begin();g.setTransform(2,0,0,2,0,0);paint();g.end()};
// Sixty steps a second, but a screen may show 144 pictures. So before a step everybody's place is noted, and a picture that falls between two steps shows them on the way from the one to the other.
const movers=()=>[P,cam,...W.foes,...W.shots,...W.zones.filter(z=>z.at).map(z=>z.at),...parts,...nums,...(Hall.on()?[...Hall.folk,...Hall.birds]:[])];
function note(){for(const o of movers()){o._x=o.x;o._y=o.y;o._z=o.z;o._d=o.dz}}
function between(a,fn){const L=[];if(a<1)for(const o of movers()){if(o._x===undefined||Math.abs(o.x-o._x)>30||Math.abs(o.y-o._y)>40)continue;L.push([o,o.x,o.y,o.z,o.dz]);o.x=lerp(o._x,o.x,a);o.y=lerp(o._y,o.y,a);if(o.z!==undefined&&o._z!==undefined&&Math.abs(o.z-o._z)<30)o.z=lerp(o._z,o.z,a);if(o.dz!==undefined&&o._d!==undefined)o.dz=lerp(o._d,o.dz,a)}
  fn();for(const[o,x,y,z,d]of L){o.x=x;o.y=y;if(z!==undefined)o.z=z;if(d!==undefined)o.dz=d}}
// whoever moves is drawn whole on the grid, and then slid as one piece by the part of a pixel that is left
const fine=(o,fn)=>{const x=o.x,y=o.y;o.x=Math.round(x);o.y=Math.round(y);g.save();g.nudge(x-o.x,y-o.y);fn(o);g.restore();o.x=x;o.y=y};
{const foe=drawFoe,hero=drawHero,shot=drawShot;drawFoe=e=>fine(e,foe);drawHero=()=>fine(P,hero);drawShot=s=>fine(s,shot)}
function loop(now){SkipHold.update();Touch.step();const d=Math.min(.1,(now-last)/1000||0);last=now;if(Game.hold)return;if(Back.on)return Sound.step();if(Opening.mode==='film'){Opening.film(d);if(Opening.mode==='film'||Back.on)return}if(Finale.on){Finale.film(d);Sound.step();if(Finale.on||Back.on)return}
  acc+=d*Studio.speed;
  while(acc>=DT){
    note();step();acc-=DT;
    // A death can open the roster in the middle of a frame. It equips a
    // new party immediately, so the old room no longer has its old boss.
    // Stop here, even on a slow frame with several simulation steps left.
    if(Back.on||Finale.on){acc=0;Sound.step();return}
  }
  between(acc/DT,draw);Opening.blade(d);Opening.climb();Opening.soar();Opening.hatch();Sound.step()}
// ---- Phaser runs the clock and the picture. Sound, keys and text have their own modules, so its own are left off
class Play extends Phaser.Scene{constructor(){super('play')}create(){g=new Painter(this);Studio.on?Studio.open():Opening.start();this.game.events.once('postrender',()=>Loading.done())}update(){loop(document.timeline?.currentTime??performance.now())}}
const CONFIG={type:document.createElement('canvas').getContext('webgl2')||document.createElement('canvas').getContext('webgl')?Phaser.WEBGL:Phaser.CANVAS,canvas:cv,width:VW,height:VH,pixelArt:true,backgroundColor:'#0b0912',banner:false,audio:{noAudio:true},input:{keyboard:false,mouse:false,touch:false,gamepad:false},render:{preserveDrawingBuffer:true},scale:{mode:Phaser.Scale.NONE},scene:Play};
Save.load();UI.fit();Touch.setup();addEventListener('resize',()=>{UI.fit();Opening.fit()});
// browsers keep a page silent until it is touched
for(const n of['pointerdown','keydown'])addEventListener(n,()=>Sound.start(),{once:true,capture:true});
Promise.all([loadAll(),document.fonts.load('12px HG','勇'),document.fonts.load('16px HGB','勇')]).then(()=>{UI.setup();P.spirits=Save.data.team.map(id=>({id}));ST=statsOf();new Phaser.Game(CONFIG)}).catch(e=>{Loading.fail('素材没有载入成功，请刷新页面');console.error(e)});
window.guildGame={Tomb,Centipede,Giant,Climb,View,Touch,Full,Opening,Studio,Title,Hall,Town,P,W,Game,Save,UI,Input,step,draw,cam,spawn,refresh};
