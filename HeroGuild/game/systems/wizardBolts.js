// Bolts remember the attack that fired them, even after a swap. Depth uses
// half the horizontal scale, as it does for the soldier's returning blade.
const WizardBolts={
  colors:['#ffffff','#aeeaff','#bc8eff'],
  alive:f=>f&&f.hp>0&&!f.gone&&!f.fall,
  depth:(a,b)=>View.active&&a.dz!=null&&b.dz!=null?2*(b.dz-a.dz):0,
  targets(z){
    const distance=f=>Math.hypot(f.x-z.x,heart(f)[1]-z.y,this.depth(z,f));
    return W.foes.filter(this.alive).sort((a,b)=>distance(a)-distance(b))
  },
  aim(z,f){
    const dx=f.x-z.x,dy=heart(f)[1]-z.y,dz=this.depth(z,f);
    const k=z.speed/(Math.hypot(dx,dy,dz)||1);
    z.vx=dx*k;z.vy=dy*k;z.vz=dz*k*.5
  },
  cast(from,e,k,attack,slant,echo){
    const heavy=!!e.heavy,speed=e.speed,scale=echo?from.echo:1;
    const z={x:from.x,y:from.y-10,dz:from.dz,speed,echo,attack,scale,
      kind:heavy?'heavy':'bolt',dmg:e.dmg*k*scale,
      vx:from.dir*speed*(slant?SLANT[0]:1),vy:slant*SLANT[1]*speed,vz:0};
    if(echo){
      const f=this.targets(z)[0];
      if(f)this.aim(z,f);
      Wizard.echo(from,sign(z.vx)||from.dir,heavy)
    }
    this.launch(z)
  },
  launch(z){
    W.zones.push({...z,wizardBolt:true,t:0,life:1.5,ox:z.x,hit:new Set,
      step:(q,dt)=>this.fly(q,dt),
      draw:q=>WizardFx.orb(q.x,q.y,q.vx,q.vy,q.t,q.kind,q.echo)})
  },
  split(z,c){
    z.life=0;
    const foes=this.targets(c),share=c.e.shard;
    for(let i=0;i<3;i++){
      const fan=(i-1)*.94;
      this.launch({kind:'shard',echo:z.echo,attack:z.attack,dmg:z.dmg*share,scale:z.scale*share,
        x:c.x,y:c.y-12,dz:c.dz,speed:z.speed,vx:Math.sin(fan)*192,vy:-Math.cos(fan)*152,vz:0,
        target:foes.length?foes[i%foes.length]:null})
    }
    spark(c.x,c.y,12,this.colors,106,.24);View.tag(c.dz,c.x);Sound.fx('shine')
  },
  fly(z,dt){
    if(z.kind==='shard'){
      if(!this.alive(z.target))z.target=this.targets(z)[0];
      // Separate above the cluster before diving. An immediate collision
      // inside the gravity well would hide the entire split.
      if(z.t>.105&&z.target)this.aim(z,z.target)
    }else{
      // Test the whole segment from the caster's hand before touching foes.
      const c=Wizard.core();
      if(c&&!View.off(z,c,10)){
        const dx=c.x-z.x,dy=c.y-z.y;
        const t=clamp((dx*z.vx+dy*z.vy)/(z.vx*z.vx+z.vy*z.vy||1),0,dt);
        if(Math.hypot(dx-z.vx*t,dy-z.vy*t)<=19)return this.split(z,c)
      }
    }
    z.ox=z.x+=z.vx*dt;z.y+=z.vy*dt;
    if(z.dz!=null)z.dz+=z.vz*dt;
    const {x,y,dz}=z,heavy=z.kind==='heavy',r=heavy?6:4,B=[x-r,y-r,x+r,y+r];
    if(x<0||x>W.w||y<-12){z.life=0;return}
    if(z.kind==='shard'&&z.t<=.105)return;
    if(Pit.boss)Pit.playerHit(B,dz);
    if(Tomb.deep)Tomb.cut(B,dz,z);
    if(y>=W.groundAt(x)||Tomb.deep&&Tomb.solids.some(o=>Math.abs(x-o.x)<o.rx&&Math.abs(dz-o.z)<o.rz+2)){
      spark(x,y,4,this.colors,60,.16);View.tag(dz,x);z.life=0;return
    }
    const src=View.src;View.src=dz;
    Studio.mark(B,'#7cf0a0',dz);
    for(const f of W.foes){
      if(!this.alive(f)||z.hit.has(f))continue;
      const body=!View.off(z,f,12)&&overlap(B,boxOf(f,f.d.body));
      if(!body)continue;
      z.hit.add(f);
      hurtFoe(f,z.dmg,{...z.attack,guardScale:z.scale,ranged:true,dir:sign(z.vx||f.x-x),kb:heavy?68:20});
      spark(x,y,heavy?7:4,this.colors,84,.17);View.tag(dz,x);
      if(!heavy){z.life=0;break}
      shake(1.5)
    }
    View.src=src
  }
};

