// Active tools: world positions are fixed on cast unless a zone explicitly follows its owner.
const Arsenal={
  zone(life,step,draw,x=P.x,dz=P.dz){
    const z={t:0,life,ox:x,dz:dz??32,step,draw};W.zones.push(z);return z
  },
  near(x,y,r,z){return Relic.near(x,y,r).filter(f=>!f.fall&&!View.off(z,f,22))},
  hit(f,D,dir,kb=20){Relic.hurt(f,D.dmg,{dir,kb,brk:D.brk||0})},
  line(x,y,X,Y,c,w=1){
    const n=Math.ceil(Math.max(Math.abs(X-x),Math.abs(Y-y)))||1;
    g.fillStyle=c;
    for(let i=0;i<=n;i++)g.fillRect(Math.round(lerp(x,X,i/n)),Math.round(lerp(y,Y,i/n)),w,w)
  },
  spear(x,y,a,c='#c6efff'){
    const l=Arsenal.line,u=Math.cos(a),v=Math.sin(a);
    l(x-19*u,y-19*v,x,y,'#201629',3);l(x-19*u+1,y-19*v+1,x+1,y+1,'#df964d');
    for(const d of [-1,1])l(x+4*u,y+4*v,x-4*u+d*v*3,y-4*v-d*u*3,c,2);
    l(x-2*u,y-2*v,x+5*u,y+5*v,'#fffde0')
  },
  pull(f,x,max){
    if(f.d.boss||f.d.dummy||f.fall||f.hp<=0)return;
    const nx=clamp(f.x+clamp(x-f.x,-max,max),f.hw,W.w-f.hw);
    if(W.groundAt(nx)>=f.y-3)f.x=nx
  },
  launch(f,dir){
    if(f.hp<=0||f.d.boss||f.d.dummy||flies(f))return;
    f.act=f.special=null;f.warn=0;f.stun=.78;f.on=null;f.vy=-195;f.air={vx:dir*48,hit:new Set([f])}
  },
  wave(x,y,r,c,dz=P.dz){
    this.zone(.32,null,z=>{
      const u=z.t/z.life;
      dotRing(x,y,r*Math.sqrt(u),c,56,.55);
      if(u<.6)dotRing(x,y,r*u,'#fff7cb',36,.52)
    },x,dz)
  },
  field(D,c,follow,draw){
    const x=clamp(P.x+P.dir*42,5,W.w-5),y=under(x,P.y),hits=new Map();
    this.zone(D.t,(z,dt)=>{
      if(follow){z.ox=P.x;z.dz=P.dz}
      for(const f of Arsenal.near(z.ox,follow?P.y-10:y-5,D.r,z)){
        if(!follow&&Math.abs(f.y-y)>16||z.t<(hits.get(f)||0))continue;
        hits.set(f,z.t+D.interval-.0001);
        Arsenal.hit(f,D,sign(f.x-z.ox),0);spark(f.x,f.y-7,4,c,50,.2)
      }
    },z=>draw(z,z.ox,follow?P.y-10:y),follow?P.x:x)
  },
  rush(D,delay,ride){
    const d=P.dir,origin=P.x-(ride?d*30:0),base=P.y-10,hit=new Set();
    const speed=ride?278:350;
    this.zone(delay+(D.reach+(ride?30:0))/speed,(z,dt)=>{
      if(z.t<delay)return;
      if(!z.go){z.go=true;Sound.fx(ride?'dash':'bow')}
      z.ox=origin+d*(z.t-delay)*speed;
      z.y=ride?W.groundAt(z.ox)-11:base;
      for(const f of Arsenal.near(z.ox,z.y,ride?14:6,z)){
        if(hit.has(f))continue;
        hit.add(f);Arsenal.hit(f,D,d,ride?40:22);
        spark(f.x,f.y-9,6,['#86ffff','#faffff'],66,.25)
      }
    },z=>{
      if(!z.go)return;
      if(ride)Arsenal.rider(z.ox,z.y+11,d,z.t-delay);
      else Arsenal.spear(z.ox,z.y,d===1?0:Math.PI)
    },origin)
  },
  rider(x,y,d,t){
    const l=this.line;
    g.save();g.translate(Math.round(x),Math.round(y));g.scale(d,1);
    const phase=t*24,up=Math.round(Math.sin(phase)*1.5);
    for(let i=0;i<5;i++){
      const v=-9-i*3;l(-7,v,-17-Math.round(6*Math.sin(phase+i)),v+3,i%2?'#4591dd':'#87fffc',2)
    }
    for(const a of [-1,1])for(const b of [-1,1]){
      const k=a*8,h=k+b*Math.round(Math.sin(phase+a)*6);
      l(k,-9+up,h,-5,b>0?'#5ccccf':'#36569b',3);
      l(h,-5,h+a*3,-1-Math.round(Math.max(0,b*Math.cos(phase+a))*4),'#aefff9',2)
    }
    g.translate(0,up);
    const pal={k:'#111732',b:'#23438d',m:'#218db5',c:'#65f0eb',w:'#ecffff'};
    const horse=['.....................c..c..','....................cwccc..','..................ccwwwwcc.','................ccwcbcwkbcc','...............cwcmbbccmmcc','...ccccccccccccwcmmbb..ccc.','.ccwwwwwwwwwwwwcmbbb.......','cwcmmmmmmmmmmmcmbbb........','cmbbbbbbbbbbbbbbb..........','.bbbkkkbbbbbbbk............'];
    horse.forEach((s,j)=>{for(let i=0;i<s.length;i++)if(pal[s[i]]){g.fillStyle=pal[s[i]];g.fillRect(i-13,j-18,1,1)}});
    sprite('soldier_idle',0,-2,-11-lift('soldier_idle'),{over:.78,overColor:'#53cfe8'});
    this.spear(22,-19,0);g.restore()
  },
  echo(f,n){
    const mask=P.buffs.find(b=>b.shade);if(!mask||f.hp<=0)return;
    const d=P.dir;
    this.zone(.32,z=>{
      if(z.hit||z.t<.16)return;
      z.hit=true;
      if(f.hp<=0||f.gone||!W.foes.includes(f))return;
      hurtFoe(f,Math.round(n*mask.shade),{by:'left',dir:d,dot:true,kb:0});
      spark(f.x,f.y-8,6,['#efadff','#a359ff'],69,.22)
    },z=>{
      if(z.t<.13)return;
      const x=f.x+d*(z.t-.2)*88;
      this.line(x-6*d,f.y-1,x+6*d,f.y-19,'#9041e6',3);
      this.line(x-6*d,f.y-1,x+6*d,f.y-19,'#f6cef9')
    },f.x,f.dz)
  }
};
Object.assign(Tools,{
  javelin(D){Arsenal.rush(D,0,false)},
  horn(D){
    Sound.fx('roar');for(let i=0;i<D.n;i++)Arsenal.rush(D,i*D.interval,true)
  },
  spring(D){
    Sound.fx('jump');blast(P.x,P.y-4,D.r,D.dmg,{kb:105});
    Arsenal.wave(P.x,P.y,D.r,'#7cf4ce');endAct();P.dash=P.push=P.on=null;P.vy=-310;P.jumpT=0;P.coyote=0;
    P.buffs.push({spring:true,t:.3});puff(P.x,P.y,10)
  },
  pepper(D){
    const x=P.x+P.dir*30,y=P.y-10;
    Sound.fx('puff');spark(x,y,64,['#ffad44','#ed5342','#ffd983'],85,.52,24,2);
    for(const f of Arsenal.near(x,y,D.r,P)){
      Arsenal.hit(f,D,P.dir);
      if(!f.d.boss&&!f.d.dummy&&f.hp>0){f.stun=D.t;f.act=f.special=null;f.warn=0;f.vx=0}
    }
  },
  buckler(D){Buckler.raise(D)},
  oil(D){
    Sound.fx('boom');Arsenal.field(D,'#ff922e',false,(z,x,y)=>{
      for(let i=-8;i<=8;i++){
        const h=4+Math.round(8*(.5+.5*Math.sin(i*9+z.t*18)));
        inkRect(Math.round(x)+i*4-2,y-h,4,h,'#c63527');
        inkRect(Math.round(x)+i*4-1,y-h+3,2,h-2,'#ffc549')
      }
    })
  },
  swords(D){
    Sound.fx('shine');
    const hits=new Map();
    Arsenal.zone(D.t,z=>{
      z.ox=back.ox=P.x;z.dz=back.dz=P.dz??32;
      for(const f of Arsenal.near(P.x,P.y-10,D.r,z)){
        if(z.t<(hits.get(f)||0))continue;
        hits.set(f,z.t+D.interval-.0001);
        const hp=f.hp;
        Arsenal.hit(f,D,sign(f.x-P.x),0);
        if(f.hp<hp)FlyingBlades.cut(f,z.t)
      }
    },z=>FlyingBlades.draw(z,false));
    const back=Arsenal.zone(D.t,null,z=>FlyingBlades.draw(z,true));
    back.back=true
  },
  hook(D){
    const d=P.dir,f=this.nearby(D.r).find(e=>(e.x-P.x)*d>0);
    if(!f){UI.no('前方没有目标');return false}
    Sound.fx('swing');
    Arsenal.zone(.58,(z,dt)=>{
      if(z.t<.16||f.hp<=0)return;
      if(!z.hit){Arsenal.hit(f,D,-d,0);Sound.fx('crack');z.hit=true}
      Arsenal.pull(f,P.x+d*18,dt*420)
    },z=>{
      const u=Math.min(1,z.t/.16),x=lerp(P.x,f.x,u),y=lerp(P.y-10,f.y-9,u);
      Arsenal.line(P.x,P.y-10,x,y,'#292038',3);Arsenal.line(P.x,P.y-10,x,y,'#c2cee0');
      stamp('tl_hook',x-8,y-8)
    })
  },
  glacier(D){
    const hit=new Set(),d=P.dir;
    Sound.fx('glass');
    for(let i=0;i<D.n;i++){
      const x=Math.round(P.x)+d*(18+i*21),y=under(x,P.y);
      if(x<0||x>W.w)break;
      const delay=i*.105;
      Arsenal.zone(delay+.65,z=>{
        const t=z.t-delay;
        if(t<0)return;
        if(t>=.08&&!z.go){
          z.go=true;
          shake(i===D.n-1?4:2);
          if(i%2===0)Sound.fx('crack');
          spark(x,y-2,10,Glacier.colors,94,.37,200);
          const box=[x-14,y-32,x+14,y+2];
          Studio.mark(box,'#8cfbff');
          for(const f of W.foes){
            if(hit.has(f)||f.hp<=0||f.fall||f.gone||View.off(z,f,22)||!overlap(box,boxOf(f,f.d.body)))continue;
            hit.add(f);
            const hp=f.hp;
            Arsenal.hit(f,D,d,0);
            if(f.hp<hp&&f.hp>0)Glacier.lift(f,d,D.t)
          }
        }
        if(t>.44&&!z.split){z.split=true;spark(x,y-16,12,Glacier.colors,80,.35,175)}
      },z=>Glacier.draw(x,y,d,i,z.t-delay),x)
    }
  },
  mist(D){
    const d=P.dir,x=P.x,y=P.y;let to=x;
    for(let i=1;i<=D.reach;i++){
      const u=x+i*d;
      if(u<P.hw||u>W.w-P.hw||W.groundAt(u+d*4)<y-3)break;
      to=u
    }
    for(const f of W.foes)if(f.hp>0&&!f.gone&&!f.fall&&!View.off(P,f,16)&&overlap([Math.min(x,to)-4,y-20,Math.max(x,to)+4,y],boxOf(f,f.d.body)))Arsenal.hit(f,D,d);
    endAct();P.dash=P.push=null;P.x=to;P.inv=Math.max(P.inv,D.t);Sound.fx('dash');
    for(let i=0;i<9;i++)spark(lerp(x,to,i/8),y-9,5,['#252037','#a675fb'],52,.46,-40,2)
  },
  totem(D){
    const x=P.x,y=under(x,P.y);Sound.fx('land');
    const pillar=Arsenal.zone(D.t+.05,z=>{
      if(z.t<(z.next??.2))return;
      z.next=(z.next??.2)+D.interval;
      const f=Arsenal.near(x,y-18,D.r,z)[0];if(!f)return;
      z.fired=z.t;Sound.fx('bow');const shot=Arsenal.zone(.7,(q,dt)=>{
        if(f.gone||f.hp<=0){q.life=0;return}
        const [a,b]=heart(f),dx=a-q.ox,dy=b-q.y;
        q.a=Math.atan2(dy,dx);
        if(Math.hypot(dx,dy)<8){Arsenal.hit(f,D,sign(dx),0);q.life=0;return}
        q.ox+=Math.cos(q.a)*dt*310;q.y+=Math.sin(q.a)*dt*310
      },q=>Arsenal.spear(q.ox,q.y,q.a),x,z.dz);
      shot.y=y-20;shot.a=Math.atan2(heart(f)[1]-shot.y,f.x-x)
    },z=>WarIdol.draw(x,y,z),x);
    pillar.back=true;
    puff(x,y,6)
  },
  abyss(D){
    const x=clamp(P.x+P.dir*D.reach,12,W.w-12),y=under(x,P.y)-13;
    Sound.fx('soul');
    Arsenal.zone(D.t,(z,dt)=>{
      const targets=Arsenal.near(x,y,D.r,z);
      for(const f of targets){
        if(z.t<D.t){Arsenal.pull(f,x,95*dt);continue}
        Arsenal.hit(f,D,sign(f.x-x),115)
      }
      if(z.t>=D.t){
        shake(6);Sound.fx('boom');
        Arsenal.zone(.35,null,q=>Rift.burst(x,y,D.r,q.t/.35),x,z.dz);
        spark(x,y,26,['#fff5ff','#b684f8','#7956e1'],140,.4)
      }
    },z=>Rift.draw(x,y,z.t,D.t),x)
  },
  shade(D){
    Sound.fx('swap');P.buffs=P.buffs.filter(b=>!b.shade);P.buffs.push({shade:D.ratio,t:D.t});
    spark(P.x,P.y-8,12,'#b880ff',76,.32)
  },
  gauntlet(D){
    const d=P.dir,x=Math.round(clamp(P.x+d*D.reach,10,W.w-10)),y=under(x,P.y);
    Sound.fx('rumble');
    Arsenal.zone(D.t+.74,z=>{
      if(!z.falling&&z.t>=D.t-.16){z.falling=true;Sound.fx('swing')}
      if(z.hit){z.back=z.t>D.t+.08;return}
      if(z.t<D.t)return;
      z.hit=true;Sound.fx('big');shake(7);Game.stop=Math.max(Game.stop,.045);
      if(Pit.boss)Pit.playerHit([x-D.r,y-40,x+D.r,y+2],z.dz);
      for(const f of Arsenal.near(x,y-12,D.r,z)){
        const dir=sign(f.x-x)||d;Arsenal.hit(f,D,dir,85);Arsenal.launch(f,dir)
      }
      spark(x,y-2,26,['#fff4ab','#ffb333','#ff7031'],155,.42,350,2)
    },z=>Titan.draw(x,y,d,D.r,z.t-D.t),x)
  },
  sun(D){
    const f=this.nearby(D.reach)[0];if(!f){UI.no('附近没有目标');return false}
    Sound.fx('shine');
    const side=sign(f.x-P.x)||P.dir;
    const sun=Arsenal.zone(D.interval*D.n+.08,z=>{
      if(P.dead){z.life=0;return}
      if(z.beat>=D.n||z.t<z.beat*D.interval+.1)return;
      z.beat++;
      const targets=Arsenal.near(z.cx,z.cy,D.reach,z.origin);
      if(!targets.includes(z.f))z.f=targets[0];
      if(!z.f)return;
      // Snapshot the impact so a kill never redirects the fading beam.
      z.ox=z.f.x;z.oy=z.f.y-10;z.dz=z.f.dz??32;z.shot=z.t;
      Sound.fx('crack');shake(2);
      for(const foe of Arsenal.near(z.ox,z.oy,D.r,z))Arsenal.hit(foe,D,sign(foe.x-z.ox),0);
      spark(z.ox,z.oy,10,['#ffd672','#fffaea'],86,.23,105)
    },z=>Dawn.draw(z),f.x,f.dz);
    Object.assign(sun,{f,beat:0,back:true,sx:P.x-side*18,sy:P.y-54,cx:P.x,cy:P.y-10,origin:{dz:P.dz??32},shot:-1})
  }
});

