// The closing film shares the opening reel and the hold-to-skip control.
const Finale={on:false,t:0,rung:0,E:null,
  play(done,id='plains',hideTease=false){this.E=FILM.ends[id];this.hideTease=hideTease;UI.close();Object.assign(this,{on:true,t:0,rung:0,next:false,done});Input.clear();Sound.play('calm',2);Opening.line=null;Opening.heard=true;$('hud').hidden=true;$('film').hidden=false;$('film').className='';$('unmute').hidden=true;$('say').textContent='';$('banner').className='';$('toast').classList.remove('on');Opening.fit()},
  film(dt){Input.step(dt);if(this.t>=this.E.LAST||this.hideTease&&this.t+dt>=this.E.TEASE)return this.close();this.t+=dt;while(this.rung<this.E.cues.length&&this.t>=this.E.cues[this.rung][0])Sound.fx(this.E.cues[this.rung++][1]);const E=this.E;if(this.t>E.quiet[0]&&Sound.song!==null&&this.t<E.quiet[1])Sound.play(null,2);const next=this.t>this.E.TEASE;if(next&&!this.next){this.next=true;Sound.play('calm',2)}
    this.E.paint(this.t);const x=$('reel').getContext('2d'),k=Opening.k;x.setTransform(1,0,0,1,0,0);x.imageSmoothingEnabled=false;x.globalAlpha=1;x.drawImage(FILM.reel,0,0,240*k,135*k);Opening.talk(this.t,this.E.lines);$('film').className=this.t>E.card?'end':''},
  close(){this.on=false;$('film').hidden=true;$('talk').className='';Input.clear();const d=this.done;this.done=null;if(d)d()}};

// Only a preview creates an arena. Live victories stay on the same mine floor.
const Passage={
  x:230,
  get eligible(){
    return !Game.silent&&Game.boss?.court&&(!Studio.on||Studio.real&&(!Studio.scene.court||['','raged'].includes(Studio.scene.from)))
  },
  preview(instant=false){
    Studio.scene={k:'level',passage:true};Studio.over=0;Studio.speed=1;Studio.plan=null;
    Studio.dress({...Studio.PLAIN,team:['sw','soldier']},0);
    Game.run.idx=STAGE().path.length-1;Game.node=STAGE().path.at(-1);
    W.load('goblin');View.reset();Game.enter(155);P.dz=32;View.open();View.k=1;W.lights=[];
    cam.x=70;cam.look=18;
    history.replaceState(null,'',instant?'#dev/films/plains/1/view':'#dev/films/plains');
    this.start(()=>Back.open('films'),instant)
  },
  start(done,instant=false){
    // Stop the combat simulation before capturing the last positions.
    const e=Game.boss;
    this.king={x:e?.x??301,z:e?.dz??29,flip:e?e.dir<0:true};
    this.startX=cam.x;this.endX=clamp(P.x+cam.look-VW/2,0,W.w-VW);
    this.heroY=P.y;
    Game.phase='won';Game.stop=0;Fall.k=null;UI.target=null;
    Mine.build();W.lights=[];View.k=1;
    W.foes=[];W.shots=[];W.zones=[];W.things=[];parts=[];nums=[];
    Object.assign(P,{act:null,push:null,blink:null,dash:null,chain:null,blade:null,home:null,stun:0,
      vx:0,vy:0,veil:0,inv:0,flash:0,y:W.groundAt(P.x),on:'ground',dir:P.x>this.x?-1:1});
    cam.shake=cam.sx=cam.sy=0;wipe=0;
    if(instant)this.arrive(done);
    else Finale.play(()=>this.arrive(done),'plains')
  },
  arrive(done){
    cam.x=this.endX;cam.y=W.h-VH;Game.boss=null;Input.clear();
    Sound.play('calm');
    if(!Studio.on)Heart.drop(P.x,P.y-20,Heart.LAST+ST.clear,P.dz,0,999);
    const x=this.x,y=W.groundAt(x);
    W.things.push({x,y,door:true,
      get r(){return !this.used&&P.on&&P.dz<23?18:0},
      draw(){OldMine.draw(g,Math.round(x+View.dx(x,0)),y-View.lift,W.t)},
      at(){return [x+View.dx(x,0)-cam.x,y-View.lift-cam.y-48]},
      label:()=>['旧矿道','进入'],
      use(){
        if(!this.r||Finale.on)return;
        this.used=true;UI.target=null;Finale.play(done,'mineEnd')
      }})
  }
};
