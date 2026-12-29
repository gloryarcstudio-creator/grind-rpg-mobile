// прогулка: NAME SAVE; "x,y ..." по кадру на место
const S=require('./shots.js');const E=process.env,[,,L]=process.argv,N=E.NAME||'lk';
(async()=>{const g=await S.start(+E.W||390,+E.H||844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.talk>=0)await press('skip');else if(s.feast)await press('feast');else if(s.scene)await press('tour');else if(s.window==='spoils')await press('onward');else if(s.window)await press('close');else break;await g.step(8);}};
await clear();await g.step(100);await clear();if(E.CIRCLE){await g.dbg('circle',+E.CIRCLE);await g.step(60);await clear();}await g.dbg('stat',0,9e12);await g.dbg('gates',9,99);await g.dbg('stout');await g.dbg('hush');let k=0;
for(const q of L.split(' ')){const[x,y]=q.split(',').map(Number);await g.dbg('go',x,y);await g.step(130);await clear();await g.step(40);await g.shot(N+'_'+String(k++).padStart(2,'0'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