const Dawn={
  draw(z){
    const x=Math.round(z.sx),y=Math.round(z.sy+2*Math.sin(z.t*8));
    const age=z.t-z.shot,pulse=Math.max(0,1-age/.17);
    const fade=clamp(Math.min(z.t*20,(z.life-z.t)*8),0,1);
    const l=Arsenal.line;
    g.save();
    if(pulse>0){
      const X=Math.round(z.ox),Y=Math.round(z.oy);
      const dx=X-x,dy=Y-y,len=Math.hypot(dx,dy)||1;
      for(const [w,c,a] of [[9,'#ff9730',.15],[7,'#ffbf27',.36],[5,'#ffdf43',.9],[3,'#fffba4',1],[1,'#ffffff',1]]){
        const r=Math.round((w-1)*pulse/2);
        g.globalAlpha=a*fade*Math.min(1,pulse*3);
        l(x-r,y-r,X-r,Y-r,c,2*r+1)
      }
      for(const d of [-1,1]){
        const v=4*d*pulse/len,u=.1+.5*(1-pulse);
        l(x+dx*u-dy*v,y+dy*u+dx*v,x+dx*(u+.31)-dy*v,y+dy*(u+.31)+dx*v,'#fff9bc')
      }
      for(let i=0;i<8;i++){
        const a=i*Math.PI/4,r=(i%2?10:17)*pulse;
        l(X,Y,X+r*Math.cos(a),Y+r*Math.sin(a),'#fffcd5',2)
      }
    }
    g.globalAlpha=fade;
    stamp('tb_sun',x-12,y-12);
    for(let i=0;i<8;i++){
      const a=z.t*2.8+i*Math.PI/4,c=Math.cos(a),s=Math.sin(a);
      const r=13+(i%2?1:4)+pulse*3;
      l(x+c*12,y+s*12,x+c*r,y+s*r,'#ffdc57')
    }
    for(let j=-5;j<=5;j++){
      const b=5-Math.abs(j);
      g.fillStyle=b<2?'#ffa722':b<4?'#ffeb65':'#ffffff';
      g.fillRect(x-b,y+j,2*b+1,1)
    }
    if(pulse>0){
      const w=Math.round(12*pulse);
      l(x-w,y,x+w,y,'#ffffff');l(x,y-w,x,y+w,'#ffffff')
    }
    g.restore()
  }
};

