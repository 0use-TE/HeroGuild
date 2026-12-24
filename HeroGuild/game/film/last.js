// ================================================ the end of the first chapter. Same tools as the opening, but the picture runs from 0 to 320 and 0 to 180
const LAST=42, TEASE=34, LAST_LINES=[
 [1,3.6,'','','王冠裂开了。'],[4.4,7,'英灵·弓箭手','archer','……天亮了？我这一觉，睡了多久？'],[7.2,9.4,'英灵·士兵','soldier','一百年。欢迎回来，老朋友。'],
 [11,14.2,'哥布林','orc','跑啊！回山里去！再也不下来了！'],
 [16.2,18.6,'农夫','villager','粮车！粮车回来了！'],[18.8,21.4,'见习剑士','sw','都在这儿了，一袋也没少！……应该吧。'],
 [25.4,29.4,'？？？','','……有人在那儿吗？'],
 [30.9,34,'','','第一章　绿叶平原　完'],[35.4,42,'','','第二章　迷雾森林\n敬请期待']];
FACE.archer=['archer_idle',0];
const tile=(k,x,y=0)=>{const i=IMG[k],w=i.width;for(let X=-(((Math.round(x)%w)+w)%w);X<320;X+=w)g.drawImage(i,X,y)};
const beast=(k,f,x,y,flip)=>{g.save();g.translate(Math.round(x),Math.round(y));if(flip)g.scale(-1,1);g.drawImage(IMG[k],f*200,0,200,200,-100,-112,200,200);g.restore()};
/** the crown lies on the ground, splits, and the stone comes out of it: black, then clear */
function crownIt(x,y,t){const o=ease(at(t,1.4,2)),d=Math.round(o*5);for(const s of[-1,1]){g.save();g.translate(Math.round(x+s*d),Math.round(y+(o>0?1:0)));if(s>0)g.scale(-1,1);rect('#1a0c10',-9,-9,10,10);rect('#c8923c',-8,-4,8,4);rect('#f0c860',-8,-4,8,1);for(const[a,h]of[[-8,4],[-4,3],[-1,4]])rect('#f0c860',a,-4-h,2,h);rect('#7a4c24',-8,-1,8,1);g.restore()}}
function last1(t){tile('bg_den_0',0);tile('bg_den_1',40);tile('bg_den_2',90);tile('bg_den_3',160);const cam=70,Y=-20,G=148;g.drawImage(IMG.room_goblin,-cam,Y);
  for(const[lx,ly]of[[140,162],[320,162]])fire(lx-cam-9,ly+Y+4,19,17,t+lx);
  const dawn=at(t,3,9);if(dawn>0)full(`rgba(90,140,220,${dawn*.16})`);
  shadow(96,G,10);beast(t<5.4?'gking_death':'gking_idle',t<5.4?3:loop(t,6),96,G+1,false);shadow(222,G);who('sw_idle',loop(t,6),222,G+1,{flip:true});
  const g1=at(t,3.6,4.6),gs=at(t,6.2,7);crownIt(150,G+1,t);sparks(t,1.4,150,G-4,26,80,['#fff2b8','#ffc850','#b45cf0'],.8,160,3);
  if(t>1.6){const r=out(at(t,1.6,3.4)),y=G-6-r*34,x=150,clear=at(t,2.4,3.4);if(g1<1){glow(x,y,8+Math.sin(t*6),clear>.5?'110,190,255':'150,70,220',.3);pic('stone',x-3,y-4);if(clear<1){g.globalAlpha=1-clear;g.drawImage(tinted('stone','#2a1040'),Math.round(x-3),Math.round(y-4));g.globalAlpha=1}for(let i=0;i<12;i++){const u=(t*.9+i/12)%1;rect(clear<.6?'#6c2ca8':'#8fd0ff',x+Math.sin(i*5+t*2)*u*16,y+u*-22,1,2)}}}
  if(g1>0){flashSoul(150,G-14,g1);who('archer_idle',loop(t,6,120),150,G-1+Math.sin(t*2.4)*1.5,{flip:t>6,c:'#8fd0ff',over:.62-.2*at(t,5,7),a:.9*g1})}
  if(gs>0){flashSoul(184,G-14,gs);who('soldier_idle',loop(t,6,130),184,G-1+Math.sin(t*2.6+1)*1.5,{flip:true,c:'#8fd0ff',over:.6,a:.85*gs})}
  flash(t,1.4,.35,'240,216,255',.9);fade(1-at(t,0,.7));fade(at(t,9.5,10.2))}
