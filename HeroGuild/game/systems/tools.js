// The one thing he carries in his belt and can use by pressing a key. Numbers live in data/tools.json; what each does is a function here.
const TOOL=id=>DATA.tools.tools.find(t=>t.id===id);
const Tools={
  isStarter:t=>t.q===0&&DATA.tools.starters.includes(t.id),
  starters:()=>DATA.tools.tools.filter(Tools.isStarter),
  startingId:id=>Tools.starters().some(t=>t.id===id)?id:'bomb',
  give(id){Game.run.tool=id?{id,cd:0}:null;refresh()},
  step(dt){
    const T=Game.run?.tool;if(!T)return;
    if(T.ward>0)T.ward-=dt;
    if(T.drain>0)T.drain-=dt;
    if(T.cd>0&&(T.cd=Math.max(0,T.cd-dt))===0)Sound.fx('shine')
  },
  use(){const T=Game.run.tool;if(!T||T.cd>0)return;const D=TOOL(T.id);if(this[T.id](D)===false)return;T.cd=D.cd*(1-ST.tool);Game.stat.tools=(Game.stat.tools||0)+1},
  // Roll quality first, so the number of items in a tier never changes its odds.
  odds(boss=false,stage=Game.run.stage){
    const rows=DATA.stages.gear[boss?'boss':'door'];
    return rows[Math.min(stage,rows.length-1)]
  },
  any(boss=false){
    const R=Game.run,odds=this.odds(boss);
    let roll=Math.random()*100;
    const q=odds.findIndex(w=>(roll-=w)<0);
    const pool=DATA.tools.tools.filter(d=>d.q===q&&d.id!==R.tool?.id);
    const fresh=pool.filter(d=>!R.offeredTools.includes(d.id));
    const id=pick(fresh.length?fresh:pool).id;
    if(fresh.length)R.offeredTools.push(id);
    return id
  },
  value:D=>DATA.tools.salvageHp[D.q],
  canSalvage(D){return D.q>Game.run.toolGrade},
  salvageHint(){
    const q=Game.run.toolGrade;
    return q===DATA.tools.salvageHp.length-1?'本局已分解传说道具':'仅可分解'+DATA.spirits.qualities[q+1].name+(q+2<DATA.tools.salvageHp.length?'及以上':'')+'道具'
  },
  salvage(D,x=P.x,y=P.y){
    if(!this.canSalvage(D))return false;
    Game.run.toolGrade=D.q;
    const amount=this.value(D);
    Game.run.toolHp+=amount;
    refresh(); // Also raises current HP by exactly the increase, without healing multipliers.
    Sound.fx('glass');spark(x,y-14,22,['#ff91a8','#fff6ec','#ec456b'],100,.5,-60);
    number(P.x,P.y-26,'+'+amount,'#80e890');
    UI.toast('本局生命上限 +'+amount);return true
  },
  put(id,x,price=0,item={id,cd:0}){
    const y=W.groundAt(x),D=TOOL(id),color=Relic.q(D).color;
    const t={x,y,r:14,tool:id,
      draw(){
        const b=Math.sin(W.t*2.6+x)*1.5;
        g.fillStyle='rgba(20,16,28,.3)';g.fillRect(Math.round(x)-7,y,14,2);
        g.fillStyle=color;g.fillRect(Math.round(x)-6,y-2,12,1);
        stamp('tl_'+id,x-8,y-21+b)
      },
      label:()=>UI.toolCard(D,price),
      use(){
        if(!W.things.includes(this))return;
        const R=Game.run;
        if(R.gold<price)return UI.no('金币不够');
        R.gold-=price;Game.take(this);
        const old=R.tool,hp=P.hp;
        R.tool=item;refresh();
        // A previously carried item cannot grant its equip health twice.
        if(item.worn)P.hp=Math.min(P.hp,hp);
        if(old){old.worn=true;Tools.put(old.id,x,0,old)}
        Sound.fx('pick');spark(x,y-12,14,[color,'#ffffff'],90);
        UI.toast('拿到道具：'+D.name+(Touch.on?'':'，按 '+Bind.of('tool')+' 使用'))
      },
      get alt(){return !price&&Tools.canSalvage(D)?this.split:null},
      split(){
        if(W.things.includes(this)&&Tools.salvage(D,x,y))Game.take(this)
      }};
    W.things.push(t);
    return t
  },
  // Extra active effects live on their own tool and expire even after switching heroes.
  block(){
    const T=Game.run?.tool;
    if(!(T?.ward>0))return false;
    T.ward=0;P.inv=TOOL(T.id).inv;
    Relic.show('fx_ward',7,P.x,P.y-17,55,{on:P,dy:-17});
    spark(P.x,P.y-12,18,['#e5ffff','#69c6ff','#ffd46e'],120,.4);
    Sound.fx('parry');return true
  },
  drawWard(){
    const T=Game.run?.tool;
    if(T?.ward>0){
      const r=17+Math.sin(P.anim*6);
      dotRing(P.x,P.y-11,r,'#80deff',46,1,P.anim);
      dotRing(P.x,P.y-11,r+1,'#ffffff',10,1,-P.anim);
      stamp('tl_aegis',P.x-8,P.y-44)
    }
    if(T?.drain>0){
      dotRing(P.x,P.y-1,13,'#ff5168',23,.27,P.anim);
      stamp('tl_chalice',P.x-8,P.y-43)
    }
  },
  leech(damage){
    const T=Game.run.tool;
    if(!(T?.drain>0)||P.dead||P.hp>=ST.maxHp)return;
    const D=TOOL(T.id);
    T.fraction+=damage*D.ratio;
    const n=Math.min(Math.floor(T.fraction),T.left,ST.maxHp-P.hp);
    if(n<=0)return;
    T.fraction-=n;T.left-=n;P.hp+=n;
    if(T.left<=0)T.drain=0;
    number(P.x,P.y-26,'+'+Math.round(n),'#80e890');
    spark(P.x,P.y-12,6,['#ff4664','#ffb8c0'],48,.35,-65)
  },
  nearby(r){
    return Relic.near(P.x,P.y-10,r).filter(f=>!f.fall&&!View.off(P,f,26))
  },
  aegis(D){
    Game.run.tool.ward=D.t;Sound.fx('shine');
    Relic.show('fx_ward',7,P.x,P.y-17,55,{on:P,dy:-17})
  },
  chalice(D){
    Object.assign(Game.run.tool,{drain:D.t,left:D.cap,fraction:0});
    Sound.fx('soul');spark(P.x,P.y-8,20,['#fe4264','#ffb8bd'],75,.5,-80)
  },
  // Half-sprites mirrored around the brass pressure plate, from open to latched.
  STEEL:{'#':'#110e1b',w:'#fffbee',s:'#aec4d4',b:'#59637e',g:'#ffca65',r:'#b46030'},
  JAWS:[
    ['..#.#...','.#w#w###','#ws#ssbb','#sbs##gg','#bw#w#rr','.#sssb##','..##bsgb','....####'],
    ['..##....','.#ww#...','.#ss#.#.','.#bsw#w#','.#sbssbb','..#bs#gg','..#sb#rr','...#bsgb','....####'],
    ['.....###','....#wws','...#ws##','...#sb#w','...#bss#','...#sb#w','...#bsb#','....#sb#','....#bsg','.....###'],
    ['.....###','....#wsb','....#s#w','....#bs#','....#sbw','....#sb#','....#bsg','.....###']
  ],
  jawtrap(D){
    const x=P.x,y=P.on?P.y:under(x,P.y),dz=P.dz??32;
    const active=W.zones.filter(z=>z.trap&&!z.snap);
    if(active.length>=D.limit)W.zones.splice(W.zones.indexOf(active[0]),1);
    Sound.fx('pick');
    W.zones.push({trap:true,t:0,life:Infinity,ox:x,dz,step(z){
      if(z.snap)return;
      const f=W.foes.find(e=>e.hp>0&&!e.gone&&!e.fall&&(!View.active||Math.abs(e.dz-dz)<14)
        &&overlap([x-7,y-5,x+7,y+2],boxOf(e,e.d.body)));
      if(!f)return;
      z.snap=z.t;z.life=z.t+.32;
      Relic.hurt(f,D.dmg,{brk:D.brk,kb:30,dir:sign(f.x-x)||1});
      Sound.fx('crack');shake(3);
      spark(x,y-4,12,['#fffad6','#d3efff','#ff9240'],78,.23)
    },draw(z){
      const age=z.t-z.snap,frame=!z.snap?0:age<.045?1:age<.105?2:3;
      const rows=Tools.JAWS[frame],X=Math.round(x),Y=Math.round(y);
      for(let r=0;r<rows.length;r++)for(let i=0;i<8;i++){
        const c=Tools.STEEL[rows[r][i]];
        if(!c)continue;
        g.fillStyle=c;
        g.fillRect(X+i-7,Y+r-rows.length+1,1,1);
        if(i!==7)g.fillRect(X+7-i,Y+r-rows.length+1,1,1)
      }
    }})
  },
  websac(D){
    const start=P.x,sy=P.y-12,x=clamp(start+P.dir*D.reach,10,W.w-10),y=under(x,P.y),dz=P.dz;
    Sound.fx('swing');
    W.zones.push({t:0,life:D.t+.35,ox:x,dz,back:true,step(z){
      if(z.t<.35||z.open)return;
      z.open=true;Sound.fx('splat');
      for(const f of Relic.near(x,y-8,D.r)){
        if(f.fall||f.d.dummy||View.active&&Math.abs(f.dz-dz)>26)continue;
        f.web=Math.max(f.web||0,f.d.boss?D.t/2:D.t);
        if(!f.d.boss){f.act=null;f.warn=0;f.special=null;f.vx=0}
      }
      spark(x,y-6,24,['#e7ffff','#b0ceda'],105,.42)
    },draw(z){
      const u=Math.min(1,z.t/.35);
      if(u<1)return stamp('tl_websac',lerp(start,x,u)-8,lerp(sy,y-6,u)-Math.sin(u*Math.PI)*24-8);
      const r=D.r*Math.min(1,(z.t-.35)*9);
      g.save();g.globalAlpha=Math.min(.85,(z.life-z.t)*3);
      for(let j=0;j<10;j++){
        const a=j*Math.PI/5;
        for(let i=0;i<r;i+=1.5){
          g.fillStyle='#d5e5f6';g.fillRect(Math.round(x+i*Math.cos(a)),Math.round(y-2+i*Math.sin(a)*.22),2,1)
        }
      }
      for(let i=1;i<4;i++)dotRing(x,y-2,r*i/3,'#f3fbff',i*38,.22);
      g.restore()
    }})
  },
  tempest(D){
    if(!this.nearby(D.r).length){UI.no('附近没有目标');return false}
    W.zones.push({t:0,life:D.n*D.t,n:0,step(z){
      if(z.n>=D.n||z.t<z.n*D.t)return;
      z.n++;
      const f=Tools.nearby(D.r)[0];
      if(f)Charm.bolt(f,D.dmg)
    }})
  },
  starfall(D){
    const foe=this.nearby(D.reach)[0];
    if(!foe){UI.no('附近没有目标');return false}
    const x=foe.x,y=under(x,foe.y),dz=foe.dz,dir=P.dir;
    Sound.fx('rumble');
    W.zones.push({t:0,life:D.t+.85,x,y,ox:x,dz,step(z){
      if(z.t<D.t||z.hit)return;
      z.hit=true;shake(9);Sound.fx('boom');Game.stop=.09;
      Relic.boom(x,y,dz);Fire.burst(x,y,8,14);
      spark(x,y-6,44,Fire.COL,190,.62,250,2);
      if(Pit.boss)Pit.playerHit([x-D.r,y-40,x+D.r,y+2],dz);
      for(const f of Relic.near(x,y-10,D.r))if(!View.active||Math.abs(f.dz-dz)<32)
        Relic.hurt(f,D.dmg,{kb:180,brk:D.brk,dir:sign(f.x-x)})
    },draw(z){
      if(z.t<D.t){
        const u=z.t/D.t;
        MeteorGround.draw(x,y,D.r,u,0);
        g.save();g.translate(Math.round(x+dir*78*(1-u*u)),Math.round(y-176*(1-u*u)));
        g.scale(dir*1.6,1.6);cell('fx_meteor',6,u*12%6,0,0,{ax:18,ay:104});g.restore()
      }else{
        MeteorGround.draw(x,y,D.r,1,z.t-D.t)
      }
    }})
  },
  // ---- what they do
  bomb(D){const s={x:P.x+P.dir*8,y:P.y-14,vx:P.dir*105+P.vx*.25,vy:-150},boom=()=>{Sound.fx('boom');shake(7);Game.stop=Math.max(Game.stop,.08);spark(s.x,s.y-4,46,['#fff2b8','#ffc850','#f0803c','#a83c28'],220,.55,120,2);Relic.boom(s.x,Math.min(under(s.x,s.y-4),s.y+28),P.dz);Feel.light(s.x,s.y,'w',.4);blast(s.x,s.y,D.r,D.dmg*powerUp(),{kb:D.kb,brk:D.brk,fire:true});};Sound.fx('swing');
    W.zones.push({t:0,life:3,step(z,dt){s.vy+=520*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;const X=clamp(s.x,1,W.w-1);if(Math.random()<.5)spark(s.x,s.y-6,1,['#fff2b8','#ffc850'],30,.25);if(s.y>=W.groundAt(X)-3||X!==s.x||z.t>.06&&caught([s.x-5,s.y-5,s.x+5,s.y+5]).length){s.x=X;s.y=Math.min(s.y,W.groundAt(X)-3);z.t=9;boom()}},draw(){g.drawImage(IMG.tl_bomb,Math.round(s.x)-6,Math.round(s.y)-7,12,12)}})},
  /** a wind that walks: whoever is light enough is lifted off his feet, carried round it, now before it and now behind, and thrown out when it bursts (its picture: art/winds.py) */
  gust(D){const END=D.t,s={x:P.x+P.dir*18,y:P.y,d:P.dir,dz:P.dz},wid=new Map,held=new Map,box=()=>[s.x-28,s.y-70,s.x+28,s.y+6],light=f=>!f.d.boss&&!f.d.dummy&&!(f.d.armor&&!(f.broken>0));
    const bits=Array.from({length:11},(_,i)=>({a:rnd(0,6.28),v:rnd(8,12),h:rnd(6,74),up:rnd(10,26),c:pick([['#7d9f4b','#4c6c3c'],['#e0a848','#9c6030'],['#c8c0a8','#7c7468']]),n:i%3?3:4}));
    const bit=(b,z)=>{const u=b.h/80,r=(9+27*u**1.4)*Math.min(1,z.t*4)*(z.t>END?1+(z.t-END)*5:1),x=Math.round(s.x+Math.cos(b.a)*r),y=Math.round(s.y-6-b.h+Math.sin(b.a)*r*.25);// leaves and straw, turning over as they fly
      const w=Math.max(1,Math.round(b.n*Math.abs(Math.cos(b.a*1.5+b.v))+.6)),k=Math.sin(b.a*1.5)>0?0:1;g.fillStyle='#141c2c';g.fillRect(x-1,y,w+2,1);g.fillRect(x,y-1,w,3);g.fillStyle=b.c[k];g.fillRect(x,y,w,1)};
    const all=(z,near)=>{if(z.t<END+.22)for(const b of bits)if(Math.sin(b.a)>=0===near&&b.h<z.t*300)bit(b,z)},smooth=fn=>{const X=Math.round(s.x),Y=Math.round(s.y),x=s.x,y=s.y;g.save();g.nudge(x-X,y-Y);s.x=X;s.y=Y;fn();s.x=x;s.y=y;g.restore()};
    Sound.fx('whoosh');shake(3);puff(s.x,s.y,8);
    const Z={t:0,life:END+.34,at:s,ox:s.x,dz:P.dz,step(z,dt){if(z.t<END)s.x=clamp(s.x+s.d*(z.t<1.5?92:30)*Math.min(1,z.t*5)*dt,14,W.w-14);z.ox=s.x;const G=under(s.x,Math.min(P.on?P.y:1e9,s.y)-4);s.y+=clamp(G-s.y,-260*dt,260*dt);
        for(const b of bits){b.a+=b.v*dt;b.h+=b.up*dt;if(b.h>78)b.h=5}if(Math.random()<.3)puff(s.x+rnd(-14,14),s.y,1,-s.d);
        if(z.t<END)for(const f of caught(box())){if(light(f)&&!held.has(f))held.set(f,{a:Math.atan2(.2,f.x-s.x),h:rnd(20,40),t:0});if(!held.has(f)||held.get(f).t>.12)if(z.t-(wid.get(f)??-9)>D.interval){wid.set(f,z.t);Feel.still=true;hurtFoe(f,D.dmg*powerUp(),{kb:0,dir:s.d,by:'left',brk:3});Feel.still=false}}
        for(const[f,o]of held){if(f.hp<=0||f.gone||z.t>=END){held.delete(f);continue}o.t+=dt;o.a+=9.5*dt;const k=Math.min(1,o.t*4),r=(9+o.h*.34)*(.4+.6*k),x=clamp(s.x+Math.cos(o.a)*r,f.hw,W.w-f.hw),y=Math.min(s.y,W.groundAt(x))-o.h*k+Math.sin(o.a)*3;f.x=lerp(f.x,x,Math.min(1,dt*(6+o.t*40)));f.y=lerp(f.y,y,Math.min(1,dt*(6+o.t*30)));
          Object.assign(f,{vx:0,vy:0,on:null,act:null,air:null,kick:null,fell:0,swirl:W.t+.1,dir:Math.sin(o.a)>0?-1:1});f.stun=Math.max(f.stun,.2);if(View.active)f.dz=s.dz}
        if(z.t>=END&&!z.e){z.e=1;Sound.fx('whoosh');shake(5);puff(s.x,s.y,12);spark(s.x,s.y-34,26,['#ffffff','#b0e4d6','#62b0b0'],190,.45,80,2);for(const f of caught(box()))hurtFoe(f,D.dmg*2*powerUp(),{kb:190,dir:light(f)?sign(f.x-s.x)||s.d:s.d,by:'left',brk:6})}},
      draw(z){const i=z.t<.25?z.t/.05|0:z.t<END?5+((z.t-.25)*16|0)%8:13+Math.min(4,(z.t-END)/.068|0);smooth(()=>{g.drawImage(IMG.fx_whirl,i*112,0,112,98,s.x-56,s.y-93,112,98);all(z,true)});for(const[f,o]of held)if(Math.sin(o.a)>=0&&f.hp>0)drawFoe(f)}};
    W.zones.push({t:0,life:Z.life,back:true,dz:P.dz,get ox(){return s.x},draw(z){smooth(()=>{g.fillStyle='rgba(20,16,28,.28)';g.fillRect(s.x-20,s.y-1,40,3);all(z,false)})}},Z)},
  scroll(D){const d=P.dir,x0=P.x;Sound.fx('boom');shake(3);W.zones.push({t:0,life:D.n*.05+.5,i:0,hit:new Set,step(z){while(z.i<D.n&&z.t>=z.i*.05){const x=x0+d*(16+z.i++*15);if(x<3||x>W.w-3){z.i=D.n;break}const y=under(x,P.y-20),n=z.i;W.zones.push({t:0,life:.6,glow:n%3?undefined:'w',x,y:y-10,draw(q){const[k,low]=Fire.grow(q.t,.6,n%3!==1);Fire.draw([[x-4,y+1,k==='l'?'m':k,n*3+1,low],[x+3,y+1,k,n*3+2,low],[x+7,y+2,'s',n*5,low]],q.t)}});if(n%2)spark(x,y-16,3,Fire.COL,50,.5,-60);
        for(const f of caught([x-9,y-34,x+9,y+4]))if(!z.hit.has(f)){z.hit.add(f);hurtFoe(f,D.dmg*powerUp(),{kb:80,dir:d,by:'left',fire:true,brk:6})}}}})},
  frost(D){Sound.fx('glass');Sound.fx('shine');shake(3);const x=P.x,y=P.y-9;spark(x,y,40,['#ffffff','#e4f8ff','#7cc4f0'],190,.5,60,2);Relic.rime(x,under(x,P.y));for(const f of[...W.foes])if(f.hp>0&&Math.hypot(f.x-x,(f.y-9-y)*.8)<D.r+f.d.body[2]){hurtFoe(f,D.dmg*powerUp(),{dir:sign(f.x-x),by:'left',brk:4});chill(f,D.t)}},
  drum(D){
    const x=P.x,y=P.y-9;
    P.buffs.push({stat:'attack',drum:true,add:D.add,t:D.t,duration:D.t});
    blast(x,y,D.r,D.dmg,{kb:210,brk:8});
    Sound.fx('warDrum');shake(5);
    spark(x,y,18,['#ffe492','#ff8032','#f03631'],98,.38,-45);
    W.zones.push({t:0,life:.58,ox:x,dz:P.dz,draw(z){
      Tools.drumWave(Math.round(x),Math.round(y),D.r,z.t)
    }})
  },
  // Two echoes share one impact. The second ring deals no extra damage.
  drumWave(x,y,r,t){
    g.save();
    for(const delay of [0,.14]){
      const u=(t-delay)/.44;
      if(u<0||u>=1)continue;
      const radius=Math.round(9+(r-9)*(1-(1-u)**3));
      const h=Math.round(radius*(View.active?.33:.45)),cy=y+(View.active?8:3);
      const weight=delay?2:4;
      g.globalAlpha=Math.min(1,(1-u)*2.4)*(delay?.7:1);
      for(const d of [-1,1]){
        for(let j=-h;j<=h;j++){
          const v=j/h,dx=Math.round(radius*Math.sqrt(1-v*v));
          if(dx<11||Math.abs(v)>.91||(!View.active&&j>6))continue;
          const w=Math.max(1,Math.round(weight*(1-u)*1.7));
          const bar=(offset,len,c)=>{
            g.fillStyle=c;g.fillRect(x+d*(dx-offset)-(d>0?len:0),cy+j,len,1)
          };
          bar(-1,w+4,'#a0242a');bar(0,w+2,'#ff7029');bar(0,w,'#ffd657');
          if(Math.abs(v)<.62)bar(0,1,'#fffbd2');
        }
        for(let i=0;i<9;i++){
          const a=(i-4)*.24,rad=radius+(i*11%9)-3;
          if(!View.active&&a>.2)continue;
          const len=Math.round((12+i*7%13)*(1-u));
          for(let n=0;n<len;n++){
            g.fillStyle=n<3?'#fff3ac':n<len*.6?'#ffad31':'#da3822';
            g.fillRect(x+d*Math.round((rad-n)*Math.cos(a)),cy+Math.round((rad-n)*Math.sin(a)*.45),1,n<len*.35?2:1)
          }
        }
      }
    }
    g.restore()
  },
  drumAura(b){
    const x=Math.round(P.x),y=Math.round(P.y),t=b.duration-b.t;
    const pulse=Math.max(0,1-(t%.8)*3);
    g.save();g.globalAlpha=Math.min(1,b.t*2);
    for(const d of [-1,1]){
      for(let i=0;i<4;i++){
        const u=(t*(1.24+i*.12)+i*.31+(d>0?.21:0))%1;
        const a=x+d*(7+Math.round(4*Math.sin(u*3+i*.85)));
        const top=y-Math.round(u*(18+pulse*6)),len=Math.round((1-u)*(6+pulse*6));
        g.fillStyle='#a51c2a';g.fillRect(a-1,top-len,3,len+1);
        g.fillStyle=u>.68?'#ffdb56':'#ff6720';g.fillRect(a,top-len-1,1,len+1);
        if(len>2){g.fillStyle='#fff4a8';g.fillRect(a,top-2,1,3)}
      }
    }
    // A small crescent below the feet follows jumps and depth changes.
    for(let j=-12;j<=12;j++){
      const v=Math.round(j*j/48);
      g.fillStyle='#bc2921';g.fillRect(x+j,y-v,1,2);
      g.fillStyle=pulse>.55?'#fff5a8':'#ffb632';g.fillRect(x+j,y-v,1,1)
    }
    g.restore()
  },
  clock(){const L=P.cds[P.cur];P.cds[P.cur]=[0,0,0];P.swapCd=0;P.charges=ST.dashes;Sound.fx('shine');spark(P.x,P.y-10,14,['#ffffff','#ffd860','#add8ef'],90,.5,-60);Relic.show('fx_sands',11,P.x,P.y-40,60,{on:P,dy:-40,front:true})}};
