// The big skills: ones that fill a good part of the screen. Data names them the same way as the small ones ("type": "flurry" ...).
const MARK='flurry';   // rapid hits with grouped damage numbers
/** a blade of light, thick in the middle, drawn in the three tones of the swordsman's own sheet */
function streak(x,y,L,h,dir,a=1){g.globalAlpha=a;for(const[c,q,l]of[['#54a5f4',1,1],['#add8ef',.75,.9],['#ffffff',.45,.8]]){g.fillStyle=c;const H=Math.max(1,h*q);for(let j=-Math.floor(H);j<=Math.floor(H);j++){const w=Math.round(L*l*(1-Math.abs(j)/(H+1))**.7),o=Math.round((L-w)*.62);g.fillRect(Math.round(dir>0?x+o:x-o-w),Math.round(y+j),w,1)}}g.globalAlpha=1}
const caught=B=>W.foes.filter(f=>f.hp>0&&!f.gone&&!View.miss(f,26)&&overlap(B,boxOf(f,f.d.body)));
const reach=(p,b)=>p.dir>0?[p.x+b[0],p.y+b[1],p.x+b[2],p.y+b[3]]:[p.x-b[2],p.y+b[1],p.x-b[0],p.y+b[3]];
/** the scene goes dark behind the fighters for a moment */
const hush=(t,a)=>W.zones.push({t:0,life:t,back:true,full:true,draw(z){g.globalAlpha=a*Math.min(1,z.t/.08,(t-z.t)/.12);g.fillStyle='#0a0c20';g.fillRect(Math.round(cam.x),Math.round(cam.y),VW,VH);g.globalAlpha=1}});
// ---- the swordsman's idea: cuts that stay on an enemy (three at most, for a while) until something opens them. They stay when he steps back, too
const CUTS={max:3,keep:8,rest:.6};   // rest: what the two skills that open them do to everybody but the nearest
const nearest=(L,x)=>L.reduce((a,f)=>!a||Math.abs(f.x-x)<Math.abs(a.x-x)?f:a,null);
const cutsOn=e=>e.hp>0&&e.cuts&&W.t-e.cutAt<CUTS.keep?e.cuts:0;
function cutInto(e){if(e.hp<=0)return;e.cuts=Math.min(CUTS.max,cutsOn(e)+1);e.cutAt=W.t;const[x,y]=heart(e);spark(x,y,5,['#ffffff','#7cc4f0'],110,.25)}
/** all of them at once; says how many there were */
function openCuts(e){const n=cutsOn(e);e.cuts=0;return n}
/** the middle of somebody; of a boss, the part of him a sword can reach */
const heart=e=>[e.x,e.y+(e.d.boss?-20:(e.d.body[1]+e.d.body[3])/2)];
/** shown over the head: three places, one lit for each cut, all of them flashing when it is full. They move up when the warning sign needs the room */
function drawCuts(e){const n=cutsOn(e);if(!n)return;const left=CUTS.keep-(W.t-e.cutAt);if(left<1.5&&(W.t*12|0)%2)return;const boss=e.d.boss,L=boss?4:3,gap=boss?12:7,full=n===CUTS.max,lit=full&&(W.t*8|0)%2,fresh=W.t-e.cutAt<.12,x=Math.round(e.x),y=Math.round(e.y+e.d.body[1]-(boss?e.warn>0?44:24:e.warn>0?29:19));
  for(let i=0;i<CUTS.max;i++){const X=x+(i-1)*gap,on=i<n,up=on&&fresh&&i===n-1?1:0;for(const pass of[0,1,2])for(let j=-L;j<=L;j++){const tip=Math.abs(j)===L,px=X-j,py=y+j-up;if(pass===0){g.fillStyle='#14101c';g.fillRect(px-(tip?1:2),py-1,tip?3:5,3)}else if(pass===1){g.fillStyle=on?lit?'#ffffff':'#54a5f4':'#3c4868';g.fillRect(px-(tip?0:1),py,tip?1:3,1)}else if(on&&!tip){g.fillStyle='#ffffff';g.fillRect(px,py,1,1)}}}}
