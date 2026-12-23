// What the slime king throws about, used by both of his halves (BRAIN.slimeKing seen from the side, King once the floor is open). The pictures are drawn in art/goo.py.
const Goo={
  /** frame i of a strip of cells w wide, standing with its point (ax,ay) on x,y */
  cell(k,w,i,x,y,ax,ay,flip){const im=IMG[k],X=Math.round(x),Y=Math.round(y);g.save();g.translate(X,Y);g.nudge(x-X,y-Y);if(flip)g.scale(-1,1);g.drawImage(im,i*w,0,w,im.height,-ax,-ay,w,im.height);g.restore()},
  /** in front of the hero or behind him, once there is a floor */
  deep:(dz,o)=>View.active?Object.defineProperty({...o,dz},'back',{get:()=>dz<P.dz}):o,
  splash(x,y,big,dz){W.zones.push(this.deep(dz,{t:0,life:big?.5:.4,ox:x,draw(z){const i=Math.min(6,z.t/z.life*7|0);big?Goo.cell('fx_splash',190,i,x,y,95,80):Goo.cell('fx_splat',124,i,x,y,62,46)}}));spark(x,y-4,big?18:8,['#d8f088','#a0c537','#63ab3f'],big?190:130,.5,300,2)},
  /** the ground bubbles, and then it goes up. Seen from the side there is a line on the ground, on the open floor an oval that fills */
  spout(x,dz,dmg,late=0){const T=.66,y=View.active?W.ground[0][2]:W.groundAt(x),floor=View.active,alive=()=>Game.boss&&Game.boss.hp>0;
    W.zones.push({t:-late,life:T,back:true,floor,dz,ox:x,draw(z){if(z.t<0||!alive())return;const u=z.t/T;if(floor)King.warn(z,x,15,6);else{g.fillStyle=u>.7&&(W.t*18|0)%2?'#ffffff':'#ff5040';g.fillRect(Math.round(x)-13,y+1,26,1);g.fillRect(Math.round(x-13*(1-u)),y+2,Math.round(26*(1-u)),1)}Goo.cell('fx_boil',40,(z.t*14|0)%6,x,y+1,20,13)}});
    W.zones.push(this.deep(dz,{t:-late-T,life:.56,ox:x,step(z){if(z.t<0||!alive())return;if(!z.up){z.up=1;Sound.fx('splat');shake(2);spark(x,y-6,8,['#d8f088','#a0c537','#63ab3f'],150,.45,320,2)}
      if(z.hit||z.t>.36)return;const in_=floor?King.under(x,dz,14,8)&&P.y>y-62:overlap([x-8,y-62,x+8,y+2],P.box());if(in_&&hurtHero(dmg,sign(P.x-x)||1,null))z.hit=1;if(!floor)Studio.mark([x-8,y-62,x+8,y+2],'#ff6060')},draw(z){if(z.t>=0&&alive())Goo.cell('fx_spout',44,Math.min(7,z.t/.07|0),x,y+1,22,88)}}))},
  /** he throws his crown. It goes out low and comes home high: jump first, then stay down. On the open floor it flies round in a loop instead. Returns what flies; .done when it is back on his head */
  crown(e,dmg,o){const G=e.y,d=e.dir,c={x:e.x,y:G-42,dz:e.dz,t:0,done:false},R=o?0:clamp(Math.abs(P.x-e.x)+56,130,230),T=o?1.9:1.75,old=[];let leg=-1;Sound.fx('swing');
    W.zones.push({t:0,life:9,at:c,get ox(){return c.x},get dz(){return c.dz},get back(){return View.active&&c.dz<P.dz},step(z,dt){c.t+=dt;const u=c.t/T;old.unshift([c.x,c.y,c.dz]);old.length=Math.min(old.length,7);
      if(u>=1||e.hp<=0||e.broken>0||View.active!==!!o){z.t=99;c.done=true;spark(c.x,c.y,8,['#ffd860','#ffffff'],90,.3);if(u>=1)Sound.fx('shine');return}
      const home=clamp((u-.86)/.14,0,1);if(o){const a=u*Math.PI*2;c.x=o.x-Math.cos(a)*o.rx*d;c.dz=o.dz+Math.sin(a)*o.rz;c.y=lerp(lerp(G-42,G-9,Math.min(1,u/.1)),G-42,home)}
      else{c.x=clamp(e.x+d*R*Math.sin(u*Math.PI),10,W.w-10);c.y=lerp(lerp(lerp(G-42,G-8,Math.min(1,u/.13)),G-37,clamp((u-.45)/.12,0,1)),G-44,home)}
      if(Math.random()<.4)spark(c.x,c.y,1,['#ffd860','#e6bf5c'],20,.35);const B=[c.x-9,c.y-6,c.x+9,c.y+6],l=u<.5?0:1;if(!o)Studio.mark(B,'#ff6060');if(leg!==l&&home<.5&&(o?Math.abs(P.x-c.x)<13&&Math.abs(P.dz-c.dz)<8&&P.y>G-15:overlap(B,P.box()))&&hurtHero(dmg,sign(P.x-c.x)||d,null))leg=l},
      draw(z){const by=(x,q)=>x+(o?View.dx(x,q)-View.dx(c.x,c.dz):0);g.fillStyle='rgba(20,14,32,.35)';g.fillRect(Math.round(c.x)-8,Math.round(G)+(o?1:0),16,2);
        old.forEach(([x,y,q],i)=>{if(i%2)return;g.globalAlpha=.5-i*.07;g.fillStyle=i<3?'#ffe9a0':'#e6bf5c';const X=Math.round(by(x,q)),Y=Math.round(y+(o?q-c.dz:0)),w=8-i;g.fillRect(X-w,Y-1,w*2,3);g.globalAlpha=1});Goo.cell('fx_crown',27,(c.t*22|0)%8,c.x,c.y,13,13)}});return c},
  // ---- the goblin king
  /** the ground breaks open from where he struck, both ways; under the crown a second line follows the first */
  quake(e,x,dark,twice){W.zones.push({t:0,life:.52,draw(z){Goo.cell('fx_dust',170,Math.min(6,z.t/.075|0),x,e.y+1,85,60)}});shake(9);Sound.fx('door');Sound.fx('boom');Game.stop=Math.max(Game.stop,.05);
    const go=()=>{for(const s of[-1,1])shoot({x:x+s*6,y:e.y,vx:s*(dark?200:185),kind:'quake',dark,team:'foe',dmg:15,life:1.7})};
    // it gathers for a moment under the axe before it runs, and the second line leaves time to land and jump again
    W.zones.push({t:0,life:.4,step(z){if(z.t>.16&&!z.d){z.d=1;if(e.hp>0&&!e.fall)go()}},draw(z){if(z.d)return;const w=Math.round(6+z.t*110);g.fillStyle=(z.t*40|0)%2?'#ffffff':dark?'#c060f8':'#ffb040';g.fillRect(Math.round(x)-w,e.y-1,w*2,2)}});if(twice)W.zones.push({t:0,life:1.1,step(z){if(z.t>.98&&!z.d){z.d=1;if(e.hp>0&&!e.fall){go();shake(5);Sound.fx('boom')}}}})},
  /** his people throw from behind the wall: a ring on the ground, the bomb comes down in it, spits for a moment, and goes off */
  bomb(x,late){const T=.8,F=.38,R=25,y=W.groundAt(x),from=x+(x>cam.x+160?1:-1)*rnd(70,120),alive=()=>Game.boss&&Game.boss.hp>0&&!Game.boss.fall;
    W.zones.push({t:-late,life:T+F,back:true,draw(z){if(z.t<0||!alive())return;const u=clamp(z.t/T,0,1),hot=z.t>T*.75&&(W.t*18|0)%2,X=Math.round(x);g.fillStyle='rgba(20,14,32,.35)';g.fillRect(X-Math.round(3+u*7),y,Math.round(6+u*14),2);g.fillStyle=hot?'#ffffff':'#ff5040';g.fillRect(X-R,y+1,R*2,1);for(const s of[-1,1])g.fillRect(X+s*R-(s>0?1:0),y-3,1,5);g.globalAlpha=.3;g.fillRect(X-Math.round(R*u),y-2,Math.round(R*2*u),3);g.globalAlpha=1}});
    W.zones.push({t:-late,life:T+F+.6,step(z){if(z.t<0)return;if(!alive()&&!z.up){z.t=99;return}if(z.t>=T&&!z.in){z.in=1;Sound.fx('land');puff(x,y,3)}if(z.t<T+F&&Math.random()<.5){const q=this.at(z);spark(q[0]+3,q[1]-15,1,['#fff2b8','#ffc850'],34,.22)}
      if(z.t>=T+F&&!z.up){z.up=1;Sound.fx('boom');shake(5);W.zones.push({t:0,life:.35,glow:'w',x,y:y-14});spark(x,y-10,16,['#fff2b8','#ffc850','#f0803c'],210,.45,160,2);const B=[x-R+3,y-40,x+R-3,y+4];Studio.mark(B,'#ff6060');if(overlap(B,P.box()))hurtHero(14,sign(P.x-x)||1,null)}},
      at(z){const u=clamp(z.t/T,0,1);return[lerp(from,x,u),lerp(y-190,y,u*u)-Math.sin(u*Math.PI)*24]},
      draw(z){if(z.t<0)return;if(z.t<T+F){const[a,b]=this.at(z),red=z.t>T&&(z.t*24|0)%2;g.save();stamp('tl_bomb',a-8,b-16);if(red){g.globalAlpha=.6;g.flat=g.color('#ff5030')[0];stamp('tl_bomb',a-8,b-16);g.flat=null}g.restore()}else Goo.cell('fx_boom',84,Math.min(7,(z.t-T-F)/.07|0),x,y+1,42,70)}})},
  /** the wave he pushes before him when he slides */
  bow(e,on){W.zones.push({t:0,life:9,at:null,get ox(){return e.x},get dz(){return e.dz},step(z){if(!on()||e.hp<=0)z.t=99},draw(z){if(z.t<9)Goo.cell('fx_surge',66,(z.t*16|0)%6,e.x+e.dir*54,e.y+1,46,38,e.dir<0)}})},
  /** what he leaves on the ground behind him; `slow`: on the open floor it holds the feet */
  trail(x,y,dz,slow){W.zones.push({t:0,life:slow?3:1.6,back:true,floor:View.active,dz,ox:x,step:z=>{if(slow&&King.under(x,dz,17,7)&&P.on)View.slow=.1},draw(z){const s=Math.min(1,z.t*10,(z.life-z.t)*2.5);if(slow){View.disc(x,y+1,17*s,6*s,'#1c3c34');View.disc(x,y+1,16*s,5*s,'#3b7d4f');View.disc(x-2,y,11*s,3*s,'#63ab3f')}else{const w=Math.round(13*s);g.fillStyle='#000000';g.fillRect(Math.round(x)-w-1,y-1,w*2+2,3);g.fillStyle='#63ab3f';g.fillRect(Math.round(x)-w,y-1,w*2,2);g.fillStyle='#a0c537';g.fillRect(Math.round(x)-w+3,y-1,Math.max(0,w-2),1)}}})}};
