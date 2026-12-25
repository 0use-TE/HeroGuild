// Burial chambers shared by the closing film and the Dev rooms. Paint the masonry once on the game's 320 px grid.
const CryptArt={
  rooms:new Map(),
  wall(id,width){
    if(this.rooms.has(id))return this.rooms.get(id);
    const sheet=document.createElement('canvas');sheet.width=width;sheet.height=180;
    const c=sheet.getContext('2d'),round=Math.round,fire=id==='axes',deep=id==='vigil',mid=width/2,
      floor=deep?87:140,ink='#0e0c1a',gold='#a8743d',light='#ffdb88',
      [dark,stone,lit,hi,accent,flare]=fire?['#24131e','#452431','#724039','#a35c42','#ee5925','#ffd46a']:
        deep?['#1c1937','#312e57','#514876','#7973af','#944de3','#ecbdff']:
        ['#131f2e','#223848','#385466','#648294','#23b399','#aaffdf'];
    let seed=129;
    const roll=n=>{seed=(seed*16807)%2147483647;return Math.floor(n*seed/2147483647)};
    const box=(x,y,w,h,k)=>{c.fillStyle=k;c.fillRect(round(x),round(y),w,h)};
    const dot=(x,y,k)=>box(x,y,1,1,k);
    function line(x,y,a,b,k,w=1){
      const n=Math.ceil(Math.hypot(x-a,y-b))||1;
      for(let i=0;i<=n;i++)box(lerp(x,a,i/n),lerp(y,b,i/n),w,w,k);
    }
    function disc(x,y,r,k){for(let v=-r;v<=r;v++){const w=round(Math.sqrt(r*r-v*v));box(x-w,y+v,2*w+1,1,k)}}
    function glow(x,y,r,col){
      const l=c.createRadialGradient(x,y,0,x,y,r);l.addColorStop(0,col);l.addColorStop(1,col.slice(0,7)+'00');box(x-r,y-r,r*2,r*2,l)
    }
    function arc(x,y,r,k,w=1,n=2){
      for(let j=0;j<r*7;j++){
        const a=j*Math.PI*n/(r*7);
        box(x+Math.cos(a)*r,y-Math.sin(a)*r,w,w,k)
      }
    }
    function brick(x,y,w,h,b=stone,t=lit){
      box(x,y,w,h,ink);box(x+1,y+1,w-2,h-2,b);box(x+1,y+1,w-2,1,t);
      box(x+1,y+2,1,h-3,t);box(x+w-2,y+2,1,h-2,dark);
      for(let i=0;i<w/4;i++)dot(x+2+roll(w-4),y+2+roll(h-3),roll(3)?dark:t);
    }
    function post(x,h){
      box(x-10,-2,21,h+2,ink);
      for(let i=h-19;i>-16;i-=14)brick(x-8,i,17,14);
      for(const s of [-1,1]){box(x+s*6,0,2,h-17,dark);box(x+s*6-1,0,1,h-17,lit)}
      for(const [y,w] of [[h-23,21],[h-19,19],[h-10,23],[h-6,27],[25,25],[31,21]])brick(x-(w>>1),y,w,6);
      box(x-8,37,17,2,gold);box(x-6,39,13,1,ink);
      for(let i=0;i<11;i++){const w=5-Math.abs(i-5);box(x-w,33+i,2*w+1,1,i<6?gold:'#694531')}
      box(x-1,36,3,4,ink);dot(x,37,flare);
    }
    function skull(x,y,s,k,shadow,eye){
      const a=['....bbbbbb....','..bbwwwwwwbb..','.bwwwwwwwwwsb.','bwwwwwwwwwwssb','bwwwwwwwwwsssb','bwwwwwwwwwwssb','bwbbbbwwbbbbwb','bsbeebssbbeesb','bsbbbssssbbbsb','.bssswbbwsssb.','..bbwsbbswbb..','...bwsswwsb...','...bsbsbsbb...','....bbbbbb....'];
      const pal={b:ink,w:k,s:shadow,e:eye};
      a.forEach((row,i)=>[...row].forEach((v,j)=>{if(pal[v])box(x+(j-7)*s,y+i*s,s,s,pal[v])}))
    }
    function arch(x,y,r){
      for(let i=0;i<9;i++){
        const k=[ink,lit,stone,stone,dark,lit,dark,ink,gold][i];
        arc(x,y,r-i,k,1,1);for(const s of [-1,1])box(x+(r-i)*s,y,1,floor-y,k)
      }
      for(let i=1;i<14;i++){
        const a=i*Math.PI/14;
        line(x+Math.cos(a)*r,y-Math.sin(a)*r,x+Math.cos(a)*(r-7),y-Math.sin(a)*(r-7),ink)
      }
      brick(x-4,y-r-2,10,12,lit,hi);
    }
    function chain(x,y,X,Y,sag){
      const length=Math.round(Math.hypot(X-x,Y-y)/4);
      for(let i=0;i<=length;i++){
        const t=i/length,u=lerp(x,X,t),v=lerp(y,Y,t)+sag*4*t*(1-t);
        box(u-1,v-2,3+(i%2),5,ink);box(u,v-1,1,2,i%2?lit:dark);dot(u-1,v-2,hi);
      }
    }
    box(0,0,width,180,ink);
    for(let i=0;i<floor;i+=10)for(let x=i%20?-13:0;x<width;x+=26)brick(x,i,26,10,roll(4)?dark:stone,stone);
    const arches=fire?[54,166,278,390]:[mid-110,mid,mid+110];
    for(const x of arches){
      const main=x===mid,r=main?(deep?50:57):39,y=deep?50:fire?66:76;
      disc(x,y,r-5,ink);box(x-r+5,y,2*r-9,floor-y,ink);
      c.save();c.beginPath();c.arc(x,y,r-7,Math.PI,Math.PI*2);c.lineTo(x+r-7,floor);c.lineTo(x-r+7,floor);c.clip();
      glow(x,y+24,r+20,accent+'c9');
      if(fire){
        for(let i=0;i<80;i++){
          const u=x+roll(70)-35,v=floor-roll(50);
          box(u,v,2,55,roll(2)?'#b23019':'#d94b19');box(u,v+7,2,48,'#ff862e');
        }
        for(let i=-30;i<=30;i+=8){box(x+i,y-32,4,110,ink);box(x+i,y-32,1,110,lit)}
        for(const v of [y-4,y+27,y+54])brick(x-38,v,77,6);
      }else{
        for(let i=0;i<30;i++){
          const u=x+roll(110)-55,v=y-34+roll(28);
          line(u,y-58,u,v,dark,3);line(u+1,v,u+1,v+roll(18),dark);
        }
        for(let i=0;i<3;i++){
          const yy=y+25+i*14;
          for(let u=x-62;u<x+60;u+=7+roll(7)){
            const v=yy-roll(20);box(u,v,6,58,i===2?ink:dark);
            box(u+2,v-4,2,6,dark);dot(u+2,v+3,accent);
          }
        }
        for(let i=0;i<80;i++)dot(x-49+roll(98),y-30+roll(75),roll(5)?accent:flare);
      }
      c.restore();arch(x,y,r);
      if(main){
        const cy=deep?43:64;
        glow(x,cy,50,accent+'99');
        for(const r of [27,29,36,38])arc(x,cy,r,r===36?gold:accent);
        for(let i=0;i<44;i++){
          const a=i*Math.PI/22,q=i%4?33:39;
          line(x+30*Math.cos(a),cy+30*Math.sin(a),x+q*Math.cos(a),cy+q*Math.sin(a),i%4?gold:light);
        }
        if(deep){
          // A hooded stone keeper holding the eclipse between its hands.
          for(let i=0;i<65;i++){
            const w=Math.min(22,4+Math.floor(i*.75))+Math.max(0,i-31);
            box(x-w,cy-19+i,w*2+1,1,ink);
            for(const s of [-1,1]){
              box(x+s*w-1,cy-19+i,3,1,lit);
              dot(x+s*(w-4),cy-19+i,gold);
              if(i>26)box(x+s*Math.round((i-26)*.56)-2,cy-19+i,5,1,stone)
            }
          }
          skull(x,cy-7,1,'#b5a6cf','#695883',flare);
          for(const s of [-1,1])for(let i=0;i<4;i++)line(x+s*(17-i),cy+31+i,x+s*(6-i),cy+24+i,hi,2);
          disc(x,cy+21,7,gold);disc(x,cy+21,6,ink);arc(x,cy+21,5,flare);glow(x,cy+21,23,accent+'bb');
        }else{
          skull(x,cy-13,2,'#abc4bc','#52707a',flare);
          for(const s of [-1,1]){
            for(let i=0;i<10;i++)line(x+s*13,cy+i,x+s*(19+i*.7),cy-21+i,stone,3);
            line(x+s*12,cy,x+s*25,cy-14,gold);
            glow(x+s*7,cy+2,10,accent+'bf')
          }
          for(let i=-2;i<=2;i++){const X=x+i*5;line(X,cy-11,X+i*2,cy-18-(i===0?5:0),gold,3);dot(X+i*2,cy-18-(i===0?5:0),light)}
          box(x-12,cy-12,26,3,gold);box(x-12,cy-12,26,1,light);
          for(let j=0;j<6;j++)brick(x-24-j*6,94+j*7,48+12*j,8);
        }
      }
    }
    for(const x of fire?[0,110,222,334,444]:[4,mid-60,mid+60,width-4])post(x,floor);
    for(const s of [-1,1]){
      const x=s===1?0:width-1;chain(x,8,x+s*100,1,31);chain(x+s*28,-4,x+s*28,48,0);
      for(let i=0;i<24;i++){
        const X=x+s*roll(98),y=roll(13);box(X,0,2,y,ink);box(X,y,1,roll(15),ink)
      }
    }
    // Staggered blocks, worn edges, inset brass strips and rubble.
    box(0,floor,width,60,dark);
    for(let j=0;j<12;j++)for(let x=j%2?-14:0;x<width;x+=28)
      brick(x,floor+8*j,28,8,j===0||deep&&j<8?stone:dark,j===0?hi:lit);
    for(const v of [floor,floor+(deep?63:7)]){
      box(0,v,width,1,hi);box(0,v+2,width,1,dark);box(0,v+4,width,1,ink);
      for(let u=0;u<width;u+=23)box(u,v+1,2,3,gold);
    }
    if(deep){
      for(let j=0;j<2;j++)for(let i=0;i<380;i++){
        const a=i*.0166;dot(mid+(46+j*3)*Math.cos(a),floor+31+(18+j*2)*Math.sin(a),j?gold:hi);
      }
      for(let j=0;j<8;j++)line(mid,floor+31,mid+40*Math.cos(j*Math.PI/4),floor+31+15*Math.sin(j*Math.PI/4),lit);
    }
    for(let i=0;i<width/4;i++){
      const x=roll(width),y=floor-1-roll(3);
      box(x,y,2+roll(4),floor-y,roll(3)?dark:lit);dot(x,y,hi)
    }
    for(const x of [8,15,width-33,width-11])skull(x,floor-12,1,lit,stone,gold);
    for(const x of fire?[54,166,278,390]:[28,width-28]){
      const y=fire?floor-14:50;
      glow(x,y,32,fire?'#ff641c77':'#ffaa4266');
      if(!fire){box(x-4,y-4,9,13,ink);box(x-3,y-2,7,9,gold);box(x-1,y-1,3,7,'#fff6be');box(x-5,y-5,11,2,lit);box(x-5,y+7,11,2,stone)}
    }
    for(let y=153;y<180;y++)box(0,y,width,1,'rgba(7,5,17,'+((y-152)/31)+')');
    this.rooms.set(id,sheet);
    return sheet;
  }
};
