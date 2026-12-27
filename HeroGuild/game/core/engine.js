// Sprite sheets, camera, particles, pixel digits. Knows nothing about the game rules.
const VW=320,VH=180,cv=document.getElementById('view');
const IMG={},WHITE={},clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,k)=>a+(b-a)*k,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],sign=v=>v<0?-1:1;
const GEO=k=>k.startsWith('fxb_')?{w:160,cx:80,cy:96}:k.startsWith('sking')?{w:128,cx:64,cy:88}:/^(gking|wking|bking|bfree)/.test(k)?{w:200,cx:100,cy:112}:{w:100,cx:50,cy:56};
/** how far a figure is lifted so that its soles rest on the ground line instead of in the turf; some sheets are drawn lower than others */
const SOLE={gking:1,gking2:1,sking:1,orcs:1,wking:1,wking2:1,bking:1,bking2:1,skar:1,sksh:2},lift=k=>1+(SOLE[k.split('_')[0]]||0);
const frames=k=>IMG[k].width/GEO(k).w|0;
const loadAll=()=>Promise.all(Object.entries(SRC).map(([k,u])=>new Promise((ok,no)=>{const i=new Image;i.onload=()=>{IMG[k]=i;ok()};i.onerror=()=>no(new Error('image '+k));i.src=u})));
function tinted(k,color){const id=k+color;if(WHITE[id])return WHITE[id];const c=document.createElement('canvas'),i=IMG[k];c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);x.globalCompositeOperation='source-in';x.fillStyle=color;x.fillRect(0,0,c.width,c.height);return WHITE[id]=c}
const cam={x:0,y:0,fx:0,fy:0,shake:0,sx:0,sy:0,st:0,look:18,floor:0};
/** draw frame f of sheet k with its feet at world (x,y) */
function sprite(k,f,x,y,{flip=false,flash=0,color='#ffffff',alpha=1,over=0,overColor,stride=-1}={}){const G=GEO(k),n=frames(k),i=clamp(f|0,0,n-1),h=IMG[k].height;g.save();g.translate(Math.round(x),Math.round(y));g.nudge(x-Math.round(x),y-Math.round(y));if(flip)g.scale(-1,1);g.globalAlpha=alpha;
  // Walking attacks reuse the pose and replace only the lower-body band.
  const legs=stride>=0&&IMG[k+'_stride'];
  const put=c=>{
    g.flat=c?g.color(c)[0]:null;
    if(legs){
      g.drawImage(IMG[k],i*G.w,0,G.w,44,-G.cx,-G.cy,G.w,44);
      g.drawImage(legs,i*G.w,stride*16,G.w,16,-G.cx,44-G.cy,G.w,16);
      g.drawImage(IMG[k],i*G.w,60,G.w,h-60,-G.cx,60-G.cy,G.w,h-60)
    }else g.drawImage(IMG[k],i*G.w,0,G.w,h,-G.cx,-G.cy,G.w,h);
    g.flat=null
  };
  put(flash?color:null);if(over){g.globalAlpha=over;put(overColor)}g.restore()}
