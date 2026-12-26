// The king uses Royal above ground and Court in the mine. Dev can start at any move.
const Court={
  modes:[['raged','直达二阶段'],['ram','试打二连冲'],['fury','狂暴三连冲'],['axe','回旋飞斧'],
    ['quake','大地震荡'],['spin','移动旋风斩'],['collapse','试打落石'],['combo','试打三连斧'],['turn','只看转场'],['','从头打']],
  cycle:['ram','sweep','axe','quake','beams','jump','sweep'],
  play(mode){
    const from=mode==='full'?'':mode&&this.modes.some(([id])=>id===mode)?mode:'raged';
    Studio.play({k:'level',court:true,from,title:'哥布林大王 · 地下矿场'});
    history.replaceState(null,'','#dev/court'+(from==='raged'?'':'/'+mode));
  },
  buttons(b,from){
    return this.modes
      .map(([mode,label])=>b(label,from===mode,()=>Court.play(mode||'full'))).join('');
  },
  start(C,from){
    Studio.enter(C,...Studio.met('gking')[0],from&&from!=='turn'?'raged':'');
    const e=Game.boss;
    e.court=true;
    if(from){
      P.x=W.w/2-58;e.x=W.w/2+72;cam.x=W.w/2-160;
      if(from==='turn'){
        $('banner').className='';
        e.hp=1;e.x=W.w/2+30;cam.x=P.x+cam.look-VW/2;
        return;
      }
      this.open(e);
      if(from!=='raged'){View.k=1;$('banner').className=''}
      if(from==='ram'||from==='fury'){
        P.dz=48;e.dz=10;
        if(from==='fury')e.hp=Math.floor(e.max*.35);
      }
      if(from==='axe'||from==='quake'){
        e.pattern=this.cycle.indexOf(from);
        if(from==='axe'){P.dz=43;e.dz=34}
      }
      if(from==='spin'){
        e.x=P.x+84;e.dz=45;P.dz=26;e.spinPreview=true;
      }
      if(from==='collapse'){
        e.hp=Math.floor(e.max*.70);P.dz=16;
      }
      if(from==='combo'){
        e.x=P.x+56;e.dz=P.dz;e.pattern=1;
      }
    }
  },
  preview(dt){
    const e=Game.boss;
    if(!e.raged&&e.born>.85)hurtFoe(e,e.hp,{dot:true});
    if(e.raged&&!e.fall){
      if(!e.previewTime)e.st={n:'rest',t:0,wait:Infinity};
      e.previewTime=(e.previewTime||0)+dt;
      if(e.previewTime>=2.2)Studio.start();
    }
  },
  open(e){
    if(View.on)return;
    Mine.build();W.lights=[];
    P.dz=36;e.dz=25;View.open();
    Pit.setup(e);
    if(P.on!=='ground')P.on=null;
    e.st=null;
    W.zones.push({t:0,life:Infinity,full:true,floor:true,draw:()=>{
      if(e.hp>0&&!e.fall&&View.on){
        Pit.floor(e);
        if(e.broken<=0)this.draw(e);
      }
    }});
  },
  // Each swing reacquires only during its step. The last wind-up is a dodge window.
  spinFps:16,
  get spinTime(){return KingSpin.duration(this.spinFps)},
  combo:[
    {track:.27,wind:.49,reach:26,rx:44,rz:12,pace:132},
    {track:.24,wind:.42,reach:26,rx:44,rz:12,pace:155},
    {wind:.65,reach:0,rx:52,rz:19}
  ],
  // Measure depth in the same units as the charge's elliptical hit box.
  ramX:23,ramZ:12,
  aimRam(e,S){
    const ratio=this.ramX/this.ramZ;
    const q=Pit.lead(e,.24);
    let dx=clamp(q.x,e.hw,W.w-e.hw)-e.x,dz=q.z-e.dz;
    if(Math.hypot(dx,dz*ratio)<8){
      dx=sign(W.w/2-e.x)*38;dz=0;
    }
    if(Math.abs(dx)>1)e.dir=sign(dx);
    // Extend past the target, stopping the entire ray at the first boundary.
    const k=Math.min(1+48/Math.hypot(dx,dz*ratio),
      dx?((dx>0?W.w-e.hw:e.hw)-e.x)/dx:Infinity,
      dz?((dz>0?View.max:View.min)-e.dz)/dz:Infinity);
    S.end=e.x+dx*k;S.endZ=e.dz+dz*k;
  },
  aimAxe(e,S){
    const q=Pit.lead(e,.2),dx=q.x-e.x,dz=q.z-e.dz;
    if(Math.abs(dx)>3)e.dir=sign(dx);
    S.vertical=Math.abs(dx)<44&&Math.abs(dz)>16;
    if(S.vertical){
      const side=q.x<W.w/2?1:-1;
      S.z=dz>0?View.max:View.min;
      S.x=clamp(e.x+side*36,12,W.w-12);
      S.out=q.x;S.home=q.x+side*60;
    }else{
      const side=q.z>=32?1:-1;
      S.x=clamp(q.x+e.dir*64,12,W.w-12);
      S.z=clamp(2*(q.z-side*16)-e.dz,View.min,View.max);
      S.out=clamp(q.z+3*side,View.min,View.max);
      S.home=clamp(q.z-35*side,View.min,View.max);
    }
    // Continuous flight, including the turn at the far end.
    S.flight=Math.max(.32,Math.hypot(S.x-e.x,(S.z-e.dz)*2)/300)+.1;
  },
  axePoint(e,S,f,back){
    // The two arcs meet at the far end and stay inside the walkable floor.
    const crest=back?S.home:S.out;
    const bend=(a,b)=>lerp(crest,f<.5?a:b,(2*f-1)**2);
    return S.vertical?{x:bend(e.x,S.x),dz:lerp(e.dz,S.z,f)}
      :{x:lerp(e.x,S.x,f),dz:bend(e.dz,S.z)};
  },
  waveDistance(e,o){return Math.hypot(e.x-o.x,(e.dz-o.dz)*2.4)},
  step(e,dt){
    const S=e.st??={n:'rest',t:0,wait:.65},G=King.G();
    const pose=(a,i)=>e.pose=['gking2_'+a,i],go=(n,o={})=>{e.vx=0;e.st={n,t:0,...o}};
    // Leave a real opening after a complete move, including during frenzy.
    const rest=wait=>go('rest',{wait:(wait+.55)*(e.fury?.9:1)}),dir=sign(P.x-e.x);
    const t=S.t+=dt;
    e.vx=0;
    if(S.n==='rest'){
      e.dir=dir;
      const walk=t>S.wait-Math.min(.35,S.wait*.55)&&Math.abs(P.x-e.x)>58;
      if(walk)e.vx=dir*e.d.speed;
      pose(walk?'walk':'idle',(W.t*9|0)%(walk?8:6));
      if(t<S.wait)return;
      if(e.spinPreview){e.spinPreview=false;return go('cleave',{index:2})}
      const next=this.cycle[e.pattern??0];
      const close=Math.abs(P.x-e.x)<95;
      const move=close&&!e.lastCombo?'sweep':next;
      if(move===next)e.pattern=((e.pattern??0)+1)%this.cycle.length;
      e.lastCombo=move==='sweep'&&close;
      if(move==='ram'){
        go('ram',{leg:1,count:e.fury?3:2});
        this.aimRam(e,e.st);
        Sound.fx('windup');
      }else if(move==='axe'){
        go('hurl',{wind:e.fury?.64:.78});
        this.aimAxe(e,e.st);Sound.fx('drawSteel');
      }else if(move==='quake'){
        go('quake',{wind:e.fury?.78:.93});Sound.fx('windup');
      }else if(move==='beams'){
        go('beams',{...Pit.lead(e,.42),wind:e.fury?.72:.88});
        Sound.fx('drawSteel');
      }else if(e.lastCombo)go('cleave',{index:0});
      else go('jump',{...Pit.lead(e,.52),from:e.dz});
      return;
    }
    if(S.n==='ram'){
      const follow=S.leg>1;
      if(follow&&t<.30){pose('attack02',t<.12?9:10);return}
      const lockAt=follow?.61:.56;
      if(t<lockAt){this.aimRam(e,S);pose('attack02',0);return}
      if(!S.lock){
        S.lock=true;
        Sound.fx('parry');
        S.wind=lockAt+(follow?.36:.46)-(e.fury?.03:0);
      }
      if(t<S.wind){pose('attack02',0);return}
      if(!S.rush){S.rush=true;Sound.fx('dash')}
      pose('attack02',1+((t-S.wind)*16|0)%9);
      Pit.impact(e,e.x,e.dz,17,10,false,true);
      if(!S.hit&&P.y>G-32&&Math.hypot((P.x-e.x)/this.ramX,(P.dz-e.dz)/this.ramZ)<=1){
        if(hurtHero(e.d.dmg,e.dir,e)){S.hit=true;shake(4)}
      }
      const dx=S.end-e.x,dz=S.endZ-e.dz;
      const remaining=Math.hypot(dx,dz*this.ramX/this.ramZ);
      if(remaining<=.01){
        Pit.impact(e,e.x,e.dz,17,10,true);
        puff(e.x,G,5);View.tag(e.dz,e.x);
        if(S.leg<S.count)return go('ram',{leg:S.leg+1,count:S.count});
        return rest(.85);
      }
      // Advance both axes on the same clock, including when slowed by frost.
      const f=Math.min(1,320*dt/remaining);
      e.x=clamp(e.x+dx*f,e.hw,W.w-e.hw);
      e.dz=clamp(e.dz+dz*f,View.min,View.max);return;
    }
    if(S.n==='hurl'){
      const age=t-S.wind;
      if(age<0){
        if(age<-.34)this.aimAxe(e,S);
        pose('attack01',t<.16?0:t<.32?1:2);return;
      }
      if(!S.axe){Sound.fx('swing');S.axe={trail:[]}}
      const a=S.axe,phase=age/S.flight;
      if(phase>=2){pose('attack01',6);return rest(.52)}
      if(phase>=1&&!a.back){a.back=true;Sound.fx('swing')}
      const u=a.back?2-phase:phase;
      const f=u-.12*Math.sin(2*Math.PI*u);
      if(age<.14)pose('attack01',3+Math.floor(age*15));
      else pose('idle',Math.floor(age*7)%6);
      if(a.x!==undefined)a.trail.unshift([a.x,a.dz]);
      if(a.trail.length>8)a.trail.pop();
      Object.assign(a,this.axePoint(e,S,f,a.back));
      const leg=a.back?'inHit':'outHit';
      if(!a[leg]&&P.y>G-27&&King.under(a.x,a.dz,17,10))
        a[leg]=hurtHero(e.d.court.axe,a.back?-e.dir:e.dir,null);
      Pit.impact(e,a.x,a.dz,14,8);
      return;
    }
    if(S.n==='quake'){
      const age=t-S.wind;
      if(age<0){
        pose('attack03',t<.22?0:1);
        return;
      }
      if(!S.slam){
        S.slam=true;shake(6);Sound.fx('boom');puff(e.x,G,12);View.tag(e.dz,e.x);
        Pit.debris(e,e.x,12,145);
      }
      pose('attack03',Math.min(8,4+Math.floor(age*10)));
      S.radius=age*195;
      if(!S.hit&&Math.abs(this.waveDistance(e,P)-S.radius)<10&&P.y>G-11)
        S.hit=hurtHero(e.d.court.quake,sign(P.x-e.x),null);
      for(const o of e.pit.items)
        if(!o.dead&&!o.post&&Math.abs(this.waveDistance(e,o)-S.radius)<12)Pit.break(e,o);
      if(S.radius>270)rest(.5);
      return;
    }
    if(S.n==='cleave'){
      const a=this.combo[S.index],spin=S.index===2,after=t-a.wind;
      if(!spin&&t<a.track){
        e.dir=dir;
        e.dz+=clamp(P.dz-e.dz,-115*dt,115*dt);
        if(Math.abs(P.x-e.x)>34)e.vx=dir*a.pace;
      }
      if(spin&&t<.3)e.dir=dir;
      const spinTime=this.spinTime;
      if(spin)pose('attack02',KingSpin.frame(after,this.spinFps));
      else pose('attack01',after<0?Math.min(2,Math.floor(t/a.wind*4)):Math.min(6,3+Math.floor(after*16)));
      if(after>=0&&(!S.hit||spin&&after<spinTime)){
        const first=!S.hit;
        if(first){S.hit=true;Sound.fx('swing')}
        if(spin){
          if(first){shake(2);S.vx=0;S.vz=0}
          // Accelerate towards the hero without instantly reversing on a cross-up.
          const dx=P.x-e.x,dz=P.dz-e.dz,k=KingSpin.speed/Math.max(1,Math.hypot(dx,dz*2));
          const accel=after<.14?800:340;
          S.vx+=clamp(dx*k-S.vx,-accel*dt,accel*dt);
          S.vz+=clamp(dz*k-S.vz,-accel*dt/2,accel*dt/2);
          const stride=dt*Math.min(1,(spinTime-after)/.12);
          e.x=clamp(e.x+S.vx*stride,e.hw,W.w-e.hw);
          e.dz=clamp(e.dz+S.vz*stride,View.min,View.max);
        }
        const x=e.x+e.dir*a.reach;
        Pit.impact(e,x,e.dz,a.rx,a.rz,spin&&first);
        if(!S.damaged&&King.under(x,e.dz,a.rx,a.rz)&&P.y>G-(spin?27:36))
          S.damaged=hurtHero(spin?e.d.skillDmg.spin:e.d.dmg,sign(P.x-e.x),null);
      }
      if(spin&&after>spinTime+.15)rest(.85);
      else if(!spin&&after>.23)go('cleave',{index:S.index+1});
      return;
    }
    if(S.n==='jump'){
      if(t<.46){Object.assign(S,Pit.lead(e,.54));pose('attack03',t<.2?0:1);return}
      const flight=.7;
      if(S.takeoff===undefined){
        S.takeoff=W.t;e.dir=sign(S.x-e.x);S.goal=clamp(S.x-e.dir*23,16,W.w-16);
        S.vx=(S.goal-e.x)/flight;e.vy=-284;e.on=null;Sound.fx('leap');
      }
      if(!e.on){
        // Gravity and horizontal travel use world time even when frost slows the attack timer.
        e.vx=S.vx;e.dz=lerp(S.from,S.z,Math.min(1,(W.t-S.takeoff)/flight));pose('attack03',e.vy<0?2:3);return;
      }
      if(!S.land){
        S.land=t;e.dz=S.z;shake(6);Sound.fx('boom');puff(S.x,G,12);
        Pit.impact(e,S.x,S.z,44,17,true);
        Pit.debris(e,S.x,14,115);
        if(e.pit.stage>0)Pit.volley(e,Pit.lead(e,.66),.9);
        if(King.under(S.x,S.z,44,17)&&P.y>G-34)hurtHero(e.d.skillDmg.leap,e.dir,null);
        View.tag(S.z,S.x);
      }
      pose('attack03',Math.min(8,4+((t-S.land)*11|0)));
      if(t-S.land>.46)rest(.47);
      return;
    }
    if(S.n==='beams'){
      pose('attack01',t<S.wind?2:5);
      if(t>=S.wind&&!S.hit){
        S.hit=true;shake(3);Sound.fx('boom');
        for(const x of this.columns(S.x))if(King.under(x,S.z,22,12))hurtHero(e.d.dmg,sign(P.x-x),null);
      }
      if(t>S.wind+.28)rest(.42);
    }
  },
  columns(x){
    const out=[];
    for(let i=-4;i<=4;i++)if(x+i*52>=6&&x+i*52<W.w-6)out.push(x+i*52);
    return out;
  },
  draw(e){
    const S=e.st;if(!S)return;
    const G=King.G(),t=S.t;
    const ring=(x,z,rx,rz,f)=>View.at(z,x,()=>{
      View.disc(x,G,rx,rz,'#ff364a',.22);
      View.disc(x,G,rx*f,rz*f,'#ff6044',.34);
      View.hoop(x,G,rx,rz,f>.83?'#fff3ab':'#ff6953',2);
    });
    if(S.n==='hurl'&&S.axe){
      const a=S.axe;
      View.at(a.dz,a.x,()=>View.disc(a.x,G,14,4,'#210d21',.62));
    }
    if(S.n==='quake'&&S.slam)this.drawWave(e,S,G);
    if(S.n==='jump'){
      if(!S.land)ring(S.x,S.z,44,17,Math.min(1,t/1.16));
      else if(t-S.land<.34)View.at(S.z,S.x,()=>{
        const f=(t-S.land)/.34;
        View.hoop(S.x,G,12+32*f,5+12*f,'#fff4ae',3,1-f);
        View.disc(S.x,G,44,17,'#ec64fc',.45*(1-f));
      });
    }
    if(S.n==='cleave'&&S.index===2&&S.hit&&t<this.combo[2].wind+this.spinTime){
      const a=this.combo[2];
      View.at(e.dz,e.x,()=>{
        for(let j=0;j<3;j++)for(let i=0;i<15;i++){
          const u=j*2.094+(t-a.wind)*11.3-i*.07;
          g.fillStyle=i<5?'#fff3ff':'#bd60f5';
          g.fillRect(Math.round(e.x+Math.cos(u)*(a.rx-i*.5)),Math.round(G+Math.sin(u)*(a.rz-i*.2)),3,2);
        }
      });
    }
    if(S.n==='beams')for(const x of this.columns(S.x)){
      if(t<S.wind)ring(x,S.z,22,12,t/S.wind);
      View.at(S.z,x,()=>{
        if(t<S.wind)Goo.cell('fx_rune',52,(t*15|0)%8,x,G,26,6);
        else if(t<S.wind+.46)Goo.cell('fx_beam',60,Math.min(7,(t-S.wind)*17|0),x,G,30,126);
      });
    }
    if(S.n==='ram'&&S.lock&&!S.rush)this.drawRam(e,S,G);
  },
  drawWave(e,S,G){
    const r=S.radius;
    // Scan only the floor. At each depth the two edges are projected independently.
    for(let z=1;z<=View.max+5;z++){
      const d=2.4*(z-e.dz),y=Math.round(G+View.dy(z));
      if(Math.abs(d)>r+10)continue;
      for(const side of [-1,1]){
        const at=k=>{
          const x=e.x+side*Math.sqrt(Math.max(0,k*k-d*d));
          return Math.round(x+View.dx(x,z));
        };
        const edge=at(r+5),inner=at(Math.max(0,r-8));
        g.fillStyle='#ed4625';g.globalAlpha=.55;
        g.fillRect(Math.min(inner,edge),y,Math.abs(inner-edge),1);
        g.globalAlpha=1;g.fillStyle='#ffac3d';
        const crest=at(r+1);
        g.fillRect(Math.min(crest,edge),y,Math.abs(crest-edge),1);
        if(Math.abs(d)>r)continue;
        const rim=at(Math.max(0,r-2));
        g.fillStyle='#fff3b3';g.fillRect(Math.min(rim,crest),y,Math.abs(crest-rim),1);
        if((z*5+side)%7===0){
          const h=4+Math.floor(4*(1+Math.sin(z*3.2+side*r*.16)));
          for(let j=0;j<h;j++){
            const x=crest-side*(j>>1),w=1+Math.floor(4*(1-j/h));
            g.fillStyle=j<h*.5?'#ff8c30':'#ffd05c';g.fillRect(x-2,y-j,w,1);
          }
          g.fillStyle='#fff6bd';g.fillRect(crest-7*side,y-h-3,2,2);
          const x=crest-12*side;
          g.fillStyle='#382636';g.fillRect(x,y-h,5,4);
          g.fillStyle='#a17660';g.fillRect(x+1,y-h,3,2);
        }
      }
    }
    View.at(e.dz,e.x,()=>{
      for(let i=0;i<9;i++)for(let j=0;j<Math.min(r,36);j+=2){
        const angle=i*.7+.07*Math.sin(j*.52+i);
        g.fillStyle=j<r-20?'#291b2c':'#ffbe52';
        g.fillRect(Math.round(e.x+Math.cos(angle)*j),G+Math.round(Math.sin(angle)*j*.4),3,2);
      }
    });
  },
  drawRam(e,S,G){
    // Only the locked heading is visible, and only until the charge starts.
    const dx=S.end-e.x,dz=S.endZ-e.dz;
    const len=Math.hypot(dx,dz);
    if(len<1)return;
    g.save();
    g.fillStyle='#ff4757';
    for(let j=0;j<len;j++){
      const x=e.x+dx*j/len,z=e.dz+dz*j/len;
      g.fillRect(Math.round(x+View.dx(x,z))-1,Math.round(G+View.dy(z))-1,2,2);
    }
    g.fillStyle='#fff2b0';
    for(let j=len;j>=5;j-=32){
      const x=e.x+dx*j/len,z=e.dz+dz*j/len;
      const cx=x+View.dx(x,z),cy=G+View.dy(z);
      for(let i=-4;i<=4;i++){
        const px=cx-(dx*Math.abs(i)+dz*i)/len,py=cy+(dx*i-dz*Math.abs(i))/len;
        g.fillRect(Math.round(px),Math.round(py),2,2);
      }
    }
    g.restore();
  }
};
