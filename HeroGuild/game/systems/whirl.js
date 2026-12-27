// The same blade draws the orbit, winds back, then sweeps across the near side.
// Frames are cached in local pixel coordinates. Facing is applied at draw time.
const Whirl=(()=>{
  const cache=new Map(),pi=Math.PI,round=Math.round;
  function draw(p){
    const a=p.act,w=a.wind,dt=msOf(a.def)[a.i]/1000;
    let part='spin',t=clamp(a.t/dt,0,1);
    if(!w)t=(a.def.frames[a.i]+t)/a.def.loop;
    else if(a.i===w.at)part='coil';
    else if(!w.hit){part='swing';if(a.i!==w.at+1)t=1}
    else part='rest';
    const count={spin:24,coil:16,swing:6,rest:8}[part];
    const i=round(t*count),power=part==='spin'?0:round(a.u*2)/2;
    const reach=w?.outer||0,key=[part,i,power,reach].join('/');
    if(!cache.has(key))cache.set(key,paint(part,i/count,power,reach));
    g.save();g.translate(Math.round(p.x),Math.round(p.y));g.scale(p.dir,1);
    g.drawImage(cache.get(key),-48,-34);
    g.restore();
  }
  function paint(part,t,power,reach){
    const sheet=document.createElement('canvas');sheet.width=Math.max(96,48+reach+4);sheet.height=40;
    const c=sheet.getContext('2d');c.imageSmoothingEnabled=false;c.translate(48,34);
    const ink='#100f19',steel='#607581',silver='#c5d0d5',dark='#29323e';
    function dot(x,y,color,w=1,h=1){c.fillStyle=color;c.fillRect(round(x),round(y),w,h)}
    function line(x,y,X,Y,color,r=0){
      const n=Math.max(1,Math.ceil(Math.max(Math.abs(X-x),Math.abs(Y-y))));
      for(let j=0;j<=n;j++)dot(lerp(x,X,j/n)-r,lerp(y,Y,j/n)-r,color,r*2+1,r*2+1);
    }
    const spin=part==='spin',coil=part==='coil',swing=part==='swing',rest=part==='rest';
    const load=spin?0:coil?1-(1-t)**2:1;
    const cut=swing?t*t*(3-2*t):rest?1:0,settle=rest?t*t:0;
    const angle=spin?(t-.75)*2*pi-.65:coil?-.65*(1-load):pi*cut+.22*settle;
    const side=-Math.cos(angle),z=Math.sin(angle);
    const hip=round(spin?side:lerp(-2*load,3,cut)*(1-settle));
    const lean=round(hip+(spin?side:lerp(-1,2,cut)*(1-settle)));
    const drop=round(spin?Math.abs(z):load*(2-settle)-Math.sin(pi*cut));
    const shoulder=-9+drop;
    const hx=round(lean+side*5),hy=round(shoulder+z*2);
    const tipX=round(hx+14*side),tipY=round(hy+z*3-load*(2+cut)+settle*7);
    // A low oval in perspective. Only its near half crosses in front of the armour.
    function orbit(near){
      const fade=coil?Math.max(0,1-t*1.65):1;
      if(!fade)return;
      for(let j=0;j<132;j++){
        const q=j/132,a=angle-(1-q)*4.25*fade,s=Math.sin(a),x=-Math.cos(a);
        if((s>=0)!==near)continue;
        const width=(1+7*q*q)*fade;
        for(let v=0;v<width;v++){
          const color=v<1?'#337a86':v<width*.66?'#f4fff9':'#89e2d4';
          dot(x*(31-v),-10+s*(9-v*.41),color,2,2);
        }
        if(q>.38&&q<.8)dot(x*33,-10+s*10,'#caffef');
      }
    }
    if(spin||coil)orbit(false);
    // Pivot on the near boot while the other crosses behind the body.
    for(const d of [-1,1]){
      const foot=spin?round(d*4*side):round(d*(3+load*(2-settle))+(d>0?2*cut*(1-settle):0));
      const y=spin&&z*d<-.45?-3:-2;
      const knee=round((hip+foot)*.5+d*(1+drop));
      line(hip,-5,knee,-3,ink,2);line(knee,-3,foot,y,ink,1);
      line(hip,-5,knee,-3,d>0?'#9a4141':'#672020',1);
      dot(foot-1,y,ink,4,2);dot(foot,y,'#7e5843',2);
    }
    // Back arm, red surcoat and belt.
    const elbow=lean-5*side;
    line(lean,shoulder,elbow,shoulder+2,ink,2);
    line(lean,shoulder,elbow,shoulder+2,steel,1);
    line(lean,shoulder,hip,-6,ink,3);
    line(lean,shoulder,hip,-6,'#813132',2);
    dot(hip-3,-5,'#562b1c',7,2);dot(hip+1,-5,'#d9a55c',2);
    // Helmet pixels from the soldier's attack sheet, independent of the sword.
    const head=lean+(spin?round(side):1);
    c.save();c.translate(head,shoulder-11);
    if(spin&&side<0)c.scale(-1,1);
    c.drawImage(IMG.soldier_attack01,45,39,11,11,-5,0,11,11);
    if(spin&&z<-.5){dot(-3,6,'#425c6b',8,4);dot(-2,7,steel,6,2);dot(-2,9,dark,6)}
    c.restore();
    line(lean-1,shoulder+1,hx,hy,ink,2);
    line(lean-1,shoulder+1,hx,hy,steel,1);
    dot(lean-2,shoulder,silver,3);
    // Steel, with a single glint travelling from guard to tip as the pose loads.
    line(hx,hy,tipX,tipY,ink,1);
    line(hx,hy,tipX,tipY,steel);
    line(hx,hy-1,tipX,tipY-1,silver);
    if(coil){
      const x=lerp(hx,tipX,load),y=lerp(hy,tipY,load)-1;
      const r=round(1+4*load**4);
      line(hx,hy-1,x,y,'#94f8e2');dot(x-r,y,'#ffffff',2*r+1);dot(x,y-r,'#ffffff',1,2*r+1);
      for(let j=0;j<5;j++){
        const a=j*1.26,q=(1-t)*18;
        dot(x+q*Math.cos(a),y+q*.5*Math.sin(a),'#a5ffec',2);
      }
    }
    dot(hx-1,hy-2,ink,3,5);dot(hx,hy-1,'#dc9945',1,3);
    if(spin||coil)orbit(true);
    if(swing||rest){
      // Grow from the rear tip through the foreground. During recovery only
      // the width and opacity decay, so the cut cannot become a projectile.
      const fade=rest?1-t:1;
      const start=-22,end=round(lerp(start,reach,cut));
      const path=q=>round(-10-5*q+6*4*q*(1-q));
      c.globalAlpha=Math.min(1,fade*1.65);
      for(let x=start;x<=end;x++){
        const q=(x-start)/(reach-start),y=path(q);
        const trailing=clamp((cut-q)*1.35,0,1);
        if(trailing>.98||fade<.04)continue;
        const width=Math.sin(pi*q)*Math.sqrt(1-trailing);
        const w=round(width*(4+2*power)*fade);
        if(w>0)dot(x,y-w-1,'#297680',1,w+2);
        dot(x,y-w,'#55e3c6',1,w+1);
        dot(x,y-Math.ceil(w*.55),'#f8ffff',1,Math.ceil(w*.55)+1);
        if(q>.32&&q<.86&&fade>.4)dot(x,y+2,'#bffff4');
      }
      if(swing&&t<1){
        line(hx,hy,end,path(cut),'#aeffea');
        line(hx,hy-1,end,path(cut)-1,'#ffffff');
      }
    }
    return sheet;
  }
  return {draw};
})();
