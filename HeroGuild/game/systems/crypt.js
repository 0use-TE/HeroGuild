// Standalone room prototypes. No changes to the campaign path, save or unlocks.
const Crypt={
  rooms:[
    ['vault','三棺密室','第一口石棺可以放心开。再拿一件，就会唤醒更多守墓人。击败守墓人后，从右侧石门离开。'],
    ['axes','断魂长廊','摆斧过最低点时会扫过地面。引骷髅走到红线里，再冲刺穿过去。也可以拉下铜闸，让两把斧头停住。'],
    ['vigil','守夜祭殿','走到两盏紫火旁，逐一熄灭。只要还有一盏亮着，倒下的骷髅就会在三秒后复生。最后清掉剩余守卫。']
  ],
  get active(){return Studio.on&&!!Studio.scene.crypt&&W.room==='crypt'},
  play(id){
    const room=this.rooms.find(r=>r[0]===id)||this.rooms[0];
    Studio.play({k:'level',crypt:room[0],title:room[1]});
  },
  panel(b){
    return '<section><h3>沉眠墓宫　'+(this.i===2?'2.5D':'2D')+'</h3><p>'+this.rooms[this.i][2]+'</p><p>'+
      (this.i===2?'W / S 前后移动　':'')+Bind.of('use')+' 互动　'+Bind.of('swap')+' 换人</p>'+
      this.rooms.map(([id,name],j)=>b(name,j===this.i,()=>this.play(id))).join('')+'</section>';
  },
  start(C,id){
    Studio.dress({...C,team:['soldier','sw'],gear:[]},0);
    Game.run.idx=0;Game.node=null;Game.balance=null;Game.boss=null;
    this.enter(this.rooms.findIndex(a=>a[0]===id));
  },
  enter(i){
    this.i=i;
    const [id,title]=this.rooms[i],width=i===1?444:320,deep=i===2;
    Object.assign(Studio.scene,{crypt:id,title});
    history.replaceState(null,'','#dev/crypt/'+id);
    DATA.rooms.crypt={w:width,h:180,theme:'set',ground:[[0,width,140]],platforms:[]};
    W.load('crypt',false);View.reset();Game.phase='crypt';Game.stop=0;Game.enter(32);
    UI.target=null;UI.fade();$('banner').className='';$('toast').className='';
    if(deep){P.dz=30;View.open();View.k=1}
    this.objects=[];this.bones=[];this.opened=0;this.stopped=false;
    this.axes=[];this.unlocked=false;this.doorAt=0;
    this.back=CryptArt.wall(id,width);
    if(i===0){
      const items=['ruby','plate','psalter'];
      items.forEach((key,j)=>{
        const item=ITEM(key);
        const o=this.object('coffin',80+j*80,0,()=>[item.name+'　'+item.desc,this.opened?'取走，惊醒守卫':'取走'],()=>{
          Game.run.gear.push(key);refresh();this.opened++;
          if(this.opened>1)for(let n=0;n<this.opened;n++)this.enemy(n===2?'sksh':'skel',o.x<160?244+n*23:26+n*23,0);
          UI.toast(item.name+'　'+item.desc);
        });
        o.color=['#ff626f','#7dffb9','#83bfff'][j];
      });
    }else if(i===1){
      this.axes=[{x:116,phase:0},{x:298,phase:1.33}];
      this.object('lever',205,0,()=>['铜闸','停下摆斧'],()=>{this.stopped=true;Sound.fx('door')});
      this.enemy('skel',165);this.enemy('skel',262);this.enemy('sksh',358);
    }else{
      for(const [x,z] of [[96,12],[230,51]])this.object('fire',x,z,()=>['守夜魂火','熄灭'],()=>{
        if(!this.lit())this.bones=[];
        shake(2);Sound.fx('glass')
      });
      this.enemy('skel',141,19);this.enemy('skel',189,39);this.enemy('sksh',268,26);
    }
    this.gate=this.object('door',width-18,30,()=>['石门',i===2?'结束试炼':'进入'+this.rooms[i+1][1]],()=>{
      if(i===2)Studio.end(true);
      else{this.enter(i+1);Studio.panel()}
    });
    Sound.play('field');this.step(0)
  },
  object(type,x,z,label,action){
    const o={type,x,y:140,z,r:0,draw(){},label,at:()=>[x-cam.x,140+(View.on?View.dy(z):0)-(type==='fire'?35:49)],
      use:()=>{
        if(o.used||!o.r||!this.active||P.dead||Studio.over)return;
        o.used=true;o.atTime=W.t;o.r=0;UI.target=null;
        spark(x,124,16,['#fff5a8','#e5984d','#fafffb'],70,.5,100);
        if(View.on)View.tag(z,x);Sound.fx('shine');action()
      }};
    W.things.push(o);this.objects.push(o);return o
  },
  enemy(id,x,z){const e=spawn(id,x,140,{dz:z,cd:1});if(View.on)View.tag(z,x);return e},
  lit(){return this.objects.filter(o=>o.type==='fire'&&!o.used).length},
  status(){
    const n=W.foes.filter(e=>e.hp>0).length;
    const info=this.i===1?(this.stopped?'机关已停':'避开摆斧'):this.unlocked?'石门已开  ›':this.i===0?(this.opened?'守墓人 '+n:'选一件遗物'):'魂火 '+this.lit()+'/2　守卫 '+n;
    return '<strong class="cryptTask">'+this.rooms[this.i][1]+'　·　'+info+'</strong>'
  },
  step(dt){
    if(P.dead||Studio.over)return;
    for(const a of this.axes){
      if(!this.stopped)a.phase+=dt*2.5;
      const angle=Math.sin(a.phase+.85)*.61,s=Math.sin(angle),c=Math.cos(angle);
      a.headX=a.x+113*s;a.headY=13+113*c;
      if(this.stopped)continue;
      const pass=Math.floor((a.phase+.85)/Math.PI+.5);
      if(a.pass!==pass){a.pass=pass;a.hit=new Set()}
      const B=[a.headX-13,a.headY-12,a.headX+13,a.headY+13];
      const dir=sign(Math.cos(a.phase+.85));
      if(!a.hit.has(P)&&overlap(B,P.box())){a.hit.add(P);hurtHero(8,dir,null)}
      for(const f of W.foes)if(f.hp>0&&!a.hit.has(f)&&overlap(B,boxOf(f,f.d.body))){
        a.hit.add(f);hurtFoe(f,36,{by:'left',brk:8,kb:145,dir});Sound.fx('slash')
      }
    }
    if(this.lit()){
      for(const f of W.foes)if(f.hp<=0&&!f.buried){
        f.buried=true;this.bones.push({x:f.x,z:f.dz,id:f.id,t:3})
      }
      this.bones=this.bones.filter(b=>{
        if((b.t-=dt)>0)return true;
        const e=this.enemy(b.id,b.x,b.z);e.cryptRevenant=true;e.hp=Math.ceil(e.max*.5);Sound.fx('bones');return false
      })
    }
    const unlocked=this.i===1||!W.foes.some(f=>f.hp>0)&&(this.i===0?this.opened>0:!this.lit());
    if(unlocked&&!this.unlocked){this.doorAt=W.t;if(dt)Sound.fx('door')}
    this.unlocked=unlocked;
    for(const o of this.objects){
      const near=!View.on||Math.abs(o.z-P.dz)<13;
      o.r=!o.used&&near&&(o!==this.gate||unlocked)?15:0;
    }
  },
  draw(){
    g.save();g.translate(-cam.x,-cam.y);g.nudge(-cam.fx,-cam.fy);
    g.drawImage(this.back,0,0);
    const t=W.t,round=Math.round,ink='#100e1e',gold='#dfa955',pale='#fff2b9';
    const rect=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(round(x),round(y),w,h)};
    const gem=(x,y,r,c)=>{for(let j=-r;j<=r;j++){const w=r-Math.abs(j);rect(x-w,y+j,w*2+1,1,c)}};
    const flame=(x,y,c)=>{
      for(let i=3;i>0;i--)View.disc(x,y,4*i,5*i,c,.08);
      for(let i=0;i<9;i++){
        const w=round((9-i)/3),dx=Math.sin(t*10+i*.7+x)*i*.25;
        rect(x+dx-w,y-i,w*2+1,1,c);if(i<5)rect(x-1,y-i,3,1,pale)
      }
      for(let i=0;i<4;i++){const v=(i*.33+t*.85)%1;rect(x+Math.sin(i+t*4)*3,y-v*17,1,2,c)}
    };
    for(let i=0;i<42;i++){
      const v=(i*.271+t*.15)%1;
      g.globalAlpha=Math.sin(v*Math.PI)*.8;
      rect(i*73%W.w+Math.sin(t+i)*5,140-v*110,1,i%4?1:2,this.i===1?'#ffbe56':'#b0fff9')
    }
    g.globalAlpha=1;
    for(const o of this.objects){
      const x=o.x,y=o.y+(View.on?View.dy(o.z):0),age=t-(o.atTime||0);
      const draw=()=>{
        if(o.type==='coffin'){
          const c=o.color;
          View.disc(x,y,23,3,ink,.65);
          rect(x-17,y-14,35,14,ink);rect(x-16,y-13,33,10,'#544050');
          rect(x-12,y-9,25,6,'#2e2334');rect(x-12,y-4,25,1,'#af8052');
          for(const d of [-1,1]){
            rect(x+d*13-2,y-13,4,12,gold);rect(x+d*13-1,y-10,2,6,'#97533b');
            rect(x+d*13-3,y-4,6,3,'#896244');
            rect(x+d*13-1,y-7,2,2,pale);
            for(let i=0;i<3;i++)rect(x+d*(6+i*2),y-8+i%2,1,2,'#ba8654');
            rect(x+d*7,y-18,2,4,gold)
          }
          const lift=o.used?Math.min(1,age*5):0;
          if(o.used)rect(x-15,y-16,30,5,ink);
          const X=x-4*lift,Y=y-14-5*lift;
          rect(X-19,Y-4,39,7,ink);rect(X-18,Y-3,37,4,'#856267');rect(X-16,Y-4,33,2,'#cbac84');
          rect(X-14,Y-6,29,2,gold);rect(X-10,Y-7,21,2,'#f3ce87');
          for(const s of [-1,1]){
            rect(X+s*12-1,Y-5,3,6,'#603e30');rect(X+s*12,Y-5,1,4,pale);
            rect(X+s*7-2,Y-2,5,1,'#ffe4a8')
          }
          gem(X,Y+2,6,ink);gem(X,Y+2,5,gold);gem(X,Y+2,3,o.used?ink:c);
          if(!o.used){gem(X,Y+2,1,pale);flame(x,y-25+Math.sin(t*3+x)*2,c)}
          else rect(x-15,y-14,31,1,'#ccb18d')
        }else if(o.type==='fire'){
          View.disc(x,y,17,6,o.used?'#292133':'#ad68f4',.7);
          View.disc(x,y,15,5,ink);View.disc(x,y,12,4,'#554376');
          for(let i=0;i<3;i++){
            rect(x-9+i*2,y-3-i*3,19-4*i,3,ink);rect(x-8+i*2,y-4-i*3,17-4*i,2,i===1?gold:'#917bac')
          }
          rect(x-8,y-15,17,6,ink);rect(x-9,y-15,19,2,gold);gem(x,y-11,2,pale);
          if(!o.used){flame(x-4,y-16,'#a765fb');flame(x+4,y-16,'#a765fb');flame(x,y-20,'#dd94ff')}
        }else if(o.type==='lever'){
          const s=o.used?1:-1;
          rect(x-9,y-7,19,7,ink);rect(x-7,y-6,15,3,gold);
          for(let j=0;j<11;j++)rect(x+s*j*.6-1,y-6-j,3,2,'#d9ceb4');
          gem(x+s*6,y-17,5,ink);gem(x+s*6,y-17,4,o.used?'#746459':'#ff4c46')
        }else{
          rect(x-13,y-41,28,41,ink);rect(x-10,y-46,22,6,ink);
          for(const s of [-1,1])for(let j=0;j<6;j++){
            rect(x+s*13-2,y-7*j-7,5,6,'#71535a');rect(x+s*13-2,y-7*j-7,5,1,gold)
          }
          const open=this.unlocked?clamp((t-this.doorAt)*2.5,0,1):0;
          if(open){
            View.disc(x,y,14,3,'#60f7da',.5);
            for(let i=0;i<9;i++)rect(x-10+i*2,y-40,2,40,'#16444c');
            for(let i=0;i<15;i++)rect(x-9+i*7%19,y-((t*16+i*17)%39),1,2,'#77ddca')
          }
          for(let i=-2;i<=2;i++)rect(x+4*i-1,y-40,2,round(40*(1-open)),'#725761');
          if(!open){
            for(let j=-9;j<=9;j++){
              const v=Math.round(j*.84);
              rect(x+j,y-19+v,1,2,gold);rect(x+j,y-19-v,1,2,gold)
            }
            rect(x-4,y-22,9,8,ink);rect(x-3,y-21,7,6,gold);rect(x,y-20,1,3,ink)
          }
          gem(x,y-43,6,ink);gem(x,y-43,4,this.unlocked?'#95ffe5':gold);
          if(this.unlocked)for(let j=-4;j<=4;j++)rect(x+3-Math.abs(j),y-18+j,3,1,pale)
        }
      };
      if(View.on){g.save();g.translate(round(View.dx(x,o.z)),0);draw();g.restore()}else draw()
    }
    for(const b of this.bones)View.at(b.z,b.x,()=>{
      View.disc(b.x,140,10,3,'#ec8bff',.52);
      for(let i=0;i<6;i++)rect(b.x-8+i*3,137-i%3,4,2,'#dbcdbf');
      rect(b.x-9,129,18,3,ink);rect(b.x-8,130,round(16*(1-b.t/3)),1,'#f196ff')
    });
    for(const a of this.axes){
      const x=a.headX,y=a.headY;
      if(!this.stopped){
        View.disc(a.x,140,39,2,'#fa3638',.5);
        rect(a.x-38,139,77,1,y>118?'#ffb859':'#ff5a46')
      }
      for(let j=0;j<29;j++){
        const u=j/28,X=lerp(a.x,x,u),Y=lerp(13,y,u);
        rect(X-2,Y-2,5,6,ink);rect(X-1,Y-1,j%2?2:3,4,'#958079');rect(X,Y,1,2,ink)
      }
      gem(a.x,13,8,ink);gem(a.x,13,6,gold);gem(a.x,13,3,ink);
      for(let j=-16;j<=16;j++){
        const v=Math.abs(j),lower=round(11-v*v*.035),top=lower-7-round(v*.32)-Math.max(0,6-v);
        rect(x+j,y+top-1,1,lower-top+3,ink);rect(x+j,y+top,1,lower-top,'#625468');
        rect(x+j,y+top,1,1,'#c3884f');rect(x+j,y+lower-5,1,1,'#312235');
        rect(x+j,y+lower-3,1,4,'#bcacaa');rect(x+j,y+lower,1,1,pale)
      }
      rect(x-3,y-11,7,16,ink);
      gem(x,y-4,7,ink);gem(x,y-4,5,gold);gem(x,y-4,3,this.stopped?'#665357':'#ff402b');
    }
  }
};
