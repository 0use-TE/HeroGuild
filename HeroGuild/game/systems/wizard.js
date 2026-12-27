// A conjuration belongs to its room, so a retry, a door or a new demo clears
// it with the other zones. A meteor locks its ingredients on the casting frame.
const Wizard={
  core:()=>W.zones.find(z=>z.wizard==='core'&&!z.bound&&z.t<z.life),
  mirror:()=>W.zones.find(z=>z.wizard==='mirror'&&!z.bound&&z.t<z.life),
  form:(c,m)=>c?(m?'apocalypse':'collapse'):(m?'twinstar':'meteor'),
  names:{meteor:'陨星降临',twinstar:'双星坠落',collapse:'星核坍缩',apocalypse:'星界毁灭',rift:'空间裂隙'},
  icons(slots){
    const c=this.core(),m=this.mirror(),form=this.form(c,m);
    slots.forEach((o,i)=>{
      const z=i===0?c:i===1?m:null;
      const icon=i===2?form:c&&m?'rift':o.s.icon;
      if(o.icon!==icon){
        o.icon=icon;
        o.e.title=(this.names[icon]||o.s.name)+(icon==='rift'?' · '+o.s.name:'');
        o.e.setAttribute('aria-label',o.e.title)
      }
      o.bar=z?Math.ceil(22*(z.life-z.t)/z.life):0;
      o.barColor=i===0?'#e9a0ff':'#72faff'
    })
  },
  flash(x,y,X,Y,dz){
    W.zones.push({t:0,life:.32,dz,ox:x,draw:z=>WizardFx.blink(x,y,X,Y,z.t)})
  },
  burst(x,y,dz,kind,r){
    W.zones.push({t:0,life:kind==='apocalypse'?.46:.32,dz,ox:x,draw:z=>WizardFx.burst(x,y,z.t/z.life,kind,r)})
  },
  echo(m,dir,heavy){
    m.dir=dir;m.pose=heavy?'wizard_attack01':'wizard_attack02';m.castAt=m.t
  },
  placeMirror(p,{life,echo}){
    const old=this.mirror();
    if(old)old.life=0;
    const {x,y,dir,dz}=p;
    W.zones.push({wizard:'mirror',x,y,dir,dz,ox:x,t:0,life,echo,back:true,
      draw(m){
        if(m.t>=m.life)return;
        const left=m.life-m.t,dt=m.t-m.castAt;
        let pose='wizard_idle',frame=(m.t*8|0)%6;
        if(m.channel){
          pose='wizard_cast';frame=Math.min(5,dt*18|0)
        }else if(dt<.19){
          pose=m.pose;frame=3+Math.min(2,dt*16|0)
        }
        WizardFx.mirror(x,y,m.t,left);
        sprite(pose,frame,x,y-lift(pose),{flip:m.dir<0,alpha:Math.min(.73,left*5),
          over:.52,overColor:'#47edff'})
      }
    })
  },
  // Use the regular knockback solver so enemies cannot be pulled through a ledge.
  pull(c,dt){
    const power=c.bound?1.65:1;
    for(const f of W.foes){
      if(f.hp<=0||f.gone||f.fall||f.d.boss||f.d.dummy||f.freeze>0||View.off(c,f,23))continue;
      const dx=c.x-f.x,dy=c.y-f.y+10;
      if(Math.hypot(dx,dy)>c.e.pull*power)continue;
      const vx=clamp(dx*10,-128,128)*power;
      f.kick={vx,t:dt};
      if(flies(f))f.vy=clamp(dy*5,-80,80);
      if(View.on&&f.dz!=null&&c.dz!=null)f.dz+=clamp(c.dz-f.dz,-5,5)*dt*7
    }
  },
  // Closest point on the beam, including the foreground/background axis.
  beam(c,m){
    const dx=c.x-m.x,dy=c.y-(m.y-11),dz=View.active?c.dz-m.dz:0;
    const len=dx*dx+dy*dy+dz*dz||1;
    for(const f of W.foes){
      if(f.hp<=0||f.gone||f.fall)continue;
      const X=f.x-m.x,Y=f.y+(f.d.body[1]+f.d.body[3])/2-m.y+11,Z=View.active?f.dz-m.dz:0;
      const u=clamp((X*dx+Y*dy+Z*dz)/len,0,1);
      if(Math.hypot(X-u*dx,Y-u*dy,Z-u*dz)>6+f.d.body[2])continue;
      this.at(f,()=>hurtFoe(f,c.e.beam*c.k,{by:MARK,cast:c.cast,dir:sign(dx),ranged:true,kb:0,hitStun:.035}))
    }
  },
  at(z,hit){
    const src=View.src;View.src=z.dz;
    try{hit()}finally{View.tag(z.dz,z.x);View.src=src}
  },
  detonate(z,kind,r,dmg,kb,brk,ring=z){
    const {x,y,dz,cast}=z;
    this.at(z,()=>{
      blast(x,y,r,dmg,{by:cast?.kind||'skill',cast,ranged:true,kb,brk});
      this.burst(x,ring.y,ring.dz??dz,kind,r);
      if(Tomb.deep)Tomb.cut([x-r,y-r,x+r,y+r],dz,cast)
    })
  },
  makeCore(p,e,k){
    const old=this.core();
    if(old)old.life=0;
    const x0=p.x+p.dir*10,y0=p.y-16,x=clamp(p.x+p.dir*e.reach,9,W.w-9),y=under(x,p.y)-11;
    Sound.fx('soul');
    W.zones.push({wizard:'core',x:x0,y:y0,dz:p.dz,ox:x0,e,k,cast:p.act,life:e.life,t:0,pulse:0,
      step(c,dt){
        if(!c.life)return;
        const u=1-(1-Math.min(1,c.t/.18))**2;
        c.ox=c.x=lerp(x0,x,u);c.y=lerp(y0,y,u)-Math.sin(u*Math.PI)*7;
        if(c.t>=c.life){
          if(!c.bound){
            Wizard.detonate(c,'core',e.r,e.dmg*k,65,e.brk);
            Sound.fx('glass');shake(2)
          }
          return
        }
        if(u<1)return;
        Wizard.pull(c,dt);
        const m=Wizard.mirror();
        if(!c.bound&&m&&(c.pulse-=dt)<=0){
          c.pulse+=.25;Wizard.beam(c,m)
        }
      },
      draw(c){
        if(c.t>=c.life)return;
        const m=c.partner||Wizard.mirror();
        const orbY=c.y-12;
        if(m&&m.t<m.life){
          const ox=View.active?View.dx(m.x,m.dz)-View.dx(c.x,c.dz):0;
          const oy=View.active?View.dy(m.dz)-View.dy(c.dz):0;
          const u=c.bound?Math.min(1,(c.t-c.lock)/.55):0;
          WizardFx.rift(lerp(m.x+ox,c.x,u),lerp(m.y-11+oy,orbY,u),c.x,orbY,c.t)
        }
        WizardFx.core(c.x,orbY,c.t,c.life-c.t,!!c.bound)
      }
    })
  },
  target(p,reach,except){
    const x=clamp(p.x+reach*p.dir,8,W.w-8);
    // The second stone prefers a different target even if it must fall behind the caster.
    const list=W.foes.filter(f=>f.hp>0&&!f.gone&&!f.fall&&!View.off(p,f,25)&&Math.abs(f.x-p.x)<150);
    const dist=f=>Math.abs(f.x-x)+Math.abs(f.y-p.y)*.4+(p.dir*(f.x-p.x)<-10?150:0);
    const foe=list.filter(f=>f!==except).sort((a,b)=>dist(a)-dist(b))[0]||except;
    return foe?{x:foe.x,y:foe.y,dz:foe.dz,foe}:{x,y:under(x,p.y),dz:p.dz}
  },
  call(p,e,k){
    const c=this.core(),m=this.mirror(),form=this.form(c,m),all=form==='apocalypse';
    const life=all?.82:.56,cast=p.act;
    const point=c?{x:c.x,y:c.y+11,dz:c.dz}:this.target(p,e.reach);
    if(c){
      c.bound=true;c.lock=c.t;c.life=c.t+life+.04;c.partner=m
    }
    if(m){
      m.channel=true;m.castAt=m.t;m.dir=sign(point.x-m.x);m.bound=true;m.life=m.t+life+.04
    }
    if(all)W.zones.unshift({back:true,full:true,t:0,life,draw:z=>WizardFx.dim(z.t/life)});
    const drop=(pos,kind,r,dmg,delay=0)=>{
      const {x,y,dz}=pos;
      W.zones.push({wizard:'meteor',back:true,kind,form,x,y,dz,ox:x,cast,t:-delay,life,
        draw(z){if(z.t>=0)WizardFx.meteor(x,y,z.t/life,kind,r)},
        step(z){
          if(z.t<life)return;
          const main=kind!=='small';
          if(main){
            if(c)c.life=0;
            if(m)m.life=0
          }
          const second=main&&c;
          Wizard.detonate(z,kind,r,dmg*k,second?12:130,main?e.brk:6);
          Sound.fx(main?'boom':'crack');shake(all?7:main?4:2);
          if(main)Game.stop=Math.max(Game.stop,all?.075:.04);
          if(second){
            W.zones.push({t:0,life:.15,x,y,dz,ox:x,cast,step(q){
              if(q.t<q.life)return;
              Wizard.detonate(q,all?'apocalypse':'core',r,(all?e.shock:e.collapse)*k,180,all?16:8);
              Sound.fx('big');shake(all?6:3)
            }})
          }
        }
      })
    };
    Sound.fx(all?'charge':'whoosh');
    drop(point,all?'apocalypse':c?'collapse':'single',all?72:c?Math.round(e.r*1.4):e.r,all?e.apocalypse:e.dmg);
    if(m&&!c)drop(this.target(m,e.reach,point.foe),'small',29,e.dmg*.5,.12)
  }
};
Object.assign(FXS,{
  summonCore:(p,e,k)=>Wizard.makeCore(p,e,k),
  callMeteor:(p,e,k)=>Wizard.call(p,e,k)
});