// ---- the soldier's idea: his helmet. Whoever is butted into a wall or into a comrade sees stars, and the heavy cut hurts him more
/** how far he can go before he stands in front of somebody */
const room=(p,far)=>Math.min(far,...W.foes.filter(f=>f.hp>0&&!f.gone&&!View.off(f,p,14)&&(f.x-p.x)*p.dir>-4&&Math.abs(f.y-p.y)<30).map(f=>Math.max(0,(f.x-p.x)*p.dir-f.d.body[2]-9)));
const dazed=e=>e.hp>0&&e.daze>W.t;
function daze(e,t){if(e.hp<=0||e.d.boss)return;const on=dazed(e);e.daze=W.t+t;e.stun=Math.max(e.stun,t);e.act=null;e.warn=0;if(on)return;Sound.fx('parry');
  W.zones.push({t:0,life:9,step(z){if(!dazed(e))z.t=99},draw(z){const x=e.x,y=e.y+e.d.body[1]-13;for(let i=0;i<3;i++){const a=z.t*6+i*2.094,X=Math.round(x+Math.cos(a)*8),Y=Math.round(y+Math.sin(a)*2.5);g.fillStyle='#14101c';g.fillRect(X-2,Y-1,5,3);g.fillRect(X-1,Y-2,3,5);g.fillStyle='#ffd860';g.fillRect(X-1,Y,3,1);g.fillRect(X,Y-1,1,3);g.fillStyle='#ffffff';g.fillRect(X,Y,1,1)}}})}
// ---- arrows that stay (kept for the archer, whose part comes later): they wait where they where they struck, in the ground or in somebody, until the ground shakes
const QUIVER={keep:7,ground:26,foe:8,
  all(){return W.zones.filter(z=>z.planted&&z.t<z.life)},
  add(o){const L=this.all().filter(z=>o.host?z.host===o.host:!z.host);if(L.length>=(o.host?this.foe:this.ground))L[0].life=0;
    W.zones.push({t:0,life:this.keep,planted:true,...o,step(z){if(z.host){if(z.host.hp<=0){z.host=null;z.flat=false;z.y=W.groundAt(clamp(z.x,1,W.w-1))}else{z.x=z.host.x+z.ox*z.host.dir;z.y=z.host.y+z.oy}}},
      draw(z){if(z.life-z.t<1&&(z.t*14|0)%2)return;g.save();g.translate(Math.round(z.x),Math.round(z.y));if(z.dir<0)g.scale(-1,1);const im=z.flat?IMG.fx_arrow:IMG.fx_rain;if(z.flat)g.drawImage(im,-22,-16);else g.drawImage(im,-im.width+3,-im.height+(z.host?4:3));g.restore()}})},
  /** into somebody: it goes with him, and turns when he turns */
  into(e,x,y,dir,flat){if(e.hp<=0)return;const b=e.d.body,w=b[2]*.55,ox=clamp(x-e.x,-w,w)+rnd(-2,2),oy=clamp(y-e.y,Math.max(b[1]*.8,-34),-5);this.add({host:e,ox:ox*e.dir,oy,x:e.x+ox,y:e.y+oy,dir,flat})},
  /** up they all jump, and then each one looks for somebody */
  rise(p,r,e,k){const L=this.all().filter(z=>Math.abs(z.x-p.x)<r).sort((a,b)=>Math.abs(a.x-p.x)-Math.abs(b.x-p.x));L.forEach((z,i)=>{z.life=0;const s={x:z.x,y:z.y-6,vx:rnd(-22,22),vy:-rnd(150,250),a:-1.57,to:null,at:.3+i*.022};if(z.host&&z.host.hp>0){hurtFoe(z.host,e.rip*k,{kb:0,dir:z.dir,by:MARK,brk:1});s.x=z.x+rnd(-6,6)}
      W.zones.push({t:0,life:1.6,step(q){if(q.t<s.at){s.x+=s.vx/60;s.y+=s.vy/60;s.vy+=520/60;return}if(!s.to||s.to.hp<=0){s.to=W.foes.filter(f=>f.hp>0&&Math.abs(f.x-s.x)<r).sort((a,b)=>Math.hypot(a.x-s.x,a.y-s.y)-Math.hypot(b.x-s.x,b.y-s.y))[0];if(!s.to){q.t=9;puff(s.x,s.y,1);return}s.o=[rnd(-1,1)*s.to.d.body[2]*.5,rnd(-6,6)];Sound.fx('swing')}
        const[hx,hy]=heart(s.to),tx=hx+s.o[0],ty=hy+s.o[1],d=Math.hypot(tx-s.x,ty-s.y),v=460/60;s.a=Math.atan2(ty-s.y,tx-s.x);if(d<=v+2){q.t=9;hurtFoe(s.to,e.fly*k,{kb:30,dir:sign(Math.cos(s.a)),by:MARK,brk:1});return}s.x+=Math.cos(s.a)*v;s.y+=Math.sin(s.a)*v},
        draw(q){const fast=q.t>=s.at,c=Math.cos(s.a),n=Math.sin(s.a);for(let j=0;j<(fast?26:13);j++){g.fillStyle=j<3?'#ffffff':j<11?j>8?'#d85048':'#c08850':j<18?'#add8ef':'#54a5f4';const w=j===2||j>8&&j<11?2:1;g.fillRect(Math.round(s.x-c*j),Math.round(s.y-n*j),w,w)}}})});if(L.length)Sound.fx('bow');return L.length}};
