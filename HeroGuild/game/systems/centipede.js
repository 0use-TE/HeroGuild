// 骨蜈蚣: seen from the side. The head runs along a route, every joint follows where the head has been. It only hurts while it attacks; any joint above the ground can be hit.
const Centipede={
  G:140,L:14,R:330,GAP:15,
  start(){Tomb.stage(400);W.ground=[[0,this.R,140],[this.R,400,-60]];Game.enter(60);Game.phase='boss';
    Object.assign(this,{n:12,wall:0,angry:false,trail:[],route:null,at:0,sink:0,tail:null,rocks:[],last:'',old:'',since:0,done:false,left:0,gear:false});
    const e=this.e=Game.boss=spawn('centi',250,140);e.cracks=STAGGER.most;e.gone=true;this.under(250);this.go('wait',{for:1.6});Sound.play('boss');UI.banner('骨蜈蚣','矿坑最深处，土在自己动',true)},
  go(n,o={}){this.st={n,t:0,...o}},
  /** out of sight below the floor (or above the ceiling) */
  under(x,up){this.sink=0;this.route=null;this.tail=null;this.trail=[];for(let i=0;i<140;i++)this.trail.push(up?[x,-40-i*2]:[x,200+i*2])},
  run(points){const R=[];for(let i=1;i<points.length;i++){const[a,b]=points[i-1],[c,d]=points[i],n=Math.max(1,Math.round(Math.hypot(c-a,d-b)/2));for(let j=i>1?1:0;j<=n;j++)R.push([lerp(a,c,j/n),lerp(b,d,j/n)])}this.route=R;this.at=0},
  /** the head goes on this many pixels; false once the route is walked */
  walk(px){if(!this.route)return false;this.rest=(this.rest||0)+px;while(this.rest>=2){this.rest-=2;if(this.at>=this.route.length){this.route=null;return false}this.trail.unshift(this.route[this.at++])}if(this.trail.length>400)this.trail.length=400;return true},
  get head(){const[x,y]=this.trail[0];return{x,y:y+this.sink}},
  /** every joint as it stands: the head first */
  joints(){if(this.tail)return this.tail;const T=this.trail,out=[],p=i=>T[Math.min(T.length-1,Math.max(0,Math.round(i)))];
    for(let i=0;i<=this.n;i++){const k=i?(20+(i-1)*this.GAP)/2:0,a=p(k-3),b=p(k+3),c=p(k);out.push({x:c[0],y:c[1]+this.sink,a:Math.atan2(a[1]-b[1],a[0]-b[0]),head:!i})}return out},
  seen:j=>j.y>4&&j.y<143&&j.x>-10&&j.x<340,
  strike(b,dmg,dir){Studio.mark(b,'#ff6060');return overlap(b,P.box())&&hurtHero(dmg,dir||1,this.e)},
  choose(){this.since++;let k;if(this.since>=3)k='rush';else k=pick(['burst','burst','tail','tail','rocks','rush'].filter(k=>k!==this.last&&(k!=='rocks'||k!==this.old)));if(k==='rush')this.since=0;this.old=this.last;this.last=k;
    if(k==='burst')this.go('burst',{x:this.head.x>0?clamp(this.head.x,30,310):160,left:this.angry?2:1});
    if(k==='rush'){const d=P.x<172?-1:1;this.go('rush',{d})}
    if(k==='tail'){let d=pick([-1,1]);const x=P.x-d*52;if(x<34||x+d*112<18||x+d*112>326||x>306)d=-d;this.go('tail',{d,x:clamp(P.x-d*52,24,316)})}
    if(k==='rocks')this.go('rocks',{x:P.x<172?rnd(230,290):rnd(50,110)})},
  step(dt){const e=this.e;if(this.done)return this.after(dt);if(P.dead||Studio.still||e.hp<=0&&this.st.n!=='die')return this.place();
    const S=this.st,v=(this.angry?1.18:1)*(e.freeze>0?.5:1);S.t+=dt*(S.n==='die'?1:v);const t=S.t,d=S.d;this.fall(dt);
    if(!this.angry&&e.hp>0&&e.hp<=e.max/2){this.angry=true;const J=this.joints();for(const j of J.slice(9))if(this.seen(j))spark(j.x,j.y,16,['#fff4dc','#d9d1c2','#8a7f86'],150,.7,300,2);this.n=8;shake(4);Sound.fx('crack');Sound.fx('roar');UI.toast('它断掉了一截，动得更快了')}
    if(S.n==='wait'){if(t>S.for)this.choose()}
    else if(S.n==='burst'){
      if(!S.up){if(t<S.left*0+1){S.x+=clamp(P.x-S.x,-150*dt*v,150*dt*v);S.x=clamp(S.x,24,316);if((S.dust=(S.dust||0)+dt)>.08){S.dust=0;puff(S.x+rnd(-14,14),140,1)}}
        else if(t>1.8){S.up=1;S.d=S.x<172?1:-1;const R=46,q=[[S.x,196]];for(let i=0;i<=20;i++){const u=i/20*Math.PI;q.push([S.x+S.d*R*(1-Math.cos(u)),142-98*Math.sin(u)])}q.push([S.x+S.d*R*2,196+this.n*this.GAP+40]);this.under(S.x);this.run(q);Sound.fx('crack');Sound.fx('leap');shake(4);spark(S.x,138,26,['#8a6a5a','#5a3c42','#c8a890'],170,.6,420,2)}
        else if(!S.lock){S.lock=1;Sound.fx('rumble')}}
      else{const h=this.head,rise=!S.top;if(rise&&this.at>78)S.top=1;const go=this.walk(dt*v*(rise?330:h.y<150?125:105));if(rise&&h.y>40&&h.y<170&&!S.hit)S.hit=this.strike([h.x-16,h.y-20,h.x+16,Math.min(142,h.y+34)],e.d.skillDmg.burst,sign(P.x-h.x));
        if(!go||S.top&&h.y>170&&!this.joints().some(this.seen)){if(S.left>1){this.under(h.x);this.go('burst',{x:clamp(h.x,24,316),left:1,t:0});this.st.t=.35}else this.dig(h.x)}}}
    else if(S.n==='rush'){const from=d>0?12:320,to=d>0?298:44;
      if(t<.9){if(!S.a){S.a=1;Sound.fx('rumble')}return this.place()}
      if(!S.go){S.go=1;this.under(from);this.run([[from,200],[from,172],[from+d*4,152],[from+d*14,133],[from+d*30,123],[to,123]]);Sound.fx('dash');Sound.fx('roar')}
      if(!S.end){const go=this.walk(dt*v*350),J=this.joints(),h=J[0];if(!S.hit&&h.y<150)for(const j of J.slice(0,2))if(!S.hit&&j.y<150&&this.strike([j.x-(j.head?d>0?12:28:8),116,j.x+(j.head?d>0?28:12:8),141],e.d.skillDmg.rush,d))S.hit=1;if(!go){S.end=S.t;shake(7);Sound.fx('door');Sound.fx('crack');spark(to+d*30,122,24,['#ffffff','#8a6a5a','#c8a890'],150,.5,300,2);if(d>0&&this.wall<2)this.wall++}}
      else if(t-S.end>1.7*v){this.sink+=95*dt;if(this.sink>70)this.dig(to)}}
    else if(S.n==='tail'){const q=t<.95?0:Math.min(1,(t-.95)/.14),up=Math.min(1,t/.4),out=t>2.4?(t-2.4)*110:0;if(!S.a){S.a=1;Sound.fx('crack');spark(S.x,138,16,['#8a6a5a','#5a3c42','#c8a890'],110,.5,420,2)}
      let x=S.x,y=146+(1-up)*110+out;const T=[];for(let i=0;i<8;i++){const A=(-90-d*(4+i*5)+Math.sin(W.t*9)*2*(1-q))*Math.PI/180,flat=d>0?[-52,-22,0,8,4,0,0,0][i]:-180-[-52,-22,0,8,4,0,0,0][i],B=flat*Math.PI/180,a=lerp(A,B,q*q);x+=Math.cos(a)*14;y+=Math.sin(a)*14;T.unshift({x,y,a,tip:i===7})}this.tail=T;
      if(q===1&&!S.hit){S.hit=1;shake(4);Sound.fx('boom');for(let i=1;i<6;i++)puff(S.x+d*i*20,140,2);const a=S.x+d*6,b=S.x+d*114;this.strike([Math.min(a,b),112,Math.max(a,b),141],e.d.skillDmg.tail,d)}
      if(out>120)this.dig(S.x)}
    else if(S.n==='rocks'){if(!S.a){S.a=1;this.under(S.x);this.run([[S.x,200],[S.x+6,120],[S.x-4,60],[S.x,-40-this.n*this.GAP]]);Sound.fx('crack');spark(S.x,138,16,['#8a6a5a','#5a3c42','#c8a890'],110,.5,420,2)}
      if(!S.b){if(!this.walk(dt*v*380)){S.b=t;const at=[P.x,clamp(P.x+rnd(44,80),24,316),clamp(P.x-rnd(44,80),24,316)];at.forEach((x,i)=>this.rocks.push({x,t:-i*.22,D:.95}));Sound.fx('rumble')}}
      else if(t-S.b>1.5){if(!S.c){S.c=t;const x=clamp(P.x+(P.x<172?1:-1)*34,40,300);S.hx=x;this.under(x,true);this.run([[x,-40],[x+5,30],[x-3,80],[x,114]])}
        const u=t-S.c;if(this.route)this.walk(dt*v*260);else if(u<2.7){for(const[i,p]of this.trail.entries())if(i<130)p[0]=S.hx+Math.sin(u*2.2-i*.02)*9*(1-i/130)}else{this.sink-=170*dt;if(this.sink<-190){this.under(S.hx);this.dig(S.hx)}}}}
    else if(S.n==='die')return this.dying(dt);
    this.place()},
  dig(x){this.under(clamp(x,30,310));this.go('wait',{for:this.angry?1.1:1})},
  fall(dt){this.rocks=this.rocks.filter(r=>{r.t+=dt;if(r.t<r.D)return true;shake(3);Sound.fx('boom');spark(r.x,134,16,['#8a6a5a','#5a3c42','#c8a890'],130,.5,360,2);this.strike([r.x-15,112,r.x+15,141],this.e.d.skillDmg.rock,sign(P.x-r.x));return false})},
  /** the engine knows one body; it is always the joint nearest to the hero */
  place(){const e=this.e;let b=1e9,m=null;for(const j of this.joints())if(this.seen(j)){const q=Math.hypot(j.x-P.x,(j.y-(P.y-9))*1.2);if(q<b){b=q;m=j}}e.vx=e.vy=0;e.gone=!m;e.dead=0;e.kick=null;if(m){e.x=m.x;e.y=Math.min(140,m.y+9);e.dir=sign(P.x-m.x)}else{e.x=160;e.y=140}},
  slain(e){if(this.st.n==='die')return;Tarot.lord();P.inv=9;Game.phase='wait';this.rocks=[];W.shots=[];Game.stop=.2;Sound.fx('big');shake(8);Game.run.gold+=Math.round(e.d.gold*(1+ST.gold));Game.run.kills++;spark(e.x,e.y-10,50,['#fff4dc','#ffffff','#c48cff'],200,.8,120,2);this.go('die')},
  /** beaten, it runs head first into the wall that closed off the tomb */
  dying(dt){const S=this.st,t=S.t;P.inv=1;if(!S.a){this.sink+=150*dt;if(t>.8){S.a=1;this.tail=null;this.sink=0;this.under(12);this.run([[12,200],[12,172],[16,152],[26,133],[42,123],[322,123]]);Sound.fx('roar')}}
    else if(!S.b){if(!this.walk(dt*430)){S.b=t;this.wall=3;Game.stop=.18;shake(11);for(const s of['big','boom','door','crack'])Sound.fx(s);for(const j of this.joints())spark(j.x,j.y,10,['#fff4dc','#d9d1c2','#8a7f86'],170,.9,420,2);spark(350,90,60,['#64618a','#4c496e','#a860ff'],220,1,360,3);this.burst=true}}
    else if(t-S.b>1){this.done=true;W.foes=[];Game.boss=null;Game.phase='tomb';W.ground=[[0,400,140]];Heart.drop(230,100,Heart.MID+ST.clear,undefined,0,999);Game.gearSet(200,1,0,true);Sound.play('calm');Sound.fx('win');UI.toast('石墙后面有一道门')}
    this.e.gone=true;this.e.dead=0},
  after(dt){if(P.x>366&&!P.dead)Tomb.go('palace')},
  piece(k,w,j,open){const i=((Math.round(j.a/(Math.PI*2)*24)%24)+24)%24+(open?24:0);Tomb.cell(k,w,w,i,j.x-w/2,j.y-w/2)},
  draw(){const G=this.G,t=W.t,S=this.st,e=this.e;g.drawImage(IMG.ce_room,0,0);Tomb.cell('ce_wall',84,142,this.wall,316,0,4);
    if(!this.burst){const J=this.joints();g.flat=e.flash>0?g.color('#ffffff')[0]:null;for(let i=J.length-1;i>=0;i--){const j=J[i];if(j.y>190||j.y<-50)continue;if(j.head)this.piece('ce_head',88,j,S.n==='rush'&&!S.end||S.n==='burst'&&!S.top||S.n==='die');else this.piece('ce_seg',48,j,(i+(t*(S.end?2:10)|0))%2)}g.flat=null;
      if(S.n==='rush'&&S.end&&this.sink<8){const h=J[0];for(let i=0;i<3;i++){const a=t*5+i*2.09;g.fillStyle='#ffe48c';g.fillRect(Math.round(h.x+Math.cos(a)*17)-1,Math.round(h.y-26+Math.sin(a)*4)-1,3,3)}}}
    g.drawImage(IMG.ce_room,0,141,400,39,0,141,400,39);const hot=(t*18|0)%2;
    if(S.n==='burst'&&!S.up){Tomb.cell('ce_mound',60,30,(t*8|0)%2,S.x-30,116,8);if(S.t>1){g.fillStyle=S.t>1.6&&hot?'#ffffff':'#ff5040';g.fillRect(Math.round(S.x)-16,142,32,2);for(let i=0;i<3;i++)g.fillRect(Math.round(S.x)-13+i*12,112-(t*20|0)%4,3,5)}}
    if(S.n==='rush'&&!S.go){const u=S.t/.9,d=S.d,w=Math.round(316*Math.min(1,u*2)),x=d>0?14:330-w;g.globalAlpha=.16+.16*u;g.fillStyle='#ff5040';g.fillRect(x,116,w,25);g.globalAlpha=1;g.fillStyle=u>.75&&hot?'#ffffff':'#ff5040';g.fillRect(x,116,w,1);g.fillRect(x,141,w,2);for(let i=20;i<w;i+=40)for(let j=-4;j<=4;j++)g.fillRect((d>0?14+i:330-i)+d*(4-Math.abs(j)),128+j,2,1)}
    if(S.n==='tail'&&S.t<.95){const u=S.t/.95,a=S.x+S.d*6,b=S.x+S.d*114,x=Math.round(Math.min(a,b));g.globalAlpha=.14+.16*u;g.fillStyle='#ff5040';g.fillRect(x,112,108,29);g.globalAlpha=1;g.fillStyle=u>.75&&hot?'#ffffff':'#ff5040';g.fillRect(x,141,108,2);g.fillRect(x,112,1,29);g.fillRect(x+107,112,1,29)}
    for(const r of this.rocks)if(r.t>=0){const u=r.t/r.D,x=Math.round(r.x);g.fillStyle=u>.7&&hot?'#ffffff':'#ff5040';g.fillRect(x-15,141,30,2);g.globalAlpha=.3*u;g.fillRect(x-15,112,30,29);g.globalAlpha=1;if(u>.6)g.drawImage(IMG.tp_rocks,x-20,Math.round(lerp(-30,115,((u-.6)/.4)**2)))}
    if(this.done&&(t*2|0)%2){g.fillStyle='#ffe48c';for(let j=-4;j<=4;j++)g.fillRect(312+4-Math.abs(j),118+j,2,1)}}
};
BRAIN.self=()=>{};
{const foes=stepFoes;stepFoes=dt=>{const e=Tomb.active&&Tomb.lord?.e;if(!e)return foes(dt);const x=e.x,y=e.y,z=e.dz;foes(dt);e.x=x;e.y=y;e.dz=z;e.vx=e.vy=0;if(e.hp<=0)e.dead=0}}
