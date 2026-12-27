// Gold marks the perfect guard window. The shield cools to blue while held.
const TemplarFx={
  sun:'#fffbd5',gold:'#ffcd54',amber:'#f38934',ice:'#9ceaff',
  rect(x,y,w,h,c,a=1){
    g.fillStyle=c;g.globalAlpha=a;g.fillRect(Math.round(x),Math.round(y),w,h)
  },
  glint(x,y,n,a=1,c=this.gold){
    this.rect(x-n,y,n*2+1,1,c,a);
    this.rect(x,y-n-1,1,n*2+3,c,a);
    if(n>2)this.rect(x-1,y-1,3,3,this.sun,a);
    this.rect(x,y,1,1,'#fff',a)
  },
  // Three cut stones set in the top edge of the portrait, above the dash gauge.
  hud(s){
    const n=s.id==='templar'?s.light||0:-1;
    if(n===(this.lit??-1))return;
    this.lit=n;
    if(!this.meter){
      const c=this.meter=document.createElement('canvas');
      c.width=42;c.height=11;
      c.style.cssText='position:absolute;left:0;top:calc(var(--p)*-5);width:calc(var(--p)*42);height:calc(var(--p)*11)';
      $('who').append(c)
    }
    const c=this.meter;
    c.hidden=n<0;if(c.hidden)return;
    c.title='圣光 '+n+' / 3';c.setAttribute('aria-label',c.title);
    const a=c.getContext('2d'),ink='#160f21',fill=(x,y,w,h,t)=>{a.fillStyle=t;a.fillRect(x,y,w,h)};
    a.clearRect(0,0,42,11);
    fill(1,3,40,5,ink);fill(2,4,38,2,'#ad7138');fill(3,4,36,1,n===3?this.sun:this.gold);
    for(let i=0;i<3;i++){
      const x=9+12*i,on=i<n;
      for(let j=-5;j<=5;j++){
        const w=5-Math.abs(j);
        fill(x-w,j+5,2*w+1,1,ink);
        if(w>0)fill(x-w+1,j+5,2*w-1,1,on?this.amber:'#857385');
        if(w>1)fill(x-w+2,j+5,2*w-3,1,on?(j<2?this.gold:'#ff9f25'):'#30283c')
      }
      if(on){fill(x-2,5,5,1,this.sun);fill(x,3,1,5,'#fff');fill(x-1,4,1,1,'#fff')}
    }
  },
  body(p){
    const a=p.act,t=W.t;
    g.save();g.translate(Math.round(p.x),Math.round(p.y));g.scale(p.dir,1);
    if(a?.rush?.light)g.nudge(p.x-Math.round(p.x),p.y-Math.round(p.y));
    if(p.wardT>0){
      const f=Math.min(1,p.wardT*3),b=Math.round(Math.sin(t*6));
      for(const d of [-1,1]){
        this.rect(14*d,-14+b,1,10,this.gold,.75*f);
        this.rect(13*d,-17+b,1,3,this.sun,f);
        this.rect(13*d,-4+b,1,2,this.gold,f);
        this.glint(14*d,-10+b+Math.round(Math.sin(t*4+d)*4),1,f)
      }
    }
    if(a?.guard!==undefined||a?.rush)this.shield(a);
    if(a?.kind==='swap'&&a.i<2){
      for(const d of [-1,1])for(let i=0;i<3;i++){
        const x=d*(7+4*i),y=-36+6*i;
        this.rect(x-1,y,3,19,this.gold,.25);
        this.rect(x,y+2,1,16,this.sun,.8);
        this.glint(x,y+18,1)
      }
    }
    if(a?.def.icon==='judgment'&&a.i<4){
      const n=p.spirit().light||0,x=a.i===2?7:6,y=a.i===2?-23:-24;
      const tint=n?this.gold:this.ice;
      this.glint(x,y,2+a.i+n,.95,tint);
      for(let i=0;i<7+2*n;i++){
        const angle=i*2.4+t*3,r=5+((i*.374-t*2)%1+1)%1*20;
        this.rect(x+Math.cos(angle)*r,y+Math.sin(angle)*r*.85,1,2,i%3?tint:this.sun,.9)
      }
    }
    g.restore()
  },
  shield(a){
    const rush=a.rush;
    if(rush?.light)return HolyRush.front(rush.light,W.t-rush.start);
    const bright=!rush&&a.guard<=a.aegis.window+1e-8,x=rush?13:10;
    const edge=bright?this.sun:this.ice,rim=bright?this.gold:'#4a8ad2';
    // The forward edge is solid so that the protected side reads even in a crowd.
    for(let j=-10;j<=10;j++){
      const i=Math.abs(j),w=i<6?4:i<8?3:i<10?2:1;
      this.rect(x-w,j-10,2*w,1,rim,bright?.52:.26);
      this.rect(x+w,j-10,2,1,rim,.58);
      this.rect(x+w,j-10,1,1,edge);
      this.rect(x-w,j-10,1,1,edge,.65)
    }
    this.rect(x,-17,1,14,edge);this.rect(x-2,-12,5,1,edge);
    this.glint(x,-12,bright?3:1,1,edge);
    if(!rush){
      if(bright)this.glint(x+3,-19,2);
      // The outer edge drains toward the foot of the shield.
      const left=clamp(1-a.guard/a.aegis.maxHold,0,1),h=Math.ceil(14*left);
      this.rect(x+6,-18,3,16,'#160f21',.8);
      this.rect(x+7,-3-h,1,h,left<.2?this.amber:edge);
      return
    }
    const f=Math.floor(W.t*42);
    for(let i=0;i<4;i++){
      const len=6+(i*7+3*f)%12;
      this.rect(-7-len,-16+i*3,len,1,i%2?rim:edge,.54);
      this.rect(-12-len,-16+i*3,2,1,edge,.8)
    }
    this.rect(x+7,-15,1,11,edge,.7);
  },
  hit(perfect){
    const x=P.x+P.dir*13,y=P.y-10;
    spark(x,y,perfect?19:7,[this.sun,perfect?this.gold:this.ice,'#fff'],perfect?115:67,.29,92);
    this.flare(x,y,P.dz,perfect?26:10,perfect?this.gold:this.ice);
  },
  flare(x,y,dz,r,c){
    Arsenal.zone(.31,null,z=>{
      const u=z.t/z.life,f=1-u,n=Math.ceil(r*f*.63);
      g.save();
      this.glint(x,y,n,f,c);
      this.rect(x-n*1.5,y,n*3,1,this.sun,f*f);
      for(let j=0;j<12;j++){
        const a=(j+.5)*Math.PI/6,d=r*(1-f*f)*(j%3?.76:1);
        this.rect(x+Math.cos(a)*d,y+Math.sin(a)*d,2,2,j%2?c:this.sun,f)
      }
      g.restore()
    },x,dz)
  },
  crash(x,y,dz,n){
    if(n)HolyRush.impact(x,y,dz,n,P.dir);
    else this.flare(x,y-9,dz,15,this.ice);
    spark(x,y-9,8+5*n,n?[this.gold,this.sun,this.amber]:[this.ice,'#fff'],100+20*n,.3,180)
  },
  charge(){
    const cast=P.act;
    if(cast.rush.light)return HolyRush.launch(cast);
    let last=P.x;
    // Leave each silhouette at the lane and height it crossed, even after braking.
    Arsenal.zone(.65,z=>{
      if(P.act!==cast||!cast.rush){z.life=0;return}
      if(Math.abs(P.x-last)<9)return;
      const x=last=P.x,y=P.y,flip=P.dir<0,k=cast.def.anim,f=cast.def.frames[cast.i];
      Arsenal.zone(.09,null,q=>{
        sprite(k,f,x,y-lift(k),{flip,flash:1,color:this.ice,alpha:.28*(1-q.t/q.life)})
      }).back=true
    })
  },
  // Keep only the ground seal beneath the combatants.
  seal(x,y,r,dz,life,tint=this.gold){
    Arsenal.zone(life,null,z=>{
      const u=z.t/life,f=1-u,rx=Math.round(r*(1-(1-Math.min(1,u*2))**4)),rz=Math.round(rx*(.13+.18*View.k));
      g.save();
      View.disc(x,y,rx,rz,tint,.38*f*f);
      View.hoop(x,y,rx,rz,tint===this.ice?'#4874b4':this.amber,3,.86*f);
      View.hoop(x,y,Math.max(0,rx-1),rz,tint,2,.98*f);
      View.hoop(x,y,rx*.86,rz*.86,this.sun,1,.7*f);
      for(let i=0;i<12;i++){
        const a=i*Math.PI/6+u*.35;
        this.glint(x+Math.cos(a)*rx*.93,y+Math.sin(a)*rz*.93,i%3?1:2,f,tint)
      }
      g.restore()
    },x,dz).back=true
  },
  swap(r){
    const x=P.x,y=P.y;
    this.seal(x,y,r,P.dz,.5);
    Arsenal.zone(.42,null,z=>{
      const u=z.t/z.life,f=1-u;
      g.save();
      for(const d of [-1,1])for(let j=0;j<4;j++){
        const X=x+d*(10+j*6+u*r*.35),h=Math.round((20+5*j)*f);
        this.rect(X-2,y-h,5,h,this.gold,.56*f);
        this.rect(X,y-h,1,h,this.sun,.98*f);
        this.glint(X,y-h,j%2?1:2,f)
      }
      g.restore()
    },x).back=true
  },
  judge(x,y,r,light,dz){
    const life=.64+.05*light,tint=light?this.gold:this.ice;
    this.seal(x,y,r,dz,life,tint);
    // Normal foreground zones draw after every enemy in both camera modes.
    Arsenal.zone(life,null,z=>{
      const u=z.t/life,f=1-u,w=Math.ceil((12+light*4)*f*f);
      g.save();
      this.rect(x-r,y-18,r*2,18,tint,.14*f**4);
      // Shafts narrow from the edges in. The sword points at the exact impact.
      for(const d of [-1,1])for(let i=1;i<=3+light;i++){
        const X=x+d*Math.round(r*i/(4+light)),h=Math.round((24+i%3*21)*f);
        this.rect(X-w*.25,y-190,Math.ceil(w*.5),190,tint,.26*f*f);
        this.rect(X,y-h,1,h,this.sun,.8*f);
        this.glint(X,y-h,2,f,tint)
      }
      this.rect(x-w*2,y-190,w*4+1,190,light?this.amber:'#4874b4',.16*f*f);
      this.rect(x-w,y-190,w*2+1,190,tint,.32*f);
      this.rect(x-2,y-190,5,190,this.sun,.67*f);
      g.translate(Math.round(x),Math.round(y)-Math.round(11*Math.max(0,1-u*9)));
      this.verdict(40+light*7,Math.min(1,f*1.95),light);
      g.restore();
      g.save();
      for(let i=0;i<16+4*light;i++){
        const X=x+r*Math.sin(i*8.36)*(.7+u*.3),Y=y-(10+i%7*11)*Math.sqrt(u);
        if(i%4)this.rect(X,Y,1,2,i%2?tint:this.sun,1-u);
        else this.glint(X,Y,2,1-u,tint)
      }
      g.restore()
    },x,dz)
  },
  verdict(h,a,n){
    const blue='#4874b4',metal=n?'#df6628':blue,rim=n?this.gold:this.ice;
    if(n===3){
      View.hoop(0,-h,22,22,this.amber,3,.8*a);
      View.hoop(0,-h,22,22,this.sun,1,a);
      for(let i=0;i<12;i++){
        const angle=i*Math.PI/6;
        this.glint(25*Math.cos(angle),-h+25*Math.sin(angle),i%3?1:3,a)
      }
    }
    this.rect(-4,-h,9,h-12,metal,a);
    this.rect(-3,-h,7,h-12,rim,a);
    this.rect(-2,-h,5,h-12,this.sun,a);
    this.rect(-1,-h,2,h-12,this.ice,a);
    this.rect(1,-h,1,h-12,'#fff',a);
    for(let i=0;i<4;i++){
      this.rect(i-3,i*3-12,7-i*2,3,metal,a);
      if(i<3)this.rect(i-2,i*3-12,5-i*2,3,this.sun,a)
    }
    this.rect(-2,-h-16,5,17,metal,a);
    this.rect(-1,-h-15,3,16,rim,a);
    this.rect(-1,-h-14,1,14,this.sun,a);
    this.rect(-12,-h-1,25,5,metal,a);
    this.rect(-11,-h-1,23,3,rim,a);
    // Each layer adds two swept feathers to the crossguard.
    for(const d of [-1,1])for(let row=0;row<n;row++){
      const span=2+n*3-row*2;
      for(let i=0;i<span;i++){
        const left=d>0?7+i*3:-11-i*3,top=-h-2+row*3-Math.round(i*(n-row)*.55);
        this.rect(left,top,5,5,metal,a);
        this.rect(left,top,5,4,rim,a);
        this.rect(left,top,5,1,this.sun,a);
        if(i===span-1)this.glint(d*(10+i*3),top,2,a)
      }
    }
    for(let j=-6;j<=6;j++){
      const w=6-Math.abs(j);
      this.rect(-w,-h+j,2*w+1,1,metal,a);
      if(w>0)this.rect(1-w,-h+j,2*w-1,1,rim,a);
      if(w>2)this.rect(3-w,-h+j,2*w-5,1,j>0?blue:this.ice,a)
    }
    this.glint(0,-h-1,1,a,this.sun);this.glint(0,-h-17,3+n,a,rim)
  }
};