const Buckler={
  raise(D){
    Sound.fx('swing');
    const d=P.dir;
    W.zones=W.zones.filter(q=>!q.buckler);
    const z=Arsenal.zone(D.t+.14,q=>{
      q.ox=P.x;q.dz=P.dz??32;
      if(P.dead){q.life=0;return}
      if(q.t>=.23)q.dir=P.dir;
      if(q.t<.075||q.bashed)return;
      q.bashed=true;
      for(const f of Tools.nearby(D.r))if((f.x-P.x)*d>=0){
        Arsenal.hit(f,D,d,190);
        spark(f.x,f.y-8,8,['#d4f5ff','#ffcd68'],85,.23);
        q.struck=true
      }
      if(q.struck){shake(4);Sound.fx('hit');Game.stop=Math.max(Game.stop,.045)}
    },q=>Buckler.draw(q));
    Object.assign(z,{buckler:true,dir:d,guard:D.t,hitTime:-1});
  },
  offset(z){
    const t=z.t;
    return t<.065?7:t<.125?7+Math.round((t-.065)*150):t<.22?16-Math.round((t-.125)*64):10
  },
  intercept(s,B){
    const z=W.zones.find(q=>q.buckler);
    if(!z||P.dead||z.t>=z.guard||View.off(P,s,16))return false;
    const d=z.t>=.23?P.dir:z.dir,y=P.y-10,x=P.x+d*(this.offset(z)+5);
    if((s.x-P.x)*d<0||B[3]<y-12||B[1]>y+12||(d>0?B[0]>x:B[2]<x))return false;
    const v=clamp(s.y,y-10,y+10);
    z.hitTime=z.t;
    Game.stop=Math.max(Game.stop,.065);shake(3);Sound.fx('parry');
    spark(x,v,14,['#f7ffff','#8fe5ff','#ffcd58'],108,.25,110);
    const bolt=s.kind==='bolt';
    Arsenal.zone(.32,null,q=>{
      const t=q.t;
      for(let i=0;i<4;i++){
        const a=i*1.9+t*16,u=x+d*t*(27+i*19),h=v-(42+i*17)*t+290*t*t;
        if(bolt){
          Arsenal.line(u,h,u+Math.cos(a)*6,h+Math.sin(a)*6,'#291c30',2);
          Arsenal.line(u,h,u+Math.cos(a)*6,h+Math.sin(a)*6,i%2?'#d79758':'#d2ecff')
        }else inkRect(Math.round(u),Math.round(h),2,2,i%2?'#c1b5ad':'#776b71')
      }
      if(t<.15){
        const r=Math.round((1-t/.15)*13);
        for(let j=-r;j<=r;j++){
          const w=Math.abs(j)<2?r:Math.max(0,Math.round((r-Math.abs(j))*.31));
          g.fillStyle='#ffed95';g.fillRect(Math.round(x)-w,Math.round(v)+j,2*w+1,1)
        }
        g.fillStyle='#fff';g.fillRect(Math.round(x)-2,Math.round(v)-2,5,5)
      }
    },x,P.dz);
    return true
  },
  draw(z){
    const t=z.t,flash=t-z.hitTime<.105,off=this.offset(z)-(flash?2:0);
    const l=Arsenal.line;
    g.save();g.translate(Math.round(P.x),Math.round(P.y)-10);g.scale(z.dir,1);
    if(t>z.guard)g.globalAlpha=clamp((z.life-t)/.14,0,1);
    if(t>.065&&t<.29){
      const u=(t-.065)/.225;
      for(let j=-15;j<=15;j++){
        const tip=Math.round(17+24*(1-(1-u)**3)-j*j*.055);
        const w=Math.ceil((1-u)*(2+Math.max(0,5-Math.abs(j%7))));
        g.fillStyle='#4172aa';g.fillRect(tip-w,j,w,1);
        g.fillStyle='#acf6ff';g.fillRect(tip-2,j,2,1);
        if(Math.abs(j)<13){g.fillStyle='#fff';g.fillRect(tip,j,1,1)}
      }
    }
    inkRect(4,-2,off-3,4,'#594450');
    inkRect(off-4,-3,4,5,'#a6bbcc');
    g.translate(off,0);
    // Hammered rim, inset blue panels, brass studs and a raised steel boss.
    for(let j=-11;j<=11;j++){
      const w=Math.round(6*Math.sqrt(1-(j/11)**2)),x=Math.round(j*.12);
      const band=(a,b,c)=>{g.fillStyle=c;g.fillRect(x+a,j,b-a+1,1)};
      band(-w-2,w+1,'#100e20');
      band(-w-1,w,j<-5?'#fff0be':j>5?'#946036':'#d99a46');
      if(w>=3){
        band(-w+1,w-1,'#302539');
        band(-w+2,w-2,j<0?'#53729a':'#283c62');
        band(w-2,w-2,'#a4cce0')
      }
      if(flash)band(-w,w,'#e8fbff')
    }
    for(const [u,v] of [[-4,-6],[3,-6],[-3,6],[4,6],[0,-10],[1,10]]){
      g.fillStyle='#fff0b4';g.fillRect(u,v,1,2)
    }
    for(let j=-4;j<=4;j++){
      const w=4-Math.abs(j);
      g.fillStyle='#211932';g.fillRect(2-w,j,2*w+2,1);
      g.fillStyle=flash?'#ffffff':j<0?'#fff3aa':'#da8936';g.fillRect(3-w,j,2*w,1)
    }
    l(3,-1,3,1,'#fffde9',2);g.restore()
  }
};

