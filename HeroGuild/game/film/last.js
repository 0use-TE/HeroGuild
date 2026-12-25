// Reuse the combat renderer and its depth projection for the whole shot.
function mineEnd(t){
  const pan=ease(at(t,0,1.15)),home=ease(at(t,2.6,5.3)),king=Passage.king;
  const follow=clamp((king.x+Passage.x)/2-160,0,W.w-320);
  const cx=Math.round(lerp(lerp(Passage.startX,follow,pan),Passage.endX,home)),cy=W.h-VH;
  const floor=W.ground[0][2]-View.lift-cy;
  const project=(x,z)=>Math.round(x+Mine.shift(x,z,cx)-cx);
  const gate=project(Passage.x,0),G=floor+king.z,hx=project(P.x,P.dz),
    hy=floor+P.dz+(Passage.heroY-P.y)*(1-at(t,0,.45)**2),
    kx=project(king.x,king.z),fall=at(t,.14,.85),crack=at(t,1.1,1.65),open=ease(at(t,3.78,4.8));
  const [dx,dy]=shake(t,3.6,1.5,2);
  g.save();g.translate(dx,dy);
  g.save();g.translate(-cx,-cy);Mine.paint(g,cx,cy,W.t+t);g.restore();
  if(open>0){
    // The rock face breaks outwards from the point where the smoke struck.
    g.save();g.beginPath();
    for(let i=-72;i<72;i+=3){
      const h=Math.max(0,open*156-Math.abs(i)*.92-7*hash(i));
      g.rect(gate+i,floor-28-h,3,h*2)
    }
    g.clip();OldMine.draw(g,gate,floor,t);g.restore()
  }
  // Crown falls, strikes the ground and splits. The defeated king dissolves.
  if(t<2.55){
    const alpha=1-ease(at(t,1.6,2.55));
    g.globalAlpha=alpha;
    shadow(kx,G,14);
    const sheet='gking2_death';
    beast(sheet,Math.floor(3*fall),kx,G-lift(sheet),king.flip);
    g.globalAlpha=1;
    if(t>1.55)for(let i=0;i<32;i++){
      const u=at(t,1.55+hash(i)*.45,2.52);
      if(u>0&&u<1)rect(i%2?'#ebcaff':'#a35de2',kx-19+hash(i+9)*33,G-u*33,1,2)
    }
  }
  const crownSide=king.x>W.w/2?-1:1,detach=lerp(.14,.85,2/3);
  if(t>=detach&&t<3.6){
    const u=at(t,detach,1.1),x=kx+lerp(king.flip?-9:9,crownSide*31,u),y=G-25*(1-u)-17*Math.sin(u*Math.PI);
    g.globalAlpha=1-at(t,2.7,3.6);crownIt(x,y,t+.3,true);g.globalAlpha=1;
    if(!crack)rect('#ba58f8',x-1,y-5,3,3)
  }
  sparks(t,1.1,kx+crownSide*31,G-6,32,82,['#e5bcff','#ad62e8','#f5efff'],.87,185,2);
  if(t>=1.1&&t<3.95){
    const path=v=>{
      const u=ease(at(v,1.1,3.55));
      return [lerp(kx+crownSide*31,gate,u)+22*Math.sin(u*6.28),lerp(G-5,floor-28,u)-Math.sin(u*3.14)*43]
    };
    const [x,y]=path(t);
    glow(x,y,15,'163,58,255',.38*(1-at(t,3.55,3.95)));
    for(let j=38;j>=0;j--){
      const v=t-j*.01;if(v<1.1||v>3.55)continue;
      const [a,b]=path(v),r=1+Math.floor(3*(1-j/39));
      rect('#69299f',a-r,b-r,r*2+1,r*2+1);rect('#130a22',a-r+1,b-r+1,r*2-1,r*2-1);
      if(j%4===0)rect('#e191ff',a+r+2,b+Math.sin(j)*5,1,1)
    }
    if(t<3.55)star(Math.round(x),Math.round(y),3,'#fff','#e094ff')
  }
  if(t>3.48&&t<5.5){
    for(let i=0;i<43;i++){
      const u=t-3.5-hash(i)*.84;if(u<0)continue;
      const s=i%2?1:-1,x=gate+s*(hash(i+4)*24+u*(22+hash(i+1)*49)),
        y=floor-15-hash(i+7)*39-u*44+u*u*153,w=2+i%5;
      if(y>floor+4)continue;
      rect('#291925',x,y,w+2,w);rect('#976554',x+1,y,w,2)
    }
    for(const s of [-1,1])sparks(t,4.4,gate+s*24,floor-2,14,44,['#be8a67','#e1b98e'],.85,80,7+s)
  }
  const id=P.spirit().id;
  shadow(hx,floor+P.dz);who(id+'_idle',loop(t,6),hx,hy,{flip:P.dir<0});
  g.restore();flash(t,1.1,.23,'255,221,180',.45);flash(t,3.55,.26,'194,146,255',.42);
  fade(1-at(t,0,.18))
}
const tile=(k,x,y=0)=>{const i=IMG[k],w=i.width;for(let X=-(((Math.round(x)%w)+w)%w);X<320;X+=w)g.drawImage(i,X,y)};
const beast=(k,f,x,y,flip)=>{g.save();g.translate(Math.round(x),Math.round(y));if(flip)g.scale(-1,1);g.drawImage(IMG[k],f*200,0,200,200,-100,-112,200,200);g.restore()};
/** the crown lies on the ground, splits, and the stone comes out of it: black, then clear */
function crownIt(x,y,t,cursed=false){
  const o=ease(at(t,1.4,2)),d=Math.round(o*5);
  const [base,light,shade]=cursed?['#9753db','#e3c5ff','#55258c']:['#c8923c','#f0c860','#7a4c24'];
  for(const s of[-1,1]){
    g.save();g.translate(Math.round(x+s*d),Math.round(y+(o>0?1:0)));if(s>0)g.scale(-1,1);
    rect('#1a0c10',-9,-9,10,10);rect(base,-8,-4,8,4);rect(light,-8,-4,8,1);
    for(const[a,h]of[[-8,4],[-4,3],[-1,4]])rect(light,a,-4-h,2,h);
    rect(shade,-8,-1,8,1);g.restore()
  }
}
function last5(t,lit=2){full('#05030a');const k=at(t,.2,1.2);for(let i=0;i<8;i++){const on=i<lit,x=110+i*14.5,y=78;g.globalAlpha=k;if(on)stone(x,y,t+i,6);else g.drawImage(tinted('stone','#2c2440'),Math.round(x-3),y-4);g.globalAlpha=1}const w=Math.round(100*ease(k));rect('#7a4c24',160-w,96,w*2,1);rect('#e6bf5c',160-w,97,w*2,1);rect('#7a4c24',160-w,98,w*2,1)}
const LASTS=[[0,5.65,mineEnd]];
function paintLast(t,L=LASTS){t=clamp(t,0,L.at(-1)[1]-.001);const s=L.find(q=>t>=q[0]&&t<q[1]);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;full('#05030a');s[2](t-s[0]);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1}
