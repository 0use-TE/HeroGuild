
// ================================================ the end of the second chapter: the crown lets go of the bear, the fog leaves the forest, and there is something behind it
const FOG_LAST=33,FOG_TEASE=25,FOG_LINES=[
 [1,3.4,'','','王冠裂开了。'],[4.2,6.8,'见习剑士','sw','又亮了一颗！'],
 [8.2,10.4,'农夫','villager','雾散了！我认得路了！'],[11,13.6,'熊人','bear','树枝随便捡。树，不许碰。'],
 [15.4,20,'','','雾的后面，露出了一座古墓。'],
 [21.5,25,'','','第二章　迷雾森林　完'],[26.4,33,'','','第三章　亡者古墓\n敬请期待']];
FACE.bear=['bear_idle',0,40,38,1];
const veil=(k,y,v,t,a)=>{const i=IMG[k],w=i.width,x=(((t*v)%w)+w)%w;g.globalAlpha=a;for(let X=-x;X<320;X+=w)g.drawImage(i,Math.round(X),y);g.globalAlpha=1};
const wood=(t,x)=>{tile(`bg_${t}_0`,0);tile(`bg_${t}_1`,x*.2,-40);tile(`bg_${t}_2`,x*.5,-40)};
function fog1(t){wood('root',30);const cam=80,Y=-10,G=150;g.drawImage(IMG.room_hollow,-cam,Y);const w=t>1.3;shadow(212,G,14);beast(t<1.3?'bking_idle':'bfree_idle',loop(t,6),212,G,true);shadow(120,G);who('sw_idle',loop(t,6),120,G);crownIt(162,G,t);
  const u=at(t,2.1,4),y=G-6-ease(u)*46;if(t>2){const k=at(t,2.6,3.6);glow(162,y,10+k*16,'110,200,255',.3*k);stone(162,y,t,8);if(k<1){g.globalAlpha=1-k;g.drawImage(tinted('stone','#2c1450'),159,Math.round(y-4));g.globalAlpha=1}
      for(let i=0;i<16;i++){const q=(t*.5+hash(i))%1;if(t<6)rect(['#1a0a24','#5a1b3c','#b45cf0'][i%3],162+q*170+Math.sin(i+t*2)*5,y-q*40-hash(i*3)*8,2,2)}}
  rect('#05030a',0,170,320,10);fade(1-at(t,0,.6));fade(at(t,6.5,7))}
function fog2(t){const c=t*7,k=1-at(t,.4,4.4);wood('grove',c+30);tile('bg_grove_3',c*.9,-40);const G=150;rect('#472724',0,G,320,30);rect('#301a1c',0,G+10,320,20);for(let x=0;x<320;x++){rect((x*7)%5?'#5a8244':'#a6c05c',x,G,1,2+(x*13%4))}
  glow(210,60,60,'255,246,214',.3*(1-k));for(let i=0;i<4;i++){g.globalAlpha=.12*(1-k);for(let j=0;j<150;j+=2)rect('#fff8d8',190-i*44+j*-.45+i*8,j,14,2);g.globalAlpha=1}
  for(const[s,x0,o]of[['villager',-26,0],['woman',-58,.4],['merchant',-92,.7]]){const x=x0+Math.min(t,3.6)*48;if(x>-20){shadow(x,G+1);who(t<3.6?s+'_idle':s+'_act',loop(t+o,t<3.6?6:s==='merchant'?11:10),x,G+1-(t<3.6?Math.abs(Math.round(3*Math.sin(t*9+o*5))):0))}}
  shadow(262,G+1,14);beast('bfree_idle',loop(t,6),262,G+1,true);shadow(232,G+1);const q=8;rect('#170e10',223,G-13,17,14);rect('#ae7850',224,G-12,15,12);rect('#f8f0dc',225,G-14,13,3);rect('#e6bf5c',228,G-10,3,8);
  veil('mist_grove',30,14,t,k);veil('mist_grove',70,-20,t+4,k);veil('mist_grove',104,26,t+9,k);veil('mist_grove',124,-14,t+2,k);fade(1-at(t,0,.5));fade(at(t,6.8,7.3))}
