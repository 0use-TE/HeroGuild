// The main menu's living picture: moon, valley, sea of cloud and an empty crag. Counted in 640x360, shown at 320x180; the words are in ui.js.
const hash=n=>{const s=Math.sin(n*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const TUTTI=48*60/84;   // the menu opens on the full orchestra, 48 beats into the piece, and only later comes down to the cello
const Title={t:0,m:99,px:0,py:0,tx:0,ty:0,
  /** intro: arrive through the cut, with the logo landing at SLAM seconds */
  enter(intro,wait=0){this.m=intro?-wait:99;parts=[];nums=[];cam.shake=0;if(ac)Sound.load('title');if(!intro)Sound.play('title');else if(!wait){Sound.play(null,.25);Sound.fx('portal')}},
  get busy(){return this.m<2},
  hurry(){if(Opening.travels)return;   // the way to the menu always plays out: an extra tap used to cut it off
    if(this.m<.6)return;if(this.m<SLAM)this.land();this.m=Math.max(this.m,2);$('menu').classList.add('now');this.focus()},
  focus(){const b=$('menu').querySelector('button');if(b&&UI.modal==='title')b.focus()},
  land(){if(bus)bus.gain.value=1;Sound.fx('title');Sound.play('title',.06,TUTTI);shake(5);for(let i=0;i<70;i++)parts.push({x:UI.lx/2+rnd(-72,72),y:UI.ly/2+rnd(-14,14),vx:rnd(-90,90),vy:rnd(-110,20),t:rnd(.4,1.1),life:1,c:pick(['#fff','#ffd98a','#f0a040','#ffe9b0']),grav:130,size:1})},
  // the menu runs its own clock, so the jolt of the landing logo has to be let die down here
  step(dt){const a=this.m;stepShake(dt);this.t+=dt;this.m+=dt;this.px=lerp(this.px,this.tx,.05);this.py=lerp(this.py,this.ty,.05);stepFx(dt);if(a<SLAM&&this.m>=SLAM)this.land();if(a<2&&this.m>=2)this.focus()},
  draw(){const t=this.t,still=calm,k=still?1:clamp((this.m-.35)/1.5,0,1),rise=Opening.mode==='bridge'?CLIMB-Math.round(Opening.height(this.m+BRIDGE)):0,up=rise||Opening.bridged?0:(1-k)**3,X=still?0:this.px,Y=still?0:this.py,q=still?0:cam.shake,sx=rnd(-1,1)*q*.8,sy=rnd(-1,1)*q*.8,put=(n,x,y)=>g.drawImage(IMG[n],Math.round(x),Math.round(y));
    g.save();g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.translate(Math.round(sx),Math.round(sy));
    g.save();g.translate(0,-Math.round(rise*.25));const mx=478-X*3,my=150-Y*2;put('tt_sky',-10-X*3,-Y*2);g.fillStyle='#070716';if(Y<0||sy>0)g.fillRect(-9,-9,658,9+Math.max(0,-Y*2));
    for(let i=0;i<110;i++){const x=hash(i)*640,y=hash(i+300)*215;if(Math.hypot(x-mx,y-my)<128)continue;const a=.35+.65*Math.abs(Math.sin(t*(.4+hash(i+7))+i));g.globalAlpha=a*(1-y/330);g.fillStyle=i%5?'#dfe6ff':'#ffe6b8';const s=i%9?1:2;g.fillRect(Math.round(x),Math.round(y),s,s);if(i%23===0){g.globalAlpha*=.5;g.fillRect(Math.round(x)-3,Math.round(y),8,1);g.fillRect(Math.round(x),Math.round(y)-3,1,8)}}
    g.globalAlpha=1;const c=t%11-3;if(!still&&c>0&&c<.9){const n=Math.floor(t/11),x0=60+hash(n)*260,y0=16+hash(n+5)*50;for(let i=0;i<34;i++){const e=c*1.5-i*.012;if(e<0||e>1)continue;g.globalAlpha=(1-i/34)*(1-c/.9);g.fillStyle=i<5?'#fff':'#8fd0ff';g.fillRect(Math.round(x0+e*210),Math.round(y0+e*62),2,i<8?2:1)}}
    g.globalAlpha=1;g.restore();g.translate(0,-rise);put('tt_valley',-30-X*7,up*40-Y*3);
    const roll=(n,v,x,y)=>{let o=-(((still?0:t*v)+x)%960+960)%960;for(;o<650;o+=960)put(n,o-9,y)};roll('tt_cloud1',5,X*12,284+up*60-Y*5);
    // the crag
    const cx=330-X*16,cy=170+up*90-Y*7;put('tt_crag',cx,cy);
    if(cx+330<650){g.fillStyle='#16123a';g.fillRect(Math.round(cx+329),Math.round(cy+20),20,200)}
    for(let i=0;i<60;i+=2){const x=cx+56+i*4.6,b=Math.round((hash(i)*5+4)),w=still?0:Math.sin(t*2.6-i*.35)*1.6+1,top=cy+(i<34?66:66-Math.pow((i-34)/25,1.3)*40)+1;if(x>650)break;g.fillStyle=i%3?'#2c5a62':'#7ab8a4';for(let j=0;j<b;j+=2)g.fillRect(Math.round(x+w*(j/b)**2*2.4),Math.round(top-j),1,1)}
    if(rise){g.fillStyle='#2e2c66';g.fillRect(-9,362,660,100)}roll('tt_cloud0',14,X*24,308+up*80-Y*10);if(rise)for(let i=0;i<5;i++)roll('tt_cloud0',16+i*3,i*331+200,334+i*19);   // more of the same sea, below the edge of the menu
    for(let i=0;i<34;i++){const u=(t*(.03+hash(i)*.04)+hash(i+50))%1;g.globalAlpha=Math.sin(u*3.14)*.8;g.fillStyle=i%3?'#8fd0ff':'#ffe0a0';g.fillRect(Math.round(hash(i+20)*640+Math.sin(t*.7+i)*14),Math.round(350-u*250),i%4?1:2,i%4?1:2)}g.globalAlpha=1;
    const r=this.m-SLAM;if(!still&&r>0&&r<.5){const e=1-(1-r/.5)**3;for(let i=0;i<220;i++){const a=i/220*6.283;g.fillStyle=i%2?'#fff0c0':'#ffc860';g.globalAlpha=1-r/.5;g.fillRect(Math.round(UI.lx+Math.cos(a)*e*330),Math.round(UI.ly+Math.sin(a)*e*150),3,2)}g.globalAlpha=1}
    g.restore();drawFx()}};
addEventListener('pointermove',e=>{Title.tx=clamp(e.clientX/innerWidth*2-1,-1,1);Title.ty=clamp(e.clientY/innerHeight*2-1,-1,1)});