/** freeze somebody; bosses only slow down, and not for long */
function chill(f,t){if(f.hp<=0||f.d.dummy)return;f.freeze=Math.max(f.freeze,f.d.boss?t*.5:t);spark(f.x,f.y-8,8,['#e4f8ff','#7cc4f0'],70,.4)}
// ---- hearts: dropped healing. They fall from whoever is beaten, lie where they land, and are taken by touching them; with full life they stay for later
const Heart={
  // what one gives back: from a foe, from a boss at half his life, for the boss halfway, for the boss at the end of a chapter. Regular rooms use the chapter clear reward
  N:Balance.hearts.small,HALF:Balance.hearts.halfBoss,MID:Balance.hearts.midBoss,LAST:Balance.hearts.endBoss,
  /** Each kill contributes to the next heart. Armour and shields use the higher base rate. */
  odds:e=>Balance.heartOdds(e.d,ST.count('fang')),
  from(e){const R=Game.run;if(W.room==='yard')return;R.luck=(R.luck??Math.random())+this.odds(e);if(R.luck>=1){R.luck-=1;this.drop(e.x,e.y-8,this.N,e.dz)}},
  /** `near`: from how far away it comes to him by itself */
  drop(x,y,n,dz,vx=rnd(-45,45),near=36){W.zones.push({t:0,life:1e9,back:true,heart:n,x:clamp(x,8,W.w-8),y,vx,vy:-rnd(120,180),dz,ox:x,step(z,dt){const want=!P.dead&&P.hp<ST.maxHp&&z.t>.35,dx=P.x-z.x,dy=P.y-9-z.y,far=View.active?Math.abs((z.dz??P.dz)-P.dz):0,q=Math.hypot(dx,dy,far);
      if(want&&q<15){z.t=2e9;Sound.fx('pick');healHero(z.heart);return}
      if(want&&q<near){const v=near>36?320:150;z.x+=dx/q*v*dt;z.y+=dy/q*v*dt;if(z.dz!==undefined&&View.active)z.dz+=clamp(P.dz-z.dz,-1.5,1.5);z.vx=z.vy=0;z.ox=z.x;return}
      const f=under(z.x,z.y)-4;z.vy=Math.min(z.vy+520*dt,300);z.x=clamp(z.x+z.vx*dt,8,W.w-8);z.y+=z.vy*dt;z.ox=z.x;if(z.y>=f&&z.vy>0){z.y=f;z.vy=z.vy>90?-z.vy*.35:0;z.vx*=.45}},
    draw(z){const big=z.heart>12,b=z.vy?0:Math.sin(W.t*3.2+z.ox)*1.4-2,f=under(z.x,z.y);g.fillStyle='rgba(20,16,28,.3)';g.fillRect(Math.round(z.x)-5,f,10,2);stamp('rw_heart',z.x-6,z.y-8+b);if(big&&(W.t*3|0)%3===0){g.fillStyle='#fff';g.fillRect(Math.round(z.x)+5,Math.round(z.y-9+b),1,3);g.fillRect(Math.round(z.x)+4,Math.round(z.y-8+b),3,1)}}})},
  /** a boss is a long fight: he loses one, at half his life */
  boss(e){if(!e.heart&&e.hp>0&&e.hp<=e.max/2){e.heart=true;this.drop(e.x,e.y-26,this.HALF,e.dz,rnd(40,80)*(Math.random()<.5?-1:1))}}};