/** one quick cut across somebody, at any angle */
function gash(x,y,L,a,h=2){const c=Math.cos(a),n=Math.sin(a);W.zones.push({t:0,life:.15,draw(z){const u=z.t/.15,l=L*(.55+u*.6),w=h*(1-u);for(const[k,q]of[['#54a5f4',1],['#ffffff',.5]]){g.fillStyle=k;for(let i=-l;i<=l;i++){const e=Math.max(0,Math.round(w*q*(1-Math.abs(i)/l)*2));g.fillRect(Math.round(x+c*i),Math.round(y+n*i-e/2),1,e+1)}}}})}
/** the lines somebody leaves behind who has just been thrown */
function wake(f,life){const T=[];W.zones.push({t:0,life,back:true,step(){T.push([f.x,f.y-9]);if(T.length>14)T.shift()},draw(z){const k=1-z.t/life;for(const[o,c]of[[-7,'#c9d5d9'],[-1,'#ffffff'],[0,'#ffffff'],[6,'#c9d5d9']])for(let i=1;i<T.length;i++){const[x0,y0]=T[i-1],[x1,y1]=T[i],n=Math.max(1,Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(y1-y0)))),up=Math.abs(y1-y0)>Math.abs(x1-x0);if(i/T.length<1-k)continue;g.fillStyle=c;for(let j=0;j<n;j++)g.fillRect(Math.round(lerp(x0,x1,j/n)+(up?o:0)),Math.round(lerp(y0,y1,j/n)+(up?0:o)),1,1)}}})}
/** the soldier's sword while it is out of his hand: it flies off, stays turning at the farthest enemy on its way, and comes back when he calls it or when it has turned long enough. P.blade is the sword; without it he cannot strike */
/** how far a blow was drawn back before he let go: 0 for a quick press, 1 when the blade had lit up */
const pulled=p=>{const a=p.act;return a.full?1:clamp((a.pull-.15)/(a.def.full-.15),0,.95)};
/** which way it will go: up, level or down, by the key held while he draws back. Standing on the ground there is no down, and on an open floor these keys walk */
const aimed=()=>View.active?0:Input.held('up')||Input.held('jump')?-1:Input.held('down')&&P.on!=='ground'?1:0;
const SLANT=[.77,.64];   // forty degrees
const Blade={
  go(p,e,k){const m=e.aim||0,ux=p.dir*(m?SLANT[0]:1),uy=m*SLANT[1],x0=p.x+p.dir*12,y0=p.y-11;if(m>0)e.far=Math.max(e.far,Math.min(190,(W.groundAt(p.x)-y0)/uy));const along=f=>{const[x,y]=heart(f);return{s:(x-x0)*ux+(y-y0)*uy,off:Math.abs((x-x0)*uy-(y-y0)*ux)-f.d.body[2]*.6}},D=m?W.foes.filter(f=>f.hp>0&&!f.gone).map(along).filter(q=>q.s>0&&q.s<e.far+12&&q.off<e.r).map(q=>q.s+8):caught(reach(p,[4,-28,e.far+12,4])).map(f=>(f.x-p.x)*p.dir),b=p.blade={e,k,cast:p.act,x:x0,y:y0,ux,uy,dir:p.dir,gone:12,st:'out',v:430,t:0,a:0,far:D.length?clamp(Math.max(...D)+4,30,e.far):e.far,hit:new Set,tick:0,slot:p.cur};Sound.fx('slash');Sound.fx('dash');
    W.zones.push({t:0,life:99,step:(z,dt)=>{if(P.blade!==b){z.t=99;return}z.ox=b.x;this.step(b,dt)},draw:z=>P.blade===b&&this.draw(b)})},
  call(){const b=P.blade;if(b&&b.st!=='back'){b.st='back';b.v=120;b.hit.clear();Sound.fx('swing')}},
  cut(b,dmg,o){const r=b.e.r,B=[b.x-r,b.y-r,b.x+r,b.y+r];Studio.mark(B,'#7cf0a0');const L=caught(B).filter(f=>!b.hit.has(f));for(const f of L){b.hit.add(f);hurtFoe(f,dmg*b.k,{kb:0,dir:b.dir,by:'skill',cast:b.cast,...o})}return L.length},
  step(b,dt){b.a+=dt;b.t+=dt;const e=b.e;
    if(b.st==='out'){const go=b.v*dt;b.x+=b.ux*go;b.y+=b.uy*go;b.gone+=go;b.v=Math.max(150,b.v-620*dt);if(this.cut(b,e.dmg))Game.stop=Math.max(Game.stop,.03);
      const wall=W.groundAt(b.x+b.dir*12)<b.y+6||b.x<14||b.x>W.w-14||b.y<14;if(wall||b.gone>=b.far){if(b.uy>0)b.y=Math.min(b.y,W.groundAt(b.x)-10);b.st='stay';b.t=0;b.tick=.12}}
    else if(b.st==='stay'){if((b.tick-=dt)<=0){b.tick=.2;b.hit.clear();this.cut(b,e.spin);Sound.fx('swing')}if(b.t>=e.stay)this.call()}
    else{const dx=P.x-b.x,dy=P.y-11-b.y,d=Math.hypot(dx,dy);b.v=Math.min(560,b.v+1500*dt);b.dir=sign(dx)||b.dir;if(this.cut(b,e.back,{kb:90,brk:6}))Game.stop=Math.max(Game.stop,.05);
      if(d<=b.v*dt+9){P.blade=null;Sound.fx('door');if(!P.dead&&P.cur===b.slot&&!P.act&&!P.dash&&P.stun<=0)begin({anim:'soldier_throw',frames:[0],ms:[110],fx:[]},'combo');return}b.x+=dx/d*b.v*dt;b.y+=dy/d*b.v*dt}},
  /** while he draws back: dots along the way it will fly, as far as it would get now */
  way(a){const e=a.def.fx.find(f=>f.type==='hurl'),m=a.aim||0,n=m>0?190:lerp(e.near,e.far,a.full?1:drawn(a)),ux=P.dir*(m?SLANT[0]:1),uy=m*SLANT[1];for(let s=20+(W.t*26)%9;s<n;s+=9){const x=Math.round(P.x+P.dir*12+ux*(s-12)),y=Math.round(P.y-11+uy*(s-12));if(y>W.groundAt(clamp(x,1,W.w-1))-2)break;g.globalAlpha=.9*(1-s/n*.65);g.fillStyle='#142848';g.fillRect(x-1,y-1,4,4);g.fillStyle=a.full?'#ffffff':'#c4e8ff';g.fillRect(x,y,2,2)}g.globalAlpha=1},
  draw(b){const f=(b.a/.035|0)%4,x=Math.round(b.x),y=Math.round(b.y);if(b.st!=='stay')for(const[i,a]of b.e.full?[[4,.15],[3,.25],[2,.35],[1,.5]]:[[2,.2],[1,.4]]){g.globalAlpha=a;const h=Math.hypot(P.x-b.x,P.y-11-b.y)||1,[s,t]=b.st==='out'?[b.ux,b.uy]:[(P.x-b.x)/h,(P.y-11-b.y)/h];g.drawImage(IMG.fx_blade,f*40,0,40,40,x-20-Math.round(s*i*9),y-20-Math.round(t*i*9),40,40)}g.globalAlpha=1;g.drawImage(IMG.fx_blade,f*40,0,40,40,x-20,y-20,40,40)}};
