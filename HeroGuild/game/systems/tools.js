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
  /** a wind that walks: whoever it touches is drawn into it and carried along */
  gust(D){const s={x:P.x+P.dir*14,d:P.dir,dz:P.dz},wid=new Map;Sound.fx('whoosh');shake(2);W.zones.push({t:0,life:2.3,ox:s.x,step(z,dt){s.x=clamp(s.x+s.d*(z.t<1.5?92:30)*dt,12,W.w-12);z.ox=s.x;s.y=under(s.x,P.on?Math.min(P.y,s.y??P.y)-4:(s.y??P.y)-4);if(Math.random()<.6)puff(s.x+rnd(-12,12),s.y,1,s.d);
      for(const f of caught([s.x-30,s.y-66,s.x+30,s.y+6])){if(!f.d.boss&&!f.d.dummy&&!(f.d.armor&&!(f.broken>0))){f.x=clamp(lerp(f.x,s.x,Math.min(1,dt*7)),f.hw,W.w-f.hw);f.stun=Math.max(f.stun,.2);f.act=null}if(z.t-(wid.get(f)??-9)>.24){wid.set(f,z.t);hurtFoe(f,D.dmg*powerUp(),{kb:0,dir:s.d,by:'left',brk:3})}}
      if(z.t>2.2&&!z.e){z.e=1;for(const f of caught([s.x-30,s.y-66,s.x+30,s.y+6]))hurtFoe(f,D.dmg*2*powerUp(),{kb:190,dir:s.d,by:'left',brk:6})}},
    draw(z){const k=Math.min(1,z.t*5,(z.life-z.t)*5);for(let j=0;j<58*k;j+=3){const w=4+j*.32+Math.sin(z.t*9+j*.2)*2,o=Math.sin(z.t*7+j*.11)*(2+j*.07),a=z.t*17+j*.55,y=Math.round((s.y??P.y)-j),X=Math.round(s.x+o);g.globalAlpha=.34*k;g.fillStyle='#88d4bc';g.fillRect(X-Math.round(w),y-2,Math.round(w*2),2);g.globalAlpha=.95*k;g.fillStyle=j%2?'#ffffff':'#d4f8ec';const q=Math.cos(a)*w;g.fillRect(Math.round(X+q-w*.35),y-2,Math.max(2,Math.round(w*.7)),1);g.fillStyle='#3c8c84';g.fillRect(Math.round(X-q),y-1,3,1)}g.globalAlpha=1}})},
  scroll(D){const d=P.dir,x0=P.x;Sound.fx('boom');shake(3);W.zones.push({t:0,life:D.n*.05+.5,i:0,hit:new Set,step(z){while(z.i<D.n&&z.t>=z.i*.05){const x=x0+d*(16+z.i++*15);if(x<3||x>W.w-3){z.i=D.n;break}const y=under(x,P.y-20),h=22+z.i%3*7;W.zones.push({t:0,life:.45,draw(q){const u=q.t/.45,H=h*Math.min(1,u*5)*(1-u*u);for(const[c,w,k]of[['#a83c28',13,1],['#f0803c',9,.8],['#ffd070',5,.55],['#fff8d8',2,.3]])for(let j=0;j<w;j++){const e=1-Math.abs(j-(w-1)/2)/(w/2+.5),t=Math.max(1,Math.round(H*k*e+Math.sin(q.t*30+j+x)*2*e));g.fillStyle=c;g.fillRect(Math.round(x-w/2+j),Math.round(y-t),1,t)}}});
        for(const f of caught([x-9,y-34,x+9,y+4]))if(!z.hit.has(f)){z.hit.add(f);hurtFoe(f,D.dmg*powerUp(),{kb:80,dir:d,by:'left',fire:true,brk:6})}}}})},
  frost(D){Sound.fx('glass');Sound.fx('shine');shake(3);const x=P.x,y=P.y-9;spark(x,y,40,['#ffffff','#e4f8ff','#7cc4f0'],190,.5,60,2);W.zones.push({t:0,life:.35,draw(z){const u=z.t/.35;g.globalAlpha=1-u;dotRing(x,y,u*D.r,'#e4f8ff',44,.8);dotRing(x,y,u*D.r-5,'#7cc4f0',44,.8);g.globalAlpha=1}});for(const f of[...W.foes])if(f.hp>0&&Math.hypot(f.x-x,(f.y-9-y)*.8)<D.r+f.d.body[2]){hurtFoe(f,D.dmg*powerUp(),{dir:sign(f.x-x),by:'left',brk:4});chill(f,D.t)}},
  drum(D){P.buffs.push({stat:'attack',add:D.add,t:D.t});blast(P.x,P.y-9,D.r,D.dmg,{kb:210,brk:8});Sound.fx('roar');shake(4);spark(P.x,P.y-10,28,['#ffc850','#ff8040','#fff2b8'],130,.5);W.zones.push({t:0,life:.4,draw(z){const u=z.t/.4;g.globalAlpha=1-u;for(const o of[0,10])dotRing(P.x,P.y-9,Math.max(0,8+u*50-o),'#ffc850',34,.7);g.globalAlpha=1}})},
  clock(){const L=P.cds[P.cur];P.cds[P.cur]=[0,0,0];P.swapCd=0;P.charges=ST.dashes;Sound.fx('shine');spark(P.x,P.y-10,30,['#ffffff','#ffd860','#add8ef'],120,.5,-60)}};
