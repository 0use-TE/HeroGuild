// 向上逃生: the tomb comes down, black smoke rises after the hero. Nothing here but running, jumping and dashing; to be caught costs the stretch, never a life.
const Climb={
  H:1920,BASE:[1846,1262,622],SPEED:[21,25,29],NAMES:['墓宫','断裂的墓墙','旧矿井'],TOP:66,
  /** the same way up every time: [x, y, width, crumbles] */
  way(){if(this.path)return this.path;let q=7;const r=()=>(q=(q*16807)%2147483647)/2147483647,L=[];
    for(let s=0;s<3;s++){L.push({x:42,y:this.BASE[s],w:236,s,wide:true});const end=s<2?this.BASE[s+1]:this.TOP;let y=this.BASE[s],x=s===1?210:90,d=s===1?-1:1;
      const step=[39,41,43][s],n=Math.ceil((y-end)/step),h=(y-end)/n;for(let i=1;i<n;i++){y-=h;const go=[44,52,58][s]+r()*[12,14,16][s];if(x+d*go>250||x+d*go<70)d=-d;else if(r()<.25)d=-d;if(x+d*go>250||x+d*go<70)d=-d;x+=d*go;L.push({x:Math.round(x-24),y:Math.round(y),w:48,s,weak:s===1&&i%2===0})}}
    L.push({x:62,y:this.TOP,w:196,s:2,wide:true,last:true});return this.path=L},
  start(){Tomb.stage(320,this.H,1912);this.all=this.way().map(p=>({...p}));Object.assign(this,{s:0,fails:0,t:0,won:0,secs:0});Game.phase='tomb';this.from(0);this.lift=0;Object.assign(P,{x:160,y:1900});cam.floor=1900;cam.y=this.H-VH;Sound.play('boss');UI.banner('向上跑','别让黑气追上',true)},
  from(s){for(const p of this.all){p.gone=0;p.on=0}W.plats=[...this.all];const y=this.BASE[s];Game.enter(160);Object.assign(P,{x:160,y,on:null});cam.floor=y;cam.y=clamp(y-112,0,this.H-VH);this.line=y+104;this.hold=s||this.fails?1.4:3;this.s=s},
  step(dt){if(P.dead)return;this.t+=dt;P.hp=Math.max(1,P.hp);P.x=clamp(P.x,46,274);
    if(this.won){P.inv=1;if((this.won+=dt)>4)Tomb.end();return}this.secs+=dt;
    // his last strength: the hand carries him to the first ledge
    if(this.lift<1){this.lift=Math.min(1,this.lift+dt/1.5);const u=this.lift,q=u*u*(3-2*u);P.y=lerp(1900,this.BASE[0],q);P.vy=0;P.x=160;P.on='ground';cam.floor=P.y;if(u===1)Sound.fx('rumble')}
    for(const p of this.all){if(p.weak&&!p.gone){if(P.on===p&&!p.on){p.on=.001;Sound.fx('crack')}if(p.on){p.on+=dt;if(p.on>.95){p.gone=.001;W.plats=W.plats.filter(q=>q!==p);if(P.on===p)P.on=null;spark(p.x+24,p.y+5,14,['#64618a','#332d4e','#8482a4'],90,.6,380,2);Sound.fx('door')}}}else if(p.gone&&(p.gone+=dt)>2.4){p.gone=0;p.on=0;W.plats.push(p)}}
    for(let s=2;s>this.s;s--)if(P.on&&P.y<=this.BASE[s]+1){this.s=s;this.fails=0;UI.toast(this.NAMES[s]);Sound.fx('rumble')}
    if((this.hold-=dt)<0){const gap=this.line-P.y,v=this.SPEED[this.s]*(this.fails>=3?.85:1);this.line-=v*(gap>74?2.6:1)*dt}
    if(P.y>this.line+3&&this.lift===1){this.fails++;Sound.fx('hurt');Sound.fx('soul');UI.fade();UI.toast(this.fails===3?'黑气慢了一点':'从这一段再来');this.from(this.s);return}
    if(P.on&&P.y<=this.TOP+1){this.won=.001;this.line=Math.max(this.line,150);Sound.play('calm');for(const s of['win','boom','door'])Sound.fx(s);shake(8);UI.banner('第二章　沉眠墓宫　完','黑气飘进外面的森林，起雾了')}},
  draw(){const t=W.t,y0=cam.y-20,y1=cam.y+200;g.drawImage(IMG.cl_2,0,0);g.drawImage(IMG.cl_1,0,640);g.drawImage(IMG.cl_0,0,1280);if(y0<100)g.drawImage(IMG.cl_out,0,0);
    if(this.lift<1||this.line>1700){const y=Math.round(this.lift<1?P.y:this.BASE[0]+6);Tomb.cell('gi_hand',120,104,2,160-76,y-26,5)}
    const goal=this.all.filter(p=>p.y<P.y-6&&!p.gone).reduce((a,p)=>!a||p.y>a.y?p:a,null);
    for(const p of this.all){if(p.y<y0||p.y>y1||p.gone)continue;const f=p.s===2?2:p.weak?1:0,j=p.on?Math.round(Math.sin(t*60)):0;if(p.wide)for(let x=p.x;x<p.x+p.w;x+=46)g.drawImage(IMG.cl_slab,(p.s===2?2:0)*48,0,Math.min(48,p.x+p.w-x+1),12,x-1,p.y-1,Math.min(48,p.x+p.w-x+1),12);else Tomb.cell('cl_slab',48,12,f,p.x+j,p.y-1,3);if(p===goal){g.fillStyle=(t*4|0)%2?'#fff4b8':'#ffc850';g.fillRect(p.x,p.y-1,p.w,2)}}},
  /** in front of him: the smoke and the hands of loose bones in it */
  front(){const t=W.t,Y=Math.round(this.line);if(Y>cam.y+230)return;for(let i=0;i<5;i++){const x=20+i*62+Math.sin(t*.9+i*2)*12,u=(Math.sin(t*1.7+i*1.9)+1)/2;Tomb.cell('cl_claw',72,96,Math.min(2,u*3|0),x-36,Y-12+Math.round((1-u)*26),3)}
    const s=Math.round(t*22)%320;g.drawImage(IMG.cl_smoke,-s,Y-6);g.drawImage(IMG.cl_smoke,320-s,Y-6);g.fillStyle='#0a0612';g.fillRect(0,Y+110,320,300)},
  status(){return`<strong class="cryptTask">向上逃生　·　${this.NAMES[this.s]}　${Math.max(0,Math.round((P.y-this.TOP)/16))} 米</strong>`}
};
