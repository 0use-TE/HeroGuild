// What a skill can do. Data picks from these by name: {"at": frame, "type": "hit", ...}. Add a new kind here, use it anywhere.
/** how a blow was struck: by = combo | skill | swap | left (what a spirit left behind); brk = how hard it is on armour */
const how=(p,e)=>{const a=p.act;return{cast:a,by:a?a.kind:'skill',brk:e.brk||0,fire:!!(a&&a.last&&ST.has('ember'))}};
const FXS={
  hit(p,e,k){
    const B=boxOf(p,e.box),forward=e.forward?p.dir:0;
    if(Pit.boss)Pit.playerHit(B,p.dz,forward);
    Studio.mark(B,'#7cf0a0');
    let closest=null;
    for(const f of W.foes){
      if(f.hp<=0||f.gone||View.miss(f,16)||!overlap(B,boxOf(f,f.d.body)))continue;
      // A wide body can overlap the blade even if its owner is behind the hero.
      if(forward*(f.x-p.x)<0)continue;
      const hit=hurtFoe(f,e.dmg*k,{kb:e.kb,dir:forward||sign(f.x-p.x)||p.dir,pin:e.pin,...how(p,e)});
      if(hit!==false&&e.mark)cutInto(f);
      if(!closest||Math.abs(f.x-p.x)<Math.abs(closest.x-p.x))closest=f;
    }
    if(closest)Game.stop=Math.max(Game.stop,e.stop??(e.dmg>25?.07:.035));
    if(e.shake)shake(closest?e.shake:e.shake*.5);
    if(e.wave){puff(p.x-16,p.y,6,-1);puff(p.x+16,p.y,6,1);Sound.fx('door')}else Sound.fx('swing');
    return closest
  },
  shot(p,e,k){const n=e.n||1,m=slope(p),out=e.kind==='crescent'?16:14,s=()=>({x:p.x+p.dir*out*(m?SLANT[0]:1),y:(e.kind==='crescent'||e.kind==='wave'?p.y:p.y-9)+out*m*SLANT[1],slant:m,kind:e.kind,team:'hero',dmg:e.dmg*k,life:e.life,pierce:e.pierce,kb:e.kb,near:e.near,nearKb:e.nearKb,hitStun:e.hitStun,shake:e.shake,mark:e.mark,stick:e.stick,heavy:e.heavy});
    if(p.act)p.act.sent=m;
    for(let i=0;i<n;i++){const a=((i-(n-1)/2)*(e.spread||0)+(e.down||0))*Math.PI/180+m*TILT;shoot({...how(p,e),...s(),vx:Math.cos(a)*e.speed*p.dir,vy:Math.sin(a)*e.speed});if(e.both)shoot({...how(p,e),...s(),vx:-e.speed*p.dir})}Sound.fx(e.kind==='arrow'||e.kind==='moon'?'bow':'slash')},
  push(p,e){p.push={vx:e.vx*p.dir,t:e.t};if(e.vy){p.vy=e.vy;p.on=null}}};
