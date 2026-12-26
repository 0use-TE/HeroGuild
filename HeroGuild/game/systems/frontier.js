// First chapter. Keep the special in e.act so stun, armour breaks and the melee limit
// apply to the entire move. Timers advance only while the enemy can act.
const Troop={
  start(e,only){
    if(!e.d.moves||Game.run?.stage!==0||!e.on||P.dead||e.specialCd>0||e.flee)return false;
    // Archers can disengage while their regular bow shot is cooling down.
    if(e.cd>0&&e.id!=='skar')return false;
    const gap=Math.abs(P.x-e.x),d=sign(P.x-e.x);
    if(!only&&(gap>=e.d.sight||Math.abs(P.y-e.y)>32)||e.broken>0||e.bare||e.d.shield&&e.dir!==d)return false;
    const opts=Object.entries(e.d.moves).filter(([key,m])=>m.enabled!==false&&(only?key===only:gap>=m.min&&gap<=m.max));
    if(!opts.length||e.id!=='skar'&&Feel.waits())return false;
    const [key,m]=opts[0];
    if(key==='retreat'&&(e.x-d*30<8||e.x-d*30>W.w-8))return false;
    e.act={special:key,A:e.d.attack,m,name:e.d.attack.anim,i:0,t:0,dir:d,gap};
    if(key==='pounce')e.act.name='orc_pounce';
    if(key==='smash')e.act.name='aorc_smash';
    if(key==='bash')e.act.name='sksh_bash';
    e.vx=0;e.dir=d;e.warn=m.wind;e.specialCd=m.cd;e.cd=m.wind+1.25;e.aim=null;
    return true;
  },
  // Keep the lunge frames of the normal attack out of the jump. Choose the
  // silhouette from actual velocity, so low platforms and hit-stop stay in sync.
  jumpPose(e){
    const a=e.act;
    if(!a.go)return Math.min(4,Math.floor(a.t/a.m.wind*5));
    if(e.on){
      if(!a.until)return 0;
      const landed=a.t-a.landedAt;
      if(landed<.025)return 2;
      return landed<.09?4:Math.max(0,3-Math.floor((landed-.09)/.05));
    }
    return 5+clamp(Math.round((e.vy+204)/41),0,10);
  },
  // The planted mace in aorc_smash is 16 pixels ahead of the feet.
  smashX(e){return e.x+e.dir*16},
  pounceRecovery(a){
    // A high platform can interrupt the descent just as the swing starts.
    if(a.t-a.swingAt<.065)return 6;
    if(a.t-a.landedAt<.09)return 7;
    return a.until-a.t>.09?8:0;
  },
  hit(e,a,b,dmg=e.d.dmg){
    if(a.hit)return;
    const box=boxOf(e,b);Studio.mark(box,'#ff6060');
    if(overlap(box,P.box())){a.hit=true;return hurtHero(dmg,e.dir,e)}
  },
  recover(e,a,time,frame){
    a.until=a.t+time;a.i=frame;e.vx=0;e.cd=Math.max(e.cd,time+.28);e.warn=0;
  },
  step(e,dt){
    const a=e.act,{m,special:k,A}=a;
    a.t+=dt;e.vx=0;
    if(a.until){
      if(k==='pounce')a.i=this.pounceRecovery(a);
      if(k==='bash'){
        const left=a.until-a.t;
        a.i=left>.72?12:left>.62?13:left>.5?14:left>.23?15:left>.11?16:17;
      }
      if(k==='smash'&&a.until-a.t<.2)a.i=a.until-a.t<.09?0:7;
      if(a.t>=a.until){if(k==='jump')e.anim=5/7;e.act=null}
      return;
    }
    const u=a.t-m.wind;
    if(u<0){
      const r=a.t/m.wind;
      a.i=Math.min(A.hit-1,Math.floor(r*A.hit));
      if(k==='pounce')a.i=r<.45?0:1;
      if(k==='smash'){
        // Hold overhead, then sweep down in the last 80 ms before contact.
        a.i=r<.14?0:r<.32?1:r<.5?2:3;
        if(u>-.08)a.i=u<-.04?2:1;
      }
      if(k==='retreat')a.i=1;
      if(k==='bash'){a.i=1+Math.floor(r*7);e.vx=e.dir*38}
      return;
    }
    if(!a.go){
      a.go=true;
      if(k==='jump'||k==='pounce'||k==='retreat'){
        const back=k==='retreat',speed=back?190:k==='jump'?218:180;
        e.vy=-speed;e.on=null;a.v=back?-e.dir*146:e.dir*clamp((a.gap-(k==='jump'?0:12))*400/speed,60,222);
        Sound.fx('leap');puff(e.x,e.y,4,-e.dir);
      }else if(k==='smash'){
        const x=this.smashX(e);
        shake(4);Sound.fx('door');
        this.hit(e,a,A.box);
        for(const s of [-1,1]){
          puff(x,e.y,4,s);
          shoot({x,y:e.y,vx:s*138,kind:'wave',team:'foe',d:e.d,life:.53,dmg:m.wave});
        }
      }else Sound.fx(k==='charge'?'dash':'swing');
    }
    if(k==='smash'){
      a.i=u<.07?4:u<.15?5:6;
      if(u>.3)this.recover(e,a,.52,6);
    }else if(k==='pounce'){
      e.vx=a.v;
      // Lift the axe on ascent. Commit on the way down, or on an early platform landing.
      if(a.swingAt==null){
        if(!e.on&&e.vy<90){
          a.i=e.vy<-115?2:e.vy<-55?3:e.vy<35?4:5;
          return;
        }
        a.swingAt=a.t;Sound.fx('swing');
      }
      const swing=a.t-a.swingAt;
      a.i=swing<.12?6:8;
      if(a.i===6)this.hit(e,a,A.box);
      if(e.on&&e.act===a){
        a.landedAt=a.t;puff(e.x,e.y,4);Sound.fx('land');
        this.recover(e,a,a.hit?.32:.6,this.pounceRecovery(a));
      }
    }else if(k==='jump'){
      e.vx=a.v;
      if(e.vy>=-30)this.hit(e,a,[-10,-12,12,2]);
      if(e.on&&e.act===a){
        a.landedAt=a.t;Goo.landSlime(e.x,e.y);Sound.fx('splat');
        this.recover(e,a,.38,5);
      }
    }else if(k==='retreat'){
      e.vx=a.v;a.i=u<.1?2:u<.18?3:u<.29?4:u<.34?5:u<.41?6:7;
      if(a.i<4||!a.target)a.target={x:P.x,y:P.y};
      e.aim=Math.atan2(a.target.y-e.y,Math.max(1,(a.target.x-e.x)*e.dir-8));
      if(a.i===6&&!a.shot){a.shot=true;aimBowShot(e)}
      if(e.on){puff(e.x,e.y,3);this.recover(e,a,.48,8)}
    }else if(k==='charge'){
      a.i=3;
      if(e.wall&&u>dt){
        e.act=null;e.stun=1.5;e.cd=1.8;shake(4);Sound.fx('parry');puff(e.x,e.y,8);
        spark(e.x+e.dir*7,e.y-14,14,['#fff0ae','#ffbd40'],90,.36);return;
      }
      if(u>=m.distance/m.speed){this.recover(e,a,.5,7);return}
      e.vx=e.dir*m.speed;if((u*60|0)%4===0)puff(e.x-e.dir*8,e.y,2,-e.dir);
      this.hit(e,a,[-7,-21,14,1]);
    }else{
      const bash=k==='bash';
      if(u>=(bash?.16:.23)){
        this.recover(e,a,bash?.8:.5,bash?12:5);return;
      }
      a.i=bash?8+Math.floor(u/.04):3;e.vx=e.dir*(bash?160:290);
      if((u*60|0)%4===0)puff(e.x,e.y,2,-e.dir);
      if(this.hit(e,a,bash?[-3,-18,18,2]:[-3,-18,26,1])&&bash){
        P.push={vx:e.dir*220,t:.19,showHit:true};
        const x=e.x+e.dir*18,y=e.y-10;
        spark(x,y,7,['#ffe6a0','#ffffff','#bccbd3'],98,.2,180);
        W.zones.push({t:0,life:.1,draw(z){
          const r=Math.ceil(5*(1-z.t/z.life)),X=Math.round(x),Y=Math.round(y);
          g.fillStyle='#fff3b4';g.fillRect(X-r,Y,2*r+1,1);g.fillRect(X,Y-r,1,2*r+1);
          g.fillStyle='#ffffff';g.fillRect(X-1,Y-1,3,3);
        }});
      }
    }
  },
  // Ground cues are short and stay on the floor the enemy is standing on.
  cue(e){
    const a=e.act;
    if(!a?.special||a.t>=a.m.wind)return;
    const k=a.special,r=a.t/a.m.wind;
    if(k==='jump'||k==='pounce'||k==='retreat'||k==='bash')return;
    const both=k==='smash',length=both?77:k==='charge'?a.m.distance:k==='thrust'?88:0;
    if(!length)return;
    const origin=both?this.smashX(e):e.x;
    for(const s of both?[-1,1]:[a.dir]){
      for(let i=10;i<=length;i+=6){
        const x=Math.round(origin+i*s);if(x<0||x>=W.w)break;
        g.fillStyle=i<length*r?'#ff6945':'#702530';
        g.fillRect(x-2,Math.round(e.y)-2,4,2);
      }
    }
  }
};

