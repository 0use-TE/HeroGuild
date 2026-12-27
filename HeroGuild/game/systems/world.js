// The current room: terrain, collision, shots, things to pick up, and drawing them.
const GRAV=800;
const W={room:null,w:0,h:0,ground:[],plats:[],foes:[],shots:[],things:[],zones:[],mirror:false,t:0,lights:[],
  load(id,mirror=false){const R=DATA.rooms[id];if(R.pieces)return this.lay(id,R);Object.assign(this,{room:id,w:R.w,h:R.h,theme:R.theme,mirror,foes:[],shots:[],things:[],zones:[],t:0});
    this.ground=R.ground.map(([a,b,y])=>mirror?[R.w-b,R.w-a,y]:[a,b,y]).sort((a,b)=>a[0]-b[0]);this.plats=R.platforms.map(([x,y,w])=>({x:mirror?R.w-x-w:x,y,w}));this.tiles=null;this.sails=[];this.lights=(R.lights||[]).map(([x,y,s=1])=>[mirror?R.w-x:x,y,s]);parts=[];nums=[]},
  /** a room made of pieces: some are drawn, shuffled, each turned either way; never the same row twice running, and level ground at the end, where the gates stand */
  laid:{},
  lay(id,R){const mix=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a},must=R.must||[];let row,key;
    do{const rest=mix(Object.keys(R.pieces).filter(k=>!must.includes(k)));row=mix([...must,...rest].slice(0,R.take)).map(k=>({k,flip:Math.random()<.5}));key=row.map(t=>t.k).join()}while(key===this.laid[id]||R.pieces[row.at(-1).k].ground.length>1);this.laid[id]=key;
    const S=R.piece,U=R.up||0;Object.assign(this,{room:id,w:S*row.length,h:R.h,theme:R.theme,mirror:false,foes:[],shots:[],things:[],zones:[],t:0,ground:[],plats:[],sails:[],lights:[]});this.tiles=row.map((t,i)=>({...t,x:i*S,w:S,im:`pc_${id}_${t.k}`}));
    for(const t of this.tiles){const p=R.pieces[t.k],X=(x,w=0)=>t.x+(t.flip?S-x-w:x);this.ground.push(...p.ground.map(([a,b,y])=>[X(a,b-a),X(a,b-a)+b-a,y+U]).sort((a,b)=>a[0]-b[0]));this.plats.push(...p.platforms.map(([x,y,w])=>({x:X(x,w),y:y+U,w})));for(const[x,y,s=1]of p.lights||[])this.lights.push([X(x),y+U,s]);if(p.sails)this.sails.push([X(p.sails[0]),p.sails[1]+U])}
    parts=[];nums=[]},
  groundAt(x){for(const s of this.ground)if(x<s[1])return s[2];return this.ground.at(-1)[2]}};
const overlap=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];
const slimeSliding=e=>e.id==='sking'&&e.st?.n==='dash'&&e.st.f;
const boxOf=(o,b,dir=o.dir)=>{
  // The sliding body spreads out to the edge of the wave that hits the hero.
  if(slimeSliding(o)&&b===o.d.body)b=o.d.dashBody;
  return dir>0?[o.x+b[0],o.y+b[1],o.x+b[2],o.y+b[3]]:[o.x-b[2],o.y+b[1],o.x-b[0],o.y+b[3]]
};
/** move a body {x,y,vx,vy,hw} through the room; sets on ('ground' | platform | null) and wall */
function moveBody(b,dt,grav=GRAV){b.wall=false;const dx=b.vx*dt;
  if(dx){const nx=clamp(b.x+dx,b.hw,W.w-b.hw);if(nx!==b.x+dx)b.wall=true;if(W.groundAt(nx+sign(dx)*(b.hw-1))<b.y-3)b.wall=true;else b.x=nx}
  b.vy=Math.min(b.vy+grav*dt,430);b.drop=Math.max(0,(b.drop||0)-dt);const py=b.y;let ny=py+b.vy*dt;const gy=Math.min(W.groundAt(b.x-b.hw+1),W.groundAt(b.x+b.hw-1)),was=b.on;b.on=null;
  if(ny>=gy){ny=gy;b.on='ground'}else if(b.vy>=0&&!b.drop)for(const p of W.plats)if(b.x>p.x-3&&b.x<p.x+p.w+3&&py<=p.y+.6&&ny>=p.y){ny=p.y;b.on=p;break}
  b.y=ny;if(b.on){b.fell=b.vy;b.vy=0}b.landed=!!b.on&&!was}