Object.assign(FXS,{
  /** swordsman: gone, and standing behind them, already turned round. Then the cuts come, one after another, more of them for every cut an enemy carried, and a last one that throws. A kill earns nothing: the wait is always the same.
   *  Pressed a second time it is the same step back to where he was */
  blink(p,e){const h=e.home&&p.home,x0=p.x,y0=p.y,dir=h?sign(h.x-p.x):p.dir,line=W.foes.filter(f=>f.hp>0&&(f.x-x0)*dir>-12&&(f.x-x0)*dir<e.reach&&f.y>y0-44&&f.y+f.d.body[1]<y0+30),far=Math.max(0,...line.map(f=>(f.x-x0)*dir+f.d.body[2]+22)),x1=h?h.x:clamp(x0+dir*(far||e.dist),p.hw,W.w-p.hw),y1=h?h.y:Math.min(y0,W.groundAt(x1));
    const slot=p.cur,k=Q(p.spirit().id).attack*powerUp(),B=[Math.min(x0,x1)-10,Math.min(y0,y1)-34,Math.max(x0,x1)+10,Math.max(y0,y1)+4],hit=caught(B),turn=!!h||hit.length>0;
    Object.assign(p,{dir,push:null,dash:null,on:null,inv:Math.max(p.inv,.45),blink:{x0,y0,x1,y1,t:0,turn},home:h?null:{x:x0,y:y0,t:SP(p.spirit().id).skills[1].again.for,slot}});Studio.mark(B,'#7cf0a0');Sound.fx('dash');Sound.fx('slash');puff(x0,y0,5,-dir);
    W.zones.push({t:0,life:.32,back:true,draw(z){const u=z.t/.32;for(let i=0;i<4;i++){const q=(i+.5)/4,a=.6*(1-u)-(1-q)*.2;if(a>0)sprite('sw_blink',4,lerp(x0,x1,q),lerp(y0,y1,q)-1,{flip:dir<0,flash:1,color:'#54a5f4',alpha:a})}streak(x0,(y0+y1)/2-9,Math.abs(x1-x0),3*(1-u),dir,1-u)}});
    const cast=p.act,cut=(f,dmg,kb,by)=>hurtFoe(f,dmg*k,{kb,dir:turn&&!h?-dir:dir,by,cast,brk:e.brk});
    if(!hit.length)return;Game.stop=Math.max(Game.stop,.05);let most=0;const first=nearest(hit,x0);
    for(const f of hit){const q=f===first?1:CUTS.rest;if(cut(f,e.dmg*q,0,MARK)===false)continue;const n=openCuts(f),N=e.cuts+n*2;most=Math.max(most,n);
      W.zones.push({t:0,life:2,i:0,step(z){if(f.hp<=0){z.t=9;return}if(!f.d.boss)f.stun=Math.max(f.stun,.2);const[x,y]=heart(f);
        while(z.i<N&&z.t>=.11+z.i*.042){z.i++;const s=f.d.boss?1.7:1;gash(x+rnd(-7,7)*s,y+rnd(-6,6)*s,rnd(20,30)*s,rnd(-.9,.9)+(z.i%2?0:1.57),2*s);cut(f,e.each*q,0,MARK);shake(1.5);if(z.i%2)Sound.fx('swing');if(f.hp<=0)return}
        if(z.i>=N&&z.t>=.17+N*.042){z.t=9;W.zones.push({t:0,life:.27,draw(q){sprite('fx_cuts',q.t/.054|0,x,y)}});if(n)Feel.play('fxb_burst',x,y,dir,38);Feel.light(x,y,'c',.28);cut(f,(e.last+n*e.per)*q,e.kb,'skill');Game.stop=Math.max(Game.stop,.1+n*.03);shake(4+n*1.5);Sound.fx('big')}}})}
    if(most===CUTS.max)hush(.8,.4)},
  /** swordsman: a wall of thrusts. Small foes are drawn onto the point and held there, unless their own blow is already on its way: nothing shields him before the last thrust */
  flurry(p,e,k){const B=reach(p,[-2,-36,e.reach,6]),dir=p.dir,x=p.x,y=p.y;Studio.mark(B,'#7cf0a0');for(let i=0;i<3;i++){const s={x:x+dir*rnd(10,e.reach-46),y:y-rnd(2,30),L:rnd(34,52),h:rnd(1.4,3)};W.zones.push({t:0,life:.11,draw(z){streak(s.x+dir*z.t*160,s.y,s.L*(1-z.t*3),s.h*(1-z.t*5),dir)}})}
    const L=caught(B),first=nearest(L,x);for(const f of L){if(hurtFoe(f,e.dmg*k*(f===first?1:CUTS.rest),{kb:0,dir,by:MARK,cast:p.act,brk:e.brk})===false)continue;if(f.hp>0&&!f.d.boss&&!f.d.dummy&&!(f.act&&f.act.i>=1)){f.stun=Math.max(f.stun,.3);f.kick={vx:clamp((x+dir*46-f.x)*7,-170,170),t:.05};if(!f.on)f.vy=-60}}
    if(L.length){Game.stop=Math.max(Game.stop,.02);shake(1.5)}Sound.fx('swing')},
  /** ... and the one they were leading up to */
  pierce(p,e,k){const dir=p.dir,x=p.x,y=p.y-10,B=reach(p,[-6,-34,e.reach,6]);Studio.mark(B,'#7cf0a0');p.inv=Math.max(p.inv,.4);W.zones.push({t:0,life:.34,draw(z){const u=z.t/.34;streak(x+dir*(4+u*36),y,e.reach*(1.12-u*.35),11*(1-u)**1.4+.6,dir);if(u<.5)for(const[r,o]of[[17,52],[11,96]]){g.fillStyle='#add8ef';for(let i=0;i<30;i++){const a=i/30*6.283,q=r*(.5+u*1.6);g.fillRect(Math.round(x+dir*(o+u*30)+Math.cos(a)*q*.3),Math.round(y+Math.sin(a)*q),1,2)}}}});
    const L=caught(B),first=nearest(L,x);for(const f of L)hurtFoe(f,e.dmg*k*(f===first?1:CUTS.rest),{kb:260,dir,by:'skill',cast:p.act,brk:e.brk});Game.stop=Math.max(Game.stop,L.length?.17:.05);shake(8);for(const o of[30,90])W.zones.push({t:0,life:.3,glow:'c',x:x+dir*o,y});spark(x+dir*60,y,26,['#ffffff','#add8ef','#54a5f4'],230,.4,0,2);p.push={vx:-dir*70,t:.08};puff(x-dir*8,p.y,8,-dir);Sound.fx('big');Sound.fx('slash')},
  /** how long he goes on depends on what he has prepared: a few thrusts, and more for every cut on the enemy. The timeline is written here, when it is known */
  lunges(p,e,k){const a=p.act,near=caught(reach(p,[-2,-36,e.reach,6])),n=Math.max(0,...near.map(cutsOn)),N=e.n+n*e.per,F=[5,7,9,10,11,6,8],i0=a.i,one={type:'flurry',reach:e.reach,dmg:e.dmg,brk:e.brk};for(const f of near)if(openCuts(f)){const[x,y]=heart(f);W.zones.push({t:0,life:.27,draw(q){sprite('fx_cuts',q.t/.054|0,x,y)}})}if(n===CUTS.max)hush(N*.05+.5,.4);
    a.def={...a.def,frames:[...a.def.frames.slice(0,i0),...Array.from({length:N},(_,i)=>F[i%7]),2,10,11],ms:[...a.def.ms.slice(0,i0),...Array(N).fill(46),70,80,90],fx:[...Array.from({length:N-1},(_,i)=>({at:i0+1+i,...one})),{at:i0+N+1,type:'pierce',...e.last}]};FXS.flurry(p,one,k)},
  /** soldier: one step forward, or as much of it as there is room for before the enemy */
  step(p,e){const d=room(p,e.far);if(d>1)p.push={vx:p.dir*d/e.t,t:e.t}},
  /** soldier: lets go of the sword */
  hurl(p,e,k){const u=pulled(p),f=u===1;Blade.go(p,{...e,aim:p.act.aim||0,far:lerp(e.near,e.far,u),r:f?e.wide:e.r,full:f},k*lerp(e.low,e.top,u));if(f){shake(3);Sound.fx('big');puff(p.x-p.dir*8,p.y,6,-p.dir);p.push={vx:-p.dir*60,t:.07}}},
  /** soldier: turning with the sword out, he can still walk where he likes, a little slower */
  spin(p,e){const m=(Input.held('right')?1:0)-(Input.held('left')?1:0);p.push={vx:m*e.vx,t:.06};if(e.snd)Sound.fx('swing')},
  /** ... and what it does to everybody round him. Once in every turn the picture stops for a moment, which counts as time spent turning; one star, now left and now right, behind whoever is hit, so that he can still be seen */
  whirl(p,e,k){const a=p.act,L=caught(boxOf(p,e.box));FXS.hit(p,e,k);if(!L.length)return;a.spun=(a.spun||0)+e.stop;shake(e.stop?2.5:1);Sound.fx('slash');const at=f=>f.d.boss?[p.x+(sign(f.x-p.x)||p.dir)*24,p.y-10]:heart(f);
    for(const f of L.slice(0,4)){const[x,y]=at(f);spark(x,y,5,['#ffffff','#d0fff0','#70d8c0'],150,.25)}if(e.stop){a.side=-(a.side||-p.dir);const f=nearest(L.filter(f=>(f.x-p.x)*a.side>0),p.x)||nearest(L,p.x),[x,y]=at(f);Feel.play('fxb_star',x,y,sign(f.x-p.x)||p.dir,26,{back:true})}},
  /** ... and the last turn, heavier the longer he has been at it */
  sweep(p,e,k){const u=p.act.u||0;FXS.hit(p,{...e,dmg:lerp(e.dmg,e.top,u),kb:lerp(e.kb,e.far,u),brk:lerp(e.brk,e.hard,u)},k);const L=caught(boxOf(p,e.box));if(L.length){shake(3+2*u);Sound.fx('big');const f=nearest(L,p.x),[x,y]=heart(f),d=sign(f.x-p.x)||p.dir;Feel.play('fxb_burst',f.d.boss?p.x+d*24:x,f.d.boss?p.y-10:y,d,38)}if(u===1){puff(p.x-16,p.y,5,-1);puff(p.x+16,p.y,5,1)}},
  /** soldier: everything he has in one level cut, from behind him right round to the front. Whoever is light enough is swept off his feet */
  slash(p,e,k){const u=pulled(p),full=u===1,pic=full?'fxb_slash2':'fxb_slash',B=reach(p,full?e.wide:e.box),L=caught(B),first=nearest(L,p.x);Studio.mark(B,'#7cf0a0');Sound.fx('slash');Feel.play(pic,p.x+(full?20*p.dir:0),p.y-5,p.dir,40);if(full){shake(6);Sound.fx('big');puff(p.x+p.dir*30,p.y,8,p.dir);spark(p.x+p.dir*50,p.y-10,16,['#ffffff','#c9d5d9','#fff2b8'],200,.35,0,2);W.zones.push({t:0,life:.24,glow:'c',x:p.x+p.dir*46,y:p.y-10})}for(const f of L){hurtFoe(f,lerp(e.dmg,e.top,u)*k*(f===first?1:lerp(1,CUTS.rest,u)),{kb:220,dir:p.dir,shieldDamage:full?12:8,...how(p,e)});if(f.air&&f.hp>0){f.vy=-150;f.air.vx=p.dir*e.fly}if(f.air||f.hp<=0)wake(f,.4)}
    if(L.length){W.zones.find(z=>z.pic===pic&&!z.t).t=.085;Game.stop=Math.max(Game.stop,.17);Sound.fx('big')}},
  /** soldier: the arrow he has been drawing. A quick press looses a plain one; drawn right back it goes through everybody and leaves the first one reeling */
  loose(p,e,k){const a=p.act,u=clamp((a.pull-.2)/(a.def.full-.2),0,1),f=!!a.full;shoot({...how(p,e),x:p.x+p.dir*14,y:p.y-7,kind:'arrow',team:'hero',dmg:lerp(e.dmg,e.top,u)*k,vx:p.dir*lerp(320,470,u),life:.7,pierce:f?4:1,kb:lerp(80,150,u),swift:f,daze:f?e.daze:0,shake:f?2:0});p.push={vx:-p.dir*(f?80:40),t:.08};Sound.fx('bow');if(f){puff(p.x-p.dir*6,p.y,3,-p.dir);Sound.fx('slash')}},
  /** soldier: the ground bursts open in a line, each pillar higher than the last, and throws up whoever stands there */
  quake(p,e,k){const dir=p.dir,x0=p.x,hit=new Set,y0=p.y;if(e.r)QUIVER.rise(p,e.r,e,k);shake(e.n>3?5:3);const strike=f=>{if(hit.has(f))return;hit.add(f);hurtFoe(f,e.dmg*k,{kb:170,dir,by:'skill',brk:e.brk});if(f.air&&f.hp>0){f.vy=e.n>3?-290:-150;f.air.vx=dir*24}Game.stop=Math.max(Game.stop,e.n>3?.09:.05)};caught(reach(p,[-6,-34,24,6])).forEach(strike);Sound.fx('door');W.zones.push({t:0,life:e.n*.06+.4,i:0,step(z){while(z.i<e.n&&z.t>=z.i*.06){const i=z.i++,x=x0+dir*(20+i*21);if(x<4||x>W.w-4){z.i=e.n;break}const y=under(x,y0-26),big=e.n>3&&i>=e.n-2;W.zones.push({t:0,life:.3,draw(q){sprite('fx_pillar',(big?0:3)+Math.min(2,q.t/.1|0),x,y+1,{flip:dir<0})}});puff(x,y,3);spark(x,y-4,5,['#ffffff','#d5cac5','#9a8b85'],120,.4,320,2);shake(big?6:3);if(i%2===0)Sound.fx('land');
      const B=[x-13,y-(big?54:36),x+13,y+4];Studio.mark(B,'#7cf0a0');caught(B).forEach(strike)}}})},
  /** soldier: a handful of arrows straight up into the sky */
  volley(p,e){Sound.fx('bow');const dir=p.dir;for(let i=0;i<e.n;i++){const s={x:p.x+dir*8,y:p.y-14,vx:dir*rnd(70,170),vy:-rnd(560,700)};W.zones.push({t:0,life:.34,step(){s.x+=s.vx/60;s.y+=s.vy/60},draw(z){g.globalAlpha=clamp((z.life-z.t)*8,0,1);for(let j=0;j<16;j++){g.fillStyle=j<3?'#ffffff':j<9?'#add8ef':'#54a5f4';g.fillRect(Math.round(s.x-s.vx/620*j),Math.round(s.y+j),1,1)}g.globalAlpha=1}})}spark(p.x+dir*8,p.y-16,5,['#ffffff','#add8ef'],120,.2)},
  /** ... and what comes down again: over the nearest enemy in front, and following him. It hurts little, but every arrow stays where it struck */
  rain(p,e,k){const dir=p.dir,im=IMG.fx_rain,aim=W.foes.filter(f=>f.hp>0&&(f.x-p.x)*dir>-20&&Math.abs(f.x-p.x)<230).sort((a,b)=>Math.abs(a.x-p.x)-Math.abs(b.x-p.x))[0],s={x:clamp(aim?aim.x:p.x+dir*95,20,W.w-20),n:0};
    const fall=X=>{const G0=W.groundAt(clamp(X,1,W.w-1)),q={x:X-dir*190/3,y:G0-190},v=rnd(560,680);W.zones.push({t:0,life:3,step(z){for(let i=0;i<2;i++){q.y+=v/120;q.x+=dir*v/360;const f=caught([q.x-3,q.y-12,q.x+3,q.y])[0];if(f){z.t=9;hurtFoe(f,e.dmg*k,{kb:0,dir,by:MARK,brk:e.brk});if(!f.d.boss&&f.hp>0)f.stun=Math.max(f.stun,.3);QUIVER.into(f,q.x,q.y,dir);return}if(q.y>=G0){z.t=9;QUIVER.add({x:q.x,y:G0,dir});puff(q.x,G0-1,1);if(s.n%4===0)Sound.fx('hit');return}}},
      draw(){g.save();g.translate(Math.round(q.x),Math.round(q.y));if(dir<0)g.scale(-1,1);for(let j=0;j<26;j+=2){g.globalAlpha=.75*(1-j/26);g.fillStyle=j<13?'#ffffff':'#7cc4f0';g.fillRect(Math.round(-(im.height+j)/3),-im.height-j,1,2)}g.globalAlpha=1;g.drawImage(im,-im.width+3,-im.height);g.restore()}})};
    W.zones.push({t:0,life:e.t+.1,step(z){if(aim&&aim.hp>0)s.x+=clamp(aim.x-s.x,-1.2,1.2);while(s.n<e.n&&z.t>=.3+s.n*(e.t-.3)/e.n){s.n++;fall(s.x+rnd(-e.r,e.r))}}})}});
