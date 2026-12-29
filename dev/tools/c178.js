// Одни и те же места без боя, чтобы сравнить тени двух сборок: SAVE=… WEB=… node c178.js ИМЯ "x,y x,y …"
const S=require('./shots.js');const[,,N,L]=process.argv;
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome')await press('fight');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.feast)await press('feast');else if(s.window)await press('close');else break;await g.step(12);}};
await g.step(50);await clear();await g.dbg('hush');await g.dbg('calm');await g.dbg('day',.3);await g.dbg('gates',9,99);let i=0;
for(const q of L.split(' ')){const[x,y]=q.split(',').map(Number);await g.dbg('go',x,y);await g.step(20);await clear();await g.dbg('chill');await g.step(40);await g.shot(N+'_'+i++);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