/** step every entry of W[k] and drop the finished ones. What gets added on the way (a boss calling for help, a blast that ends a fight) is kept */
function sweep(k,fn){const L=W[k],n=L.length,keep=L.filter(fn);if(W[k]===L)W[k]=[...keep,...L.slice(n)]}
// ---- shots
const SHOT={crescent:[-9,-24,9,2],arrow:[-9,-3,9,3],moon:[-14,-16,14,16],wave:[-7,-16,7,0],quake:[-28,-24,10,0],arc:[-7,-8,7,10],ball:[-5,-5,5,5],drop:[-2,-8,2,2]};
/** where a shot hurts. The broken ground reaches back over the stones that still stand, so it depends on the way it runs */
function shotBox(s){const b=SHOT[s.kind];return s.kind==='quake'&&s.vx<0?[s.x-b[2],s.y+b[1],s.x-b[0],s.y+b[3]]:[s.x+b[0],s.y+b[1],s.x+b[2],s.y+b[3]]}
function shoot(o){W.shots.push({hit:new Set,vy:0,grav:0,t:0,pierce:1,life:1,...o})}
function stepShots(dt){sweep('shots',s=>{View.src=s.dz;if(s.team==='foe'&&Game.phase==='wait')return false;s.t+=dt;s.life-=dt;s.vy+=s.grav*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;const B=shotBox(s);
    if(s.team==='hero'){if(Pit.boss)Pit.playerHit(B,s.dz);for(const e of W.foes)if(e.hp>0&&!s.hit.has(e)&&!e.gone&&!View.off(s,e,12)&&overlap(B,boxOf(e,e.d.body))){s.hit.add(e);
      const hit=hurtFoe(e,s.dmg,{ranged:true,hitStun:s.hitStun,kb:s.near&&Math.abs(e.x-P.x)<s.near?s.nearKb:s.kb,dir:sign(s.vx||e.x-s.x),by:s.by,cast:s.cast,brk:s.brk,fire:s.fire});
      if(hit!==false){if(s.mark)cutInto(e);if(s.daze&&s.hit.size===1)daze(e,s.daze);if(s.stick)QUIVER.into(e,s.x,s.y,sign(s.vx),true,s.stick===true?undefined:s.stick)}
      if(s.shake)shake(s.shake);if(--s.pierce<=0){spark(s.x,s.y,4,'#ffffff');return false}}}
    else if(s.team==='foe'&&Buckler.intercept(s,B))return false;
    else if(!s.hit.has(P)&&!View.off(s,P,11)){
      const shield=Templar.intercept(s,B),ward=P.wardT>0;
      if(shield||overlap(B,P.box())){
        s.hit.add(P);
        const landed=hurtHero(s.dmg,sign(s.vx||P.x-s.x),s);
        // A perfect guard changed the shot's team. Ordinary arrows stop
        // on the shield even when a previous impact still protects the hero.
        if(s.team==='foe'&&(landed||shield||ward&&!P.wardT))return s.kind==='wave'||s.kind==='quake'
      }
    }
    if(s.kind==='wave'||s.kind==='quake'){s.y=W.groundAt(clamp(s.x,1,W.w-1));if(W.t*60%3<1)puff(s.x,s.y,1)}
    else if(s.slant>0&&(s.kind==='crescent'||s.kind==='moon')&&s.y>=W.groundAt(clamp(s.x,1,W.w-1))){spark(s.x,s.y-2,8,['#ffffff','#add8ef','#54a5f4'],90,.25);puff(s.x,s.y,3);return false}
    else if(s.kind!=='crescent'&&s.kind!=='moon'&&s.y>=W.groundAt(clamp(s.x,1,W.w-1))){if(s.kind==='ball'){spark(s.x,s.y-2,8,['#a0c537','#63ab3f'],70,.3,200,2);Sound.fx('puff')}else{puff(s.x,s.y,2);if(s.stick)QUIVER.add({x:s.x,y:W.groundAt(s.x),dir:sign(s.vx),keep:s.stick===true?undefined:s.stick,dz:s.dz})}return false}
    // Flown out above the floor: it tips over and drops instead of jumping to the ground.
    if(s.slant<0&&s.stick&&s.life<=0&&!s.spent)Object.assign(s,{spent:true,life:1.2,grav:620,vx:s.vx*.35});
    if(s.stick&&s.life<=0&&s.x>4&&s.x<W.w-4)QUIVER.add({x:s.x,y:W.groundAt(s.x),dir:sign(s.vx),keep:s.stick===true?undefined:s.stick,dz:s.dz});
    const o=s.kind==='quake'?48:30;return s.life>0&&s.x>-o&&s.x<W.w+o});View.src=null}
