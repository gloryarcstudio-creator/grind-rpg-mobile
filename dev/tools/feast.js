// Праздник нового героя по мгновениям: SAVE=saves/bear.txt node feast.js ИМЯ lisa 40,70,110,150,220 (кадры по 1/30 с после открытия)
const S=require('./shots.js');const[,,N='fe',H='lisa',T='40,70,110,150,220']=process.argv,W=+(process.env.W||390),Hh=+(process.env.H||844);
(async()=>{const g=await S.start(W,Hh,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.talk>=0)await press('skip');else if(s.feast)await press('feast');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(12);}};
await g.step(30);await clear();await g.step(120);await clear();if(process.env.Q)await g.dbg('quality',+process.env.Q);
await g.dbg('feast:'+H,+(process.env.STAR||0));await p.waitForTimeout(500);let at=0;
for(const t of T.split(',').map(Number)){await g.step(t-at,1/30);at=t;await g.shot(N+'_'+H+'_'+t);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
