// окно победы над боссом: node c40.js БОСС [задание]. Снимает добычу по шагам и «Путь открыт!»
const S=require('./shots.js');(async()=>{const id=process.argv[2]||'golem';const T=(process.env.LG||'')==='en'?'_en':'';
const quests={bear:5,golem:11,frost:15,king:21,dragon:27,necro:32},g=await S.start(390,+process.env.H||844);
await g.step(140);await g.dbg('heard',99);const order=['bear','golem','frost','king','dragon','necro'],k=order.indexOf(id);
for(let i=0;i<k;i++)await g.dbg('beat:'+order[i]);await g.dbg('gates',k,+(process.argv[3]||quests[id]));await g.dbg('hush',0);await g.dbg('stat',0,9e6);
const w=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),id));await g.dbg('go',w.x,w.y-4);await g.step(140);await g.dbg('kill:'+id);
let n=0;for(;n<60;n++){await g.step(6);const s=await g.state();if(s.window==='spoils')break;if(s.feast)await g.p.evaluate(()=>{game.ex.Draw();game.ex.Press('feast');});}
if(n===60)console.log('FAIL окно не открылось',id);
await g.step(14);await g.shot(`v_${id}0${T}`);await g.step(60);await g.shot(`v_${id}1${T}`);
const ok=await g.p.evaluate(()=>{game.ex.Draw();return game.ex.Press('onward');});if(!ok)console.log('FAIL нет кнопки');
await g.step(16);await g.shot(`v_${id}2${T}`);await g.step(60);await g.shot(`v_${id}3${T}`);const s=await g.state();console.log(id,'окно',s.window);
await g.p.evaluate(()=>{game.ex.Draw();return game.ex.Press('onward');});await g.step(10);console.log(id,'после',(await g.state()).window||'закрыто');
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,700));process.exit(1)});