// The painter cannot turn a picture. A slanted crescent or moon is drawn level once, turned pixel by pixel, and kept.
const TILTED={};
function drawTilted(s,d,fade){
  const wave=s.kind==='crescent',step=wave?Math.min(5,s.t*16|0):Math.round((s.charge??1)*4),key=s.kind+step+s.slant,N=160,C=N/2;
  if(!TILTED[key]){
    const sheet=()=>{const c=document.createElement('canvas');c.width=c.height=N;return c};
    const level=sheet(),out=sheet(),x=level.getContext('2d',{willReadFrequently:true}),painter=g;
    x.nudge=()=>{};x.imageSmoothingEnabled=false;g=x;
    try{drawShot({kind:s.kind,x:C,y:C+(wave?11:0),vx:1,t:step/16+.001,life:1,charge:step/4})}finally{g=painter}
    const src=new Uint32Array(x.getImageData(0,0,N,N).data.buffer),o=out.getContext('2d'),im=o.createImageData(N,N),dst=new Uint32Array(im.data.buffer);
    const c=Math.cos(s.slant*TILT),n=Math.sin(s.slant*TILT);
    for(let j=0;j<N;j++)for(let i=0;i<N;i++){
      const u=Math.floor((i+.5-C)*c+(j+.5-C)*n+C),v=Math.floor((j+.5-C)*c-(i+.5-C)*n+C);
      if(u>=0&&v>=0&&u<N&&v<N)dst[j*N+i]=src[v*N+u]
    }
    o.putImageData(im,0,0);TILTED[key]=out
  }
  g.save();g.translate(Math.round(s.x),Math.round(s.y)-(wave?11:0));if(d<0)g.scale(-1,1);
  g.globalAlpha=fade;g.drawImage(TILTED[key],-C,-C);g.restore()
}
function drawShot(s){const d=sign(s.vx),fade=clamp(s.life*6,0,1);if(s.slant&&(s.kind==='crescent'||s.kind==='moon'))return drawTilted(s,d,fade);if(s.kind==='bolt')return drawBolt(s);if(s.kind==='rock')return stamp('fx_rock',s.x-3,s.y-3);
  if(s.kind==='crescent')sprite('fx_crescent',Math.min(5,s.t*16|0),s.x,s.y,{flip:d<0,alpha:fade});
  else if(s.kind==='arrow'&&s.stick)QUIVER.drawArrow(s.x,s.y,Math.atan2(s.vy,s.vx),false,23);
  else if(s.kind==='arrow'){if(s.heavy)streak(s.x-d*62,s.y,64,2.6,d,fade);g.save();g.translate(Math.round(s.x),Math.round(s.y));if(d<0)g.scale(-1,1);g.fillStyle='rgba(255,255,255,.45)';g.fillRect(-22,0,12,1);if(s.swift){g.fillRect(-44,0,24,1);g.fillStyle='#ffffff';g.fillRect(-30,-1,18,1);g.fillRect(-24,1,12,1)}g.drawImage(IMG.fx_arrow,-16,-16);g.restore()}
  else if(s.kind==='moon'){g.save();g.translate(Math.round(s.x),Math.round(s.y));if(d<0)g.scale(-1,1);if(s.charge!=null){const f=.62+.38*s.charge;g.scale(f,f);g.fillStyle='#4370d4';g.fillRect(-59,-1,68,3);g.fillStyle='#a7faff';g.fillRect(-48,-2,53,2);
    for(let j=0;j<16;j++){
      const h=Math.min(6,j*.6)|0;
      g.fillStyle='#3268bd';g.fillRect(15-j,-h,1,h*2+1);
      if(h){g.fillStyle=j>9?'#86eaff':'#ffffff';g.fillRect(14-j,-h+1,1,h*2-1)}
    }
    for(const sign of [-1,1])for(let j=0;j<7;j++){
      g.fillStyle='#a2fbff';g.fillRect(-33-j,sign*j,11,1);g.fillRect(-43-j,sign*j,5,1)
    }}for(const[c,r,o]of[['#54a5f4',15,0],['#add8ef',13,1],['#ffffff',11,2]]){g.fillStyle=c;for(let y=-r;y<=r;y++){const w=Math.round(Math.sqrt(r*r-y*y)*.42);g.fillRect(w-3+o,y,4,1)}}g.fillStyle='#ffffff';g.fillRect(-26,0,38,1);g.fillStyle='#add8ef';g.fillRect(-20,-1,24,1);g.fillRect(-20,1,24,1);g.restore()}
  else if(s.kind==='quake'){const N=18,n=Math.floor(d*s.x/N),end=s.x<6||s.x>W.w-6;g.globalAlpha=1;for(let i=3;i>=0;i--){const m=n-i,x=d*m*N,a=(d*s.x-m*N)/N;if(s.t*Math.abs(s.vx)+6<a*N||a>2.6||x<2||x>W.w-2)continue;Goo.cell(s.dark?'fx_slab2':'fx_slab',46,a<.3?0:a<.8?1:a<1.6?2:a<2?4:5,x,W.groundAt(x)+1,22,60,d<0)}
    // the crack runs a little ahead, and gives it away
    if(!end)for(let j=0;j<16;j+=4){g.fillStyle=(j+(s.t*30|0))%3?(s.dark?'#c060f8':'#f08838'):'#ffffff';g.fillRect(Math.round(s.x+d*(12+j)),Math.round(s.y)-(j%8?1:0),3,1)}}
  else if(s.kind==='arc'){for(const[i,a]of[[2,.18],[1,.35]]){g.globalAlpha=a;Goo.cell('fx_arc',40,0,s.x-d*i*11,s.y,24,18,d<0)}g.globalAlpha=fade;Goo.cell('fx_arc',40,(s.t*18|0)%4,s.x,s.y,24,18,d<0);g.globalAlpha=1}
  else if(s.kind==='wave'&&s.goo)Goo.cell('fx_surge',66,(s.t*16|0)%6,s.x,s.y+1,46,38,d<0);
  // a blow that runs through the ground: stones come up one after another and stay where they broke through
  else if(s.kind==='wave'&&s.team==='foe'){const N=13,n=Math.floor(d*s.x/N);for(let i=3;i>=0;i--){const x=d*(n-i)*N,a=(d*s.x-(n-i)*N)/N;if((s.t*Math.abs(s.vx)+4)<a*N)continue;g.globalAlpha=1;Goo.cell('fx_stones',26,a<.35?0:a<1.2?1:a<2.2?2:a<3.1?3:4,x+d*6,W.groundAt(clamp(x,1,W.w-1))+1,13,28,d<0)}}
  else if(s.kind==='wave'){const h=14+Math.sin(s.t*40)*3;for(let i=0;i<4;i++){const q=Math.round(h*(1-i*.24));g.fillStyle=s.team==='hero'?['#ffffff','#add8ef','#82acd2','#54a5f4'][i]:['#fff2b8','#f4c060','#d08038','#8a5a3c'][i];g.fillRect(Math.round(s.x-d*i*4)-2,Math.round(s.y)-q,4,q)}}
  else if(s.kind==='ball'){const x=Math.round(s.x),y=Math.round(s.y);for(const[c,r]of[['#000000',5],['#63ab3f',4],['#a0c537',2]]){g.fillStyle=c;for(let j=-r;j<=r;j++){const w=Math.round(Math.sqrt(r*r-j*j));g.fillRect(x-w-(r===2?1:0),y+j-(r===2?1:0),w*2+1,1)}}}
  else if(s.kind==='drop'){const x=Math.round(s.x),y=Math.round(s.y);g.fillStyle='rgba(173,216,239,.6)';g.fillRect(x,y-20,1,12);g.fillStyle='#8a5636';g.fillRect(x,y-8,1,8);g.fillStyle='#ffffff';g.fillRect(x-1,y-9,3,2);g.fillRect(x-1,y,3,1);g.fillRect(x,y+1,1,1)}}