const Glacier={
  colors:['#c3ffff','#5be7ff','#418dff','#ffffff'],
  lift(f,d,seconds){
    if(f.d.boss||f.d.dummy||flies(f)){chill(f,seconds);return}
    f.act=f.special=f.kick=null;f.warn=0;f.on=null;f.landed=false;
    f.air={vx:d*39,hit:new Set([f]),n:1};f.stun=.7;f.vy=-264;
    // Finish on real floor contact, including landings on lower terrain.
    f.freezeOnLanding=seconds
  },
  draw(x,y,d,i,t){
    if(t<0)return;
    g.save();g.translate(x,y);g.scale(d,1);
    const l=Arsenal.line;
    const span=Math.min(14,Math.round(t*190));
    for(let k=-span;k<=span;k++){
      const v=-Math.round(Math.sin(k*1.3)*1.3);
      g.fillStyle='#224a8e';g.fillRect(k,v-1,1,3);
      g.fillStyle='#adffff';g.fillRect(k,v-1,1,1)
    }
    if(t>.05&&t<.49){
      const u=clamp((t-.05)/.10,0,1),h=(1-(1-u)**3)*(1+.09*Math.sin(u*Math.PI));
      const spike=(base,lean,height,w)=>{
        const top=Math.round(height*h);
        for(let j=0;j<top;j++){
          const a=j/top,c=Math.round(base+lean*a);
          const r=Math.round(w*Math.min(.68+a*1.4,(1-a)*1.55));
          const edge=c-r,split=c+Math.round(r*(.36-a));
          g.fillStyle='#162958';g.fillRect(edge-1,-j-1,r*2+3,1);
          g.fillStyle=t<.13?'#80ecff':'#3266c4';g.fillRect(edge,-j-1,2*r+1,1);
          g.fillStyle=t<.13?'#f2ffff':'#69dfff';g.fillRect(edge,-j-1,split-edge+1,1);
          g.fillStyle='#eeffff';g.fillRect(a>.68?c:split,-j-1,a>.68?r+1:1,1);
          if(a<.33)g.fillStyle='#367dd8',g.fillRect(edge,-j-1,Math.round(r*(1-a*3)),1)
        }
      };
      spike(0,5+i%3,[32,39,35,42,47][i%5],7);
      spike(-5,-6,18+i%2*6,4);spike(6,9,24+i%3*3,4);
      if(t>.32)for(let j=0;j<3;j++)l(-7+j*4,-3-j*6,4+j*2,-10-j*5,'#edffff')
    }
    for(let k=0;k<9;k++){
      const u=t-.07-(k%3)*.018;if(u<0||u>.54)continue;
      const a=(k%2?-1:1)*(6+(k*19%42)*u),v=-(85+k*31%89)*u+205*u*u;
      if(v>0)continue;
      l(a,v,a+1,v-3,'#3378c9',2);l(a,v,a+1,v-3,'#c9ffff')
    }
    g.restore()
  }
};