/** freeze somebody; bosses only slow down, and not for long */
function chill(f,t){if(f.hp<=0||f.d.dummy)return;f.freeze=Math.max(f.freeze,f.d.boss?t*.5:t);spark(f.x,f.y-8,8,['#e4f8ff','#7cc4f0'],70,.4)}
// ---- hearts: the only thing that gives life back. They fall from whoever is beaten, lie where they land, and are taken by touching them; with full life they stay for later
const Heart={
  N:9,
  /** how likely a foe is to leave one. The chances add up, so a run never goes long without and never gets a shower of them */
  odds:e=>(e.d.armor||e.d.shield?.16:.08)*(ST.has('fang')?2:1),
  from(e){const R=Game.run;if(W.room==='yard')return;R.luck=(R.luck??rnd(.2,.7))+this.odds(e);if(R.luck>=1){R.luck-=1;this.drop(e.x,e.y-8,this.N,e.dz)}},
  drop(x,y,n,dz,vx=rnd(-45,45)){W.zones.push({t:0,life:1e9,back:true,heart:n,x:clamp(x,8,W.w-8),y,vx,vy:-rnd(120,180),dz,ox:x,step(z,dt){const want=!P.dead&&P.hp<ST.maxHp&&z.t>.35,dx=P.x-z.x,dy=P.y-9-z.y,far=View.active?Math.abs((z.dz??P.dz)-P.dz):0,q=Math.hypot(dx,dy,far);
      if(want&&q<15){z.t=2e9;Sound.fx('pick');healHero(z.heart);return}
      if(want&&q<36){z.x+=dx/q*150*dt;z.y+=dy/q*150*dt;if(z.dz!==undefined&&View.active)z.dz+=clamp(P.dz-z.dz,-1.5,1.5);z.vx=z.vy=0;z.ox=z.x;return}
      const f=under(z.x,z.y)-4;z.vy=Math.min(z.vy+520*dt,300);z.x=clamp(z.x+z.vx*dt,8,W.w-8);z.y+=z.vy*dt;z.ox=z.x;if(z.y>=f&&z.vy>0){z.y=f;z.vy=z.vy>90?-z.vy*.35:0;z.vx*=.45}},
    draw(z){const big=z.heart>12,b=z.vy?0:Math.sin(W.t*3.2+z.ox)*1.4-2,f=under(z.x,z.y);g.fillStyle='rgba(20,16,28,.3)';g.fillRect(Math.round(z.x)-5,f,10,2);stamp('rw_heart',z.x-6,z.y-8+b);if(big&&(W.t*3|0)%3===0){g.fillStyle='#fff';g.fillRect(Math.round(z.x)+5,Math.round(z.y-9+b),1,3);g.fillRect(Math.round(z.x)+4,Math.round(z.y-8+b),3,1)}}})},
  /** at the market: a big one on a stand, for gold */
  sell(x){const{heal,gold}=DATA.stages.heart,y=W.groundAt(x);W.things.push({x,y,r:12,heal,price:gold,draw(){stamp('rw_plinth',x-12,y-12);stamp('rw_heart',x-6,y-27+Math.sin(W.t*2.4+x)*1.5)},label:()=>UI.heartCard(heal,gold),
    use(){const R=Game.run;if(P.hp>=ST.maxHp)return UI.no('生命是满的');if(R.gold<gold)return UI.no('金币不够');R.gold-=gold;Game.take(this);healHero(heal);Sound.fx('pick')}})},
  /** a boss is a long fight: he loses one with every quarter of his life */
  boss(e){const q=Math.ceil(e.hp/e.max*4);e.hearts=e.hearts??q;if(q<e.hearts&&e.hp>0){e.hearts=q;this.drop(e.x,e.y-26,this.N,e.dz,rnd(40,80)*(Math.random()<.5?-1:1))}}};
