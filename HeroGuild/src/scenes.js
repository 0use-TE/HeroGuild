// Every picture is a pure function of the time, so pausing, seeking and stepping always agree.
const VW=240, VH=135, cv=$('view'), g=cv.getContext('2d');
g.imageSmoothingEnabled=false;
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), lerp=(a,b,k)=>a+(b-a)*k;
const at=(t,a,b)=>clamp((t-a)/(b-a)), ease=k=>k*k*(3-2*k), out=k=>1-(1-k)**3;
const hash=n=>{const s=Math.sin(n*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const rect=(c,x,y,w,h)=>{g.fillStyle=c;g.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h))};
const pic=(k,x,y)=>g.drawImage(IM[k],Math.round(x),Math.round(y));
const tints={};
const tinted=(k,c)=>tints[k+c]||(tints[k+c]=(()=>{const i=IM[k],o=document.createElement('canvas');o.width=i.width;o.height=i.height;const x=o.getContext('2d');x.drawImage(i,0,0);x.globalCompositeOperation='source-in';x.fillStyle=c;x.fillRect(0,0,o.width,o.height);return o})());
// character: x = body centre, y = ground line
function who(k,f,x,y,o={}){
  x=Math.round(x);y=Math.round(y);g.save();if(o.flip){g.translate(x*2,0);g.scale(-1,1)}
  g.globalAlpha=o.a??1;const im=o.c&&o.over==null?tinted(k,o.c):IM[k];g.drawImage(im,f*100,0,100,100,x-50,y-56,100,100);
  if(o.over){g.globalAlpha=o.over;g.drawImage(tinted(k,o.c),f*100,0,100,100,x-50,y-56,100,100)}
  g.restore();
}
const loop=(t,n,ms=100)=>Math.floor(t*1000/ms)%n;
const once=(t,n,ms=100)=>clamp(Math.floor(t*1000/ms),0,n-1);
const shadow=(x,y,w=7)=>[[w-1,0],[w,1],[w-1,2]].forEach(([q,r])=>rect('rgba(30,18,30,.45)',x-q,y-1+r,q*2+1,1));
const shake=(t,a,d,p)=>{if(still||t<a||t>a+d)return[0,0];const k=p*(1-(t-a)/d),n=Math.floor(t*30);return[Math.round((hash(n)-.5)*2*k),Math.round((hash(n+99)-.5)*2*k)]};
const flash=(t,a,d,c='255,250,240',m=1)=>{const k=1-at(t,a,a+d);if(t>=a&&k>0)rect(`rgba(${c},${(still?.25:m)*k})`,-8,-8,VW+16,VH+16)};
const fade=k=>{if(k>0)rect(`rgba(5,3,10,${k})`,-8,-8,VW+16,VH+16)};
const glow=(x,y,r,c,a)=>{for(let i=3;i;i--){g.fillStyle=`rgba(${c},${a/i})`;const q=r*i/3;for(let j=-Math.floor(q);j<=q;j++){const w=Math.round(Math.sqrt(q*q-j*j));g.fillRect(Math.round(x)-w,Math.round(y)+j,w*2+1,1)}}};
const star=(x,y,r,c='#fff',e='#add8ef')=>{rect(e,x-r,y,r*2+1,1);rect(e,x,y-r,1,r*2+1);const q=Math.round(r*.6);rect(c,x-q,y,q*2+1,1);rect(c,x,y-q,1,q*2+1);if(r>4)rect(c,x-1,y-1,3,3)};
function sparks(t,a,x,y,n,sp,cols,life=1,gv=120,seed=1){const u=t-a;if(u<0||u>life)return;for(let i=0;i<n;i++){const h=hash(i+seed*31),q=h*6.283,v=sp*(.35+hash(i*3+seed)*.65),l=life*(.5+.5*hash(i*7));if(u>l)continue;const s=u<l*.5?2:1;rect(cols[i%cols.length],x+Math.cos(q)*v*u,y+Math.sin(q)*v*u+gv*u*u/2,s,s)}}
const stone=(x,y,t,r=6)=>{glow(x,y,r+Math.sin(t*6),'110,190,255',.32);pic('stone',x-3,y-4);if(Math.sin(t*5)>.3)star(Math.round(x+2),Math.round(y-3),2)};
const flame=(x,y,t,i=0,big=1)=>{const h=1+Math.floor(hash(Math.floor(t*9)+i*7)*2.4*big);rect('#ff9a3c',x,y-h,1,h);rect('#fff0b0',x,y,1,1)};
const fire=(x,y,w,h,t)=>{for(let i=0;i<w;i++){const e=1-Math.abs(i/(w-1)*2-1)*.7,q=Math.max(1,Math.round(h*e*(.45+.55*hash(Math.floor(t*10)+i*13))));rect('#d8482a',x+i,y-q,1,q);rect('#ff9a3c',x+i,y-q*.7,1,q*.7);rect('#ffe08c',x+i,y-q*.35,1,Math.max(1,q*.35))}};

// ------------------------------------------------ the old hero's finishing blow, reused from the swordsman
const ULT=/*ULT*/;
const ultAt=(u,k)=>{let f=0;u=u*1000/k;while(f<ULT.ms.length-1&&u>=ULT.ms[f])u-=ULT.ms[f++];return f};
const drawUlt=(f,x,y)=>g.drawImage(IM.ult,f%4*512,(f>>2)*144,512,144,x-256,y-124,512,144);

