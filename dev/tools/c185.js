// Окна отряда, питомцев, вещей и сундук в каждой земле. NAME=имя node c185.js king,frost (сохранения из saves)
const S=require('./shots.js');const N=process.env.NAME||'pw',W=+(process.env.W||390),H=+(process.env.H||844);
(async()=>{const g=await S.start(W,H,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.talk>=0)await press('skip');else if(s.feast)await press('feast');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(8);}};
await clear();await g.step(150);await clear();
for(const y of(process.argv[2]||'50,100').split(',')){await g.dbg('go',2,+y);await g.step(60);await clear();for(const w of['squad','pet','gear']){const ok=await press(w);await g.step(20);await p.waitForTimeout(500);await g.step(20);await g.shot(N+'_'+y+'_'+w);if(!ok)console.log('нет',w);await clear();await g.step(6);}}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
