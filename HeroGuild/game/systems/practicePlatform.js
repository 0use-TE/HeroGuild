// The practice deck hangs from the market awning. Its bright top edge is
// exactly the one-way floor at (x,y). Cache the wood grain and ironwork.
function drawPracticePlatform(x,y){
  const hang=24;
  if(!drawPracticePlatform.image){
    const sheet=document.createElement('canvas');
    sheet.width=80;sheet.height=hang+10;
    const ctx=sheet.getContext('2d');
    function rect(a,b,w,h,c){ctx.fillStyle=c;ctx.fillRect(a,b+hang,w,h)}
    const ink='#1a1421',iron='#49445b',steel='#988c86',wood='#895039',dark='#50303a';
    // The right-hand fittings are nearest the lantern.
    for(const u of [7,72]){
      const light=u<40?'#dbad72':'#ffe0a0',shade=u<40?'#88533b':'#b27543';
      rect(u-1,-22,3,22,ink);
      rect(u,-22,1,22,shade);
      for(let i=-20;i<-2;i+=3){
        rect(u-1,i+1,1,1,shade);rect(u,i,1,1,light);
      }
      for(const v of [-23,-4]){
        rect(u-2,v,5,4,ink);rect(u-1,v+1,3,2,iron);
        rect(u-1,v+1,2,1,steel);rect(u+1,v+1,1,1,light);
      }
      rect(u-3,-24,7,2,ink);rect(u-2,-24,5,1,shade);
      rect(u-2,-1,5,1,iron);
    }
    // Two hewn timbers, staggered joints and an ochre sunlit lip.
    rect(0,0,80,8,ink);
    rect(1,1,78,5,wood);rect(1,1,78,2,'#c07b49');
    rect(1,0,78,1,'#f1bf78');rect(56,0,23,1,'#ffdc91');
    rect(1,3,78,1,'#633636');rect(1,6,78,1,dark);
    for(const [a,b,w] of [[12,2,5],[18,1,3],[28,2,9],[35,1,4],[47,2,6],[61,1,7],
                          [9,5,4],[21,4,8],[34,5,8],[48,4,5],[58,5,8]]){
      rect(a,b,w,1,b<3?'#a0603f':'#683736');
    }
    for(const a of [24,54]){
      rect(a,0,1,3,dark);rect(a+1,0,1,2,'#ffd487');
      rect(a-7,4,1,3,ink);rect(a-6,4,1,2,'#ad6442');
    }
    // Chamfered metal caps, suspension straps and headed rivets.
    for(const a of [0,5,37,70,76]){
      const end=a===0||a===76,w=end?4:5;
      rect(a,0,w,8,ink);rect(a+1,1,w-2,5,iron);
      rect(a+1,0,w-2,1,a>=70?'#ffe4aa':'#d2c4ac');
      rect(a+1,1,1,5,steel);
      if(end){rect(a+1,6,2,1,iron);continue}
      rect(a+1,2,3,3,ink);rect(a+1,2,2,2,'#b16b40');
      rect(a+1,2,2,1,'#ffd580');rect(a+1,2,1,1,'#fff2c1');
      rect(a+1,6,3,1,steel);rect(a+1,8,3,1,ink);
    }
    drawPracticePlatform.image=sheet;
  }
  g.drawImage(drawPracticePlatform.image,x,y-hang);
}