// Silver short swords with a jade fuller, brass quillons and a knotted red cord.
// Precompute pixel runs so rotation stays crisp on the low-resolution canvas.
const FlyingBlades={
  frames:[],
  frame(a){
    const k=(Math.round(a*32/Math.PI)+64)%64;
    if(this.frames[k])return this.frames[k];
    const c=Math.cos(k*Math.PI/32),s=Math.sin(k*Math.PI/32),runs=[];
    const palette={w:'#fffdeb',b:'#4184bc',t:'#42e1f0',i:'#172243',g:'#ffb52f',p:'#fff697',r:'#ef3942'};
    const art=['......g','.....gp...bwwwww','...r.ggbbttttttww','..giiipgttttttttwww','...r.ggbbbbbbbb','.....gp','......g'];
    const sample=(x,y)=>palette[art[Math.round(-x*s+y*c)+3]?.[Math.round(x*c+y*s)+9]];
    for(let y=-11;y<=11;y++){
      let run;
      for(let x=-11;x<=11;x++){
        const fill=sample(x,y)||((sample(x-1,y)||sample(x+1,y)||sample(x,y-1)||sample(x,y+1))?'#0e1024':null);
        if(!fill){run=null;continue}
        if(run&&run.c===fill)run.w++;
        else{run={x,y,w:1,c:fill};runs.push(run)}
      }
    }
    return this.frames[k]=runs
  },
  cut(f,t){
    const [x,y]=heart(f),d=Math.floor(t*2)%2?1:-1;
    spark(x,y,4,['#ccffff','#52d9ed','#fff1a0'],78,.2);
    Arsenal.zone(.135,null,q=>{
      const u=q.t/q.life;
      for(let i=-10;i<=10;i++){
        if(i>u*44-10||i<u*38-29)continue;
        const w=Math.round(2*(1-Math.abs(i)/11));
        g.fillStyle='#2099dc';g.fillRect(Math.round(x+i*d),Math.round(y-i*.75)-w,1,w*2+1);
        g.fillStyle='#f2ffff';g.fillRect(Math.round(x+i*d),Math.round(y-i*.75),1,1)
      }
    },x,f.dz)
  },
  draw(z,back){
    if(P.dead)return;
    const t=z.t,u=clamp(Math.min(t/.16,(z.life-t)/.2),0,1);
    const rx=16+12*u,ry=6+5*u,x=Math.round(P.x),y=Math.round(P.y)-15;
    g.save();
    for(let i=0;i<3;i++){
      const a=t*5.6+i*Math.PI*2/3-.68;
      const h=Math.sin(a),v=Math.cos(a);
      if((h<0)!==back)continue;
      const X=x+Math.round(rx*v),Y=y+Math.round(ry*h+3*v);
      const angle=Math.atan2(ry*v,-rx*h+7*v);
      // Leave the space between successive sweeps open.
      for(let j=16;j>=1;j--){
        const b=a-j*.045,p=1-j/17;
        g.globalAlpha=u*p*(back?.62:.85);
        g.fillStyle='#166dbd';
        const cx=x+Math.round(rx*Math.cos(b)),cy=y+Math.round(ry*Math.sin(b)+3*Math.cos(b));
        g.fillRect(cx-1,cy-1,3,3);
        g.fillStyle='#73f9ff';g.fillRect(cx,cy,2,1)
      }
      g.globalAlpha=u*(back?.88:1);
      const bx=X-5*Math.cos(angle),by=Y-5*Math.sin(angle);
      const ex=bx+5*h,ey=by-3*v+2*Math.sin(17*t+i);
      Arsenal.line(bx,by,ex,ey,'#9a1836',2);
      Arsenal.line(bx,by,ex,ey,'#ff6751');
      for(const r of this.frame(angle)){
        g.fillStyle=r.c;g.fillRect(X+r.x,Y+r.y,r.w,1)
      }
      if(Math.sin(t*9+i*2)>.88){
        const dx=X+Math.round(6*Math.cos(angle)),dy=Y+Math.round(6*Math.sin(angle));
        g.fillStyle='#fff';g.fillRect(dx-2,dy,5,1);g.fillRect(dx,dy-2,1,5)
      }
    }
    g.restore()
  }
};

