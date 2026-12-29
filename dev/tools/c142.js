// Урок красного круга: SAVE=сохранение node c142.js ИМЯ → _a подсказка с уголками, _b отряд ушёл, «Мимо!», _c не ушёл (STAY=1) и окно поражения
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t142']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<30;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.window==='welcome')await press('fight');else if(s.window)await press('close');else break;await g.step(12);}};
await g.step(40);await clear();await g.dbg('heard',99);await g.step(60);await clear();await g.dbg('go',+(E.X||1),+(E.Y||26.6));let k=0,s;
for(;k<400;k++){await g.step(2);s=await g.state();if(s.tip==='Slam')break;if(s.scene)await press('tour');}
console.log('совет через',k,s.tip);await g.step(6);await g.shot(N+'_a');
if(!E.STAY){await g.axis(+(E.AX||0),+(E.AY||-1));for(let i=0;i<3;i++){await g.step(10);await g.shot(N+'_b'+i);}await g.step(8);await g.shot(N+'_b3');}
else{await g.dbg('stat',0,+(E.HP||0));let n=0;for(let i=0;i<900;i++){await g.step(4);s=await g.state();if(s.dead)break;}await g.step(70);await g.shot(N+'_c');console.log('пал через',s.dead);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
