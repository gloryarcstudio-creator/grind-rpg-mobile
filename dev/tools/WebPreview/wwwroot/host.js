// Рисует то, что считает игра на C#: 3D через three.js, интерфейс на втором холсте.
import{World}from'./world.js';
import{Sound}from'./sound.js';
import{Pack,unwrap,files,tally}from'./pack.js';
const $=i=>document.getElementById(i),stage=$('stage'),glc=$('gl'),uic=$('ui'),ctx=uic.getContext('2d'),test=new URLSearchParams(location.search).has('test');
const bar=p=>document.querySelector('#bar i').style.width=p+'%';
const F=v=>{const u=v.slice();return new Float32Array(u.buffer,u.byteOffset,u.byteLength>>2)};
const tex=new Map(),texts=[],ready=new Map(),sound=Sound();
const world=World(glc),gl=world.gl;
// picked — во сколько раз мельче рисовать 3D по выбору игры, spare — запас на случай, если и этого мало
let W,H,R,picked=1,spare=1;const fit=()=>world.size(W*picked*spare,H*picked*spare);
let more;const later=new Promise(r=>more=r).then(()=>icons('rest')); // остальные значки: качаются, когда игра уже открылась
const host={
 mesh:world.mesh,free:world.free,live:world.live,rig:world.rig,param:world.param,env:v=>world.env(F(v)),
 map(kind,name,id){if(name!=='_Tread')world.map(kind,name,tex.get(id));},
 raw(id,w,h,v){world.raw(id,w,h,v.slice());},
 texture(id,w,h,v){const c=tex.get(id)||document.createElement('canvas'),d=new Uint8ClampedArray(v.slice());c.width=w;c.height=h;c.getContext('2d').putImageData(new ImageData(d,w,h),0,0);c.raw=d;tex.set(id,c);},
 icon(id,name){let i=ready.get(name);if(!i){i=new Image();if(name.startsWith('Loading/'))i.src='loading/'+name.slice(8)+(name.startsWith('Loading/back')?'.jpg':'.webp');else if(name.startsWith('Far/'))i.src='far/'+name.slice(4)+'.webp';else if(name.startsWith('Atlas/'))i.src='atlas/'+name.slice(6)+(name==='Atlas/clouds'?'.webp':'.jpg');else later.then(m=>{const w=m.get(name);if(w)i.src=w.src;else console.warn('нет картинки '+name);});}tex.set(id,i);},
 text(id,s){texts[id]=s;},want:name=>pack.want(name),
 voice:(...a)=>sound.voice(...a),gain:(id,v)=>sound.gain(id,v),hush:id=>sound.hush(id),clock:()=>performance.now()/1000,
 get(k){try{return test?self.presave?.[k]??null:localStorage.getItem(k)}catch{return null}},set(k,v){try{if(k==='copy'){self.copied=v;navigator.clipboard?.writeText(v).catch(()=>{});return;}if(k==='quit'){if(!test)location.reload();return;}if(test)return;v==null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch{}},
 frame(o,n,b,bn,u,un,c){c=F(c);if(c[28]!==picked){picked=c[28];fit();}if(!self.blind)world.draw(F(o),n,F(b),bn,c);paint(F(u),un);if(self.clash)self.clash(F(u),un,texts,lines,ctx,uic);}
};
const tints=new Map();
function tinted(id,r,g,b){const i=tex.get(id);if(r>.99&&g>.99&&b>.99)return i;const q=v=>Math.round(v*31),key=id+'_'+q(r)+'_'+q(g)+'_'+q(b);let c=tints.get(key);if(!c){if(!i.width||i.complete===false)return i;c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);x.globalCompositeOperation='multiply';x.fillStyle=`rgb(${r*255},${g*255},${b*255})`;x.fillRect(0,0,c.width,c.height);x.globalCompositeOperation='destination-in';x.drawImage(i,0,0);tints.set(key,c);}return c;}
const wraps=new Map();
function lay(words,w){const l=[];let cur='';for(const word of words){const t=cur?cur+' '+word:word;if(cur&&ctx.measureText(t).width>w){l.push(cur);cur=word;}else cur=t;}l.push(cur);return l;}
function tie(words){const l=[];let hold=false;for(const w of words){if(hold)l[l.length-1]+=' '+w;else l.push(w);hold=/\d$/.test(w)||w.length<3&&/\p{L}$/u.test(w);}return l;}
// Слова делятся между строками поровну, как в EvenText.cs
function lines(id,size,w){const key=id+'_'+size+'_'+(w|0);let l=wraps.get(key);if(l)return l;l=[];for(const para of texts[id].split('\n')){let words=para.split(' ');let p=lay(words,w);if(p.length>1&&p.length<5){const tied=tie(words);if(lay(tied,w).length===p.length)words=tied;let a=Math.max(...words.map(q=>ctx.measureText(q).width)),b=w;for(let i=0;i<9&&b>a;i++){const m=(a+b)/2;if(lay(words,m).length>p.length)a=m;else b=m;}p=lay(words,b);}l.push(...p);}if(wraps.size>3000)wraps.clear();wraps.set(key,l);return l;}
// Объём таблички, как в EmberPlate.shader: сверху светлее, снизу темнее, по краю светлая грань. Числа те же
const plates=new Map(),EDGE=4;
function plate(r,g,b,h,e){const R=Math.round,key=(R(r*255)*65536+R(g*255)*256+R(b*255))*4096+R(h*2)%4096+R(e)/64;let q=plates.get(key);if(q)return q;
 const own=Math.min(1,(r*.3+g*.55+b*.15)*5),c=[r,g,b],up=c.map(v=>Math.min(1,v*1.2+.045*own)),low=c.map(v=>v*.78),line=c.map(v=>Math.min(1,v*1.45+.13*own)),mix=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k),css=(v,a=1)=>`rgba(${v.map(x=>R(x*255))},${a})`;
 const f=ctx.createLinearGradient(0,0,0,h),x=Math.min(.5,e/h);f.addColorStop(0,css(up));f.addColorStop(x,css(mix(c,up,.12)));f.addColorStop(1-x,css(mix(c,low,.12)));f.addColorStop(1,css(low));
 let l=null;if(own>.05){l=ctx.createLinearGradient(0,0,0,h);l.addColorStop(0,css(line,.95));l.addColorStop(x,css(line,.4));l.addColorStop(1-x,css(line,.25));l.addColorStop(1,css(line,.1));}
 if(plates.size>1500)plates.clear();plates.set(key,q=[f,l]);return q;}
