// plays whole runs without drawing. skill 0..1 = how often it reacts to a warning
window.bot=(runs,skill=.6,opt={})=>{const G=guildGame,{P,W,Game,Input}=G,out=[];Game.hold=true;Game.silent=true;const keep=JSON.stringify(G.Save.data);
 const hold=(a,v)=>{if(v&&!Input.held(a))Input.press(a);else if(!v)Input.release(a)};
 for(let r=0;r<runs;r++){UI.close();Game.camp();let n=0,room=-9,rt=0,stuck=null,react=0,log=[],hp0=P.hp;Game.run.gear=[...(opt.gear||[])];if(opt.stage!==undefined)Game.run.stage=opt.stage;
  while(n++<60*60*25){if(UI.modal){if(UI.modal==='gear'){UI.close();Game.cleared&&0;W.things=W.things.filter(t=>t.door||t.spirit)}else break}
   if(room!==Game.run.idx){log.push([Game.run.idx,W.room,Math.round(rt/60),Math.round(hp0-P.hp)]);room=Game.run.idx;rt=0;hp0=P.hp}if(++rt>60*200){stuck=[W.room,Game.phase,Math.round(P.x),Math.round(P.y),W.foes.map(e=>[e.id,Math.round(e.x),Math.round(e.y),e.hp])];break}
   const T=Game.run.tool;if(T&&T.cd<=0&&n%30===0&&W.foes.length&&Math.random()<skill*.5)Input.press('tool');
   const F=W.foes.filter(e=>e.hp>0).sort((a,b)=>Math.abs(a.x-P.x)-Math.abs(b.x-P.x)),f=F[0];let L=0,R=0;hold('attack',false);
   if(f){const d=f.x-P.x,ad=Math.abs(d),rng=P.spirit().id==='archer'?90:24+(f.d.boss?12:0),danger=F.some(e=>e.warn>.05&&e.warn<.2&&Math.abs(e.x-P.x)<(e.act&&e.act.A.rush?115:70))||W.shots.some(s=>s.team==='foe'&&Math.abs(s.x-P.x)<26&&Math.abs(s.y-P.y)<30);
     if(danger&&!react){react=30;if(Math.random()<skill){Input.press('dash');L=d>0;R=d<0}}react=Math.max(0,react-1);
     if(!react||react<18){if(ad>rng){R=d>0;L=d<0}else{if(d*P.dir<0){R=d>0;L=d<0}else hold('attack',true);if(n%50===0)Input.press('skill'+(1+Math.floor(Math.random()*3)));if(n%50===(n%100<50?4:42))for(const i of[1,2,3])hold('skill'+i,false);if(P.swapCd<=0&&n%20===0){Input.press('swap')}}}
     if(P.on&&f.y<P.y-20&&ad<60&&n%40===0){Input.press('jump')}if(!P.on&&P.vy>-20&&f.y<P.y-14&&n%14===0)Input.press('jump');if(P.on&&P.on!=='ground'&&f.y>P.y+16){hold('down',true);Input.press('jump')}else hold('down',false)}
   if(f&&f.y<P.y-46&&W.plats.length){const o=W.plats.filter(p=>p.y<P.y-10&&p.y>P.y-76&&p.y>=f.y-4).sort((a,b)=>Math.abs(a.x+a.w/2-f.x)+Math.abs(a.x+a.w/2-P.x)*.5-Math.abs(b.x+b.w/2-f.x)-Math.abs(b.x+b.w/2-P.x)*.5)[0];if(o){const d=clamp(P.x,o.x+8,o.x+o.w-8)-P.x;L=d<-3;R=d>3;if(Math.abs(d)<30&&(P.on&&n%12===0||!P.on&&P.vy>-30&&P.y>o.y&&n%9===0))Input.press('jump')}}
   if(f);else if(Game.mode==='camp'){if(W.room==='hall')Town.place('town',130,140);else if(P.x<78)Game.next('stone');else L=true}
   else if(['clear','idle'].includes(Game.phase)){const t=W.things.find(t=>!t.door&&t.r&&!t.seen&&(t.spirit||Game.node.gift||Game.phase==='clear'||(t.heal?P.hp<ST.maxHp-25&&Game.run.gold>=t.price:t.x<175&&Game.run.gold>=80)))||W.things.find(t=>t.door);
     if(t){const d=t.x-P.x;if(Math.abs(d)>5){R=d>0;L=d<0;}else if(P.on&&n%12===0){if(t.spirit){t.seen=1;if(Math.random()<.4){t.use.call(t);const o=W.things.at(-1);if(o.spirit)o.seen=1}else if(t.alt)t.alt.call(t)}else{t.seen=1;t.use.call(t);for(const o of W.things)if(o.tool)o.seen=1}}}}
   if((L||R)&&P.on&&P.x===window._px&&n%8===0)Input.press('jump');window._px=P.x;hold('left',!!L);hold('right',!!R);UI.target=null;G.step();hold('jump',P.vy<0)}
  out.push({end:Game.phase,room:Game.run.idx,min:+(Game.run.time/60).toFixed(1),hp:Math.round(P.hp),merit:Game.run.merit,gear:Game.run.gear.length,sp:P.spirits.map(s=>s.id).join(' '),swaps:Game.stat.swaps,breaks:Game.stat.breaks,stuck,log:opt.log?log:undefined})}
 UI.close();for(const k in KEYS)Input.release(k);G.Save.data=JSON.parse(keep);G.Save.write();Game.hold=false;Game.silent=false;Game.camp();return out};
