// The picture, on Phaser 4. The world is a 320x180 WebGL canvas that is only ever enlarged by whole numbers (UI.fit), so every pixel of a character is the same size on the screen.
// Painter turns what the game modules draw each frame into pooled Phaser images, rectangles and shapes, each on a whole pixel. Units: setTransform(1..) counts half pixels (menu, town, halls), setTransform(2..) whole ones (fights).
class Painter{
  constructor(scene){Object.assign(this,{scene,items:[],n:0,shapes:[],m:0,stack:[],keys:new WeakMap,colors:{},made:0,webgl:scene.game.renderer.type===Phaser.WEBGL});
    const c=document.createElement('canvas');c.width=c.height=2;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,2,2);scene.textures.addCanvas('dot',c);this.reset()}
  reset(){this.a=this.d=1;this.e=this.f=0;this.globalAlpha=1;this.fillStyle='#000';this.globalCompositeOperation='source-over';this.box=null;this.flat=null}
  /** a new frame: everything is taken back into the pool */
  begin(){this.was=this.n;this.wasShapes=this.m;this.n=this.m=0;this.stack.length=0;this.reset()}
  end(){for(let i=this.n;i<this.was;i++)this.items[i].setVisible(false);for(let i=this.m;i<this.wasShapes;i++)this.shapes[i].setVisible(false)}
  save(){this.stack.push([this.a,this.d,this.e,this.f,this.globalAlpha,this.fillStyle,this.globalCompositeOperation,this.box])}
  restore(){const s=this.stack.pop();if(s)[this.a,this.d,this.e,this.f,this.globalAlpha,this.fillStyle,this.globalCompositeOperation,this.box]=s}
  setTransform(a,b,c,d,e,f){this.a=a/2;this.d=d/2;this.e=e/2;this.f=f/2}
  translate(x,y){this.e+=this.a*x;this.f+=this.d*y}scale(x,y){this.a*=x;this.d*=y}
  color(s){return this.colors[s]||(this.colors[s]=(()=>{let m=/^rgba?\(([^)]+)\)/.exec(s);if(m){const[r,g,b,a=1]=m[1].split(',').map(Number);return[(r<<16)|(g<<8)|b,a]}s=s.slice(1);if(s.length===3)s=[...s].map(c=>c+c).join('');return[parseInt(s.slice(0,6),16),1]})())}
  key(im){let k=this.keys.get(im);if(!k){k='t'+this.made++;const T=this.scene.textures;if(im instanceof HTMLCanvasElement)T.addCanvas(k,im);else T.addImage(k,im);this.keys.set(im,k)}return k}
  next(){let o=this.items[this.n];if(!o){o=this.scene.add.image(0,0,'dot').setOrigin(0).setDepth(this.n);this.items[this.n]=o}this.n++;return o.setVisible(true).setBlendMode(this.globalCompositeOperation==='lighter'?Phaser.BlendModes.ADD:Phaser.BlendModes.NORMAL)}
  /** without WebGL there is no tint, so a one-colour copy of the sheet is made once and kept */
  solid(im,c){const k=this.key(im)+'/'+c;let o=this.colors[k];if(!o){o=document.createElement('canvas');o.width=im.width;o.height=im.height;const x=o.getContext('2d');x.drawImage(im,0,0);x.globalCompositeOperation='source-in';x.fillStyle='#'+c.toString(16).padStart(6,'0');x.fillRect(0,0,o.width,o.height);this.colors[k]=o}return o}
  tint(o,c){if(c==null)o.clearTint();else o.setTint(c).setTintMode(Phaser.TintModes.FILL)}
  fillRect(X,Y,W,H){let[c,al]=this.color(this.fillStyle);al*=this.globalAlpha;if(al<=0||!W||!H)return;let x=Math.floor(Math.min(this.a*X,this.a*(X+W))+this.e+.01),y=Math.floor(Math.min(this.d*Y,this.d*(Y+H))+this.f+.01),w=Math.max(1,Math.round(Math.abs(this.a*W))),h=Math.max(1,Math.round(Math.abs(this.d*H)));
    const b=this.box;if(b){const r=Math.min(x+w,b[2]),q=Math.min(y+h,b[3]);x=Math.max(x,b[0]);y=Math.max(y,b[1]);w=r-x;h=q-y;if(w<=0||h<=0)return}if(x>=VW||y>=VH||x+w<=0||y+h<=0)return;
    const o=this.next();if(this.webgl){o.setTexture('dot');this.tint(o,c)}else{const k='c'+c;if(!this.scene.textures.exists(k)){const v=document.createElement('canvas');v.width=v.height=2;const z=v.getContext('2d');z.fillStyle='#'+c.toString(16).padStart(6,'0');z.fillRect(0,0,2,2);this.scene.textures.addCanvas(k,v)}o.setTexture(k)}o.setFlipX(false).setPosition(x,y).setScale(w/2,h/2).setAlpha(Math.min(1,al))}
  drawImage(im,...v){if(v.length<8)v=[0,0,im.width,im.height,v[0],v[1],v[2]||im.width,v[3]||im.height];let[sx,sy,sw,sh,X,Y,W,H]=v,w=Math.max(1,Math.round(Math.abs(this.a)*W)),h=Math.max(1,Math.round(Math.abs(this.d)*H)),x=Math.floor(this.a*X+this.e+.01),y=Math.floor(this.d*Y+this.f+.01);const flip=this.a<0;if(flip)x-=w;
    if(x>=VW||y>=VH||x+w<=0||y+h<=0||this.globalAlpha<=0)return;const b=this.box;if(b){const kx=sw/w,ky=sh/h,l=Math.max(0,b[0]-x),t=Math.max(0,b[1]-y),r=Math.max(0,x+w-b[2]),q=Math.max(0,y+h-b[3]);if(l+r>=w||t+q>=h)return;sx+=(flip?r:l)*kx;sy+=t*ky;sw-=(l+r)*kx;sh-=(t+q)*ky;x+=l;y+=t;w-=l+r;h-=t+q}
    if(this.flat!=null&&!this.webgl)im=this.solid(im,this.flat);
    const k=this.key(im),T=this.scene.textures.get(k),F=sx+','+sy+','+sw+','+sh;if(!T.has(F))T.add(F,0,sx,sy,sw,sh);const o=this.next();o.setTexture(k,F);this.tint(o,this.flat);o.setFlipX(flip).setPosition(x,y).setScale(w/sw,h/sh).setAlpha(Math.min(1,this.globalAlpha))}
  // shapes: shafts of light, and one rectangular window (clip) for the view through the town gate
  beginPath(){this.path=[]}moveTo(x,y){this.path.push({x:this.a*x+this.e,y:this.d*y+this.f})}lineTo(x,y){this.moveTo(x,y)}
  rect(x,y,w,h){this.clipTo=[Math.round(this.a*x+this.e),Math.round(this.d*y+this.f),Math.round(this.a*(x+w)+this.e),Math.round(this.d*(y+h)+this.f)]}clip(){this.box=this.clipTo}
  fill(){let s=this.shapes[this.m];if(!s)s=this.shapes[this.m]=this.scene.add.graphics();this.m++;const[c,al]=this.color(this.fillStyle);s.clear().setVisible(true).setDepth(this.n-.5).setBlendMode(this.globalCompositeOperation==='lighter'?Phaser.BlendModes.ADD:Phaser.BlendModes.NORMAL).fillStyle(c,al*this.globalAlpha).fillPoints(this.path,true)}
}
let g=null;   // the painter; set when Phaser is up