// Объём крупных надписей, как в Relief.cs: чернила вокруг, торец внизу, буквы сверху светлее. Числа те же
const letters=new Map();
function relief(q,x,y,s,r,g,b){const key=((Math.round(r*255)*65536+Math.round(g*255)*256+Math.round(b*255))*256+s)*2;let v=letters.get(key);
 if(!v){const c=[r,g,b],w=Math.max(0,Math.min(1,(r-b)*1.5)),mix=(a,z)=>c.map((t,i)=>t*(a[i]+(z[i]-a[i])*w)),css=t=>`rgb(${t.map(e=>Math.round(e*255))})`;v=[css(c.map(t=>t+(1-t)*.5)),css(mix([.76,.86,.98],[.98,.8,.5])),css(mix([.36,.44,.6],[.62,.34,.2]))];letters.set(key,v);}
 const rim=1.5+s*.035,drop=s*.07;ctx.lineJoin='round';ctx.lineWidth=rim*2;ctx.strokeStyle='#1b2430';ctx.strokeText(q,x,y);ctx.strokeText(q,x,y+drop);ctx.fillStyle=v[2];ctx.fillText(q,x,y+drop);
 const f=ctx.createLinearGradient(0,y-s*.72,0,y);f.addColorStop(0,v[0]);f.addColorStop(1,v[1]);ctx.fillStyle=f;ctx.fillText(q,x,y);}
