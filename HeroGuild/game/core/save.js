// The only place that touches storage. Swap these two functions to move saves to a server or a desktop file.
const SAVE_KEY='heroguild.save',SAVE_VERSION=1;
const freshSave=()=>({v:SAVE_VERSION,merit:0,rank:0,relics:[],seen:['sw'],team:['sw'],slain:[],told:[],runs:0,wins:0,best:0,muted:false,quiet:false,brew:{},tools:[],tool:'bomb',found:[],run:null,film:false});
const Save={data:freshSave(),ok:true,
  load(){try{const s=JSON.parse(localStorage.getItem(SAVE_KEY)||'null');if(s&&s.v===SAVE_VERSION){this.data={...freshSave(),...s};this.refund(s);this.renew();this.data.seen=[...new Set([...freshSave().seen,...this.data.seen])];this.data.team=freshSave().team}}catch(e){this.ok=false}return this.data},
  /** the old +5% upgrades are gone: what was paid for them comes back as merit */
  refund(s){const C={body:[20,35,55,80,110],blade:[25,40,60,85,120],plate:[25,45,70],mind:[30,55,90],purse:[15,30,50],stone:[120]};for(const k in s.guild||{})for(let i=0;i<s.guild[k];i++)this.data.merit+=(C[k]||[])[i]||0;if(s.guild){delete this.data.guild;this.write()}},
  /** trinkets that are no longer made: what the smith was paid comes back. The axe became the bottle of wind */
  renew(){const D=this.data,GONE={judge:60,hunter:60,whistle:60},old=D.relics.filter(k=>GONE[k]);if(old.length){for(const k of old)D.merit+=GONE[k];D.relics=D.relics.filter(k=>!GONE[k])}if(D.run?.run?.gear)D.run.run.gear=D.run.run.gear.filter(k=>k!=='whistle');const new_=k=>k==='axe'?'gust':k,was=JSON.stringify([D.tools,D.tool]);D.tools=D.tools.map(new_);D.tool=new_(D.tool);if(D.run&&D.run.run&&D.run.run.tool)D.run.run.tool.id=new_(D.run.run.tool.id);if(old.length||was!==JSON.stringify([D.tools,D.tool]))this.write()},
  write(){try{localStorage.setItem(SAVE_KEY,JSON.stringify(this.data));this.ok=true}catch(e){this.ok=false}},
  reset(){this.data=freshSave();this.write()}};
