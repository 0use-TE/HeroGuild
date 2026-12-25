// The closing film shares the opening reel and the hold-to-skip control.
const Finale={on:false,t:0,rung:0,E:null,
  play(done,id='plains',hideTease=false){this.E=FILM.ends[id];this.hideTease=hideTease;UI.close();Object.assign(this,{on:true,t:0,rung:0,next:false,done});Input.clear();Sound.play('calm',2);Opening.line=null;Opening.heard=true;$('hud').hidden=true;$('film').hidden=false;$('film').className='';$('unmute').hidden=true;$('say').textContent='';$('banner').className='';$('toast').classList.remove('on');Opening.fit()},
  film(dt){Input.step(dt);if(this.t>=this.E.LAST||this.hideTease&&this.t+dt>=this.E.TEASE)return this.close();this.t+=dt;while(this.rung<this.E.cues.length&&this.t>=this.E.cues[this.rung][0])Sound.fx(this.E.cues[this.rung++][1]);const E=this.E;if(this.t>E.quiet[0]&&Sound.song!==null&&this.t<E.quiet[1])Sound.play(null,2);const next=this.t>this.E.TEASE;if(next&&!this.next){this.next=true;Sound.play('calm',2)}
    this.E.paint(this.t);const x=$('reel').getContext('2d'),k=Opening.k;x.setTransform(1,0,0,1,0,0);x.imageSmoothingEnabled=false;x.globalAlpha=1;x.drawImage(FILM.reel,0,0,240*k,135*k);Opening.talk(this.t,this.E.lines);$('film').className=this.t>E.card?'end':''},
  close(){this.on=false;$('film').hidden=true;$('talk').className='';Input.clear();const d=this.done;this.done=null;if(d)d()}};

// Shared by the closing reel and the playable camp. The timber frame stays in
// the same world position when the film releases control.
const Passage={
  x:230,hero:161,
  art(){
    if(this.sheet)return this.sheet;
    const sheet=this.sheet=document.createElement('canvas');
    sheet.width=98;sheet.height=76;
    const c=sheet.getContext('2d'),black='#110e1a',
      box=(x,y,w,h,k)=>{c.fillStyle=k;c.fillRect(49+Math.round(x),65+Math.round(y),w,h)},
      beam=(x,y,w,h)=>{
        box(x-1,y-1,w+2,h+2,black);box(x,y,w,h,'#613238');box(x,y,w,2,'#bd7451');box(x+1,y,1,h,'#945039');
        for(let i=0;i<w*h/6;i++)box(x+Math.floor(hash(i)*w),y+1+Math.floor(hash(i+42)*(h-1)),1,1,i%2?'#49242b':'#945039')
      };
    for(let y=-57;y<2;y++){
      const w=40-Math.max(0,-y-28)*.51+Math.floor(hash(y)*3);
      box(-w,y,Math.round(w*2),1,black)
    }
    for(let i=0;i<4;i++){
      const w=28-i*5;box(-w,-47+i*8,w*2,47-i*8,['#282536','#1e1c31','#141329','#08091a'][i])
    }
    for(let y=0;y<18;y++){
      const w=4+y;
      box(-w,y-10,2*w,1,y%4===2?'#72504b':'#302431');
      for(const s of [-1,1])box(s*(3+y*.63)-1,y-10,2,1,y%3?'#b4ad9e':'#726178')
    }
    for(const s of [-1,1]){
      for(let j=0;j<6;j++){
        const w=12+Math.round(hash(j+3)*7),x=s*(35-Math.max(0,j-3)*6)-Math.floor(w/2),y=-7-j*9;
        box(x,y,w,9,'#241c2a');box(x+1,y,w-2,7,'#524153');box(x+2,y,w-4,2,'#836059');
        box(x+1,y+6,w-3,2,'#39293a')
      }
      beam(s*25-4,-46,8,46);
      for(let i=0;i<11;i++){
        box(s*(23-i)-3,-32-i,7,1,black);box(s*(23-i)-2,-32-i,5,1,'#915244')
      }
      for(const y of [-40,-11]){
        box(s*25-5,y,11,5,black);box(s*25-5,y+1,11,2,'#5d5866');box(s*25,y+1,1,1,'#e7d7ac')
      }
      const x=s*16;
      box(x,-43,1,10,'#a5815b');box(x-3,-35,7,10,black);box(x-2,-34,5,7,'#168583');
      box(x-1,-33,3,5,'#87ffdf');box(x,-32,1,3,'#ffffff');
      for(let i=0;i<6;i++){
        const u=s*(21+i*4),v=-Math.round(hash(i)*6);
        box(u-4,v,8,4,'#392839');box(u-3,v,6,1,'#93776b')
      }
    }
    beam(-34,-51,69,8);
    for(const s of [-1,1]){
      box(s*25-3,-52,6,10,'#241c27');box(s*25-2,-51,4,8,'#59505b');box(s*25-1,-49,2,2,'#cdb18a')
    }
    for(let i=-8;i<=8;i++){
      const w=8-Math.abs(i);box(-w,i-48,2*w+1,1,'#c78c44');
      if(w>1)box(1-w,i-48,2*w-1,1,'#302436')
    }
    for(let i=-3;i<=3;i++)box(-i,-48+i,2,1,'#ecd196');
    for(let i=-4;i<=2;i++)box(i,-50+Math.round(i*.5),2,2,'#c6d6da');
    return sheet
  },
  draw(c,x,y,t){
    c.drawImage(this.art(),x-49,y-65);
    for(let i=0;i<14;i++){
      const u=(hash(i)+t*.39)%1;
      c.globalAlpha=Math.sin(u*Math.PI);c.fillStyle=i%3?'#74e9ce':'#ecffdb';
      c.fillRect(Math.round(x+Math.sin(i*9+u*2)*16),Math.round(y-u*32),1,1)
    }
    c.globalAlpha=1
  },
  preview(){
    Studio.scene={k:'level',passage:true};Studio.over=0;Studio.speed=1;Studio.plan=null;
    Studio.dress({...Studio.PLAIN,team:['sw','soldier']},0);
    Game.run.idx=STAGE().path.length-1;
    this.start(()=>Back.open('films'))
  },
  start(done){
    Game.phase='won';Game.stop=0;Fall.k=null;UI.target=null;
    Finale.play(()=>this.camp(done),'plains')
  },
  camp(done){
    W.load('goblin');View.reset();Game.boss=null;Game.node=STAGE().path.at(-1);
    Game.enter(this.hero);P.inv=P.flash=0;UI.target=null;wipe=0;
    cam.x=this.hero+cam.look-VW/2;cam.shake=cam.sx=cam.sy=0;
    Sound.play('calm');
    if(!Studio.on)Heart.drop(P.x,P.y-20,Heart.LAST+ST.clear,undefined,0,999);
    const x=this.x,y=W.groundAt(x);
    W.things.push({x,y,r:17,door:true,draw(){Passage.draw(g,x,y,W.t)},
      label:()=>['矿洞入口','进入'],
      use(){
        if(!this.r||Finale.on)return;
        this.r=0;UI.target=null;Finale.play(done,'mineEnd')
      }})
  }
};
