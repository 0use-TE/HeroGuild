// The one thing he carries in his belt and can use by pressing a key. Numbers live in data/tools.json; what each does is a function here.
const TOOL=id=>DATA.tools.tools.find(t=>t.id===id);
const Tools={
  own:()=>DATA.tools.tools.filter(t=>!t.cost||Save.data.tools.includes(t.id)),
  give(id){Game.run.tool=id?{id,cd:0}:null;refresh()},
  step(dt){const T=Game.run&&Game.run.tool;if(T&&T.cd>0)if((T.cd=Math.max(0,T.cd-dt))===0){Sound.fx('shine')}},
  use(){const T=Game.run.tool;if(!T||T.cd>0)return T&&UI.no('还没准备好');const D=TOOL(T.id);if(this[T.id](D)===false)return;T.cd=D.cd;Game.stat.tools=(Game.stat.tools||0)+1},
  // ---- lying on the ground: one is swapped for the other
  put(id,x,price=0){const y=W.groundAt(x),D=TOOL(id);W.things.push({x,y,r:14,tool:id,draw(){const b=Math.sin(W.t*2.6+x)*1.5;g.fillStyle='rgba(20,16,28,.3)';g.fillRect(Math.round(x)-6,y,12,1);stamp('tl_'+id,x-8,y-21+b)},label:()=>UI.toolCard(D,price),
    use(){const R=Game.run;if(price){if(R.gold<price)return UI.no('金币不够');R.gold-=price}Game.take(this);const old=R.tool;Tools.give(id);if(old)Tools.put(old.id,x);Sound.fx('pick');spark(x,y-12,14,['#ffd860','#ffffff'],90);UI.toast(`拿到道具：${D.name}${Touch.on?'':`，按 ${Bind.of('tool')} 使用`}`)}})},
  any(){const have=Game.run.tool&&Game.run.tool.id;return pick(DATA.tools.tools.filter(t=>t.id!==have)).id},
  // ---- what they do
  bomb(D){const s={x:P.x+P.dir*8,y:P.y-14,vx:P.dir*150+P.vx*.4,vy:-150},boom=()=>{Sound.fx('boom');shake(7);Game.stop=Math.max(Game.stop,.08);spark(s.x,s.y-4,46,['#fff2b8','#ffc850','#f0803c','#a83c28'],220,.55,120,2);Feel.play('fxb_burst',s.x,s.y,P.dir,40);Feel.light(s.x,s.y,'w',.4);blast(s.x,s.y,D.r,D.dmg*powerUp(),{kb:220,brk:32,fire:true});
      W.zones.push({t:0,life:.3,draw(z){const u=z.t/.3;g.globalAlpha=1-u;for(const[c,o]of[['#ffffff',0],['#ffc850',4],['#f0803c',8]])dotRing(s.x,s.y,6+u*D.r-o,c,36,.8);g.globalAlpha=1}})};Sound.fx('swing');
    W.zones.push({t:0,life:3,step(z,dt){s.vy+=520*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;const X=clamp(s.x,1,W.w-1);if(Math.random()<.5)spark(s.x,s.y-6,1,['#fff2b8','#ffc850'],30,.25);if(s.y>=W.groundAt(X)-3||X!==s.x||z.t>.06&&caught([s.x-5,s.y-5,s.x+5,s.y+5]).length){s.x=X;s.y=Math.min(s.y,W.groundAt(X)-3);z.t=9;boom()}},draw(){stamp('tl_bomb',s.x-8,s.y-10)}})},
  /** a wind that walks: whoever is light enough is lifted off his feet, carried round it, now before it and now behind, and thrown out when it bursts (its picture: art/winds.py) */
  gust(D){const END=2.2,s={x:P.x+P.dir*18,y:P.y,d:P.dir,dz:P.dz},wid=new Map,held=new Map,box=()=>[s.x-28,s.y-70,s.x+28,s.y+6],light=f=>!f.d.boss&&!f.d.dummy&&!(f.d.armor&&!(f.broken>0));
    const bits=Array.from({length:11},(_,i)=>({a:rnd(0,6.28),v:rnd(8,12),h:rnd(6,74),up:rnd(10,26),c:pick([['#7d9f4b','#4c6c3c'],['#e0a848','#9c6030'],['#c8c0a8','#7c7468']]),n:i%3?3:4}));
    const bit=(b,z)=>{const u=b.h/80,r=(9+27*u**1.4)*Math.min(1,z.t*4)*(z.t>END?1+(z.t-END)*5:1),x=Math.round(s.x+Math.cos(b.a)*r),y=Math.round(s.y-6-b.h+Math.sin(b.a)*r*.25);// leaves and straw, turning over as they fly
      const w=Math.max(1,Math.round(b.n*Math.abs(Math.cos(b.a*1.5+b.v))+.6)),k=Math.sin(b.a*1.5)>0?0:1;g.fillStyle='#141c2c';g.fillRect(x-1,y,w+2,1);g.fillRect(x,y-1,w,3);g.fillStyle=b.c[k];g.fillRect(x,y,w,1)};
    const all=(z,near)=>{if(z.t<END+.22)for(const b of bits)if(Math.sin(b.a)>=0===near&&b.h<z.t*300)bit(b,z)},smooth=fn=>{const X=Math.round(s.x),Y=Math.round(s.y),x=s.x,y=s.y;g.save();g.nudge(x-X,y-Y);s.x=X;s.y=Y;fn();s.x=x;s.y=y;g.restore()};
    Sound.fx('whoosh');shake(3);puff(s.x,s.y,8);
    const Z={t:0,life:END+.34,at:s,ox:s.x,dz:P.dz,step(z,dt){if(z.t<END)s.x=clamp(s.x+s.d*(z.t<1.5?92:30)*Math.min(1,z.t*5)*dt,14,W.w-14);z.ox=s.x;const G=under(s.x,Math.min(P.on?P.y:1e9,s.y)-4);s.y+=clamp(G-s.y,-260*dt,260*dt);
        for(const b of bits){b.a+=b.v*dt;b.h+=b.up*dt;if(b.h>78)b.h=5}if(Math.random()<.3)puff(s.x+rnd(-14,14),s.y,1,-s.d);
        if(z.t<END)for(const f of caught(box())){if(light(f)&&!held.has(f))held.set(f,{a:Math.atan2(.2,f.x-s.x),h:rnd(20,40),t:0});if(!held.has(f)||held.get(f).t>.12)if(z.t-(wid.get(f)??-9)>.3){wid.set(f,z.t);Feel.still=true;hurtFoe(f,D.dmg*powerUp(),{kb:0,dir:s.d,by:'left',brk:3});Feel.still=false}}
        for(const[f,o]of held){if(f.hp<=0||f.gone||z.t>=END){held.delete(f);continue}o.t+=dt;o.a+=9.5*dt;const k=Math.min(1,o.t*4),r=(9+o.h*.34)*(.4+.6*k),x=clamp(s.x+Math.cos(o.a)*r,f.hw,W.w-f.hw),y=Math.min(s.y,W.groundAt(x))-o.h*k+Math.sin(o.a)*3;f.x=lerp(f.x,x,Math.min(1,dt*(6+o.t*40)));f.y=lerp(f.y,y,Math.min(1,dt*(6+o.t*30)));
          Object.assign(f,{vx:0,vy:0,on:null,act:null,air:null,kick:null,fell:0,swirl:W.t+.1,dir:Math.sin(o.a)>0?-1:1});f.stun=Math.max(f.stun,.2);if(View.active)f.dz=s.dz}
        if(z.t>=END&&!z.e){z.e=1;Sound.fx('whoosh');shake(5);puff(s.x,s.y,12);spark(s.x,s.y-34,26,['#ffffff','#b0e4d6','#62b0b0'],190,.45,80,2);for(const f of caught(box()))hurtFoe(f,D.dmg*2*powerUp(),{kb:190,dir:light(f)?sign(f.x-s.x)||s.d:s.d,by:'left',brk:6})}},
      draw(z){const i=z.t<.25?z.t/.05|0:z.t<END?5+((z.t-.25)*16|0)%8:13+Math.min(4,(z.t-END)/.068|0);smooth(()=>{g.drawImage(IMG.fx_whirl,i*112,0,112,98,s.x-56,s.y-93,112,98);all(z,true)});for(const[f,o]of held)if(Math.sin(o.a)>=0&&f.hp>0)drawFoe(f)}};
    W.zones.push({t:0,life:Z.life,back:true,dz:P.dz,get ox(){return s.x},draw(z){smooth(()=>{g.fillStyle='rgba(20,16,28,.28)';g.fillRect(s.x-20,s.y-1,40,3);all(z,false)})}},Z)},
  scroll(D){const d=P.dir,x0=P.x;Sound.fx('boom');shake(3);W.zones.push({t:0,life:D.n*.05+.5,i:0,hit:new Set,step(z){while(z.i<D.n&&z.t>=z.i*.05){const x=x0+d*(16+z.i++*15);if(x<3||x>W.w-3){z.i=D.n;break}const y=under(x,P.y-20),h=22+z.i%3*7;W.zones.push({t:0,life:.45,draw(q){const u=q.t/.45,H=h*Math.min(1,u*5)*(1-u*u);for(const[c,w,k]of[['#a83c28',13,1],['#f0803c',9,.8],['#ffd070',5,.55],['#fff8d8',2,.3]])for(let j=0;j<w;j++){const e=1-Math.abs(j-(w-1)/2)/(w/2+.5),t=Math.max(1,Math.round(H*k*e+Math.sin(q.t*30+j+x)*2*e));g.fillStyle=c;g.fillRect(Math.round(x-w/2+j),Math.round(y-t),1,t)}}});
        for(const f of caught([x-9,y-34,x+9,y+4]))if(!z.hit.has(f)){z.hit.add(f);hurtFoe(f,D.dmg*powerUp(),{kb:80,dir:d,by:'left',fire:true,brk:6})}}}})},
  frost(D){Sound.fx('glass');Sound.fx('shine');shake(3);const x=P.x,y=P.y-9;spark(x,y,40,['#ffffff','#e4f8ff','#7cc4f0'],190,.5,60,2);W.zones.push({t:0,life:.35,draw(z){const u=z.t/.35;g.globalAlpha=1-u;dotRing(x,y,u*D.r,'#e4f8ff',44,.8);dotRing(x,y,u*D.r-5,'#7cc4f0',44,.8);g.globalAlpha=1}});for(const f of[...W.foes])if(f.hp>0&&Math.hypot(f.x-x,(f.y-9-y)*.8)<D.r+f.d.body[2]){hurtFoe(f,D.dmg*powerUp(),{dir:sign(f.x-x),by:'left',brk:4});chill(f,D.t)}},
  drum(D){P.buffs.push({stat:'attack',add:D.add,t:D.t});blast(P.x,P.y-9,D.r,D.dmg,{kb:210,brk:8});Sound.fx('roar');shake(4);spark(P.x,P.y-10,28,['#ffc850','#ff8040','#fff2b8'],130,.5);W.zones.push({t:0,life:.4,draw(z){const u=z.t/.4;g.globalAlpha=1-u;for(const o of[0,10])dotRing(P.x,P.y-9,Math.max(0,8+u*50-o),'#ffc850',34,.7);g.globalAlpha=1}})},
  clock(){const L=P.cds[P.cur];P.cds[P.cur]=[0,0,0];P.swapCd=0;P.charges=ST.dashes;Sound.fx('shine');spark(P.x,P.y-10,30,['#ffffff','#ffd860','#add8ef'],120,.5,-60)}};