function paint(d,n){const H=uic.height;ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,uic.width,H);
 for(let i=0;i<n;i++){const k=i*24,t=d[k],w=d[k+7],h=d[k+8];ctx.setTransform(d[k+1],-d[k+2],-d[k+3],d[k+4],d[k+5]+d[k+3]*h,H-d[k+6]-d[k+4]*h);ctx.globalAlpha=Math.min(1,d[k+12]);const col=`rgb(${d[k+9]*255},${d[k+10]*255},${d[k+11]*255})`;
  if(t===0){ctx.fillStyle=col;ctx.fillRect(0,0,w,h);}
  else if(t===1){if(w<=0)continue;const e=Math.min(40/d[k+14],w/2,h/2),q=plate(d[k+9],d[k+10],d[k+11],h,Math.min(42/d[k+14],h/2)),z=Math.min(EDGE/d[k+14],e*.4);ctx.fillStyle=q[0];ctx.beginPath();ctx.roundRect(0,0,w,h,e);ctx.fill();
   if(q[1]&&w>z*3){ctx.strokeStyle=q[1];ctx.lineWidth=z;ctx.beginPath();ctx.roundRect(z/2,z/2,w-z,h-z,e-z/2);ctx.stroke();}}
  else if(t===2){const im=tinted(d[k+13],d[k+9],d[k+10],d[k+11]);if(im.width)ctx.drawImage(im,0,0,w,h);}
  else if(t===3){ctx.strokeStyle=col;ctx.lineWidth=w*.2;ctx.beginPath();ctx.arc(w/2,h/2,w*.375,-Math.PI/2-Math.PI*2*d[k+15],-Math.PI/2);ctx.stroke();}
  else if(t===4){const im=tinted(d[k+13],d[k+9],d[k+10],d[k+11]),W=im.width,h2=im.height;let sx=d[k+14]*W,sy=(1-d[k+15]-d[k+17])*h2,sw=d[k+16]*W,sh=d[k+17]*h2;ctx.drawImage(im,sx,sy,sw,sh,0,0,w,h);}
  else if(t===5){const s=d[k+14],a=d[k+15];ctx.font=`800 ${s}px Rubik`;const l=lines(d[k+13],s,w),lh=s*1.185;if(self.tight&&d[k+12]>.5&&(l.length>1&&l.length*lh>h*1.12||l.some(q=>ctx.measureText(q).width>w*1.03)))tight.add(texts[d[k+13]].replace(/\n/g,'/')+' | '+s+' | '+(w|0)+'x'+(h|0)+' | '+l.length);ctx.textAlign=a===0?'left':a===2?'right':'center';ctx.textBaseline='alphabetic';let y=(h-l.length*lh)*d[k+17]/2+s*.935;const x=a===0?0:a===2?w:w/2;for(const q of l){if(d[k+16]===2){relief(q,x,y,s,d[k+9],d[k+10],d[k+11]);y+=lh;continue;}if(d[k+16]){ctx.lineJoin='round';ctx.lineWidth=4.5;ctx.strokeStyle='#1b2430';ctx.strokeText(q,x,y);}ctx.fillStyle=col;ctx.fillText(q,x,y);y+=lh;}}
 }}
