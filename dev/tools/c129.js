// Лагеря и бой глазами игрока: node c129.js ИМЯ враг,враг… [КАДРОВ] [ШАГ] → /tmp/shots/ИМЯ_ВРАГ_КАДР.jpg. Отряд (TEAM) встаёт в FAR шагах к югу от живого врага этого вида
// и смотрит на него; FIGHT=1 подходит вплотную и дерётся, враги при этом крепкие (stout). Проверяет стойки из art/idlers.py.
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t129',L='bandit',F='4',ST='10']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('slots',5);for(const h of(E.TEAM||'iskra,lisa,klyk,vikhr').split(','))await g.dbg('hero:'+h,20);await g.dbg('gates',9);await clear();await g.dbg('heard',99);await g.dbg('stat',0,9e8);await clear();
for(const id of L.split(',')){const w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id)),far=+E.FAR||(E.FIGHT?1.6:7.2);await g.dbg('go',w.x,w.y-far);await g.dbg('stout',9e8,20);await clear();await g.step(+E.WAIT||(E.FIGHT?50:60));await clear();
for(let i=0;i<+F;i++){await g.step(+ST);await g.shot(`${N}_${id}_${i}`);}}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
