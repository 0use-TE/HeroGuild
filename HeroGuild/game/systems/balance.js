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
    // Summons use the last regular fight's stats, even during a boss fight.
    const last=stage.path.slice(0,index+1).filter(n=>n.type==='fight').length-1;
    const t=Math.max(0,last)/Math.max(1,fights.length-1);
    const at=([start,end])=>start+(end-start)*t;
    return {
      mob:{hp:at(cfg.mob.hp),damage:at(cfg.mob.damage)},
      boss:node.boss?cfg.boss[node.boss]:null,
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
