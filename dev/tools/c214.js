// Окна и бой на экране другой формы: W=820 H=1180 SAVE=… node c214.js ИМЯ [окна через запятую] → /tmp/shots/ИМЯ_00.jpg…
const S=require('./shots.js'),E=process.env;(async()=>{const[,,N='tab',L='squad,gear,pets,map,vip,settings,today,tree,shop,orders']=process.argv;const g=await S.start(+E.W||820,+E.H||1180,'?test'),p=g.p;let i=0;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};const cut=async n=>{const f=N+'_'+String(i++).padStart(2,'0');await g.shot(f);console.log(f,n);};
const clear=async()=>{for(let k=0;k<12;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else break;await g.step(20);}};
await g.step(40);await cut('заставка');await clear();await g.step(20);await cut('у костра');if(E.AT){const[x,y]=E.AT.split(',').map(Number);await g.dbg('go',x,y);await g.step(40);await cut('бой');}
for(const w of L.split(',')){await clear();await press(w);await g.step(40);await cut(w);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
