// The second lot of trinkets, and what a trinket's quality means: how often it turns up, what it costs, and the light it stands in. Pictures: art/relics.py.
// Those that only add to a number are in data/items.json. The rest is here, asked for at a few places: a blow is weighed (power), swung (swing), lands (hit), somebody falls (kill); he dashes, uses a skill, changes over, comes down.
const cell=(k,n,i,x,y,{flip=false,ax,ay,alpha=1}={})=>{const im=IMG[k],w=im.width/n,h=im.height;g.save();g.translate(Math.round(x),Math.round(y));if(flip)g.scale(-1,1);g.globalAlpha=alpha;g.drawImage(im,(i|0)*w,0,w,h,-(ax??w/2|0),-(ay??h/2|0),w,h);g.restore()};
const Relic={
  near(x,y,r,not){return W.foes.filter(f=>f.hp>0&&!f.gone&&f!==not&&!(not&&not.has&&not.has(f))&&Math.hypot(f.x-x,(heart(f)[1]-y)*.8)<r+f.d.body[2]).sort((a,b)=>Math.hypot(a.x-x,a.y-y)-Math.hypot(b.x-x,b.y-y))},
  /** a blow of the thing itself, not of his hand. A light one does not count towards the two in a row after which a foe pulls himself together, nor does it hold up one who is in the air */
  hurt(f,dmg,o={}){const n=f.combo,p=f.poise,vy=f.vy,up=!f.on,light=(o.kb??40)<60;Feel.still=true;hurtFoe(f,dmg*powerUp(),{kb:40,dir:sign(f.x-P.x),by:'left',...o});Feel.still=false;if(light){f.combo=n;f.poise=p;if(up&&f.hp>0&&!flies(f))f.vy=vy}},
  /** a picture that plays once: n frames of ms each, the spot (ax, ay) of its cell at x, y. Behind the people unless told otherwise */
  show(k,n,x,y,ms,o={}){W.zones.push({t:0,life:n*ms/1000,back:!o.front,x,ox:x,dz:o.dz??P.dz,draw(z){if(o.on){x=o.on.x+(o.dx||0);y=o.on.y+(o.dy||0)}cell(k,n,Math.min(n-1,z.t*1000/ms|0),x,y,o)}})},
  boom(x,y,dz){this.show('fx_boom',9,x,y+1,55,{front:true,ax:66,ay:98,dz})},
  rime(x,y,small){small?this.show('fx_rime2',9,x,y+1,42,{ay:60}):this.show('fx_rime',9,x,y+1,45,{ay:89})},
  // ---- his blows
  power(e,by,dir){let k=0,a=P.act;if(ST.has('whetstone')&&by==='combo'&&a&&a.last)k+=.3*ST.count('whetstone');if(ST.has('candle')&&P.hp>=ST.maxHp)k+=.15*ST.count('candle');if(ST.has('icicle')&&e.hp>=e.max)k+=.25*ST.count('icicle');if(ST.has('sling')&&!P.on)k+=.2*ST.count('sling');
    if(ST.has('catpaw')&&dir&&dir===e.dir&&!e.d.dummy){k+=.35*ST.count('catpaw');if((by==='combo'||by==='skill')&&!(e.clawed>W.t)){e.clawed=W.t+.3;const[x,y]=heart(e);W.zones.push({t:0,life:.25,x,dz:e.dz,ox:x,draw(z){cell('fx_claw',5,Math.min(4,z.t/.05),x,y,{flip:dir<0})}})}}return k},
  /** the frame in which a plain blow falls, whether it hits or not */
  swing(a,e,k){if(ST.has('dragonfang')&&P.breath>W.t){P.breath=0;Sound.fx('whoosh');this.fire(P.x+P.dir*14,P.y-10,P.dir,0,16*k*ST.count('dragonfang'))}
    if(ST.has('shadow')){const x=P.x,y=P.y,dir=P.dir,id=a.def.anim,f=a.def.frames[a.i],dz=P.dz,B=boxOf(P,e.box);W.zones.push({t:0,life:.34,back:true,x,ox:x,dz,step(z){if(!z.d&&z.t>.13){z.d=1;Sound.fx('swing');for(const q of caught(B))Relic.hurt(q,e.dmg*.4*k*ST.count('shadow'),{kb:20,dir})}},draw(z){if(z.t<.08)return;sprite(id,f,x-dir*9,y-1,{flip:dir<0,flash:1,color:z.t<.2?'#8c5cd0':'#54348c',alpha:.75*(1-Math.max(0,z.t-.16)/.18)})}})}
    if(a.last&&ST.has('storm')){const f=caught(boxOf(P,e.box))[0];if(f)this.chain(f,k*ST.count('storm'))}},
  hit(e,by){if(by==='skill'&&ST.has('winter')&&!(e.freeze>.9))chill(e,1.2*ST.count('winter'));if(by==='combo'&&P.act&&P.act.last&&ST.has('furnace'))e.burn=Math.max(3,e.burn||0);
    if(by==='skill'&&ST.has('meteor')&&!(P.fall>W.t)){P.fall=W.t+10/ST.count('meteor');this.meteor(e)}},
  kill(e){const[x,y]=heart(e);if(ST.has('soulbadge')&&!e.d.boss)this.soul(x,y,e);
    if(ST.has('furnace')&&(e.burn>0||P.act&&P.act.kind==='combo'&&P.act.last)){const f=this.near(x,y,120,e)[0];if(f)W.zones.push({t:0,life:.35,x,ox:x,dz:f.dz,step(z){if(z.t>.3&&!z.d){z.d=1;if(f.hp>0){f.burn=3;spark(...heart(f),6,Fire.COL,55,.24)}}},draw(z){const u=Math.min(1,z.t/.3),[a,b]=heart(f);cell('fx_breath',6,z.t*14%6,lerp(x,a,u),lerp(y,b,u)-Math.sin(u*3.14)*16,{flip:a<x})}})}
    if(ST.has('winter')&&e.freeze>0){this.spikes(e.x,under(e.x,e.y),e.dz);Sound.fx('glass');for(const f of this.near(x,y,62,e))chill(f,1.6)}},
  // ---- things that fly, fall or stand up
  fire(x,y,d,vy,dmg){W.zones.push({t:0,life:1.1,glow:'w',x,y,ox:x,dz:P.dz,step(z,dt){z.x+=d*240*dt;z.y+=vy*dt;z.ox=z.x;const f=caught([z.x-7,z.y-7,z.x+7,z.y+7])[0];if(f){z.t=9;Relic.hurt(f,dmg,{fire:true,kb:90,dir:d,brk:4});Sound.fx('boom');spark(z.x,z.y,16,Fire.COL,130,.35);spark(...heart(f),6,Fire.COL,55,.24)}else if(z.y>=under(z.x,z.y-6)-2||z.x<2||z.x>W.w-2){z.t=9;spark(z.x,z.y,10,Fire.COL,90,.3)}},draw(z){cell('fx_breath',6,z.t*14%6,z.x-d*6,z.y,{flip:d<0})}})},
  spikes(x,y,dz){W.zones.push({t:0,life:.62,back:true,x,ox:x,dz,draw(z){cell('fx_icespike',7,z.t<.12?z.t/.045:z.t<.44?3:z.t<.53?5:6,x,y+1,{ay:31})}})},
  soul(x,y,from){let vx=rnd(-40,40),vy=-95;W.zones.push({t:0,life:2.4,x,y,ox:x,dz:from.dz,step(z,dt){const f=z.f&&z.f.hp>0?z.f:z.f=Relic.near(z.x,z.y,170,from)[0];if(z.t>.35&&f){const[a,b]=heart(f),q=Math.hypot(a-z.x,b-z.y)||1,v=170+z.t*90;vx=lerp(vx,(a-z.x)/q*v,.16);vy=lerp(vy,(b-z.y)/q*v,.16);if(q<11){z.t=9;Relic.hurt(f,14*ST.count('soulbadge'),{dir:sign(vx)});spark(z.x,z.y,14,['#ecffff','#90e8f0','#4ca8c0'],110,.35);Sound.fx('crack')}}else vy*=.95;z.x+=vx*dt;z.y+=vy*dt;z.ox=z.x;z.dz=f?f.dz:z.dz;if(Math.random()<.3)spark(z.x,z.y,1,'#90e8f0',14,.35)},draw(z){cell('fx_soul',6,z.t*11%6,z.x,z.y,{flip:vx<0,alpha:f_(z)})}});const f_=z=>Math.min(1,z.t*5,(2.4-z.t)*3)},
  /** lightning from one to the next, three at most */
  chain(f,k){const L=[f],S=new Set([f]);while(L.length<3){const[x,y]=heart(L.at(-1)),n=this.near(x,y,78,S)[0];if(!n)break;L.push(n);S.add(n)}const P0=[[P.x+P.dir*12,P.y-10],...L.map(heart)];Sound.fx('crack');
    const way=()=>P0.slice(1).map(([X,Y],i)=>{const[x,y]=P0[i],n=Math.max(2,Math.hypot(X-x,Y-y)/9|0);return Array.from({length:n+1},(_,j)=>[lerp(x,X,j/n)+(j%n?rnd(-4,4):0),lerp(y,Y,j/n)+(j%n?rnd(-5,5):0)])});let w=way(),tick=0;
    W.zones.push({t:0,life:.24,x:f.x,ox:f.x,dz:f.dz,step(z){if(!z.d){z.d=1;L.forEach((q,i)=>{Relic.hurt(q,(i?9:12)*k,{kb:30,brk:3});Feel.light(...heart(q),'c',.2)})}if(z.t>tick){tick+=.06;w=way()}},draw(){for(const[c,r]of[['#3070c0',2],['#6cb4f4',1],['#ffffff',0]]){g.fillStyle=c;for(const s of w)for(let i=1;i<s.length;i++){const[a,b]=s[i-1],[m,n]=s[i],l=Math.max(Math.abs(m-a),Math.abs(n-b),1);for(let j=0;j<=l;j++)g.fillRect(Math.round(lerp(a,m,j/l))-r,Math.round(lerp(b,n,j/l))-(r>1?1:r),r*2+1,r>1?3:r*2+1)}}}})},
  meteor(f){const x=f.x,y=under(f.x,f.y);Sound.fx('whoosh');W.zones.push({t:0,life:.42,glow:'w',x,y,ox:x,dz:f.dz,step(z){if(z.t>.4&&!z.d){z.d=1;Sound.fx('boom');shake(4);Relic.boom(x,y,z.dz);Fire.burst(x,y,5,10);spark(x,y-8,26,Fire.COL,170,.5,90,2);for(const q of Relic.near(x,y-8,30))Relic.hurt(q,26,{kb:170,brk:12,fire:true,dir:sign(q.x-x)})}},draw(z){const u=1-Math.min(1,z.t/.4);cell('fx_meteor',6,z.t*16%6,x+u*62,y-u*150,{ax:18,ay:104})}})},
  // ---- what he does besides
  dash(){if(ST.has('dragonfang'))P.breath=W.t+2;if(ST.has('twinmirror')){const x=P.x,y=P.y,flip=P.dir<0,id=P.spirit().id,dz=P.dz;W.zones.push({t:0,life:1.1,back:true,x,ox:x,dz,step(z){if(z.t>.7&&!z.d){z.d=1;Sound.fx('glass');for(const f of Relic.near(x,y-9,34)){Relic.hurt(f,14*ST.count('twinmirror'),{kb:70,dir:sign(f.x-x)});chill(f,.9)}}},draw(z){if(z.t<.7){const w=z.t>.5&&(z.t*24|0)%2;sprite(id+'_idle',(z.t*7|0)%6,x,y-1,{flip,over:w?1:.72,overColor:w?'#ffffff':'#8cd0f4',alpha:.85})}else cell('fx_shards',7,Math.min(6,(z.t-.7)/.057),x,y-10)}})}},
  swap(){const n=ST.count('snowcloud');for(let i=0;i<n;i++)this.cloud((i-(n-1)/2)*18,i*.06)},
  cloud(offset,delay){const x=P.x+offset;let next=.4+delay;W.zones.push({t:0,life:4.4,x,y:P.y-52,ox:x,dz:P.dz,step(z,dt){const f=Relic.near(P.x,P.y-9,96)[0],X=(f?f.x:P.x)+offset;z.x+=clamp(X-z.x,-70,70)*Math.min(1,dt*3);z.y=lerp(z.y,(f?f.y+Math.min(0,f.d.body[1]):P.y-17)-38,.06);z.ox=z.x;if(z.t>next&&z.t<4){next=z.t+.16;const hx_=z.x+rnd(-15,15),dz=z.dz,floor=f?under(f.x,f.y):under(P.x,P.y);W.zones.push({t:0,life:1.2,x:hx_,y:z.y+8,ox:hx_,dz,v:60,step(q,dt){q.v+=520*dt;q.y+=q.v*dt;const f=caught([q.x-3,q.y-5,q.x+3,q.y+5])[0];if(f){q.t=9;Relic.hurt(f,4,{kb:0});if(Math.random()<.12)chill(f,1);spark(q.x,q.y,5,['#ffffff','#8cd0f4'],70,.25)}else if(q.y>=floor-3){q.t=9;spark(q.x,q.y,4,['#dff6ff','#8cd0f4'],50,.2)}},draw(q){cell('fx_hail',1,0,q.x,q.y)}})}},draw(z){cell('fx_cloud',4,z.t*5%4,z.x,z.y+Math.sin(z.t*3),{alpha:Math.min(1,z.t*4,(4.4-z.t)*3)})}})},
  /** both sides of where he came down */
  slam(p){if(!ST.has('icespike'))return;[1,2].forEach(i=>[-1,1].forEach(s=>W.zones.push({t:-.06*i,life:.02,step(z){if(z.t<0||z.d)return;z.d=1;const x=p.x+s*(12+i*22);if(x<8||x>W.w-8)return;const y=under(x,p.y-6);if(Math.abs(y-p.y)>30)return;Sound.fx('crack');Relic.spikes(x,y,p.dz);for(const f of caught([x-13,y-28,x+13,y+3])){Relic.hurt(f,12*ST.count('icespike'),{kb:60,dir:s,brk:4});chill(f,.6)}}})))},
  broke(e){if(!ST.has('chisel'))return;const[x,y]=heart(e);Sound.fx('boom');this.show('fx_pop',8,x,y,55,{front:true,ay:34,dz:e.dz});spark(x,y,24,Fire.COL,160,.45,120,2);for(const f of this.near(x,y,46,e))this.hurt(f,18*ST.count('chisel'),{kb:160,dir:sign(f.x-x),brk:10})},
  /** the angel stands behind him once in a journey */
  saved(){if((Game.run.angel||0)>=ST.count('angel'))return false;Game.run.angel=Number(Game.run.angel||0)+1;P.hp=Math.round(ST.maxHp*.3);endAct(true);Object.assign(P,{inv:2.4,push:null,stun:0});Game.stop=.18;shake(4);Sound.fx('shine');Sound.fx('rise');W.zones.push({t:0,life:1.3,back:true,ox:P.x,dz:P.dz,step(z){z.ox=P.x},draw(z){const q=z.t<.24?z.t/.08:z.t<.95?3:4+(z.t-.95)/.09;cell('fx_wings',8,Math.min(7,q),P.x,P.y-13,{ay:32})}},{t:0,life:.5,glow:'w',x:P.x,y:P.y-12});spark(P.x,P.y-10,30,['#ffffff','#fff2b8','#f0c860'],140,.7,0,2);UI.toast('天使像替你挡下了这一次');return true},
  // ---- who goes with him. Each is a zone that stays as long as the trinket is worn
  PETS:{
    lantern:{x:-16,y:-27,step(z,dt){z.w=(z.w??1)-dt;if(z.f){const f=z.f,[a,b]=heart(f),q=Math.hypot(a-z.x,b-z.y)||1;z.x+=(a-z.x)/q*230*dt;z.y+=(b-z.y)/q*230*dt;if(q<9||f.hp<=0){if(f.hp>0){Relic.hurt(f,8,{kb:30});spark(z.x,z.y,12,['#f8ffb0','#c0f060','#6cb04c'],90,.35)}z.f=null;z.w=2.4}return true}if(z.w<=0){z.f=Relic.near(P.x,P.y-9,120)[0];if(!z.f)z.w=.3}},draw(z){cell('fx_firefly',6,z.t*16%6,z.x,z.y,{flip:P.dir<0})},glow:'g'},
    egg:{
      step(z,dt){
        // Keep pairs on opposite sides; turning around shouldn't cross their paths.
        const pair=ST.count('egg')>1,row=z.slot>>1;
        const cx=clamp(P.x,cam.x+42,cam.x+278);
        const dx=pair?(z.slot%2?22:-22):-23*P.dir;
        z.x=lerp(z.x,cx+dx,Math.min(1,dt*5));
        z.y=lerp(z.y,Math.max(cam.y+15,P.y-43-row*27+Math.sin(z.t*3+z.slot)*3),Math.min(1,dt*6));
        z.w=(z.w??1.2)-dt;z.o=(z.o||0)-dt;
        const f=Relic.near(P.x,P.y-9,150)[0];
        if(z.o<=0)z.d=f?sign(f.x-z.x)||z.d:P.dir;
        z.prepare=f&&z.w<.23;
        if(z.w>0)return true;
        if(!f){z.w=.3;return true}
        z.w=2.2;z.o=.22;
        const [a,b]=heart(f),x=z.x+z.d*9,y=z.y;
        Sound.fx('whoosh');Relic.fire(x,y,z.d,(b-y)/Math.max(.12,Math.abs(a-x)/240),11);return true
      },
      draw(z){
        const t=z.t+z.slot*.19,pose=z.o>0?3:z.prepare?2:t%3.2>3.09?1:0;
        const recoil=z.o>0?Math.round(3*z.o/.22):0;
        cell('fx_drake',32,pose*8+Math.floor(t*14)%8,z.x-z.d*recoil,z.y,{flip:z.d<0})
      }},
  },
  step(dt){for(const k in this.PETS)for(let slot=0;slot<ST.count(k)&&!P.dead;slot++)if(!W.zones.some(z=>z.pet===k&&z.slot===slot)){const D=this.PETS[k];W.zones.push({pet:k,slot,t:0,w:slot?1+slot*.35:undefined,life:1e9,glow:D.glow,x:P.x,y:P.y-20,ox:P.x,dz:P.dz,d:1,step(z,dt){if(slot>=ST.count(k)||P.dead){z.life=0;spark(z.x,z.y,8,'#ffffff',60,.3);return}const own=D.step(z,dt);if(!own){z.x=lerp(z.x,P.x+(D.x-slot*12)*P.dir,Math.min(1,dt*5));z.y=lerp(z.y,P.y+D.y-(slot%2)*9+Math.sin(z.t*3+slot)*3,Math.min(1,dt*6))}z.ox=z.x;z.dz=P.dz},draw(z){if(!(P.veil>0))D.draw(z)}})}
    // a fire that will not go out. A boss only burns twice as long
    if(ST.has('furnace'))for(const f of W.foes)if(f.hp>0&&f.burn>0&&f.burn<.5){if(!f.d.boss)f.burn+=2.5;else if(!f.again){f.again=true;f.burn+=2.5}else if(f.burn<.02)f.again=false}},
  // ---- quality
  q:it=>DATA.spirits.qualities[it.q],
  /** n of them for one place: first the quality is drawn, then one of that quality not yet offered in this group. With fewer than three to choose from, a quality turns up less often. From a boss at least one is better than ordinary */
  draw(n,boss){const O=DATA.stages.gear[boss?'boss':'door'],odds=O[Math.min(Game.run.stage,O.length-1)],left=RELICS(),out=[],of=q=>left.filter(i=>i.q===q&&!out.includes(i));
    while(out.length<n){const w=odds.map((o,q)=>o*Math.min(1,of(q).length/3)),all=w.reduce((a,b)=>a+b,0);if(!all)break;let r=Math.random()*all,q=w.findIndex(v=>(r-=v)<0);if(boss&&out.length===n-1&&!out.some(i=>i.q)&&!q&&of(1).length)q=1;out.push(pick(of(Math.max(0,q))))}return out.sort(()=>Math.random()-.5)},
  /** one trinket on its plinth at x. at: when it shows itself, in seconds from now; without it, it has always stood there */
  stand(it,x,y,i,at){const t0=W.t;return{seen(){return at===undefined||W.t-t0>at},draw(){const t=W.t-t0-(at??-9),q=it.q,bob=Math.sin(W.t*2.4+i)*1.5,on=t>0;
      if(on&&!this.told){this.told=true;if(at!==undefined){if(q===1)Sound.fx('shine');if(q===2){Sound.fx('rise');Sound.fx('shine');Feel.light(x,y-20,'c',.4);spark(x,y-16,14,['#f4e0ff','#c89cf4','#8c5cd0'],70,.6,-50)}if(q===3){Sound.fx('boom');Sound.fx('shine');shake(3);W.zones.push({t:0,life:.6,glow:'w',x,y:y-20});spark(x,y-10,30,['#ffffff','#fff2b8','#f0c860'],130,.7,60,2)}}}
      if(q===3&&at!==undefined&&t>-.25&&t<.55){g.globalAlpha=.45*Math.min(1,(t+.25)*6,(.55-t)*4);g.fillStyle='#0b0912';g.fillRect(cam.x-2,cam.y-2,VW+4,VH+4);g.globalAlpha=1}
      if(q===2&&on){const u=Math.min(1,t/.25),h=Math.round(40*u);if(h>0)g.globalAlpha=.8,g.drawImage(IMG.fx_aura,(W.t*9+i*3|0)%8*44,40-h,44,h,x-22,y-h-2,44,h);g.globalAlpha=1}
      if(q===3&&on&&t>.3)cell('fx_halo',12,W.t*7%12,x,y-22,{alpha:.85});
      stamp(q?'rw_plinth'+q:'rw_plinth',x-12,y-12);if(on)stamp('ic_'+it.id,x-8,y-30+bob);
      if(q===1){const k=at!==undefined&&t<.42?t/.07:((W.t+i*.8)%2.6)/.07;if(on&&k<6)cell('fx_glint',6,k,x+(t<.42?0:5),y-23+(t<.42?0:bob-3))}
      if(q===3&&at!==undefined&&t>-.11&&t<.5)cell('fx_goldfall',10,Math.min(9,(t+.11)/.061),x,y,{ay:167})}}},
  /** in what order they show themselves: the best comes last */
  order(L){const o=L.map((it,i)=>i).sort((a,b)=>L[a].q-L[b].q);return L.map((it,i)=>.25+o.indexOf(i)*.28+(it.q===3?.2:0))}};
{const c=crack,u=Feel.unshield;crack=e=>{c(e);Relic.broke(e)};Feel.unshield=function(e,d){u.call(this,e,d);Relic.broke(e)}}