const flashSoul=(x,y,k)=>{if(k>=1)return;glow(x,y,20*(1-k)+4,'160,220,255',.4*(1-k));for(let i=0;i<14;i++){const a=i*.45,r=26*(1-k);rect('#d8f4ff',x+Math.cos(a)*r,y+Math.sin(a)*r,1,1)}};
/** morning. A whole camp running for the hills, the king last of all, holding up what he has instead of trousers */
function last2(t){const cam=t*16;tile('bg_farm_0',0);tile('bg_farm_1',cam*.2);tile('bg_farm_2',cam*.5);const G=150;rect('#4e2f28',0,G,320,30);rect('#3a2220',0,G+9,320,21);for(let i=0;i<322;i++){const x=i+(Math.round(cam)%2);rect(i%3?'#7d9f4b':'#a6c05c',i,G-1-(hash(i+Math.round(cam))*3|0),1,4)}
  for(let i=0;i<9;i++){const x=-30+t*78-i*23+Math.sin(i*4)*7;if(x<-30||x>350)continue;shadow(x,G+1);who('orc_walk',loop(t*1.7+i*.13,8),x,G+1-Math.abs(Math.sin(t*13+i))*3);if((t*8+i|0)%3===0)rect('#d6b088',x-9-hash(i)*5,G-2,2,2)}
  const x=-96+t*74;shadow(x,G+2,10);beast('gking_walk',loop(t*1.6,8),x,G+2,false);tile('fg_farm',cam*1.4);fade(1-at(t,0,.5));fade(at(t,4.4,5))}
/** Market sprites are 100px cells. Idle and celebration strips have different lengths. */
function marketActor(name,action,time,x,ground,jump=0,flip=false){
  const key='market_'+name+'_'+action;
  shadow(x,ground+1);
  who(key,loop(time,IM[key].width/100,flip?100:110),x,ground-jump,{flip});
}
function grainCart(x,y,travel){
  // A 7px radius wheel advances one sixth of a turn per spoke. Negative for leftward travel.
  const n=Math.round(travel*24/(7*Math.PI)),frame=((n%8)+8)%8;
  shadow(x+43,y+1,24);
  pic('graincart',x,y-48);
  for(const axle of [27,59]){
    g.drawImage(IM.cartwheel,frame*15,0,15,15,x+axle-7,y-14,15,15);
  }
}
/** the market street, everybody out */
function last3(t){
  // One arrival curve for the convoy and camera. The crowd stays planted on the street.
  const arrival=ease(at(t,.3,2.8)),G=140;
  const hx=Math.round(lerp(350,196,arrival)),action=arrival<1?'walk':'idle';
  const offset=Math.round(10*(1-arrival));
  g.drawImage(IM.town,-60-offset,0);
  for(const[k,x,o]of[['villager',83,0],['woman',115,.4],['merchant',52,.8],['smith',22,.2]]){
    const cheer=t>1.6,jump=cheer?Math.abs(Math.round(3*Math.sin(t*7+o*5))):0;
    marketActor(k,cheer&&k!=='smith'?'act':'idle',t+o,x-offset,G,jump);
  }
  grainCart(hx+3,G,hx-196+offset);
  marketActor('sw',action,t,hx,G,0,true);
  marketActor('guard',action,t,hx+92,G,0,true);
  for(let i=0;i<26;i++){const u=(t*.22+hash(i))%1;if(t>1.6)rect(['#f0c060','#fff','#c65c4c','#8fd0ff'][i%4],hash(i*3)*320+Math.sin(t*2+i)*6,u*150,2,1+i%2)}fade(1-at(t,0,.5));fade(at(t,6.6,7.3))}