/** freeze somebody; bosses only slow down, and not for long */
function chill(f,t){if(f.hp<=0||f.d.dummy)return;f.freeze=Math.max(f.freeze,f.d.boss?t*.5:t);spark(f.x,f.y-8,8,['#e4f8ff','#7cc4f0'],70,.4)}
// ---- hearts: the only thing that gives life back. They fall from whoever is beaten, lie where they land, and are taken by touching them; with full life they stay for later
const Heart={
  // what one gives back: from a foe, from a boss at half his life, for the boss halfway, for the boss at the end of a chapter. A beaten room gives none, unless something he wears or drank says so
  N:8,HALF:15,MID:25,LAST:55,
  /** how likely a foe is to leave one: only those in armour or behind a shield ever do, and seldom. The wolf's tooth lets the others leave one too. The chances add up, so they never come in a shower */
  odds:e=>(e.d.armor||e.d.shield?.08:0)+(ST.has('fang')?.05:0),
  from(e){const R=Game.run;if(W.room==='yard')return;R.luck=(R.luck??Math.random())+this.odds(e);if(R.luck>=1){R.luck-=1;this.drop(e.x,e.y-8,this.N,e.dz)}},
  /** `near`: from how far away it comes to him by itself */
  drop(x,y,n,dz,vx=rnd(-45,45),near=36){W.zones.push({t:0,life:1e9,back:true,heart:n,x:clamp(x,8,W.w-8),y,vx,vy:-rnd(120,180),dz,ox:x,step(z,dt){const want=!P.dead&&P.hp<ST.maxHp&&z.t>.35,dx=P.x-z.x,dy=P.y-9-z.y,far=View.active?Math.abs((z.dz??P.dz)-P.dz):0,q=Math.hypot(dx,dy,far);
      if(want&&q<15){z.t=2e9;Sound.fx('pick');healHero(z.heart);return}
      if(want&&q<near){const v=near>36?320:150;z.x+=dx/q*v*dt;z.y+=dy/q*v*dt;if(z.dz!==undefined&&View.active)z.dz+=clamp(P.dz-z.dz,-1.5,1.5);z.vx=z.vy=0;z.ox=z.x;return}
      const f=under(z.x,z.y)-4;z.vy=Math.min(z.vy+520*dt,300);z.x=clamp(z.x+z.vx*dt,8,W.w-8);z.y+=z.vy*dt;z.ox=z.x;if(z.y>=f&&z.vy>0){z.y=f;z.vy=z.vy>90?-z.vy*.35:0;z.vx*=.45}},
    draw(z){const big=z.heart>12,b=z.vy?0:Math.sin(W.t*3.2+z.ox)*1.4-2,f=under(z.x,z.y);g.fillStyle='rgba(20,16,28,.3)';g.fillRect(Math.round(z.x)-5,f,10,2);stamp('rw_heart',z.x-6,z.y-8+b);if(big&&(W.t*3|0)%3===0){g.fillStyle='#fff';g.fillRect(Math.round(z.x)+5,Math.round(z.y-9+b),1,3);g.fillRect(Math.round(z.x)+4,Math.round(z.y-8+b),3,1)}}})},
  /** a boss is a long fight: he loses one, at half his life */
  boss(e){if(!e.heart&&e.hp>0&&e.hp<=e.max/2){e.heart=true;this.drop(e.x,e.y-26,this.HALF,e.dz,rnd(40,80)*(Math.random()<.5?-1:1))}}};
