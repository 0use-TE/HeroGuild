// What a skill can do. Data picks from these by name: {"at": frame, "type": "hit", ...}. Add a new kind here, use it anywhere.
const FXS={
  hit(p,e,k){const B=boxOf(p,e.box);let n=0;for(const f of W.foes)if(f.hp>0&&overlap(B,boxOf(f,f.d.body))){hurtFoe(f,e.dmg*k,{kb:e.kb,dir:sign(f.x-p.x)||p.dir,skill:p.act&&p.act.kind!=='combo'});n++}
    if(n){Game.stop=Math.max(Game.stop,e.dmg>25?.07:.035);if(e.shake)shake(e.shake)}else if(e.shake)shake(e.shake*.5);if(e.wave){puff(p.x-16,p.y,6,-1);puff(p.x+16,p.y,6,1);Sound.fx('door')}else Sound.fx('swing')},
  shot(p,e,k){const n=e.n||1,s=()=>({x:p.x+p.dir*(e.kind==='crescent'?16:14),y:e.kind==='crescent'||e.kind==='wave'?p.y:p.y-9,kind:e.kind,team:'hero',dmg:e.dmg*k,life:e.life,pierce:e.pierce,kb:e.kb,skill:p.act&&p.act.kind!=='combo',shake:e.shake});
    for(let i=0;i<n;i++){const a=((i-(n-1)/2)*(e.spread||0)+(e.down||0))*Math.PI/180;shoot({...s(),vx:Math.cos(a)*e.speed*p.dir,vy:Math.sin(a)*e.speed});if(e.both)shoot({...s(),vx:-e.speed*p.dir})}Sound.fx(e.kind==='arrow'||e.kind==='moon'?'bow':'slash')},
  push(p,e){p.push={vx:e.vx*p.dir,t:e.t};if(e.vy){p.vy=e.vy;p.on=null}},
  buff(p,e){p.buffs.push({stat:e.stat,add:e.add,t:e.t});number(p.x,p.y-30,'+'+Math.round(e.add*100),'#ffc850');spark(p.x,p.y-10,16,['#ffc850','#ff8040'],80,.5);Sound.fx('roar')},
  heal(p,e){healHero(e.n)},
  rain(p,e,k){const x0=p.x+p.dir*e.ahead,kind=p.act&&p.act.kind!=='combo';let left=e.n;W.zones.push({t:0,life:e.t+.1,step(z){while(left>0&&z.t>(e.n-left)*e.t/e.n){left--;const x=clamp(x0+rnd(-e.w/2,e.w/2),4,W.w-4);shoot({x,y:cam.y-10,vx:30*p.dir,vy:330,kind:'drop',team:'hero',dmg:e.dmg*k,life:2,pierce:1,kb:30,skill:kind});if(left%3===0)Sound.fx('bow')}}})}};
/** a skill as it stands at this quality: legendary swaps in the "plus" version */
const skillAt=(s,q)=>DATA.spirits.qualities[q].plus&&s.plus?{...s,...s.plus,upgraded:true}:s;
const Q=q=>DATA.spirits.qualities[q],SP=id=>DATA.spirits.spirits[id];
const skillsOf=s=>SP(s.id).skills.slice(0,Q(s.q).skills).map(k=>skillAt(k,s.q));