// State objects own their warnings. A stagger, death or change of phase drops the
// object, cancelling any attack which hasn't been released yet.
// Both Attack02 sheets use frames 1–4 for one turn and 9–10 for recovery.
const KingSpin={
  turns:3,speed:95,
  duration(fps){return this.turns*4/fps},
  frame(t,fps){
    const i=Math.floor(t*fps);
    return i<0?0:i<this.turns*4?1+i%4:i===this.turns*4?9:10;
  }
};
const Royal={
  spin:{wind:.7,fps:9,recovery:.9,get duration(){return KingSpin.duration(this.fps)}},
  step(e,dt){
    const S=e.st||(e.st={n:'rest',t:1,last:''}),R=!!e.raged,K=R?'gking2_':'gking_',
          rage=R&&e.hp<=e.max*.3,hot=e.hp<e.max*(R?.5:.45),speed=rage?1.15:1,
          gap=Math.abs(P.x-e.x),dir=sign(P.x-e.x);
    const pose=(name,i)=>e.pose=[K+name,i],walk=v=>{
      e.dir=dir;e.vx=gap>38?dir*v*speed:0;pose(e.vx?'walk':'idle',(W.t*10|0)%(e.vx?8:6));
    };
    const begin=(n,extra={})=>{e.vx=0;e.st={n,t:0,last:n,...extra}},
          rest=t=>begin('rest',{t:t*(rage?.8:1),last:S.last||S.n});
    e.drop=.1;
    if(R&&Math.random()<(rage?.72:.3))parts.push({x:e.x+rnd(-14,14),y:e.y-rnd(4,40),vx:rnd(-8,8),vy:rnd(-60,-24),t:.75,life:.75,c:pick(rage?['#ff527c','#fff2d6','#c04aff']:['#b45cf0','#6c2ca8','#f0c0ff']),grav:0,size:pick([1,2])});
    if(rage&&!e.fury){e.fury=true;Sound.fx('roar');shake(4);spark(e.x,e.y-22,32,['#ff4274','#efbaff'],115,.5)}
    if(S.n==='rest'){
      S.t-=dt;walk(S.t<.8?e.d.speed:0);
      const canCall=!R&&e.d.moves?.call?.enabled!==false;
      const force=Studio.choose(R?['sweep','spin','leap','arcs','crown','lock','dash']:['sweep','spin','leap','bombs','axe',...(canCall?['call']:[])]);
      if(canCall&&!force&&e.phase<2&&e.hp<=e.max*(e.phase?.35:.7)){e.phase++;begin('call');return}
      if(S.t>0)return;
      const melee=gap<68?['sweep','sweep','spin']:['spin',R?'dash':'axe'],
            extra=R?['crown','arcs','lock','dash']:['bombs','axe'],
            ranged=['crown','bombs','arcs','leap','axe'],
            list=[...melee,'leap',...extra].filter(k=>k!==S.last&&!(ranged.includes(S.last)&&ranged.includes(k))),
            high=P.on&&P.on.y<e.y-30;
      const move=force||(high?(S.last!=='leap'?'leap':R?'arcs':'bombs'):pick(list));
      if(move==='call'&&force){
        if(W.foes.some(f=>f!==e&&f.hp>0))return;
        e.phase=e.phase===1?2:1;
      }
      begin(move);e.warn=.4;return;
    }
    const u=S.t+=dt;
    if(S.n==='call'){
      if(e.d.moves?.call?.enabled===false)return rest(.6);
      pose('attack01',2);
      if(u<=dt){Sound.fx('roar');e.warn=.5}
      if(u>=.6&&!S.sent){
        S.sent=true;shake(3);
        const wave=e.phase===1?[['goblin',24],['goblin',W.w-24],['slinger',P.x<W.w/2?W.w-68:68]]
          :[['heavy',P.x<W.w/2?W.w-36:36],['slinger',P.x<W.w/2?52:W.w-52]];
        for(const [id,x] of wave)spawn(id,x,W.groundAt(x),{cd:1});
      }
      if(u>=1.1)rest(1.2);return;
    }
    if(S.n==='sweep'){
      // The first cut commits. He checks behind him before winding up again.
      if(u<.18)e.dir=dir;
      pose('attack01',u<.13?0:u<.3?1:u<.52?2:u<.61?3:u<.71?4:u<.8?5:6);
      if(u>=.52&&!S.cut){S.cut=true;e.kick={vx:e.dir*150,t:.12};Sound.fx('swing');strike(e,[-14,-40,62,4])}
      if(u>=.85){
        if(S.second||S.catch)return rest(S.last==='lock'?2.25:1.15);
        e.dir=dir;e.warn=.32;begin('sweep',{second:true,t:.12,last:S.last});
      }
      return;
    }
    if(S.n==='spin'){
      const spin=this.spin;
      if(u<spin.wind){
        pose('attack02',0);
        return;
      }
      const t=u-spin.wind;
      pose('attack02',KingSpin.frame(t,spin.fps));
      if(t<spin.duration){
        e.vx=clamp((P.x-e.x)*2.2*speed,-KingSpin.speed,KingSpin.speed)*Math.min(1,t*2.5);
        if(t>=(S.tick||0)){S.tick=t+.18;strike(e,[-46,-28,46,4],e.d.skillDmg.spin);Sound.fx('swing')}
      }else{e.vx=0;if(t>spin.duration+spin.recovery)rest(.6)}
      return;
    }
    if(S.n==='leap'){
      const i=S.index||0,final=R&&i===2,v=final?416:R?i?286:255:330,wind=final?.54:i?.3:.43;
      if(!S.air){
        e.dir=dir;pose('attack03',u<wind*.35?0:1);
        if(u>=wind){
          const goal=clamp(P.x+(i===1?clamp(P.vx*.34,-54,54):0),12,W.w-12);
          e.dir=sign(goal-e.x);S.air=true;e.on=null;e.vy=-v;e.vx=clamp((goal-e.dir*24-e.x)*400/v,-270*speed,270*speed);
          S.mark=clamp(e.x+e.vx*(v/400)+e.dir*28,8,W.w-8);Sound.fx('leap');
        }
      }else if(!S.land){
        pose('attack03',e.vy<0?2:3);
        if(e.on){
          e.vx=0;S.land=u;pose('attack03',4);
          strike(e,[-20,-52,66,6],e.d.skillDmg.leap);
          const x=clamp(e.x+e.dir*32,8,W.w-8);
          if(!R||final)Goo.quake(e,x,R,false);
          else{shake(4);Sound.fx('door');puff(x,e.y,10);spark(x,e.y-4,12,['#da79ff','#ffffff'],80,.36)}
        }
      }else{
        const t=u-S.land;pose('attack03',Math.min(8,4+(t/.1|0)));
        if(R&&!final&&t>.28){begin('leap',{index:i+1});e.warn=.26}
        else if((!R||final)&&t>(R?1.5:.62))rest(R?0:1.4);
      }
      return;
    }
    if(S.n==='axe'){
      if(u<.62){e.dir=dir;pose('attack01',u<.18?1:2);return}
      if(!S.axe){
        const x=e.x+e.dir*22;
        S.axe={x,y:e.y-24,start:x,end:clamp(P.x+e.dir*65,16,W.w-16),d:e.dir};
        Sound.fx('swing');
      }
      const a=S.axe,t=u-.62,back=t>.8,q=clamp(back?(t-.8)/.78:t/.8,0,1);
      walk(84);a.back=back;
      a.x=back?lerp(a.end,e.x+e.dir*15,q*q):lerp(a.start,a.end,1-(1-q)**2);
      a.y=e.y-(back?16+8*q+15*Math.sin(Math.PI*q):24-8*q-6*Math.sin(Math.PI*q));
      if(back&&!a.turn){a.turn=true;Sound.fx('swing');spark(a.x,a.y,10,['#ffc850','#fff8df'],70,.3)}
      const key=back?'caught':'out',B=[a.x-11,a.y-11,a.x+11,a.y+11];
      Studio.mark(B,'#ff6060');
      if(!a[key]&&overlap(B,P.box())){a[key]=true;hurtHero(e.d.dmg,back?-a.d:a.d,e)}
      if(back&&q>=1){e.dir=dir;begin('sweep',{catch:true,last:'axe'});e.warn=.4;Sound.fx('parry')}
      return;
    }
    if(S.n==='dash'){
      const wind=S.back?.44:.64;
      if(!S.length){
        e.dir=S.back?sign(S.home-e.x):dir;S.start=e.x;S.length=S.back?Math.max(24,Math.abs(S.home-e.x)):clamp(gap+56,85,240);S.speed=380*speed;
        Sound.fx('windup');
      }
      if(u<wind){pose('attack02',0);return}
      if(!S.rush){Sound.fx('dash');S.rush=true;S.snap=[]}
      if(u-wind<S.length/S.speed&&!e.wall){
        e.vx=e.dir*S.speed;pose('attack02',1+((u-wind)*16|0)%4);
        if(S.snap.unshift([e.x,e.y,...e.pose])>6)S.snap.pop();
        if(!S.hit){const b=boxOf(e,[-14,-28,28,1]);Studio.mark(b,'#ff6060');if(overlap(b,P.box())){S.hit=true;hurtHero(e.d.dmg,e.dir,e)}}
      }else{
        e.vx=0;
        if(!S.back){begin('dash',{back:true,home:S.start});e.warn=.36}
        else rest(1.2);
      }
      return;
    }
    if(S.n==='lock'){
      pose('attack01',2);
      if(!S.ring){S.ring=true;this.walls(e);Sound.fx('drawSteel')}
      if(u>.65){
        walk(106);
        if(gap<=54||u>2.2){e.warn=.4;begin('sweep',{last:'lock'})}
      }
      return;
    }
    if(S.n==='crown'){
      pose('attack01',2);
      if(!S.sent){S.sent=true;Sound.fx('charge');shake(2);Crown.pillars(hot?2:1,e.d.dmg)}
      if(u>(hot?1.9:1.2))rest(1.3);
      return;
    }
    if(S.n==='bombs'){
      const n=hot?4:3;e.dir=dir;pose('attack01',u<.15?0:u<.3?1:2);
      if(S.at===undefined){S.at=0;Sound.fx('roar');shake(3)}
      if(S.at<n&&u>=.5+S.at*.7){S.at++;Goo.stone(clamp(P.x,16,W.w-16),P.on&&P.on.y,e.d.dmg)}
      if(u>.6+n*.7)rest(1.7);return;
    }
    if(S.n==='arcs'){
      if(!S.hi){S.at=-1;S.hi=pick(hot?[[0,1,0],[0,0,1],[1,0,1]]:[[0,1],[1,0],[0,0]])}
      const i=u/.76|0,q=u%.76;
      if(i>=S.hi.length){pose('attack01',5);if(u>S.hi.length*.76+.15)rest(1.6);return}
      if(q<.36||S.mark!==i){e.dir=dir;S.mark=i;S.y=S.hi[i]?P.y<e.y-30?P.y-9:e.y-36:e.y-10}
      pose('attack01',q<.5?2:q<.58?3:4);
      if(q>=.5&&S.at<i){
        S.at=i;Sound.fx('swing');Sound.fx('slash');shake(3);e.kick={vx:e.dir*60,t:.06};
        strike(e,[-10,-44,46,4]);
        const x=e.x+e.dir*30;shoot({x,y:S.y,vx:e.dir*225*speed,kind:'arc',team:'foe',dmg:e.d.skillDmg.arc,life:2});
        spark(x,S.y,8,['#f0c0ff','#b45cf0'],130,.3);
      }
    }
  },
  walls(e){
    // Squeeze from both edges, leaving a fair lane even for a player in a corner.
    const center=clamp(P.x,110,W.w-110),y=W.groundAt(center);
    for(const d of [-1,1]){
      W.zones.push({t:0,life:4.65,back:true,x:center+d*105,step(z){
        if(e.hp<=0||e.broken>0||e.fall){z.life=0;return}
        const f=clamp((z.t-.65)/3.3,0,1);
        z.x=clamp(center+d*(110-36*f),12,W.w-12);
        if(z.t<.65)return;
        const b=[d<0?0:z.x-5,y-145,d<0?z.x+5:W.w,y+2];
        Studio.mark(b,'#bc58ff');
        if(overlap(b,P.box())&&hurtHero(e.d.skillDmg.wall,-d,e))P.push={vx:-d*190,t:.15};
      },draw(z){
        const x=Math.round(z.x);
        if(z.t<.65){Goo.cell('fx_rune',52,(z.t*18|0)%8,x,y,26,6);return}
        const w=d<0?x:W.w-x;
        g.globalAlpha=.24;g.fillStyle='#5b146f';g.fillRect(d<0?0:x,0,w,y);g.globalAlpha=1;
        Goo.cell('fx_beam',60,2+(z.t*16|0)%4,x,y,30,126);
        for(let i=0;i<8;i++){const h=(z.t*46+i*17)%142|0;g.fillStyle=i%2?'#f296ff':'#8c44ce';g.fillRect(x+d*(9+(i%3)*5),y-h,2,4)}
      }});
    }
  },
  line(from,to,y,f,dark){
    const x=Math.round(Math.min(from,to)),w=Math.round(Math.abs(to-from));
    g.fillStyle=dark?'#562880':'#802036';g.fillRect(x,Math.round(y)-1,w,3);
    g.fillStyle=f>.76?'#fff0ce':dark?'#dc8aff':'#ff8048';
    const len=Math.round(w*f);g.fillRect(from<to?x:x+w-len,Math.round(y),len,1);
  },
  draw(e){
    const S=e.st;if(!S||e.broken>0||e.fall||e.hp<=0)return;
    if(S.n==='spin'&&S.t<this.spin.wind)this.line(e.x-46,e.x+46,e.y-1,S.t/this.spin.wind,e.raged);
    if(S.n==='arcs'&&S.y&&S.t%.76<.5&&S.mark<S.hi.length)this.line(e.x+e.dir*24,e.x+e.dir*104,S.y,S.t%.76/.5,true);
    if(S.n==='leap'&&S.mark&&!S.land){
      const y=W.groundAt(S.mark);Goo.cell('fx_rune',52,(W.t*20|0)%8,S.mark,y,26,6);
    }
    if(S.n==='dash'&&S.length){
      if(!S.rush){
        const f=S.t/(S.back?.44:.64),end=clamp(e.x+e.dir*S.length,10,W.w-10);
        this.line(e.x,end,e.y-8,f,true);
        for(let i=0;i<3;i++)this.line(end-e.dir*(6-i*2),end,e.y-11+i,f,true);
      }else for(let i=5;i>=1;i-=2)if(S.snap[i]){
        const [x,y,k,j]=S.snap[i];sprite(k,j,x,y-lift(k),{flip:e.dir<0,flash:true,color:'#bb64f8',alpha:.45-.06*i});
      }
    }
    if(S.n==='axe'){
      if(!S.axe){this.line(e.x+e.dir*16,clamp(P.x+e.dir*65,16,W.w-16),e.y-14,S.t/.62,false);return}
      const a=S.axe;
      Goo.cell('fx_royalaxe',42,(S.t*30|0)%12,a.x,a.y,21,21,a.d<0);
    }
  }
};
