// One continuous shaft ending in a vaulted mine. Generated once at native resolution.
const Mine={
  depth:520,
  build(){
    if(this.wall)return;
    // The finale can be previewed before the arena is loaded.
    const w=DATA.rooms.goblin.w+64,h=this.depth;
    const canvas=height=>{const c=document.createElement('canvas');c.width=w;c.height=height;return c};
    this.wall=canvas(h);this.floor=canvas(104);
    let a=this.wall.getContext('2d'),seed=74021;
    const rnd=n=>(seed=seed*16807%2147483647)%n;
    const r=(x,y,b,d,c)=>{a.fillStyle=c;a.fillRect(Math.round(x),Math.round(y),b,d)};
    const line=(x,y,u,v,c,b=1)=>{
      const n=Math.max(1,Math.abs(x-u),Math.abs(y-v));
      for(let i=0;i<=n;i++)r(lerp(x,u,i/n),lerp(y,v,i/n),b,b,c);
    };
    const glow=(x,y,k,c)=>{
      const q=a.createRadialGradient(x,y,0,x,y,k);
      q.addColorStop(0,c);q.addColorStop(1,c.slice(0,7)+'00');
      a.fillStyle=q;a.fillRect(x-k,y-k,2*k,2*k);
    };
    const plank=(x,y,l,d)=>{
      r(x-1,y-1,l+2,d+2,'#100f21');r(x,y,l,d,'#553441');
      r(x,y,l,1,'#9c5750');r(x,y+1,l,1,'#75454c');r(x,y+d-2,l,2,'#2e2136');
      for(let i=0;i<l/3;i++)r(x+rnd(l-7),y+1+rnd(d-3),rnd(7)+1,1,'#31193480');
      for(let i=4;i<l;i+=41){r(x+i,y,3,d,'#242036');r(x+i+1,y+2,1,1,'#b58e74')}
    };
    const chain=(x,y,n)=>{
      for(let j=y;j<y+n;j+=6){
        r(x-2,j,5,5,'#0e0d20');r(x-1,j+1,3,3,'#463952');r(x,j+1,1,3,'#130e23');
        r(x-1,j+3,3,4,'#100d1c');r(x,j+3,1,3,'#625267');
      }
    };
    const lantern=(x,y)=>{
      glow(x,y,39,'#ff642984');glow(x,y,17,'#ff9c38aa');
      r(x-4,y-6,9,12,'#261528');r(x-6,y-6,13,2,'#9d5541');
      r(x-3,y-4,7,8,'#ff892b');r(x-2,y-3,5,6,'#ffe98d');r(x-1,y-2,3,4,'#fffbd2');
      for(const j of [-2,2])r(x+j,y-4,1,8,'#b24d27');
      r(x-5,y+4,11,2,'#582b32');r(x-4,y+4,9,1,'#ec9444');
    };
    const crystal=(x,y,len,tilt)=>{
      const w=Math.max(2,len/5|0);
      for(let j=0;j<len;j++){
        const b=Math.min(w,1+((len-j)*.49|0)),u=x+Math.round(j*tilt/len);
        r(u-b-1,y-j,2*b+2,1,'#161a36');r(u-b,y-j,b,1,'#368db1');r(u,y-j,b,1,'#324672');
        r(u-b,y-j,1,1,'#68d9dd');if(j>len*.6)r(u-1,y-j,1,1,'#adfff1');
      }
      glow(x+tilt,y-len,15,'#50dbea47');
    };
    // Old supports and exposed veins in the walls of the shaft.
    r(0,0,w,h,'#111127');
    for(let y=0;y<h-130;y+=11){
      for(let x=-rnd(20);x<w;){
        const b=13+rnd(23),d=7+rnd(6);
        r(x,y,b-1,d,['#211932','#292039','#1d1930','#30213a'][rnd(4)]);
        r(x+1,y,b-3,1,'#46314a');r(x+3,y+2,rnd(b-4),1,'#392643');
        x+=b;
      }
    }
    for(let x=31;x<w;x+=79){
      r(x-6,0,12,364,'#17101f');r(x-4,0,3,364,'#49293a');
      chain(x+12,rnd(48),260+rnd(52));
    }
    for(let y=36;y<355;y+=89){
      for(let x=-25;x<w;x+=86)line(x,y,x+34,y-32,'#281832',7);
      plank(0,y,w,8);
      for(let x=58+(y%2)*69;x<w;x+=147){chain(x,y+8,18);lantern(x,y+29)}
    }
    // Deep blue skylight, distant ridges and an abandoned trestle.
    const roof=h-181;
    r(0,roof,w,181,'#101125');glow(w/2,h-73,159,'#346b8a');
    for(let k=0;k<2;k++){
      for(let x=-10;x<w;x+=6+rnd(19)){
        const height=16+rnd(58),b=10+rnd(16);
        for(let j=0;j<height;j++){
          const dx=Math.floor(j*b/height*.45);
          r(x+dx,h-j,b-2*dx,1,k?'#15192f':'#1d3450');
        }
      }
    }
    for(let x=0;x<w;x+=19){
      const y=h-63+Math.round(7*Math.cos(x*.024));
      r(x,y-9,2,9,'#12152a');r(x,y,20,3,'#111429');
      line(x,y-7,x+19,h-70+Math.round(7*Math.cos((x+19)*.024)),'#1c1c30');
      if(x%38===0){r(x,y,4,75,'#101427');line(x,y+20,x+19,y,'#11162b',2)}
    }
    // Jagged roof and side buttresses frame the playable floor.
    for(let x=0;x<w;x++){
      const q=Math.abs(x-w/2)/(w/2),d=Math.floor(22+q*q*88+8*Math.sin(x*.1)+rnd(4));
      r(x,roof,1,d,'#17152a');r(x,roof,1,d-8,'#0e0c1d');
      if(x%9===0){
        const b=4+rnd(9),len=10+rnd(36);
        for(let j=0;j<len;j++)r(x,roof+d-5+j,Math.ceil(b*(1-j/len)),1,'#101021');
      }
    }
    for(const x of [48,146,372,468]){
      const side=x<w/2?1:-1;
      r(x-10,h-113,20,113,'#0c0d1b');r(x-7,h-110,14,110,'#342036');
      r(x-4,h-110,3,110,'#522d3d');r(x+6*side,h-110,2,110,'#81504a');
      for(let j=0;j<25;j++)r(x-5+rnd(10),h-100+rnd(92),1,7,'#160f2488');
      line(x-3,h-65,x+side*35-3,h-102,'#100e20',7);
      line(x-2,h-65,x+side*35-2,h-102,'#5e3742',3);
      plank(x-40,h-104,80,9);plank(x-12,h-39,24,7);
      chain(x+side*19,h-96,40);lantern(x+side*19,h-51);
    }
    for(const x of [103,204,315,414])chain(x,roof,45+rnd(48));
    for(let x=0;x<w;x+=6){
      const d=3+rnd(13);
      r(x,h-d,9,d,'#131124');r(x,h-d,8,2,'#34304c');
    }
    for(const x of [66,119,190,332,402,457]){
      for(const j of [-1,1,0])crystal(x+j*6,h-5,12+rnd(9)+(j===0?12:0),j*8+2);
      r(x-15,h-5,30,5,'#151225');
    }
    // The bottom of the shaft becomes the arena. Stone courses widen toward the camera.
    a=this.floor.getContext('2d');r(0,0,w,104,'#111023');
    for(let y=0;y<68;){
      const d=6+Math.floor(y/13);
      for(let x=-rnd(27);x<w;){
        const b=17+rnd(20)+Math.floor(y/6);
        r(x,y,b-1,d-1,['#393448','#413951','#38374f','#363145','#42374b'][rnd(5)]);
        r(x+1,y,b-3,1,'#59516a');r(x,y+1,1,d-3,'#4c475d');
        r(x+2,y+d-2,b-3,1,'#27243a');
        for(let j=0;j<5;j++)r(x+1+rnd(b-5),y+1+rnd(d-2),1+rnd(4),1,'#241b333f');
        x+=b;
      }
      y+=d;
    }
    for(const x of [67,165,353,449])glow(x,0,58,'#f297462b');
    for(let x=0;x<w;x+=10){
      const d=9+rnd(21);
      r(x,69,9,d,'#242035');r(x,69,2,d-2,'#362e44');
    }
    r(0,68,w,2,'#100e21');r(0,67,w,1,'#64617c');
  },
  // Ground and background share the same origin on the last falling frame.
  get active(){return View.active&&W.room==='goblin'&&(Game.boss?.court||Game.phase==='won')},
  shift(x,z,cx){return (x-cx-VW/2)*(View.scale(z)-1)*View.k},
  room(){
    g.save();g.translate(-cam.x,-cam.y);g.nudge(-cam.fx,-cam.fy);
    this.paint(g,cam.x+cam.fx,cam.y,W.t)
  },
  paint(g,cx,cy,t){
    const G=W.ground[0][2],x=Math.round(this.shift(W.w/2,0,cx))-32,y=G-Math.round(View.lift*View.k);
    g.drawImage(this.wall,x,y-this.depth);
    for(let i=0;i<16;i++){
      const u=(i*.618+t*.095)%1;
      g.fillStyle=i%3?'#75daee':'#ffe598';g.globalAlpha=Math.sin(u*Math.PI)*.62;
      g.fillRect(108+i*17+Math.round(6*Math.sin(i+t)),y-4-Math.round(76*u),1,1);
    }
    g.globalAlpha=1;
    for(let i=0;i<Math.min(this.floor.height,cy+VH-y+1);i++){
      const shift=Math.round(this.shift(W.w/2,Math.min(i,68),cx));
      g.drawImage(this.floor,0,i,this.floor.width,1,shift-32,y+i,this.floor.width,1);
    }
  }
};
