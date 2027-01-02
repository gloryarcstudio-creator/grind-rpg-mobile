// Пробуждение Титана по кадрам: SAVE=saves/golem.txt node wake.js ИМЯ 10,60,110… (кадры после того, как все самоцветы встали на место)
const S=require('./shots.js');(async()=>{const[,,N='wake',L='10,60,120']=process.argv,E=process.env;const g=await S.start(+(E.W||390),+(E.H||844),'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(2);return r;};
for(let k=0;k<14;k++){const s=await g.state();if(s.window==='welcome'){await press('fight');await g.step(20);}else if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(10);}
await g.dbg('hush',60);await g.dbg('jewels',7,6);await g.dbg('go',-2,6);await g.step(6);let n=0;
const t0=(await g.state()).titan;for(;n<200;n++){const s=await g.state();if(s.titan!==t0)break;if(n===20)await g.dbg('jewels',7,7);await g.step(3);}console.log('ждал',n,JSON.stringify(await g.state()).slice(0,300));
let at=0;for(const f of L.split(',').map(Number)){await g.step(f-at);at=f;await g.shot(N+'_'+f);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
