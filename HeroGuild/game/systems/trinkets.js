// Trinkets that answer something he does. The plain numbers are added up in player.js (statsOf); what sits inside another rule (burning, freezing, a shield) is asked for there with ST.has(id).
// Fire: tongues that run together. A tongue is [x, foot, size, seed, how far it has sunk]; every shape of all of them is laid down before the next smaller one, so many make one body
const Fire={CELL:{s:[16,20],m:[22,34],l:[28,48]},COL:['#ffc568','#ed984b','#d95e38'],
  draw(L,t){for(let k=0;k<5;k++)for(const[x,y,s,q,low=0]of L){const[w,h]=this.CELL[s],c=Math.round(h-low);if(c>1)g.drawImage(IMG['fx_fire_'+s],((t*13+q*3|0)%8+(q&1)*8)*w,k*h,w,c,Math.round(x-w/2),Math.round(y)-c,w,c)}},
  /** what a tongue looks like at its age: it leaps up, burns, and sinks */
  grow(age,life,big){const s=age<.05?'s':age<.1||!big?'m':'l',h=this.CELL[s][1];return[s,Math.max(0,age-life+.5)/.5*h]},
  /** Attach small tongues to the torso. Ground fires use draw() separately. */
  on(e,front){
    const [l,top,r,bottom]=e.d.body,h=bottom-top,w=r-l;
    const x=e.x+(l+r)/2,y=e.y+top,fade=Math.min(1,e.burn/.35);
    const phase=(W.t*13|0),size=clamp(Math.round(h*.68),8,26);
    // Offsets are fractions of the body box, including when airborne.
    const points=front?[[-.26,.76,.93],[.22,.87,.73],[.34,.58,.54]]:[[-.33,.57,1.45],[.28,.55,1.32]];
    g.save();g.globalAlpha*=fade;
    for(const [i,[dx,dy,k]] of points.entries()){
      const H=Math.round(size*k),W0=Math.round(H*.8),frame=(phase+i*3)%8+(i%2)*8;
      const X=Math.round(x+dx*w-W0/2),Y=Math.round(y+h*dy)-H;
      for(let j=0;j<5;j++)g.drawImage(IMG.fx_fire_s,16*frame,20*j,16,20,X,Y,W0,H)
    }
    g.restore()
  },
  /** goes up all at once */
  burst(x,y,n=5,gap=11){const L=[...Array(n)].map((_,i)=>[x+(i-(n-1)/2)*gap,(i+.3)*7|0,Math.abs(i-(n-1)/2)*.045]);W.zones.push({t:0,life:.62,x,step(){},draw(z){Fire.draw(L.filter(q=>z.t>q[2]).map(([X,q,o],i)=>{const[s,low]=Fire.grow(z.t-o,.6-o,i>0&&i<n-1);return[X,under(X,y-4)+1,s,q,low]}),z.t)}},{t:0,life:.4,glow:'w',x,y:y-12});spark(x,y-10,18,this.COL,130,.5,60,2)}};
/** the burning trail behind a dash: one wall of fire behind the fighters and a low row in front of them. It takes a dash that starts on the ground (a low step down on the way does not matter); one through the air burns nothing */
function fireTrail(){if(!P.on)return;const D=[],hit=new Map,life=1.5,wall=(z,front)=>Fire.draw(D.filter((_,i)=>!front||i%2).map(([x,y,b],i)=>{const[s,low]=Fire.grow(z.t-b,life-b*.6,i%3===1);return front?[x+3,y+3,'s',i*5+2,Math.max(low,z.t-b<.06?13:8)]:[x,y+1,s,i*3+(i>>1),low]}),z.t);
  W.zones.push({t:0,life,back:true,step(z){const y=under(P.x,P.y);if(z.t<.24&&P.dash&&y-P.y<20&&(!D.length||Math.abs(D.at(-1)[0]-P.x)>7)){D.push([P.x,y,z.t]);if(D.length%3===1)W.zones.push({t:0,life:1.3,glow:'w',x:P.x,y:y-9});spark(P.x,y-8,3,Fire.COL,60,.45,-60)}
    if(D.length&&Math.random()<.22){const[x,y]=pick(D);spark(x,y-14,1,Fire.COL,18,.5,-70)}
    for(const f of W.foes)if(f.hp>0&&z.t-(hit.get(f)??-9)>.6&&z.t<life-.2&&D.some(([x,y])=>Math.abs(f.x-x)<f.d.body[2]+4&&f.y>y-22&&f.y<y+6)){hit.set(f,z.t);Feel.still=true;hurtFoe(f,3*ST.count('phoenix'),{by:'left',fire:true});Feel.still=false;spark(f.x,f.y-9,6,Fire.COL,90,.35,-30)}},draw(z){wall(z)}},
    {t:0,life,step(){},draw(z){wall(z,true)}})}
