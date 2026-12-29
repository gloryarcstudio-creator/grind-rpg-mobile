// Удары крупно: кадры боя с автоматом через малый шаг, шесть в ряд, только середина поля. Нужна сборка PILOT=1.
// SAVE=сохранение WEB=/tmp/pilot/wwwroot node c170.js ИМЯ [КАДРОВ] [СЕКУНД_ДО_НАЧАЛА] [ШАГ]
const S=require('./shots.js');const[,,N='blow',F='18',W='4',D='0.08']=process.argv;
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.dead){await g.step(40);await press('rise');await g.step(10);}else if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.window==='spoils')await press('onward');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.unbox)await press('unbox done');else if(s.feast)await press('feast');else if(s.window)await press('close');else return;await g.step(4);}};
await g.step(20);await clear();for(let t=0;t<+W;t+=2){await p.evaluate(n=>game.ex.Play(n),2);await clear();}
await p.evaluate(()=>{self.reel=[];});const n=+F;
for(let i=0;i<n;i++){await p.evaluate(d=>{game.ex.Play(d);},+D);const s=await g.state();if(s.window||s.scene||s.feast||s.talk>=0||s.dead||s.unbox)await clear();
 await p.evaluate(async()=>{const u=game.shot();const im=new Image();im.src=u;await im.decode();reel.push(await createImageBitmap(im));});}
const u=await p.evaluate(()=>{const c=6,w=330,a=reel[0],top=a.height*.27,ch=a.height*.36,h=Math.round(w*ch/a.width),o=document.createElement('canvas');o.width=c*w;o.height=Math.ceil(reel.length/c)*h;const x=o.getContext('2d');reel.forEach((b,i)=>x.drawImage(b,0,top,b.width,ch,i%c*w,(i/c|0)*h,w,h));return o.toDataURL('image/jpeg',.9);});
require('fs').writeFileSync('/tmp/shots/'+N+'.jpg',Buffer.from(u.split(',')[1],'base64'));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
