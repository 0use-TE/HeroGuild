// 骷髅巨人: he lies in the pit behind the floor. First the fires on his wrists, then the one in his chest; after that the crown pulls him up again and his head lies within reach.
const Giant={
  // where the wrist is on each picture of the left hand: open, coming down, flat, dragged, hanging
  HAND:[[60,40],[56,36],[46,30],[44,40],[56,30]],UP:66,LOW:56,TURN:48,
  LINES:{before:[['giant','别走……都别走……'],['sw','是你把他们叫起来的？'],['giant','它说，戴上它，就再也没有人会离开我。']],
    turn:[['giant','好困……可是睡着了，就又是一个人了……'],['crown','那就永远别睡。']],
    after:[['giant','灯灭了……原来他们都睡在我旁边。'],['sw','嗯，谁也没走。'],['giant','那我也睡了……你快跑，上面要塌了。']]},
  start(){Tomb.stage(320);Game.enter(160);P.dz=70;Tomb.floor(42,86);Game.phase='boss';Tomb.walls=(x,z)=>x<(this.phase2?46:10)||x>(this.phase2?274:310)||z<View.min||z>View.max;
    const hand=s=>({s,x:160+s*108,y:122,f:4,hp:0,out:false});
    Object.assign(this,{phase2:false,shut:0,done:false,L:hand(-1),R:hand(1),hx:160,hy:112,mouth:0,lean:0,chest:false,fogs:null,last:'',n:0,part:null,sleep:0});
    const e=this.e=Game.boss=spawn('giant',160,140,{dz:60});e.cracks=STAGGER.most;e.gone=true;const u=e.max/1450;this.L.hp=this.R.hp=300*u;this.fire=400*u;this.was=e.hp;
    Sound.play('boss');this.go('talk',{k:'before',then:()=>{UI.banner('骷髅巨人','躲开手掌，砍灭手腕上的火',true);this.go('rest',{for:1})}})},
  go(n,o={}){this.st={n,t:0,...o}},
  get live(){return[this.L,this.R].filter(h=>!h.out)},
  /** the hand on the hero's side, if its fire still burns */
  mine(){const h=P.x<160?this.L:this.R,o=h===this.L?this.R:this.L;return this.phase2||!h.out?h:o.out?h:o},
  move(h,x,y,f,dt,v=7){const k=1-Math.exp(-v*dt);h.x=lerp(h.x,x,k);h.y=lerp(h.y,y,k);if(f!==undefined)h.f=f},
  home(h,dt){this.move(h,160+h.s*(this.phase2?98:112),this.phase2?123:122,4,dt,5)},
  /** where a flat hand lies: centre of the palm from the wrist */
  C:25,RX:37,RZ:15,
  in(x,y,rx,rz){return((P.x-x)/rx)**2+((Tomb.Y(P.dz)-y)/rz)**2<1},
  open(part){this.part=part},
  next(){const two=this.phase2;let L;if(two)L=['slap','sweep','fog','slap'];else if(this.live.length)L=['slap','slap','sweep','fog'];else if((this.tired=(this.tired||0)+1)%3===0)return this.go('butt');else L=[this.tired%3===1?'sweep':'fog'];
    const k=pick(L.filter(k=>L.length<2||k!==this.last||k==='slap'&&this.n<2));this.n=k===this.last?this.n+1:1;this.last=k;
    if(k==='slap')this.go('slap',{h:this.phase2?this.mine():pick(this.live.includes(this.mine())?[this.mine()]:this.live),left:two?2:1});
    if(k==='sweep'){const h=this.phase2||!this.live.length?pick([this.L,this.R]):pick(this.live),back=P.dz<64;this.go('sweep',{h,y0:back?124:149,y1:back?148:171})}
    if(k==='fog')this.go('fog',{x:clamp(P.x,this.phase2?90:54,this.phase2?230:266),h:P.x<160?this.R:this.L})},
  step(dt){const e=this.e;if(this.done)return this.after(dt);if(P.dead||Studio.still)return;const S=this.st;if(S.n==='talk')return this.talk(S,dt);
    const v=e.freeze>0?.55:1;dt*=v;S.t+=dt;const t=S.t;this.wound();if(this.st!==S)return this.place();
    const busy=h=>h===S.h;for(const h of[this.L,this.R])if(!busy(h)&&S.n!=='rise')this.home(h,dt);
    const down=this.phase2,HY=down?137:112;if(!['butt','die'].includes(S.n)){this.hy=lerp(this.hy,HY+Math.sin(W.t*1.4)*1.5,1-Math.exp(-4*dt));this.hx=lerp(this.hx,160+clamp((P.x-160)*.06,-8,8),.04)}
    if(S.n!=='fog')this.mouth=0;this.part=down?'head':null;
    if(S.n==='rest'){if(t>S.for)this.next()}
    else if(S.n==='slap'){const h=S.h;
      if(!S.cx){S.cx=P.x;S.cy=Tomb.Y(P.dz)}
      if(t<1.05){if(t<.55){S.cx+=clamp(P.x-S.cx,-150*dt,150*dt);S.cy+=clamp(Tomb.Y(P.dz)-S.cy,-90*dt,90*dt);S.cx=clamp(S.cx,h.s<0?64:118,h.s<0?202:256);S.cy=clamp(S.cy,134,164)}this.move(h,S.cx+h.s*this.C,Math.max(30,S.cy-96),t<.8?0:1,dt,8)}
      else if(!S.hit){const u=Math.min(1,(t-1.05)/.09);h.x=S.cx+h.s*this.C;h.y=lerp(S.cy-96,S.cy-4,u);h.f=1;if(u===1){S.hit=1;h.f=2;shake(4.5);Sound.fx('boom');for(let i=0;i<10;i++){const a=i/10*6.28;puff(S.cx+Math.cos(a)*34,140,1,Math.cos(a))}View.tag(Tomb.Z(S.cy),S.cx);if(this.in(S.cx,S.cy,this.RX,this.RZ)&&P.y>100)hurtHero(e.d.skillDmg.slap,sign(P.x-S.cx),null)}}
      else if(t<1.14+(S.left>1?.75:1.6)){h.x=S.cx+h.s*this.C;h.y=S.cy-4;h.f=2;if(!h.out&&!down)this.part=h}
      else if(S.left>1)this.go('slap',{h:h===this.L?this.R:this.L,left:1});else this.go('rest',{for:1.1})}
    else if(S.n==='sweep'){const h=S.h,y=(S.y0+S.y1)/2+2,from=160+h.s*(down?100:118),to=160-h.s*52;S.h=h;S.a=Math.min(from,to)-(h.s<0?14:32);S.b=Math.max(from,to)+(h.s<0?32:14);if(!S.s){S.s=1;Sound.fx('rumble')}
      if(t<1)this.move(h,from,y,3,dt,9);
      else if(t<1.55){const u=(t-1)/.55,q=u*u*(3-2*u);if(!S.w){S.w=1;Sound.fx('whoosh')}h.x=lerp(from,to,q);h.y=y;h.f=3;if((S.dust=(S.dust||0)+dt)>.04){S.dust=0;puff(h.x,140,1,-h.s);View.tag(Tomb.Z(y),h.x)}
        const Y=Tomb.Y(P.dz),c=h.x-h.s*16;if(!S.hit&&Y>=S.y0&&Y<=S.y1&&Math.abs(P.x-c)<34&&P.y>106)S.hit=hurtHero(e.d.skillDmg.sweep,-h.s,null)}
      else if(t<2.95){h.x=to;h.y=y;h.f=2;if(!h.out&&!down)this.part=h}else this.go('rest',{for:1})}
    else if(S.n==='fog'){const h=S.h;if(!S.s){S.s=1;Sound.fx('soul')}this.mouth=t<1?1:t<4?2:0;this.move(h,160+h.s*(down?88:96),146,2,dt,6);
      if(!h.out&&!down&&t>.6)this.part=h;if(t>1&&!S.w){S.w=1;Sound.fx('roar')}if(t>1&&t<4){S.tick=(S.tick??0)-dt;if(Math.abs(P.x-S.x)<44&&S.tick<=0){S.tick=.7;P.inv=Math.min(P.inv,P.dash?P.inv:0);hurtHero(e.d.skillDmg.fog,sign(P.x-S.x),null);P.inv=Math.min(P.inv,.3)}}if(t>4.3)this.go('rest',{for:1})}
    // both wrists out: he cannot hold himself up any more
    else if(S.n==='butt'){if(!S.s){S.s=1;S.x=clamp(P.x,110,210);Sound.fx('rumble')}
      if(t<1.1){this.hx=lerp(this.hx,S.x,.08);this.hy=lerp(this.hy,98,.08)}
      else if(!S.hit){const u=Math.min(1,(t-1.1)/.16);this.hx=S.x;this.hy=lerp(98,152,u*u);if(u===1){S.hit=1;shake(6);Sound.fx('boom');Sound.fx('door');if(this.in(S.x,146,42,16)&&P.y>90)hurtHero(e.d.skillDmg.slap,sign(P.x-S.x),null)}}
      else if(t<7.3){this.hy=152;this.mouth=2;this.part='chest'}
      else if(t<8){this.hy=lerp(this.hy,HY,.1)}else this.go('rest',{for:.8})}
    else if(S.n==='rise'){// the crown pulls him up, nearer than before, and the ends of the floor go
      this.shut=clamp((t-.7)/.5,0,1);if(t>.7&&!S.s){S.s=1;this.phase2=true;P.x=clamp(P.x,48,272);shake(8);for(const s of['rumble','door','boom'])Sound.fx(s);for(const x of[24,296])spark(x,140,24,['#64618a','#332d4e','#8482a4'],140,.8,300,2)}P.inv=Math.max(P.inv,.2);if(t>1.9){UI.toast('他撑不起来了，直接砍头');this.go('rest',{for:.8})}}
    this.place()},
  /** what the blows since the last step did to the part he offered */
  wound(){const e=this.e,n=this.was-e.hp;this.was=e.hp;if(n<=0||e.hp<=0)return;const p=this.hitPart;if(this.phase2||!p||p.out)return;
    if(p==='chest'){this.fire-=n;if(this.fire>0)return;e.hp-=this.fire;this.was=e.hp;this.part=null;this.doused(this.hx,130,66);this.go('talk',{k:'turn',then:()=>this.go('rise')});return}
    p.hp-=n;if(p.hp>0)return;e.hp-=p.hp;this.was=e.hp;p.out=true;p.hp=0;this.part=null;this.doused(p.x,p.y-10,Tomb.Z(p.y));if(!this.live.length){this.tired=0;UI.toast('他撑不住了');this.go('butt')}else{UI.toast('这只手的火灭了');this.go('rest',{for:1.2})}},
  doused(x,y,z){Sound.fx('glass');Sound.fx('soul');shake(5);Game.stop=.1;spark(x,140-(Tomb.Y(z)-y),44,['#fbeeff','#c48cff','#8a3ce0','#4a1c86'],190,.9,-60,2);View.tag(z,x)},
  /** the engine's one body goes to whatever can be hit now */
  place(){const e=this.e,p=this.hitPart=this.part;e.vx=e.vy=0;e.y=140;e.kick=null;if(!p){e.gone=true;return}e.gone=false;if(p==='chest'||p==='head'){e.x=clamp(P.x,this.hx-26,this.hx+26);e.dz=clamp(P.dz,View.min,p==='chest'?80:66)}else{e.x=p.x;e.dz=clamp(Tomb.Z(p.y)+4,View.min,View.max)}},
  talk(S,dt){this.part=this.hitPart=null;this.e.gone=true;P.inv=Math.max(P.inv,.5);S.t+=dt;if(S.k==='after'){this.sleep=1;this.hy=lerp(this.hy,150,.05);for(const h of[this.L,this.R])this.home(h,dt)}if(S.t>(S.k==='before'?.9:1.3)&&!S.s){S.s=1;UI.tale(this.LINES[S.k],S.then,S.k==='before'?'开战':'继续')}},
  slain(e){if(this.done||this.st.k==='after')return;Tarot.lord();Game.phase='wait';W.shots=[];Game.stop=.3;shake(8);for(const s of['big','glass','soul'])Sound.fx(s);const Y=this.hy-90;spark(this.hx,140-(130-Y),60,['#ffe48c','#c98a30','#ffffff','#c48cff'],210,1,200,2);View.tag(46,this.hx);Game.run.gold+=Math.round(e.d.gold*(1+ST.gold));Game.run.kills++;this.crown=false;this.sleep=1;Sound.play(null);
    this.go('talk',{k:'after',then:()=>{this.done=true;this.t=0;W.foes=[];Game.boss=null;Game.phase='tomb';Heart.drop(160,100,Heart.LAST+ST.clear,72,0,999);Tools.put(Tools.any(true),110,0);W.things.at(-1).z=66;Sound.fx('rumble');
      Tomb.thing(214,66,()=>['巨人的手','爬上去'],()=>Tomb.go('climb'));UI.toast('墓宫要塌了，爬上他的手')}})},
  after(dt){this.t+=dt;this.move(this.R,232,150,2,dt,3);this.home(this.L,dt);this.hy=lerp(this.hy,150,.05);if(this.t%1.4<dt){spark(rnd(50,270),20,8,['#64618a','#332d4e'],40,1.2,260,2);View.tag(rnd(46,84),160);shake(3)}},
  // ---- drawing
  bone(k,w,x,y,a){const i=((Math.round(a/(Math.PI*2)*this.TURN)%this.TURN)+this.TURN)%this.TURN;Tomb.cell(k,w,w,i,x-w/2,y-w/2)},
  /** shoulder, elbow, wrist; if the hand is too far away the shoulder comes along, and if it is too near he draws the shoulder up and back, so that the elbow never dips below the floor */
  arm(h){let sx=160+h.s*56+(this.hx-160)*.5,sy=100+(this.hy-112)*.3;for(let i=0;i<70&&Math.hypot(h.x-sx,h.y-sy)<112;i++){sx+=h.s*.6;sy-=.8}const dx=h.x-sx,dy=h.y-sy,far=this.UP+this.LOW-3;let d=Math.hypot(dx,dy);if(d>far){const k=(d-far)/d;sx+=dx*k;sy+=dy*k;d=far}const a=Math.atan2(h.y-sy,h.x-sx),c=Math.acos(clamp((this.UP**2+d*d-this.LOW**2)/(2*this.UP*Math.max(d,1)),-1,1)),q=a+(h.s>0?-c:c),ex=sx+Math.cos(q)*this.UP,ey=sy+Math.sin(q)*this.UP;return{sx,sy,q,ex,ey,r:Math.atan2(h.y-ey,h.x-ex)}},
  hand(h){const[ax,ay]=this.HAND[h.f],A=h.a,x=Math.round(h.x),y=Math.round(h.y),lit=this.hitPart===h&&this.e.flash>0;this.bone('gi_low',140,A.ex,A.ey,A.r);g.save();g.translate(x,y);if(h.s>0)g.scale(-1,1);g.flat=lit?g.color('#ffffff')[0]:null;Tomb.cell('gi_hand',120,104,h.f,-ax,-ay,5);Tomb.cell('gi_cuff',28,16,h.out||this.phase2?1:0,-20,-12,8);g.flat=null;g.restore();
    if(!h.out&&!this.phase2)Tomb.cell('tb_flame',32,42,(W.t*9+h.s|0)%6===-1?5:Math.abs((W.t*9+h.s+6|0)%6),x-16,y-44)},
  skull(){const f=this.sleep?4:this.hitPart==='chest'?2:this.st.n==='talk'&&this.st.k==='turn'?3:this.mouth,x=Math.round(this.hx)-56,y=Math.round(this.hy)-110;g.flat=(this.hitPart==='head'||this.hitPart==='chest')&&this.e.flash>0?g.color('#ffffff')[0]:null;Tomb.cell('gi_head',112,126,f,x,y,5);g.flat=null;if(this.hitPart==='chest')Tomb.cell('tb_flame',32,42,(W.t*9|0)%6,x+40,y+66)},
  low(){return this.hy>126},
  draw(){const S=this.st,t=W.t,hot=(t*18|0)%2;for(const h of[this.L,this.R])h.a=this.arm(h);g.drawImage(IMG.gi_pit,0,0);g.drawImage(IMG.gi_ribs,Math.round(this.hx)-80,Math.round(this.hy)-22);for(const h of[this.L,this.R]){this.bone('gi_up',156,h.a.sx,h.a.sy,Math.atan2(this.hy-4-h.a.sy,this.hx-h.a.sx));this.bone('gi_up',156,h.a.sx,h.a.sy,h.a.q)}
    if(!this.low())this.skull();g.drawImage(IMG.gi_floor,0,0);if(this.shut>0)g.drawImage(IMG.gi_shut,0,Math.round((1-this.shut)*70));
    if(S.n==='slap'&&S.cx&&!S.hit){const u=clamp(S.t/1.05,0,1);View.disc(S.cx,S.cy,this.RX,this.RZ,'#08050e',.25+.35*u);View.hoop(S.cx,S.cy,this.RX,this.RZ,u>.8&&hot?'#ffffff':'#ff5040',2)}
    if(S.n==='butt'&&!S.hit){const u=clamp(S.t/1.1,0,1);View.disc(S.x,146,42,16,'#08050e',.25+.35*u);View.hoop(S.x,146,42,16,u>.8&&hot?'#ffffff':'#ff5040',2)}
    if(S.n==='sweep'&&S.t<1.55&&S.a){const u=clamp(S.t,0,1),x=Math.round(S.a),w=Math.round(S.b-S.a);g.globalAlpha=.16+.18*u;g.fillStyle='#ff5040';g.fillRect(x,S.y0,w,S.y1-S.y0);g.globalAlpha=1;g.fillStyle=u>.75&&hot?'#ffffff':'#ff5040';g.fillRect(x,S.y0,w,1);g.fillRect(x,S.y1,w,1);for(let i=30;i<w;i+=48)for(let j=-4;j<=4;j++)g.fillRect((S.h.s<0?x+i:x+w-i)-S.h.s*(4-Math.abs(j)),(S.y0+S.y1>>1)+j,2,1)}
    if(S.n==='fog'&&S.t<4){const u=clamp(S.t,0,1),x=Math.round(S.x)-44;g.globalAlpha=.14+.2*u;g.fillStyle='#8a3ce0';g.fillRect(x,122,88,50);g.globalAlpha=1;g.fillStyle=u>.75&&S.t<1&&hot?'#ffffff':'#c48cff';for(let y=122;y<172;y+=6){g.fillRect(x,y,2,4);g.fillRect(x+86,y,2,4)}
      if(S.t<1)for(let i=0;i<14;i++){const q=(i*.137+t*1.6)%1,a=i*2.4;g.fillRect(Math.round(lerp(S.x+Math.cos(a)*50,this.hx,q)),Math.round(lerp(146+Math.sin(a)*22,this.hy-12,q)),2,2)}}},
  layers(L){const abs=(z,x,fn)=>{z=Math.round(z);L.push([z,x,()=>{g.save();g.translate(0,56-z);fn();g.restore()}])},S=this.st;
    for(const h of[this.L,this.R])abs(clamp(Tomb.Z(h.y)+(h.f===2||h.f===3?0:-30),0,90),h.x,()=>this.hand(h));if(this.low())abs(Tomb.Z(this.hy)-8,this.hx,()=>this.skull());
    if(S.n==='fog'&&S.t>1&&S.t<4.2)for(let i=0;i<9;i++){const a=clamp((S.t-1)*4-i*.15,0,1)*clamp((4.2-S.t)*3,0,1),x=S.x+[-24,0,24][i%3]+Math.sin(W.t*2+i)*4,y=130+(i/3|0)*16;abs(Tomb.Z(y),x,()=>{g.globalAlpha=.55*a;Tomb.cell('gi_fog',56,40,(W.t*6+i|0)%4,x-28,y-26,4);g.globalAlpha=1})}
    Tomb.goods(L)}
};
FACES.giant=['骷髅巨人','gi_head',16,18,80];
