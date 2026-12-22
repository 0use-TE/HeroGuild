// The goblin who throws stones. He keeps to his platform; a mark on the ground says where the stone will come down before he lets go of it.
SHOT.rock=[-4,-4,4,4];
const LOB={t:.72,grav:620};
BRAIN.slinger=(e,dt)=>{const gap=Math.abs(P.x-e.x),see=gap<e.d.sight&&!P.dead;if(!see)return BRAIN.walk(e,dt);e.dir=sign(P.x-e.x);
  const p=e.on&&e.on!=='ground'?e.on:null;let v=gap<56&&Math.abs(P.y-e.y)<24&&e.cd>-.6?-e.dir:gap>e.d.sight*.8?e.dir:0;if(p&&(v>0&&e.x>p.x+p.w-7||v<0&&e.x<p.x+7)||e.wall&&v===-e.dir)v=0;
  e.vx=v*e.d.speed;if(!v&&e.cd<=0&&e.on)startAttack(e)};
/** the spot is chosen as his arm goes back; standing still is what gets you hit */
function throwStone(e){const a=e.act;if(!a.spot){const x=clamp(P.x+P.vx*.25,8,W.w-8),p=P.on&&P.on!=='ground'&&x>P.on.x&&x<P.on.x+P.on.w?P.on:null,y=p?p.y:W.groundAt(x),wind=e.d.attack.ms.slice(0,4).reduce((n,v)=>n+v,0)/1000;a.spot={x,y};
    W.zones.push({t:0,life:wind+LOB.t+.4,back:true,step(z){if(!a.shot&&(e.act!==a||e.hp<=0)||z.done)z.life=0;else if(a.shot&&!z.land)z.land=z.t+LOB.t;if(z.land&&z.t>=z.land){z.life=0;puff(x-4,y,4,-1);puff(x+4,y,4,1);spark(x,y-2,6,['#a89f9c','#6c6468','#e2dcd4'],80,.35,320,2);Sound.fx('land')}},
      draw(z){const u=clamp(z.t/(wind+LOB.t),0,1),w=Math.round(17-9*u),X=Math.round(x),hot=u>.5||(z.t*10&1);for(const[c,o]of[['#14101c',1],[hot?'#ff5040':'#c83c38',0]]){g.fillStyle=c;for(const s of[-1,1]){g.fillRect(X+s*w-(s>0?4:0)-o,y-2-o,4+2*o,2+2*o);g.fillRect(X+s*w-(s>0?1:0)-o,y-5-o,1+2*o,4+o)}g.fillRect(X-1-o,y-2-o,2+2*o,2+2*o)}}})}
  if(a.i===4&&!a.shot){a.shot=true;const x=e.x+e.dir*6,y=e.y-18,T=LOB.t;shoot({x,y,kind:'rock',team:'foe',dmg:e.d.dmg,life:T+.03,grav:LOB.grav,vx:(a.spot.x-x)/T,vy:(a.spot.y-4-y)/T-LOB.grav*T/2});Sound.fx('swing')}}
/** where he takes his stand: a platform, if there is one that is not right beside the hero */
const perch=x=>{const far=W.plats.filter(p=>Math.abs(p.x+p.w/2-P.x)>70&&!W.foes.some(f=>f.on===p&&f.d.brain==='slinger'));return far.sort((a,b)=>Math.abs(a.x+a.w/2-x)-Math.abs(b.x+b.w/2-x))[0]};
