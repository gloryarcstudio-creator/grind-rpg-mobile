// окно Титана и сцена пробуждения. node c54.js ИМЯ [w — спит, часть самоцветов | a — проснулся | u — пробуждение | v — рост на уровень]
const S=require('./shots.js');const [name,what='w']=process.argv.slice(2);
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);if(!r)console.log('нет',n);await g.step(3);return r;};
const wait=async()=>{await p.waitForTimeout(600);await g.step(2);};
await g.step(90);await g.dbg('heard',99);await g.dbg('stat',0,3e5);
if(what==='w'){await g.dbg('gates',1,99);await g.dbg('jewels',+(process.env.N||3),0);await press('titan');await wait();await g.step(30);await g.shot(name+'_w1');await press('gem 3');await wait();await g.step(12);await g.shot(name+'_w2');await press('gem 4');await wait();await g.step(12);await g.shot(name+'_w3');await press('gem 0');await wait();await g.step(12);await g.shot(name+'_w4');await press('gem 3');await press('find');await g.step(40);await g.shot(name+'_w5');}
if(what==='a'){await g.dbg('gates',4,99);await g.dbg('titan',3,.6);if(process.env.N)await g.dbg('jewels',+process.env.N,2);await press('titan');await wait();await g.step(70);await g.shot(name+'_a1');for(let i=0;i<3;i++){await g.step(20);await g.shot(name+'_a'+(i+2));}}
if(what==='u'||what==='v'){await g.dbg('gates',5,99);if(what==='v')await g.dbg('titan',2,.3);await g.dbg('jewels',7,3);await g.dbg('go',-2,8);
 let n=0;for(let i=0;i<200;i++){await g.step(6);if(await p.evaluate(()=>{game.ex.Draw();return game.ex.Has('titan done');}))break;}
 await wait();await g.shot(name+'_'+what+'0');for(const [k,s] of [[30,1],[36,2],[22,3],[6,4],[6,5],[10,6],[40,7],[40,8]]){await g.step(k);await g.shot(name+'_'+what+s);}
 await press('titan done');await g.step(20);await g.shot(name+'_'+what+'9');}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,700));process.exit(1)});