const Charm={
  /** three knives, one after another out of the dash. Each looks for somebody of its own; with nobody there they fan out */
  knives(copy=0){const dir=P.dir,L=W.foes.filter(f=>f.hp>0&&!f.gone&&(f.x-P.x)*dir>4&&(f.x-P.x)*dir<205&&Math.abs(f.y-P.y)<80).sort((a,b)=>(a.x-b.x)*dir).slice(0,3);
    [0,1,2].forEach(i=>W.zones.push({t:-.03-i*.055-copy*.16,life:.75,step(z,dt){if(z.t<0)return;if(!z.v){const f=L.length?L[i%L.length]:null;z.x=P.x+dir*13;z.y=P.y-9-i;z.ox=z.x;const a=(i-1)*.15;z.v=[Math.cos(a)*470*dir,Math.sin(a)*470];z.g=0;if(f&&f.hp>0){const[hx,hy]=heart(f),dx=Math.max(14,(hx-z.x)*dir),dy=hy+(L.length<3?(i-1)*4:0)-z.y,over=L.indexOf(f)*13,T=dx/430;z.f=f;z.dz=f.dz;z.g=8*over/T/T;z.v=[430*dir,dy/T-z.g*T/2]}z.k=powerUp();z.from=z.x;Sound.fx('swing')}
        z.v[1]+=(z.g||(z.t>.3?700:0))*dt;if(z.f&&(z.f.hp<=0||(z.x-z.f.x)*dir>16))z.f=null;z.x+=z.v[0]*dt;z.y+=z.v[1]*dt;z.ox=z.x;const f=caught([z.x-6,z.y-4,z.x+6,z.y+4]).filter(e=>!z.f||e===z.f)[0];
        if(f){z.t=9;Charm.stab(f,z.x,z.y,Math.atan2(z.v[1],z.v[0]),dir,5*z.k)}else if(z.y>=under(z.x,z.y-6)-2||z.x<4||z.x>W.w-4){z.t=9;Sound.fx('door');Charm.spin(z.x,z.y-3,-dir,Math.atan2(z.v[1],z.v[0]),z.dz)}},
      draw(z){if(!z.v)return;const a=Math.atan2(z.v[1],z.v[0]),c=Math.cos(a),n=Math.sin(a),far=Math.min(46,Math.abs(z.x-z.from));for(let j=8;j<far;j++){const w=j<18?3:j<30?2:1;g.fillStyle=j<16?'#ffffff':j<30?'#add8ef':'#54a5f4';g.globalAlpha=j<30?.9:.55;g.fillRect(Math.round(z.x-c*j),Math.round(z.y-n*j-(w>>1)),1,w)}g.globalAlpha=1;Charm.steel('fx_knife',z.x,z.y,a)}}))},
  steel(k,x,y,a){const i=((Math.round(a/6.2832*24)%24)+24)%24;g.drawImage(IMG[k],i*26,0,26,26,Math.round(x)-13,Math.round(y)-13,26,26)},
  /** it goes in and stays there, moving with him, until it works loose */
  stab(f,x,y,a,dir,dmg){const b=f.d.body,r=f.d.boss?12:4,n=(f.stuck=f.stuck>W.t-.8?f.stuck+.0001:W.t,f.pins=f.stuck===W.t?0:(f.pins||0)+1),o=[clamp(x-f.x,-r,r)*.4-dir*4,clamp(y-f.y+[0,-5,4][n%3],b[1]+4,-4)];Feel.still=true;hurtFoe(f,dmg,{kb:30,dir,by:'left'});Feel.still=false;Game.stop=Math.max(Game.stop,.025);Sound.fx('slash');gash(f.x+o[0]+dir*5,f.y+o[1],15,a+dir*(.9+rnd(-.25,.25)),2.4);spark(f.x+o[0]+dir*6,f.y+o[1],6,['#ffffff','#add8ef'],130,.22);
    W.zones.push({t:0,life:9,dz:f.dz,step(z){z.x=z.ox=f.x+o[0];z.y=f.y+o[1];z.dz=f.dz;if(f.hp<=0||z.t>.8){z.t=99;Charm.spin(z.x,z.y,-dir,a,f.dz)}},draw(z){const q=z.t<.16?(z.t*50|0)%2:0;Charm.steel('fx_knifein',f.x+o[0]-dir*q,f.y+o[1],a+[0,.3,-.3][n%3]*dir)}})},
  /** loose, turning over, and gone when it reaches the ground */
  spin(x,y,d,a,dz){const v=[d*rnd(35,60),-rnd(130,165)];W.zones.push({t:0,life:.9,dz,step(z,dt){v[1]+=560*dt;x+=v[0]*dt;y+=v[1]*dt;a+=d*15*dt;z.ox=x;if(v[1]>0&&y>=under(x,y-6)-3){z.t=9;spark(x,y,3,'#add8ef',50,.2)}},draw(){Charm.steel('fx_knife',x,y,a)}})},
  /** every eighth blow that lands. Blows that come by the dozen count for a third */
  thunder(e,by){if((P.bolts=(P.bolts||0)+(by===MARK?1/3:1))<7.99)return;P.bolts=0;this.bolt(e)},
  bolt(f,dmg=20*ST.count('thunder')){const top=Math.round(cam.y)-4,P0=[];let y=top,x=f.x+rnd(-14,14);while(y<f.y-6){P0.push([x,y]);y+=rnd(9,16);x+=clamp(f.x-x,-9,9)+rnd(-7,7)}P0.push([f.x,f.y-4]);Sound.fx('crack');Sound.fx('boom');shake(4);W.zones.push({t:0,life:.3,glow:'c',x:f.x,y:f.y-10,dz:f.dz,ox:f.x,step(z){if(!z.d){z.d=1;for(const q of[...W.foes])if(q.hp>0&&Math.abs(q.x-f.x)<24&&Math.abs(q.y-f.y)<40&&!View.off(f,q,24))hurtFoe(q,dmg*powerUp(),{kb:60,dir:sign(q.x-f.x),by:'left',brk:6})}},
    draw(z){if((z.t*40|0)%3===2)return;for(const[c,w]of[['#54a5f4',5],['#add8ef',3],['#ffffff',1]]){g.fillStyle=c;for(let i=1;i<P0.length;i++){const[a,b]=P0[i-1],[m,n]=P0[i];for(let j=b|0;j<n;j++)g.fillRect(Math.round(lerp(a,m,(j-b)/(n-b)))-(w>>1),j,w,1)}}}})},
  /** changing over, the lid flies open */
  jack(copy=0){Sound.fx('coin');for(const i of[-1,0,1]){const b={x:P.x,y:P.y-14,vx:i*62+P.dir*18+(copy%2?1:-1)*Math.ceil(copy/2)*22,vy:-215-copy*9-(i?0:35)};W.zones.push({t:0,life:2.4,step(z,dt){b.vy+=520*dt;b.x=clamp(b.x+b.vx*dt,5,W.w-5);b.y+=b.vy*dt;z.ox=b.x;if(b.vy>0&&(b.y>=under(b.x,b.y-3)-3||caught([b.x-6,b.y-6,b.x+6,b.y+6]).length)){z.t=9;Sound.fx('boom');shake(3);spark(b.x,b.y-4,22,['#fff2b8','#ffc850','#c89cf4','#8c5cd0'],150,.4,90,2);Relic.show('fx_pop',8,b.x,b.y-4,50,{front:true,ay:34});blast(b.x,b.y-4,30,16*powerUp(),{kb:150,brk:8,fire:true})}},
      draw(z){cell('fx_jester',4,(z.t*12+i+1)%4,b.x,b.y-2)}})}},
  /** a tooth for everyone he brings down */
  tooth(){const h=P.hunt;P.hunt={n:Math.min(4*ST.count('soul'),(h&&h.t>0?h.n:0)+ST.count('soul')),t:5};number(P.x,P.y-30,'+'+P.hunt.n*6,'#ffb070');spark(P.x,P.y-10,8,['#ffc850','#f07060'],70,.35,-40)},
  /** badly hurt, a small one falls to any blow */
  axe(e){if(e.hp>0&&!e.d.boss&&!e.d.dummy&&e.hp<e.max*(1-.8**ST.count('axe'))){Feel.play('fxb_burst',e.x,e.y-9,P.dir,40);number(e.x,e.y-30,'!','#ff8c70',2);return true}return false}};
