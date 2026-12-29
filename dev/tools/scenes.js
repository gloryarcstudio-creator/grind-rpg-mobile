// Сцены, которые идут сами: SAVE=… node scenes.js ИМЯ "home;down;beat:bear;fx" — встреча, поражение, победа над боссом, праздники героя. Снимки /tmp/shots/ИМЯ_N.jpg
const S=require('./shots.js');(async()=>{const[,,N='sc',L='home']=process.argv;const E=process.env;const g=await S.start(+(E.W||390),+(E.H||844),E.SAVE?'?test':'?test&fresh'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(2);return r;};
const clear=async()=>{for(let k=0;k<14;k++){const s=await g.state();if(s.window==='welcome'){await g.step(40);await press('fight');await g.step(20);}else if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else return;await g.step(6);}};
let i=0;for(const w of L.split(';')){const[q,at='60',keep]=w.split('@');
 if(q!=='-'){if(!keep)await clear();for(const c of q.split('|')){if(c[0]==='!'){const[d,...a]=c.slice(1).split('=');await g.dbg(d,...(a[0]||'0').split(',').map(Number));}else if(c)console.log(c,await press(c));}}
 let was=0;for(const t of at.split(',')){await g.step(+t-was);was=+t;await g.shot(N+'_'+i++);}}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
