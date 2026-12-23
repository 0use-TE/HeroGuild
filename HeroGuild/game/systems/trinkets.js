// Trinkets that answer something he does. The plain numbers are added up in player.js (statsOf); what sits inside another rule (burning, freezing, a shield) is asked for there with ST.has(id).
SHOT.knife=[-5,-3,5,3];
const Charm={
  /** three small knives, thrown as he goes */
  knives(){for(const a of[-.13,0,.13])shoot({x:P.x+P.dir*10,y:P.y-10,kind:'knife',team:'hero',dmg:15*powerUp(),vx:Math.cos(a)*330*P.dir,vy:Math.sin(a)*330,life:.42,pierce:2,kb:40,by:'left'})},
  drawKnife(s){const d=sign(s.vx),x=Math.round(s.x),y=Math.round(s.y),f=(c,a,b,w,h)=>{g.fillStyle=c;g.fillRect(d>0?x+a:x-a-w+1,y+b,w,h)};g.globalAlpha=.5;f('#add8ef',-14,0,9,1);g.globalAlpha=1;f('#14101c',-6,-2,12,4);f('#8a5636',-5,-1,3,2);f('#bccbd3',-2,-1,7,2);f('#ffffff',-2,-1,6,1)},
  /** every eighth blow that lands */
  thunder(e){if((P.bolts=(P.bolts||0)+1)<8)return;P.bolts=0;this.bolt(e)},
  bolt(f){const top=Math.round(cam.y)-4,P0=[];let y=top,x=f.x+rnd(-14,14);while(y<f.y-6){P0.push([x,y]);y+=rnd(9,16);x+=clamp(f.x-x,-9,9)+rnd(-7,7)}P0.push([f.x,f.y-4]);Sound.fx('crack');Sound.fx('boom');shake(4);W.zones.push({t:0,life:.3,glow:'c',x:f.x,y:f.y-10,step(z){if(!z.d){z.d=1;for(const q of[...W.foes])if(q.hp>0&&Math.abs(q.x-f.x)<24&&Math.abs(q.y-f.y)<40)hurtFoe(q,36*powerUp(),{kb:60,dir:sign(q.x-f.x),by:'left',brk:6})}},
    draw(z){if((z.t*40|0)%3===2)return;for(const[c,w]of[['#54a5f4',5],['#add8ef',3],['#ffffff',1]]){g.fillStyle=c;for(let i=1;i<P0.length;i++){const[a,b]=P0[i-1],[m,n]=P0[i];for(let j=b|0;j<n;j++)g.fillRect(Math.round(lerp(a,m,(j-b)/(n-b)))-(w>>1),j,w,1)}}}})},
  /** changing over, the lid flies open */
  jack(){Sound.fx('coin');for(const i of[-1,0,1]){const b={x:P.x,y:P.y-14,vx:i*62+P.dir*18,vy:-215-(i?0:35)};W.zones.push({t:0,life:2.4,step(z,dt){b.vy+=520*dt;b.x=clamp(b.x+b.vx*dt,5,W.w-5);b.y+=b.vy*dt;z.ox=b.x;if(b.vy>0&&(b.y>=under(b.x,b.y-3)-3||caught([b.x-6,b.y-6,b.x+6,b.y+6]).length)){z.t=9;Sound.fx('boom');shake(3);spark(b.x,b.y-4,22,['#fff2b8','#ffc850','#c89cf4','#8c5cd0'],150,.4,90,2);Feel.play('fxb_star',b.x,b.y-4,1,34);blast(b.x,b.y-4,30,30*powerUp(),{kb:150,brk:8,fire:true})}},
      draw(z){const x=Math.round(b.x),y=Math.round(b.y),s=Math.round(Math.sin(z.t*20)*2);g.fillStyle='#14101c';g.fillRect(x-4,y-4,8,8);g.fillStyle='#c83c44';g.fillRect(x-3,y-3,6,6);g.fillStyle='#ffc8b8';g.fillRect(x-2,y-3,2,2);g.fillStyle='#ffc850';g.fillRect(x-1+s,y-7,2,3)}})}},
  /** a tooth for everyone he brings down */
  tooth(){const h=P.hunt;P.hunt={n:Math.min(4,(h&&h.t>0?h.n:0)+1),t:5};number(P.x,P.y-30,'+'+P.hunt.n*10,'#ffb070');spark(P.x,P.y-10,8,['#ffc850','#f07060'],70,.35,-40)},
  /** badly hurt, a small one falls to any blow */
  axe(e){if(e.hp>0&&!e.d.boss&&!e.d.dummy&&e.hp<e.max*.28){Feel.play('fxb_burst',e.x,e.y-9,P.dir,40);number(e.x,e.y-30,'!','#ff8c70',2);return true}return false}};
{const shot=drawShot;drawShot=s=>s.kind==='knife'?Charm.drawKnife(s):shot(s)}
