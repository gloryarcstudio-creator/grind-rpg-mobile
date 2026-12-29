// Задание с клеткой посреди лагеря: SAVE=сохранение node c140.js ИМЯ [КАДРОВ] [ШАГ] → табличка задания с готовностью и шагом. READY=1 — отряд сразу усилен, видно «Отряд готов!» и стрелку к лагерю
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t140',F='3',ST='30']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<30;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.window==='welcome')await press('fight');else if(s.window)await press('close');else break;await g.step(12);}};
await g.step(40);await clear();await g.dbg('heard',99);await g.step(60);await clear();await g.step(200);
if(E.READY){await g.dbg('stat',0,9000);await g.dbg('stat',2,900);await g.dbg('stat',4,900);}
for(let i=0;i<+F;i++){await g.step(+ST);await clear();await g.shot(N+'_'+i);}const s=await g.state();console.log(JSON.stringify(s).slice(0,300));
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