/** the spirits that can be met so far; the others wait for their part of the story */
const OPEN=()=>Object.keys(DATA.spirits.spirits).filter(k=>!DATA.spirits.spirits[k].later);
const recruits=()=>DATA.spirits.recruits.filter(id=>OPEN().includes(id));
const Q=id=>DATA.spirits.qualities[SP(id).q],SP=id=>DATA.spirits.spirits[id];
// Three keys, three skills. Whatever a spirit has beyond that is a spare, seen only backstage.
function equippedSkills(spirit){
  const skills=SP(spirit.id).skills;
  if(spirit.loadout)return spirit.loadout.map(i=>skills[i]);
  return skills.slice(0,3);
}
// ---- what a spirit leaves behind when it steps back. One entry per "kind" in data/spirits.json; every one works with whoever comes next
const inkRect=(x,y,w,h,c)=>{g.fillStyle='#14101c';g.fillRect(x-1,y-1,w+2,h+2);g.fillStyle=c;g.fillRect(x,y,w,h)};
const dotRing=(x,y,r,c,n=26,k=.32,turn=0)=>{g.fillStyle=c;for(let i=0;i<n;i++){const a=i/n*6.283+turn;g.fillRect(Math.round(x+Math.cos(a)*r),Math.round(y+Math.sin(a)*r*k),2,1)}};
/** hurt everything around a point */
function blast(x,y,r,dmg,o={}){if(Pit.boss)Pit.playerHit([x-r,y-r,x+r,y+r]);const kb=o.kb;for(const f of [...W.foes])if(f.hp>0&&Math.hypot(f.x-x,(f.y+(f.d.body[1]+f.d.body[3])/2-y)*.8)<r+f.d.body[2])hurtFoe(f,dmg,{kb:150,dir:sign(f.x-x),by:'left',...o,...(typeof kb==='function'?{kb:kb(f)}:{})})}
/** the floor or platform right under a point */
const under=(x,y)=>W.plats.reduce((m,p)=>x>p.x&&x<p.x+p.w&&p.y>=y-2?Math.min(m,p.y):m,W.groundAt(x));
const LEFT={
  // it drops out of the air and shivers in the ground; light runs up its blade and it bursts as far as it hurts. Whoever comes in stays out of sight until then (P.veil) and steps out of the light. With the whistle it stands there and bursts once more. All of it behind the fighters. art/leftsword.py
  sword(L,z,extraUses){const FALL=.1;z.back=true;z.life=L.t+(extraUses*.7)+.05;z.at=L.t;z.from=0;z.step=()=>{const x=z.x,y=z.y;if(!z.down&&z.t>=FALL){z.down=true;puff(x-7,y,3,-1);puff(x+7,y,3,1);spark(x,y-2,6,['#ffffff','#add8ef'],90,.25,300);shake(1.5);Sound.fx('land')}
      if(z.again&&(W.t*60|0)%4===0&&z.t<z.at)spark(x+rnd(-5,5),y-rnd(2,24),1,pick(['#ffffff','#add8ef','#54a5f4']),14,.45,-90);
      if(z.t<z.at)return;const d=P.dir,first=!z.from;z.from=z.at;z.at=extraUses>0?z.t+.7:1e9;extraUses--;z.again=true;blast(x,y-12,L.r,L.dmg*z.k,{kb:f=>first&&(f.x-x)*d>-14?0:180});   // those before him stay where his first blow will find them
      shake(4);Game.stop=Math.max(Game.stop,.05);Sound.fx('boom');spark(x,y-12,14,['#ffffff','#add8ef','#54a5f4'],190,.35,0,1);
      W.zones.push({t:0,life:.4,back:true,draw(q){Goo.cell('fx_leftburst',116,Math.min(7,q.t/.05|0),x,y,58,77)}})};
    z.draw=()=>{if(z.at>1e8)return;const x=z.x,y=z.y;if(z.t<FALL){const h=Math.round((1-z.t/FALL)*84);g.globalAlpha=.7;for(const[c,w,l]of[['#54a5f4',5,46],['#add8ef',3,38],['#ffffff',1,30]]){g.fillStyle=c;g.fillRect(Math.round(x)-(w>>1),Math.round(y)-h-24-l,w,l)}g.globalAlpha=1;return Goo.cell('fx_left',37,0,x,y-h,18,56)}
      const s=z.t-FALL,u=z.from?(z.t-z.from)/(z.at-z.from-.14):s/(z.at-FALL-.03);Goo.cell('fx_left',37,!z.from&&s<.03?1:u<1?4+Math.min(6,u*7|0):11+((z.t*20|0)%2),x,y,18,56)}},
  ghost(L,z,extraUses){z.life=L.t*(1+extraUses);z.back=true;z.next=.3;z.dir=P.dir;z.step=()=>{if(z.t<z.next)return;const f=W.foes.filter(f=>f.hp>0&&Math.abs(f.x-z.x)<L.r&&Math.abs(f.y-z.y)<80).sort((a,b)=>Math.abs(a.x-z.x)-Math.abs(b.x-z.x))[0];if(!f){z.next=z.t+L.every;return}z.next=z.t+L.every;z.shot=z.t;z.dir=sign(f.x-z.x);const ty=f.y+(f.d.body[1]+f.d.body[3])/2,a=Math.atan2(ty-(z.y-9),Math.abs(f.x-z.x)||1);shoot({x:z.x+z.dir*12,y:z.y-9,kind:'arrow',team:'hero',dmg:L.dmg*z.k,life:.7,pierce:1,kb:30,stick:L.stick,vx:Math.cos(a)*320*z.dir,vy:Math.sin(a)*320,by:'left'});Sound.fx('bow')};
    z.draw=()=>{const q=z.t-(z.shot??-9),left=z.life-z.t;if(left<.8&&(z.t*12|0)%2)return;dotRing(z.x,z.y,13,'#7cc4f0',18,.3,z.t*2);sprite(z.id+(q<.3?'_attack01':'_idle'),q<.3?4+q*12:z.t*8%6,z.x,z.y-1,{flip:z.dir<0,alpha:.85,over:.6,overColor:'#7cc4f0'})}}};
function leave(s){const L=SP(s.id).leave;if(L){const z={t:0,x:P.x,y:under(P.x,P.y),id:s.id,k:Q(s.id).attack};LEFT[L.kind](L,z,ST.count('whistle'));W.zones=W.zones.filter(o=>o.id!==s.id);W.zones.push(z)}const x=P.x,y=P.y,flip=P.dir<0;W.zones.push({t:0,life:.3,back:true,draw(q){sprite(s.id+'_idle',0,x,y-1,{flip,flash:1,color:'#9cd4ff',alpha:.7*(1-q.t/.3)})}})}
