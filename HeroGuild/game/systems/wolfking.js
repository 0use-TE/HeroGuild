// The wolf who leads them, on his ledge under the full moon. First seen from the side; at half his life he sings in front of the moon, comes down in another coat, and the ledge opens into a floor (systems/view.js).
// He is quick, but every blow is shown before it falls and stays where it was shown: he never turns in the middle of one, so whoever walks round behind him is safe. After the heavy ones he stands there and pays for it.
// His pictures (art/wolfking.py) are clips of 20 a second, and each begins in the pose the one before it ended in. go() keeps to that: rest > crouch > leap > land > rest.
Object.assign(SHOT,{pack:[-17,-19,17,1],sickle:[-8,-26,11,1]});
const Wolf={FPS:20,PACE:54.5,LANES:[9,25,41,57],
  K:e=>e.raged?'wking2_':'wking_',G:()=>W.ground[0][2],
  go(e,n,o={}){const S=e.st;return e.st={n,t:0,last:S&&S.last,old:S&&S.old,left:S&&S.left,since:S&&S.since||0,...o}},
  /** show a clip at time t; true once it is over */
  clip(e,k,t,rate=1){const n=frames(this.K(e)+k),i=t*this.FPS*rate|0;e.pose=[this.K(e)+k,Math.min(i,n-1)];return i>=n},
  loop(e,k,t,fps=10){e.pose=[this.K(e)+k,(t*fps|0)%frames(this.K(e)+k)]},
  /** a blow in front of him: from a to b steps ahead, h high; on the open floor it keeps to his lane */
  hit(e,a,b,h,dmg,rz=13){const B=[a,-h,b,4];if(!View.active)return strike(e,B,dmg);Studio.mark(boxOf(e,B),'#ff6060');if(Math.abs(P.dz-e.dz)<rz&&overlap(boxOf(e,B),P.box()))hurtHero(dmg,sign(P.x-e.x)||e.dir,null)},
  // ---- what the ground says beforehand
  /** from a to b: a line seen from the side, a strip on the open floor */
  show(e,a,b,life,rz=13,dz=e.dz){const S=e.st,x0=Math.min(a,b),w0=Math.abs(b-a),d=b>a,y=e.on?e.y:this.G();W.zones.push({t:0,life,back:true,floor:View.active,dz,ox:e.x,draw:z=>{if(e.hp<=0||e.broken>0||e.st!==S&&S.n!=='crouch')return;const u=z.t/z.life,w=Math.round(w0*Math.min(1,u*2.2)),x=Math.round(d?x0:x0+w0-w),c=u>.76&&(W.t*18|0)%2?'#ffffff':'#ff5040';
      if(!View.active){g.fillStyle='#14101c';g.fillRect(x-1,y-2,w+2,4);g.fillStyle=c;g.fillRect(x,y-1,w,2);for(let i=6;i<w-4;i+=14){const X=d?x+i:x+w-i,k=d?1:-1;g.fillRect(X,y-4,2,2);g.fillRect(X+k*2,y-3,2,2)}return}
      const G=this.G()+1;g.globalAlpha=.16+.2*u;g.fillStyle='#ff5040';g.fillRect(x,G-rz,w,rz*2);g.globalAlpha=1;g.fillStyle=c;g.fillRect(x,G-rz,w,1);g.fillRect(x,G+rz,w,1);g.fillRect(d?x+w-1:x,G-rz,1,rz*2+1)}})},
  /** the way he will run on the open floor, slanting from where he stands */
  path(e,Q,life){const S=e.st;King.mark({x:Q.x0,dz:Q.z0,life,draw:z=>{if(e.hp<=0||e.broken>0||e.st!==S)return;const u=z.t/z.life,k=Math.min(1,u*2),G=this.G()+1,n=Math.max(1,Math.round(Math.abs(Q.x1-Q.x0)*k/4)),c=u>.76&&(W.t*18|0)%2?'#ffffff':'#ff5040';for(let i=0;i<n;i++){const q=i*4/Math.abs(Q.x1-Q.x0),x=lerp(Q.x0,Q.x1,q),dz=lerp(Q.z0,Q.z1,q),X=Math.round(x+View.dx(x,dz)-View.dx(Q.x0,Q.z0)),Y=Math.round(G+dz-Q.z0);g.globalAlpha=.16+.2*u;g.fillStyle='#ff5040';g.fillRect(X,Y-9,4,18);g.globalAlpha=1;g.fillStyle=c;g.fillRect(X,Y-10,4,1);g.fillRect(X,Y+9,4,1);if(i%6===3){g.fillRect(X,Y-3,2,2);g.fillRect(X+sign(Q.x1-Q.x0)*2,Y-1,2,2);g.fillRect(X,Y+1,2,2)}}g.globalAlpha=1}})},
  /** the way he looks while he is still where he was a moment ago */
  ghost(e,a=.5){const[k,f]=e.pose,x=e.x,y=e.y,flip=e.dir<0,c=e.raged?'#a8dcff':'#3c68b8';W.zones.push(Goo.deep(e.dz,{t:0,life:.22,ox:x,back:true,draw(z){sprite(k,f,x,y-lift(k),{flip,flash:true,color:c,alpha:a*(1-z.t/.22)})}}))},
  glint(x,y,dz,late,flip){W.zones.push(Goo.deep(dz,{t:-late,life:.2,ox:x,draw(z){if(z.t>=0)Goo.cell('fx_glint',72,Math.min(4,z.t/.04|0),x,y,36,12,flip)}}))},
  dust(e,x,big){puff(x,e.y,big?7:4,-1);puff(x,e.y,big?7:4,1);if(big)spark(x,e.y-3,12,['#e4f6ff','#7cb4ec','#8890b0'],150,.45,320,2)},
  // ---- the pack
  /** his kin, in moonlight: two eyes at the edge, then one runs the whole way across. Over it, or out of its lane */
  runner(e,side,late,dz){const y=this.G(),x=side<0?0:W.w,on=()=>e.hp>0;W.zones.push({t:-late,life:.62,dz,ox:x,step(z){if(z.t>.6&&!z.d){z.d=1;if(on()){Sound.fx('whoosh');shoot({x:x-side*2,y:y-1,vx:-side*205,kind:'pack',team:'foe',dmg:e.d.skillDmg.pack,life:4,...(dz===undefined?{}:{dz})})}}},
      draw(z){if(z.t<0||!on())return;const X=Math.round(side<0?Math.max(cam.x+5,x+8):Math.min(cam.x+VW-10,x-13)),o=(z.t*9|0)%5===0?1:3;g.fillStyle='#16265c';g.fillRect(X-2,y-20,9,5);g.fillStyle=(z.t*14|0)%2?'#ffd0a0':'#ff3030';g.fillRect(X-1,y-19+(o<2?1:0),2,o<2?1:2);g.fillRect(X+4,y-19+(o<2?1:0),2,o<2?1:2)}})},
  /** four lanes on the open floor, and only one of them stays empty */
  lanes(e,side,late,free){this.LANES.forEach((dz,i)=>{if(i===free)return;const y=this.G()+1;W.zones.push({t:-late,life:.62,back:true,floor:true,dz,ox:W.w/2,draw(z){if(z.t<0||e.hp<=0)return;const u=z.t/z.life,n=Math.round(W.w*Math.min(1,u*2.4)),x=side<0?0:W.w-n;g.globalAlpha=.14+.16*u;g.fillStyle='#ff5040';g.fillRect(x,y-6,n,13);g.globalAlpha=1;g.fillStyle=u>.76&&(W.t*18|0)%2?'#ffffff':'#ff5040';g.fillRect(x,y-7,n,1);g.fillRect(x,y+7,n,1)}});this.runner(e,side,late,dz)})},
  sickle(e,dz){shoot({x:e.x+e.dir*34,y:this.G()-1,vx:e.dir*(View.active?170:185),kind:'sickle',team:'foe',dmg:e.d.skillDmg.sickle,life:2.6,...(View.active?{dz}:{})})},
  // ---- between two blows
  /** he looks round without jumping round: two pictures away, two pictures back */
  face(e,S,dt){const d=sign(P.x-e.x)||e.dir;if(S.turn===undefined&&d!==e.dir&&Math.abs(P.x-e.x)>6){S.turn=0;S.foot=undefined}if(S.turn===undefined)return true;S.turn+=dt;const i=S.turn/.045|0;if(i>1&&!S.flipped){S.flipped=true;e.dir=-e.dir}if(i>3){S.turn=undefined;S.flipped=false;S.idle=0;return d===e.dir}e.pose=[this.K(e)+'turn',[0,1,1,0][i]];return false},
  rest(e,S,dt){const V=View.active,gap=Math.abs(P.x-e.x),dz=V?P.dz-e.dz:0;if(!this.face(e,S,dt))return;S.idle=(S.idle||0)+dt;
    const wait=S.wait||1,far=gap>86||V&&Math.abs(dz)>9,want=far&&!S.again&&S.t>.3&&S.t<wait+1.4;if(want&&S.foot===undefined)S.foot=this.PACE*.25;
    // once he walks he only stops with his feet where they are when he stands
    if(S.foot!==undefined){const v=e.d.speed*(e.raged?1.12:1),i=S.foot/this.PACE*12|0;S.foot+=v*dt;const j=S.foot/this.PACE*12|0;if(gap>40)e.x=clamp(e.x+e.dir*v*dt,34,W.w-34);if(V)e.dz=clamp(e.dz+clamp(dz,-34*dt,34*dt),View.min,View.max);this.loop(e,'walk',S.foot/this.PACE*12,1);S.idle=0;if(want||i===j||j%12!==3)return;S.foot=undefined;return}
    this.loop(e,'idle',S.idle);if(S.t<wait||S.idle<.05)return;if(S.again){e.warn=.3;return void this.go(e,S.again)}
    if(!e.raged&&e.hp<=e.max*.5&&!this.only())return void this.go(e,'moonrise');
    const o=(gap<92?['cut','cut','leap','moon','rush']:['leap','rush','rush','moon']).concat(S.since>=2?['pack','pack']:[]).filter(k=>k!==S.last&&!(k==='pack'&&S.old==='pack')),k=this.only()||pick(o),L=e.hp<e.max*(e.raged?.25:.75);
    this.go(e,{cut:'cut1',leap:'crouch',rush:'draw',moon:'moon',pack:'howl'}[k],{last:k,old:S.last,since:k==='pack'?0:S.since+1,left:k==='rush'?e.raged?3:L?2:1:k==='leap'?e.raged?2:1:k==='moon'?L?2:1:0});e.warn=.4},
  only:()=>Studio.choose(['cut','leap','rush','moon','pack']),
  // ---- everything he does
  step(e,dt){if(!e.st||!e.st.n||e.st.last===undefined&&e.st.n!=='rest')e.st={n:'rest',t:0,wait:.7,last:'',since:1,idle:e.born<1.3?Math.max(0,e.born-.5):0};const S=e.st,V=View.active,K=this.K(e),G=this.G();S.t+=dt;e.vx=0;const t=S.t,f=t*this.FPS|0,once=k=>S[k]?false:S[k]=true;if(V)e.dz=e.dz??30;
    if(e.raged&&Math.random()<.22)parts.push({x:e.x+rnd(-18,18),y:e.y-rnd(8,52),vx:-e.dir*rnd(4,16),vy:rnd(-30,-10),t:rnd(.4,.9),life:.9,c:pick(['#e4f6ff','#7cb4ec','#a8dcff']),grav:0,size:1,dz:V?e.dz+1:undefined});
    if(S.n==='rest')return this.rest(e,S,dt);
    // ---- three strokes: down, up, and the heavy one, which sticks in the rock
    if(S.n==='cut1'){if(once('a'))this.show(e,e.x-e.dir*6,e.x+e.dir*80,.55);const over=this.clip(e,'cut1',t,.92),i=e.pose[1];if(i>=10&&once('b')){Sound.fx('slash');Sound.fx('swing');e.kick={vx:e.dir*110,t:.1}}if((i===11||i===12)&&!S.h){this.hit(e,-6,70,58,e.d.dmg);if(i===12)S.h=1}
      if(over)this.go(e,(P.x-e.x)*e.dir<-8?'back1':'cut2');return}
    if(S.n==='back1'){if(this.clip(e,'back1',t))this.go(e,'rest',{wait:.7});return}
    if(S.n==='cut2'){if(once('a'))this.show(e,e.x,e.x+e.dir*74,.25);const over=this.clip(e,'cut2',t),i=e.pose[1];if(i>=5&&once('b')){Sound.fx('slash');Sound.fx('swing');e.kick={vx:e.dir*90,t:.1}}if(i===5||i===6)this.hit(e,-2,62,78,e.d.dmg);if(over)this.go(e,'chop');return}
    if(S.n==='chop'){if(once('a')){this.show(e,e.x-e.dir*4,e.x+e.dir*94,.62);e.warn=.45}const over=this.clip(e,'chop',t,.94),i=e.pose[1];if(i>=11&&once('b')){Sound.fx('swing');e.kick={vx:e.dir*150,t:.1}}if((i===12||i===13)&&!S.h){this.hit(e,-4,74,72,e.d.skillDmg.chop);if(i===13)S.h=1}
      if(i>=13&&once('c')){shake(6);Sound.fx('door');Sound.fx('parry');Game.stop=Math.max(Game.stop,.05);this.dust(e,e.x+e.dir*62,true)}if(over)this.go(e,'stuck');return}
    if(S.n==='stuck'){this.loop(e,'stuck',t,9);if(t>1.35)this.go(e,'pull');return}
    if(S.n==='pull'){if(t>.12&&once('a')){spark(e.x+e.dir*62,e.y-3,8,['#ffffff','#c9d5d9'],110,.3,240);Sound.fx('parry')}if(this.clip(e,'pull',t))this.go(e,'rest',{wait:.85});return}
    // ---- he gathers himself, and comes down where the hero stood when he began. The blade lands with him
    if(S.n==='crouch'){const W0=.78;if(once('a')){const d=e.dir,far=clamp(Math.abs(P.x-e.x)-34,24,210);S.x1=clamp(e.x+d*far,34,W.w-34);S.z0=e.dz;S.z1=V?clamp(P.dz,View.min,View.max):undefined;Sound.fx('windup');if(V)King.mark({x:S.x1+d*34,dz:S.z1,life:W0+.5,draw:z=>{if(e.hp>0&&!(e.broken>0))King.warn(z,S.x1+d*34,46,15)}});else this.show(e,S.x1-d*8,S.x1+d*76,W0+.5)}
      this.clip(e,'crouch',t);if(t>W0){Sound.fx('leap');this.dust(e,e.x,false);this.go(e,'leap',{x0:e.x,x1:S.x1,z0:S.z0,z1:S.z1})}return}
    if(S.n==='leap'){const D=.5,u=Math.min(1,t/D);this.clip(e,'leap',t);e.x=lerp(S.x0,S.x1,u);if(V)e.dz=lerp(S.z0,S.z1,u);e.y=G-Math.sin(u*Math.PI)*62;e.vy=0;if(u===1){e.y=G;this.go(e,'land')}return}
    if(S.n==='land'){if(once('a')){shake(6);Sound.fx('slash');Sound.fx('door');Game.stop=Math.max(Game.stop,.05);this.dust(e,e.x+e.dir*58,true);this.dust(e,e.x-e.dir*16,false);if(V){Studio.mark(boxOf(e,[-12,-60,80,4]),'#ff6060');if(King.under(e.x+e.dir*34,e.dz,48,17)&&P.y>G-34)hurtHero(e.d.skillDmg.leap,sign(P.x-e.x),null)}else this.hit(e,-8,73,62,e.d.skillDmg.leap)}
      if(this.clip(e,'land',t,.85))--S.left>0?this.go(e,'rest',{wait:.05,again:'crouch'}):this.go(e,'rest',{wait:1.15});return}
    // ---- straight through. The line shows where he comes out, a little behind the hero
    if(S.n==='draw'){const W0=.82;if(once('a')){const d=e.dir;S.x0=e.x;S.z0=e.dz;S.x1=clamp(P.x+d*rnd(36,46),30,W.w-30);if(Math.abs(S.x1-e.x)<60)S.x1=clamp(e.x+d*60,30,W.w-30);S.z1=V?clamp(e.dz+clamp((P.dz-e.dz)*1.3,-40,40),View.min,View.max):undefined;Sound.fx('charge');V?this.path(e,S,W0):this.show(e,e.x,S.x1+d*8,W0)}
      this.clip(e,'draw',t);if(f>8&&Math.random()<.3)spark(e.x-e.dir*(20+rnd(0,26)),e.y-20,1,['#ffffff','#a8dcff'],30,.25);if(t>W0){Sound.fx('dash');Sound.fx('slash');this.dust(e,e.x-e.dir*10,false);this.go(e,'rush',{x0:S.x0,x1:S.x1,z0:S.z0,z1:S.z1})}return}
    if(S.n==='rush'){const D=.16,u=Math.min(1,t/D),was=e.x;e.pose=[K+'rush',Math.min(2,u*3|0)];this.ghost(e);e.x=lerp(S.x0,S.x1,u);if(V)e.dz=lerp(S.z0,S.z1,u);const B=[Math.min(was,e.x)-18,e.y-40,Math.max(was,e.x)+18,e.y+3];Studio.mark(B,'#ff6060');const line=lerp(S.z0,S.z1,clamp((P.x-S.x0)/(S.x1-S.x0),0,1));if(!S.h&&(!V||Math.abs(P.dz-line)<10)&&overlap(B,P.box())&&hurtHero(e.d.skillDmg.rush,e.dir,null))S.h=1;
      if(u===1){const n=Math.max(1,Math.round(Math.abs(S.x1-S.x0)/52));for(let i=0;i<n;i++){const q=(i+.5)/n;this.glint(lerp(S.x0,S.x1,q),e.y-20,V?lerp(S.z0,S.z1,q):undefined,i*.02,e.dir<0)}this.go(e,'past')}return}
    if(S.n==='past'){const last=S.left<=1&&S.last==='rush'&&(e.raged||e.hp<e.max*.75);if(t<.3)e.x=clamp(e.x+e.dir*70*(1-t/.3)*dt,30,W.w-30);if(t<.25&&Math.random()<.5)puff(e.x+e.dir*18,e.y,1,e.dir);const over=this.clip(e,'past',t);
      if(last&&e.pose[1]>=7){this.go(e,'tire');return}if(over)--S.left>0?this.go(e,'rest',{wait:.05,again:'draw'}):this.go(e,'rest',{wait:1.15});return}
    if(S.n==='tire'){if(this.clip(e,'tire',t))this.go(e,'pant');return}
    if(S.n==='pant'){this.loop(e,'pant',t,9);if((W.t*60|0)%22===0)puff(e.x+e.dir*30,e.y-26,1,e.dir);if(t>1.75)this.go(e,'rise');return}
    if(S.n==='rise'){if(this.clip(e,'rise',t))this.go(e,'rest',{wait:.5});return}
    // ---- the moon on his blade, thrown off along the ground: a jump clears it. On the open floor two of them run, in his own lane and in one beside it; the other side stays empty
    if(S.n==='moon'){const H=.24,q=t<.52?t:t<.52+H?.52:t-H;if(once('a')){Sound.fx('charge');if(V){S.by=e.dz+20*pick([-1,1].filter(s=>s>0?e.dz-View.min>=16:View.max-e.dz>=16));const far=e.dir>0?W.w:0;this.show(e,e.x,far,.8,9);this.show(e,e.x+e.dir*30,far,.8,9,S.by)}else this.show(e,e.x,e.x+e.dir*54,.8)}if(t>.25&&t<.52+H){const x=e.x-e.dir*rnd(14,46),y=e.y-rnd(4,24);if(Math.random()<.6)parts.push({x:x+rnd(-14,14),y:y-rnd(10,24),vx:0,vy:rnd(30,60),t:.3,life:.3,c:pick(['#ffffff','#a8dcff']),grav:0,size:pick([1,2]),dz:V?e.dz+1:undefined})}
      const over=this.clip(e,'moon',q),i=e.pose[1];if(i>=11&&once('b')){Sound.fx('swing');Sound.fx('slash');shake(3);this.hit(e,0,50,74,e.d.skillDmg.blade);W.zones.push({t:0,life:.2,glow:'c',x:e.x+e.dir*34,y:e.y-20});this.sickle(e,e.dz);if(V)this.sickle(e,S.by)}
      if(over)--S.left>0?this.go(e,'rest',{wait:.05,again:'moon'}):this.go(e,'rest',{wait:1.1});return}
    // ---- he sings, and they come
    if(S.n==='howl'){if(t>.2&&once('a')){Sound.fx('roar');hush(e.raged?3:3.2,.38)}if(this.clip(e,'howl',t))this.go(e,'sing');return}
    if(S.n==='sing'){this.loop(e,'sing',t,12);if(once('a'))this.rings(e);const side=e.x>W.w/2?1:-1;
      if(once('b')){if(V){const a=Math.random()*4|0,b=(a+1+Math.random()*3|0)%4;S.free=[a,b];this.lanes(e,side,.05,a);this.lanes(e,e.hp<e.max*.25?-side:side,1.25,b)}else{const n=e.hp<e.max*.75?4:3;for(let i=0;i<n;i++)this.runner(e,side,.05+i*.78)}}
      if(t>(V?1.5:1.7))this.go(e,'calm');return}
    if(S.n==='calm'){if(this.clip(e,'calm',t))this.go(e,'rest',{wait:V?1.5:1.35});return}
    if(S.n==='moonrise')return this.moonrise(e,S,dt)},
  rings(e){const x=e.x+e.dir*12,y=e.y-66;for(let j=0;j<3;j++)W.zones.push(Goo.deep(e.dz,{t:-j*.17,life:.6,ox:x,draw(z){if(z.t<0)return;const u=z.t/.6;g.globalAlpha=1-u;dotRing(x,y,6+u*64,'#e4f6ff',44,.8);g.globalAlpha=1}}))},
  // ---- half beaten, he leaps off the ledge, and there he is before the moon
  moonrise(e,S,dt){const t=S.t,G=this.G();P.inv=Math.max(P.inv,.2);W.shots=W.shots.filter(s=>s.team==='hero');
    if(t<.5){this.clip(e,'crouch',t);if(!S.a){S.a=1;e.warn=.4;Sound.fx('revive');Sound.play(null,.6)}return}
    if(t<.95){if(S.a===1){S.a=2;Sound.fx('leap');shake(3);this.dust(e,e.x,true)}this.clip(e,'leap',Math.min(.3,t-.5));e.y=G-(t-.5)*560;e.vy=0;return}
    if(t<4.05){e.gone=true;e.y=-240;e.vy=0;e.x=lerp(e.x,W.w/2,.1);e.dir=P.x<W.w/2?-1:1;if(S.a===2){S.a=3;this.scene(e,S)}if(t>1.75&&S.a===3){S.a=4;Sound.fx('roar')}if(t>3.5&&S.a===4){S.a=5;e.raged=true;Sound.fx('leap')}return}
    if(t<4.2){e.gone=false;e.pose=[this.K(e)+'leap',9];e.y=lerp(-70,G,clamp((t-4.05)/.14,0,1));e.vy=0;return}
    // the hit: everything stops, then the ledge opens
    e.y=G;e.vy=0;e.dz=24;P.dz=42;P.dash=null;P.stun=0;P.act=null;P.push={vx:sign(P.x-e.x)*150,t:.26};P.vy=-225;P.on=null;P.inv=1.8;View.open();this.go(e,'land',{last:'leap',left:0,a:true});Game.stop=.2;shake(13);for(const s of['big','boom','door'])Sound.fx(s);Sound.play('boss',.05);W.zones.push({t:0,life:.4,glow:'c',x:e.x,y:G-24,dz:24,ox:e.x});
    for(let i=0;i<64;i++)parts.push({x:e.x+rnd(-56,56),y:G-rnd(0,6),vx:rnd(-170,170),vy:rnd(-320,-90),t:rnd(.6,1.3),life:1.3,c:pick(['#4c5478','#6c7498','#8c94b8','#a8dcff','#2c3454']),grav:620,size:pick([2,2,3,4]),dz:rnd(10,56),floor:G});
    King.mark({x:e.x,dz:24,life:1.1,draw:z=>{const a=clamp(1-z.t/1.1,0,1);for(let r=0;r<3;r++)View.hoop(e.x,G+1,(40+z.t*230)*(1-r*.09),(16+z.t*70)*(1-r*.09),['#ffffff','#a8dcff','#4c84d4'][r],3,a)}});
    UI.toast(Touch.on?'地面被砸开了！摇杆上下也能走，圈和线都可以绕开':`地面被砸开了！${Bind.of('up')} / ${Bind.of('down')} 前后走，${Bind.of('jump')}跳，冲刺也能前后闪`)},
  /** only shapes: the moon, the rock, the wolf who sings, and the eyes that open below. His own eyes stay red */
  scene(e,S){W.zones.push({t:0,life:3.1,full:true,step:z=>{if(e.st!==S)z.t=9},draw:z=>{const t=z.t,a=clamp(Math.min(t/.3,(3.05-t)/.22),0,1),X=Math.round(cam.x),Y=Math.round(cam.y),up=1-(1-clamp(t/1.1,0,1))**3,mx=X+160,my=Math.round(Y+176-up*96);
      g.globalAlpha=a;g.fillStyle='#0a1024';g.fillRect(X-2,Y-2,VW+4,VH+4);g.drawImage(IMG.fx_fullmoon,mx-66,my-66);
      for(let i=0;i<4;i++){g.fillStyle=['#101a3c','#141f48'][i%2];const x=X+((i*97+t*(6+i*3))%400)-60;g.fillRect(Math.round(x),my-30+i*22,70-i*6,3);g.fillRect(Math.round(x)+10,my-32+i*22,36,2)}
      const gy=Y+150,ink='#060a18';g.fillStyle=ink;for(let i=0;i<30;i++)g.fillRect(mx-58-i*3,gy+i,116+i*6,1);g.fillRect(X-2,gy+24,VW+4,8);for(let i=0;i<22;i++){const x=X+i*15-4,h=8+(i*7%5)*4;for(let j=0;j<h;j++)g.fillRect(x+7-(j>>1),gy+30-h+j,(j>>1)*2+1,1)}
      // he drops onto the rock, sings, and is off again
      const v=t-.35,D=.3;if(v>0&&t<2.72){const[k,f]=v<D?['leap',9]:v<D+.4?['land',Math.min(12,((v-D)/.4*13)|0)]:v<D+.85?['howl',Math.min(8,((v-D-.4)*20)|0)]:['sing',((v*12)|0)%6],y=gy-(v<D?(1-v/D)*120:0);sprite('wking_'+k,f,mx-6,y,{flash:true,color:ink,alpha:a});if(v>D+.85){g.fillStyle='#ff3030';g.fillRect(mx+8,gy-62,2,1)}}
      else if(t>=2.72){const q=t-2.72;sprite('wking_leap',Math.min(6,q*20|0),mx-6+q*60,gy-q*560,{flash:true,color:ink,alpha:a})}
      if(t>1.5)for(let i=0;i<7;i++){const w=t-1.5-i*.12;if(w<0)continue;const x=X+22+i*44+(i*13%9),y=gy+19-(i*5%7),h=w<.08||(w*1.7+i*.37)%1.6<.08?1:2;g.fillStyle='#ff3030';g.fillRect(x,y,2,h);g.fillRect(x+5,y,2,h)}
      if(t>1.35)for(let j=0;j<3;j++){const u=((t-1.35)*.9+j/3)%1;g.globalAlpha=a*(1-u)*.8;dotRing(mx+10,gy-70,8+u*84,'#ffffff',48,.8)}g.globalAlpha=1}})},
  /** knocked off his feet: down, a while on his knee, and up again just in time */
  daze(e){const t=e.brokenMax-e.broken,K=this.K(e);e.gone=false;if(t<.4)this.clip(e,'hurt',t);else if(e.broken<.3)this.clip(e,'stand',.3-e.broken);else this.loop(e,'daze',t-.4,9)}};
BRAIN.wolfKing=(e,dt)=>Wolf.step(e,dt);
{const foes=stepFoes,shot=drawShot,off=View.off;
  // his blade waves are as wide as the strips he shows beforehand
  View.off=function(a,b,r){return off.call(this,a,b,a&&a.kind==='sickle'?9:r)};
  stepFoes=dt=>{foes(dt);const e=Game.boss;if(!e||e.d.brain!=='wolfKing'||e.hp<=0||Entry.on)return;if(e.broken>0)Wolf.daze(e);else if(P.dead&&e.st&&e.st.n!=='rest')Wolf.step(e,dt);else if(P.dead||e.born<=1.1||Studio.still)Wolf.loop(e,'idle',P.dead?W.t:Math.max(0,e.born-.5))};
  drawShot=s=>{if(s.kind==='pack')Goo.cell('fx_pack',72,(s.t*17|0)%8,s.x,s.y+1,38,36,s.vx<0);else if(s.kind==='sickle')Goo.cell('fx_moonwave',44,(s.t*16|0)%6,s.x,s.y+1,26,31,s.vx<0);else shot(s)}}
