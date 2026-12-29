// Кадры боя с автоматом в полный размер: SAVE=… WEB=/tmp/pilot/wwwroot node c166.js ИМЯ [КАДРОВ] [СЕКУНД_ДО] [ШАГ]
const S=require('./shots.js');const[,,N='full',F='6',W='6',D='1']=process.argv;
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.dead){await g.step(40);await press('rise');await g.step(10);}else if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.window==='spoils')await press('onward');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.unbox)await press('unbox done');else if(s.feast)await press('feast');else if(s.window)await press('close');else return;await g.step(4);}};
await g.step(20);await clear();for(let t=0;t<+W;t+=2){await p.evaluate(n=>game.ex.Play(n),2);await clear();}
for(let i=0;i<+F;i++){await p.evaluate(d=>{game.ex.Play(d);},+D);await clear();await g.shot(N+'_'+i);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
