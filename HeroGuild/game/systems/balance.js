// Multipliers are based on combat rooms, independent of shops and path length.
// Enemy templates keep their base values, including per-skill damage.
const Balance={
  hero:DATA.balance.hero,
  hearts:DATA.balance.hearts,
  base:{hp:1,damage:1},
  room(stage,index){
    const {mob,boss}=DATA.balance, path=stage.path, node=path[index];
    if(node?.type==='boss'){
      const scale=path.slice(index+1).some(n=>n.type==='boss')?boss.mid:boss.final;
      return {mob:scale,boss:scale,clearHeal:0};
    }
    if(node?.type!=='fight')return {mob:this.base,boss:null,clearHeal:0};
    // Sample the same six points in every chapter. Only normal fights count.
    const fights=path.filter(n=>n.type==='fight');
    const ordinal=path.slice(0,index).filter(n=>n.type==='fight').length;
    const at=values=>{
      const x=ordinal*(values.length-1)/Math.max(1,fights.length-1);
      const i=Math.floor(x);
      return x===i?values[i]:values[i]+(values[i+1]-values[i])*(x-i);
    };
    return {mob:{hp:at(mob.hp),damage:at(mob.damage)},boss:null,clearHeal:0};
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
    const d=source?.d;
    const mob=d?!d.boss:!!room&&!room.boss;
    const profile=(!mob&&room?.boss)||room?.mob||this.base;
    // Boss rooms already include the reduction for summons. Check the
    // template so breaking a shield cannot change its owner's damage.
    const armored=mob&&room&&!room.boss&&(d?.armor||d?.shield);
    const scale=profile.damage*(armored?DATA.balance.mob.armoredScale:1);
    const hit=Math.max(1,Math.round(base*scale*(1-defence)*boots));
    return mob?Math.min(hit,DATA.balance.mob.maxHit):hit;
  },
  heartOdds(d,fangs){
    const h=this.hearts;
    return (d.armor||d.shield?h.armored:h.normal)+fangs*h.perFang;
  }
};