bar(12);
// До первого кадра нужны общие модели, земли вокруг костра, где проснётся отряд, и сам отряд, если он уже собран. Остальное едет, когда игра открылась (см. pack.js)
const saved=host.get('ember.save')||'',fire=[-6,17,39,83,126,173,216][+(saved.match(/;num=[^;]*,(\d+);/)||[])[1]||0]??-6,around=[0,1,2,3,4,5].filter(z=>[-99,36,80,123,168,212,999][z]<fire+59&&[-99,36,80,123,168,212,999][z+1]>fire-31);
const first=['base',...around,...saved?['crew']:[],...+(/;circle=(\d+)/.exec(saved)||[])[1]>0?['rest']:[]],all=['net/engine.wasm','net/code.wasm','icons/first.wasm',...first.map(k=>'art/m_'+k+'.wasm')].reduce((a,u)=>a+(self.sizes?.[u]||0),0)||1;
tally.seen=()=>bar(12+Math.min(1,tally.got/all)*74);
const pack=Pack((name,d)=>ex.File(name,d)),soon=Promise.all(first.map(k=>pack.bring(k).catch(()=>{}))),engine=unwrap('net/engine.wasm','engine','application/wasm'),code=unwrap('net/code.wasm','code').then(r=>r.arrayBuffer()).then(b=>{const m=new Map();files(b,(n,d)=>m.set(n,d));return m;});
// Значки едут двумя пачками: нужные сразу и остальные, вторая качается уже после первой. Список первых в first.txt
const icons=n=>unwrap('icons/'+n+'.wasm','icons').then(r=>r.arrayBuffer()).then(b=>{const m=new Map();files(b,(name,d)=>{const i=new Image();i.src=URL.createObjectURL(new Blob([d],{type:'image/webp'}));m.set(name,i);ready.set(name,i);});return m;});
// Среда .NET разворачивается, пока едут картинки
const run=import('./net/dotnet.js').then(({dotnet})=>dotnet.withResourceLoader((type,name)=>name==='dotnet.native.wasm'?engine:name.endsWith('.wasm')?code.then(m=>new Response(m.get(name),{headers:{'content-type':'application/wasm'}})):null).create());
await Promise.all([...['detail','soil','lava','particles'].map(n=>{const i=new Image();i.src='art/'+n+(n==='soil'?'.jpg':'.png');ready.set('Models/env/'+n,i);return i.decode();}),...['world.jpg','clouds.webp'].map(n=>{const i=new Image();i.src='atlas/'+n;ready.set('Atlas/'+n.split('.')[0],i);return i.decode();}),document.fonts.load('800 20px Rubik','Искра'),icons('first').then(m=>Promise.all([...m.values()].map(i=>i.decode().catch(()=>{}))))]);
const rt=await run;
rt.setModuleImports('host',host);
const ex=(await rt.getAssemblyExports(rt.getConfig().mainAssemblyName)).UnityEngine.Engine;
await soon;
const inset=()=>{const s=getComputedStyle($('safe'));return[parseFloat(s.paddingTop)||0,parseFloat(s.paddingBottom)||0]};
function size(){const b=stage.getBoundingClientRect(),dpr=Math.min(2,devicePixelRatio||1);R=dpr;W=Math.max(1,Math.round(b.width*dpr));H=Math.max(1,Math.round(b.height*dpr));fit();uic.width=W;uic.height=H;const[t,m]=inset();return[W,H,t*dpr,m*dpr];}
tally.seen=()=>{};bar(88);await new Promise(r=>setTimeout(r,30));
if((test||location.hash==='#debug')&&!new URLSearchParams(location.search).has('title'))ex.Plain(new URLSearchParams(location.search).has('fresh')); // fresh: кнопки приходят по одной, как в настоящей игре
ex.Arrived(false);ex.Boot(...size());while(ex.Opening()){bar(88+12*ex.Opened());if(self.peek)ex.Draw();await new Promise(r=>setTimeout(r));}bar(100);more();self.all=pack.rest(around).then(()=>ex.Arrived(true));addEventListener('resize',()=>ex.Resize(...size()));
const at=e=>{const b=uic.getBoundingClientRect();return[(e.clientX-b.left)*R,H-(e.clientY-b.top)*R]};
uic.addEventListener('pointerdown',e=>{e.preventDefault();try{uic.setPointerCapture(e.pointerId)}catch{}sound.wake();ex.Pointer(0,e.pointerId,...at(e));});
uic.addEventListener('pointermove',e=>{if(e.buttons||e.pointerType==='touch')ex.Pointer(1,e.pointerId,...at(e));});
for(const n of['pointerup','pointercancel'])uic.addEventListener(n,e=>ex.Pointer(2,e.pointerId,...at(e)));
uic.addEventListener('contextmenu',e=>e.preventDefault());
const keys=new Set(),axis=()=>ex.Axis((keys.has('KeyD')||keys.has('ArrowRight'))-(keys.has('KeyA')||keys.has('ArrowLeft')),(keys.has('KeyW')||keys.has('ArrowUp'))-(keys.has('KeyS')||keys.has('ArrowDown')));
addEventListener('keydown',e=>{sound.wake();keys.add(e.code);if(e.code.startsWith('Arrow'))e.preventDefault();if(e.code==='Escape'&&!e.repeat)ex.Back();axis();});addEventListener('keyup',e=>{keys.delete(e.code);axis();});addEventListener('blur',()=>{keys.clear();axis();});
$('load').style.opacity=0;setTimeout(()=>$('load').remove(),450);
if(test){self.game={ex,step(n,dt=1/30){for(let i=0;i<n;i++)ex.Step(dt);ex.Draw();},shot(){const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');ex.Draw();x.drawImage(glc,0,0,W,H);x.drawImage(uic,0,0);return c.toDataURL('image/jpeg',.88);},gl,world};}
else{let last=performance.now(),sum=0,frames=0;
 // Качество выбирает сама игра. Если она уже спустилась до «быстрой», а устройство всё равно не успевает, 3D рисуется ещё мельче
 const pace=ms=>{sum+=Math.min(ms,250);if(++frames<40)return;const a=sum/frames;sum=frames=0;if(a>Math.max(24,1450/ex.Rate())&&picked<.7&&spare>.6){spare*=.85;fit();}};
 const loop=t=>{if(t-last<1000/ex.Rate()-3){requestAnimationFrame(loop);return;}const ms=Math.max(0,t-last),dt=Math.min(.05,ms/1000);last=t;pace(ms);ex.Real(ms/1000);ex.Step(dt);ex.Draw();requestAnimationFrame(loop);};requestAnimationFrame(loop);}
if(!test)document.addEventListener('visibilitychange',()=>{sound.sleep(document.hidden);if(document.hidden)ex.Pause();});
if(location.hash==='#debug'){self.state=()=>ex.State();self.press=n=>ex.Press(n);self.tapMap=(x,y)=>ex.TapMap(x,y);}
sound.load(n=>ex.Sound(n));if(test)self.sound=sound;
self.ready=true;