// Hand-carved owl on a banded oak base. Mirror only the mask, not the light.
const WarIdol={
  palette:{'#':'#160f20',b:'#462032',m:'#87402c',a:'#c56938',g:'#eda943',w:'#ffecab',r:'#bb2933',s:'#645066',i:'#9c8190',e:'#47eeeb'},
  rows:[
    '........#.', '.......#g#','.#....#agr','.#g###bmrr',
    '.#wgmmggag','..#gwgaaag','..#bagwggb','..#mbbbabw',
    '..#bg##bbg','..#am#eebw','..#gmbeb#g','..#agmmb#g',
    '...#bamg#b','.#..#bggbb','.#r##bbbbb','..#r#ggwgg',
    '..#r#brrrm','...#ggwggg','...#bambbb','...#bama#g',
    '...#bam#g#','...#bma#bg','...#bamb#b','..##bbbbbb',
    '..#agggggg','..#bmmmmmm','.##bbbbbbb','.#iissssii',
    '#ssbbsssss','##########'
  ],
  draw(x,y,z){
    const left=z.life-z.t,age=z.t-(z.fired??-1);
    g.save();g.translate(Math.round(x),Math.round(y));
    const height=Math.min(30,Math.round(30*Math.min(z.t/.14,left/.18)));
    const flash=age<.13;
    for(let j=0;j<height;j++){
      const row=this.rows[j];
      for(let i=0;i<10;i++){
        const key=row[i],c=this.palette[key];
        if(!c)continue;
        g.fillStyle=key==='e'&&flash?'#ffffff':c;
        g.fillRect(i-9,j-height,1,1);
        if(i<9){if(key==='a')g.fillStyle='#a3502a';g.fillRect(9-i,j-height,1,1)}
      }
    }
    if(height===30){
      for(const d of [-1,1]){
        const tip=d*(10+Math.round(Math.sin(z.t*6)));
        Arsenal.line(d*6,-14,tip,-11,'#47192c',2);
        Arsenal.line(tip,-11,tip-d,-7,'#bb2d38',2);
        if(flash){
          g.fillStyle='#8ffffa';g.fillRect(3*d-3,-21,7,1);g.fillRect(d*3,-23,1,5)
        }
      }
    }
    g.restore()
  }
};

