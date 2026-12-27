// Each strike keeps its original position and lane. The mounted charge follows
// the rider for the duration of the dash.
const LancerFx=(()=>{
  const {sin,cos,round,ceil,abs,min,max,PI}=Math;
  const blue='#207dba',jade='#27d3cb',ice='#86ffff',white='#f5ffff',
    amber='#f68b32',gold='#ffd15d',sun='#fff9c2';
  const sat=u=>min(1,max(0,u));
  function pixel(x,y,c,a=1,w=1,h=1){
    g.globalAlpha=sat(a);g.fillStyle=c;
    g.fillRect(round(x),round(y),round(w),round(h))
  }
  function glint(x,y,r,c,a){
    const n=ceil(r);
    pixel(x-n,y,c,a,2*n+1);pixel(x,y-n-1,c,a,1,2*n+3);
    if(n>3)pixel(x-1,y-1,c,a,3,3);
    pixel(x,y,white,a)
  }
  // Convex facets are filled in whole rows by the game's painter.
  function facet(c,a,...xy){
    g.fillStyle=c;g.globalAlpha=sat(a);g.beginPath();
    for(let i=0;i<xy.length;i+=2)g.lineTo(round(xy[i]),round(xy[i+1]));
    g.fill()
  }
  function pose(x,y,dir,draw){
    g.save();g.translate(round(x),round(y));g.scale(dir,1);
    draw();g.restore()
  }
  function effect(p,life,draw){
    const z={x:p.x,y:p.y,dz:p.dz,ox:p.x,dir:p.dir||1,t:0,life,
      draw:q=>pose(q.x,q.y,q.dir,()=>draw(q.t/q.life))};
    W.zones.push(z);return z
  }
  // A narrow point with a bright central ridge and a darker lower bevel.
  function lance(x,y,r,w,a,lit){
    const edge=lit?gold:ice;
    facet(lit?amber:blue,a*.64,x,y,x+r*.67,y-w,x+r,y,x+r*.67,y+w);
    facet(edge,a,x+r*.13,y,x+r*.7,y-w*.65,x+r,y,x+r*.56,y+1);
    pixel(x+r*.2,y,white,a,r*.8);
    pixel(x+r*.69,y+1,edge,a*.9,r*.17)
  }
  function thrust(p,reach,heavy=false){
    const y=-11;
    effect(p,heavy?.21:.15,t=>{
      const f=1-t,x=reach*(1-.32*f**6),tail=7+reach*t*t*.62;
      for(const s of [-1,1]){
        const v=y+s*(2+t*4);
        pixel(5+t*12,v,blue,f*.7,reach*.37);
        pixel(15+t*12,v,ice,f,reach*.23)
      }
      lance(tail,y,x-tail,heavy?5:3,sat(f*2),false);
      if(heavy){
        for(const s of [-1,1])lance(tail-5,y+s*5*t,x-tail-1,2,f*.84,true);
        glint(x,y,5*f,sun,f)
      }
    })
  }
  function sweep(p,reach,swap=false){
    // A foreshortened circle. Its two edges follow the same moving end.
    effect(p,swap?.31:.24,t=>{
      const u=1-(1-t)**3,end=-.58+u*2.24,fade=sat((1-t)*3);
      for(const s of swap?[-1,1]:[1]){
        const n=36,span=1.9*(1-t*.58);
        for(let i=1;i<=n;i++){
          const q=i/n,a=end-span*(1-q),b=a-span/n;
          const x=s*cos(a)*reach,X=s*cos(b)*reach,y=-11+s*sin(a)*12,Y=-11+s*sin(b)*12;
          const w=1+round(sin(q*PI)*4*fade);
          const l=min(x,X),len=abs(round(X)-round(x))+1;
          pixel(l,y-s*w/2,blue,q*fade*.68,len,w);
          pixel(l,y,jade,q*fade,len,2);
          pixel(l,Y-s,ice,fade*min(1,q*2),len);
          if(i>22)pixel(l,y,white,fade,len)
        }
        glint(s*cos(end)*reach,-11+s*sin(end)*12,4*fade,swap?gold:white,fade)
      }
    })
  }
  // Twin crescents trace opposite sides of the same ellipse. Draw the far
  // half behind the saddle so the mounted rider stays visible at hit stop.
  function circle(p,reach){
    for(const back of [true,false]){
      const z=effect(p,.32,t=>{
        const fade=sat((1-t)*3),turn=PI*(1-(1-t)**2),end=.18+turn;
        const trail=2.42*(1-.55*t),r=reach-2+2*sin(PI*t);
        for(const s of [-1,1]){
          for(let i=1;i<=50;i++){
            const u=i/50,a=end-(1-u)*trail,b=a-trail/50;
            const dy=s*sin(a);
            if(back!==(dy<0))continue;
            const x=s*r*cos(a),prev=s*r*cos(b),y=-12+dy*(back?14:11);
            const w=abs(round(x)-round(prev))+1,l=min(x,prev);
            const h=1+round(5*sin(u*PI)*fade);
            pixel(l,y-h/2,blue,u*fade*.86,w,h+1);
            pixel(l,y-h/3,jade,u*fade,w,ceil(h*.7));
            pixel(l,y,u>.76?white:ice,fade*min(1,u*2),w,u>.74?2:1);
            if(u>.23&&u<.91)pixel(l*.86,y-dy*4,gold,fade*u,w)
          }
          const dy=s*sin(end);
          if(back===(dy<0)){
            const x=s*r*cos(end),y=-12+dy*(back?14:11);
            glint(x,y,4*fade,sun,fade)
          }
        }
        if(back)return;
        for(const s of [-1,1])for(let i=0;i<7;i++){
          const u=sat(t*1.7-i*.07);
          if(u===0||u===1)continue;
          const x=s*(18+(30+i*2)*u),y=-3-i*3-6*sin(PI*u);
          pixel(x-(s<0?4+i%4:0),y,i%2?gold:ice,1-u,4+i%4)
        }
      });
      z.back=back
    }
  }
  function upper(p,full){
    // Both arcs start at the planted lance. The gold edge bows out past
    // the charged swing and closes on the point as it climbs.
    const height=full?52:40,edge=h=>23+(full?29:13)*sin(PI*h/height);
    effect(p,full?.38:.29,t=>{
      const a=sat(2.2*(1-t)),top=round(18+(height-18)*(1-(1-sat(t*2.3))**2));
      const base=round(1+(height-2)*t*t);
      for(let h=base;h<=top;h++){
        const u=(h-base)/(top-base),curve=sin(PI*u),w=round((full?12:7)*curve*a);
        const x=round(edge(h)),y=-h;
        pixel(x-w,y,blue,.7*a,w+2);
        pixel(x-w*.61,y,jade,a,w*.61+1);
        pixel(x,y,u>.64?white:ice,a,2);
        if(full){
          const rim=x+round(5*curve);
          pixel(rim,y,amber,a*curve,3);
          pixel(rim,y,u>.67?sun:gold,a,2);
          if(u>.18&&u<.85)pixel(x-w-3,y,ice,a*curve,2)
        }
      }
      if(full){
        const kick=sat(1-3*t);
        if(kick){
          facet(ice,kick,16,-1,29,-6,40,-1);
          pixel(13,-1,gold,kick,32);
          glint(24,-3,5*kick,sun,kick)
        }
        for(let i=0;i<3;i++){
          const u=sat(2*t-i*.12),x=29+8*i+4*u,y=-3-(44-i*4)*u;
          const len=min(-y-1,10*sin(PI*u));
          if(len<1)continue;
          facet(jade,a*.8,x-2,y+len,x,y,x+1,y+len*.55);
          pixel(x,y,sun,a,1,len*.42)
        }
      }
      for(let i=0;i<(full?10:6);i++){
        const u=(i*.38+t*1.4)%1,x=full?22+i*13%35:17+i*13%21;
        pixel(x,-6-u*(full?44:28),full&&i%2?gold:ice,a*(1-u),1,2+i%4)
      }
      glint(edge(top),-top,(full?6:4)*a,full?gold:white,a)
    })
  }
  // A hoofprint stays at the point of contact while the rider moves on.
  function hoofDust(p){
    const z=effect(p,.29,t=>{
      const fade=(1-t)**1.4,rise=1-(1-t)**3;
      for(let i=0;i<4;i++){
        const x=-7-(i*4+6)*rise,y=-1-(i%3+1)*1.7*sin(t*2.6);
        const r=round((i%2?2.6:4)*sin((.23+.77*t)*PI));
        if(!r)continue;
        facet('#ab6548',.78*fade,x-2*r,y+1,x-r,y-r,x+3*r,0,x,-1);
        facet('#e7b989',fade,x-2*r,y,x-r,y-r,x+r,y,x+3*r,0);
        pixel(x-r,y-r,'#ffe2af',fade,r+1);
        pixel(x-2*r,y-r+1,'#f8cd99',.78*fade,r)
      }
      for(let i=0;i<9;i++){
        const u=sat(t*1.4-i*.03);
        if(u<=0||u>=1)continue;
        const x=-9-(9+i*3.5)*u,y=-1-(1+i%3)*15*u*(1-u);
        pixel(x,y,i%2?'#b17c51':'#ffe3af',sat(1.7*fade),1+i%3)
      }
    });
    z.back=true
  }
  function ram(p){
    const dash=p.dash;
    if(p.on)hoofDust(p);
    let print=p.x;
    const z=effect(p,ST.base.duration+DT,()=>{
      const t=sat(dash.t/ST.base.duration),a=sat(t*5)*sat((1-t)*5);
      // The wind parts at the chamfron, just inside the front of the hit box.
      const front=22+5*sin(t*PI);
      for(let i=0;i<20;i++){
        const u=i/19,edge=front-14*(1-u)**3-13*u**6;
        const width=sin(u*PI)*a;
        pixel(edge-4*width,i-22,'#99c6d4',.56*width,1+4*width);
        pixel(edge,i-22,white,a,1+width);
        if(i<7||i>15)pixel(edge-2,i-22,white,.85*a,3);
        if(i>4&&i<13)pixel(edge+3,i-23,'#d2f5ff',.65*a)
      }
      for(let i=0;i<6;i++){
        const u=(t*1.75+i*.37)%1,top=i%2===0;
        const x=12-48*u,y=top?-23-i-u*3:-3+i*.3-u*4;
        pixel(x,y,white,a*sin(PI*u),3+(i%3+1)*4);
        pixel(x-6,y,'#cde4eb',a*(1-u),4)
      }
    });
    z.step=q=>{
      if(p.dash!==dash||p.dead){q.life=0;return}
      q.x=q.ox=p.x;q.y=p.y;q.dz=p.dz;q.dir=p.dir;
      if(p.on&&abs(p.x-print)>=20){hoofDust(p);print=p.x}
    }
  }
  function impact(p,f){
    const contact=max(0,min(28,(f.x-p.x)*p.dir));
    effect({x:p.x+contact*p.dir,y:p.y-11,dz:p.dz,dir:p.dir},.26,t=>{
      const a=1-t;
      if(t<.45)glint(0,0,7*(1-t/.45),sun,1);
      for(let i=0;i<9;i++){
        const angle=(i-4)*.59,d=4+(18+i%3*7)*(1-a*a);
        const x=d*cos(angle),y=d*sin(angle)+7*t*t;
        for(let j=0;j<=6*a;j++)pixel(x-j*cos(angle),y-j*sin(angle),j>2?'#eb631e':gold,sat(a*2.6),2);
        pixel(x,y,sun,sat(3*a),2,1)
      }
    })
  }
  function slam(p,r){
    const x=p.x,y=p.y-1,point=14*p.dir;
    effect({x,y,dz:p.dz},.34,t=>{
      const f=1-t,a=sat(2*f),d=r*(1-f**3),h=11*f;
      const shift=round(point*f**3);
      g.translate(shift,0);
      View.hoop(0,0,d,1+d*.1,jade,1,.68*a);
      for(const s of [-1,1]){
        const X=s*d;
        facet(blue,.68*a,X,0,X*.7,-h,X*.58,-2,X*.2,0);
        facet(ice,a,X,0,X*.65,-h*.85,X*.75,-1);
        facet(gold,a,X,0,X*1.07,-h*.55,X*.9,-1);
        pixel(min(0,X),0,white,a,d);
        for(let i=0;i<7;i++){
          const u=(i*5%7+2)/9;
          pixel(X*u,-sin(t*PI)*(3+i*2),i%2?ice:gold,a,1+i%2,2)
        }
      }
      glint(point-shift,0,8*f*f,gold,f);glint(point-shift,0,5*f*f,white,f)
    })
  }
  // Four stages of motion: trot, dust, a blue wake, then the gold armour
  // of the cavalry charge. Draw from the clock so a pause freezes the motes.
  const bob=[0,-1,0,1,1,0,-1,0],tipX=[11,11,10,9,9,10,11,11];
  function wake(t,a,lit){
    for(let i=0;i<6;i++){
      const u=(i*.38+t*4)%1,y=-4-i*4,x=-10-u*27;
      const len=(i%3+1)*4;
      pixel(x-len,y,lit&&i%2?gold:jade,(1-u)*a,len,1+(i===2));
      pixel(x-len*.5,y,ice,(1-u)*a,len*.5)
    }
  }
  // The pole sits behind the saddle. A standing rider lets the cloth
  // hang, while forward motion stretches the two tails away from the pole.
  function standard(p,remaining){
    const time=W.t,speed=sat(Math.abs(p.vx)/125);
    const show=sat((Lancer.valor.rallySeconds-remaining)*9)*sat(remaining*6);
    const run=p.spirit().riding&&p.on;
    const bobY=run?bob[(p.pace||0)>>1]:0;
    const width=round((18+8*speed)*show);
    const wave=time*11+(p.pace||0)*PI/8;
    pose(p.x,p.y+bobY,p.dir,()=>{
      const x=-10-round(3*speed),y=-32;
      facet('#190f2c',show,-4,-12,-7,-12,x-2,y,x+1,y);
      facet(gold,show,-5,-13,-6,-13,x-1,y,x,y);
      for(let i=0;i<width;i++){
        const u=i/width,fold=sin(i*.35-wave),notch=max(0,round(4*(1-(1-u)*4)));
        const top=y+round(u*(4*(1-speed)+fold*2.5+sin(i*.64-time*15)*.7));
        const col=x-i-1,hem=top+9,light=fold>.25?'#b588ff':'#8751de';
        pixel(col,top-1,'#241331',show,1,7-notch);
        pixel(col,top+3+notch,'#241331',show,1,8-notch);
        pixel(col,top,light,show,1,5-notch);
        pixel(col,top+5+notch,'#582697',show,1,4-notch);
        pixel(col,top,gold,show);
        pixel(col,hem,'#ffad43',show);
        const rhombus=3-abs(i-6);
        if(rhombus>=0){
          pixel(col,top+5-rhombus,sun,show,1,1+rhombus*2);
          if(rhombus>=2)pixel(col,top+5,amber,show)
        }
      }
      facet(gold,show,x,y-3,x+2,y,x,y+3,x-2,y);
      pixel(x,y-1,white,show,1,2)
    })
  }
  function ride(p,ratio,burst,moving,k,f){
    if(p.dead||(!burst&&(!moving||ratio<.5)))return;
    const t=W.t,full=ratio>=1||burst;
    if(burst&&k&&!(p.flash>0)){
      // Clip the gleam to the exact pose, including the moving legs.
      const shimmer=(color,alpha)=>sprite(k,f,p.x,p.y-lift(k),
        {flash:1,color,alpha,flip:p.dir<0,stride:p.act?p.stride:-1});
      shimmer('#b68aff',.22+.06*sin(16*t));
      g.save();g.beginPath();g.rect(p.x-40,p.y-42+(t*52)%55,80,4);g.clip();
      shimmer(sun,.62);g.restore()
    }
    pose(p.x,p.y,p.dir,()=>{
      if(moving&&p.on){
        for(let i=0;i<9;i++){
          const u=(t*3.7+i*.618)%1,x=-7-u*(full?28:21),y=-1-u*(i%4+3);
          const c=burst?gold:'#efd4ac';
          pixel(x,y,c,(1-u)*.92,2+i%4,1+i%2);
          if(i%2)pixel(x-2,y-2,c,(1-u)*.64,1,1)
        }
      }
      if(full&&moving){
        if(!p.dash&&burst)wake(t,.95,true);
        if(k==='lancer_gallop'){
          // Keep the shine on the upright weapon, below the overhead meter.
          const x=tipX[f],y=-32+bob[f];
          glint(x,y,1.5+.5*sin(t*23),burst?gold:ice,.96)
        }
      }
      if(burst){
        for(let i=0;i<9;i++){
          const u=(t*1.3+i*.618)%1,x=14*cos(i*2.4+t*3),a=sin(u*PI);
          if(i%3)pixel(x,-u*30,ice,a,1,2);
          else glint(x,-u*30,1,gold,a)
        }
      }
    })
  }
  // A row of tilted slabs breaks through from the point of impact. Reveal
  // the artwork from the tip down so the stone keeps its sharp pixel edges.
  function crack(p,reach){
    const frames=[0,1,2,0,1,2],height=[43,29,52],tip=[22,19,24];
    const end=frames.length-1,spacing=(reach-tip[2]-18)/end;
    const life=.63,delay=.035;
    effect(p,life,t=>{
      for(const [i,frame] of frames.entries()){
        const age=t*life-i*delay;
        if(age<0)break;
        const rise=1-(1-sat(age/.09))**3,sink=sat((age-.15)/.23)**2;
        const h=round(height[frame]*(rise-sink));
        if(h<=0)continue;
        const x=round(18+i*spacing-(height[frame]-h)*.25);
        g.globalAlpha=sat((.37-age)*9);
        g.drawImage(IMG.fx_lancer_crag,28*frame,0,28,h,x,-h,28,h);
        const a=sat(1-age/.17);
        if(a>0){
          const tx=x+tip[frame];
          facet(ice,.65*a,tx-8,-h+14,tx+3,-h-7,tx,-h+7);
          glint(tx,-h,4*a,sun,a)
        }
      }
    }).back=true;
    // The swing, ground seam and falling chips pass in front of the feet.
    effect(p,life,t=>{
      const time=t*life,front=30+(reach-30)*sat(time/(end*delay)),flash=sat(1-time/.15);
      // The cleave ends thirty pixels ahead of the saddle.
      if(flash){
        for(let i=0;i<42;i++){
          const v=i/41,x0=3+v*(57-v*30),y=-46+v*(12+33*v);
          const w=1+round(7*flash*sin(v*PI));
          pixel(x0-w,y,blue,flash*.74,w+1,2);
          pixel(x0-w*.54,y,jade,flash,w*.6+1,2);
          pixel(x0,y,white,flash,2,2);
          pixel(x0+3,y-1,gold,flash*v,1,2)
        }
        const radius=11+33*t;
        for(const s of [-1,1]){
          const x=30+s*radius;
          facet(blue,.8*flash,30,-1,x,-17*flash,30+s*5,-1);
          facet(ice,flash,30,-1,x,-17*flash,30+s*3,-1);
          pixel(x,-16*flash-3,gold,flash,2,3)
        }
        pixel(30-radius,-1,sun,flash,2*radius);
        glint(30,-5,8*flash,sun,flash);
        glint(30,-5,5*flash,white,flash)
      }
      for(let i=0;i<=end;i++){
        const age=time-i*delay;
        if(age<0)break;
        const x=round(26+i*spacing),a=sat((.44-age)*6),len=min(spacing+1,front-x);
        pixel(x,-1,amber,a,len,2);
        pixel(x+1,-2,sun,a,len*.8);
        const burst=sat(1-age/.18);
        if(burst){
          facet(amber,burst,x-5,0,x+12,-14*burst,x+9,0);
          facet(sun,burst,x-3,0,x+11,-11*burst,x+4,0);
          glint(x+6,-2,4*burst,gold,burst)
        }
        // Fixed launch velocities keep replay, pause and reversed casts identical.
        for(let j=0;j<4;j++){
          const v=107+(i*29+j*37)%98;
          const y=round(age*(460*age-v));
          if(y>=0)continue;
          const dx=round(x+6+age*(j*32-44));
          if(j%2)pixel(dx,y,j===1?ice:gold,a,1,3);
          else{
            pixel(dx,y,'#171426',a,4,3);
            pixel(dx,y,j===0?'#618ba1':'#cd8551',a,3,2);
            pixel(dx+1,y,sun,a)
          }
        }
      }
      const glow=sat((.28-time)*12),len=min(21,front-30);
      if(glow&&len>0)lance(front-len,-3,len,3,glow,true);
      if(glow)glint(front,-3,5*glow,sun,glow)
    })
  }
  // A forked pennant unfurls above the rider, then streams from the helm.
  function pennant(x,y,n,t,charged,a){
    for(let i=0;i<n;i++){
      const u=i/n,h=round(2*min(1,u*4)*sin(i*.24-t*29)),v=y+h;
      const light=charged?gold:ice,shade=charged?amber:blue;
      if(u<.7)pixel(x-i,v,shade,a*(1-u*.75),1,4);
      pixel(x-i,v,light,a*(1-u*.6));
      pixel(x-i,v+3,charged?gold:jade,a*(1-u*.35));
      if(i<5)pixel(x-i,v+1,white,a*.8)
    }
  }
  function mountedPose(a){
    const def=a?.def;
    return def?.poses?.[a.i]||[def?.anim,def?.frames?.[a.i]]
  }
  function start(p,charged){
    const c=charged?gold:ice,act=p.act;
    effect(p,.24,t=>{
      const a=sat(1.7-2.2*t),r=14+18*sat(t*3);
      const [k,f]=mountedPose(act),x=k==='lancer_banner'&&f===1?13:8;
      pennant(x,-46,r,t*.24,charged,a);
      glint(x,-48,(charged?8:6)*a,c,a);
      // Two short horn calls clear the horse's muzzle before it advances.
      for(let i=0;i<2;i++){
        const u=(t-i*.19)*1.35;
        if(u<0||u>=1)continue;
        const r=6+u*30,h=ceil(r*.56);
        for(let j=-h;j<=h;j++){
          const x=17+round(r*Math.sqrt(1-(j/r)**2)),y=-23-round(r*.31)+j;
          pixel(x,y,c,sat(1.5*(1-u))*(1-(j/h)**2),2)
        }
      }
      for(let i=0;i<7;i++){
        const u=sat(t*1.3-i*.04);
        pixel(-10-u*(14+i*3),-2-sin(u*PI)*(2+i),i%2?white:c,u*(1-u)*3,3+i%4)
      }
    })
  }
  function lead(p,charged){
    const [,f]=mountedPose(p.act),x=34,y=-14+(bob[f]||0);
    const c=charged?gold:ice,t=W.t;
    pose(p.x,p.y,p.dir,()=>{
      for(let i=0;i<7;i++){
        const u=(t*7+i*.38)%1;
        pixel(-15-u*25,-2-(i*7%18),i%3?c:white,.85*(1-u),5+i%5,1+(i===0))
      }
      for(const s of [-1,1]){
        const h=charged?6:4;
        facet(charged?amber:blue,.55,x-17,y+s*h,x-6,y+s*2,x,y);
        pixel(x-14,y+s*2,c,.72,10)
      }
      glint(x,y,(charged?4:3)+sin(t*50),c,1)
    })
  }
  function rider(x,y,dir,t,alpha){
    if(alpha<=0)return;
    const k='lancer_cavalry',f=(t*19|0)%8,flip=dir<0;
    sprite(k,f,x-dir*3,y-lift(k),{flip,flash:1,color:blue,alpha:alpha*.45});
    sprite(k,f,x,y-lift(k),{flip,alpha:alpha*.8,over:.52*alpha,overColor:ice});
    pose(x,y,dir,()=>{
      wake(t,alpha,false);
      pixel(12,-14+bob[f],ice,alpha,21);
      glint(34,-14+bob[f],2,sun,alpha)
    })
  }
  return {thrust,sweep,circle,upper,ram,impact,slam,ride,standard,crack,start,lead,rider}
})();