const MeteorGround={
  draw(x,y,r,u,t){
    const l=Arsenal.line,fade=clamp((.85-t)*2.8,0,1);
    g.save();g.translate(Math.round(x),Math.round(y));
    for(let j=-6;j<=6;j++){
      const w=Math.round(r*Math.sqrt(1-j*j/42));
      g.fillStyle=t?'#260f1b':'#a62712';g.globalAlpha=fade*(t?.8:.32+u*.27);
      g.fillRect(-w,j,w*2,1)
    }
    for(const d of [-1,1]){
      g.globalAlpha=fade;
      for(let j=0;j<7;j++){
        const nodes=d>0?[0,2,-2,0,3,-1,1,-2]:[0,-2,1,2,-1,2,-2,0];
        const a=d*j*8,b=nodes[j],c=a+d*(3+j%4),h=b+(j%3===1?-2:1);
        for(const [color,size] of [['#491324',3],['#f34a14',2],[u>.7&&t<.26?'#fff6a0':'#ff9c24',1]]){
          l(a,b,c,h,color,size);l(c,h,a+d*8,nodes[j+1],color,size);
          if(j%2===1)l(c,h,c+4*d,h+(j===3?-4:3),color,Math.max(1,size-1))
        }
        const v=(u*28+t*64+j*13)%19|0;
        g.fillStyle=j%2?'#ffe05a':'#ff7623';g.fillRect(c,-v,1,3)
      }
      if(!t){
        const edge=Math.round(r*(1-u));
        for(const b of [r,edge]){
          const X=d*b;
          for(let k=0;k<4;k++){
            const height=Math.round((4-k)*(2.5+Math.sin(u*16+d)));
            g.fillStyle=k<2?'#ff6b15':'#ffbe27';
            g.fillRect(X-d*k,-height,1,height);
            g.fillStyle='#ffec8c';g.fillRect(X-d*k,-height+1,1,2)
          }
        }
      }
    }
    if(!t){
      g.globalAlpha=.7+u*.3;
      for(let j=-4;j<=4;j++){
        const w=(5-Math.abs(j))*Math.round(2+u*3);
        g.fillStyle=Math.abs(j)<2?'#fffac6':'#ff941c';g.fillRect(-w,j,w*2,1)
      }
    }
    g.restore()
  }
};
