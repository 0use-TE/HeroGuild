// Going down. A lord: the picture stops and darkens, time runs slow, light breaks out of him, and he bursts. The hero simply falls: a few sparks, dust where he lands, and the room behind him grows a little darker.
const Fall={k:null,t:0,w:0,acc:0,dim:0,
  /** how long the world takes over it (in its own time) before the game goes on */
  LORD:2.6,
  /** effects of our own that must show through the dark */
  own:[],
  put(o,k,w,n,ax,ay,life){const z={t:0,life,fall:true,...o,draw(z){if(z.t>=0)Goo.cell(k,w,o.loop?(z.t*12|0)%n:Math.min(n-1,z.t/life*n|0),z.x,z.y,ax,ay)}};z.ox=z.x;W.zones.push(z);this.own.push(z);return z},
  begin(k,o){Object.assign(this,{k,t:0,w:0,acc:0,dim:0,done:{},own:[],boss:Game.boss,...o});return true},
  lord(e){const c=IMG['fx_end_'+e.id]&&e.id;if(Game.silent||!c||Game.mode!=='run')return false;W.shots=W.shots.filter(s=>s.team==='hero');for(const f of W.foes)if(f!==e)f.warn=0;e.warn=0;hush(2.2,.35);
    this.begin('lord',{e,c,x:e.x,y:e.y,mid:e.y+e.d.body[1]*.55});this.put({x:e.x,y:this.mid,dz:e.dz,back:true},'fx_crack_'+c,150,12,75,64,.86);return true},
  once(k,at){if(this.w<at||this.done[k])return false;return this.done[k]=true},
  /** false: the world stands still for this step */
  tick(dt){this.t+=dt;if(Game.mode!=='run'||Game.boss!==this.boss||this.w>this.LORD+.6){this.k=null;return true}
    this.acc+=this.t<.8?.3:1;if(this.acc<1)return false;this.acc-=1;this.w+=dt;this.lordStep();return true},
  lordStep(){const{e,w,c,x,mid}=this;P.inv=Math.max(P.inv,.2);
    if(w<.86){e.dead=0;e.x=x+((w*30|0)%2?1:-1);e.flash=0;[[.2,-16,-6],[.34,14,-14],[.46,-5,9],[.56,19,4],[.64,-20,-16],[.71,6,-20],[.78,-12,2]].forEach(([at,a,b],i)=>{if(this.once('p'+i,at)){this.put({x:x+a*1.3,y:mid+b,dz:e.dz},'fx_pop_'+c,44,6,22,22,.3);e.flash=.07;Sound.fx('hit');shake(2)}});return}
    if(this.once('end',.86)){e.x=x;e.dead=0;Game.stop=.07;shake(6);Sound.fx('big');Sound.fx('boom');this.put({x,y:this.y+1,dz:e.dz,back:true},'fx_end_'+c,220,10,110,122,.8);if(c==='sking')Goo.splash(x,this.y,true,View.active?e.dz+1:undefined);else spark(x,mid,36,['#fff2b8','#ffc850','#ffffff'],190,.8,160,2)}
    if(c==='gking'&&this.once('smoke',1.1)){Sound.fx('soul');this.put({x,y:this.y-14,dz:e.dz},'fx_smoke',64,16,32,112,1.35)}
    if(this.once('word',1.2))UI.banner('讨伐完成',e.d.name,true)},
  // ---- drawing
  shade(a){g.globalAlpha=1;g.fillStyle=`rgba(8,6,14,${a.toFixed(3)})`;g.fillRect(cam.x-2,cam.y-2,VW+4,VH+4)},
  /** between the room and those who fight in it */
  behind(){if(P.dead&&Game.mode==='run')return this.shade(Math.min(.42,P.anim));if(!this.k)return;const a=this.w<.86?.66:clamp(.66*(1-(this.w-.86)/.5),0,1);if(a>0)this.shade(a)}};