/** somewhere below: eight places in a ring, two of them lit */
function last4(t){full('#07040e');const D=160,H=132,wake=at(t,1,2.2);for(let i=0;i<8;i++){const a=i/8*6.283-1.57+t*.05,x=D+Math.cos(a)*118,y=74+Math.sin(a)*52,on=i<2;if(on){stone(x,y,t+i,9)}else{glow(x,y,4,'60,40,90',.35);g.globalAlpha=.5;g.drawImage(tinted('stone','#3a2a54'),Math.round(x-3),Math.round(y-4));g.globalAlpha=1}}
  const y=lerp(44,24,out(at(t,.4,3)))+Math.sin(t*1.6)*1.4;g.globalAlpha=.35+.65*wake;pic('fiend',D-65,y);g.globalAlpha=1;for(let i=0;i<34;i++){const u=(t*.3+hash(i))%1;rect(['#1a0a24','#5a1b3c','#b45cf0'][i%3],D-70+hash(i*5)*140+Math.sin(t+i)*3,150-u*70,i%3===2?1:2,i%3===2?1:2)}
  if(wake>0)for(const q of[-9,4]){const p=.75+.25*Math.sin(t*9);glow(D+q+2,y+37,7,'255,50,40',.35*wake*p);rect('#ff4a3a',D+q,y+36,6,Math.max(1,2*wake));rect('#ffe0b0',D+q+2,y+36,2,1)}
  rect('#07040e',0,150,320,30);fade(1-at(t,0,.8));fade(at(t,6.8,7.6))}
function last5(t,lit=2){full('#05030a');const k=at(t,.2,1.2);for(let i=0;i<8;i++){const on=i<lit,x=110+i*14.5,y=78;g.globalAlpha=k;if(on)stone(x,y,t+i,6);else g.drawImage(tinted('stone','#2c2440'),Math.round(x-3),y-4);g.globalAlpha=1}const w=Math.round(100*ease(k));rect('#7a4c24',160-w,96,w*2,1);rect('#e6bf5c',160-w,97,w*2,1);rect('#7a4c24',160-w,98,w*2,1)}
/** what comes next: firs in the fog, row behind row, and far in among them the light of a third stone. Something else in there has eyes */
const fir=(c,x,b,h)=>{for(let k=0;k<4;k++){const y=b-h+k*h*.2,l=h*.3;for(let j=0;j<l;j+=2)rect(c,Math.round(x-(j*.34+k*1.6)-1),Math.round(y+j),Math.round((j*.34+k*1.6)*2+3),2)}rect(c,Math.round(x-1),Math.round(b-h*.2),3,Math.ceil(h*.2)+1)};
function last6(t){full('#16262e');[['#1b2f38',0,44],['#213a44',44,34],['#284853',78,30]].forEach(([c,y,h])=>rect(c,0,y,320,h+60));glow(230,40,30,'200,226,226',.12);glow(230,40,13,'226,240,232',.5);
  const row=(c,n,b,h,v,s)=>{const d=t*v;for(let i=0;i<n;i++){const w=320+60,x=(((i*w/n+hash(i+s)*14-d)%w)+w)%w-30;fir(c,x,b+hash(i*3+s)*5,h*(.75+hash(i+s*2)*.5))}rect(c,0,b+3,320,180-b)},mist=(y,a,v)=>{for(let i=0;i<7;i++){const x=(((i*71+t*v)%440)+440)%440-60,w=70+hash(i+y)*50;g.fillStyle=`rgba(168,196,196,${a})`;g.fillRect(Math.round(x),y+(i%3)*3,Math.round(w),5);g.fillRect(Math.round(x+9),y+(i%3)*3-3,Math.round(w-24),3)}};
  row('#2c4e58',15,128,62,2,3);mist(116,.12,5);row('#1f3a44',11,146,84,4,11);mist(138,.12,-7);
  row('#10222b',8,168,112,7,23);mist(160,.1,11);const p=.7+.3*Math.sin(t*2);glow(232,134,24,'110,200,255',.26*p);stone(232,133+Math.sin(t*1.7)*1.5,t,8);
  const e=at(t,3.4,3.8)*(1-at(t,6.2,6.5))*(t%2.3>.12?1:0);if(e>0)for(const x of[60,67]){glow(x+1,137,5,'255,210,90',.3*e);rect('#ffd860',x,136,3,2);rect('#6a3a10',x+1,136,1,2)}
  rect('#0a161c',0,172,320,8);rect('rgba(5,3,10,.42)',0,44,320,62);fade(1-at(t,0,1.1))}
const LASTS=[[0,10.2,last1],[10.2,15.2,last2],[15.2,22.6,last3],[22.6,30.4,last4],[30.4,TEASE,last5],[TEASE,LAST,last6]];
function paintLast(t,L=LASTS){t=clamp(t,0,L.at(-1)[1]-.001);const s=L.find(q=>t>=q[0]&&t<q[1]);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;full('#05030a');s[2](t-s[0]);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1}
