// Destructible scenery belongs to one underground encounter, never to the enemy roster.
const Pit={
  setup(e){
    const items=[[64,45],[128,46],[308,49],[395,39],[144,15,1],[342,18,1]];
    e.pit={items:items.map(([x,dz,post])=>({x,dz,post,w:post?7:10,d:post?5:6})),falls:[],stage:0,
      chips:[],drip:1.2,px:P.x,pz:P.dz,vx:0,vz:0};
  },
  get boss(){
    const e=Game.boss;
    return View.on&&e?.pit&&!e.fall&&e.hp>0?e:null;
  },
  // Sliding along an edge still works. A dash or a jump clears a box.
  move(e,x,z,dt){
    const p=e.pit;
    if(!P.dash&&!P.blink)for(const o of p.items){
      if(o.dead||(!o.post&&P.y<King.G()-17))continue;
      const a=o.w+5,b=o.d+3,dx=P.x-o.x,dz=P.dz-o.dz;
      if(Math.abs(dx)>=a||Math.abs(dz)>=b)continue;
      if(Math.abs(x-o.x)>=a||Math.abs(z-o.dz)<b&&Math.abs(dx)/a>Math.abs(dz)/b)
        P.x=o.x+sign(dx)*a;
      else P.dz=clamp(o.dz+sign(dz)*b,View.min,View.max);
    }
    p.vx=lerp(p.vx,clamp((P.x-p.px)/dt,-115,115),.24);
    p.vz=lerp(p.vz,clamp((P.dz-p.pz)/dt,-65,65),.24);
    p.px=P.x;p.pz=P.dz;
  },
  lead(e,delay){
    return {x:clamp(P.x+e.pit.vx*delay,20,W.w-20),z:clamp(P.dz+e.pit.vz*delay,View.min,View.max)};
  },
  playerHit(B,dz=View.src??P.dz,forward=0){
    const e=this.boss;if(!e)return;
    const y=King.G();
    for(const o of e.pit.items)if(!o.dead&&!o.post&&forward*(o.x-P.x)>=0&&Math.abs(o.dz-dz)<14&&overlap(B,[o.x-o.w,y-17,o.x+o.w,y+1]))
      this.break(e,o);
  },
  break(e,o){
    if(o.dead)return;
    o.dead=true;o.brokeAt=W.t;
    const y=King.G();
    spark(o.x,y-10,o.post?27:14,['#ffcc72','#cc7041','#743b32'],95,.48,245,2);
    puff(o.x,y,6);View.tag(o.dz,o.x);Sound.fx('door');
    if(!o.post)return;
    shake(5);
    this.debris(e,o.x,22,130);
    this.fall(e,o.x,o.dz,.83);
    const q=this.lead(e,.72);
    this.volley(e,q,1.09);
  },
  // Chips are visual only. They bounce once and never enter the damage list.
  debris(e,x,count,spread){
    const chips=e.pit.chips;
    for(let i=0;i<count&&chips.length<38;i++){
      chips.push({x:clamp(x+rnd(-spread,spread),6,W.w-6),dz:rnd(View.min,View.max),
        t:-rnd(0,.52),fall:rnd(.46,.76),vx:rnd(-22,22),w:3+(Math.random()*4|0)});
    }
  },
  volley(e,q,delay){
    // One prediction per volley. The rest land in staggered, spaced-out lanes.
    const side=q.x<W.w/2?1:-1,other=q.z<32?49:15;
    const count=e.fury?3:2;
    let n=0;
    for(const [dx,z] of [[0,q.z],[61,other],[-63,other],[116,q.z],[-116,q.z],[170,other]]){
      const x=q.x+side*dx;
      if(x<20||x>W.w-20)continue;
      if(!this.fall(e,x,z,delay+n*.27))continue;
      n++;
      if(n>=count)break;
    }
  },
  fall(e,x,dz,delay){
    const L=e.pit.falls;
    if(L.length>=4||L.some(r=>Math.hypot(x-r.x,2*(dz-r.dz))<52))return false;
    L.push({x,dz,t:0,delay});
    return true;
  },
  impact(e,x,z,rx,rz,heavy=false,passing=false){
    const p=e.pit;
    for(const o of p.items){
      if(o.dead||o.post&&!heavy&&!passing)continue;
      if(((o.x-x)/(rx+o.w))**2+((o.dz-z)/(rz+o.d))**2<=1)this.break(e,o);
    }
    // At the health thresholds, the next heavy impact can shake a distant support loose.
    if(!heavy||!p.stage)return;
    const posts=p.items.filter(o=>o.post&&!o.dead);
    if(posts.length>2-p.stage){
      const nearest=posts.sort((a,b)=>Math.abs(x-a.x)-Math.abs(x-b.x))[0];
      this.break(e,nearest);
    }
  },
  tick(e,dt){
    const p=e.pit;
    p.stage=e.hp<=e.max*.35?2:e.hp<=e.max*.7?1:0;
    if(p.stage===2&&!e.fury){e.fury=true;shake(4);Sound.fx('roar')}
    if(p.stage&&(p.drip-=dt)<=0){
      p.drip=e.fury?1.4:2.4;
      this.debris(e,P.x,e.fury?7:4,145);
    }
    if(p.chips.length)p.chips=p.chips.filter(c=>(c.t+=dt)<c.fall+.18);
    for(const r of p.falls){
      r.t+=dt;
      if(r.t<r.delay||r.landed)continue;
      r.landed=true;
      const y=King.G();
      if(King.under(r.x,r.dz,20,10))hurtHero(e.d.court.rock,sign(P.x-r.x),null);
      this.impact(e,r.x,r.dz,20,10);
      puff(r.x,y,7);spark(r.x,y-3,8,['#877d8b','#aba2aa','#574353'],68,.32,245,2);
      View.tag(r.dz,r.x);shake(3);Sound.fx('door');
    }
    if(p.falls.length)p.falls=p.falls.filter(r=>r.t<r.delay+.22);
    if(e.fury)this.trackEyes(e,dt);
  },
  // Left edge of the eye pair, measured relative to the sprite's foot anchor.
  // No glow on back-facing animation frames.
  sockets:{
    gking2_idle:[[0,-24],[0,-24],[0,-26],[0,-26],[0,-24],[0,-24]],
    gking2_walk:[[0,-24],[0,-26],[0,-24],[0,-22],[0,-24],[0,-26],[0,-24],[0,-22]],
    gking2_attack01:[[0,-24],[0,-26],[0,-26],[4,-22],[4,-22],[4,-22],[2,-24]],
    gking2_attack02:[[0,-24],[0,-26],[-10,-26],null,null,[0,-26],[-10,-26],null,null,[0,-26],[2,-24]],
    gking2_attack03:[[0,-24],[2,-34],[0,-38],[2,-40],[10,-14],[8,-12],[8,-12],[2,-20],[2,-20]]
  },
  trackEyes(e,dt){
    const p=e.pit,trail=p.trail??=[];
    for(const a of trail)a.age+=dt;
    while(trail.length&&trail[0].age>.12)trail.shift();
    const [k,f]=e.pose||[],q=this.sockets[k]?.[f];
    p.eye=q?{x:e.x+e.dir*(q[0]+5),y:e.y+q[1]+1,z:e.dz,age:0}:null;
    if(p.eye)trail.push(p.eye);
  },
  eyes(e){
    const {eye,trail}=e.pit;if(!trail)return;
    g.save();
    let prev;
    for(const a of trail){
      const x=Math.round(a.x+View.dx(a.x,a.z)-View.dx(e.x,e.dz));
      const y=Math.round(a.y+View.dy(a.z)-View.dy(e.dz));
      if(prev){
        const len=Math.ceil(Math.hypot(x-prev.x,y-prev.y));
        if(len>=2&&len<=13){
          g.globalAlpha=.8*(1-a.age/.12);g.fillStyle='#ff152e';
          for(let i=0;i<len;i++){
            const u=Math.round(lerp(prev.x,x,i/len)),v=Math.round(lerp(prev.y,y,i/len));
            g.fillRect(u-4,v,2,1);g.fillRect(u+4,v,2,1);
          }
        }
      }
      prev={x,y};
    }
    if(eye)for(const d of [-4,4]){
      const x=prev.x+d,y=prev.y;
      g.fillStyle='#ff0826';g.globalAlpha=.25+.05*Math.sin(W.t*14);
      g.fillRect(x-5,y-2,10,4);g.fillRect(x-3,y-3,6,6);
      g.globalAlpha=1;g.fillRect(x-3,y-1,6,2);
      g.fillStyle='#ffdfad';g.fillRect(x-1,y-1,2,1);
    }
    g.restore();
  },
  floor(e){
    const y=King.G();
    for(const o of e.pit.items)View.at(o.dz,o.x,()=>{
      if(o.dead){
        View.disc(o.x,y,14,4,'#160f20',.64);
        for(let i=0;i<7;i++){
          const x=o.x-13+(i*17+o.x)%26,v=y-2+(i*11+o.x)%5;
          g.fillStyle='#40202b';g.fillRect(x,v,6,2);
          g.fillStyle=i%2?'#c88547':'#92502b';g.fillRect(x,v-1,4,1);
        }
        if(o.post)for(let i=-5;i<=5;i+=2){
          const h=3+(i+6)*5%7;
          g.fillStyle='#552e2b';g.fillRect(o.x+i,y-h,2,h);
          g.fillStyle='#eb9f56';g.fillRect(o.x+i,y-h,2,2);
        }
      }else View.disc(o.x,y+1,o.w+3,o.d,'#120f20',.6);
    });
    for(const r of e.pit.falls)View.at(r.dz,r.x,()=>{
      const u=Math.min(1,r.t/r.delay);
      if(r.landed){
        const f=(r.t-r.delay)/.22;View.hoop(r.x,y,20+9*f,10+4*f,'#ffcf86',2,1-f);return;
      }
      View.disc(r.x,y,20,10,'#d65021',.45);
      View.disc(r.x,y,19*u,9*u,'#1a1120',.8);
      View.hoop(r.x,y,20,10,u>.75?'#fff5bc':'#ff973e',2);
      g.fillStyle='#ffcd71';
      for(const s of [-1,1])g.fillRect(r.x+s*16-3,y-1,7,2);
    });
  },
  layers(e,list){
    const y=King.G();
    for(const c of e.pit.chips)if(c.t>=0){
      const u=c.t/c.fall,bounce=(c.t-c.fall)/.18;
      const h=u<1?156*(1-u*u):28*bounce*(1-bounce);
      const x=c.x+c.vx*c.t;
      list.push([c.dz,x,()=>{
        if(u<1){
          g.fillStyle='#93838b';g.globalAlpha=.48;
          g.fillRect(Math.round(x+1),Math.round(y-h-c.w-4),1,4);
        }
        g.globalAlpha=u<1?.9:1-bounce;
        CourtShift.stone(x,y-h-c.w*.65,c.w,true);
      }]);
    }
    const a=e.st?.axe;
    if(a&&e.st.n==='hurl')list.push([a.dz,a.x,()=>{
      for(let j=a.trail.length-1;j>=0;j--){
        const [x,z]=a.trail[j],u=x+View.dx(x,z)-View.dx(a.x,a.dz);
        g.globalAlpha=.7-j*.075;g.fillStyle=a.back?'#ffc559':'#ec79ff';
        for(const d of [-1,1])g.fillRect(Math.round(u),Math.round(y-18+View.dy(z)-View.dy(a.dz)+d*(10-j)),5,2);
      }
      g.globalAlpha=1;
      Goo.cell('fx_royalaxe',42,(e.st.t*30|0)%12,a.x,y-18,21,21,a.back?e.dir>0:e.dir<0);
    }]);
    for(const o of e.pit.items)if(o.dead){
      const age=W.t-o.brokeAt;
      if(age<.58)list.push([o.dz,o.x,()=>this.splinters(o,y,age)]);
    }else list.push([o.dz,o.x,()=>{
      const inFront=f=>f.dz<o.dz&&Math.abs(f.x-o.x)<(f===P?18:27);
      if(inFront(P)||inFront(e))g.globalAlpha=.4;
      if(o.post)this.post(o.x,y);else this.box(o.x,y);
    }]);
    for(const r of e.pit.falls)if(!r.landed)list.push([r.dz,r.x,()=>{
      const u=clamp(1+(r.t-r.delay)/.36,0,1);
      for(let j=0;j<5;j++){
        const v=(j*.38+r.t*1.7)%1;
        g.fillStyle=j%2?'#ceaa78':'#907c73';
        g.fillRect(r.x+(j*7%19)-10,y-43+Math.floor(v*35),2,2);
      }
      if(u<=0)return;
      const h=y-140+Math.round(125*u*u);
      CourtShift.stone(r.x-9,h,18,true);CourtShift.stone(r.x-5,h-5,10,true);
      CourtShift.stone(r.x+1,h+7,8,true);
      g.fillStyle='#b6a798';g.fillRect(r.x-7,h+1,4,2);
    }]);
  },
  splinters(o,y,t){
    if(t<.32){
      const f=t/.32;
      for(let i=0;i<8;i++){
        const x=o.x+(i%2?1:-1)*(3+f*(14+i*3));
        const v=y-3-(i%4)*3-f*(8+i);
        View.disc(Math.round(x),Math.round(v),5+f*7,4+f*4,i%3?'#cc9060':'#f6d293',.5*(1-f));
      }
    }
    g.globalAlpha=clamp((.58-t)*6,0,1);
    for(let i=0;i<(o.post?14:7);i++){
      const s=i%2?1:-1,h=o.post?10+i%7*10:9;
      const dy=t*t*365-t*(42+i*11%64)-h;
      if(dy>=0)continue;
      const x=o.x+s*t*(23+i*19%73),angle=i*1.63+s*t*7;
      for(let j=-4;j<5;j++){
        const u=Math.round(x+j*Math.cos(angle)),v=Math.round(y+dy+j*Math.sin(angle));
        g.fillStyle='#4d2731';g.fillRect(u,v,3,3);
        g.fillStyle=i%3?'#b26436':'#f3ad56';g.fillRect(u,v,2,1);
      }
    }
  },
  box(x,y){
    const r=(i,j,w,h,c)=>{g.fillStyle=c;g.fillRect(x+i,y+j,w,h)};
    r(-10,-18,20,19,'#1b101b');r(-9,-17,18,16,'#703536');
    for(let j=-15;j<0;j+=4){r(-8,j,16,3,'#a05230');r(-8,j,16,1,'#c7783a')}
    for(const i of [-9,6]){r(i,-16,3,16,'#a96638');r(i,-16,1,16,'#e3984d')}
    for(let j=0;j<13;j++){
      r(-7+j,-4-j,3,4,'#442431');r(-7+j,-5-j,3,3,'#d28646');r(-7+j,-5-j,2,1,'#f6b659');
    }
    for(const j of [-17,-3]){
      r(-9,j,18,3,'#9e542b');r(-9,j,18,1,'#f3ad52');
      for(const i of [-8,6]){r(i,j,2,2,'#33202a');r(i,j,1,1,'#dbb485')}
    }
  },
  post(x,y){
    if(!this.beam)this.beam=this.makeBeam();
    g.drawImage(this.beam,x-20,y-82);
  },
  makeBeam(){
    const c=document.createElement('canvas');c.width=41;c.height=83;
    const a=c.getContext('2d'),r=(i,j,w,h,col)=>{a.fillStyle=col;a.fillRect(20+i,82+j,w,h)};
    r(-6,-79,13,79,'#150f20');r(-5,-78,10,76,'#673635');r(-5,-76,2,70,'#aa6442');
    r(-1,-73,2,70,'#804534');r(4,-76,1,58,'#341c28');
    for(let j=0;j<10;j++)r(-4+j*7%8,-49+j*4,1,3+j%5,j%2?'#4d2632':'#ae5941');
    for(let i=0;i<13;i++)for(const d of [-1,1]){
      r(i*d-2,-60-i,5,6,'#261322');r(i*d-1,-60-i,3,4,'#9b5335');
    }
    r(-20,-79,41,9,'#1b1222');r(-19,-78,39,6,'#643136');r(-19,-78,39,2,'#c47846');
    for(let j=-19;j<20;j+=9){r(j,-79,3,8,'#332438');r(j,-77,2,2,'#a77e60')}
    for(let j=-18;j<=14;j+=7){r(j,-82,6,3,'#211827');r(j,-82,5,1,'#795457')}
    for(const j of [-70,-56,-14,-6]){
      r(-7,j,15,5,'#170f1d');r(-6,j+1,13,3,'#534255');r(-5,j+1,9,1,'#977474');
      for(const i of [-4,3])r(i,j+2,2,1,'#e3b580');
    }
    for(let i=0;i<4;i++){r(-5,-28+i*3,11,3,'#743f2d');r(-5,-28+i*3,9,1,'#de9845')}
    r(-8,-2,17,3,'#211a29');
    return c;
  }
};
