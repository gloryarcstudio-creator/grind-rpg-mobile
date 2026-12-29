// c76.js ИМЯ ГЕРОЙ ЗВЕЗДА,ЗВЕЗДА…: праздники звёзд героя, 6 — эволюция, снимок каждого
const S=require('./shots.js');(async()=>{const [N,H,C]=process.argv.slice(2);const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(4);return r;};
await g.step(20);await g.dbg('slots',4);await g.dbg('gates',5,34);await g.dbg('heard',99);await g.step(20);let k=0;
for(const n of C.split(',')){await g.dbg('hero:'+H,[0,2,5,10,20,40,25][n]);await g.dbg('cheer:'+H,+n);for(let i=0;i<40;i++){await g.step(4);if((await g.state()).feast)break;}await g.step(50);await p.waitForTimeout(400);await g.step(2);await g.shot(N+'_'+k++);console.log(n,(await g.state()).feast);for(let i=0;i<6&&(await g.state()).feast;i++){await press('feast');await g.step(20);}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,400));process.exit(1)});
