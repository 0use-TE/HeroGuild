// Both encounters share the crown's takeover. Only the mine version breaks the floor.
const CourtShift={
  down:.56,wake:1.32,bind:2.14,rise:2.52,stand:3.58,ready:3.96,
  get slam(){return this.ready+.68},
  get breakAt(){return this.slam+.24},
  get land(){return this.breakAt+1.31},
  get end(){return this.land+.87},
  ease(a,b,t){
    const s=clamp((t-a)/(b-a),0,1);
    return s*s*(3-2*s);
  },
  get active(){const e=Game.boss;return !!(e?.id==='gking'&&e.fall&&Game.mode==='run')},
  get falling(){return this.active&&Game.boss.court&&Game.boss.fall.t>=this.breakAt&&!View.on},
  get skippable(){
    return this.active&&!Back.on&&(!UI.modal||(UI.modal==='talk'&&Game.boss.fall.told));
  },
  skip(){
    if(!this.skippable)return false;
    if(UI.modal==='talk')UI.close();
    Game.boss.fall.skip=true;Game.stop=0;Input.clear();
    return true;
  },
  camera(target){
    if(!this.active)return target;
    const e=Game.boss,t=e.fall.t;
    const weight=this.ease(0,.85,t)*(1-(e.court?this.ease(this.land+.08,this.end,t):this.ease(this.stand,this.ready,t)));
    return lerp(target,clamp((e.x+P.x)/2-VW/2,0,W.w-VW),weight);
  },
  begin(e){
    if(e.court)Mine.build();
    Input.clear();
    const z=e.fall;
    z.startX=e.x;z.landX=clamp(e.x,54,W.w-54);
    endAct(true);
    // Keep both combatants in the shot, including kills made from the far wall.
    z.heroX=P.x;
    const gap=Math.abs(P.x-z.landX);
    let side=sign(P.x-z.landX);
    if(z.landX+side*64<16||z.landX+side*64>W.w-16)side=-side;
    z.goal=clamp(z.landX+side*clamp(gap,64,186),16,W.w-16);
    e.dir=side;P.dir=sign(z.landX-P.x);
    Object.assign(P,{vx:0,dash:null,push:null,blink:null,veil:0,flash:0,stun:0});
    e.pose=['gking_hurt',1];e.flash=0;e.drop=1;e.vy=0;
    $('banner').className='';
    for(const back of [true,false])W.zones.push({
      t:0,life:this.end+.2,back,full:true,step:q=>{if(e.fall!==z)q.life=0},
      draw:()=>{if(e.fall===z)this.paint(e,z.t,back)}
    });
  },
  steady(dt){
    P.anim+=dt;P.inv=.2;P.drop=.15;
    moveBody(P,dt);
    if(P.on)P.landT=Math.max(0,(P.landT||0)-dt);
  },
  clearSurface(e){
    W.shots=[];parts=[];nums=[];P.dir=-e.dir;P.blade=null;
    W.foes=W.foes.filter(f=>f===e);
    W.zones=W.zones.filter(q=>q.heart||q.full);
  },
  finish(e){
    const z=e.fall;
    if(z.skip){
      this.clearSurface(e);
      e.x=z.landX;
      if(e.court)P.x=z.goal;
      for(const f of [P,e])Object.assign(f,{y:W.groundAt(f.x),vy:0,vx:0,on:'ground',drop:0});
      if(e.court){Court.open(e);View.k=1}
      cam.x=clamp(P.x+cam.look-VW/2,0,W.w-VW);cam.shake=cam.sx=cam.sy=0;
    }
    e.max=e.hp=Math.round(e.max*e.d.revive);
    e.fall=null;e.guard=0;e.pose=['gking2_idle',0];e.st=null;
    if(!e.court){
      e.st={n:'rest',t:.9,last:'crown'};
      if(Math.abs(P.x-e.x)<70)P.push={vx:sign(P.x-e.x)*230,t:.16};
      UI.banner(e.d.name,'不肯放手的王冠',true);
    }
    P.inv=.2;Input.clear();
  },
  step(e,dt){
    const z=e.fall,t=z.t+=dt;
    if(z.skip)return this.finish(e);
    e.vx=0;e.x=lerp(z.startX,z.landX,this.ease(0,.55,t));
    P.x=lerp(z.heroX,z.goal,this.ease(this.breakAt,this.land,t));
    if(t<.14)e.pose=['gking_hurt',1];
    else if(t<this.down)e.pose=['gking_death',Math.floor((t-.14)/.14)];
    else if(t<this.rise)e.pose=['gking_death',3];
    else if(t<this.stand)e.pose=['gking2_attack03',t<this.stand-.25?7:8];
    else if(t<this.ready)e.pose=['gking2_idle',0];
    else if(t<this.slam){
      const u=t-this.ready;
      e.pose=['gking2_attack03',u<.15?0:u<.28?1:u<.56?2:3];
    }
    if(t>=this.down&&!z.down){
      z.down=true;shake(3);Sound.fx('door');
      for(const s of [-1,1])puff(e.x+e.dir*16,e.y,6,s);
    }
    if(!e.court&&t>=1.1&&!z.told){
      z.told=true;
      if(Game.node?.turn&&!P.dead&&Game.tells('turn '+e.id))UI.tale(Game.node.turn,()=>{},'……');
    }
    if(t>=this.wake&&!z.awake){z.awake=true;Sound.fx('shine')}
    if(t>=this.bind&&!z.bound){z.bound=true;shake(3);Sound.fx('revive')}
    if(t>=this.stand&&!z.roar){z.roar=true;shake(5);Sound.fx('roar')}
    e.hp=Math.max(1,Math.round(e.max*e.d.revive*this.ease(this.bind,this.stand,t)));
    if(!e.court){if(t>=this.ready)this.finish(e);return}
    if(t<this.slam)return;
    if(!z.struck){
      z.struck=true;shake(9);Sound.fx('boom');Game.stop=.08;
      z.hit=clamp(e.x+e.dir*34,10,W.w-10);
      z.slabs=[];
      for(let x=0;x<W.w;){
        const width=Math.min(W.w-x,9+(x*31+7)%19);
        z.slabs.push({x,width,delay:Math.min(.19,Math.abs(x-z.hit)/1350)});
        x+=width;
      }
      spark(z.hit,e.y-4,30,['#ffe5a0','#fdad59','#ef98ff'],130,.45,280,1);
    }
    if(t<this.breakAt){
      e.pose=['gking2_attack03',Math.min(6,4+Math.floor((t-this.slam)*14))];
      return;
    }
    if(!z.broken){
      z.broken=true;Sound.fx('rumble');this.clearSurface(e);
    }
    if(t<this.land)return;
    if(!z.landed){
      z.landed=true;Court.open(e);P.landT=.18;
      shake(8);Sound.fx('boom');
      for(const f of [e,P]){
        for(const side of [-1,1])puff(f.x,f.y,f===P?5:12,side);
        View.tag(f.dz,f.x);
      }
    }
    const u=t-this.land;
    e.pose=u<.36?['gking2_attack03',u<.18?7:8]:['gking2_idle',(W.t*7|0)%6];
    if(t>=this.end)this.finish(e);
  },
  // Head and axe anchors follow the poses in the king's 200px sheets.
  // The broken tine reforms first. The curse travels from the gem to the eyes
  // and gauntlets, then pulls him up in two efforts with the axe still planted.
  drawKing(e,t){
    const E=this.ease,round=Math.round;
    const light=E(this.wake,this.bind,t),bound=E(this.bind,this.rise,t);
    const lift=E(this.rise,this.rise+.36,t)*.58+E(this.rise+.63,this.stand,t)*.42;
    const brace=E(this.rise+.33,this.rise+.54,t)*(1-E(this.rise+.54,this.stand,t));
    const kneel=t>=this.rise&&t<this.stand,prone=t<this.rise;
    const dx=round(16*(1-lift)),dy=round(12*(1-lift)+2*brace);
    const cx=prone?18:kneel?dx+2:0,cy=prone?-17:kneel?dy-29:-33;
    const pulse=Math.sin((t-this.wake)*12)*.5+.5;
    const force=light*(1-E(this.stand,this.ready,t));
    const dot=(x,y,w,h,c,a=1)=>{g.globalAlpha=a;g.fillStyle=c;g.fillRect(round(x),round(y),w,h)};
    g.save();g.translate(e.x,e.y);g.scale(e.dir,1);
    if(force>0){
      for(let i=0;i<5;i++){
        const r=round(8+3*i+pulse*3);
        dot(cx-r,cy-r,r*2,r*2,'#b24bfa',force*.064);
      }
      for(let i=0;i<15;i++){
        const f=(i*.618+t*.87)%1;
        dot(cx+Math.sin(i*13+t)*17*(1-f),cy+7-f*33,1,1+i%3,i%3?'#b470ff':'#ffecff',force*(1-f));
      }
    }
    g.globalAlpha=1;
    if(prone){
      sprite('gking_death',3,0,-2);
      if(light>0){
        sprite('gking2_death',3,0,-2,{alpha:bound});
        // Restore the missing point directly on his own crown.
        const h=Math.max(1,round(20*light));
        g.globalAlpha=light;
        g.drawImage(IMG.gking2_idle,88,88-h,26,h,cx-12,cy+7-h,26,h);
      }
    }else if(kneel){
      // The upper body rises before the axe handle comes off the floor.
      const frame=t<this.stand-.25?7:8;
      const sheet=IMG.gking2_attack03,base=frame*200+100;
      const axeX=round(18*(1-lift)),axeY=round(4*(1-lift));
      g.drawImage(sheet,base-32,70,52,44-dy,dx-32,dy-44,52,44-dy);
      for(let i=0;i<14;i++){
        const y=Math.min(-3,-7+dy*(1-i/14)+axeY*i/14);
        dot(dx+9+i,y-1,2,4,'#140b1a');dot(dx+9+i,y,2,2,'#67309c');
      }
      g.drawImage(sheet,base+20,94,22,20-axeY,axeX+20,axeY-20,22,20-axeY);
    }else sprite('gking2_idle',0,0,-2);
    if(force>0){
      const reach=E(this.wake+.34,this.bind+.16,t);
      const drawThread=(tx,ty,side,f)=>{
        const length=Math.ceil(Math.hypot(tx-cx,ty-cy)*1.6);
        for(let j=0;j<=length*f;j++){
          const q=j/length,bend=Math.sin(q*Math.PI);
          const x=lerp(cx,tx,q)+side*bend*(5+2*Math.sin(q*10+t*14));
          const y=lerp(cy,ty,q)-bend*6;
          dot(x-1,y-1,3,3,'#7122cb',.38*force);
          dot(x,y,1,1,j>length*f-4?'#ffffff':'#eab4ff',force);
        }
      };
      for(const s of [-1,1]){
        drawThread(cx+s*12,cy+12,s,reach);
        if(bound>0)drawThread(s<0?cx-18:34+dx,-5,s,bound);
      }
      // A faceted amethyst, a sharp flash on capture, then light in both eyes.
      const flash=1-clamp(Math.abs(t-this.bind)/.19,0,1);
      const r=round(3+light*2+flash*5);
      for(let i=-r;i<=r;i++){
        const w=r-Math.abs(i);
        dot(cx-w,cy+i,2*w+1,1,i<0?'#f4ccff':'#af51ff',force);
      }
      const ray=round((4+8*pulse+flash*16)*force);
      dot(cx-ray,cy,2*ray+1,1,'#ffc7ff',force);
      dot(cx,cy-ray,1,2*ray+1,'#ffffff',force);
      dot(cx-1,cy-1,3,3,'#ffffff',force);
      if(bound>0)for(const s of [-1,1]){
        const x=cx+5+s*4,y=cy+9;
        dot(x-2,y-1,5,3,'#ff154e',bound*force*.55);
        dot(x-1,y,3,1,'#fff6db',bound*force);
      }
    }
    g.restore();
  },
  stone(x,y,w,dark=false){
    const r=(dx,dy,b,h,c)=>{g.fillStyle=c;g.fillRect(Math.round(x)+dx,Math.round(y)+dy,b,h)};
    const h=Math.ceil(w*.65);
    r(0,0,w,h,'#181322');r(1,-1,w-2,h,dark?'#3d354c':'#76463b');
    r(1,-1,w-2,1,dark?'#77718c':'#cb8152');
    r(1,0,1,h-1,dark?'#5b516b':'#9e6347');
  },
  paint(e,t,back){
    const E=this.ease,G=King.G(),x=Math.round(e.x+View.dx(e.x,e.dz??25)),y=Math.round(G+View.dy(e.dz??25));
    const end=e.court?this.slam:this.ready;
    const power=E(this.rise,end-.25,t)*(1-E(end-.18,end,t));
    const since=t-this.slam,hit=e.fall.hit;
    g.save();
    if(back){
      g.globalAlpha=.48*E(.28,1.12,t)*(1-E(end-.18,end,t));
      g.fillStyle='#0e091e';g.fillRect(cam.x-1,cam.y-1,VW+2,VH+2);
      if(power>0){
        // Ragged tongues of energy hug the body. Pebbles rattle loose below.
        const beat=Math.floor(t*16);
        for(let i=-9;i<=9;i++){
          const h=power*(1-Math.abs(i)/13)*(48+Math.sin(i*7+beat)*14);
          const bx=x+i*4;
          for(let j=0;j<3;j++){
            g.globalAlpha=power*(.46+j*.18);g.fillStyle=['#8136bb','#c655fe','#ffd4fc'][j];
            const a=h*[1,.68,.41][j];
            g.beginPath();g.moveTo(bx-6,y);g.lineTo(bx+i*.64,y-a);g.lineTo(bx+6,y);g.fill();
          }
        }
        for(let i=0;i<19;i++){
          const p=(i*.63+t*1.7)%1;
          g.globalAlpha=power*(1-p);g.fillStyle=i%3?'#ffb6f7':'#ffeae0';
          g.fillRect(x+Math.round(Math.sin(i*13.5)*(20+18*p)),y-Math.round(70*p*power),1,2+i%5);
        }
      }
    }else{
      if(power>0)for(let i=0;i<14;i++){
        g.globalAlpha=power;
        this.stone(x+(i%2?1:-1)*(17+(i*7)%31),y-power*(4+17*Math.abs(Math.sin(t*8+i))),3+i%3);
      }
      if(since>=0&&t<this.breakAt){
        const f=E(0,.24,since);
        g.fillStyle='#ffdda3';g.globalAlpha=.42*(1-E(0,.1,since));g.fillRect(cam.x,cam.y,VW,VH);
        for(const s of [-1,1]){
          for(let j=0;j<Math.ceil(47*f);j++){
            const dy=(j*17%7)-3;
            g.globalAlpha=1;g.fillStyle='#291321';g.fillRect(hit+s*6*j-3,y+dy-1,8,8);
            g.fillStyle='#ffae59';g.fillRect(hit+s*6*j-3,y+dy,7,2);
          }
          for(let j=0;j<11;j++)this.stone(hit+s*(4+f*(14+j*7)),y-Math.sin(f*2.7)*((j*19)%26),3+j%5);
        }
      }
      if(t>=this.land){
        const f=E(this.land,this.land+.52,t);
        View.hoop(x,y,14+88*f,3+16*f,'#deb792',2,1-f);
      }
      this.bars(t);
    }
    g.restore();
  },
  bars(t){
    const end=Game.boss.court?this.end:this.ready;
    const h=Math.round(10*this.ease(0,.34,t)*(1-this.ease(end-.6,end,t)));
    g.globalAlpha=1;g.fillStyle='#090610';
    if(h)for(const top of [cam.y-1,cam.y+VH-h+1])g.fillRect(cam.x-1,top,VW+2,h);
  },
  fallFrame(){
    const e=Game.boss,z=e.fall,t=z.t,G=King.G();
    const q=clamp((t-this.breakAt)/(this.land-this.breakAt),0,1);
    const distance=Mine.depth*q*q,arc=Math.sin(q*Math.PI);
    const scroll=Math.round(Math.min(Mine.depth,distance+62*arc*arc+24*this.ease(.74,1,q)));
    const floor=G+Mine.depth-scroll;
    g.save();
    if(scroll<G){
      g.translate(0,-scroll);drawRoom();Feel.back();g.restore();g.translate(0,scroll);
    }
    g.translate(-cam.x,-cam.y);g.nudge(-cam.fx,-cam.fy);
    g.drawImage(Mine.wall,-32,G-scroll);
    g.drawImage(Mine.floor,-32,floor);
    // Individual slabs break away from the blow before dropping past the lens.
    for(const {x,width,delay} of z.slabs){
      const i=x%71;
      const f=Math.max(0,q-delay);
      const top=G-scroll+Math.round(f*f*(970+200*Math.sin(i*8))-f*(i*23%78));
      if(top>floor-18||top<cam.y-26)continue;
      const left=x+Math.round(f*(i*29%91-45));
      const slope=Math.sin(i*2.5)*Math.min(.86,f*1.8);
      for(let j=0;j<width;j+=2){
        const edge=Math.min(j,width-1-j),height=5+Math.min(10,edge+(i+j)%4);
        const sy=top+Math.round((j-width/2)*slope);
        g.drawImage(IMG.room_goblin,x+j,G-3,Math.min(2,width-j),height,left+j,sy-3,Math.min(2,width-j),height);
      }
      if(width>13)this.stone(left+width/2,top+8,5+i%6);
    }
    const base=G+distance-scroll;
    for(let i=0;i<48;i++){
      const x=(i*137)%W.w,y=base+Math.round(arc*((i*83)%151-76));
      if(x<cam.x-10||x>cam.x+VW+10)continue;
      this.stone(x+Math.sin(i)*q*26,y,3+i%6,q>.45);
    }
    // The two characters fall at slightly different times. The camera leads them.
    const py=base-18*arc,by=base+9*arc;
    sprite('gking2_attack03',q<.1?7:q<.22?8:q<.42?1:3,e.x,by-2,{flip:e.dir<0});
    sprite(P.spirit().id+'_jump',q<.24?2:q<.42?3:4,P.x,py-1,{flip:P.dir<0});
    for(let i=0;i<19;i++){
      g.globalAlpha=.46*arc;g.fillStyle=i%2?'#8ebbd8':'#f7c78d';
      g.fillRect(cam.x+((i*103)%VW),cam.y+180-((i*71+scroll*1.5)%210),1,6+i%17);
    }
    this.bars(t);g.restore();
  }
};
