// A lord's entrance: the picture narrows, the camera goes over to him, he comes down on the floor, strikes his pose, and his name is written beside him. A dedicated cue plays through the reveal, otherwise the battle music starts on impact.
const Entry={on:false,t:0,e:null,
  /** a lord who is not in this list is only announced, as before. q: where he will stand. at(u,e,q): what he does before the blow, u 0..1; after: frames when it falls; pose: how he stands for his name */
  WAYS:{
    // he comes down with the blade first, looks up, and sings; at the end he stands as he will stand in the fight
    wking:{c:'#a8dcff',hit:.7,at(u,e,q){e.y=q.y-190*(1-u*u);e.x=q.x+70*(1-u);e.pose=['wking_leap',Math.min(9,5+u*5|0)]},after:v=>['wking_land',Math.min(12,v/.5*13|0)],pose:v=>v<.45?['wking_howl',v*20|0]:v<1.5?['wking_sing',((v-.45)*12|0)%6]:['wking_calm',Math.min(5,(v-1.5)*20|0)],blow(e){Wolf.dust(e,e.x-56,true)}},
    sking:{c:'#b8e860',hit:.8,at(u,e,q){e.y=q.y-190*(1-u*u);e.pose=['sking_jump',u<.75?3:4]},after:['sking_jump',[5,5,6]],pose:['sking_blade',1],blow(e){Goo.splash(e.x,e.y,true,View.active?e.dz+1:undefined)}},
    gking:{c:'#ffd860',hit:.8,at(u,e,q){e.y=q.y-190*(1-u*u);e.x=q.x+46*(1-u);e.pose=['gking_attack03',u<.6?2:3]},after:['gking_attack03',[4,5,6,7]],pose:v=>v<.28?['gking_attack01',1]:['gking_idle',(v*7|0)%6]}},
  /** title: the line under his name; then: what comes after it */
  go(e,title,then){if(this.on)this.off();const W0=this.WAYS[e.id];if(!W0||Game.silent||Studio.on&&(Studio.only||Studio.still||Studio.scene.from))return false;Object.assign(this,{on:true,t:0,e,way:W0,then,q:{x:e.x,y:e.y},hit:false,posed:false});if(View.active)e.dz=e.dz??30;P.inv=0;P.vx=0;Input.clear();
    this.song=AUDIO.intro[e.id]||null;
    this.cue=Sound.entrance(this.song);
    this.duration=this.song?4:W0.hit+2.38; // fallback for silent playback
    $('banner').className='';
    const n=$('entry');n.hidden=true;n.className='';n.style.setProperty('--c',W0.c);n.querySelector('b').textContent=e.d.name;n.querySelector('p').textContent=title||'';this.step(0);return true},
  ring(e,r1,c,wait=0){const x=e.x,y=e.y+e.d.body[1]*.6;W.zones.push({t:-wait,life:.5,dz:e.dz,ox:x,draw(z){if(z.t<0)return;const u=z.t/.5,r=12+(r1-12)*(1-(1-u)**2);g.globalAlpha=1-u*u;dotRing(x,y,r,c,Math.round(r*1.6),.8);dotRing(x,y,r-3,'#ffffff',Math.round(r*(1-u)*1.6),.8);g.globalAlpha=1}})},
  step(dt){const{e,way,q,cue}=this,H=way.hit;
    // Hold frame zero through decoding and scheduling. Use the audio clock even after a slow frame.
    const elapsed=cue?.time?.()??this.t+dt;
    if(cue?.pending||elapsed<0){way.at(0,e,q);return}
    if(cue?.duration)this.duration=cue.duration;
    const t=this.t=Math.min(elapsed,this.duration);
    if(t>=this.duration)return this.end();
    $('entry').hidden=false;
    P.anim+=dt;P.vx=0;e.dir=-1;e.flash-=dt;e.born=0;
    if(t<H)way.at(t/H,e,q);
    else{if(!this.hit){this.hit=true;e.x=q.x;e.y=q.y;if(!this.song)Sound.play('boss',.05);shake(9);for(const s of[-1,1])for(let i=0;i<4;i++)puff(e.x+s*(14+i*11),e.y,3,s);if(way.blow)way.blow(e)}
      // The landing hold and the closing bars both fit inside the cue.
      const v=Math.max(0,t-H-.08);if(v<.5){if(typeof way.after==='function')e.pose=way.after(v);else{const L=way.after[1];e.pose=[way.after[0],L[Math.min(L.length-1,v/.12|0)]]}}
      else{if(!this.posed){this.posed=true;e.flash=.1;shake(5);this.ring(e,90,way.c);this.ring(e,120,way.c,.14);this.ring(e,150,way.c,.28);$('entry').className='name'}e.pose=typeof way.pose==='function'?way.pose(v-.5):way.pose}
      if(t>=this.duration-.25)$('entry').className='out'}
    cam.x=lerp(cam.x,clamp(q.x-VW/2,0,Math.max(0,W.w-VW)),.11);cam.y=lerp(cam.y,clamp(q.y-112,0,W.h-VH),.11);stepZones(dt);stepFx(dt)},
  end(){const{e,q,then}=this;Object.assign(e,{x:q.x,y:q.y,vx:0,vy:0,on:'ground',born:.5,pose:[e.id+'_idle',0]});P.inv=.6;Input.clear();this.off();Sound.play('boss',.05);then()},
  off(){if(this.song&&Sound.song===this.song)Sound.play(null,0);this.song=null;this.cue=null;this.on=false;this.e=null;$('entry').hidden=true}};
