// сила героев и копий: SAVE=файл TIGHT=1 node c63.js ИМЯ. Карточки, поиск, отряд с чужим героем, лавка и открытый сундук
const S=require('./shots.js');const [name,hero='zola']=process.argv.slice(2);const L=process.env.LG?'_'+process.env.LG:'';
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;let n=0;
const press=async(b,k=3)=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(b=>game.ex.Press(b),b);if(!r)console.log('нет кнопки',b);await g.step(k);return r;};
const shot=async t=>{await p.waitForTimeout(400);await g.step(6);await g.shot(name+'_'+String(++n).padStart(2,'0')+L);console.log(n,t);};
const shut=async()=>{for(let i=0;i<5;i++){const s=await g.state();if(s.feast)await press('feast',4);else if(s.unbox)await press('unbox done',4);else if(s.talk>=0)await press('skip',4);else if(s.window)await press('close',4);else return;}};
await g.step(40);await g.dbg('hush',14);for(let i=0;i<24;i++){await shut();await g.step(6);}
await press('squad',10);await press('unit iskra',2);await press('about',16);await shot('карточка Искры');
await shut();await press('squad',10);await press('unit '+hero,4);await shot('отряд');await press('about',16);await shot('карточка');await press('sources',8);await shot('где искать');
await shut();await press('squad',10);await press('unit mara',4);await shot('кого ещё нет');await press('about',16);await shot('карточка того, кого нет');
await shut();await g.dbg('gems',9000);await press('shop',6);await press('tab 1',8);await shot('лавка героев');
await press('chest 1',4);await g.step(75);await shot('сундук');await press('unbox skip',2);await g.step(120);await shot('все карточки');
await shut();await shut();await g.dbg('hero:'+hero,1);await g.step(12);await shot('копия в поле');
console.log(JSON.stringify(await g.state()).slice(0,160));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
