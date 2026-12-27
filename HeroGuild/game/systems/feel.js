// How a fight feels: foes thrown about, a chop from the air, shield bearers, archers, and light in the dark.
const Feel={
  /** a picture that plays once at a place: the arcs, the stars, the burst out of the ground */
  play(k,x,y,dir,ms,o={}){W.zones.push({t:0,life:frames(k)*ms/1000,back:o.back,pic:k,x,draw(z){const n=z.t*1000/ms|0;if(o.on){x=o.on.x;y=o.on.y}sprite(k,n,x+(o.dx||0)*dir,y+(o.dy||0),{flip:dir<0})}})},
  light(x,y,k='c',t=.16){if(W.zones.some(z=>z.glow===k&&z.t<.09&&Math.abs(z.x-x)<60))return;W.zones.push({t:0,life:t,glow:k,x,y})},
  bones(x,y,n,dir,c=['#f4edea','#d5cac5','#9a8b85']){for(let i=0;i<n&&parts.length<500;i++)parts.push({x:x+rnd(-5,5),y:y-rnd(2,14),vx:dir*rnd(20,170)+rnd(-50,50),vy:rnd(-230,-60),t:rnd(.6,1.1),life:1,c:pick(c),grav:620,size:Math.random()<.4?3:2,floor:W.groundAt(clamp(x+dir*20,1,W.w-1))})},
  // ---- the hero's blows
  chop(){const C=CHOPS[P.spirit().id];if(!C||P.on||!Input.held('down'))return false;
    if(C.oncePerJump){
      if(P.plungeUsed)return false; // holding attack continues the regular combo
      P.plungeUsed=true
    }
    begin(C,'combo');P.step=0;
    if(C.slam){P.act.hit=new Set;P.vy=C.slam.groundOnly?0:-70;P.push=null;Sound.fx('leap')}
    return true},
  /** while he drops, whatever is under the blade is carried down with him */
  hero(){const a=P.act;if(!a||!a.def.slam)return;
    if(a.def.slam.groundOnly){
      if(a.i<a.def.land)P.vy=a.i===0?0:420;
      return
    }
    if(a.i===0)P.vy=Math.min(P.vy,-20);if(a.i===1){P.vy=420;for(const e of W.foes)if(e.hp>0&&!a.hit.has(e)&&overlap([P.x-13,P.y-16,P.x+13,P.y+8],boxOf(e,e.d.body))){a.hit.add(e);if(hurtFoe(e,12,{dir:P.dir,by:'combo',cast:a,brk:8})!==false&&!e.d.boss&&e.hp>0)e.vy=300}}},
  slam(p){Relic.slam(p);const S0=p.act.def.slam,S=ST.has('hammer')?{r:S0.r*2,dmg:S0.dmg*(1+.8*ST.count('hammer'))}:S0,big=S.r>40;shake(big?6:3.5);Game.stop=Math.max(Game.stop,.1);Sound.fx('door');Sound.fx('slash');
    if(S0.groundOnly)LancerFx.slam(p,S.r);
    else this.play(big?'fxb_slam':'fxb_chop',p.x,p.y,1,big?46:38);
    this.light(p.x,p.y-10,'c',big?.3:.16);puff(p.x-S.r*.42,p.y,big?7:4,-1);puff(p.x+S.r*.42,p.y,big?7:4,1);const B=[p.x-S.r,p.y-26,p.x+S.r,p.y+4];Studio.mark(B,'#7cf0a0');for(const f of[...W.foes])if(f.hp>0&&overlap(B,boxOf(f,f.d.body)))hurtFoe(f,S.dmg*Q(p.spirit().id).attack*powerUp(),{kb:175,dir:sign(f.x-p.x),by:'combo',cast:p.act,brk:S0.brk||8});},
  // ---- what a blow does to the one it hits
  shieldLeft(e){return e.bare?0:Math.max(0,e.d.shield-(e.wear||0))},
  // A cast can outlive its animation (thrown blade, delayed hits). Keep a
  // separate wear budget per target and release, never per animation frame.
  shieldCost(e,by,cast,heavy){
    if(heavy)return heavy;
    const plunge=cast?.def?.slam;
    if(by==='combo'&&!plunge)return cast?.last?3:1;
    const cost=by==='swap'||plunge?6:2;
    if(!cast)return cost;
    const wear=cast.shieldWear??=new WeakMap(),spent=wear.get(e)||0;
    const delta=Math.min(cost,6-spent);
    wear.set(e,spent+delta);
    return delta;
  },
  block(e,dir,by,cast,dot,heavy){
    if(!e.d.shield||e.bare||dot||e.stun>0||e.freeze>0||dir===e.dir)return false;
    const a=e.act;
    if(a?.special==='bash'?a.go:a&&a.i>0&&a.i<5)return false;
    e.wear=Math.min(e.d.shield,(e.wear||0)+this.shieldCost(e,by,cast,heavy));
    if(!this.shieldLeft(e)){this.unshield(e,dir);return true}
    e.held=.22;
    if(by==='combo'&&P.on)P.push={vx:-P.dir*50,t:.06};
    const x=e.x+e.dir*9;
    spark(x,e.y-9,8,['#ffffff','#f4dc8c','#bccbd3'],130,.22);
    this.play('fxb_star',x,e.y-9,-dir,30);Game.stop=Math.max(Game.stop,.04);Sound.fx('parry');
    return true;
  },
  unshield(e,dir){e.bare=true;e.act=null;e.held=0;e.warn=0;e.stun=1.1;Game.stat.breaks=(Game.stat.breaks||0)+1;Game.stop=Math.max(Game.stop,.12);shake(5);Sound.fx('glass');Sound.fx('parry');this.play('fxb_burst',e.x+e.dir*8,e.y-9,dir,46);this.light(e.x,e.y-9,'c',.3);this.bones(e.x,e.y,16,dir,['#e6bf5c','#414f96','#bccbd3','#e8f1f4']);number(e.x,e.y-28,'!','#ffd860',2);e.kick={vx:dir*150,t:.16}},
  struck(e,dir,kb,by,cast){if(e.d.dummy)return;const heavy=kb>=150,my=e.d.boss&&by!=='left'?clamp(P.y-10,e.y+e.d.body[1]+6,e.y):e.y+(e.d.body[1]+e.d.body[3])/2,X=e.d.boss?clamp(P.x+dir*20,e.x+e.d.body[0]+6,e.x+e.d.body[2]-6):e.x,big=heavy||e.hp<=0;// one big burst for a blow, however many it hits; the rest get the small star
    if(by!=='skill'&&by!==MARK&&!this.still&&!cast?.def?.slam?.groundOnly)this.play(big&&!W.zones.some(z=>z.pic==='fxb_burst'&&z.t<.1&&Math.abs(z.x-X)<70)?'fxb_burst':'fxb_star',X,my,dir,big?40:28);this.light(X,my,'c',big?.24:.1);if(e.d.goo)spark(X,my,big?16:7,e.d.goo,big?170:110,.45,320,2);if(e.d.boss){if(heavy){Game.stop=Math.max(Game.stop,.09);shake(3)}return}
    if(by==='combo'&&!P.on&&P.act&&!P.act.def.slam&&!P.act.def.freeFall&&!cast?.def?.freeFall)P.vy=Math.min(P.vy,-95);                              // striking in the air keeps both of them there
    if(e.hp<=0){Game.stop=Math.max(Game.stop,W.foes.some(f=>f.hp>0)?.07:.2);this.bones(e.x,e.y,e.d.bony?18:8,dir,e.d.bony?undefined:['#ffffff','#add8ef']);e.vx=dir*rnd(120,190);e.vy=-rnd(130,190);e.on=null;return}
    if(e.d.armor&&!(e.broken>0))return;
    if(heavy){Game.stop=Math.max(Game.stop,.1);shake(4);e.air={vx:dir*rnd(150,215),hit:new Set([e])};e.vy=-rnd(170,215);e.on=null;e.kick=null;e.act=null;e.stun=1.2}
    else if(!e.on&&!flies(e)){e.vy=-125;e.stun=Math.max(e.stun,.4);if(e.air)e.air.vx=dir*30;else e.air={vx:dir*30,hit:new Set([e])}}},
  /** thrown foes knock over the others, bounce off walls and floor, lie there a moment and get up */
  fly(e){const a=e.air;if(e.wall&&Math.abs(a.vx)>60){a.vx*=-.45;spark(e.x,e.y-8,8,'#ffffff',90,.25);puff(e.x,e.y-6,4);Sound.fx('land')}
    if(Math.abs(a.vx)>70)for(const o of[...W.foes])if(o.hp>0&&!a.hit.has(o)&&!o.d.boss&&Math.abs(o.x-e.x)<13&&Math.abs(o.y-e.y)<16){a.hit.add(o);hurtFoe(o,6,{kb:90,dir:sign(a.vx),by:'left'})}
    if(flies(e)){if(e.stun<.6)e.air=null;return}                                            // what has wings never lands: it catches itself in the air
    if(e.landed||e.on){if(!a.n&&(e.fell||0)>110){a.n=1;e.vy=-e.fell*.38;e.on=null;a.vx*=.55;puff(e.x,e.y,5);Sound.fx('land')}else{e.air=null;e.stun=Math.max(.42,Math.min(e.stun,.5));e.down=e.stun-.12;puff(e.x,e.y,4)}}},
  // ---- a crowd: only three swing at a time, and nobody stands inside another
  waits(){return W.foes.filter(f=>f.hp>0&&f.act&&!['archer','slinger','wisp'].includes(f.d.brain)).length>=3},
  apart(dt){const L=W.foes;for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j],d=b.x-a.x;if(a.hp>0&&b.hp>0&&!a.air&&!b.air&&!a.d.boss&&!b.d.boss&&Math.abs(d)<12&&Math.abs(a.y-b.y)<10){const s=(d<0?-1:1)*(12-Math.abs(d))*3*dt;for(const[o,v]of[[a,-s],[b,s]]){const x=clamp(o.x+v,o.hw,W.w-o.hw);if(W.groundAt(x)>=o.y-2)o.x=x}}}},
  // ---- light. Four hard steps, the same as the shading in the pictures, laid over the scene
  room:()=>Mine.active
    ?W.lights.map(([x,y,s])=>[x+View.dx(W.w/2,0),Math.round(y+View.dy(0)),s])
    :W.lights,
  glow(k,x,y,a){const im=IMG['fx_glow_'+k],r=im.width/2;g.globalAlpha=a;g.drawImage(im,Math.round(x-r),Math.round(y-r))},
  /** the flames, behind the fighters */
  back(){for(const[x,y,s]of this.room()){if(Math.abs(x-cam.x-160)>190)continue;for(const[c,w,h,q]of[['#a83c28',7,9,0],['#f0803c',5,8,1],['#ffd070',3,5,2],['#fff8d8',1,3,3]]){const n=s>1?w*3:w,H0=s>1?h*2.1:h;for(let i=0;i<n;i++){const u=1-Math.abs(i-(n-1)/2)/(n/2+.5),H=Math.max(1,Math.round(H0*u+Math.sin(W.t*13+i*1.7+x+q)*1.6*u*s));g.fillStyle=c;g.fillRect(Math.round(x-(n-1)/2+i),y+3-H,1,H)}}if(Math.random()<.05*s)parts.push({x:x+rnd(-3,3)*s,y:y-5*s,vx:rnd(-8,8),vy:rnd(-40,-18),t:rnd(.6,1.3),life:1.3,c:pick(['#ffd070','#f0803c']),grav:-8,size:1})}},
  front(){if(!W.lights.length||CourtShift.active)return;g.save();g.globalCompositeOperation='lighter';for(const[x,y]of DATA.rooms[W.room]?.glow||[])if(Math.abs(x-cam.x-160)<200)this.glow('g',x,y,.5+.14*Math.sin(W.t*2.2+x));for(const[x,y]of this.room())if(Math.abs(x-cam.x-160)<230)this.glow('w',x,y-3,.5+.1*Math.sin(W.t*9+x)+.05*Math.sin(W.t*23+x));for(const z of W.zones)if(z.glow)this.glow(z.glow,z.x,z.y,.6*(1-z.t/z.life));for(const s of W.shots)if(s.team==='hero')this.glow('c',s.x,s.y-8,.45);g.restore()},
  /** what stands between the lens and the fight moves past faster than the fight does */
  lens(){if(CourtShift.active||Mine.active)return;if(!View.active){g.save();g.translate(cam.x,cam.y);g.nudge(cam.fx,cam.fy);Forest.mist(true);g.restore()}const im=IMG['fg_'+W.theme];if(!im)return;const X=(cam.x+cam.fx)*-.25,x=Math.floor(X),y=cam.y,s=Math.max(0,Math.round((W.h-VH-cam.y-cam.fy)*1.25)),w=im.width;g.save();g.nudge(X-x,cam.fy);g.drawImage(im,0,0,w,130,x,y,w,130);if(s)g.drawImage(im,0,100,w,Math.min(s,48),x,y+130,w,Math.min(s,48));if(s<50)g.drawImage(im,0,130,w,50-s,x,y+130+s,w,50-s);g.restore()}};