/** a hill with a door in it. Nobody has seen it for as long as the fog has been here */
function tomb(x,G,s,eyes){const R=(c,a,b,w,h)=>rect(c,x+a*s,G+b*s,Math.ceil(w*s),Math.ceil(h*s));for(let i=0;i<40;i++){const w=78*Math.sqrt(1-(i/40)**2);R(i>36?'#6c7c98':'#2c3450',-w,-i*1.25-1,w*2,1.4)}
  for(const[a,b,w,h]of[[-26,-44,52,44],[-32,-48,64,6],[-22,-56,44,9],[-12,-62,24,7]]){R('#0c0e1c',a-1,b-1,w+2,h+2);R('#4b5470',a,b,w,h);R('#8088a4',a,b,w,1.4);R('#363e58',a+w*.8,b+1.4,w*.2,h-1.4)}
  for(const a of[-22,16]){R('#0c0e1c',a-1,-42,8,42);R('#6c7492',a,-42,6,42);R('#a0a8c0',a,-42,1.6,42)}R('#07060e',-11,-31,22,31);R('#07060e',-8,-35,16,5);if(eyes>0)for(const[a,b]of[[-6,-20],[1,-20],[-3,-11],[5,-13]]){g.globalAlpha=eyes*(Math.sin(a+eyes*9)>-.7?1:.3);R('#8cf0a0',a,b,2,1.6);g.globalAlpha=1}
  for(const[a,h]of[[-62,14],[-48,18],[46,17],[62,12],[74,9]]){const b=-24*Math.sqrt(Math.max(0,1-(a/82)**2));R('#0c0e1c',a-4,b-h-1,9,h+3);R('#565e7c',a-3,b-h,7,h+1);R('#8088a4',a-3,b-h,7,1.4)}}
function fog3(t){const c=ease(at(t,0,6))*8;tile('bg_moon_0',0);tile('bg_moon_1',20+c,-40);const G=146;tomb(176-c*.4,G,1,0);rect('#141c34',0,G,320,34);for(let x=0;x<320;x+=2)rect('#2a3658',x,G-(hash(x)*3|0),2,3);
  for(let i=0;i<22;i++){const u=(t*.2+hash(i))%1;rect(['#1a0a24','#5a1b3c','#b45cf0'][i%3],lerp(-10,176,u)+Math.sin(t*2+i)*4,lerp(60+hash(i*3)*40,G-16,u),2,2)}
  const k=1-at(t,.8,4.6);for(const[y,v]of[[30,9],[58,-12],[84,15],[108,-9],[122,12]])veil('mist_moon',y,v,t+y,k);veil('mist_moon',126,8,t,.5);rect('#05030a',0,170,320,10);fade(1-at(t,0,.6));fade(at(t,6.2,6.8))}
function fog4(t){last5(t,3)}
function fog5(t){tile('bg_moon_0',0);const G=176,s=1.5+at(t,0,8)*.16;tomb(160,G,s,at(t,2.6,3.2)*(1-at(t,6.6,6.9)));rect('#0c1224',0,G-2,320,8);veil('mist_moon',134,10,t,.8);veil('mist_moon',108,-7,t,.4);full('rgba(5,3,10,.34)');fade(1-at(t,0,1.1))}
const FOGS=[[0,7,fog1],[7,14.4,fog2],[14.4,21,fog3],[21,FOG_TEASE,fog4],[FOG_TEASE,FOG_LAST,fog5]];
const ENDS={
 plains:{paint:t=>paintLast(t),lines:[],TEASE:5.65,LAST:5.65,card:6,quiet:[1.6,5.4],
   cues:[[.6,'door'],[1.1,'glass'],[1.65,'soul'],[2.9,'whoosh'],[3.55,'boom'],[3.85,'rumble'],[4.8,'shine']]},
 mineEnd:{paint:last5,lines:[
   [0,2.45,'','','第一章　绿叶平原　完'],
   [2.6,4.8,'','','下一章　敬请期待！']
 ],TEASE:2.6,LAST:4.8,card:-1,quiet:[0,0],cues:[[.02,'big']]},
 woods:{paint:t=>paintLast(t,FOGS),lines:FOG_LINES,TEASE:FOG_TEASE,LAST:FOG_LAST,card:21,quiet:[14.4,21],cues:[[.1,'shine'],[1.4,'glass'],[2.2,'portal'],[3.4,'soul'],[7.4,'whoosh'],[9.6,'win'],[15,'rumble'],[21.2,'big'],[27.7,'door']]}};
