// Мирные звери под ударами, камера игры с панелями: node c164.js ИМЯ зверь [КАДРОВ] [ШАГ] → /tmp/shots/ИМЯ_N.jpg. Отряд подходит с юга и бьёт, стадо шарахается. TEAM=a,b,c — отряд, STAT=сила, NEAR=метров до зверя, WAIT=шагов до съёмки
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t164',ID='sheep',F='16',ST='12']=process.argv,g=await S.start(+E.W||360,+E.H||640),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else if(i>2)break;await g.step(6);}};
await g.step(20);await g.dbg('gates',9);await clear();await g.dbg('heard',99);await g.dbg('slots',5);const T=(E.TEAM||'iskra').split(',');for(const h of T)if(h!=='iskra')await g.dbg('hero:'+h,1);await g.dbg('team:'+T.join(','),0);await clear();if(E.STAT)await g.dbg('stat',1,+E.STAT);await clear();
const w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),ID));console.log(ID,JSON.stringify(w));await g.dbg('go',w.x,w.y-(+E.NEAR||1.7));await clear();await g.step(+E.WAIT||10);await clear();
for(let i=0;i<+F;i++){await g.step(+ST);await g.shot(N+'_'+i);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
