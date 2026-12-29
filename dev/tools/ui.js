// Все окна подряд: SAVE=saves/necro.txt node ui.js ИМЯ "squad;unit iskra+rise;shop|tab 1;map" — через ; окна, внутри одного | или нажатия по очереди. Снимки /tmp/shots/ИМЯ_N.jpg
const S=require('./shots.js');(async()=>{const[,,N='ui',L='squad;shop']=process.argv;const E=process.env;const g=await S.start(+(E.W||390),+(E.H||844),E.SAVE?'?test':'?test&fresh'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(2);return r;};
const clear=async()=>{for(let k=0;k<14;k++){const s=await g.state();if(s.window==='welcome'){await g.step(40);await press('fight');await g.step(20);}else if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else return;await g.step(6);}};
await g.step(30);await clear();for(const d of(E.DO||'').split(';').filter(Boolean)){const[c,...a]=d.split('=');await g.dbg(c,...(a[0]||'0').split(',').map(Number));}
if(E.AT){await g.dbg('go',...E.AT.split(',').map(Number));await g.dbg('hush',40);}await g.step(30);await clear();let i=0;
for(const w of L.split(';')){await clear();for(const q of w.split('|')){if(q[0]==='!'){const[c,...a]=q.slice(1).split('=');await g.dbg(c,...(a[0]||'0').split(',').map(Number));await g.step(4);continue;}const r=q?await press(q):true;if(!r)console.log('нет кнопки',q);await g.step(12);}
await g.step(+(E.WAIT||25));await g.shot(N+'_'+i++);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
