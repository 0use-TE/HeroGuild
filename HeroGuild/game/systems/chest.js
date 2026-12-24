// The gold a beaten room pays. A chest drops in; when he comes near it shakes and springs open, the coins fall in a heap and come to him by themselves.
const Chest={NEAR:78,
  /** give(x, y): what comes out, called once */
  put(x,give){const y=W.groundAt(x),z={t:0,life:1e9,back:true,x,y,ox:x,h:64,v:0,o:-1,given:false,
      give(){if(this.given)return;this.given=true;give(x,y)},
      step(z,dt){if(z.h>0||z.v<0){z.v+=620*dt;z.h-=z.v*dt;if(z.h<=0){z.h=0;puff(x-10,y,4,-1);puff(x+10,y,4,1);Sound.fx('land');z.v=z.v>120?-70:0;if(!z.v)z.still=z.t}}
        if(z.o<0){if(z.h<=0&&!z.v&&z.t-z.still>.25&&Math.abs(P.x-x)<Chest.NEAR&&!P.dead){z.o=0;Sound.fx('rumble')}}
        else{const a=z.o;z.o+=dt;if(a<.3&&z.o>=.3){Sound.fx('door');Sound.fx('shine');spark(x,y-14,16,['#fff4b8','#f8c840','#ffffff'],110,.5,120);z.give()}}},
      draw(z){const o=z.o,f=o<0?0:o<.26?(o*22|0)%2:o<.32?2:o<.4?3:o<1.2?4:5,s=o>=0&&o<.26?(o*30|0)%2*2-1:0;if(z.h<20){g.fillStyle='rgba(20,16,28,.28)';g.fillRect(Math.round(x)-14,y,28,2)}
        if(o>=.3&&o<.72)Goo.cell('fx_chestglow',84,Math.min(6,(o-.3)/.06|0),x,y-11,42,60);Goo.cell('fx_chest',40,f,x+s,y-z.h,20,36)}};
    W.zones.push(z);return z},
  /** n gold out of the chest at x: twenty-odd coins that pile up, wait, and fly to him once he is close */
  spill(x,y,n){const N=22,heap={},all={n,go:false};for(let i=0;i<N;i++){const v=Math.floor(n*(i+1)/N)-Math.floor(n*i/N);
      const c={t:-i*.018,life:1e9,back:true,coin:v,x,y:y-14,ox:x,vx:(Math.random()+Math.random()-1)*40,vy:-rnd(140,235),wait:rnd(0,.22),turn:rnd(0,4),
        take(){if(c.got)return;c.got=true;c.t=2e9;Game.run.gold+=v;all.n-=v;if(all.n<=0)number(P.x,P.y-28,'+'+n,'#ffd860')},
        step(z,dt){if(z.t<0)return;const dx=P.x-z.x,dy=P.y-9-z.y,q=Math.hypot(dx,dy);if(z.down&&!all.go&&q<54&&!P.dead)all.go=true;
          if(all.go&&z.down&&(z.wait-=dt)<=0&&!P.dead){z.fly=(z.fly||60)+900*dt;if(q<9){Sound.fx('coin');spark(z.x,z.y,2,['#fff4b8','#f8c840'],40,.25);return z.take()}const s=Math.min(q,z.fly*dt);z.x+=dx/q*s;z.y+=dy/q*s;return}
          if(z.down)return;z.vy+=760*dt;z.x=clamp(z.x+z.vx*dt,8,W.w-8);z.y+=z.vy*dt;const k=Math.round(z.x/5),fl=W.groundAt(z.x)-1-(heap[k]||0)*2;if(z.vy>0&&z.y>=fl){z.y=fl;if(z.vy>150){z.vy*=-.3;z.vx*=.4}else{z.down=true;heap[k]=(heap[k]||0)+1}}},
        draw(z){if(z.t>=0)Goo.cell('fx_coin',9,z.down&&!z.fly?4:(z.t*16+z.turn|0)%4,z.x,z.y,4,z.down&&!z.fly?6:4)}};W.zones.push(c)}},
  /** he walks out with something still lying there: the gold comes along, and of every three trinkets the best, and of equals the one furthest left. With all places taken nothing is thrown away for it; tools and spirits stay, because they would push out what he chose */
  collect(){for(const z of W.zones.filter(z=>z.give))z.give();for(const z of W.zones.filter(z=>z.take))z.take();
    for(;;){const t=W.things.filter(t=>t.free).sort((a,b)=>ITEM(b.free).q-ITEM(a.free).q||a.x-b.x)[0];if(!t||Game.run.gear.length>=DATA.items.slots)return;t.use()}}};