Object.assign(FXS,{
  arcBolt(p,e,k){
    const slant=slope(p),attack=how(p,e),m=Wizard.mirror();
    if(p.act)p.act.sent=slant;
    WizardBolts.cast(p,e,k,attack,slant,false);
    if(m)WizardBolts.cast(m,e,k,attack,slant,true);
    Sound.fx(e.heavy?'slash':'swing');
    spark(p.x+p.dir*8,p.y-10,4,WizardBolts.colors,52,.15)
  },
  // Fire from the staff tip. The caster recoils independently of the projectile.
  starDrop(p,e,k){
    const x=clamp(p.x+5*p.dir,1,W.w-1),y=p.y+1,dz=p.dz;
    // Like arc bolts, pass through one-way platforms to reach targets below.
    const floor=W.groundAt(x),core=Wizard.core();
    p.vy=Math.min(p.vy,-e.recoil);
    Sound.fx('whoosh');
    W.zones.push({wizard:'plunge',x,y,dz,ox:x,t:0,life:1.5,cast:p.act,
      draw:z=>WizardFx.plunge(x,z.y,y,z.t),
      step(z,dt){
        const next=Math.min(floor,z.y+e.speed*dt),B=[x-4,z.y-4,x+4,next+4];
        z.y=next;
        Studio.mark(B,'#7cf0a0',dz);
        const hit=W.foes.find(f=>WizardBolts.alive(f)&&(
          !View.off(z,f,12)&&overlap(B,boxOf(f,f.d.body))
        ));
        if(next<floor&&!hit)return;
        z.life=0;
        // The ring spreads at the target's feet. Damage stays at the point of contact.
        const ring=hit?.on&&!flies(hit)?hit:z;
        Wizard.detonate(z,'plunge',e.r,e.dmg*k,64,e.brk,ring);
        if(core&&core===Wizard.core()){
          const echo={x:core.x,y:core.y,dz:core.dz,cast:z.cast};
          Wizard.detonate(echo,'core',e.r,e.echo*k,0,1);
          Sound.fx('shine')
        }
        Sound.fx('glass');shake(2)
      }
    })
  },
  mirrorStep(p,e){
    const {x,y,dz,hw}=p,dir=Number(Input.held('right'))-Number(Input.held('left'))||p.dir;
    Wizard.placeMirror(p,e);
    // Walk the leading edge up to the first wall. A lower floor never snaps
    // an airborne caster down; moveBody will handle the landing normally.
    for(let i=1;i<=e.reach;i++){
      const nx=clamp(x+i*dir,hw,W.w-hw);
      if(W.groundAt(nx+dir*(hw-1))<y-3||Tomb.active&&Tomb.walls?.(nx,dz))break;
      p.x=nx
    }
    p.y=Math.min(y,W.groundAt(p.x-hw+1),W.groundAt(p.x+hw-1));
    p.dir=dir;p.vx=p.vy=0;p.push=p.dash=p.blink=null;
    p.calm=p.inv=Math.max(p.inv,.35);
    Wizard.flash(x,y,p.x,p.y,dz);Sound.fx('dash');
    for(const u of [x,p.x])spark(u,y-9,9,WizardBolts.colors,88,.27)
  },
  frostNova(p,e,k){
    const {x,dz}=p,y=p.y-9,r=e.r,B=[x-r,y-r,x+r,y+r];
    Wizard.burst(p.x,p.y,p.dz,'frost',r);
    if(Pit.boss)Pit.playerHit(B,dz);
    if(Tomb.deep)Tomb.cut(B,dz,p.act);
    Studio.mark(B,'#7cf0a0',dz);
    for(const f of W.foes){
      if(!WizardBolts.alive(f))continue;
      const rect=boxOf(f,f.d.body),depth=WizardBolts.depth(p,f);
      const [l,t,a,b]=rect;
      if(Math.hypot(x-clamp(x,l,a),y-clamp(y,t,b),depth)>r)continue;
      hurtFoe(f,e.dmg*k,{...how(p,e),dir:sign(f.x-x)||p.dir,kb:0});
      if(!f.d.boss)chill(f,e.freeze)
    }
    spark(x,y,18,['#ffffff','#b8fbff','#74cfff'],130,.36);
    Sound.fx('glass');shake(3)
  }
});