// ---- timed zones (arrow rain, warnings, light bolts)
function stepZones(dt){sweep('zones',z=>{z.t+=dt;if(z.step)z.step(z,dt);return z.t<z.life})}
/** back: things standing on the ground, painted before the people */
const drawZones=(back=false)=>W.zones.forEach(z=>z.draw&&!!z.back===back&&z.draw(z));
// ---- backdrop
const PAR=[0,.14,.34,.62];
/** cam.x, cam.y are whole while the picture is painted, cam.fx, cam.fy what is left over (see paint) */
function drawRoom(){const cx=cam.x,cy=cam.y,fx=cx+cam.fx,fy=cy+cam.fy;if(DATA.rooms[W.room].fine){const x=fx*2;g.save();g.setTransform(1,0,0,1,0,0);g.drawImage(IMG.st_sky,0,0);g.slide(IMG.st_far,-120-x*.12,-30);g.slide(IMG.st_back,-420-x*.4,-20);g.slide(IMG['room_'+W.room],-x,0);g.restore();g.save();g.translate(-cx,-cy);g.nudge(-cam.fx,-cam.fy);return}if(W.theme!=='set')PAR.forEach((f,i)=>{const im=IMG[`bg_${W.theme}_${i}`],y=(W.h-VH-fy)*f*.6;for(let x=-(fx*f%im.width);x<VW;x+=im.width)g.slide(im,x,i?y-im.height+180:0);if(i===2)Forest.mist()});
  g.save();g.translate(-cx,-cy);g.nudge(-cam.fx,-cam.fy);const im=IMG['room_'+W.room];if(W.tiles){for(const t of W.tiles){if(t.x>cx+VW+1||t.x+t.w<cx)continue;g.save();g.translate(t.x+(t.flip?t.w:0),0);if(t.flip)g.scale(-1,1);g.drawImage(IMG[t.im],0,0);g.restore()}}else if(W.mirror){g.save();g.translate(W.w,0);g.scale(-1,1);g.drawImage(im,0,0);g.restore()}else g.drawImage(im,0,0);
  for(const[x,y]of W.sails){const a=W.t*.5;for(let k=0;k<4;k++){const t=a+k*Math.PI/2,c=Math.cos(t),s=Math.sin(t);for(let r=4;r<34;r++){const X=x+c*r,Y=y+s*r;if(r>9){g.fillStyle=(r%4)?'#efe4d0':'#8a6a4c';g.fillRect(Math.round(X-s*4),Math.round(Y+c*4),2,2);g.fillRect(Math.round(X-s*2),Math.round(Y+c*2),2,2)}g.fillStyle='#5a3a2c';g.fillRect(Math.round(X),Math.round(Y),2,2)}}g.fillStyle='#3a2620';g.fillRect(x-2,y-2,5,5)}}
