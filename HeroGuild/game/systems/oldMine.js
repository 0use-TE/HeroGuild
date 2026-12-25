// 旧矿道。The origin is the foot of the doorway in both the film and the playable mine.
const OldMine={
  make(){
    const canvas=document.createElement('canvas');canvas.width=144;canvas.height=108;
    const c=canvas.getContext('2d'),round=Math.round,ink='#160f1b',black='#0c0a17';
    c.translate(72,96);
    let seed=176;
    const rand=n=>Math.floor((seed=seed*16807%2147483647)*n/2147483647);
    function box(k,x,y,w=1,h=1){c.fillStyle=k;c.fillRect(round(x),round(y),round(w),round(h))}
    // Integer scan lines keep every diagonal crisp at non-integer display scales.
    function poly(k,p){
      const ys=p.map(q=>q[1]);
      for(let y=Math.ceil(Math.min(...ys));y<Math.max(...ys);y++){
        const a=[];
        p.forEach(([x0,y0],i)=>{
          const [x1,y1]=p[(i+1)%p.length];
          if((y0<=y)!==(y1<=y))a.push(round(x0+(y-y0)*(x1-x0)/(y1-y0)))
        });
        a.sort((a,b)=>a-b);
        for(let j=0;j<a.length;j+=2)box(k,a[j],y,a[j+1]-a[j])
      }
    }
    function line(k,x,y,u,v,w=1){
      const n=Math.max(1,Math.ceil(Math.hypot(u-x,v-y)));
      for(let i=0;i<=n;i++)box(k,x+(u-x)*i/n,y+(v-y)*i/n,w,w)
    }
    function both(fn){for(const s of [1,-1]){c.save();c.scale(s,1);fn(s);c.restore()}}
    function glow(x,y,r,k){
      const l=c.createRadialGradient(x,y,0,x,y,r);l.addColorStop(0,k);l.addColorStop(1,k.slice(0,7)+'00');
      box(l,x-r,y-r,2*r,2*r)
    }
    function oval(k,x,y,w,h){
      for(let i=-h;i<=h;i++){const r=round(w*Math.sqrt(1-(i/(h+.2))**2));box(k,x-r,y+i,2*r+1)}
    }
    function chain(x,y,u,v,n,bow=0){
      for(let i=0;i<=n;i++){
        const q=i/n,X=x+(u-x)*q,Y=y+(v-y)*q+bow*4*q*(1-q);
        box(ink,X-1,Y-2,3,5);box('#68505a',X,Y-1,1,3);box('#b48561',X-1,Y-2,2);
        if(i%2)box('#292132',X,Y)
      }
    }
    const stone=['#30202a','#53323a','#764342','#a6614c','#d08c5f'],
      blue=['#13182c','#242e48','#32435d','#486585','#6e96a7'];
    function rock(x,y,w,h,p=stone){
      const a=rand(3),b=rand(3);
      c.save();c.translate(round(x),round(y));
      poly(ink,[[-w,0],[-w+1,-h*.52],[-w*.5,-h+a],[w*.28,-h],[w*.9,-h*.64],[w+1,-1],[w*.6,2],[-w*.7,2]]);
      poly(p[1],[[-w+1,0],[-w+2,-h*.52],[-w*.5,-h+a+1],[w*.28,-h+1],[w*.9-1,-h*.58],[w,-1],[w*.6,1]]);
      poly(p[2],[[-w+2,-h*.5],[-w*.5,-h+a+1],[w*.28,-h+1],[w*.4,-h*.72],[-1,-h*.48],[-w*.3,-2],[-w+1,0]]);
      poly(p[3],[[-w+2,-h*.5],[-w*.5,-h+a+1],[w*.28,-h+1],[w*.45,-h*.77],[-w*.32,-h*.68]]);
      line(p[4],-w*.5,-h+a+1,-1,-h+1);
      poly(p[0],[[w*.32,-h*.45],[w*.38,-h*.72],[w*.65,-h*.25],[w,-1],[w*.45,1],[-w*.28,1]]);
      if(h>12){line(p[0],-w*.34,-h+2,-w*.16,-h*.7);line(p[0],-w*.16,-h*.7,-w*.31,-h*.51);box(p[3],-w*.5,-h*.46,2);box(p[1],-w*.7,-4-b,2)}
      c.restore()
    }
    function beam(x,y,u,v,w){
      const len=Math.hypot(u-x,v-y),a=round(-(v-y)/len*w),b=round((u-x)/len*w);
      for(let i=0;i<=w;i++){
        const dx=a*i/w,dy=b*i/w;
        line(i===0||i===w?ink:i===1?'#cb7952':i===2?'#a4553d':i<w-2?'#733832':'#45212a',x+dx,y+dy,u+dx,v+dy,2)
      }
      for(let i=0;i<len*.2;i++){
        const t=rand(84)/100,r=.3+rand(45)/100,X=x+(u-x)*t+a*r,Y=y+(v-y)*t+b*r;
        line(i%3?'#51202a':'#a45038',X,Y,X+(u-x)*.08,Y+(v-y)*.08)
      }
    }
    function lamp(x,y){
      chain(x,y-9,x,y-5,1);box(ink,x-4,y-5,9,11);box('#975138',x-3,y-4,7,9);
      box('#ff922c',x-2,y-3,5,7);box('#fff4ac',x-1,y-2,3,5);
      for(const h of [-5,4]){box(ink,x-5,y+h,11,2);box('#d68a43',x-4,y+h,8)}
      glow(x,y,22,'#ff670080');glow(x,y,9,'#ffaf3477');box('#fffdd7',x-1,y-2,2,5)
    }
    // A dark contact patch and a narrowing pool of reflected light tie the opening to the dirt.
    oval('#321a22aa',0,0,60,5);
    const base=['#622f29','#c47241'];
    function path(){
      poly('#211320',[[-23,-4],[22,-4],[31,4],[17,6],[-17,5],[-32,3]]);
      for(let i=0;i<5;i++){
        const w=5+i*5,y=-10+3*i;
        box(base[0],-w,y,2*w,2);box(base[1],-w+rand(4),y,w-1);
        box(base[1],w-4,y,3);box(ink,rand(w)-w*.6,y,2)
      }
    }
    // Broken outcrop.
    poly(ink,[[-55,0],[-51,-27],[-33,-54],[-15,-64],[11,-67],[36,-54],[52,-27],[56,0]]);
    both(s=>{
      for(const [x,y,w,h] of [[48,-3,12,27],[40,-21,13,24],[31,-36,15,24],[14,-46,16,22],[31,-8,17,42]]){
        rock(x,y,w,h+rand(7))
      }
    });
    rock(-3,-47,19,24);
    // Braced beams, a receding tunnel bent to the left, and a loaded ore cart.
    poly(black,[[-29,1],[-25,-38],[-13,-48],[14,-47],[27,-37],[30,1]]);
    for(let j=0;j<3;j++){
      const x=-3-j*3,w=21-j*5,h=33-j*8;
      for(const s of [-1,1]){
        box(['#382030','#291827','#1c1422'][j],x+s*w-1,-h,3,h);
        line('#3c2025',x+s*w,-h+8,x+s*(w-7),-h,2)
      }
      box('#4c2830',x-w,-h,w*2+2,2)
    }
    glow(-11,-8,13,'#f061204c');box('#ffbb60',-12,-12,1,3);
    path();
    for(let i=0;i<5;i++){
      const w=4+i*3,x=-10+i*2,y=-11+i*3;
      box('#28141b',x-w-1,y,2*w+2,2);box('#915039',x-w,y,2*w,1)
    }
    for(const s of [-1,1]){
      line(black,-11+3*s,-12,-2+s*14,4,3);line('#9f7971',-11+3*s,-12,-2+s*14,4);
      box('#dfaf7b',-1+s*14,4,2)
    }
    both(s=>{
      beam(31,0,27,-50,7);beam(23,-24,8,-43,5);
      for(const y of [-38,-12]){
        const x=26-y*.07;
        box(ink,x-1,y,12,6);box('#63505c',x,y+1,10,3);box('#ab8b7c',x,y+1,10);
        for(const p of [1,7])box('#f1c491',x+p,y+2,1)
      }
    });
    beam(-36,-51,37,-54,8);
    for(const x of [-30,26]){
      box(ink,x,-55,5,13);box('#6b5051',x+1,-54,3,11);box('#ecc091',x+2,-51,1,2)
    }
    lamp(-19,-30);
    // A small pick leans against the left prop.
    line(ink,-43,-1,-33,-22,3);line('#d88846',-42,-2,-32,-21);
    poly(ink,[[-41,-22],[-35,-25],[-30,-24],[-24,-16],[-33,-20]]);
    line('#d8c9af',-39,-23,-33,-23);line('#928797',-33,-23,-27,-18,2);
    for(const x of [29,45]){oval(ink,x,0,5,5);oval('#805550',x,0,3,3);box('#201624',x-1,-1,3,3);box('#dfab76',x-1,-1)}
    for(let i=0;i<5;i++)rock(25+i*6,-11,6,6+rand(6),blue);
    poly(ink,[[20,-15],[54,-15],[50,-2],[24,-2]]);
    for(let i=0;i<3;i++){box('#804130',22+i,-14+4*i,30-2*i,3);box('#c67743',22+i,-14+4*i,29-2*i)}
    for(const x of [26,44]){box('#39212a',x,-15,4,12);box('#826363',x+1,-14,2,10);box('#f5be81',x+1,-13)}
    glow(-19,-31,26,'#fb6c1833');
    both(s=>{
      for(let i=0;i<9;i++){
        const x=23+rand(35),y=rand(6)-3;
        if(s===1&&x<49)continue;
        if(i%3===0)rock(x,y,4+rand(4),4+rand(3));
        else{box(ink,x,y,4,2);box(stone[3],x,y,2)}
      }
    });
    return canvas
  },
  draw(ctx,x,y,t){
    const sheet=this.sheet??=this.make();
    ctx.drawImage(sheet,x-72,y-96);
    const dot=(k,u,v,w,h)=>{ctx.fillStyle=k;ctx.fillRect(round(x+u),round(y+v),w,h)},round=Math.round;
    for(let i=0;i<14;i++){
      const q=(hash(i)+t*.43)%1,u=Math.sin(i*6.7+q*2)*16;
      ctx.globalAlpha=Math.sin(q*Math.PI)*.85;
      dot('#ffbc67',u,-q*23-2,1,i%3?1:2)
    }
    ctx.globalAlpha=1;
  }
};
