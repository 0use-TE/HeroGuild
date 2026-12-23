// Places seen in 2.5D (guild hall, street, shops), counted in 640x360 and shown at 320x180 (see core/stage.js). What stands where is in data/places.json. Floor position is (x, y): y 112 at the wall .. 180 at the lens; everything
// at depth y slides by dscale(y), which is what makes the room feel deep. Pictures come from art/places.py and patrons.py.
const dscale=y=>.84+.3*(y-112)/68;
/** may people speak of it yet? By boss, or 'woods' for what is said on the way into the second chapter. Nobody speaks of a chapter that is not open */
const heard=k=>k==='woods'?REACHED()>0:Save.data.slain.includes(k)&&DATA.stages.stages.findIndex(s=>s.path.some(n=>n.boss===k))<DATA.stages.open;
const met=n=>!n.need||Save.data.slain.includes(n.need);
// a quaver, a pair, a crotchet; each cell once: [x, y, 1 gold | 0 ink around it]
const NOTES=['..#..|..##.|..#.#|..#..|###..|###..','.######|.######|.#....#|.#....#|##...##|##...##','..#|..#|..#|..#|###|###'].map(s=>{const R=s.split('|'),on=(x,y)=>(R[y]||'')[x]==='#',o=[];for(let y=-1;y<=R.length;y++)for(let x=-1;x<=R[0].length;x++){if(on(x,y))o.push([x,y,1]);else if([-1,0,1].some(a=>[-1,0,1].some(b=>on(x+a,y+b))))o.push([x,y,0])}return o});
const Hall={w:600,on:()=>!!DATA.places[W.room],props:[],folk:[],motes:[],t:0,
  /** where the camera has slid the layer at depth y, in whole pixels (two of these units). The wall comes first, and every nearer layer is the wall plus its own extra slide:
   *  so things only ever drift one way against the wall, and what stands still never trembles on its own floor. What walks (`live`) is rounded once, as a whole, to be steady on the screen */
  shift(y){const m=this.w/2-cam.x-160;return 2*(Math.round(160+m*.84)+Math.round(m*(dscale(y)-.84)))},
  sx(x,y,live){return live?2*Math.round((320+(x-cam.x-160)*2*dscale(y))/2):this.shift(y)+2*Math.round((x*2-this.w)*dscale(y)/2)},
  open(id,x,y){const H=this.H=DATA.places[id];this.w=H.w;x=x||H.start[0];y=y||H.start[1];this.props=H.props.filter(met).map(p=>({...p,lay:p.y<119?112:p.y}));   // what leans on the wall moves with the wall
    this.block=H.block.concat(this.props.filter(p=>p.hw).map(p=>[p.x,p.y-(p.hd||3),p.hw,(p.hd||3)+1,p]));
    this.folk=NPCS().filter(n=>n.room===id&&met(n)).map(n=>({...n,ph:Math.random()*6,k:n.k0||0,home:n.x}));this.motes=id==='town'?[]:Array.from({length:34},()=>({x:Math.random()*640,y:Math.random()*300,v:rnd(3,9),p:Math.random()*6}));
    W.things=this.folk.map(n=>({x:n.stand?n.stand[0]:n.x,y:n.stand?n.stand[1]:n.y,n,r:n.r||16,rd:n.rd||13,at:()=>[this.sx(n.x,n.y)/2,n.y-(n.tall||26)],label:()=>[n.name,n.menu?'交谈、办事':'交谈'],use(){if(!n.still)n.flip=P.x<n.x;UI.talk(n)}}));
    if(H.ring){const[x,y]=H.ring;W.things.push({x,y,r:22,rd:14,ring:true,at:()=>[this.sx(x,y)/2,y-46],label:()=>['传送石阵','前往'+STAGE().name],use:()=>Town.leave()})}
    for(const d of H.doors)W.things.push({way:!d.shut,x:d.x,y:d.y,r:d.r||15,rd:9,at:()=>[this.sx(d.x,112)/2,d.mark?d.mark+8:78],label:()=>[d.name,d.say],use:()=>d.to?Town.go(d.to,d.at):d.menu?ACTIONS[d.menu]():UI.toast(d.shut)});
    if(id==='hall')W.things.push({x:122,y:122,r:14,rd:9,at:()=>[this.sx(128,122)/2,106],label:()=>['橘猫','摸一摸'],use:()=>{Sound.fx('blip');UI.toast(pick(['它翻了个身，继续睡。','它蹭了蹭你的手。','呼噜，呼噜。']))}});
    if(id==='shrine')W.things.push({x:198,y:150,r:30,rd:11,at:()=>[this.sx(198,141)/2,68],label:()=>['英灵祭坛','选两位英灵同行'],use:()=>UI.altar()});
    this.birds=id==='town'?[[655,158],[663,163],[671,157],[684,165],[646,166],[866,162]].map(([x,y],i)=>({x,y,hx:x,hy:y,z:0,f:0,t:i*.7,flip:i%2,up:0})):[];
    Object.assign(P,{x,y,z:0,vz:0,sup:0,hops:0,landT:0,vx:0,vy:0,dash:null,act:null,stood:null,trail:[]});cam.x=clamp(P.x-160,0,this.w-320);cam.y=0;},
  hits(x,y){return this.block.filter(b=>Math.abs(x-b[0])<b[2]+4&&Math.abs(y-b[1])<b[3]+1.5)},
  /** the thing under (x,y) that can be stood on */
  top(x,y){const b=this.hits(x,y).find(b=>b[4]&&b[4].h);return b?b[4]:null},
  free(x,y,z=0){return x>this.H.bounds[0]+(172-y)*-.05&&x<this.H.bounds[1]&&y>115&&y<173&&this.hits(x,y).every(b=>b[4]&&b[4].h&&z>=b[4].h-.5&&y>=b[4].y-b[4].d)},
  // ---- walking on two axes, and a height (P.z) above the floor for jumps
  walk(dt){P.anim+=dt;P.inv=0;const pad=navigator.getGamepads&&[...navigator.getGamepads()].find(p=>p&&p.connected),ay=pad?pad.axes[1]:0;
    const mx=(Input.held('right')?1:0)-(Input.held('left')?1:0),my=(Input.held('down')||ay>.4?1:0)-(pressed('up')||ay<-.4?1:0),n=mx&&my?.8:1,sp=84*n;
    // Shift is the same dash as in the fights, in all directions; holding it dashes again as soon as a charge is back
    if(P.charges<ST.dashes){P.recharge+=dt;if(P.recharge>.6){P.recharge=0;P.charges++}}else P.charges=ST.dashes;P.gap=(P.gap||0)-dt;
    if(!P.dash&&P.charges>0&&P.gap<=0&&(Input.hit('dash')||Input.held('dash'))){const q=mx||my?Math.hypot(mx,my):1;if(mx)P.dir=mx;P.dash={t:0,x:(mx||my?mx:P.dir)/q,y:my/q};P.charges--;P.recharge=0;Sound.fx('dash');this.dust(6)}
    if(P.dash){P.dash.t+=dt;P.vx=P.dash.x*285;P.vy=P.dash.y*160;P.trail.push({x:P.x,y:P.y,z:P.z,t:.16,f:Math.min(5,1+(P.dash.t/.2*5|0)),flip:P.dir<0});if(P.dash.t>.2){P.dash=null;P.gap=.12;P.vx=mx*sp;P.vy=my*sp*.56}}
    else{P.vx=lerp(P.vx,mx*sp,.35);P.vy=lerp(P.vy,my*sp*.56,.35);if(mx)P.dir=mx}P.trail=P.trail.filter(q=>(q.t-=dt)>0);
    const nx=P.x+P.vx*dt,ny=P.y+P.vy*dt;if(this.free(nx,P.y,P.z))P.x=nx;else P.vx=0;if(this.free(P.x,ny,P.z))P.y=ny;else P.vy=0;P.on='ground';
    // W also means "jump" in the fights, so here only a jump key that does not walk up (or the pad's A) counts
    const jb=down.has('@jump')||KEYS.jump.some(k=>down.has(k)&&!KEYS.up.includes(k))||!!(pad&&pad.buttons[0].pressed),T=this.top(P.x,P.y),was=P.z>P.sup+.01;P.sup=T?T.h:0;Input.hit('jump');
    if(jb&&!P.jb&&(!was||P.hops<2)){P.vz=was?165:185;P.hops=was?2:1;P.landT=0;Sound.fx('jump');this.dust(4)}P.jb=jb;
    if(P.vz>70&&!jb)P.vz-=900*dt;if(P.dash&&P.z>P.sup){P.vz=0}else{P.vz-=720*dt;P.z+=P.vz*dt}P.landT-=dt;
    if(P.z<=P.sup){if(was){P.landT=.1;Sound.fx('land');this.dust(5);if(T&&P.stood!==T){const say={counter:['接待员：请从柜台上下来。'],acounter:['炼金师：脚！瓶子！脚！'],barrel:['木桶晃了一下，还站得住。'],cart:['麦草软软的，差点陷进去。'],hay:['草垛很结实。']}[T.k]||(T.k.startsWith('table')?['酒客们：好！再来一个！','矮人矿工：放心踩，扛过食人魔的。','侍女：别踩到奶酪！']:null);if(say)UI.toast(pick(say))}}P.stood=T;P.z=P.sup;P.vz=0;P.hops=0}else if(!was&&P.vz<0&&P.hops===0)P.hops=1;P.air2=P.z>P.sup+.01;P.moving=Math.hypot(P.vx,P.vy)>9;
    if(Input.hit('attack'))Input.press('use');
    for(const n of this.folk){if(n.path){const near=!n.run&&Math.hypot(P.x-n.x,(P.y-n.y)*2)<24;if(near||n.wait>0){n.wait-=dt;n.moving=false;continue}const q=n.path[n.k%n.path.length],dx=q[0]-n.x,dy=q[1]-n.y,d=Math.hypot(dx,dy);if(d<1){n.k++;n.wait=q[2]||0;continue}n.moving=true;n.flip=dx<0;const v=Math.min(d,(n.speed||26)*dt);n.x+=dx/d*v;n.y+=dy/d*v;const t=W.things.find(t=>t.n===n);t.x=n.x;t.y=n.y}}},
  flock(dt){for(const b of this.birds){b.t-=dt;if(b.up>0){b.up-=dt;if(b.up>5){b.x+=b.vx*dt;b.z+=70*dt}else if(b.up<1.4){const k=Math.max(0,b.up/1.4);b.x=b.hx-b.vx*k;b.y=b.hy;b.z=k*90}else b.z=999;if(b.up<=0){b.z=0;b.t=1}}
      else{if(Math.hypot(P.x-b.x,(P.y-b.y)*2)<30){b.up=7+Math.random();b.vx=sign(b.x-P.x)*rnd(60,110);b.flip=b.vx<0;if(!this.flap||W.t-this.flap>.4){this.flap=W.t;Sound.fx('swing')}}else if(b.t<0){b.f^=1;b.t=b.f?rnd(.12,.3):rnd(.3,1.6);if(Math.random()<.15)b.flip=!b.flip}}}},
  dust(n){for(let i=0;i<n;i++)this.motes.push({dust:1,x:this.sx(P.x,P.y)+rnd(-11,11),y:(P.y-P.sup)*2-rnd(0,3),v:0,p:0,t:.4})},
  drink(n){const t=(W.t*1+n.ph)%n.every;return t<.14?4:t<.55?5:t<1.05?6:t<1.2?7:[0,1,1,2,3,3][(W.t*4+n.ph|0)%6]},
  // ---- drawing
  man(k,f,x,y,flip,z=0,fw=80,live){const X=this.sx(x,y,live),Y=Math.round((y-z)*2),i=IMG[k],n=i.width/fw;g.save();g.translate(X,Y);if(flip)g.scale(-1,1);g.drawImage(i,(f%n|0)*fw,0,fw,i.height,-40,-64,fw,i.height);g.restore()},
  shade(x,y,w,X=this.sx(x,y)){const Y=Math.round(y*2);g.fillStyle='rgba(24,10,20,.5)';for(const[j,k]of[[-2,.8],[0,1],[2,.7]]){const q=Math.round(w*k/2)*2;g.fillRect(X-q,Y+j,q*2,2)}},
  glow(x,y,r,a){g.globalAlpha=a;g.drawImage(IMG.f_halo,Math.round(x-r),Math.round(y-r),r*2,r*2);g.globalAlpha=1},
  /** a layer that slides at `k` of the street's own speed */
  far(im,k,y=0){g.drawImage(im,Math.round(-(cam.x*2)*k),y)},
  smoke(x,y,t){for(let i=0;i<7;i++){const q=(t*.16+i/7)%1,r=Math.round(3+q*9);g.globalAlpha=.5*(1-q);g.fillStyle=i%2?'#e8d4cc':'#cdb8bc';const X=Math.round(x+Math.sin(q*5+i)*4+q*q*34),Y=Math.round(y-q*58);g.fillRect(X-r,Y-(r>>1),r*2,r);g.fillRect(X-(r>>1),Y-r,r,r*2);g.globalAlpha=1}},
  /** through the gate: the plain we set out to win back. It slides more slowly than the wall, so the view opens as you walk */
  vista(wx,t){const X=wx+143;if(X<-80)return;const x=X-44+Math.min(43,Math.max(0,Math.round(-wx*.2))),y=112,px=(c,a,b,w,h)=>{g.fillStyle=c;g.fillRect(x+a,y+b,w,h)};g.save();g.beginPath();g.rect(X-4,y,86,112);g.clip();g.drawImage(IMG.st_vista,x,y);
    // sails, chimney smoke, birds, the shadow of a cloud crossing the plain, and now and then a flash over the castle
    const s=t%9.1;if(s<.09||s>.2&&s<.3){g.globalAlpha=.8;px('#fff0e0',92,16,2,6);px('#fff0e0',94,22,2,6);g.globalAlpha=1}
    for(let i=0;i<4;i++){const q=(t*.12+i/4)%1;g.globalAlpha=.7*(1-q);px('#f4ecdc',Math.round((50+q*12)/2)*2,Math.round((60-q*22)/2)*2,q>.5?4:2,2)}
    g.globalAlpha=.16;for(let i=0;i<2;i++){const a=Math.round(((t*(5+i*2)+i*90)%220-60)/2)*2;px('#1c3440',a,80+i*14,44-i*8,4);px('#1c3440',a+6,84+i*14,30-i*8,2)}g.globalAlpha=1;
    for(let k=0;k<4;k++){const a=t*.7+k*1.5708;for(let r=1;r<6;r++)px(r>1?'#fff8e8':'#6a4030',2*Math.round(52+Math.cos(a)*r),2*Math.round(38+Math.sin(a)*r),2,2)}
    for(let i=0;i<3;i++){const a=(t*(6+i)+i*47)%170-20,f=Math.sin(t*9+i*2)>0?0:2,X=Math.round(a/2)*2,Y=30+i*8;px('#3a4058',X,Y+f,2,2);px('#3a4058',X+2,Y+2,2,2);px('#3a4058',X+4,Y+f,2,2)}
    // a flag of ours on every land already won
    [[66,88],[34,82],[112,86],[52,66],[92,46]].slice(0,Save.data.rank).forEach(([a,b],i)=>{px('#2a2030',a,b-12,2,12);const w=Math.sin(t*4+i)>0?2:0;px('#4a90e0',a+2,b-12,6,4);px('#a8d4ff',a+2,b-12+w,6,2)});g.restore()},
  backdrop(wx,C,t){const id=W.room;if(id==='town'){g.drawImage(IMG.st_sky,0,0);this.far(IMG.st_far,.12);for(let i=0;i<3;i++){const im=IMG['st_cloud'+i],x=((i*330+t*(3+i)-cam.x*.1)%(660+im.width)+660+im.width)%(660+im.width)-im.width;g.drawImage(im,Math.round(x),10+i*24)}this.far(IMG.st_mid,.28);this.far(IMG.st_back,.55);const X=u=>wx+Math.round((2*u-1040)*.84+926);this.smoke(X(462)+48,16,t);this.smoke(X(620)-22,34,t+2);this.smoke(X(632)+68,14,t+4);this.smoke(X(862)+27,18,t+1)}
    if(id==='town')this.vista(wx,t);g.drawImage(IMG[this.H.wall],wx,0);if(id==='town')for(const[i,x]of[[0,0],[1,44]]){const q=(t+i*2.7)%6.4,f=q<.14?1:q>3&&q<3.5?2:q>4.4&&q<6?(q*4|0)%2*3:0;
      // each horse stands tall in its own stall, between the posts (2..7, 44..49, 88..93) and behind the low half door (its ledge is at 204): head and neck clear of the wood
      g.drawImage(IMG['f_horse'+i],f*44+8,0,36,42,wx+x+8,162,36,42)}const G=IMG[this.H.floor],gw=G.width,hw=gw/2;let from=0,was=null;for(let y=0;y<=136;y+=2){const o=y<136?this.shift(112+y/2)-hw:null;if(o!==was){if(was!==null)g.drawImage(G,0,from,gw,y-from,was,224+from,gw,y-from);from=y;was=o}}
    if(id==='hall')g.drawImage(IMG.f_fire,(t*11|0)%8*72,0,72,52,wx+259,170,72,52);
    if(id==='smithy')g.drawImage(IMG.f_fire,(t*11|0)%8*72,0,72,52,wx+267,148,72,52);},
  /** the ring lies on the floor, under everybody; its marks breathe, and wake when he comes near */
  ringOn(t){const[x,y]=this.H.ring,X=this.sx(x,y),Y=Math.round(y*2),i=IMG.f_ring,q=Town.warp,near=clamp(1-Math.hypot(P.x-x,(P.y-y)*2)/60,0,1),k=q?1:.6+.12*Math.sin(t*2)+near*.3;g.drawImage(i,X-(i.width>>1),Y-24);g.globalAlpha=clamp(k,0,1);g.drawImage(IMG.f_ring_on,X-(i.width>>1),Y-24);g.globalAlpha=.16+near*.2+(q?.4:0);g.drawImage(tinted('f_halo','#3a90e0'),X-74,Y-30,148,60);g.globalAlpha=1},
  /** the stone that hangs over it, sparks going up, and the light he leaves in */
  ringUp(t){const[x,y]=this.H.ring,X=this.sx(x,y),Y=Math.round(y*2),q=Town.warp,s=IMG.rw_stone,b=Math.round(Math.sin(t*1.8)*2)*2,near=clamp(1-Math.hypot(P.x-x,(P.y-y)*2)/60,0,1);g.globalAlpha=.5;g.drawImage(tinted('f_halo','#3a90e0'),X-34,Y-104+b,68,68);g.globalAlpha=1;g.drawImage(s,X-s.width,Y-58-s.height+b,s.width*2,s.height*2);
    for(let i=0;i<14;i++){const u=(t*(q?1.6:.35)+hash(i))%1,a=i*2.4+t*.4;g.globalAlpha=(1-u)*(.35+near*.4+(q?.3:0));g.fillStyle=i%3?'#90dcff':'#ffffff';g.fillRect(Math.round((X+Math.cos(a)*44)/2)*2,Math.round((Y+Math.sin(a)*14-u*(q?120:46))/2)*2,2,i%4?2:4)}
    if(q){const u=clamp(q.t/.55,0,1),v=clamp((q.t-.55)/.5,0,1),w=u*u*34*(1-v*v);for(const[c,k,a]of[['#54a5f4',1,.3],['#a8dcff',.62,.45],['#ffffff',.3,.85]]){g.globalAlpha=a*u;g.fillStyle=c;const m=Math.max(1,Math.round(w*k/2))*2;g.fillRect(X-m,0,m*2,Y+6)}}g.globalAlpha=1},
  draw(){const C=(cam.x+160)*2,t=W.t,id0=W.room,wx=this.shift(112)-(IMG[this.H.wall].width>>1),fl=1+.12*Math.sin(t*9)+.08*Math.sin(t*23);g.save();g.setTransform(1,0,0,1,0,0);
    this.backdrop(wx,C,t);
    // everything standing on the floor, far to near
    if(this.H.ring)this.ringOn(t);
    const L=[];for(const p of this.props)if(p.back)L.push({y:p.y-p.back,d:()=>{const i=IMG['f_'+p.k+'b'];const X=this.sx(p.x,p.lay);this.shade(p.x,p.y-1.5,i.width*.5,X);g.drawImage(i,X-(i.width>>1),Math.round(p.y*2)-i.height+1)}});
    for(const p of this.props)L.push({y:p.y,d:()=>{const i=IMG['f_'+p.k],n=p.n||1,w=i.width/n,X=this.sx(p.x,p.lay);if(!p.back)this.shade(p.x,p.y-1.5,w*.5,X);g.drawImage(i,(t*1.2|0)%n*w,0,w,i.height,X-(w>>1),Math.round(p.y*2)-i.height+1,w,i.height)}});
    for(const n of this.folk)L.push({y:n.y,d:()=>{this.shade(n.x,n.y,n.tall<22?9:n.tall===27&&n.sheet!=='p_recep'?15:12,this.sx(n.x,n.y,n.moving));const f=n.every?this.drink(n):n.path?(n.moving?t*(n.run?13:9):n.walk?t*5+n.ph:0):n.sheet==='p_bard'?Save.data.quiet?0:t*7:t*(n.fps||5)+(n.forge?0:n.ph);this.man(n.moving&&n.walk?n.walk:n.sheet,f,n.x,n.y-(n.up||0),n.flip,0,n.fw,n.moving)}});
    for(const b of this.birds)if(b.z<200)L.push({y:b.y,d:()=>{const X=this.sx(b.x,b.y),Y=Math.round((b.y-b.z)*2),f=b.up>0?2+((t*14+b.hx|0)%2):b.f;if(!b.up||b.up<=0)this.shade(b.x,b.y,5);g.save();g.translate(X,Y);if(b.flip)g.scale(-1,1);g.drawImage(IMG.f_pigeon,f*28,0,28,22,-14,-19,28,22);g.restore()}});
    const id=P.spirit().id,T=this.top(P.x,P.y),air=P.z>P.sup+.01;
    if(!Town.warp||Town.warp.t<.55)L.push({y:T&&P.z>=T.h-.5?Math.max(P.y,T.y+.1):P.y,d:()=>{this.shade(P.x,P.y-P.sup,12-Math.min(5,(P.z-P.sup)*.16),this.sx(P.x,P.y,1));for(const q of P.trail){g.globalAlpha=q.t*2;this.man('h_'+id+'_dash',q.f,q.x,q.y,q.flip,q.z,80,1)}g.globalAlpha=1;const a=P.dash?'_dash':air||P.landT>0?'_jump':P.moving?'_walk':'_idle',f=P.dash?Math.min(5,1+(P.dash.t/.2*5|0)):air?(P.vz>60?2:P.vz>-80?3:4):P.landT>0?5:P.anim*(P.moving?11:8);this.man('h_'+id+a,f,P.x,P.y,P.dir<0,P.z,80,1)}});if(this.H.ring)L.push({y:this.H.ring[1]+.2,d:()=>this.ringUp(t)});L.sort((a,b)=>a.y-b.y).forEach(o=>o.d());
    // light: window shafts, fire, lamps, dust
    g.globalCompositeOperation='lighter';if(id0==='hall'){const bx=wx+545;for(const[a,w,k]of[[-46,30,.050],[-6,26,.062],[32,28,.045]]){g.fillStyle=`rgba(255,214,140,${k*(1+.15*Math.sin(t*.6+a))})`;g.beginPath();g.moveTo(bx+a,60);g.lineTo(bx+a+w,60);g.lineTo(bx+a*1.5+w*1.6+66,322);g.lineTo(bx+a*1.5+56,322);g.fill()}
    this.glow(wx+295,204,130*fl,.55);this.glow(wx+295,216,56*fl,.7);}
    if(id0==='smithy'){this.glow(wx+304,186,150*fl,.55);this.glow(wx+304,196,64*fl,.7)}if(id0==='town'){const X=u=>wx+Math.round((2*u-1040)*.84+926);this.glow(X(492)+6,208,70*fl,.55)}
    if(id0==='shrine'){g.globalAlpha=.05+.015*Math.sin(t*1.3);g.fillStyle='#58b8f0';for(let i=0;i<3;i++){const X=this.sx(198,141);g.beginPath();g.moveTo(X-8-i*5,0);g.lineTo(X+8+i*5,0);g.lineTo(X+30+i*18,272);g.lineTo(X-30-i*18,272);g.fill()}g.globalAlpha=1}
    for(const p of this.props)if(p.lit){if(p.lit===3)this.glow(this.sx(p.x,p.lay),p.y*2-94,40+Math.sin(t*5+p.x)*2,.5);else if(p.lit===4){const X=this.sx(p.x,p.lay),Y=p.y*2-44;const r=38+Math.sin(t*6+p.x)*2;g.globalAlpha=.45;g.drawImage(tinted('f_halo','#3a90e0'),Math.round(X-r),Math.round(Y-r),r*2,r*2);g.globalAlpha=1}else this.glow(this.sx(p.x,p.lay)+(p.lit===2?-6:0),p.y*2-34,34+Math.sin(t*7+p.x)*2,.42)}
    for(const m of this.motes){if(m.dust)continue;const x=((m.x+Math.sin(t*.5+m.p)*14-C*.9)%680+680)%680-20,y=(m.y+t*m.v)%300,k=.25+.25*Math.sin(t*1.7+m.p*3);g.fillStyle=id0==='shrine'?`rgba(130,210,255,${k})`:id0==='alchemy'?`rgba(170,240,170,${k})`:`rgba(255,220,150,${k})`;g.fillRect(Math.round(x),Math.round(y),1+(m.p>4),1+(m.p>4))}
    if(id0==='hall'||id0==='smithy')for(let i=0;i<9;i++){const q=(t*.55+i*.111)%1;g.fillStyle=q<.5?'#ffb050':'#c84a20';g.fillRect(Math.round(wx+275+i*5+Math.sin(t*3+i*2)*6),Math.round(212-q*62),q<.4?2:1,q<.4?2:1)}
    g.globalCompositeOperation='source-over';this.motes=this.motes.filter(m=>!m.dust||(m.t-=DT)>0);for(const m of this.motes)if(m.dust){g.fillStyle='rgba(190,160,140,.5)';g.fillRect(Math.round(m.x),Math.round(m.y+(m.t-.4)*20),3,3)}
    if(id0==='town'){const X=this.sx(795,145),Y=290;g.fillStyle='#d8f4ff';for(let i=0;i<26;i++){const q=(t*1.1+i*.137)%1,s=i%2?1:-1,o=i%13/13,big=i<14,x=big?X+s*(30+o*6+q*(6+o*8)):X+s*(13+o*6+q*(6+o*8)),y=big?Y-79+q*q*44:Y-116-Math.sin(q*3.1)*(6+o*6)+q*q*42;g.globalAlpha=.85-q*.4;g.fillRect(Math.round(x),Math.round(y),1,big?4:3)}for(let i=0;i<5;i++){const q=(t*.8+i*.2)%1,w=Math.round(4+q*14);g.globalAlpha=.6*(1-q);g.fillRect(X+(i%2?1:-1)*(28+i*5)-(w>>1),Y-37+i%3*4,w,1)}g.globalAlpha=1}
    if(id0==='alchemy'){const X=this.sx(262,136),Y=272;for(let i=0;i<8;i++){const q=(t*.5+i*.125)%1,r=1+(i%3);g.globalAlpha=1-q;g.fillStyle=i%2?'#74e08a':'#c8ffb0';g.fillRect(Math.round(X-18+i*5+Math.sin(q*6+i)*3),Math.round(Y-50-q*46),r+1,r+1)}g.globalAlpha=1}
    if(id0==='shrine'){const X=this.sx(198,141),Y=282;for(let i=0;i<12;i++){const a=t*.7+i*.5236,y=Y-86+Math.sin(t*1.2+i*1.7)*26;if(Math.sin(a)>-.2){g.fillStyle=i%3?'#90dcff':'#ffffff';g.fillRect(Math.round(X+Math.cos(a)*(38+i%3*8)),Math.round(y),i%4?2:3,i%4?2:3)}}}
    // the bard's notes: one at a time off the neck of the lute, whole pixels, inked like everything else that matters
    if(!Save.data.quiet)for(const n of this.folk)if(n.sheet==='p_bard')for(let i=0;i<2;i++){const c=t*.3+i*.5,q=c%1,N=NOTES[(Math.floor(c)*2+i)%3],X=Math.round((this.sx(n.x,n.y)+24+q*10+Math.sin(q*6.3)*4)/2)*2,Y=Math.round((n.y*2-50-q*46)/2)*2;g.globalAlpha=clamp((1-q)*5,0,1)*clamp(q*12,0,1);for(const[x,y,k]of N){g.fillStyle=k?'#ffd860':'#14101c';g.fillRect(X+x*2,Y+y*2,2,2)}g.globalAlpha=1}
    // hanging lamps and the dark near edge
    if(id0==='hall')for(const x of[222,372,520]){const X=Math.round(320+(x*2-C)*1.04+Math.sin(t*.8+x)*1.5);g.drawImage(IMG.f_lamp,X-75,-14);DATA.lamp.forEach(([a,b],i)=>{const h=3+((t*10+i*1.7|0)%3);g.fillStyle='#ff8a28';g.fillRect(X-76+a,b-14-h,3,h+1);g.fillStyle='#ffe890';g.fillRect(X-75+a,b-14-h+1,1,h)});g.globalCompositeOperation='lighter';this.glow(X,24,92,.4);g.globalCompositeOperation='source-over'}
    if(id0==='town')for(const x of[40,330,610,900,1040])g.drawImage(IMG.f_fore,Math.round(320+(x*2-C)*1.5)-130,310);
    if(id0==='hall')for(const x of[62,538])g.drawImage(IMG.f_lens,Math.round(320+(x*2-C)*1.6)-60,0);
    g.setTransform(2,0,0,2,0,0);if(!UI.modal){for(const n of this.folk)if(n.menu&&!(UI.target&&UI.target.n===n))bubble(this.sx(n.x,n.y)/2,n.y-(n.tall||22)-1,'…',n.ph);}
    if(this.H.ring&&!Town.warp&&!UI.modal&&!(UI.target&&UI.target.ring))arrowMark(this.sx(...this.H.ring)/2,this.H.ring[1]-52);
    for(const d of this.H.doors)if(d.mark)arrowMark(this.sx(d.x,112)/2,d.mark);g.restore()}};