// The wing unfolds behind the cape. The luminous edge follows the shield,
// so the original crest and the knight's silhouette stay visible between them.
const HolyRush={
  wings:[],bows:[],
  // Cache a small set of poses. Coordinates run back and up from the shoulder.
  wing(n,pose){
    const key=(n-1)*8+pose;
    if(this.wings[key])return this.wings[key];
    const c=document.createElement('canvas');c.width=54;c.height=48;
    const ctx=c.getContext('2d'),s=(.25+.25*n)*Math.min(1,.5+.25*pose),lift=Math.max(0,pose-2)/5;
    const paint=(x,y,h,color)=>{
      ctx.fillStyle=color;ctx.fillRect(52-x,37-y,1,h)
    };
    // The tips lift farther than the base. Each plume has a cool underside,
    // an ivory vane and a sunlit edge, with the shorter coverts on top.
    function plume(x0,y0,x1,y1,width,bend,trim=false){
      const start=Math.round(s*x0),end=Math.round(s*x1);
      for(let x=start;x<=end;x++){
        const t=(x-start)/(end-start),arc=4*t*(1-t);
        const rise=lerp(y0,y1,t)+bend*arc;
        const y=Math.round(s*(rise+lift*(x/s)**2*.0042));
        const h=Math.round(Math.max(.52,s)*width*Math.sqrt(arc)*(1.25-.5*t));
        const top=y+Math.ceil(h*.45);
        paint(x,top,h+1,trim?'#ac5332':'#6861a0');
        if(h)paint(x,top,h,trim?'#f39837':'#90ace9');
        if(h>1)paint(x,top,h-1,trim?'#ffd660':'#c9ecff');
        if(h>2)paint(x,top,Math.ceil(h*.52),trim?'#fff3a0':'#fffbea');
        if(t>.22)paint(x,top,1,trim?'#fffbd5':'#ffffff')
      }
    }
    if(s>.6)plume(3,1,29,-5,5,-1);
    plume(6,5,37,-1,6,-2);
    if(s>.6)plume(7,8,43,5,7,-2);
    plume(9,10,47,s>.6?13:9,7,-3);
    plume(10,11,49,23,7,-4);
    if(s>.6){
      plume(2,1,24,2,5,-1);
      plume(3,3,30,6,5,0);
      plume(5,7,34,11,5,0)
    }
    plume(0,0,18,6,5,3,true);
    if(s>.6)plume(2,4,28,11,5,3,true);
    plume(4,8,46,23,4,-2,true);
    return this.wings[key]=c
  },
  // A single swept bow of light. Its bright edge reaches the shield hitbox.
  bow(n){
    if(this.bows[n])return this.bows[n];
    const c=document.createElement('canvas');c.width=40;c.height=36;
    const ctx=c.getContext('2d'),{gold,sun,amber}=TemplarFx;
    function line(x,y,w,color,opacity=1){
      ctx.fillStyle=color;ctx.globalAlpha=opacity;ctx.fillRect(x+10,y+33,w,1)
    }
    for(let r=10+n;r>0;r-=2){
      for(let j=-r;j<=r;j++){
        const w=Math.round(Math.sqrt(r*r-j*j));
        line(17+n-w,j-10,2*w+1,gold,.055)
      }
    }
    const height=11+2*n;
    for(let j=-height;j<=10;j++){
      const u=Math.abs(j)/(j<0?height:10),v=1-u*u;
      const x=18+n-Math.round((j<0?16+3*n:12+n)*u*u);
      const w=Math.max(2,Math.round((2+n)*v));
      line(x-2*w,j-10,2*w+4,gold,.22*v);
      line(x-w,j-10,w+2,amber,.55+.4*v);
      line(x-w,j-10,w+1,gold);
      line(x-Math.ceil(w*.5),j-10,Math.ceil(w*.5)+1,sun);
      if(n>1&&j<-2){
        const edge=x+2+Math.round(6*u*u);
        line(edge,j-10,2,gold,.8);
        if(n===3)line(edge,j-10,1,sun)
      }
    }
    return this.bows[n]=c
  },
  front(n,t){
    g.drawImage(this.bow(n),-10,-33);
    const x=17+n,pulse=Math.round(Math.sin(t*32));
    TemplarFx.glint(x,-10,2+n+pulse,1,'#fff');
    if(n>=2){
      const u=(t*6)%1;
      TemplarFx.glint(18+n-Math.round((16+3*n)*u*u),-10-(11+2*n)*u,2,1-u*.55,'#fff')
    }
    if(n===3){
      for(let i=-5;i<=5;i++){
        const w=Math.ceil((5-Math.abs(i))*.7);
        TemplarFx.rect(x-w,-10+i,2*w+1,1,'#ae502b');
        if(w)TemplarFx.rect(x-w+1,-10+i,2*w-1,1,TemplarFx.gold);
        if(w>1)TemplarFx.rect(x-w+2,-10+i,2*w-3,1,i>0?'#517acb':'#7bfdff')
      }
      TemplarFx.rect(x,-12,1,3,'#fff')
    }
  },
  behind(p){
    const r=p.act.rush,n=r.light,t=W.t-r.start;
    // Open on the first stride, beat once and stream back at full speed.
    const pose=t<.05?Math.round(t*60):Math.round(4.5-2.5*Math.cos((t-.02)*25));
    g.save();
    g.translate(Math.round(p.x),Math.round(p.y));g.nudge(p.x-Math.round(p.x),p.y-Math.round(p.y));
    g.scale(p.dir,1);
    g.drawImage(this.wing(n,pose),-54,-48);
    if(n===3){
      const x=Math.round(7+35*((t*5)%1)),y=16+x*.34+(pose-2)*x*x*.00085;
      TemplarFx.glint(-x,-y,2,.95,TemplarFx.sun)
    }
    g.restore()
  },
  launch(cast){
    const rush=cast.rush,n=rush.light,d=P.dir;
    rush.start=W.t;
    let last=P.x,k=0;
    Arsenal.zone(.65,z=>{
      if(P.act!==cast||!cast.rush){
        z.life=0;
        if(k)for(let i=0;i<n;i++)this.feather(last-d*(12+10*i),P.y-14-4*i,P.dz,d,i);
        return
      }
      if(Math.abs(P.x-last)<10)return;
      last=P.x;
      const x=P.x-d*10,y=P.y-3-(k*7%10);
      if(k%4===1)this.feather(x-d*(11+5*n),y-9,P.dz,d,k);
      this.trail(x,y,P.dz,d,n,k++)
    })
  },
  trail(x,y,dz,d,n,k){
    Arsenal.zone(.16+.04*n,null,z=>{
      const u=z.t/z.life,f=1-u,len=Math.ceil((8+3*n)*f*f);
      g.save();g.translate(Math.round(x-d*16*u),Math.round(y-5*u));g.scale(d,1);
      TemplarFx.rect(0,0,len,1,TemplarFx.gold,.76*f);
      TemplarFx.rect(0,0,Math.ceil(len*.5),1,TemplarFx.sun,f);
      if(k%3===0)TemplarFx.glint(0,-1,1,f);
      if(n>1)TemplarFx.rect(-5,-8-6*u,2,1,TemplarFx.gold,f);
      g.restore()
    },x,dz).back=true
  },
  feather(x,y,dz,d,k){
    Arsenal.zone(.35+.04*(k%3),null,z=>{
      const u=z.t/z.life,f=1-u,t=k+u*7;
      g.save();
      g.translate(Math.round(x-d*(16*u+3*Math.sin(t))),Math.round(y+12*u*u-7*u));
      g.scale(d,1);
      for(let j=0;j<7;j++){
        const h=Math.round(j*.76*Math.sin(t)+j*(j-6)*.1);
        TemplarFx.rect(j,h,1,1,TemplarFx.sun,f);
        if(j>0&&j<5)TemplarFx.rect(j,h+1,1,1,TemplarFx.gold,f);
        if(j===2||j===3)TemplarFx.rect(j,h-1,1,1,TemplarFx.sun,.85*f)
      }
      g.restore()
    },x,dz).back=true
  },
  impact(x,y,dz,n,d){
    // Send the impact back into the room, even at the very edge of the map.
    Arsenal.zone(.32,null,z=>{
      const u=z.t/z.life,a=1-u,r=8+(16+n*6)*(1-a*a);
      g.save();g.translate(Math.round(x)-3*d,Math.round(y)-10);g.scale(d,1);
      TemplarFx.glint(0,0,Math.ceil((6+n*3)*a*a),a);
      for(let j=-Math.floor(r);j<=Math.min(9,r);j++){
        const X=-Math.round(.58*Math.sqrt(r*r-j*j));
        TemplarFx.rect(X,j,2,1,TemplarFx.gold,a*a);
        TemplarFx.rect(X,j,1,1,TemplarFx.sun,a)
      }
      for(let i=0;i<4+n;i++){
        const angle=-.2+i*1.7/(3+n),s=i%2?.77:1;
        const dx=-Math.cos(angle),dy=-Math.sin(angle);
        for(let j=0;j<Math.ceil(8*a);j++){
          const dist=r*s-j;
          TemplarFx.rect(dx*dist,dy*dist,2,1,j<3?TemplarFx.sun:TemplarFx.amber,a)
        }
        TemplarFx.glint(dx*r*s,dy*r*s,i%2?1:2,a)
      }
      g.restore()
    },x,dz)
  }
};
