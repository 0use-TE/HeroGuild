// Traps in the wide rooms. Where they may stand is in data/rooms.json ("traps": [kind, x] of a piece); some of those places are drawn each time.
// The people of the place know where they are and step round them, but whoever is knocked into one is hurt by it, much more than the hero is.
const TRAP={snap:{dmg:10,foe:30},sack:{dmg:13,foe:38},spike:{dmg:8,foe:24}};
const Traps={
  /** about half of the places that the pieces offer, three at most unless the room says otherwise, never right at the way in */
  lay(tiles,R){W.traps=[];const all=[];for(const t of tiles)for(const[k,x]of R.pieces[t.k].traps||[])all.push({k,x:t.x+(t.flip?t.w-x:x)});
    const far=all.filter(o=>o.x>110).sort(()=>Math.random()-.5);for(const o of far.slice(0,clamp(Math.round(far.length*.6),1,R.traps||3)))if(o.k!=='sack'||!W.traps.some(q=>q.k==='sack'&&Math.abs(q.x-o.x)<110))W.traps.push({...o,y:W.groundAt(o.x),t:rnd(0,2.6),s:0,h:0,hit:new Set})},
  /** those near enough: the hero, unless `foes` only; foes always count when something falls on them, otherwise only while they are being knocked about */
  bite(o,w,h,any,hero=true){const D=TRAP[o.k],B=[o.x-w,o.y-h,o.x+w,o.y+3];Studio.mark(B,'#ffb040');let n=0;
    if(hero&&!o.hit.has(P)&&!P.dead&&overlap(B,P.box())&&hurtHero(D.dmg,sign(P.x-o.x)||-P.dir,o)){o.hit.add(P);n++;if(!Studio.on&&!Game.silent&&!Save.data.told.includes('trap')&&!P.dead){Save.data.told.push('trap');Save.write();UI.toast('把敌人打进陷阱，他们伤得更重')}}
    for(const e of[...W.foes])if(e.hp>0&&!o.hit.has(e)&&!e.d.boss&&(any||this.loose(e))&&overlap(B,boxOf(e,e.d.body))){o.hit.add(e);n++;hurtFoe(e,D.foe,{kb:60,dir:sign(e.x-o.x),by:'left',brk:10})}return n},
  loose:e=>e.stun>0||!!e.air||!!e.kick&&!e.act,
  step(dt){for(const o of W.traps||[]){o.t+=dt;this[o.k](o,dt)}},
  /** jaws in the grass: a click, a moment to jump clear, then they shut. Once */
  snap(o){if(o.s===0){const near=!P.dead&&P.on&&Math.abs(P.x-o.x)<8&&Math.abs(P.y-o.y)<4,foe=W.foes.some(e=>e.hp>0&&!e.d.boss&&e.d.brain!=='fly'&&this.loose(e)&&Math.abs(e.x-o.x)<10&&o.y-e.y<8);if(near||foe){o.s=1;o.t=0;Sound.fx('stamp')}}
    else if(o.s===1&&o.t>(P.dash?.2:.16)){o.s=2;Sound.fx('parry');spark(o.x,o.y-5,8,['#ffffff','#bccbd3'],110,.25);this.bite(o,10,14,false)}},
  /** a sack of grain on a rope: it shakes, then it comes down on whoever is under it, friend or not */
  sack(o,dt){if(o.s===0){if(!P.dead&&Math.abs(P.x-o.x)<15&&P.y>o.y-46){o.s=1;o.t=0;Sound.fx('crack')}}
    else if(o.s===1){if(o.t>.5){o.s=2;o.v=0}}
    else if(o.s===2){o.v+=GRAV*dt;o.h+=o.v*dt;if(o.h>=SACK){o.h=SACK;o.s=3;shake(5);Sound.fx('land');Sound.fx('puff');puff(o.x-8,o.y,6,-1);puff(o.x+8,o.y,6,1);spark(o.x,o.y-6,22,['#f4dc8c','#d09c3c','#e6bf5c'],120,.6,320,2);this.bite(o,15,16,true)}}},
  /** old stakes on a spring that never quite stops: down, a hint, up */
  spike(o){const u=o.t%2.8,s=u<1.5?0:u<2.05?1:2;if(s!==o.s){o.s=s;if(s===0)o.hit.clear();if(Math.abs(o.x-P.x)<150&&s)Sound.fx(s===1?'move':'swing')}if(s===2)this.bite(o,14,15,false)},
  draw(){for(const o of W.traps||[]){if(Math.abs(o.x-cam.x-160)>210)continue;const x=Math.round(o.x),y=o.y;
      if(o.k==='snap'){stamp('tr_snap_'+(o.s===2?1:0),x-17,y-(o.s===2?26:17)+(o.s===1?-1:0));if(o.s===0&&(W.t+o.x)%2.4<.12){g.fillStyle='#ffffff';g.fillRect(x+11,y-11,3,1);g.fillRect(x+12,y-12,1,3)}}
      else if(o.k==='spike')stamp('tr_spike_'+o.s,x-19,y-22);
      else{stamp('tr_hoist',x-34,y-78);const j=o.s===1?Math.round(Math.sin(o.t*60)*1.5):0;g.fillStyle='rgba(20,16,28,.3)';const w=o.s===0?8:12;if(o.s<3)g.fillRect(x-w,y,w*2,2);
        const n=o.s<2?68-SACK-23:7;g.fillStyle='#14101c';g.fillRect(x-1,y-68,3,n);g.fillStyle='#c0a689';g.fillRect(x+(o.s<2?j:0),y-68,1,n);
        if(o.s===3)stamp('tr_sack_1',x-22,y-17);else stamp('tr_sack_0',x-14+j,y-SACK-26+Math.round(o.h));if(o.s===1)this.mark(x,y-SACK-38)}}},
  mark(x,y){g.fillStyle='#14101c';g.fillRect(x-2,y-2,4,11);g.fillStyle='#ff5040';g.fillRect(x-1,y-1,2,6);g.fillRect(x-1,y+6,2,2)}};
const SACK=36;   // how high it hangs
