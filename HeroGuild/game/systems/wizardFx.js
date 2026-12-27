// World-space spell art. The caller owns lifetimes, hits, depth and sound.
const WizardFx=(()=>{
  const {sin,cos,round,abs,max,min,PI}=Math,tau=PI*2;
  const ink='#1c113a',shade='#482581',violet='#8551ef',iris='#bc83ff',pink='#ffd9ff',
    blue='#347aca',aqua='#65efff',ice='#e4ffff',amber='#f78737',gold='#ffcd59',sun='#fff6be';
  const sat=u=>min(1,max(0,u)),frac=u=>u-Math.floor(u);
  function dot(c,x,y,color,a=1,w=1,h=1){
    c.fillStyle=color;c.globalAlpha=sat(a);c.fillRect(round(x),round(y),w,h)
  }
  function star(c,x,y,r,color,a=1){
    dot(c,x-r,y,color,a,2*r+1);dot(c,x,y-r-1,color,a,1,r*2+3);
    if(r>=3)dot(c,x-1,y-1,color,a,3,3);
    dot(c,x,y,'#ffffff',a)
  }
  function disc(c,x,y,r,color,a=1){
    for(let j=-r;j<=r;j++){
      const w=round(Math.sqrt(r*r-j*j));
      dot(c,x-w,y+j,color,a,2*w+1)
    }
  }
  // Batch contiguous pixels into one rectangle, including long horizontal beams.
  function line(c,x,y,X,Y,color,a=1,w=1){
    const n=max(1,round(max(abs(X-x),abs(Y-y))));
    let l=round(x),r=l,b=round(y);
    for(let i=1;i<=n;i++){
      const u=round(x+(X-x)*i/n),v=round(y+(Y-y)*i/n);
      if(v!==b){dot(c,l,b,color,a,r-l+w,w);l=r=u;b=v}
      else{l=min(l,u);r=max(r,u)}
    }
    dot(c,l,b,color,a,r-l+w,w)
  }
  // Painter retains uploaded textures. Only cache a finite set of poses, never
  // a world position, camera angle or floating point timestamp.
  const poses=new Map();
  function stamp(id,x,y,w,h,paint,alpha=1){
    let img=poses.get(id);
    if(!img){
      img=document.createElement('canvas');img.width=w*2+1;img.height=h*2+1;
      const c=img.getContext('2d');c.translate(w,h);paint(c);
      poses.set(id,img)
    }
    g.globalAlpha=sat(alpha);g.drawImage(img,round(x)-w,round(y)-h,img.width,img.height)
  }
  function core(x,y,t,remaining,pull){
    g.save();
    const f=sat(remaining*6),speed=pull?2:1,r=pull?7:5,spin=t*speed*4;
    const phase=Math.floor(frac(spin/tau)*24);
    stamp('well'+phase+pull,x,y,26,18,c=>{
      const q=phase*tau/24;
      disc(c,0,0,r+8,violet,.12);disc(c,0,0,r+4,iris,.25);
      disc(c,0,0,r+2,violet);disc(c,0,0,r+1,pull?gold:pink);disc(c,0,0,r,ink);
      // A tilted accretion disc slips behind the dark pupil on the far side.
      for(let i=0;i<3;i++){
        for(let j=0;j<40;j++){
          const u=j/39,a=q+i*tau/3-u*1.85,d=r+1+(1-u)*10;
          const X=d*cos(a),Y=d*sin(a)*.36-X*.28;
          if(sin(a)<0&&X*X+Y*Y<(r+1)**2)continue;
          dot(c,X,Y+1,violet,u,2,2);dot(c,X,Y,i===0?aqua:i===1?pink:pull?gold:iris,u,2)
        }
      }
      star(c,0,0,pull?3:1,pull?sun:iris);
    },.5+.5*f);
    for(let i=0;i<(pull?15:9);i++){
      const u=frac(i*.618+t*speed*1.3),a=i*2.4+u*3,d=r+25*(1-u);
      const X=x+d*cos(a),Y=y+d*sin(a)*.64;
      const col=i%3?iris:pull?gold:aqua;
      if(i%4)dot(g,X,Y,col,sin(u*PI),2);
      else star(g,X,Y,1,col,sin(u*PI))
    }
    g.restore()
  }
  function rift(x,y,X,Y,t){
    g.save();
    const dx=X-x,dy=Y-y,n=max(1,Math.hypot(dx,dy)),steps=Math.ceil(n/4);
    line(g,x-2,y-2,X-2,Y-2,violet,.3,5);
    line(g,x-1,y-1,X-1,Y-1,iris,.87,3);
    line(g,x,y,X,Y,ice,.95);
    for(const d of [-1,1]){
      let l=x,b=y;
      for(let i=1;i<=steps;i++){
        const u=i/steps,k=d*3*sin(u*PI)*sin(n*u*.27-t*18);
        const p=x+dx*u-dy*k/n,q=y+dy*u+dx*k/n;
        line(g,l,b,p,q,d>0?aqua:pink,.88);
        l=p;b=q
      }
      const u=frac(t*2+d*.25);star(g,x+dx*u,y+dy*u,2,aqua)
    }
    g.restore()
  }
  function orb(x,y,vx,vy,t,kind,echo){
    g.save();
    const heavy=kind==='heavy',shard=kind==='shard',r=heavy?4:shard?2:3;
    const a=echo?.72:1,col=echo||shard?aqua:heavy?gold:iris,edge=echo?blue:violet;
    const n=Math.hypot(vx,vy)||1,dx=vx/n,dy=vy/n;
    for(let i=4*r;i>0;i--){
      const k=1-i/(4*r),drift=sin(i*.57-t*21)*(1-k)*2;
      const X=x-i*dx+dy*drift,Y=y-i*dy-dx*drift;
      dot(g,X-1,Y-1,edge,k*a*.7,3,3);dot(g,X,Y,col,k*a);
      if(heavy&&i%3===0)dot(g,X+dy*3,Y-dx*3,gold,k)
    }
    if(heavy)for(const s of [-1,1]){
      const X=x-8*dx+5*s*dy,Y=y-8*dy-5*s*dx;
      line(g,X-1,Y-1,x-1,y-1,edge,a*.72,2);
      line(g,X,Y,x,y,col,a)
    }
    disc(g,x,y,r+2,edge,.2*a);disc(g,x,y,r,ink,a);disc(g,x,y,r-1,col,a);
    star(g,x,y,r-1,echo?ice:heavy?sun:pink,a);
    if(heavy)for(const d of [-1,1])star(g,x+d*5*cos(t*18),y+d*5*sin(t*18),1,echo?aqua:iris,a);
    g.restore()
  }
  function plunge(x,y,origin,t){
    g.save();
    const len=min(25,max(0,y-origin)),u=sat(t*7);
    // The two ribbons cross behind a bright, downward-pointing crystal.
    for(const s of [-1,1]){
      for(let i=0;i<len;i++){
        const v=i/len,a=1-v;
        const X=x+s*(4+3*v)*cos(v*3.8-t*21);
        dot(g,X-1,y-i-2,violet,a*.65,3,2);
        dot(g,X,y-i-2,s>0?pink:aqua,a,1,2)
      }
      star(g,x+s*(4+u*9),origin-4*u,1,ice,1-u)
    }
    for(let j=-8;j<=8;j++){
      const w=round(6*(1-Math.sqrt(abs(j)/8)));
      dot(g,x-w-1,y+j,shade,.9,w*2+3);
      dot(g,x-w,y+j,j<0?iris:aqua,1,w*2+1)
    }
    star(g,x,y,4,ice);
    g.restore()
  }
  function blink(x,y,X,Y,t){
    const u=sat(t/.32);
    if(u>=1)return;
    g.save();
    for(let i=0;i<26;i++){
      const q=frac(i*.618+u*.48),h=sin(i*7+u*4)*(2+6*sin(q*PI));
      const px=x+(X-x)*q,py=y+(Y-y)*q-10+h;
      if(i%5)dot(g,px,py,i%2?iris:aqua,1-u,2);
      else star(g,px,py,1,ice,1-u)
    }
    for(const dest of [false,true]){
      const p=dest?X:x,q=(dest?Y:y)-11,f=dest?sat((1-u)*1.5):sat(1-u*1.45);
      if(!f)continue;
      const w=round(2+6*(dest?sin(PI*u):f)),h=round(14*f);
      View.hoop(p,q,w+1,h+1,violet,3,f*.6);
      View.hoop(p,q,w,h,dest?aqua:pink,1,f);
      star(g,p+(dest?w:-w),q+4*sin(u*5),3,dest?ice:iris,f)
    }
    g.restore()
  }
  function mirror(x,y,t,remaining){
    g.save();
    const a=sat(remaining*4);
    View.disc(x,y,10,3,shade,a*.6);View.hoop(x,y,10,3,aqua,1,a*.75);
    for(let i=0;i<7;i++){
      const u=frac(t*1.4+i*.618),X=x+cos(i*2.4+t*2)*10,Y=y-u*20;
      if(i%3)dot(g,X,Y,iris,a*(1-u),1,2);
      else star(g,X,Y,1,aqua,a*sin(PI*u))
    }
    g.restore()
  }

  const runes=[[2,5,2,2,2],[5,5,7,2,2],[1,2,7,2,4],[2,5,5,5,2],[2,7,2,5,5],[7,4,7,1,7]];
  // Two rotating triangles inside a fixed border of gold glyphs. The outer
  // edge remains at the damage radius even while the countdown contracts.
  function seal(c,r,z,q,royal){
    const N=royal?16:8;
    for(let j=-Math.floor(z);j<=Math.floor(z);j++){
      const w=round(r*Math.sqrt(1-(j/z)**2));
      dot(c,-w,j,ink,.47,w*2+1)
    }
    for(const scale of [1,.78,.52]){
      let x=r*scale,y=0;
      for(let i=1;i<=96;i++){
        const a=i*tau/96,X=r*scale*cos(a),Y=z*scale*sin(a);
        line(c,x,y,X,Y,scale===1&&royal?gold:scale===.78?iris:violet,.88);
        x=X;y=Y
      }
    }
    if(royal)for(let i=0;i<6;i++){
      const a=q+i*PI/3,b=a+tau/3;
      line(c,.8*r*cos(a),.8*z*sin(a),.8*r*cos(b),.8*z*sin(b),i%2?iris:gold,.78)
    }
    for(let i=0;i<N;i++){
      const a=i*tau/N,x=cos(a)*r*.89,y=sin(a)*z*.89;
      const lit=cos(a-3*q)>.48;
      if(i%4===0)star(c,x,y,royal?3:1,royal?sun:pink);
      else if(royal){
        const rune=runes[i%runes.length];
        dot(c,x-2,y-3,shade,.95,5,7);
        for(let j=0;j<5;j++)for(let k=0;k<3;k++)
          if(rune[j]&(4>>k))dot(c,x+k-1,y+j-2,lit?sun:gold)
      }else dot(c,x-1,y-1,iris,1,3,3)
    }
  }
  // Faceted obsidian with glowing fissures. Work in the rock's local frame
  // so that the fissures travel with the stone while its flames whip upward.
  function stone(c,R,q,royal){
    const hot=royal?gold:pink,warm=royal?amber:iris;
    disc(c,0,0,R+6,violet,.15);disc(c,0,0,R+3,iris,.4);
    for(let j=-R;j<=R;j++){
      const h=R*(1.4+1.7*(1-abs(j/R))+.44*sin(j*.63+q)+.17*cos(j*1.7-q));
      for(let k=0;k<h;k++){
        const x=j-k*.29+sin(k*.24+q)*k*.04;
        const p=k/h;
        dot(c,x,-k,p>.8?violet:p>.6?iris:p>.4?warm:hot,1-p*p)
      }
    }
    for(const s of [-1,1]){
      // Blue-violet outer streamers, with a ragged inner tongue of gold.
      for(let j=0;j<R*2;j++){
        const u=j/(R*2),w=round(R*.21*(1-u));
        const x=s*R*(.88+.24*sin(PI*u)+.09*cos(q+u*7))-j*.29;
        dot(c,x-w,-j,iris,1-u,2*w+1);
        dot(c,x,-j,hot,1-u*.8,w+1)
      }
    }
    disc(c,0,0,R+1,warm);disc(c,0,0,R,hot);
    // A broken, angular crust over a molten rim. The highlights face down.
    const pts=[[.94,.07],[.73,.54],[.29,.87],[-.23,.82],[-.74,.51],
      [-.94,-.15],[-.53,-.76],[.12,-.9],[.75,-.63]].map(([x,y])=>[x*R,y*R]);
    const midX=-R*.21,midY=-R*.18;
    for(let i=0;i<9;i++){
      const [x,y]=pts[i],[X,Y]=pts[(i+1)%9];
      const col=['#673db0',violet,shade,'#512e94',shade,'#392268',ink,'#302055','#37215e'][i];
      for(let j=1;j<=R*2;j++){
        const k=j/(R*2);
        const crust=k>.83&&i<4?iris:k>.84?shade:col;
        line(c,midX+(x-midX)*k,midY+(y-midY)*k,midX+(X-midX)*k,midY+(Y-midY)*k,crust)
      }
      line(c,x,y,X,Y,i<4?hot:ink);
    }
    for(const i of [0,2,3,5,7]){
      const [x,y]=pts[i],u=(x+midX)/2+R*.12,v=(y+midY)/2-R*.08;
      if(royal){
        line(c,x-1,y-1,u-1,v-1,amber,.74,3);
        line(c,u-1,v-1,midX-1,midY-1,gold,.78,3);
        line(c,u,v,u+R*.17,v-R*.11,hot)
      }
      line(c,x,y,u,v,hot);line(c,u,v,midX,midY,royal?sun:pink)
    }
    star(c,midX,midY,round(R*.32),royal?sun:pink);
    if(royal){
      star(c,R*.48,R*.65,3,sun);star(c,-R*.72,-R*.35,2,pink);
      for(const s of [-1,1]){
        line(c,s*34,0,s*34-16,-55,iris,.45);
        star(c,s*34,0,2,gold)
      }
    }
  }
  function meteor(x,y,t,kind,r){
    if(t<0)return;
    g.save();
    const u=sat(t),royal=kind==='apocalypse',small=kind==='small';
    const R=royal?24:small?7:kind==='collapse'?16:11;
    const floor=View.k>.5,z=floor?.35:.25,phase=round(u*20);
    const alpha=.42+.58*sat(u*4);
    stamp('seal'+kind+r+'-'+phase+floor,x,y,r+5,round(r*z)+6,c=>seal(c,r,r*z,phase*PI/60,royal),alpha);
    const radius=r*(1-u);
    if(radius>2)View.hoop(x,y,radius,radius*z,royal?gold:pink,1,.7);
    for(let i=0;i<(royal?16:6);i++){
      const a=i*tau/(royal?16:6),v=frac(i*.618+u*1.7);
      const p=x+cos(a)*r*.9,b=y+sin(a)*r*z*.9;
      dot(g,p,b-v*27,i%2?iris:royal?gold:pink,(1-v)*alpha,1,royal?5:2);
      if(royal&&i%2===0)star(g,p,b-v*27,1,gold,(1-v)*alpha)
    }
    const height=(1-u)*((royal?129:144)+48*u);
    const X=x-height*.29,Y=y-height-R*.8,frame=Math.floor(u*24)%8;
    stamp('rock'+kind+frame,X,Y,R*2+6,R*4+2,c=>stone(c,R,frame*tau/8,royal));
    for(let i=0;i<(royal?14:5);i++){
      const v=frac(i*.618+u*3),k=R*(1+v*.75)*(i%2?1:-1),h=R*(v*3-.4);
      dot(g,X+k-h*.29,Y-h,i%3?iris:gold,1-v,2,3)
    }
    g.restore()
  }
  function wave(c,t,kind,r,floor){
    const frost=kind==='frost',well=kind==='core',royal=kind==='apocalypse',small=kind==='small';
    const rim=frost?blue:violet,edge=frost||well?aqua:royal?gold:iris,hot=frost||well?ice:royal?sun:pink;
    const a=1-t,u=1-a**4,d=max(2,r*u),z=well?.65:floor?.36:.22;
    const fade=sat(a*1.8),n=royal?20:small?8:14;
    // Translucent inner light. The front of the wave breaks into curls,
    // leaving the silhouettes at the centre visible through the opening.
    for(let j=0;j<=Math.floor(d*z);j++){
      const w=round(d*Math.sqrt(1-(j/(d*z))**2));
      dot(c,-w,j,rim,.38*a*a,2*w+1);
      if(j)dot(c,-w,-j,rim,.38*a*a,2*w+1)
    }
    for(let layer=0;layer<3;layer++)for(let i=0;i<192;i++){
      const q=i*tau/192,b=q+tau/192,k=sin(q*7-t*10);
      const X=cos(q)*d,Y=sin(q)*d*z,V=cos(b)*d,W=sin(b)*d*z;
      const w=round((royal?4:2)*a*(1+.5*k));
      if(!layer)line(c,X-1,Y-1,V-1,W-1,rim,fade*.68,w+2);
      else if(layer===1)line(c,X,Y,V,W,edge,fade,w+1);
      else{
        line(c,X,Y,V,W,hot,fade);
        if(k>.15&&!small)line(c,X*.85,Y*.85,V*.85,W*.85,hot,a)
      }
    }
    for(let i=0;i<n;i++){
      const q=(i+.5)*tau/n,p=cos(q)*d,b=sin(q)*d*z;
      const h=(.24+.65*frac(i*.618))*r*4*t*a*a;
      if(!well&&(frost||i%2===0)){
        const lean=cos(q)*h*(frost?.36:1.04),w=round(h*(frost?.19:.13));
        for(let j=-w;j<=w;j++){
          const col=j<0?rim:j===0?hot:edge;
          line(c,p+j,b,p+lean,b-h,col,fade)
        }
        if(i%3===0)star(c,p+lean,b-h,royal?2:1,hot,a)
      }
      const k=(.55+.45*frac(i*.419))*r*Math.sqrt(t);
      const X=cos(q)*k,Y=sin(q)*k*z-(well?0:h*1.65);
      if(royal&&i%2){
        line(c,X,Y,X*.9,Y*.8,iris,.6*a,2);
        disc(c,X,Y,2,shade,fade);dot(c,X-1,Y+1,gold,fade,3)
      }else if(i%3)dot(c,X,Y,i%2?hot:edge,fade,2,2);
      else star(c,X,Y,royal?3:1,edge,fade)
    }
    // The initial flash clears early so the rising fragments frame the target.
    const flash=sat(1-t*3);
    if(flash){
      const w=round(r*flash*.52);
      dot(c,-w,-3,edge,flash*.48,w*2+1,5);
      star(c,0,-2,w,hot,flash)
    }
  }
  function burst(x,y,t,kind,r){
    if(t<0||t>=1)return;
    g.save();
    const floor=View.k>.5,frame=Math.floor(t*24),flash=sat(1-t*3);
    if(kind==='apocalypse'&&flash){
      dot(g,x-6,y-170,iris,.25*flash,13,170);
      dot(g,x-1,y-170,sun,.8*flash,3,170)
    }
    stamp('wave'+kind+r+'-'+frame+floor,x,y,round(r*1.36)+6,r+5,
      c=>wave(c,frame/24,kind,r,floor),sat((1-t)*5));
    g.restore()
  }
  function dim(progress){
    const u=sat(progress);
    g.save();g.setTransform(2,0,0,2,0,0);
    dot(g,-3,-3,'#160b32',.53*sat(u*4)*sat((1-u)*8),326,186);
    g.restore()
  }
  return {core,rift,orb,plunge,blink,mirror,meteor,burst,dim}
})();
