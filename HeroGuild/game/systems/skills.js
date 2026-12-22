// What a skill can do. Data picks from these by name: {"at": frame, "type": "hit", ...}. Add a new kind here, use it anywhere.
/** how a blow was struck: by = combo | skill | swap | left (what a spirit left behind); brk = how hard it is on armour */
const how=(p,e)=>{const a=p.act;return{by:a?a.kind:'skill',brk:a&&a.mul>1?a.def.parry.brk:e.brk||0,fire:!!(a&&a.last&&ST.has('ember'))}};
const FXS={
  hit(p,e,k){const B=boxOf(p,e.box);Studio.mark(B,'#7cf0a0');let n=0;for(const f of W.foes)if(f.hp>0&&overlap(B,boxOf(f,f.d.body))){hurtFoe(f,e.dmg*k,{kb:e.kb,dir:sign(f.x-p.x)||p.dir,...how(p,e)});n++}
    if(n){Game.stop=Math.max(Game.stop,e.dmg>25?.07:.035);if(e.shake)shake(e.shake)}else if(e.shake)shake(e.shake*.5);if(e.wave){puff(p.x-16,p.y,6,-1);puff(p.x+16,p.y,6,1);Sound.fx('door')}else Sound.fx('swing')},
  shot(p,e,k){const n=e.n||1,s=()=>({x:p.x+p.dir*(e.kind==='crescent'?16:14),y:e.kind==='crescent'||e.kind==='wave'?p.y:p.y-9,kind:e.kind,team:'hero',dmg:e.dmg*k,life:e.life,pierce:e.pierce,kb:e.kb,shake:e.shake});
    for(let i=0;i<n;i++){const a=((i-(n-1)/2)*(e.spread||0)+(e.down||0))*Math.PI/180;shoot({...how(p,e),...s(),vx:Math.cos(a)*e.speed*p.dir,vy:Math.sin(a)*e.speed});if(e.both)shoot({...how(p,e),...s(),vx:-e.speed*p.dir})}Sound.fx(e.kind==='arrow'||e.kind==='moon'?'bow':'slash')},
  /** through the line and out the other side; nobody he passed can move until the cuts open */
  rush(p,e){const a=p.act;a.from=p.x;p.inv=Math.max(p.inv,.7);p.push={vx:e.vx*p.dir,t:e.t};p.vy=Math.min(p.vy,0);Sound.fx('dash');Sound.fx('slash')},
  cleave(p,e,k){const a=p.act,to=p.x+p.dir*34,B=[Math.min(a.from,to)-12,p.y-34,Math.max(a.from,to)+12,p.y+6];Studio.mark(B,'#7cf0a0');let n=0;for(const f of[...W.foes])if(f.hp>0&&overlap(B,boxOf(f,f.d.body))){if(!f.d.boss)f.stun=Math.max(f.stun,.3);hurtFoe(f,e.dmg*k,{kb:e.kb,dir:p.dir,...how(p,e)});n++}
    if(n)Game.stop=Math.max(Game.stop,e.last?.12:.03);if(e.last){shake(5);Feel.light(p.x,p.y-12,'c',.3);Sound.fx('big')}else Sound.fx('slash')},
  push(p,e){p.push={vx:e.vx*p.dir,t:e.t};if(e.vy){p.vy=e.vy;p.on=null}}};
