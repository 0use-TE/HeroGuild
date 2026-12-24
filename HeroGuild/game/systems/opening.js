// The opening film (made in HeroGuild/src, drawn by film/scenes.js and art/film.py) and the cut that takes the screen from one picture to the next.
const FILM=(()=>{const reel=document.createElement('canvas'),$=()=>reel;reel.width=320;reel.height=180;
/*FILM*/
return{reel,paint,ends:ENDS,cue:cueSound,sound:runSound,lines:LINES,face:FACE,img:IM}})();
const FILM_CUT=82,FILM_TITLE=82.2,SLAM=1.15,BRIDGE=3.85,DASH=1.25,HIT=.6,STRIKE=BRIDGE+HIT,GAP=170,CLIMB=360+GAP;                         // leave the film just before its own title; the menu lands its logo on the same drum
const Opening={mode:'',t:0,age:0,line:null,shown:-1,heard:false,shards:[],u:0,
  fit(){const m=UI.zoom,k=m*4/3,c=$('reel');if(c.width!==320*m){c.width=320*m;c.height=180*m}this.k=k},
  /** the film plays by itself until it has once been watched to the end or skipped; after that the page starts at the main menu, where it is one of the entries */
  start(){Save.data.film?this.menu():this.play()},
  seen(){if(Save.data.film)return;Save.data.film=true;Save.write()},
  menu(){this.mode='';$('film').hidden=true;$('hud').hidden=true;UI.title(true)},
  play(){UI.close();Sound.play(null);Sound.start();this.mode='film';this.t=0;this.age=0;Input.clear();this.line=null;this.heard=false;$('hud').hidden=true;$('film').hidden=false;$('film').className='';$('say').textContent='';this.fit();FILM.cue(0)},
  // ---- the film
  film(dt){Input.step(dt);this.t+=dt;this.age+=dt;const on=ac&&ac.state==='running';if(on&&!this.heard)FILM.cue(this.t);this.heard=on;if(on)FILM.sound(this.t);Sound.film(this.t);
    $('skip').classList.toggle('on',this.age<6);$('unmute').hidden=!!on||Save.data.muted;
    if(['jump','pause','attack','use'].some(a=>Input.hit(a))&&this.skip())return;if(this.t>=FILM_CUT)return this.bridge();
    FILM.paint(this.t);const x=$('reel').getContext('2d');x.setTransform(1,0,0,1,0,0);x.imageSmoothingEnabled=false;x.drawImage(FILM.reel,0,0,240*this.k,135*this.k);this.talk()},
  talk(T=this.t,lines=FILM.lines){const l=lines.find(q=>T>=q[0]&&T<q[1])||null;
    if(l!==this.line){this.line=l;this.shown=-1;const p=l&&l[3],f=$('face');$('talk').className=!l?'':p?'on face':'on';if(p){const[k,x,cx=38,cy=36,im]=FILM.face[p],c=f.getContext('2d');c.clearRect(0,0,24,24);c.drawImage(im?IMG[k]:FILM.img[k],x+cx,cy,24,24,0,0,24,24)}$('name').textContent=l?l[2]:''}
    if(!l)return;const n=Math.min(l[4].length,Math.floor((T-l[0])*20)+1);if(n!==this.shown){if(l[3]&&n%2&&this.heard)Sound.fx('blip');this.shown=n;$('say').textContent=l[4].slice(0,n)}},
  // ---- the film played to its end: one unbroken shot from the town gate, up through the clouds, to the menu above them
  /** nobody stands at the gate: the hero fades, and the star rises from where he stood */
  bridge(){if(Studio.on)return Back.filmed();this.seen();const c=this.still=document.createElement('canvas');c.width=320;c.height=180;c.getContext('2d').drawImage(FILM.reel,0,0);this.mode='bridge';this.rung=0;this.trail=u=>this.star($('reel').getContext('2d'),STRIKE+u,.3,q=>this.light(q),q=>this.height(q),STRIKE);$('film').className='cut bridge';UI.title(true,BRIDGE);$('menu').classList.add('ice');this.climb()},
  /** how far the camera has climbed, 0..CLIMB, `b` seconds after the last blow */
  height(b){const k=clamp((b-.9)/3.2,0,1);return CLIMB*k*k*k*(k*(k*6-15)+10)},
  /** the light of the spirit stone, in screen pixels: out of his hands, ahead of the camera, then into the logo */
  light(b){const a=clamp((b-.3)/1,0,1),e=1-(1-a)**3,z=clamp((b-3.4)/(STRIKE-3.4),0,1)**2,x=lerp(292,322,e)+Math.sin(b*2.6)*34*e,y=lerp(224,168,e)+Math.cos(b*1.9)*16*e;return[lerp(x,UI.lx,z),lerp(y,UI.ly,z)-Math.sin(z*3.14)*34]},
  /** the star reaches the place of the title (HIT) and the four characters stand there in ice; three blades cross them, and on the drum (SLAM) the ice bursts off the gold. Only the characters break, never the picture */
  strike(){const L=IMG.ui_logo,c=this.ice=document.createElement('canvas'),x=c.getContext('2d');c.width=L.width;c.height=L.height;x.drawImage(L,0,0);x.globalCompositeOperation='color';x.fillStyle='#58b4ff';x.fillRect(0,0,c.width,c.height);x.globalCompositeOperation='screen';x.fillStyle='#1c4a80';x.fillRect(0,0,c.width,c.height);x.globalCompositeOperation='destination-in';x.drawImage(L,0,0);
    this.mode='hatch';this.n=0;this.broke=false;this.bits=[];this.shards=[{p:[[0,0],[c.width,0],[c.width,c.height],[0,c.height]],x:0,y:0}];this.chip(false)},
  SLASH:[[-34,82,322,12,.12],[-34,6,322,84,.22],[112,-34,176,128,.32]],CRACK:[[62,-20,44,112],[104,-20,82,112],[214,-20,238,112],[178,-20,200,112]],
  /** give every piece its own picture, bright along the break where there is a letter to break */
  chip(edge){for(const s of this.shards){const c=s.i=document.createElement('canvas'),x=c.getContext('2d');c.width=this.ice.width;c.height=this.ice.height;const way=()=>{x.beginPath();s.p.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q));x.closePath()};way();x.save();x.clip();x.drawImage(this.ice,0,0);x.restore();if(edge){x.globalCompositeOperation='source-atop';way();x.strokeStyle='#f2fbff';x.lineWidth=3;x.stroke()}}},
  hatch(){if(this.mode!=='hatch')return;const u=Title.m-HIT,v=Title.m-SLAM,x=$('reel').getContext('2d'),k=this.k*240/640,z=UI.lz,W=this.ice.width,H=this.ice.height;x.setTransform(k,0,0,k,0,0);x.imageSmoothingEnabled=false;x.globalAlpha=1;x.clearRect(0,0,640,360);if(v>.8)return this.done();
    this.trail(u);x.save();x.translate(UI.lx,UI.ly);x.scale(z,z);x.translate(-W/2,-H/2);
    while(this.n<3&&u>=this.SLASH[this.n][4]){this.split(this.SLASH[this.n++]);this.chip(true);Sound.fx('slash')}
    if(v>=0&&!this.broke){this.broke=true;$('menu').classList.add('born');for(const c of this.CRACK)this.split(c);this.chip(true);Sound.fx('glass');Sound.fx('boom');
      for(const s of this.shards){s.c=s.p.reduce((a,b)=>[a[0]+b[0]/s.p.length,a[1]+b[1]/s.p.length],[0,0]);s.vx=(s.c[0]-W/2)*1.7+rnd(-40,40);s.vy=(s.c[1]-H/2)*2.6-rnd(50,130);s.r=rnd(-2.6,2.6)}
      for(let i=0;i<90;i++)this.bits.push([rnd(16,W-16),rnd(18,H-18),rnd(-190,190),rnd(-210,60),rnd(.3,.8),pick(['#fff','#d8f4ff','#8fd0ff','#ffe6a0'])])}
    // the letters freeze outward from the star
    if(v<0){const r=W/2*clamp(u/.12,0,1);x.save();x.beginPath();x.rect(W/2-r,-40,r*2,H+80);x.clip();for(const s of this.shards)x.drawImage(s.i,Math.round(s.x),Math.round(s.y));x.restore()}
    else for(const s of this.shards){x.save();x.translate(s.c[0]+s.x+s.vx*v,s.c[1]+s.y+s.vy*v+330*v*v);x.rotate(s.r*v);x.translate(-s.c[0],-s.c[1]);x.globalAlpha=clamp((.8-v)*3,0,1);x.drawImage(s.i,0,0);x.restore()}
    this.slivers(x,this.SLASH,u);for(const[a,b,vx,vy,l,c]of this.bits)if(v<l){x.fillStyle=c;const q=v<l*.5?3:2;x.fillRect(Math.round(a+vx*v),Math.round(b+vy*v+240*v*v),q,q)}x.restore()},
  // ---- skipped: a short way of its own, three seconds in all. The scene stops where it was and melts into the night of the menu while the star rises through it
  dash(){if(Studio.on)return Back.filmed();this.seen();const c=this.still=document.createElement('canvas');c.width=320;c.height=180;c.getContext('2d').drawImage(FILM.reel,0,0);this.mode='dash';this.rung=0;$('film').className='cut bridge';UI.title(true,DASH);$('menu').classList.add('ice');this.trail=u=>this.star($('reel').getContext('2d'),DASH+HIT+u,0,q=>this.arc(q),()=>0,DASH+HIT);Sound.play(null,.5);this.soar()},
  /** up from below the edge, a wide arc over the right of the picture, faster and faster into the place of the logo */
  arc(b){const s=clamp(b/(DASH+HIT),0,1),k=.6*s+.4*s*s*s,q=1-k,f=(a,b,c,d)=>q*q*q*a+3*q*q*k*b+3*q*k*k*c+k*k*k*d;return[f(290,470,560,UI.lx),f(392,250,-20,UI.ly)]},
  soar(){if(this.mode!=='dash')return;const b=Title.m+DASH,x=$('reel').getContext('2d'),k=this.k*240/640;if(b>=DASH+HIT)return this.strike();
    const ring=[[0,'shine'],[.45,'whoosh'],[1.15,'soul'],[DASH,'rise']];while(this.rung<ring.length&&b>=ring[this.rung][0])Sound.fx(ring[this.rung++][1]);
    x.setTransform(k,0,0,k,0,0);x.imageSmoothingEnabled=false;x.globalAlpha=1;x.clearRect(0,0,640,360);const f=1-clamp((b-.3)/1.1,0,1);if(f>0){x.globalAlpha=f;x.drawImage(this.still,0,0,640,360);x.fillStyle=`rgba(14,14,58,${.5*clamp(b/.7,0,1)})`;x.fillRect(0,0,640,360);x.globalAlpha=1}this.star(x,b,0,q=>this.arc(q),()=>0)},
  climb(){if(this.mode!=='bridge')return;const b=Title.m+BRIDGE,x=$('reel').getContext('2d'),k=this.k*240/640,S=Math.round(this.height(b)/2)*2;if(b>=STRIKE)return this.strike();
    Sound.film(FILM_CUT+b);const ring=[[.3,'shine'],[1,'whoosh'],[2.2,'whoosh'],[3.4,'soul']];while(this.rung<ring.length&&b>=ring[this.rung][0])Sound.fx(ring[this.rung++][1]);
    x.setTransform(k,0,0,k,0,0);x.imageSmoothingEnabled=false;x.globalAlpha=1;x.clearRect(0,0,640,360);
    if(S<360){FILM.paint(FILM_CUT+b,true);x.drawImage(FILM.reel,0,S,640,360);const n=clamp((b-.5)/2.4,0,1);x.fillStyle=`rgba(14,14,58,${.66*n})`;x.fillRect(0,S,640,360)}
    if(this.still&&b<.45){x.globalAlpha=1-b/.45;x.drawImage(this.still,0,0,640,360);x.globalAlpha=1}
    // the cloud bank between the two pictures: soft underside, soft top, one body
    if(S>0&&S-GAP<362){const c=IMG.tt_cloud1,row=(y,i,flip)=>{x.save();x.translate(0,Math.round(y/2)*2);if(flip)x.scale(1,-1);for(let o=-((i*317+b*(14+i*5))%960);o<640;o+=960)x.drawImage(c,Math.round(o/2)*2,0);x.restore()};
      x.drawImage(c,0,83,960,1,0,S-GAP+70,960,GAP-70);for(let i=0;i<5;i++)row(S-GAP+2+i*20,i+4,false);row(S+78,0,true)}
    this.star(x,b,.3,q=>this.light(q),q=>this.height(q))},
  /** the star with its tail and sparks, lit at t0: `at` is its place on the screen, `up` how far the camera has climbed; after `end` it is gone and only what it shed is left */
  star(x,b,t0,at,up,end=99){const S=Math.round(up(b)/2)*2;if(b>t0){
      // sparks the star sheds: they hang where they fell and twinkle out as the camera leaves them behind
      for(let i=Math.max(0,Math.floor((b-1.5-t0)*16));i<(b-t0)*16;i++){const q=t0+i/16,o=b-q;if(o<0||o>1.5||q>end)continue;const[X,Y]=at(q),w=i%4?2:4,sx=Math.round((X+(hash(i)-.5)*90*Math.min(1,o*2.5))/2)*2,sy=Math.round((Y+(hash(i+60)-.5)*60*Math.min(1,o*2.5)+o*26+(S-up(q))*.45)/2)*2;x.globalAlpha=(1-o/1.5)*(.45+.55*Math.abs(Math.sin(b*9+i)));x.fillStyle=i%3?'#d8f4ff':'#ffe6a0';x.fillRect(sx,sy,2,2);if(w>2){x.fillRect(sx-2,sy,6,2);x.fillRect(sx,sy-2,2,6)}}
      for(let i=46;i>=0;i--){const q=b-i*.014;if(q<t0||q>end)continue;const[X,Y]=at(q),w=i<20?4:2;x.globalAlpha=1-i/47;x.fillStyle=i<5?'#fff':i<18?'#bfe8ff':'#54a5f4';x.fillRect(Math.round((X-w/2)/2)*2,Math.round((Y-w/2+S-up(q))/2)*2,w,w)}
      if(b>end+.12){x.globalAlpha=1;return}const[X,Y]=at(b).map(v=>Math.round(v/2)*2);x.fillStyle='#8fd0ff';for(const r of[22,14,8]){x.globalAlpha=.13;for(let d=-r;d<r;d+=2){const w=Math.round(Math.sqrt(r*r-(d+1)**2)/2)*2;x.fillRect(X-w,Y+d,w*2,2)}}x.globalAlpha=1;x.fillStyle='#fff';const r=8+2*Math.round(Math.sin(b*14));x.fillRect(X-r,Y,r*2+2,2);x.fillRect(X,Y-r,2,r*2+2);x.fillRect(X-2,Y-2,6,6)}},
  /** freeze picture `src`, slash it three times, and let the pieces fall away from whatever is drawn underneath */
  cut(src){const c=this.still=document.createElement('canvas');c.width=src.width;c.height=src.height;c.getContext('2d').drawImage(src,0,0);
    this.mode='cut';this.u=0;this.fit();$('film').hidden=false;$('film').className='cut';this.broke=false;this.n=0;this.shards=[{p:[[0,0],[240,0],[240,135],[0,135]],x:0,y:0}];this.bits=[];this.blade(0)},
  CUTS:[[-20,122,260,18,.03],[-20,30,260,112,.13],[84,-20,150,155,.22]],BREAK:.42,
  split([x0,y0,x1,y1]){const L=Math.hypot(x1-x0,y1-y0),ux=(x1-x0)/L,uy=(y1-y0)/L,side=p=>ux*(p[1]-y0)-uy*(p[0]-x0),out=[];
    for(const s of this.shards)for(const w of[1,-1]){const q=[];s.p.forEach((a,i)=>{const b=s.p[(i+1)%s.p.length],A=side(a)*w,B=side(b)*w;if(A>=0)q.push(a);if(A*B<0){const k=A/(A-B);q.push([lerp(a[0],b[0],k),lerp(a[1],b[1],k)])}});if(q.length>2)out.push({p:q,x:s.x+ux*w*1.6,y:s.y+uy*w*1.6})}
    this.shards=out},
  blade(dt){if(this.mode!=='cut')return;const u=this.u+=dt,x=$('reel').getContext('2d'),k=this.k;x.setTransform(k,0,0,k,0,0);x.imageSmoothingEnabled=false;x.globalAlpha=1;x.clearRect(0,0,240,135);
    if(calm){x.globalAlpha=clamp(1-u/.7,0,1);x.drawImage(this.still,0,0,240,135);x.globalAlpha=1;if(u>.7)this.done();return}
    while(this.n<this.CUTS.length&&u>=this.CUTS[this.n][4]){this.split(this.CUTS[this.n++]);Sound.fx('slash')}
    const v=u-this.BREAK;if(v>=0&&!this.broke){this.broke=true;Sound.fx('glass');Sound.fx('boom');for(const s of this.shards){s.c=s.p.reduce((a,b)=>[a[0]+b[0]/s.p.length,a[1]+b[1]/s.p.length],[0,0]);s.vx=(s.c[0]-120)*1.5;s.vy=(s.c[1]-67)*1.2-46;s.r=(Math.random()-.5)*1.5+(s.c[0]<120?-.3:.3)}
      for(let i=0;i<70;i++){const c=this.CUTS[i%3],q=Math.random();this.bits.push([lerp(c[0],c[2],q),lerp(c[1],c[3],q),rnd(-120,120),rnd(-130,50),rnd(.35,.9),pick(['#fff','#d8f4ff','#8fd0ff','#ffe6a0'])])}}
    if(v<.95)for(const s of this.shards){x.save();if(v>0){const z=1+v*v*.7;x.translate(s.c[0]+s.x+s.vx*v,s.c[1]+s.y+s.vy*v+190*v*v);x.rotate(s.r*v);x.scale(z,z);x.translate(-s.c[0],-s.c[1]);x.globalAlpha=clamp((.95-v)*3,0,1)}else x.translate(s.x,s.y);
      x.beginPath();s.p.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q));x.closePath();x.save();x.clip();x.drawImage(this.still,0,0,240,135);x.fillStyle=`rgba(10,8,40,${v<0?.42*clamp(u/.1,0,1):.42})`;x.fillRect(0,0,240,135);x.restore();
      if(this.n){x.strokeStyle=v>0?'#d8f4ff':'#8fd0ff';x.lineWidth=v>0?.9:.5;x.stroke()}x.restore()}
    // the blade itself: a sliver of light, thick in the middle, gone in a fifth of a second
    this.slivers(x,this.CUTS,u);
    if(v>=0){for(const[a,b,vx,vy,l,c]of this.bits)if(v<l){x.fillStyle=c;const z=v<l*.5?2:1;x.fillRect(Math.round(a+vx*v),Math.round(b+vy*v+110*v*v),z,z)}const f=1-v/.22;if(f>0){x.fillStyle=`rgba(235,246,255,${.75*f})`;x.fillRect(0,0,240,135)}}
    if(v>.95)this.done()},
  slivers(x,cuts,u){for(const[x0,y0,x1,y1,a]of cuts){const q=u-a;if(q<0||q>.3)continue;const h=clamp(q/.055,0,1),e=clamp(1-(q-.07)/.23,0,1),X=lerp(x0,x1,h),Y=lerp(y0,y1,h),L=Math.hypot(x1-x0,y1-y0),nx=-(y1-y0)/L,ny=(x1-x0)/L,mx=lerp(x0,X,.62),my=lerp(y0,Y,.62);
      for(const[w,c]of[[7,'rgba(84,165,244,.45)'],[4,'#a8e4ff'],[2.2,'#fff']]){x.fillStyle=c;x.beginPath();x.moveTo(x0,y0);x.lineTo(mx+nx*w*e,my+ny*w*e);x.lineTo(X,Y);x.lineTo(mx-nx*w*e,my-ny*w*e);x.fill()}}},
  done(){this.mode='';$('film').hidden=true;this.still=this.ice=null},
  // ---- one press of anything leaves the film for the menu; the way there always plays out. The first moment is deaf, so the press that opened the page or the replay does not count
  skip(){if(this.mode!=='film'||this.age<.35)return false;Sound.start();this.dash();return true},
  get travels(){return this.mode==='bridge'||this.mode==='dash'||this.mode==='hatch'},
  key(e){if(this.travels&&!/^(F\d+|Shift|Control|Alt|Meta|Tab|CapsLock|Audio|Media)/.test(e.key))return true;if(this.mode!=='film'||/^(F\d+|Shift|Control|Alt|Meta|Tab|CapsLock|Audio|Media)/.test(e.key))return false;if(e.code==='KeyM')Sound.start();else if(!e.repeat)this.skip();return true}};
$('unmute').addEventListener('pointerdown',e=>{e.stopPropagation();Sound.start()});
$('film').addEventListener('pointerdown',()=>{if(Opening.mode==='film')Opening.skip()});
$('film').addEventListener('contextmenu',e=>e.preventDefault());
