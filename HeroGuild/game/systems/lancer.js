// Sizes in world pixels. The first style is also
// the fallback for profiles that still have a retired icon selected.
const valorBars=[
  {id:'horizontal',name:'横条',w:22,h:2},
  {id:'vertical',name:'竖条',w:5,h:18},
  {id:'center',name:'中间展开',w:22,h:2}
];
function valorBar({id,w,h}){
  return `<span class="valorBar ${id}" style="--w:${w};--h:${h}" aria-hidden="true"><i></i></span>`
}

// Distance is sampled after wall and depth collision. A forced move (knockback,
// charge attack or Shift) never pays for the next attack.
const Lancer={
  get valor(){return SP('lancer').valor},
  get ramCostText(){return Math.round(SP('lancer').dash.valorCost*100)+'%'},
  get now(){return Game.run?.combatTime??Game.run?.time??0},
  burst(s){
    const left=(s.rallyUntil||0)-this.now;
    return left>1e-8?left:0
  },
  ready(){
    const s=P.spirit(),now=this.now;
    const idle=Math.max(0,now-(s.rodeAt??0));
    const ratio=Math.max(0,(s.valor||0)-Math.max(0,idle-.8)/1.2);
    return {ratio,full:ratio>=1,burst:this.burst(s),
      haste:Math.max(0,(s.hasteUntil||0)-now),idle}
  },
  speed(){
    const {ratio,haste}=this.ready();
    return 1+ratio*this.valor.speedBonus+(haste>0 ? .3 : 0)
  },
  gain(p,amount,dt=0){
    const s=p.spirit(),{ratio,full}=this.ready();
    s.rodeAt=this.now+dt;
    s.valor=Math.min(1,ratio+amount);
    if(!full&&s.valor>=1-1e-8){
      s.valor=1;s.filledAt=s.rodeAt;Sound.fx('shine');
      spark(p.x+24*p.dir,p.y-12,6,['#fff4aa','#70ffec'],62,.2)
    }
  },
  move(p,dx,dz,dt){
    const s=p.spirit(),a=p.act,distance=Math.hypot(dx,dz);
    const steer=Input.held('left')!==Input.held('right')||
      View.on&&Input.held('up')!==Input.held('down');
    s.riding=distance>.001&&distance<Math.max(12,ST.base.dashSpeed*dt*1.5)&&
      !p.dead&&!(p.stun>0)&&!p.push&&!p.blink&&
      !p.dash&&steer&&(!a||a.kind==='combo'&&!a.charged&&!a.def.slam);
    if(s.riding){
      const {runSeconds,rallyRate}=this.valor;
      // Count the fraction of a running step actually travelled. Extra speed
      // and diagonal input cannot feed back into progressively faster charging.
      const gain=Math.min(dt,distance/heroSpeed())/runSeconds;
      this.gain(p,gain*(this.burst(s)>0?rallyRate:1),dt)
    }
    // An empowered animation keeps the remaining half, even during a long fall.
    if(p.dash?.ram||a?.charged||a?.def.icon==='cavalry')s.rodeAt=this.now+dt;
    this.trample(p,s.riding&&!!p.on);
    const burst=this.burst(s);
    if(a?.charged&&a.slot!==2&&burst>dt&&distance>1&&W.t>=(a.trail||0)){
      a.trail=W.t+.085;
      const {x,y,dz,dir}=p;
      W.zones.push({x,ox:x,dz,t:0,life:Math.min(.22,burst),back:true,
        draw(z){LancerFx.rider(x-6*dir,y,dir,z.t,.48*(1-z.t/z.life))}})
    }
  },
  get meterStyle(){return valorBars.find(v=>v.id===Studio.cfg.valorStyle)||valorBars[0]},
  // The HUD uses screen coordinates. Follow the same camera shake and depth
  // offset as the rider, with a small inset so the meter survives at walls.
  meter(p,ratio,full){
    const m=$('valor'),z=UI.zoom,r=UI.r;
    const x=p.x+(View.active?View.dx(p.x,p.dz):0)-clamp(cam.x+cam.sx,0,Math.max(0,W.w-VW));
    const y=p.y+(View.active?View.dy(p.dz):0)-clamp(cam.y+cam.sy,0,Math.max(0,W.h-VH));
    const style=this.meterStyle,{w,h,id}=style;
    if(m.dataset.mark!==id){
      m.dataset.mark=id;m.innerHTML=valorBar(style)
    }
    // Leave room for the upright lance. The vertical option sits next to
    // the helmet and stays on the same side when the player turns.
    const edge=1-UI.vx/z,vertical=id==='vertical';
    const left=clamp(vertical?x-12-w:x-w/2,edge,VW-w-edge);
    const top=Math.max(1-UI.vy/z,vertical?y-27-h/2:y-37-h);
    // Interaction prompts share the stage and must clear the meter.
    this.meterTop=(UI.vy+Math.round(top*z))/r;
    m.style.transform='translate('+Math.round(left*z)/r+'px,'+Math.round(top*z)/r+'px)';
    m.style.setProperty('--charge',ratio);
    $('lancerHud').style.setProperty('--charge',ratio);
    const percent=Math.floor(100*ratio+1e-8);
    if(m.value!==percent){
      m.value=percent;m.setAttribute('aria-valuenow',percent)
    }
    m.classList.toggle('full',full);
    if(full){
      // Follow simulation time through hit stop, pause and slow motion.
      const elapsed=Math.max(0,this.now-(p.spirit().filledAt??0));
      const span=vertical?h-2:id==='center'?w/2:w;
      const sweep=Math.round(lerp(span,-4,Math.min(1,elapsed/.45)));
      m.style.setProperty('--sweep',sweep);
      const pulse=elapsed<.45?1:.98+.075*Math.cos((elapsed-.45)*Math.PI*1.5);
      m.style.setProperty('--pulse',pulse.toFixed(3))
    }
  },
  icons(slots){
    const {ratio,full,burst}=this.ready();
    this.meter(P,ratio,full);
    const cds=P.cds[P.cur];
    for(const [i,slot] of slots.entries()){
      slot.rally=i<2?burst:0;
      const fast=slot.rally>0&&cds?.[i]>0;
      slot.e.classList.toggle('rally',fast);
      const empowered=full&&!(cds?.[i]>0);
      slot.icon=slot.s.icon+(burst>0?'_rally':'')+(empowered?'_ready':'');
      slot.e.title=slot.s.name+(burst>0&&i<2?' · 号令':'')+(empowered?' · 满战意':'')+(fast?' · 冷却恢复加倍':'')
    }
    const ult=slots[2];
    ult.rallyCount=burst?String(Math.ceil(burst-1e-8)):'';
    ult.e.classList.toggle('rallying',!!burst);
    if(burst)ult.e.title+=' · 号令剩余 '+ult.rallyCount+' 秒';
    ult.barColor='#ffe07c';
    ult.bar=Math.ceil(22*burst/this.valor.rallySeconds)
  },
  // Snapshot the form only after the input has passed its cooldown check.
  prepare(a){
    if(a.kind!=='combo'&&a.kind!=='skill')return;
    if(!this.ready().full)return;
    P.spirit().valor=.5;
    P.spirit().rodeAt=this.now;
    a.charged=true;
    if(a.kind==='combo'){
      if(a.def.slam)a.def={...a.def,slam:{...a.def.slam,r:62,brk:11}};
      else a.def=SP('lancer').charge
    }else if(a.def.charged)a.def=a.def.charged
  },
  // A pass ends only after the horse clears the target. Turning in place,
  // pausing inside a boss or finishing a dash cannot score another hit.
  contacts:new WeakMap(),
  trample(p,moving){
    const impact=SP('lancer').contact,box=boxOf(p,impact.box);
    const rush=p.dash?.ram||p.act?.ride;
    if(moving)Studio.mark(box,'#7cf0a0',p.dz);
    for(const f of W.foes){
      if(f.hp<=0||f.gone||f.fall)continue;
      const previous=this.contacts.get(f);
      if(rush?.targets.has(f)){
        if(!previous?.inside)this.contacts.set(f,{inside:true,until:W.t+impact.cooldown});
        continue
      }
      if(!moving&&!previous?.inside)continue;
      const body=!View.off(p,f,8)&&overlap(box,boxOf(f,f.d.body));
      if(!body){
        if(previous)previous.inside=false;
        continue
      }
      if(!moving||previous?.inside)continue;
      if(previous?.until>W.t){previous.inside=true;continue}
      this.contacts.set(f,{inside:true,until:W.t+impact.cooldown});
      const hp=f.hp;
      hurtFoe(f,impact.dmg*Q('lancer').attack*powerUp(),{
        by:'dash',dir:sign(f.x-p.x)||p.dir,kb:impact.kb,brk:impact.brk
      });
      if(f.hp<hp)this.lift(f,impact.liftSpeed)
    }
  },
  startRam(p){
    const dash=SP('lancer').dash,s=p.spirit();
    // Pay once, after the dash has been accepted, using the post-decay value.
    s.valor=Math.max(0,this.ready().ratio-dash.valorCost);
    s.rodeAt=this.now;
    p.dash.ram={...dash,kind:'dash',targets:new Set()};
    LancerFx.ram(p)
  },
  ram(p){
    const ram=p.dash.ram,first=!ram.targets.size;
    const target=FXS.hit(p,ram,Q('lancer').attack*powerUp());
    if(target){
      LancerFx.impact(p,target);
      shake(1.5);
      if(first&&W.room==='yard')Town.learn('dash')
    }
  },
  swing(p,e){
    if(e.lance==='circle')LancerFx.circle(p,e.reach);
    else if(e.lance==='sweep'||e.lance==='arrival')LancerFx.sweep(p,e.reach,e.lance==='arrival');
    else LancerFx.thrust(p,e.reach,e.lance==='heavy')
  },
  drive(p,dt){
    const a=p.act,r=a.ride;
    if(a.i>=r.end)return;
    FXS.hit(p,r,r.k);
    // A large, immovable target must stay in front of the follow-up strike.
    if(a.kind==='skill'&&Game.boss&&r.targets.has(Game.boss)&&(Game.boss.x-p.x)*p.dir<=23)r.speed=0;
    if(!r.caught)return;
    // Keep caught foes just ahead of the horse using the regular movement solver.
    for(const f of r.caught){
      if(f.hp<=0||f.gone||View.off(p,f,16)||Math.abs(f.y-p.y)>30)continue;
      const dx=clamp((p.x-f.x)*p.dir+26,0,r.speed*dt+4);
      f.stun=Math.max(f.stun,.25);
      if(dx)f.kick={vx:p.dir*dx/dt,t:dt}
    }
  },
  canLaunch(f){
    return f.hp>0&&!f.d.boss&&!f.d.mini&&!f.d.dummy&&(!f.d.armor||f.broken>0)
  },
  catchFoe(p,r,f){
    if(!this.canLaunch(f))return;
    f.act=f.air=null;f.warn=0;
    if(r.caught)r.caught.add(f);
    else{f.kick={vx:210*p.dir,t:.22};f.stun=Math.max(f.stun,.32)}
  },
  lift(f,v){
    if(!this.canLaunch(f))return;
    // Keep the horizontal impulse from the hit. Flying enemies have no gravity.
    f.act=f.air=null;f.warn=0;
    f.stun=Math.max(f.stun,2*v/GRAV+.1);
    if(!flies(f)){f.on=null;f.vy=-v}
  },
  army(p,e,k){
    const {x,y,dz,dir}=p;
    // The leader and the trailing riders share one hit per target.
    const charged=!!p.act.charged;
    const wave={...e,...(charged?e.boost:{}),k,kind:'skill',targets:new Set(),repulse:true};
    p.push=null;p.act.ride=wave;
    const formation=[[0,-1],[.11,1]];
    if(charged)formation.push([.22,0]);
    for(const [delay,lane] of formation){
      const rider={x:x-30*dir,y,dir,dz};
      W.zones.push({t:-delay,life:.88,ox:x,dz,back:lane<0,
        step(z){
          if(z.t<0)return;
          const X=x+dir*(z.t*292-30);
          if(dir>0?X<3:X>W.w-3)return;
          if(X<3||X>W.w-3||W.groundAt(X)<rider.y-4){z.life=0;return}
          rider.x=z.ox=X;rider.y=under(X,rider.y);
          const src=View.src;
          View.src=dz;
          try{FXS.hit(rider,wave,k)}finally{View.src=src}
        },
        draw(z){
          if(z.t<0)return;
          const fade=clamp(Math.min(z.t*16,(z.life-z.t)*8),0,1);
          LancerFx.rider(rider.x,rider.y+lane*7,dir,z.t+lane*.05+.06,fade*.84)
        }
      })
    }
  }
};
Object.assign(FXS,{
  rideOut(p,e,k){
    p.push=null;
    p.act.ride={...e,k,kind:p.act.kind,targets:new Set(),caught:new Set()};
    Sound.fx('dash')
  },
  lanceCleave(p,e,k){
    LancerFx.crack(p,e.box[2]);Sound.fx('crack');
    FXS.hit(p,e,k)
  },
  lanceHaste(p){
    View.slow=0;p.push=null;
    p.spirit().hasteUntil=Lancer.now+2
  },
  lanceLift(p,e,k){
    LancerFx.upper(p,!!p.act.charged);
    Sound.fx('whoosh');FXS.hit(p,e,k)
  },
  rally(p){
    const s=p.spirit();
    s.valor=Lancer.ready().ratio;s.rodeAt=Lancer.now;s.rallyUntil=Lancer.now+Lancer.valor.rallySeconds;
    LancerFx.start(p,!!p.act.charged);
    Sound.fx('shine')
  },
  cavalry(p,e,k){
    Sound.fx('door');Lancer.army(p,e,k)
  }
});
