// The camera tilts. A room seen from the side has one line of ground; here that line opens into a floor you can walk into and out of.
// Everybody keeps x and y (y is still height, so jumps, blows and boxes stay as they are) and gets one more number, dz: how far towards the lens he stands.
// k goes from 0 (side view) to 1 (floor open) and only the drawing uses it. Nothing in here runs until open() is called; for now only the studio does that.
const View={k:0,on:false,armed:false,lift:56,min:7,max:58,src:null,u:0,slow:0,
  get active(){return this.on||this.k>0},
  reset(armed=false){Object.assign(this,{k:0,on:false,armed,src:null,u:0,slow:0,pull:null,act:null});delete P.dz;this.keys()},
  keys(){for(const a of['jump','up','down'])Input.release(a);delete edge.jump},
  open(){if(this.on)return;this.on=true;this.u=0;this.from=this.k;this.plats=W.plats;W.plats=[];P.dz=P.dz??36;for(const f of W.foes)f.dz=f.dz??30;this.keys()},
  close(){if(!this.on)return;this.on=false;this.u=0;this.from=this.k;W.plats=this.plats||[];if(Game.boss)Game.boss.st=null;this.keys()},
  // ---- where things land in the picture
  scale(d){return 1+(d-32)*.0035},
  dx(x,d){return(x-cam.x-cam.fx-160)*(this.scale(d)-1)*this.k},dy(d){return(d-this.lift)*this.k},
  at(d,x,fn){const a=this.dx(x,d),b=this.dy(d),i=Math.round(a),j=Math.round(b);g.save();g.translate(i,j);g.nudge(a-i,b-j);fn();g.restore()},
  // ---- who can reach whom
  off(a,b,r=11){return this.active&&Math.abs((a.dz??b.dz)-(b.dz??a.dz))>r+(b.d&&b.d.boss?8:0)},
  miss(f,r=24){return this.active&&Math.abs((this.src??P.dz)-(f.dz??P.dz))>r+(f.d.boss?8:0)},
  /** sparks, numbers and marks belong to the depth of whoever made them */
  tag(dz,x){if(!this.active)return;const put=o=>{if(o.dz===undefined){o.dz=dz??32;o.ox=o.x??x??P.x;if(o.step&&o.life){const f=o.step;o.step=(q,dt)=>{const was=View.src;View.src=q.dz;f(q,dt);View.src=was;View.tag(q.dz,q.ox)}}}};parts.forEach(put);nums.forEach(put);W.zones.forEach(put);W.shots.forEach(put)},
  near(){if(!this.active)return;const own=o=>{let m=null,b=1e9;for(const f of W.foes){const q=Math.abs(f.x-o.x);if(q<b){b=q;m=f}}return m?m.dz:P.dz};for(const L of[parts,nums,W.shots,W.zones])for(const o of L)if(o.dz===undefined&&o.x!==undefined){const d=own(o);if(L===W.zones)continue;o.dz=d;o.ox=o.x}this.tag(P.dz)},
  // ---- one step
  step(dt){if(!this.active)return;this.slow-=dt;if(this.k!==(this.on?1:0)){this.u+=dt/(this.on?.95:.6);const u=Math.min(1,this.u),v=u-1,e=this.on?1+2.1*v*v*v+1.1*v*v:u*u*(3-2*u);this.k=u===1?(this.on?1:0):lerp(this.from,this.on?1:0,e)}
    if(!this.on)return;const L=W.foes;for(const e of L){e.dz=e.dz??(e.d.boss?30:clamp((Game.boss?.dz??32)+rnd(-22,22),this.min,this.max));if(e.d.boss||e.hp<=0||e.born<.45||e.stun>0||e.air||e.act||P.dead)continue;const w=P.dz+(e.max*7%9-4)-e.dz;if(Math.abs(w)>3)e.dz+=sign(w)*24*dt}
    for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j],d=b.dz-a.dz;if(a.hp>0&&b.hp>0&&!a.d.boss&&!b.d.boss&&Math.abs(a.x-b.x)<16&&Math.abs(d)<8){const s=(d<0?-1:1)*16*dt;a.dz-=s;b.dz+=s}}
    for(const e of L)e.dz=clamp(e.dz,this.min,this.max);this.near()},
  /** up and down walk. A blow lines him up with whoever he is about to hit, so what looks like a hit is one */
  walk(dt,x0){if(P.dead||!this.on)return;const mz=(Input.held('down')?1:0)-(Input.held('up')?1:0),mx=Input.held('left')!==Input.held('right'),sp=SP(P.spirit().id).speed*(1+ST.speed);
    if(P.dash){if(P.dash.z===undefined){P.dash.z=mz;P.dash.only=mz&&!mx}P.dz+=P.dash.z*165*dt;if(P.dash.only)P.x=lerp(x0,P.x,.12)}
    else if(P.stun<=0&&!P.push&&!P.blink&&!(P.act&&P.act.kind!=='combo'))P.dz+=mz*sp*(P.act?.25:.62)*dt;
    if(this.slow>0&&P.on&&!P.dash&&!P.blink){P.x=lerp(x0,P.x,.5);P.dz-=mz*sp*.3*dt}
    if(P.act!==this.act){this.act=P.act;this.pull=null;if(P.act){const r=P.act.kind==='combo'?62:135,L=W.foes.filter(f=>f.hp>0&&!f.gone&&(f.x-P.x)*P.dir>-24-f.d.body[2]*.5&&Math.abs(f.x-P.x)<r+f.d.body[2]&&Math.abs(f.dz-P.dz)<(P.act.kind==='combo'?26:40)).sort((a,b)=>Math.abs(a.x-P.x)+Math.abs(a.dz-P.dz)*2-Math.abs(b.x-P.x)-Math.abs(b.dz-P.dz)*2);if(L[0])this.pull={f:L[0],t:.16}}}
    const q=this.pull;if(q&&(q.t-=dt)>0){const w=q.f.dz+2-P.dz;P.dz+=clamp(w,-2.6,2.6)}
    // moving with the stick only up or down still looks like walking
    if(mz&&!mx&&!P.act&&!P.dash&&P.on&&P.stun<=0)P.vx=P.dir*6;P.dz=clamp(P.dz,this.min,this.max)},
  // ---- drawing
  /** the backdrop goes up, the cut edge of the ground slides down past the lens, and between the two the floor unrolls */
  room(){const k=this.k,cx=cam.x,cy=cam.y,fx=cx+cam.fx,fy=cy+cam.fy,G=W.ground[0][2],up=this.lift*k,c=W.w/2-fx-160;
    PAR.forEach((f,i)=>{const im=IMG[`bg_${W.theme}_${i}`],y=(W.h-VH-fy)*f*.6-up*[.25,.62,.82,1][i];for(let x=-(fx*f%im.width);x<VW;x+=im.width)g.slide(im,x,y-im.height+180);if(i===2)Forest.mist()});
    g.save();g.translate(-cx,-cy);g.nudge(-cam.fx,-cam.fy);const ox=g.ox,im=IMG['room_'+W.room],fl=IMG['floor_'+W.room],H=fl.height,cut=G-3,top=Math.round(G-up);{const x=c*(this.scale(0)-1)*k,i=Math.floor(x);g.ox=ox+x-i;g.drawImage(im,0,0,im.width,G+2,i,Math.round(-up),im.width,G+2)}
    const rows=Math.min(cy+VH-top,Math.round(H*k));for(let r=0;r<rows;r++){const v=Math.min(H-1,Math.floor(r/Math.max(k,.01)));const x=fx+160+c*(1+(this.scale(v)-1)*k)-fl.width/2,i=Math.floor(x);g.ox=ox+x-i;g.drawImage(fl,0,v,fl.width,1,i,top+r,fl.width,1)}g.ox=ox;
    const y=Math.round(cut+(H-this.lift)*k);if(y<cy+VH)g.drawImage(im,0,cut,im.width,im.height-cut,0,y,im.width,im.height-cut)},
  /** a flat round shape on the floor */
  disc(x,y,rx,rz,c,a=1){g.globalAlpha=a;g.fillStyle=c;for(let j=-Math.round(rz);j<=Math.round(rz);j++){const w=Math.round(rx*Math.sqrt(Math.max(0,1-(j/(rz+.5))**2)));if(w)g.fillRect(Math.round(x)-w,Math.round(y)+j,w*2,1)}g.globalAlpha=1},
  /** only its edge */
  hoop(x,y,rx,rz,c,w=2,a=1,top=-1e9){g.globalAlpha=a;g.fillStyle=c;const R=Math.round(rz);for(let j=Math.max(-R,Math.ceil(top-y));j<=R;j++){const o=Math.round(rx*Math.sqrt(Math.max(0,1-(j/(rz+.5))**2))),i=Math.abs(j)>=R?0:Math.round(rx*Math.sqrt(Math.max(0,1-((Math.abs(j)+1)/(rz+.5))**2))),n=Math.max(w,o-i);g.fillRect(Math.round(x)-o,Math.round(y)+j,n,1);g.fillRect(Math.round(x)+o-n,Math.round(y)+j,n,1)}g.globalAlpha=1},
  people(){const G=W.ground[0][2],Z=(z,fn)=>z.full?fn():this.at(z.dz??32,z.ox??P.x,fn),L=[];for(const z of W.zones)if(z.floor)Z(z,()=>z.draw(z));
    for(const f of W.foes)if(!(f.hp<=0&&f.dead>.6)&&!f.gone){const u=clamp((G-f.y)/140,0,.6);this.at(f.dz,f.x,()=>this.disc(f.x,G+1,(f.d.boss?30:9)*(1-u),(f.d.boss?8:3)*(1-u),'#140e20',.42))}this.at(P.dz,P.x,()=>this.disc(P.x,G+1,9-clamp((G-P.y)/22,0,4),3,'#140e20',.45));
    for(const z of W.zones)if(z.draw&&z.back&&!z.floor)Z(z,()=>z.draw(z));
    for(const f of W.foes)if(!f.gone)L.push([f.dz,f.x,()=>drawFoe(f)]);L.push([P.dz+.1,P.x,drawHero]);for(const s of W.shots)L.push([s.dz??32,s.x,()=>drawShot(s)]);L.sort((a,b)=>a[0]-b[0]).forEach(o=>this.at(...o));
    for(const z of W.zones)if(z.draw&&!z.back&&!z.floor)Z(z,()=>z.draw(z))},
  fx(){for(const p of parts){g.fillStyle=p.c;g.fillRect(Math.round(p.x+this.dx(p.x,p.dz??32)),Math.round(p.y+this.dy(p.dz??32)),p.size,p.size)}},
  nums(){if(!digits.off)for(const n of nums)digits(n.s,n.x+this.dx(n.x,n.dz??32),n.y+this.dy(n.dz??32),n.t<.15?'#8a8494':n.c,n.z)}};
