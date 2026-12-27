// Light belongs to this spirit. The raised shield and the foes caught on it
// belong to this action, so a dash or a swap cancels them immediately.
const Templar={
  gain(){
    const s=P.spirit();
    s.light=Math.min(3,(s.light||0)+1)
  },
  spend(p){
    const s=p.spirit(),light=s.light||0;
    s.light=0;
    return light
  },
  hold(a,dt){
    a.guard+=dt;
    if(a.i!==2)return false;
    // A tap gets the perfect window. After timeout only a new press can raise it.
    const held=Input.held('skill'+(a.slot+1));
    if(a.guard<=a.aegis.window+1e-8||held&&a.guard+1e-8<a.aegis.maxHold)return true;
    delete a.guard;
    a.i++;a.t=0;a.fresh=true;
    return true
  },
  intercept(s,B){
    return P.act?.guard!==undefined&&s.vx*P.dir<0&&overlap(B,boxOf(P,[3,-21,14,1]))
  },
  block(){
    TemplarFx.hit(false);Sound.fx('parry');shake(2);
    Game.stop=Math.max(Game.stop,.045)
  },
  absorb(){
    P.wardT=0;P.calm=P.inv=.45;
    this.block();Sound.fx('shine');
    spark(P.x,P.y-10,16,['#fffbd5','#ffcd54'],110,.28)
  },
  parry(e,src){
    const s=P.spirit(),k=Q(s.id).attack*powerUp();
    this.gain();
    P.calm=P.inv=.38;
    // Reverse a shot in place. With gravity unchanged, even a lobbed stone
    // retraces its arc. Ground hazards and running wolves can't be reflected.
    if(src?.team==='foe'&&!['wave','quake','pack'].includes(src.kind)){
      Object.assign(src,{team:'hero',vx:-src.vx,vy:-src.vy,life:Math.max(src.life,1.6),
        dmg:Math.max(e.dmg,src.dmg*e.reflect)*k,kb:e.kb,shake:3,...how(P,e)});
      src.hit.clear()
    }
    FXS.hit(P,e,k);
    TemplarFx.hit(true);Sound.fx('parry');Sound.fx('shine');
    shake(5);Game.stop=Math.max(Game.stop,.105)
  },
  // Resolve the shield after the hero has moved. Only the first contact
  // deals damage. Further frames push via the normal enemy collision solver.
  drive(p,dt){
    const a=p.act,{def:e,k,light,hit,held}=a.rush,d=p.dir,B=boxOf(p,e.box);
    if(Pit.boss)Pit.playerHit(B,p.dz,d);
    if(Tomb.deep)Tomb.cut(B,p.dz,a);
    if(!hit.size)Studio.mark(B,'#7cf0a0');
    for(const f of W.foes){
      if(f.hp<=0||f.gone||f.fall||hit.has(f))continue;
      if(View.off(p,f,16)||!overlap(B,boxOf(f,f.d.body)))continue;
      hit.add(f);
      const ok=hurtFoe(f,(e.dmg+light*e.per)*k,{dir:d,shieldDamage:6,...how(p,e)});
      if(ok===false||f.hp<=0||f.d.boss||f.d.dummy)continue;
      held.add(f);f.air=f.act=null;f.warn=0;
      Game.stop=Math.max(Game.stop,.035)
    }
    let crash=false;
    for(const f of held){
      if(f.hp<=0||f.gone||View.off(p,f,18)||Math.abs(f.y-p.y)>32)continue;
      const dx=clamp((p.x-f.x)*d+21,0,e.speed*dt+3),nx=f.x+d*dx;
      f.stun=Math.max(f.stun,.35);
      if(nx<=f.hw||nx>=W.w-f.hw||W.groundAt(nx+d*(f.hw-1))<f.y-3){
        if(nx<=f.hw||nx>=W.w-f.hw)f.x=clamp(nx,f.hw,W.w-f.hw);
        hurtFoe(f,(e.wall+light*e.wallPer)*k,{dir:d,...how(p,e)});
        f.kick=null;f.stun=Math.max(f.stun,e.stun);
        if(!crash)TemplarFx.crash(f.x+d*f.hw,f.y,f.dz,light);
        crash=true
      }else f.kick={vx:d*dx/dt,t:dt}
    }
    if(crash||p.wall){
      if(!crash)TemplarFx.crash(p.x+d*p.hw,p.y,p.dz,light);
      Sound.fx('door');shake(crash?6:3);
      Game.stop=Math.max(Game.stop,crash?.115:.045);
      a.i=a.def.fx.find(f=>f.type==='brake').at;a.t=0;a.fresh=true;
      delete a.rush
    }
  }
};

Object.assign(FXS,{
  raiseShield(p,e){
    p.act.guard=0;p.act.aegis=e;p.push=null;
    Sound.fx('armor')
  },
  shieldRush(p,e,k){
    // Spend once on launch. Both impacts and the entire effect use this amount.
    p.act.rush={def:e,k,light:Templar.spend(p),hit:new Set,held:new Set};p.push=null;
    TemplarFx.charge();Sound.fx('dash')
  },
  brake(p){delete p.act.rush},
  consecrate(){Sound.fx('shine')},
  // The landing frame waits for terrain contact, including when the cast
  // begins in midair. Only the entrance lifts the hero first.
  descend(p,e){
    if(e.height){
      p.y=Math.min(p.y,Math.max(20,p.y-e.height));p.on=null;
      p.calm=p.inv=Math.max(p.inv,.55);
      Sound.fx('whoosh')
    }
    if(!p.on){p.vy=360;p.push=null}
  },
  sanctuary(p,e,k){
    p.wardT=e.ward;
    FXS.hit(p,{...e,box:[-e.r,-36,e.r,5]},k);
    TemplarFx.swap(e.r);Sound.fx('door');Sound.fx('shine');
    shake(5)
  },
  judgment(p,e,k){
    const n=Templar.spend(p),r=e.r+e.widen*n,x=p.x+p.dir*e.reach;
    FXS.hit(p,{...e,box:[e.reach-r,-115,e.reach+r,6],dmg:e.dmg+n*e.per,
      brk:e.brk+n*e.extra,shieldDamage:3+3*n},k);
    TemplarFx.judge(x,p.y,r,n,p.dz);Sound.fx('big');Sound.fx('boom');
    shake(5+n);Game.stop=Math.max(Game.stop,.07+.02*n)
  }
});