const Rift={
  disc(r,c){
    g.fillStyle=c;
    for(let j=-r;j<=r;j++){
      const w=Math.round(Math.sqrt(r*r-j*j));
      g.fillRect(-w,j,w*2+1,1)
    }
  },
  draw(x,y,t,life){
    const end=life-t,u=Math.max(0,Math.min(1,t/.22,end/.23)),a=t*6;
    const scale=Math.sqrt(u)*(1+.035*Math.sin(a*2)),r=Math.max(1,Math.round(11*scale));
    g.save();g.translate(Math.round(x),Math.round(y-5*scale));
    for(let i=4;i>0;i--){
      g.globalAlpha=.1+(4-i)*.04;
      this.disc(r+Math.round(i*3*scale),'#4e1d90')
    }
    // Infalling flecks accelerate toward the event horizon.
    for(let i=0;i<26;i++){
      const p=(t*(.84+(i%5)*.08)+i*.618)%1;
      const dist=(r+3)+(1-p*p)*(24+i%7*4)*u;
      const theta=i*2.4+p*p*3.9+a*.28;
      const X=Math.cos(theta)*dist,Y=Math.sin(theta)*dist*.58-X*.19;
      g.globalAlpha=Math.min(1,p*5)*u;
      const rock=i%4===0;
      if(rock)inkRect(Math.round(X),Math.round(Y),2,2,'#805a91');
      else Arsenal.line(X,Y,X+Math.cos(theta-.15)*4,Y+Math.sin(theta-.15)*2,i%3?'#7345c7':'#eed0ff')
    }
    g.globalAlpha=1;
    this.disc(r+2,'#552291');this.disc(r+1,'#ce6cff');this.disc(r,'#09051a');
    const disk=(front)=>{
      for(let band=6;band>=0;band--){
        const rad=(14+band*3)*scale;
        for(let i=0;i<=87;i++){
          const theta=(front?0:Math.PI)+i*Math.PI/87;
          const wave=theta+a*(1-band*.07)+band*1.35;
          if(band>1&&Math.sin(wave*2)<-.86+band*.15)continue;
          const X=Math.cos(theta)*rad,Y=Math.sin(theta)*rad*.31-X*.23;
          g.fillStyle=['#ffecff','#ef97ff','#c556ed','#9836cf','#6226ad','#482387','#8249c7'][band];
          g.fillRect(Math.round(X),Math.round(Y),2,band<3?2:1)
        }
      }
    };
    disk(false);
    this.disc(r,'#080419');
    for(let i=0;i<100;i++){
      const theta=i*.06283,h=Math.sin(theta*3-a*1.5),radius=r+.75+h*.65;
      g.fillStyle=h>.65?'#fff6ff':h>-.3?'#ef9cff':'#9640ea';
      g.fillRect(Math.round(Math.cos(theta)*radius),Math.round(Math.sin(theta)*radius),2,2)
    }
    disk(true);
    // Thin highlights skim the rim and flare as the core collapses.
    for(let i=0;i<2;i++){
      const theta=a+i*Math.PI,X=Math.round(Math.cos(theta)*r),Y=Math.round(Math.sin(theta)*r);
      g.fillStyle='#fff7ff';g.fillRect(X-2,Y,6,1);g.fillRect(X,Y-2,1,6)
    }
    if(end<.13){const w=Math.round(35*(1-end/.13));g.fillStyle='#fff';g.fillRect(-w,0,w*2,1)}
    g.restore()
  },
  burst(x,y,r,u){
    g.save();g.translate(Math.round(x),Math.round(y));
    const radius=r*(1-(1-u)**3);
    if(u<.25)this.disc(Math.round(14*(1-u*4)),'#fff7ff');
    g.globalAlpha=1-u;
    for(let i=0;i<36;i++){
      const a=i*Math.PI/18,p=Math.cos(a),q=Math.sin(a)*.55;
      const dist=radius*(.7+.3*Math.sin(i*13)**2);
      Arsenal.line(p*dist,q*dist,p*dist*(.5+.5*u),q*dist*(.5+.5*u),i%3?'#b768ff':'#fff6ff',2)
    }
    dotRing(0,0,radius,'#dca2ff',98,.45);g.restore()
  }
};