// ---- the parts of the game that need to know about depth, wrapped so that the side view runs exactly the code it always ran
{const hero=stepHero,hurt=hurtFoe,hurtP=hurtHero,foes=stepFoes,king=BRAIN.slimeKing;
  stepHero=dt=>{if(!View.active)return hero(dt);const x=P.x;hero(dt);View.walk(dt,x);View.tag(P.dz,P.x)};
  hurtFoe=(e,dmg,o={})=>{if(e.gone)return;if(!View.active)return hurt(e,dmg,o);if(o.by==='combo'?View.miss(e,16):['skill','swap',MARK].includes(o.by)&&View.miss(e,26))return;View.tag(View.src??P.dz,P.x);hurt(e,dmg,o);View.tag(e.dz,e.x)};
  hurtHero=(n,dir,src)=>{if(View.active&&src&&src.dz!==undefined&&View.off(src,P,13))return false;const r=hurtP(n,dir,src);View.tag(P.dz,P.x);return r};
  stepFoes=dt=>{foes(dt);View.step(dt)};
  BRAIN.slimeKing=(e,dt)=>View.on||View.armed?King.step(e,dt,king):king(e,dt)}
// ---- the slime king once there is a floor: his shadow hunts, his landing sends a ring out over the ground, his blade falls along one lane, his spit marks where it will come down
const King={
  mark(o){W.zones.push({t:0,back:true,floor:true,ox:o.x,...o})},
  G:()=>W.ground[0][2],
  /** is the hero standing inside this oval on the floor? */
  under(x,dz,rx,rz){return((P.x-x)/rx)**2+((P.dz-dz)/rz)**2<1},
  step(e,dt,side){const S=e.st||(e.st={n:'rest',t:.9,last:''});if(!View.on&&!S.view){if(e.hp<e.max*.5&&(S.n==='rest'||S.n==='land'))e.st={n:'gone',view:true,t:0};else return side(e,dt);return}
    const T=e.st,G=this.G(),hot=e.hp<e.max*.28,sp=hot?1.2:1,go=(n,o={})=>{e.st={n,view:true,t:0,last:T.last,left:T.left,...o}};T.t+=dt*(T.n==='gone'?1:sp);const t=T.t;e.vx=0;
    if(!T.view){e.st={n:'rest',view:true,t:0,last:'',wait:.8};return}
    if(T.n==='gone')return this.smash(e,T,dt);
    if(T.n==='calm'){e.pose=t<.5?['sking_jump',t<.25?5:6]:['sking_idle',(W.t*7|0)%6];e.dir=sign(P.x-e.x);if(t>1.5)go('rest',{wait:.1});return}
    if(T.n==='rest'){e.pose=['sking_idle',(W.t*7|0)%6];e.dir=sign(P.x-e.x);const w=P.dz-e.dz;if(Math.abs(w)>4)e.dz+=sign(w)*9*dt;if(t<(T.wait||.8))return;
      if(e.phase<3&&e.hp<e.max*.28){e.phase=3;return go('call')}
      const k=Studio.choose(['hop','slam','blade','spit','spout','crown','dash'])||pick((Math.abs(P.x-e.x)<100?['blade','blade','hop','slam','spit','spout','crown']:['hop','slam','slam','spit','spout','crown','dash','dash']).filter(k=>k!==T.last&&k!==T.old));go(k,{last:k,old:T.last,left:k==='hop'?3:1});if(k==='blade'){e.warn=.8;Sound.fx('rise')}else if(k==='slam')e.warn=.5;else if(k!=='hop'&&k!=='spit'){e.warn=.6;Sound.fx(k==='spout'?'roar':'rise')}return}
    // the floor opens under the hero, again and again, and beside him too
    if(T.n==='spout'){const n=hot?9:6,q=(t-.45)/.28;T.f=T.f||0;e.pose=['sking_jump',t<.2?0:q>=0&&q<n&&q%1>.55?0:1];if(q>=T.f&&T.f<n){this.spout(P.x,P.dz);if(T.f%2){const a=rnd(0,6.28);this.spout(P.x+Math.cos(a)*62,P.dz+Math.sin(a)*24)}T.f++;shake(2)}if(q>n+2)go('rest',{wait:.5});return}
    // the crown flies round in a loop that passes the hero; the dots show it before he throws
    if(T.n==='crown'){if(!T.o){e.dir=sign(P.x-e.x);const rx=clamp(Math.abs(P.x-e.x)*.5+18,62,120),far=P.dz>e.dz?1:-1;T.o={x:e.x+e.dir*rx,dz:clamp(e.dz,View.min+17,View.max-17),rx,rz:17*far};const o=T.o,dx=e.dir;this.mark({x:o.x,dz:o.dz,life:.85/sp,draw:z=>{const u=z.t/z.life;for(let i=0;i<34*Math.min(1,u*1.8);i++){const a=i/34*6.283,x=o.x-Math.cos(a)*o.rx*dx,q=o.dz+Math.sin(a)*o.rz,X=Math.round(x+View.dx(x,q)-View.dx(o.x,o.dz)),Y=Math.round(G+q-o.dz);g.fillStyle=u>.75&&(W.t*18|0)%2?'#ffffff':'#ff5040';g.fillRect(X-2,Y,4,2)}}})}
      if(t<.85){e.pose=['sking_spit',t<.4?0:1];return}if(!T.c)T.c=Goo.crown(e,e.d.skillDmg.crown,T.o);e.pose=['sking_spit',t<1.1?2:3];if(T.c.done||t>6)go('rest',{wait:.5});return}
    // he slides the whole length of the floor along one lane; when he is losing he comes back along another
    if(T.n==='dash'){const W0=.8;if(t<W0){if(!T.lane){T.lane=clamp(P.dz,View.min+4,View.max-4);T.z=e.dz;e.dir=sign(P.x-e.x);if(e.dir>0?e.x>W.w-90:e.x<90)e.dir*=-1;const d=e.dir;this.mark({x:e.x+d*60,dz:T.lane,life:W0/sp,draw:z=>{const q=z.t/z.life,x=Math.round(e.x),w=Math.round((d>0?W.w-x:x)*Math.min(1,q*2)),X=d>0?x:x-w;g.globalAlpha=.2+.2*q;g.fillStyle='#ff5040';g.fillRect(X,G-10,w,22);g.globalAlpha=1;g.fillStyle=q>.8&&(W.t*18|0)%2?'#ffffff':'#ff5040';g.fillRect(X,G-11,w,1);g.fillRect(X,G+12,w,1);for(let i=16;i<w-8;i+=26)for(let j=-4;j<=4;j++)g.fillRect(x+d*(i+4-Math.abs(j)),G+j,2,1)}})}e.dz=lerp(T.z,T.lane,Math.min(1,t/.4));e.pose=['sking_jump',t<.22?0:(t*22|0)%3?1:5];return}
      if(!T.f){T.f=1;T.k=e.x;Sound.fx('dash');Sound.fx('splat');shake(4);Goo.bow(e,()=>e.st===T)}e.x=clamp(e.x+e.dir*265*dt*sp,40,W.w-40);e.pose=['sking_jump',5];if(Math.abs(P.x-e.x)<44&&Math.abs(P.dz-T.lane)<12&&P.y>G-16)hurtHero(e.d.skillDmg.dash2,sign(P.x-e.x)||e.dir,null);if(Math.abs(e.x-T.k)>30){T.k=e.x;Goo.trail(e.x-e.dir*20,G,T.lane,true)}
      if(e.x<=40||e.x>=W.w-40){shake(7);Sound.fx('door');Goo.splash(e.x+e.dir*30,G,false,T.lane+1);if(hot&&!T.again)go('dash',{again:1});else go('rest',{wait:1.2})}return}
    // four of them, from four corners
    if(T.n==='call'){e.pose=['sking_spit',t<.4?1:2];if(t>.45&&!T.did){T.did=1;shake(4);Sound.fx('splat');for(const[a,b]of[[-1,12],[1,12],[-1,54],[1,54]]){const f=spawn('slime',clamp(P.x+a*92,16,W.w-16),G);f.dz=b}}if(t>1.1)go('rest');return}
    // three slams, quick, slow, quick, each at the hero but never close to the last one
    if(T.n==='hop'){const slow=T.left===2,D=slow?.9:.56,c=T.left===3?.3:slow?.9:.62;if(t<c){const q=c-t;e.pose=['sking_jump',T.left<3&&t<.36?(t<.2?5:6):q>c*.3?0:1];return}if(!T.to){T.to=[slamSpot(e,slow?220:170),P.dz];T.x=e.x;T.z=e.dz;e.dir=sign(T.to[0]-e.x)||e.dir;Sound.fx('leap');const[a,b]=T.to;this.mark({x:a,dz:b,life:D/sp,draw:z=>this.warn(z,a,34,12)})}
      const u=Math.min(1,(t-c)/D);e.x=lerp(T.x,T.to[0],u);e.dz=lerp(T.z,T.to[1],u);e.y=G-Math.sin(u*Math.PI)*(slow?86:52);e.vy=0;e.pose=['sking_jump',u<.4?2:u<.6?3:4];if(u===1){this.land(e,36,13,e.d.skillDmg.hop2,false);T.left--;go(T.left>0?'hop':'rest',{wait:.75})}return}
    // out of sight, and his shadow comes after the hero; it stops for a moment before he falls
    if(T.n==='slam'){if(t<.45){e.pose=['sking_jump',t<.25?0:1];return}if(!T.up){T.up=1;Sound.fx('leap');puff(e.x,G,10)}
      if(t<.85){e.pose=['sking_jump',2];e.y=G-(t-.45)*620;e.vy=0;return}e.gone=true;e.y=-200;e.vy=0;
      if(!T.sh){T.sh=1;this.mark({x:e.x,dz:e.dz,life:9,draw:z=>{if(e.st!==T){z.t=9;return}z.ox=e.x;z.dz=e.dz;const q=clamp((T.t-.85)/1.15,0,1),lock=T.t>1.75;View.disc(e.x,G+1,14+q*28,4+q*11,'#140e20',.35+q*.25);View.hoop(e.x,G+1,14+q*28,4+q*11,lock&&(W.t*16|0)%2?'#ffffff':'#ff5040',2)}})}
      if(t<1.75){const a=P.x-e.x,b=P.dz-e.dz,n=Math.hypot(a,b)||1,v=Math.min(n,112*dt);e.x=clamp(e.x+a/n*v,40,W.w-40);e.dz=clamp(e.dz+b/n*v,View.min,View.max);return}
      if(t<2.05)return;e.gone=false;const u=Math.min(1,(t-2.05)/.16);e.y=lerp(-60,G,u);e.vy=0;e.pose=['sking_jump',4];if(u===1){this.land(e,44,17,e.d.skillDmg.slam2,true);if(hot)this.ring(e.x,e.dz,.4);go('rest',{wait:1.35})}return}
    // up, back, down along one lane. The blade sticks, and that is the moment to come round and hit him
    if(T.n==='blade'){const i=[.2,.36,.86,.95,1.8,2].findIndex(q=>t<q);if(!T.lane){T.lane=e.dz=clamp(e.dz+clamp(P.dz-e.dz,-16,16),View.min,View.max);e.dir=sign(P.x-e.x);const d=e.dir;this.mark({x:e.x+d*52,dz:T.lane,life:.86/sp,draw:z=>{const q=z.t/z.life,x=Math.round(e.x),w=Math.round(100*Math.min(1,q*2.4)),X=d>0?x:x-w;g.globalAlpha=.22+.2*q;g.fillStyle='#ff5040';g.fillRect(X,G-11,w,23);g.globalAlpha=1;g.fillStyle=q>.8&&(W.t*18|0)%2?'#ffffff':'#ff5040';g.fillRect(X,G-12,w,1);g.fillRect(X,G+12,w,1);g.fillRect(d>0?X+w:X-1,G-12,1,25)}})}
      if(i<0)return go('rest',{wait:.5});e.pose=['sking_blade',i];if(i>=3&&!T.did){T.did=1;shake(8);Sound.fx('swing');Sound.fx('door');for(let q=20;q<100;q+=16)puff(e.x+e.dir*q,G,4,e.dir);const a=(P.x-e.x)*e.dir;if(a>-10&&a<102&&Math.abs(P.dz-T.lane)<13&&P.y>G-40)hurtHero(e.d.skillDmg.blade2,e.dir,null);Goo.splash(e.x+e.dir*60,G,false,T.lane+1)}return}
    // rings on the ground first, then what falls into them. What is left there is sticky
    if(T.n==='spit'){if(t<.45){e.pose=['sking_spit',t<.25?0:1];return}e.pose=['sking_spit',t<.8?2:4];if(!T.did){T.did=1;Sound.fx('splat');const n=hot?9:6;for(let i=0;i<n;i++)this.glob(e,i?clamp(P.x+rnd(-95,95),14,W.w-14):P.x,i?rnd(View.min,View.max):P.dz,i*.07)}if(t>1.5)go('rest',{wait:.5})}},
  /** the ground says where: an oval that fills up while there is time to leave it */
  warn(z,x,rx,rz){const G=this.G(),u=clamp(z.t/z.life,0,1),hot=u>.75&&(W.t*18|0)%2;View.disc(x,G+1,rx*u,rz*u,'#ff5040',.32);View.hoop(x,G+1,rx,rz,hot?'#ffffff':'#ff5040',2)},
  land(e,rx,rz,dmg,big){const G=this.G();e.y=G;e.vy=0;shake(big?9:4);Sound.fx('splat');if(big)Sound.fx('door');Goo.splash(e.x,G,big,e.dz+1);puff(e.x-24,G,5,-1);puff(e.x+24,G,5,1);if(this.under(e.x,e.dz,rx,rz)&&P.y>G-24)hurtHero(dmg,sign(P.x-e.x),null);if(big){Game.stop=Math.max(Game.stop,.06);this.ring(e.x,e.dz,0)}},
  /** runs out over the floor; jump it or dash through it */
  ring(x,dz,late){const G=this.G(),v=132,K=.42;this.mark({x,dz,t:-late,life:1.5,hit:false,step:z=>{if(z.t<0||z.hit)return;const r=30+z.t*v,d=Math.hypot(P.x-x,(P.dz-dz)/K);if(Math.abs(d-r)<8&&P.y>G-7&&P.inv<=0){z.hit=true;hurtHero(FOE('sking').skillDmg.wave,sign(P.x-x),null)}},
    draw:z=>{if(z.t<0)return;const r=30+z.t*v,a=clamp((z.life-z.t)*3,0,1);// a low wall of goo, with teeth that ride on it; what would stand beyond the far edge of the floor is not drawn
      const top=G+View.min-3-dz;for(const[c,o,h,w]of[['#000000',2,0,9],['#3b7d4f',1,1,7],['#63ab3f',1,3,4]])View.hoop(x,G+1-h,r+o,(r+o)*K,c,w,a,top);
      g.globalAlpha=a;for(let i=0;i<48;i++){const q=-Math.PI/2+(i%2?-1:1)*(Math.ceil(i/2)/48)*6.283,s=Math.sin(q)*r*K;if(r<70&&i%4>1||G+s<top)continue;Goo.cell('fx_crest',18,(z.t*12+i*2|0)%6,x+Math.cos(q)*r,G+2+s,9,15)}g.globalAlpha=1}})},
  spout(x,dz){Goo.spout(clamp(x,14,W.w-14),clamp(dz,View.min,View.max),FOE('sking').skillDmg.spout2)},
  glob(e,x,dz,late){const G=this.G(),x0=e.x+e.dir*14,z0=e.dz,D=.85;this.mark({x,dz,t:-late,life:D,draw:z=>z.t>=0&&this.warn(z,x,15,6),step:z=>{if(z.t>=D-.02&&!z.did){z.did=1;Sound.fx('puff');Goo.splash(x,G,false,dz+1);if(this.under(x,dz,17,8)&&P.y>G-16)hurtHero(e.d.skillDmg.spit,sign(P.x-x),null);
      this.mark({x,dz,life:3.4,step:q=>{if(this.under(x,dz,16,7)&&P.on)View.slow=.1},draw:q=>{const s=Math.min(1,q.t*10,(q.life-q.t)*3);View.disc(x,G+1,15*s,5*s,'#1c3c34');View.disc(x,G+1,14*s,4*s,'#63ab3f');View.disc(x-2,G,9*s,2*s,'#a0c537')}})}}});
    W.zones.push({t:-late,life:D,x:x0,dz:z0,ox:x0,step(z){const u=clamp(z.t/D,0,1);z.ox=z.x=lerp(x0,x,u);z.dz=lerp(z0,dz,u);z.y=lerp(G-34,G-3,u)-Math.sin(u*Math.PI)*66},draw(z){if(z.t<0)return;for(const[c,r]of[['#14101c',5],['#63ab3f',4],['#a0c537',2]])View.disc(z.x-(r===2?1:0),z.y-(r===2?1:0),r,r,c)}})},
  /** half beaten he jumps clean out of the picture, and the ground does not survive his coming back */
  smash(e,S,dt){const G=this.G(),t=S.t;P.inv=Math.max(P.inv,.2);W.shots=W.shots.filter(s=>s.team==='hero');
    if(t<.45){e.pose=['sking_jump',t<.25?0:1];if(!S.a){S.a=1;e.warn=.4;Sound.fx('roar');for(const f of W.foes)if(f!==e){f.act=null;f.flee=true}}return}
    if(t<.95){if(S.a===1){S.a=2;Sound.fx('leap');shake(4);puff(e.x,G,14)}e.pose=['sking_jump',2];e.y=G-(t-.45)*640;e.vy=0;return}
    if(t<2.35){e.gone=true;e.y=-220;e.vy=0;if(S.a===2){S.a=3;Sound.fx('rise');W.zones.push({t:0,life:1.6,draw:()=>{if(e.st!==S||S.a>3)return;const u=clamp((S.t-.95)/1.4,0,1),w=Math.round(8+u*46);g.fillStyle='rgba(20,14,32,.6)';g.fillRect(Math.round(e.x)-w,G,w*2,2);g.fillStyle=u>.7&&(W.t*16|0)%2?'#ffffff':'#ff5040';g.fillRect(Math.round(e.x)-w-2,G-1,3,4);g.fillRect(Math.round(e.x)+w,G-1,3,4)}})}e.x=t<2?lerp(e.x,clamp(P.x,70,W.w-70),.09):e.x;shake((t-.95)*1.6);return}
    if(t<2.5){e.gone=false;e.pose=['sking_jump',4];e.y=lerp(-90,G,clamp((t-2.35)/.14,0,1));e.vy=0;return}
    // the hit: everything stops, then the floor opens
    e.y=G;e.vy=0;e.dz=22;P.dz=40;P.dash=null;P.stun=0;P.act=null;P.push={vx:sign(P.x-e.x)*150,t:.28};P.vy=-235;P.on=null;P.inv=1.8;View.open();e.st={n:'calm',view:true,t:0,last:'slam'};Game.stop=.22;shake(14);Goo.splash(e.x,G,true,e.dz+1);for(const s of['big','boom','door','splat'])Sound.fx(s);
    for(let i=0;i<70;i++)parts.push({x:e.x+rnd(-60,60),y:G-rnd(0,6),vx:rnd(-170,170),vy:rnd(-330,-90),t:rnd(.6,1.3),life:1.3,c:pick(['#6c3c30','#8c5038','#4a2830','#d08c40','#a0c537']),grav:620,size:pick([2,2,3,4]),dz:rnd(10,56),floor:G});
    this.mark({x:e.x,dz:24,life:1.1,draw:z=>{const a=clamp(1-z.t/1.1,0,1);for(let r=0;r<3;r++)View.hoop(e.x,G+1,(40+z.t*230)*(1-r*.09),(16+z.t*70)*(1-r*.09),['#ffffff','#f0c088','#c67870'][r],3,a)}});
  }};
