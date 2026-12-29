// лица врагов в игре: node c91.js ИМЯ враг,враг… КАДРОВ ШАГ. Отряд встаёт рядом с живым врагом этого вида, кадры подряд. DPR=2 — крупнее, STAT — урон отряда, NEAR — расстояние
const S=require('./shots.js');(async()=>{const [N,L,F='4',ST='10']=process.argv.slice(2);const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('slots',4);await clear();await g.dbg('gates',6,34);await g.dbg('heard',99);for(let i=0;i<7;i++)await g.dbg('lit',i);await g.dbg('stat',0,9e6);await clear();
for(const id of L.split(',')){const e=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id));if(!e){console.log('нет',id);continue;}await g.dbg('go',e.x,e.y-(+process.env.NEAR||3));await g.step(4);await clear();for(let i=0;i<+F;i++){await g.step(+ST);await g.shot(N+'_'+id+'_'+i);}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
