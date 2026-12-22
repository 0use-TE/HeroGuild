// The only place that touches storage. Swap these two functions to move saves to a server or a desktop file.
const SAVE_KEY='heroguild.save',SAVE_VERSION=1;
const freshSave=()=>({v:SAVE_VERSION,merit:0,rank:0,guild:{},seen:['sw','soldier'],team:['sw','soldier'],slain:[],runs:0,wins:0,best:0,muted:false,quiet:false});
const Save={data:freshSave(),ok:true,
  load(){try{const s=JSON.parse(localStorage.getItem(SAVE_KEY)||'null');if(s&&s.v===SAVE_VERSION)this.data={...freshSave(),...s}}catch(e){this.ok=false}return this.data},
  write(){try{localStorage.setItem(SAVE_KEY,JSON.stringify(this.data));this.ok=true}catch(e){this.ok=false}},
  reset(){this.data=freshSave();this.write()}};
