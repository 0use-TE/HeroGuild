// Multipliers are based on combat rooms, independent of shops and path length.
// Enemy templates keep their base values, including per-skill damage.
const Balance={
  hero:DATA.balance.hero,
  hearts:DATA.balance.hearts,
  base:{hp:1,damage:1},
  room(stage,index){
    const cfg=DATA.balance.chapters[stage.id],node=stage.path[index];
    if(!node||node.type==='shop')return {mob:this.base,boss:null,clearHeal:0};
    const fights=stage.path.filter(n=>n.type==='fight');
    const boss=node.boss?cfg.boss[node.boss]:null;
    const last=Math.max(0,stage.path.slice(0,index+1).filter(n=>n.type==='fight').length-1);
    const t=last/Math.max(1,fights.length-1);
    // Use either an explicit value per fight or two endpoints for a linear curve.
    const at=values=>values.length===2?values[0]+(values[1]-values[0])*t:values[last];
    return {
      mob:boss&&cfg.summonsUseBossScale?boss:{hp:at(cfg.mob.hp),damage:at(cfg.mob.damage)},
      boss,
      clearHeal:node.type==='fight'?cfg.clearHeal:0
    };
  },
  // Standalone practice, the yard and the item bench use unscaled enemies.
  current(){
    if(Game.mode!=='run'||!Game.run||Game.node!==STAGE().path[Game.run.idx])return null;
    return Game.balance;
  },
  hp(d,room){
    const profile=d.boss?room?.boss:room?.mob;
    return Math.max(1,Math.round(d.hp*(profile||this.base).hp));
  },
  incoming(base,room,source,defence,boots=1){
    // Direct hits carry the enemy. Projectiles from adds carry their template.
    // Unowned area effects use the room boss when one is present.
    const mob=source?.d&&!source.d.boss;
    const profile=(!mob&&room?.boss)||room?.mob||this.base;
    return Math.max(1,Math.round(base*profile.damage*(1-defence)*boots));
  },
  heartOdds(d,fangs){
    const h=this.hearts;
    return (d.armor||d.shield?h.armored:h.normal)+fangs*h.perFang;
  }
};
