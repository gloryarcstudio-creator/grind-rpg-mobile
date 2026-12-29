// Ворон в бою. c102.js s ИМЯ [кадры] — выстрелы и картечь подряд, c ИМЯ [кадры] — воронья стая, k ИМЯ — клетка среди могил и герои дракона, r ИМЯ — бег и отдых
const S=require('./shots.js');const E=process.env,[,,w='s',name='rv',list]=process.argv;const F=(list||(w==='c'?'8,13,18,24,27,30,36,44,52,66,80,92':'4,8,11,13,14,16,20,24')).split(',').map(Number);
(async()=>{const g=await S.start(+E.W||390,+E.H||844);const press=async n=>{await g.p.evaluate(n=>{game.ex.Draw();if(!game.ex.Press(n))console.warn('нет кнопки '+n);},n);await g.step(4);};
await g.dbg('heard',99);await g.step(40);await g.dbg('gates',w==='k'?9:+(E.GATES||3),14);await g.dbg('slots',+E.SLOTS||2);await g.dbg('hush',0);await g.dbg('stat',0,9e8);await g.dbg('stat',1,1e8);
const settle=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else break;await g.step(4);}};
await g.dbg('team:'+(E.TEAM||'voron'),+E.COPIES||9);await settle();
if(w==='k'){await g.dbg('go',+E.X||-13.5,+E.Y||236);await g.step(60);await settle();await g.shot(name+'0');await g.step(20);await g.shot(name+'1');}
else if(w==='r'){for(const b of['voron'])await g.step(1);await g.dbg('go',0,-6);await g.step(20);for(const n of F){await g.step(n);await g.shot(name+n);}}
else{const at=JSON.parse(await g.p.evaluate(i=>game.ex.Where(i),E.AT||'wolf'));await g.dbg('go',at.x-(+E.DX||0),at.y-(E.D===undefined?4.2:+E.D));await g.dbg('stout',4e9,14);await g.step(30);await g.dbg('stout',4e9,14);
 if(w==='c'){await g.dbg('crown',0);await g.dbg('crown:'+(E.WHO||'voron'),1);for(let i=0;i<90;i++){await g.step(1);if((await g.p.evaluate(()=>game.ex.State())).includes('"feat":1'))break;}}
 else await g.step(+E.SKIP||0);
 let n=0;for(const k of F){await g.step(k-n);n=k;await g.shot(name+k);}}
console.log(JSON.stringify(await g.state()).slice(0,260));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
