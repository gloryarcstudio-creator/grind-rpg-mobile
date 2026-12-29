// Сколько слов стоит над боем: SAVE=… WEB=<сборка с автоматом и счётчиком слов> node c167.js ИМЯ [СЕКУНД] [СЕКУНД_ДО]
// Каждые полсекунды боя считает надписи в средней части экрана: сколько их и какую долю места занимают. Печатает среднее и худший кадр, снимает три худших.
const S=require('./shots.js');const[,,N='words',T='60',W='4']=process.argv;
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.dead){await g.step(40);await press('rise');await g.step(10);}else if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.window==='spoils')await press('onward');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.unbox)await press('unbox done');else if(s.feast)await press('feast');else if(s.window)await press('close');else return s;await g.step(4);}return await g.state();};
await g.step(20);await clear();for(let t=0;t<+W;t+=2){await p.evaluate(n=>game.ex.Play(n),2);await clear();}
await p.evaluate(()=>{self.words=[];});const all=[],worst=[];
for(let t=0;t<+T;t+=.5){await p.evaluate(()=>{game.ex.Play(.5);});const s=await clear();if(!s.fight&&s.fight!==undefined)continue;
const r=await p.evaluate(()=>{game.ex.Draw();const c=document.querySelector('canvas:last-of-type')||{};const W=Math.max(...[...document.querySelectorAll('canvas')].map(c=>c.width)),H=Math.max(...[...document.querySelectorAll('canvas')].map(c=>c.height));let n=0,a=0,big=0;const list=[];
for(const w of self.words){const y0=Math.max(w[3],H*.16),y1=Math.min(w[5],H*.86),x0=Math.max(w[2],W*.02),x1=Math.min(w[4],W*.9);if(y1<=y0||x1<=x0)continue;n++;a+=(x1-x0)*(y1-y0);if(w[1]>H*.0225)big++;list.push(w[0]);}
return{n,a:a/(W*H*.7*.88)*100,big,list};});
all.push(r);worst.push([r.a,all.length-1]);worst.sort((a,b)=>b[0]-a[0]);if(worst.length>3)worst.pop();if(worst.some(w=>w[1]===all.length-1)&&all.length>4)await g.shot(N+'_'+(all.length-1));}
const m=f=>(all.reduce((s,r)=>s+f(r),0)/all.length).toFixed(2);const q=(f,k)=>all.map(f).sort((a,b)=>a-b)[Math.floor(all.length*k)];
console.log(N,'кадров',all.length,'надписей',m(r=>r.n),'крупных',m(r=>r.big),'места %',m(r=>r.a),'| 90%:',q(r=>r.n,.9),q(r=>r.a,.9).toFixed(1));
for(const w of worst)console.log('  худший',w[1],w[0].toFixed(1)+'%',all[w[1]].list.join(' · ').slice(0,300));
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