const stamp=(k,x,y)=>g.drawImage(IMG[k],Math.round(x),Math.round(y));
// ---- pixel digits for damage numbers
const D35={0:[7,5,5,5,7],1:[2,6,2,2,7],2:[7,1,7,4,7],3:[7,1,3,1,7],4:[5,5,7,1,1],5:[7,4,7,1,7],6:[7,4,7,5,7],7:[7,1,1,2,2],8:[7,5,7,5,7],9:[7,5,7,1,7],'+':[0,2,7,2,0],'!':[2,2,2,0,2]};
function digits(s,x,y,c,z=1){s=String(s);const w=s.length*4*z-z;let X=Math.round(x-w/2);y=Math.round(y);for(const pass of[0,1]){let a=X;for(const ch of s){const m=D35[ch];if(m)m.forEach((r,j)=>{for(let i=0;i<3;i++)if(r>>(2-i)&1){if(pass){g.fillStyle=c;g.fillRect(a+i*z,y+j*z,z,z)}else{g.fillStyle='#14101c';g.fillRect(a+i*z-1,y+j*z-1,z+2,z+2)}}});a+=4*z}}}
// ---- particles: plain records, updated in one place
let parts=[],nums=[];
const spark=(x,y,n,c,v=90,life=.35,grav=0,size=1)=>{for(let i=0;i<n&&parts.length<500;i++){const a=rnd(0,6.28),s=rnd(.3,1)*v;parts.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s,t:rnd(.5,1)*life,life,c:Array.isArray(c)?pick(c):c,grav,size})}};
const puff=(x,y,n=5,dir=0,size=2)=>{for(let i=0;i<n;i++)parts.push({x:x+rnd(-4,4),y:y-rnd(0,2),vx:dir*rnd(10,50)+rnd(-18,18),vy:rnd(-26,-6),t:rnd(.2,.4),life:.4,c:pick(['#ffffff','#e4e0d0','#c8c0a8']),grav:0,size})};
const number=(x,y,s,c='#ffffff',z=1)=>{x+=rnd(-4,4);for(let k=0;k<4&&nums.some(n=>n.t>.5&&Math.abs(n.x-x)<14&&Math.abs(n.y-y)<8);k++)y-=8;nums.push({x,y,s,c,z,t:.7,vy:-46});return nums.at(-1)};
/** blows that come by the dozen add up in one number that keeps growing, instead of a heap of small ones */
const tally=(e,x,y,v,c,z,end='')=>{const n=e.tally;if(n&&n.t>0&&nums.includes(n)){n.sum+=v;n.s=n.sum+end;n.c=c;n.z=z;n.t=.7;n.y=Math.min(n.y,y-6);n.vy=0;return}e.tally=number(x,y-6,v+end,c,z);e.tally.sum=v;e.tally.vy=0};
function stepFx(dt){parts=parts.filter(p=>{p.t-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=p.grav*dt;if(p.floor&&p.vy>0&&p.y>=p.floor-1){p.y=p.floor-1;p.vy*=-.42;p.vx*=.6}return p.t>0});nums=nums.filter(n=>{n.t-=dt;n.y+=n.vy*dt;n.vy*=.92;return n.t>0})}
/** a jolt, whole pixels, up and down more than sideways, two at most. Small blows (3.5 and less) do not move the picture; time runs on for it while a blow freezes everything else */
function stepShake(dt){cam.shake=Math.max(0,cam.shake-dt*22);const a=cam.shake>3?cam.shake>7?2:1:0,i=(cam.st+=dt)*20|0;cam.sy=a*(i%2?1:-1);cam.sx=a>1?(i>>1)%2?1:-1:0}
function drawFx(){for(const p of parts){g.fillStyle=p.c;g.fillRect(Math.round(p.x),Math.round(p.y),p.size,p.size)}}
const drawNums=()=>digits.off?0:nums.forEach(n=>digits(n.s,n.x,n.y,n.t<.15?'#8a8494':n.c,n.z));
const BAYER=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5],WIPE=[];let wipe=0;
function drawWipe(){if(wipe<=0)return;const n=Math.ceil(clamp(wipe,0,1)*16);if(!WIPE[n]){const c=document.createElement('canvas');c.width=VW;c.height=VH;const x=c.getContext('2d');x.fillStyle='#0b0912';for(let j=0;j<VH;j+=2)for(let i=0;i<VW;i+=2)if(BAYER[(j/2%4)*4+i/2%4]<n)x.fillRect(i,j,2,2);WIPE[n]=c}g.drawImage(WIPE[n],0,0)}
// true would quiet shakes and sweeps. Not taken from the system: some built-in browsers report "reduced motion" for everybody, and the player asked for all of it
const calm=false,shake=n=>cam.shake=Math.max(cam.shake,n*(calm?.3:cam.k??1));
