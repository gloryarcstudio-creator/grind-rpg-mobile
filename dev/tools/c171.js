// Табличка задания со счётчиком и зелёная кайма за победу: SAVE=сохранение WEB=… node c171.js ИМЯ [ПОБЕД] — снимает поле и три кадра сразу после победы
const S=require('./shots.js');const[,,N='win',K='1']=process.argv;
(async()=>{const g=await S.start(390,844,process.env.SAVE?'?test':'?test&fresh');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<30;i++){const s=await g.state();if(s.window==='welcome'){await press('fight');await g.step(40);}else if(s.talk>=0)await press('skip');else if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.window)await press('close');else if(s.scene)await press('tour');else return;await g.step(8);}};
await g.step(30);await clear();await g.step(60);await clear();await g.step(200);await clear();
if(!process.env.SAVE){await g.dbg('go',2.2,-1.6);await g.step(60);await clear();await g.step(120);await clear();}
const[x,y]=(process.env.AT||'1,8').split(',').map(Number);await g.dbg('go',x,y);await g.step(60);await clear();
for(let i=1;i<+K;i++){await g.dbg('kill:near',+process.env.R||5);await g.step(120);await clear();}
await g.shot(N+'_0');await g.dbg('kill:near',+process.env.R||9);
for(let i=1;i<4;i++){await g.step(i===1?6:4);await g.shot(N+'_'+i);}
console.log(JSON.stringify(await g.state()).slice(0,160));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
