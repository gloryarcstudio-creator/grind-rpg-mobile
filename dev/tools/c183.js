// Явление нового героя по кадрам. NAME=имя node c183.js ГЕРОЙ [шаг] [сколько]
const S=require('./shots.js');const[,,H='bulat',E='5',C='16']=process.argv,N=process.env.NAME||'nh';
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
for(let i=0;i<10;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.talk>=0)await press('skip');else if(s.feast)await press('feast');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(8);}
await g.step(150);for(let i=0;i<8;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.window)await press('close');await g.step(10);}await g.dbg('feast:'+H,0);await p.waitForTimeout(700);for(let i=0;i<+C;i++){await g.step(+E,1/30);await g.shot(N+'_'+H+'_'+String(i).padStart(2,'0'));}
console.log(JSON.stringify(await g.state()).slice(0,300));await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
