// Озеро и рыба: NAME=имя node c187.js x,y [кадров] [шаг]. Ждёт прыжка и снимает его, STORM=1 дождь
const S=require('./shots.js');const E=process.env,[,,L='15,24.2',C='14',D='3']=process.argv,N=E.NAME||'pool';
(async()=>{const g=await S.start(+E.W||390,+E.H||560,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.talk>=0)await press('skip');else if(s.feast)await press('feast');else if(s.scene)await press('tour');else if(s.window==='spoils')await press('onward');else if(s.window)await press('close');else break;await g.step(8);}};
await clear();await g.step(120);await clear();if(E.CIRCLE){await g.dbg('circle',+E.CIRCLE);await g.step(20);await clear();}await g.dbg('stat',0,9e8);await g.dbg('stout');await g.dbg('hush');
const[x,y]=L.split(',').map(Number);await g.dbg('go',x,y);await g.step(60);await clear();if(E.STORM)await g.dbg('storm');await g.step(+(E.WAIT||330));await clear();
await g.dbg('fish');const up=()=>p.evaluate(()=>game.scene?.guts?0:0);for(let i=0;i<+C;i++){await g.step(+D);await g.shot(N+'_'+String(i).padStart(2,'0'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