// ================================================ 1  a hundred years ago
const PARTY=[['lancer',12],['priest',28],['wizard',40],['archer',52],['soldier',64],['axeman',76],['templar',88]];
// [start, frames, ms a frame, where to strike, leaves the ground, lands]
const ACT={lancer:[5.95,8,70,186,6.1,6.45],priest:[6.4,6,110],wizard:[5.4,6,110],archer:[5.35,12,95],soldier:[6.2,6,110,166,6.3,6.62],axeman:[5.9,12,85,146,6.15,6.5],templar:[6.3,11,65,128,6.35,6.7]};
const POSE={lancer:3,priest:3,wizard:3,archer:6,soldier:1,axeman:6,templar:5};
const SOULC=['#ffa24c','#b8f070','#5ab4ff','#9cf0e0','#e8eef8','#e86a6a','#ffd970'], HITS=[6.3,6.45,6.56,6.68,6.8,7.0];
function scene1(t){
  const G=118,HX=106,DX=170,U0=7.5,K=.98,s=shake(t,5.1,.9,2),s2=shake(t,U0+2.03,1.1,4),s4=shake(t,6.56,.45,2.5);g.save();g.translate(s[0]+s2[0]+s4[0],s[1]+s2[1]+s4[1]);
  const f=t>=U0?ultAt(t-U0,K):-1,end=t>10.7;pic('s1',-12,0);
  const calm=at(t,10.2,12);if(calm>0)rect(`rgba(20,34,84,${calm*.5})`,0,0,VW,VH);
  const ink=f>=0&&ULT.flash[f]&&!still;
  if(f>=0&&!end)rect(ink?'#faf6f0':`rgba(8,6,24,${ULT.dim[f]*.62})`,0,0,VW,VH);
  // the demon king climbs out of the ground behind the plain
  const rise=out(at(t,2.6,4.9)),gone=f>=25?at(t,U0+2.03,U0+2.75):0,H=106;
  if(rise>0&&gone<1){
    const hurt=HITS.find(q=>t>=q&&t<q+.09),y=H-100*rise+Math.sin(t*1.7)*1.2,bx=hurt&&!still?DX+2:DX;g.save();g.beginPath();g.rect(-9,-9,VW+18,H+9);g.clip();
    if(gone){g.beginPath();g.rect(0,0,VW,Math.round(y+100*(1-gone)));g.clip()}
    if(ink)g.drawImage(tinted('fiend','#0a0412'),Math.round(DX-65),Math.round(y));else{pic('fiend',bx-65,y);if(hurt===6.56||hurt===7){g.globalAlpha=still?.2:.4;g.drawImage(tinted('fiend','#ffe8d8'),bx-65,Math.round(y));g.globalAlpha=1}
      const o=at(t,4.6,5.1);if(o>0){const p=.75+.25*Math.sin(t*9);for(const q of[-9,4]){glow(DX+q+2,y+37,6,'255,50,40',.3*o*p);rect('#ff4a3a',DX+q,y+36,6,Math.max(1,2*o));rect('#ffe0b0',DX+q+2,y+36,2,1)}}}
    g.restore();
    for(let i=0;i<30;i++){const u=(t*.35+hash(i))%1,x=DX-62+hash(i*5)*124;rect(['#1a0a24','#5a1b3c','#ef6a2c'][i%3],x+Math.sin(t+i)*3,H-u*50*rise,i%3===2?1:2+i%2,i%3===2?1:2)}
  }
  function soul(i,x,go){const q=ease(at(t,11.5+i*.13,12.9+i*.06)),an=Math.PI*2*i/8+(t-12)*.25,tx=166+Math.cos(an)*32,ty=64+Math.sin(an)*28;
    const X=lerp(x,tx,q),Y=lerp(G-10-go*8,ty,q)-Math.sin(q*3.14)*18;for(let j=1;j<5;j++)rect('rgba(120,190,255,.45)',X-j*3*(1-q),Y+j*2,1,2);glow(X,Y,5,'150,210,255',.35);q>.85?pic('stone',X-3,Y-4):rect('#fff',X-1,Y-1,2,2)}
  // his glare burns down on them; the templar steps out and takes it on a shield of light
  const ray=at(t,5.12,5.22)*(1-at(t,5.72,5.85)),TX=128;
  if(ray>0){for(let i=0;i<=40;i++){const k=i/40,x=lerp(DX-6,TX+7,k),y=lerp(43,G-13,k)+(hash(i+Math.floor(t*30))-.5)*2,w=4*ray+Math.sin(i+t*40);rect('#c8202c',x-1,y-w/2-1,3,w+2);rect('#ff9a5c',x-1,y-w/2,3,w);rect('#fff0d0',x-1,y-.5,3,1.5)}sparks(t,5.2,TX+6,G-13,24,90,['#fff','#ffd98a','#ff7a4a'],.6,60,31)}
  const dome=at(t,5,5.15)*(1-at(t,5.85,6.05));
  if(dome>0){for(let i=0;i<=60;i++){const a=-1.45+i/60*2.5,R=17+(hash(Math.floor(t*20))>.5&&ray?1:0);for(let j=0;j<3;j++)rect(['#fff8dc','#ffd98a','rgba(240,170,70,.5)'][j],TX-6+Math.cos(a)*(R-j),G-9+Math.sin(a)*(R-j),1,1)}glow(TX,G-10,15,'255,214,130',.12*dome)}
  PARTY.forEach(([k,x],i)=>{                                              // companions, then their souls
    const go=at(t,11+i*.13,11.7+i*.13),w=at(t,.4+i*.05,3.4+i*.05),y0=G-(i%2)*4;let px=lerp(x-120,x,w),y=y0,an=k+(w<1?'_walk':'_idle'),fr=loop(t+i*.17,w<1?8:6),lit=.2;
    const act=ACT[k];
    if(act&&t>=act[0]&&t<7.5){const[a0,n,ms,X,l0,l1]=act;lit=.04;                    // [start, frames, ms, where to strike, leap from, leap to]
      const u=t-a0,back=at(t,7.08,7.42);an=k+'_atk';fr=k==='lancer'?loop(u,n,70):once(u,n,ms);
      if(X){const q=at(t,l0,l1);px=lerp(x,X,ease(q));y=y0-(k==='lancer'?0:Math.round(12*Math.sin(q*Math.PI)))}
      if(back>0||(!X&&u>n*ms/1000)){an=k+'_idle';fr=loop(t,6);if(X){px=lerp(X,x,ease(back));y=y0-Math.round(8*Math.sin(back*Math.PI))}}}
    if(k==='templar'&&t>=4.85&&t<6.2){an='templar_block';fr=once(t-4.85,4,90);px=lerp(x,TX-8,out(at(t,4.85,5.05)));y=G;lit=.04}
    if(k==='templar'&&t>=6.2&&t<6.4)px=lerp(TX-8,120,at(t,6.2,6.4));
    if(t>=U0&&t<U0+1.5){lit=0;if(ACT[k]){an=k+'_atk';fr=POSE[k]}}                     // weapons raised while they lend him their strength
    if(go<1)who(an,fr,px,y,ink?{c:'#140e1e'}:{c:go?'#bfe4ff':'#3a1230',over:go||lit,a:1-go*.6});
    if(go>0)soul(i,px,go);
  });
  volley();
  function volley(){
    const fxf=(k,f,x,y)=>g.drawImage(IM[k],f*100,0,100,100,Math.round(x)-50,Math.round(y)-50,100,100);
    if(t>=6.2&&t<6.36){const q=at(t,6.2,6.3),X=lerp(62,DX-6,q),Y=lerp(G-13,40,q);for(let i=0;i<26;i++){const k=i/26;rect(i<8?'#fff':'#9ce4ff',X-i*2.6,Y+i*1.75,3,i<10?2:1)}}      // charged arrow
    if(t>=5.55&&t<6.55)fxf('fx_ice',once(t-5.55,10),DX,62);                                      // ice closes on his chest
    if(t>=6.62&&t<7.02){const q=at(t,6.62,7);fxf('fx_fire',loop(t,4,60),lerp(50,DX,q),lerp(G-16,58,q)-Math.sin(q*3.14)*12)}
    if(t>=7&&t<7.24){fxf('fx_fire',4+once(t-7,3,80),DX,58)}
    if(t>=6.72&&t<7.3)for(const q of[-26,0,26])fxf('fx_holy',once(t-6.72-Math.abs(q)*.003,5,110),DX+q,84);              // pillars of light
    for(const[a,x,y,c]of[[6.3,DX-4,40,['#fff','#9ce4ff']],[6.45,DX+36,G-14,['#fff','#ffb45a','#ef6a2c']],[6.56,DX-6,G-16,['#fff','#e05a5a']],[6.68,DX+14,G-26,['#fff','#ffd98a']],[6.8,DX-24,G-14,['#fff','#ffd98a']],[7,DX,58,['#fff','#ffd070','#ef6a2c']]])sparks(t,a,x,y,26,95,c,.55,150,a*10|0)
  }
  // everyone pours their light into his sword, and it all strikes together
  function lend(){
    const B=ULT.body[f]||[0,0],bx=HX+B[0],by=G-12-B[1];
    PARTY.forEach(([k,x],i)=>{const c=SOULC[i],y=G-16-(i%2)*4,on=at(t,U0+.05+i*.03,U0+.25+i*.03)*(1-at(t,U0+1.15,U0+1.4));
      if(on>0){glow(x,y,6,'255,240,210',.12*on);for(let j=0;j<16;j++){const u=(t*1.7+j/16+i*.13)%1;if(u>on+.05)continue;const X=lerp(x,bx,u),Y=lerp(y,by,u)-Math.sin(u*3.14)*(16+i*3);rect(j%4?c:'#fff',X,Y,2,j%3?1:2)}}
      const z=at(t,U0+1.84,U0+1.98),q=1-at(t,U0+2.15,U0+2.4);if(z>0&&q>0)for(let j=0;j<=30;j++){const k2=j/30;if(k2>z)break;const X=lerp(x,DX,k2),Y=lerp(y,60,k2)-Math.sin(k2*3.14)*(6+i*5);rect(c,X-1,Y-q*1.5,3,Math.max(1,3*q));rect('#fff',X-1,Y,3,1)}});
  }
  const w=at(t,.7,3.5);
  if(f<0)who(w<1?'old_walk':'old_idle',loop(t,w<1?8:6),lerp(-10,HX,w),G,{c:'#3a1230',over:.08});
  else if(!end){drawUlt(f,HX,G);if(!ink)lend()}
  else{const go=at(t,11.5,12.4);if(go<1)who('old_idle',loop(t,6),HX,G,{c:'#bfe4ff',over:go,a:1-go*.6});if(go>0)soul(7,HX,go)}
  if(t>10.2){const k=at(t,10.2,11);g.globalAlpha=k;glow(166,64,24,'90,160,255',.2);pic('seal',158,52+Math.round(Math.sin(t*2)*1.5));g.globalAlpha=1}
  if(t>9.5)for(let i=0;i<40;i++){const u=(t*.12+hash(i*3))%1;rect(['#add8ef','#fff','#f0c060'][i%3],hash(i)*VW+Math.sin(t+i)*5,G-u*116,1,1)}
  g.restore();
  // story-book frame
  [['#0a0510',4],['#c99a4b',1],['#0a0510',1]].reduce((o,[c,w])=>{g.fillStyle=c;g.fillRect(o,o,VW-2*o,w);g.fillRect(o,VH-o-w,VW-2*o,w);g.fillRect(o,o,w,VH-2*o);g.fillRect(VW-o-w,o,w,VH-2*o);return o+w},0);
  for(const[x,y]of[[3,3],[VW-10,3],[3,VH-10],[VW-10,VH-10]]){rect('#0a0510',x,y,7,7);rect('#c99a4b',x+1,y+1,5,5);rect('#7a2a3c',x+2,y+2,3,3)}
  fade(1-at(t,0,1.1));fade(at(t,13.4,14));
}
// ================================================ 2  the cathedral
const CAND=[[74,88],[91,88],[149,88],[166,88]], ALT=[[110,91],[113,88],[116,88],[144,88],[147,88],[150,91],[107,94],[153,94]];
function scene2(t){
  const G=117,s=shake(t,5.3,.5,1.5),s2=shake(t,9.5,.8,3),s3=shake(t,16.6,.5,2.4),cam=Math.round(lerp(4,14,ease(at(t,1,8))));g.save();g.translate(s[0]+s2[0]+s3[0],s[1]+s2[1]+s3[1]);
  const red=Math.round(at(t,6,8.6)*8)/8,broke=t>=16.6,C=130-cam,DXX=172-cam,SX0=112-cam;
  pic('s2',-cam,0);if(red>0){g.globalAlpha=red;pic('s2r',-cam,0);g.globalAlpha=1}
  if(broke){for(let y=-20;y<=20;y++){const w=Math.round(Math.sqrt(400-y*y)*(.62+.3*hash(y*3)));g.fillStyle='#26263e';g.fillRect(C-Math.min(17,w+1),36+y,Math.min(17,w+1)*2,1);g.fillStyle=y<4?'#10143a':'#1c2258';g.fillRect(C-Math.min(16,w),36+y,Math.min(16,w)*2,1)}for(let i=0;i<9;i++)rect('#cfd8ff',C-9+hash(i)*18,24+hash(i+40)*24,1,1)}
  let sx,sy=G;
  const out_=i=>6.2+[0,3,5,1][i%4]*.2+(i>3?.5+(i-4)*.12:0);
  let n=0;for(const[x,y]of CAND){for(const q of[-3,0,3])wick(x+q-cam,y,n);n++}for(const[x,y]of ALT)wick(x-cam,y,n++);
  function wick(x,y,i){if(t<out_(i))flame(x,y,t,x+i);else{const u=t-out_(i);if(u<1.4)for(let j=0;j<3;j++)rect(`rgba(190,190,210,${.5*(1-u/1.4)})`,x+Math.sin(u*5+j)*1.5,y-u*12-j*3,1,2)}}
  // the crystal hangs above the altar
  if(t<9.5){const b=Math.round(Math.sin(t*1.6)*1.5),y0=55+b;glow(C,67+b,17,red>.1?'255,80,60':'150,200,255',.18);pic('seal',C-8,y0);
    const c=at(t,5.3,9.3),P=[[8,1],[6,5],[10,8],[6,11],[9,14],[5,17],[8,22]];if(c>0)for(let i=0;i<Math.ceil(c*6);i++){const[a,b0]=P[i],[a2,b2]=P[i+1];for(let j=0;j<=4;j++)rect(j%3?'#ff3b30':'#ffd0a0',C-8+lerp(a,a2,j/4),y0+lerp(b0,b2,j/4),1,1)}}
  sparks(t,9.5,C,67,46,110,['#e2f2ff','#86b8f0','#355fa8','#ff5040'],1.3,200,4);
  // his shadow fills the wall before he steps out of the smoke
  const dr=at(t,9.9,11.7);
  if(dr>0){g.save();g.beginPath();g.rect(0,0,VW,100);g.clip();{const y=Math.round(100-92*out(dr)),X=DXX-34;g.globalAlpha=.8*dr*(.92+.08*Math.sin(t*3));pic('fiend',X,y);g.globalAlpha=1;if(dr>.7)for(const q of[56,69]){glow(X+q+2,y+37,6,'255,50,40',.3);rect('#ff4a3a',X+q,y+36,6,2);rect('#ffe0b0',X+q+2,y+36,2,1)}}g.restore()}
  // the eight spirit stones were sealed around him: they spill out when the crystal breaks
  const arm=t>14.3,back=at(t,9.6,10.7);sx=lerp(SX0+4*ease(at(t,7,7.7)),SX0-14,back);
  const tipx=sx+(arm?10:7),tipy=G-(arm?15:9);
  const stones=front=>{if(t<9.5)return;for(let i=0;i<8;i++){
    const a=i/8*6.283+t*(arm?1.6:.5),q=out(at(t,9.5,10.4)),z=ease(at(t,14.4,15.5)),fl=at(t,16.04+i*.07,16.6+i*.07);if(fl>=1)continue;
    let X=lerp(C+Math.cos(a)*30*q,tipx-4+Math.cos(a)*17,z),Y=lerp(62+Math.sin(a)*9*q+Math.sin(t*2+i)*1.5,G-9+Math.sin(a)*8,z);if((Math.sin(a)>0)!==front&&fl===0)continue;
    if(fl>0){const X0=X,Y0=Y,k=ease(fl);for(let j=1;j<12;j++){const e=Math.max(0,k-j*.04);rect(j<4?'#e8f8ff':'#54a5f4',lerp(X0,C,e),lerp(Y0,36,e)-Math.sin(e*3.14)*(i-3.5)*3,2-(j>6),2-(j>6))}X=lerp(X0,C,k);Y=lerp(Y0,36,k)-Math.sin(k*3.14)*(i-3.5)*3}
    glow(X,Y,3+z*2,'120,190,255',.16+.2*z);pic('stone',X-3,Y-4)}};
  let sf=t<5.5?(Math.sin(t*2)>.5?1:0):t<6.3?2:t<7?3+loop(t,6):t<7.7?9+loop(t,8,90):t<9.6?3+loop(t,6,130):back<1?16-loop(t,8,75):arm?(t>17.35?2:17+(t<14.7?once(t-14.3,3,130):2+loop(t,4,110))):3+loop(t,6,130);
  stones(false);
  if(t<18.4){shadow(sx,G,7);const hop=t>5.35&&t<5.6?-2:0;who('saint',sf,sx,G+hop,{c:red>.3?'#5a1030':'#1c2058',over:arm?.02:red>.3?.13:.08})}
  if(arm&&t<17.3){const p=at(t,14.4,15.6);glow(tipx,tipy,9+p*14,'150,210,255',.13);star(Math.round(tipx),Math.round(tipy),3+Math.round(p*3+Math.sin(t*14)));for(let i=0;i<26;i++){const a=i/26*6.283;rect(i%2?'#add8ef':'#5f9fe8',sx+Math.cos(a+t)*(15*p+3),G+Math.sin(a+t)*(4*p+1),1,1)}for(let i=0;i<12;i++){const u=(t*.9+hash(i))%1;rect('#d8f0ff',sx-14+hash(i*3)*28,G-u*34,1,2)}}
  stones(true);
  if(dr>0){const y=G-1-3*Math.sin(t*2),sw=t>16.9;g.save();g.beginPath();g.rect(0,0,VW,G+3);g.clip();
    glow(DXX,G-14,26*dr,'255,40,40',.26);const sm=t<12.4?46:18;for(let i=0;i<sm;i++){const u=(t*.4+hash(i))%1,w=12+16*(1-u);rect(['#1c0814','#3a0c1c','#6a1626'][i%3],DXX+(hash(i*9)-.5)*2*w,G-u*50*dr,1+i%3,1+i%2)}
    who(sw?'demon_Attack01':'demon_Idle',sw?once(t-16.9,9,130):loop(t,6,120),DXX,y+30*(1-out(dr)),{flip:1,c:'#160509',over:1-dr});g.restore()}
  sparks(t,16.6,C,36,70,92,['#6fa8e8','#e8b04e','#c94f5e','#5aa58a','#fff'],1.7,170,9);
  if(t>16.6){glow(C,36,24,'190,220,255',.14);for(let i=0;i<8;i++){const u=at(t,16.62+i*.07,17.5+i*.07);if(u>0&&u<1)rect('#fff',C+(i-3.5)*2.4*u*2,36-u*17,1,1)}}
  for(let i=0;i<22;i++){const u=(t*.05+hash(i))%1;rect('rgba(210,222,255,.45)',C-30+hash(i*3)*60+u*8,40+u*80,1,1)}      // dust in the moonlight
  g.restore();
  flash(t,16.6,.35,'220,240,255',.8);
  if(t>17.2){const r=lerp(160,0,ease(at(t,17.2,18.4)));g.fillStyle='#05030a';for(let y=0;y<VH;y++){const d=y-(G-10),w=Math.abs(d)<r?Math.sqrt(r*r-d*d):0;g.fillRect(0,y,Math.max(0,Math.round(sx-w)),1);g.fillRect(Math.round(sx+w),y,VW,1)}}
  fade(1-at(t,0,1.4));
}
// ================================================ 3  the falling star
function scene3(t){
  const d=Math.round(ease(at(t,2.8,6.4))*12)/12,lay=(k,x)=>{pic(k+'n',x,0);if(d>0){g.globalAlpha=d;pic(k+'d',x,0);g.globalAlpha=1}};
  lay('sky',0);
  for(let i=0;i<80;i++){const x=hash(i)*VW,y=hash(i+300)*84;if(d<.8&&hash(Math.floor(t*4)+i)>.12&&!(x>24&&x<48&&y>10&&y<34))rect(`rgba(255,255,255,${(1-d)*(.4+.6*hash(i+9))})`,x,y,i%11?1:2,i%11?1:2)}
  lay('m1',-t*13);lay('m2',-t*31);
  const k=at(t,.2,6.9),X=lerp(-20,172,out(k)*.6+k*.4),Y=20+k*40+Math.sin(t*3)*2;
  for(let i=1;i<64;i++){const x=X-i*2.4,y=Y-i*.6+Math.sin(i*.5+t*9)*(i>25?1.2:.4),w=Math.max(1,3-i/18);rect(i<10?'#ffffff':i<26?'#add8ef':i<44?'#54a5f4':'rgba(98,96,190,.7)',x,y-w/2,3,w);if(i%5===0)rect('#e8f8ff',x-hash(i+Math.floor(t*20))*9,y+(hash(i*2+Math.floor(t*20))-.5)*12,1,1)}
  glow(X,Y,20,'130,200,255',.26);glow(X,Y,8,'220,245,255',.5);pic('stone',X-3,Y-4);star(Math.round(X),Math.round(Y),6+Math.floor(Math.sin(t*20)*2));
  lay('m3',-t*71);
  fade(1-at(t,0,.5));const w=at(t,6.5,7);if(w>0)rect(`rgba(255,244,220,${w})`,0,0,VW,VH);
}
// ================================================ 4  morning in town
function scene4(t){
  const cam=Math.round(lerp(0,142,ease(at(t,1.4,6.6)))),G=121,B=109,HIT=7,s=shake(t,HIT,.55,3),SX=264;
  g.save();g.translate(s[0],s[1]);pic('s4',-cam,0);
  for(const[x,y,n]of[[202,28,10],[45,32,6],[93,40,6],[147,32,6],[411,31,6]])for(let i=0;i<n;i++){const u=(t*.16+i/n)%1;rect(`rgba(235,232,232,${.42*(1-u)})`,x-cam+Math.sin(u*6+i)*2+u*12,y-u*26,2+u*4,2+u*3)}   // chimneys
  fire(187-cam,96,8,8,t);
  for(const[a,b]of[[60,.8],[130,1.1],[300,.6]]){const x=a+t*14*b-cam,y=18+Math.sin(t*2+a)*3+a%14,w=Math.floor(t*6+a)%2;rect('#4a5568',x-2,y-w,2,1);rect('#4a5568',x+1,y-w,2,1);rect('#4a5568',x,y,1,1)}
  const hop=i=>{const u=t-HIT-.05-i*.05;return u>0&&u<.4?-Math.round(7*Math.sin(u/.4*3.14)):0};
  const wave=t>.7&&t<3.7;who(wave?'villager_act':'villager_idle',wave?loop(t-.7,10,95):loop(t,6),98-cam,B+hop(0),{flip:1});
  who('woman_idle',loop(t+.3,6),330-cam,B+hop(1),{flip:1});
  const forge=t<HIT;who(forge?'smith_act':'smith_idle',forge?loop(t,8,105):loop(t,6),214-cam,B+hop(2));
  const coin=t<HIT;who(coin?'merchant_act':'merchant_idle',coin?loop(t,11,92):loop(t,6),295-cam,B+2+hop(3),{flip:t>HIT});
  // hero
  let x=lerp(28,232,at(t,.2,6.6)),k='sw_walk',f=loop(t,8);
  if(t>6.6){k='sw_idle';f=loop(t,6)}
  if(t>HIT&&t<HIT+.6){k='sw_hurt';f=4;x=232-out(at(t,HIT,HIT+.4))*13}else if(t>=HIT+.6){const w=at(t,HIT+1.5,HIT+2.5);x=lerp(219,249,w);if(w>0&&w<1){k='sw_walk';f=loop(t,8)}}
  const got=t>HIT+3;
  if(t>HIT){const c=SX-cam;for(const[a,y,w,q]of[[-10,0,21,'#8a6e52'],[-8,1,17,'#5a4030'],[-6,2,13,'#3e2a22'],[-12,-1,6,'#d8c4a4'],[7,-1,6,'#d8c4a4'],[-4,-2,4,'#c8b090'],[-15,2,3,'#c8b090'],[13,2,3,'#c8b090']])rect(q,c+a,G+y,w,1+(w<7));
    if(!got){stone(c,G-3+(t<HIT+.8?0:Math.sin(t*3)),t,9);for(let i=0;i<4;i++){const u=(t*.8+i/4)%1;rect(`rgba(230,240,255,${.6*(1-u)})`,c-4+i*3,G-7-u*16,1,2)}}}
  who(k,f,x-cam,G);
  if(got){const u=out(at(t,HIT+3,HIT+3.4));for(let i=0;i<12;i++){const a=i/12*6.283+t*.6;for(let r=8;r<16;r+=2)rect('rgba(170,220,255,.5)',x-cam+Math.cos(a)*r,G-29+Math.sin(a)*r,1,1)}stone(x-cam,lerp(G-5,G-29,u),t,9)}
  if(t>HIT-.55&&t<HIT){const q=at(t,HIT-.55,HIT)**1.5;for(let i=0;i<24;i++){const r=Math.max(0,q-i*.028),X=lerp(-20,SX-cam,r),Y=lerp(-40,G-3,r);rect(i<5?'#fff':i<13?'#add8ef':'#54a5f4',X,Y,Math.max(1,4-i/6),Math.max(1,4-i/6))}glow(lerp(-20,SX-cam,q),lerp(-40,G-3,q),12,'170,220,255',.4)}
  sparks(t,HIT,SX-cam,G-3,46,95,['#d9bd8c','#8a6a44','#add8ef','#fff'],1.1,220,3);
  if(t>HIT&&t<HIT+.5){const r=out(at(t,HIT,HIT+.5))*56;for(let i=0;i<90;i++){const a=i/90*6.283;rect('#fff8e0',SX-cam+Math.cos(a)*r,G+Math.sin(a)*r*.2,2,1)}}
  pic('f_town',-40-cam*.28,79);
  g.restore();flash(t,HIT,.4,'220,240,255',.85);
  const w=1-at(t,0,.7);if(w>0)rect(`rgba(255,244,220,${w})`,0,0,VW,VH);fade(at(t,13.4,14));
}
// ================================================ 5  the guild
function scene5(t){
  const DO=10.2,s=shake(t,DO,.5,2),cam=Math.round(t<9.7?lerp(0,78,ease(at(t,.5,3.4))):lerp(78,0,ease(at(t,9.7,10.35)))),G=118,open=out(at(t,DO,DO+.18));
  g.save();g.translate(s[0],s[1]);pic('s5',-cam,0);
  if(open>0){rect('#2a1814',8-cam,69,24,29);rect('#cfe6ee',9-cam,72,22,8);rect('#ffe9b8',9-cam,66,22,8);rect('#9cc08a',9-cam,80,22,6);rect('#e2c794',9-cam,86,22,12);rect('#70432a',9-cam,66,3,32);rect('#8a5636',28-cam,66,3,32);
    g.fillStyle=`rgba(255,238,196,${.24*open})`;g.beginPath();g.moveTo(12-cam,72);g.lineTo(28-cam,72);g.lineTo(96-cam,VH);g.lineTo(14-cam,VH);g.fill()}
  fire(53-cam,95,14,11+Math.sin(t*3),t);glow(60-cam,92,20,'255,140,60',.07);
  for(let i=0;i<16;i++){const u=(t*.04+hash(i))%1;rect('rgba(255,236,190,.5)',136+hash(i*3)*62+u*10-cam,30+u*86,1,1)}
  for(const x of[82,216]){const sw=Math.round(Math.sin(t*1.2+x)*.8),q=x-cam+sw;pic('lamp',q,0);[[2,13],[9,14],[19,18],[29,14],[36,13]].forEach(([a,b],i)=>{flame(q+a,b-1,t,i+x);glow(q+a,b-2,5,'255,180,90',.08)})}
  const L=t>DO+.15;                                                       // everybody looks at the door
  who('veteran_idle',loop(t+.2,6,140),92-cam,105);pic('table',78-cam,95);
  who('elf_idle',loop(t,6),124-cam,106,{flip:L});pic('table',112-cam,99);
  who('witch_idle',loop(t+.4,6),156-cam,105,{flip:L});
  const rk=t>4.4&&t<6.2?7:(t%3.1)>2.95?6:loop(t,6,130),CX=222;
  who('recep',rk,CX+26-cam,101,{flip:1});pic('counter',CX-cam,99);
  rect('#f3e6c4',CX+7-cam,98,7,2);rect('#9a8468',CX+8-cam,98,4,1);rect('#2f4a78',CX+44-cam,96,2,3);rect('#f0d890',CX+45-cam,92,1,4);for(let i=0;i<4;i++)rect(['#a8423c','#3a5c98','#4f7a52','#b88a44'][i],CX+52-cam,98-i,7-i%2,1);
  const go=at(t,14.9,16.8);let x=lerp(30,206,at(t,.3,3.4)),k=t<3.4?'sw_walk':'sw_idle';if(go>0){x=lerp(206,20,go);k='sw_walk'}
  const so=at(t,DO+.1,DO+1.3);if(so>0){const kneel=t>DO+1.5;who(so<1?'guard_walk':'guard_death',so<1?loop(t,8,90):kneel?1:0,lerp(20,60,out(so)),G-1);if(kneel)for(let i=0;i<2;i++){const u=(t*1.4+i*.5)%1;rect('#8fd0ff',65+i*4,G-19-u*5,1,2)}}
  if(go<1)who(k,loop(t,k==='sw_walk'?8:6,go>0?70:100),x-cam,G,{flip:L});
  if(L&&t<DO+1)rect('#ffd98a',205-cam,G-29,2,5),rect('#ffd98a',205-cam,G-23,2,2);
  g.restore();
  // F badge
  const b=at(t,5.4,5.75),bo=at(t,9,9.4);if(b>0&&bo<1){g.globalAlpha=1-bo;rect('rgba(12,6,14,.5)',0,0,VW,VH);const y=lerp(-64,16,out(b))+(t>5.75&&t<5.9?-2:0);
    for(let i=0;i<16;i++){const a=i/16*6.283+t*.35;g.fillStyle=i%2?'rgba(255,210,130,.17)':'rgba(255,210,130,.07)';g.beginPath();g.moveTo(120,y+30);g.lineTo(120+Math.cos(a)*120,y+30+Math.sin(a)*120);g.lineTo(120+Math.cos(a+.2)*120,y+30+Math.sin(a+.2)*120);g.fill()}
    pic('badge',94,y);const q=(t-6)%1.6;if(q>0&&q<.5)star(132-Math.round(q*60),Math.round(y+12+q*50),4,'#fff','#ffe6b8');g.globalAlpha=1}
  sparks(t,5.75,120,46,30,95,['#ffe6b8','#f0c060','#fff'],.8,120,5);
  flash(t,DO,.25,'255,240,210',.6);fade(1-at(t,0,.6));fade(at(t,16.5,17));
}
// ================================================ 6  the gate, and the title
const GOB=[[176,0],[202,.12],[228,.05]];
function scene6(t){
  const cam=Math.round(lerp(8,34,ease(at(t,.4,3)))),G=121,HX=112,LP=8.4,CUT=9.15,TI=11.2,s=shake(t,CUT,.6,3),s2=shake(t,TI,.6,4),s3=shake(t,7.7,.4,1.5);
  g.save();g.translate(s[0]+s2[0]+s3[0],s[1]+s2[1]+s3[1]);pic('s6',-cam,0);
  for(let i=0;i<20;i++){const u=(t*.14+hash(i))%1;rect(`rgba(60,50,64,${.42*(1-u)})`,208-cam+Math.sin(u*5+i)*4+u*18,88-u*66,2+u*6,2+u*5)}
  fire(199-cam,95,20,12,t);for(const x of[44,81]){flame(x-cam,75,t,x,1.6);glow(x-cam,74,8,'255,170,80',.1)}
  for(let i=0;i<14;i++){const u=(t*.2+hash(i*3))%1;rect(i%2?'#ffb45a':'#ef6a2c',200+hash(i)*18-cam+Math.sin(u*9+i)*4,88-u*60,1,1)}
  const dim=Math.min(at(t,4.5,5),1-at(t,CUT+.1,CUT+.5))*.6;if(dim>0)rect(`rgba(10,10,38,${dim})`,0,0,VW,VH);
  GOB.forEach(([gx0,o],i)=>{
    const gx=gx0-18;let x=lerp(gx+110,gx,out(at(t,.3+o,2.5+o))),k=t<2.5+o?'orc_walk':'orc_idle',f=loop(t+o,k==='orc_walk'?8:6),y=G+(i-1)*3,op={flip:1};
    if(t>=LP&&t<CUT){const u=t-LP-o*.6;k='orc_leap';f=clamp(Math.floor(u*1000/75),0,7);x=lerp(gx,HX+20+i*13,ease(at(u,.25,.75)));y-=Math.round(26*Math.sin(at(u,.22,.95)*3.14))+i*4}
    if(t>=CUT){const u=t-CUT;x=HX+20+i*13+u*(200+i*60);y=G-24-i*4-u*130+u*u*180;k='orc_hurt';f=1+loop(t,2,80);if(x>VW+60)return}
    if(t>2.7&&t<4.4)y-=Math.abs(Math.round(3*Math.sin(t*12+i)));
    who(k,f,x,y,op)});
  // hero
  let x=lerp(46,HX,at(t,.3,2.5)),k=t<2.5?'sw_walk':'sw_idle',f=loop(t,t<2.5?8:6);
  if(t>2.9&&t<4.5)x-=Math.round(at(t,2.9,3.3)*6);if(t>=4.5)x=HX-6;
  // The first stone answers the recruit. Light follows the blade, then breaks into sparks.
  if(t>4.4&&t<7.7){
    const lift=out(at(t,4.4,5.15)),draw=ease(at(t,6.7,7.7)),
      sx=x+5+draw*9,sy=G-16-16*lift+Math.sin(t*4)+25*draw;
    for(let j=0;j<14;j++){
      const a=j*2.4+t*2.7,r=(9+j%5)*lift*(1-draw);
      rect(j%3?'#8fd0ff':'#fff',sx+Math.cos(a)*r,sy+Math.sin(a)*r,1,j%3?1:2)
    }
    stone(sx,sy,t,7+lift*4+draw*4);
  }
  if(t>7.7&&t<CUT)for(let i=0;i<22;i++){const u=(t*1.8+hash(i))%1;rect(i%3?'#54a5f4':'#e8f8ff',x-10+hash(i*5)*20,G-u*36,1,2+i%3)}
  if(t>=8.55&&t<CUT){k='sw_whirl';f=clamp(Math.floor((t-8.55)*1000/150),0,3)}
  else if(t>=CUT&&t<CUT+1.35){k='sw_whirl';const ms=[70,55,55,55,55,60,60,70,170,70,120,130,140];let u=(t-CUT)*1000;f=0;while(f<12&&u>=ms[f])u-=ms[f++];f+=4}
  who(k,f,x,G);
  sparks(t,7.7,x+14,G-7,34,95,['#fff','#add8ef','#54a5f4'],.8,0,6);sparks(t,CUT,HX+26,G-20,60,150,['#fff','#ffd98a','#add8ef','#ef8a3c'],.9,170,7);
  if(t>=CUT&&t<CUT+.16){for(const[a,w]of[[-.32,4],[.2,2]]){g.save();g.translate(HX+34,G-22);g.rotate(a);rect('#fff',-200,-w/2,400,w);rect('#add8ef',-200,w/2,400,1);g.restore()}}
  pic('f_gate',-20-cam*.7,79);
  // title
  const d=at(t,TI-.5,TI);if(d>0){rect(`rgba(14,8,26,${.55*d})`,0,0,VW,VH);
    const y=lerp(-90,16,d**2.2)-(t>TI&&t<TI+.12?3:0);
    if(t>TI){glow(120,48,64,'255,190,90',.08);for(let i=0;i<14;i++){const a=i/14*6.283+t*.12;g.fillStyle='rgba(255,215,140,.08)';g.beginPath();g.moveTo(120,48);g.lineTo(120+Math.cos(a)*170,48+Math.sin(a)*170);g.lineTo(120+Math.cos(a+.2)*170,48+Math.sin(a+.2)*170);g.fill()}}
    pic('title',6,y);who('sw_idle',loop(t,6),x,G);
    if(t>TI){const q=(t-TI-.5)%2.6;if(q>0&&q<.7)star(Math.round(20+q*280),Math.round(y+18+Math.sin(q*5)*8),5,'#fff','#ffe6a0');for(let i=0;i<34;i++){const u=(t*.13+hash(i*3))%1;rect(['#ffd98a','#fff','#f0a040'][i%3],hash(i)*VW+Math.sin(t+i)*6,VH-u*VH,1,1)}}}
  sparks(t,TI,120,64,80,130,['#fff','#ffd98a','#f0a040','#c94f4a'],1.2,130,8);
  g.restore();flash(t,CUT,.3,'255,255,255',.9);flash(t,TI,.4,'255,240,200',.8);fade(1-at(t,0,.5));
}
const SCENES=[[0,14,'百年前',scene1],[14,33,'圣堂之夜',scene2],[33,40,'流星',scene3],[40,54,'清晨小镇',scene4],[54,71,'冒险家协会',scene5],[71,88,'镇口',scene6]];
const END=88;
// close-ups: the camera cuts in to twice the size. [from, to, centre x, centre y, drift x]
const CLOSE=[[3.4,4.8,66,104,14],[21.1,23.45,104,98,4],[26.3,28.15,152,98,-4],[28.15,29.75,92,98,2],[50,53.7,120,100,-8],[56.9,59.35,152,96,6],[64.9,67.45,66,98,4],[67.45,69.1,206,100,-4],[73.6,75.5,180,100,-4],[75.8,78.75,111,100,4]];
function paint(t){t=clamp(t,0,END-.001);const s=SCENES.find(q=>t>=q[0]&&t<q[1]);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;rect('#05030a',0,0,VW,VH);s[3](t-s[0]);const c=CLOSE.find(q=>t>=q[0]&&t<q[1]);if(c){const k=at(t,c[0],c[1]);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.drawImage(cv,Math.round(clamp(c[2]+c[4]*k-60,0,120)*2)/2,clamp(c[3]-34,0,67),120,67.5,0,0,VW,VH)}}