// Coordinates are anchored at the bottom of the knuckles. Time zero is ground contact.
const Titan={
  fist(t){
    const l=Arsenal.line,ink='#170f20',gold='#e38a27',hot='#ffec89';
    // Bevelled masonry, with a recessed shadow and a narrow light-facing facet.
    const slab=(x,y,w,h,c,light,dark,b=2)=>{
      for(let j=0;j<h;j++){
        const bevel=Math.max(0,b-Math.min(j,h-1-j)),left=x+bevel,width=w-2*bevel;
        g.fillStyle=ink;g.fillRect(left,y+j,width,1);
        if(j===0||j===h-1)continue;
        g.fillStyle=j<=2?light:j>=h-3?dark:c;g.fillRect(left+1,y+j,width-2,1);
        if(j>2&&j<h-3){
          g.fillStyle=light;g.fillRect(left+1,y+j,1,1);
          g.fillStyle=dark;g.fillRect(left+width-3,y+j,2,1)
        }
      }
    };
    const stone=(x,y,w,h,b)=>slab(x,y,w,h,'#81727b','#c6ad91','#49384e',b);
    const trim=(x,y,w,h)=>slab(x,y,w,h,gold,hot,'#914520',1);
    // Broken edges at the top of a summoned forearm.
    for(let i=0;i<4;i++){
      const start=[-66,-73,-70,-62][i];
      stone(-13+i*7,start,8,-37-start,2);
      l(-10+i*7,start+4,-10+i*7,-46,'#a28779')
    }
    slab(-17,-55,35,20,'#533843','#ac7961','#302238',3);
    trim(-18,-55,37,6);trim(-19,-41,39,6);
    for(const d of [-1,1]){
      l(6*d,-44,13*d,-49,gold,2);l(7*d,-42,14*d,-46,'#99552a');
      g.fillStyle=hot;g.fillRect(d*15,-46,2,2)
    }
    for(let j=-8;j<=8;j++){
      const w=8-Math.abs(j);
      g.fillStyle=ink;g.fillRect(-w,-45+j,2*w+1,1);
      if(w){g.fillStyle=gold;g.fillRect(1-w,-45+j,2*w-1,1)}
      if(w>2){g.fillStyle=w>5?'#fffac1':'#fa501b';g.fillRect(3-w,-45+j,2*w-5,1)}
    }
    stone(-17,-36,35,26,4);
    for(let i=0;i<4;i++){
      const x=-18+i*9;
      l(x+3,-32,x+1,-19,'#504253',2);
      l(x+4,-30,x+3,-20,'#ae9281');
    }
    l(1,-34,5,-29,ink,2);l(5,-29,0,-25,gold,2);l(0,-25,3,-20,hot);
    // Four clenched fingers with stepped knuckles and a thumb crossing the palm.
    for(let i=0;i<4;i++){
      const x=-19+i*10,top=[-16,-19,-18,-15][i],base=[-2,0,-1,-3][i];
      stone(x,top,11,base-top,2);
      l(x+2,top+6,x+7,top+5,'#493849');
      l(x+2,top+7,x+6,top+6,'#e1c298');
      g.fillStyle=t<0?'#ffbe51':hot;g.fillRect(x+2,base-3,6,1)
    }
    stone(-23,-30,11,18,3);stone(-21,-24,16,10,3);
    l(-18,-21,-10,-21,'#ffe0a6');l(-12,-20,-12,-16,'#4c3842');
    if(t>=0&&t<.09){
      for(let j=0;j<7;j++){
        g.globalAlpha=(1-j/7)*.9;g.fillStyle='#fff1a0';g.fillRect(-18,-j-1,36,1)
      }
      g.globalAlpha=1
    }
  },
  draw(x,y,d,r,t){
    const l=Arsenal.line;
    g.save();g.translate(x,y);g.scale(d,1);
    const fall=clamp((t+.18)/.18,0,1),rise=clamp((t-.085)/.15,0,1);
    const h=t<0?Math.round(144*(1-fall*fall)):Math.round(rise*rise*96);
    if(t<0){
      const w=Math.round(8+22*fall);
      g.fillStyle='rgba(34,16,26,.52)';g.fillRect(-w,-2,2*w,4);
      dotRing(0,-1,r,'#ffc052',44,.16);
      dotRing(0,-1,Math.round(r*(1-fall)),'#fff6bf',26,.17);
      for(const dir of [-1,1]){
        for(let j=0;j<4;j++){
          const a=dir*(21+j*3),top=-h-18-(j*17%29);
          l(a,top,a,top-34-j*5,j%2?'#ff9130':'#ffea83',j%2?1:2)
        }
      }
    }else{
      g.globalAlpha=clamp((.74-t)*4,0,1);
      for(const dir of [-1,1])for(let j=0;j<4;j++){
        const a=dir*(6+j*5),v=j-1;
        l(a,v,a+7*dir,v+4,'#281423',2);
        l(a+7*dir,v+4,a+dir*(15+j*3),v+2,'#281423',2);
        if(t<.31)l(a,v,a+dir*7,v+4,'#ff922b')
      }
      g.globalAlpha=1
    }
    if(t<.235){
      g.save();g.translate(0,-h);
      if(t>0&&t<.1)g.scale(1.05,.93);
      g.globalAlpha=1-rise;this.fist(t);g.restore()
    }
    if(t>=0){
      const u=clamp(t/.36,0,1);
      if(u<1)for(const dir of [-1,1]){
        const end=dir*(20+34*(1-(1-u)**3));
        for(let j=0;j<6;j++){
          const k=dir*(7+j*5),v=-(j%3+1)*7*(1-u);
          l(k,-1,end*(1-j*.065),v,j%2?'#ff9823':'#fff3a0',2);
        }
        for(let i=0;i<6;i++){
          const a=Math.round(end-dir*i*4),v=-Math.round((1-u)*(i%3+2)*2);
          g.fillStyle=i%2?'#de9453':'#fff2bc';g.fillRect(a,v,5,2)
        }
      }
      for(let i=0;i<22;i++){
        const dir=i%2?-1:1,a=dir*(8+i%9+t*(39+i*31%89)),v=-t*(65+i*37%115)+300*t*t;
        if(v>0)continue;
        const w=2+i%4;
        inkRect(Math.round(a),Math.round(v),w,w-1,i%2?'#92553b':'#63526a');
        g.fillStyle='#efb56a';g.fillRect(Math.round(a),Math.round(v),w-1,1)
      }
    }
    g.restore()
  }
};