/** down + attack in the air: the swordsman's is quick, the soldier's slower and heavier */
const CHOPS={sw:{name:'下劈',anim:'sw_whirl',frames:[12,13,14,14,1],ms:[70,400,90,70,50],land:2,slam:{dmg:20,r:24},fx:[{at:2,type:'chop'}]},soldier:{name:'下劈',anim:'soldier_attack02',frames:[1,2,3,4,5],ms:[90,400,90,70,60],land:2,slam:{dmg:23,r:28},fx:[{at:2,type:'chop'}]}};
// Shoot on the first frame, keeping the jump's momentum and full gravity.
CHOPS.archer={
  name:'落星箭',oncePerJump:true,anim:'archer_down1',frames:[6,7],ms:[110,120],freeFall:true,
  fx:[{at:0,type:'shot',kind:'arrow',slant:1,n:3,spread:14,speed:400,life:.6,pierce:1,dmg:5,kb:30,brk:2,stick:true}]
};
CHOPS.lancer={
  name:'坠龙枪',oncePerJump:true,anim:'lancer_plunge',frames:[0,1,2,3,4],ms:[65,400,105,80,75],
  land:2,slam:{dmg:24,r:40,groundOnly:true},fx:[{at:2,type:'chop'}]
};
CHOPS.wizard={
  name:'星落回跃',oncePerJump:true,anim:'wizard_plunge',frames:[0,1,2,3,4],ms:[55,60,65,60,55],freeFall:true,
  fx:[{at:0,type:'starDrop',speed:290,recoil:165,r:28,dmg:18,echo:7,brk:4}]
};
CHOPS.templar={
  name:'落盾击',anim:'templar_arrival',frames:[0,1,2,3,4,5],ms:[75,400,90,65,55,55],
  land:2,slam:{dmg:22,r:32},fx:[{at:2,type:'chop'}]
};
FXS.chop=p=>Feel.slam(p);
// ---- the garrison
/** turns slowly behind his shield: get past him and he is open; open too while he swings */
BRAIN.shield=(e,dt)=>{const want=sign(P.x-e.x),see=seesHero(e);if(e.bare||!see)return BRAIN.walk(e,dt);if(want!==e.dir){e.vx=0;if((e.turn=(e.turn||0)+dt)>.55){e.dir=want;e.turn=0}return}e.turn=0;const d=e.dir;if(near(e,e.d.attack.range)){e.vx=0;if(e.cd<=0&&!Feel.waits())startAttack(e)}else{BRAIN.walk(e,dt);e.dir=d;if(e.act)e.act=null}};
/** keeps his distance, takes aim along a line you can see, and shoots where the line was */
BRAIN.archer=(e,dt)=>{const gap=Math.abs(P.x-e.x),see=gap<e.d.sight&&!P.dead;if(!see)return BRAIN.walk(Object.assign(e),dt);e.dir=sign(P.x-e.x);const edge=e.on&&e.on!=='ground'&&(e.dir>0?e.x<e.on.x+6:e.x>e.on.x+e.on.w-6);if(gap<64&&!edge&&!e.wall&&e.cd>-.6){e.vx=-e.dir*e.d.speed;return}e.vx=gap>e.d.sight*.8?e.dir*e.d.speed:0;if(e.cd<=0&&e.on){startAttack(e);e.warn=0;e.aim=null}};
function aimBow(e){const a=e.act,x=e.x+e.dir*8,y=e.y-9;if(a.i<4){const X=Math.abs(P.x-x)||1;e.aim=clamp(Math.atan2(P.y-9-y,X),-.6,.6);if((P.x-e.x)*e.dir<0)e.dir*=-1}if(a.i===6&&!a.shot){a.shot=true;aimBowShot(e)}}
function aimBowShot(e){const x=e.x+e.dir*8,y=e.y-9;shoot({x,y,kind:'bolt',team:'foe',d:e.d,dmg:e.d.dmg,life:1.6,pierce:1,vx:Math.cos(e.aim)*300*e.dir,vy:Math.sin(e.aim)*300});Sound.fx('bow')}
SHOT.bolt=[-4,-3,4,3];
function drawBolt(s){const v=Math.hypot(s.vx,s.vy),c=s.vx/v,q=s.vy/v;for(let i=-22;i<8;i++){g.fillStyle=i<-7?i%2?'#c84c3c':'#6c2430':i<4?'#cb9a6a':'#ffffff';const x=Math.round(s.x+c*i),y=Math.round(s.y+q*i);g.fillRect(x,y-(i>=4&&i<7?1:0),1,i>=4&&i<7?3:1)}}
function drawAim(e){if(!e.act||e.d.brain!=='archer'||e.act.i>5||e.aim==null)return;const lock=e.act.i>=4;g.fillStyle=lock?'#ff5040':'#a83c48';const n=lock?150:110;for(let i=14;i<n;i+=lock?3:6)g.fillRect(Math.round(e.x+e.dir*8+Math.cos(e.aim)*i*e.dir),Math.round(e.y-9+Math.sin(e.aim)*i),lock?2:2,1)}