/** the spirits that can be met so far; the others wait for their part of the story */
const OPEN=()=>Object.keys(DATA.spirits.spirits).filter(k=>!DATA.spirits.spirits[k].later);
const Q=id=>DATA.spirits.qualities[SP(id).q],SP=id=>DATA.spirits.spirits[id];
// ---- what a spirit leaves behind when it steps back. One entry per "kind" in data/spirits.json; every one works with whoever comes next
const inkRect=(x,y,w,h,c)=>{g.fillStyle='#14101c';g.fillRect(x-1,y-1,w+2,h+2);g.fillStyle=c;g.fillRect(x,y,w,h)};
const dotRing=(x,y,r,c,n=26,k=.32,turn=0)=>{g.fillStyle=c;for(let i=0;i<n;i++){const a=i/n*6.283+turn;g.fillRect(Math.round(x+Math.cos(a)*r),Math.round(y+Math.sin(a)*r*k),2,1)}};
/** hurt everything around a point */
function blast(x,y,r,dmg,o={}){for(const f of [...W.foes])if(f.hp>0&&Math.hypot(f.x-x,(f.y+(f.d.body[1]+f.d.body[3])/2-y)*.8)<r+f.d.body[2])hurtFoe(f,dmg,{kb:150,dir:sign(f.x-x),by:'left',...o})}
/** the floor or platform right under a point */
const under=(x,y)=>W.plats.reduce((m,p)=>x>p.x&&x<p.x+p.w&&p.y>=y-2?Math.min(m,p.y):m,W.groundAt(x));
const LEFT={
  sword(L,z,twice){z.life=L.t+(twice?.7:0)+.05;z.at=L.t;z.step=()=>{if(z.t<z.at)return;z.at=twice&&!z.again?z.t+.7:1e9;z.again=true;blast(z.x,z.y-12,L.r,L.dmg*z.k,{kb:180});shake(4);Game.stop=Math.max(Game.stop,.05);Sound.fx('boom');spark(z.x,z.y-12,36,['#ffffff','#add8ef','#54a5f4'],210,.4,0,2);
      W.zones.push({t:0,life:.22,draw(q){const r=q.t/.22;g.globalAlpha=1-r;for(const c of['#ffffff','#54a5f4'])dotRing(z.x,z.y-10,8+r*L.r-(c==='#54a5f4'?4:0),c,40,.7);g.globalAlpha=1}})};
    z.draw=()=>{const x=Math.round(z.x),y=Math.round(z.y),hot=z.at-z.t<.35&&(z.t*24|0)%2,c=hot?'#ffffff':'#add8ef';if(z.t<.12){g.fillStyle='#ffffff';g.fillRect(x,y-60,1,50)}inkRect(x-1,y-17,2,17,c);inkRect(x-4,y-19,8,2,hot?'#ffffff':'#e0a83c');inkRect(x-1,y-23,2,4,'#8a5636');g.fillStyle='#54a5f4';g.fillRect(x,y-16,1,15);dotRing(x,y,12+Math.sin(z.t*14)*2,c,16)}},
  flag(L,z,twice){z.life=L.t*(twice?2:1);z.back=true;z.step=()=>{if(Math.abs(P.x-z.x)<L.r&&Math.abs(P.y-z.y)<70){P.banner=.12;P.bannerAdd=L.add;if(Math.random()<.12)spark(P.x+rnd(-6,6),P.y,1,['#ffc850','#ff8040'],16,.5,-70)}};
    z.draw=()=>{const x=Math.round(z.x),y=Math.round(z.y),up=Math.min(1,z.t/.15),h=Math.round(34*up),end=z.life-z.t<1&&(z.t*10|0)%2;if(end)return;g.globalAlpha=.75;dotRing(x,y,L.r,'#ffc850',44,.16,z.t*.5);g.globalAlpha=1;inkRect(x-1,y-h,2,h,'#a87848');inkRect(x-2,y-h-3,4,3,'#ffd860');
      for(let i=0;i<20;i++){const w=Math.round(Math.sin(z.t*7-i*.45)*Math.min(2,i*.2)),H=i>14?13-(i-14):13;g.fillStyle='#14101c';g.fillRect(x+2+i,y-h+1+w,1,H+2);g.fillStyle=i%7<1?'#8c2c34':i>6&&i<12?'#ffd860':'#c8403c';g.fillRect(x+2+i,y-h+2+w,1,H);if(i>6&&i<12){g.fillStyle='#c8403c';g.fillRect(x+2+i,y-h+2+w,1,3);g.fillRect(x+2+i,y-h+11+w,1,4)}}}},
  ghost(L,z,twice){z.life=L.t*(twice?2:1);z.back=true;z.next=.3;z.dir=P.dir;z.step=()=>{if(z.t<z.next)return;const f=W.foes.filter(f=>f.hp>0&&Math.abs(f.x-z.x)<L.r&&Math.abs(f.y-z.y)<80).sort((a,b)=>Math.abs(a.x-z.x)-Math.abs(b.x-z.x))[0];if(!f)return;z.next=z.t+L.every;z.shot=z.t;z.dir=sign(f.x-z.x);const ty=f.y+(f.d.body[1]+f.d.body[3])/2,a=Math.atan2(ty-(z.y-9),Math.abs(f.x-z.x)||1);shoot({x:z.x+z.dir*12,y:z.y-9,kind:'arrow',team:'hero',dmg:L.dmg*z.k,life:.7,pierce:1,kb:30,vx:Math.cos(a)*320*z.dir,vy:Math.sin(a)*320,by:'left'});Sound.fx('bow')};
    z.draw=()=>{const q=z.t-(z.shot??-9),left=z.life-z.t;if(left<.8&&(z.t*12|0)%2)return;dotRing(z.x,z.y,13,'#7cc4f0',18,.3,z.t*2);sprite(z.id+(q<.3?'_attack01':'_idle'),q<.3?4+q*12:z.t*8%6,z.x,z.y+1,{flip:z.dir<0,alpha:.85,over:.6,overColor:'#7cc4f0'})}}};
function leave(s){const L=SP(s.id).leave,z={t:0,x:P.x,y:under(P.x,P.y),id:s.id,k:Q(s.id).attack};LEFT[L.kind](L,z,ST.has('whistle'));W.zones=W.zones.filter(o=>o.id!==s.id);W.zones.push(z);const x=P.x,y=P.y,flip=P.dir<0;W.zones.push({t:0,life:.3,back:true,draw(q){sprite(s.id+'_idle',0,x,y+1,{flip,flash:1,color:'#9cd4ff',alpha:.7*(1-q.t/.3)})}})}
