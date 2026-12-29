// малые окна: характеристики, настройки, сегодня, где искать, карта, башня, круг, доска, возвращение. node c60.js ИМЯ [s — характеристики | o — остальные]
const S=require('./shots.js');const [name,what='so']=process.argv.slice(2);const L=process.env.LG?'_'+process.env.LG:'';
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async(n,k=3)=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);if(r===false)console.log('нет кнопки',n);await g.step(k);return r;};
const shot=async n=>{await p.waitForTimeout(350);await g.step(6);await g.shot(name+'_'+n+L);};
await g.step(40);await g.dbg('heard',99);await g.dbg('slots',4);for(const b of['bear','golem'])await g.dbg('beat:'+b);await g.dbg('gates',2,14);await g.dbg('gems',900);
for(const[h,n]of[['iskra',12],['lisa',6],['veresk',5],['grom',6]])await g.dbg('hero:'+h,n);await g.dbg('team:iskra,lisa,veresk,grom',6);await g.dbg('stat',0,2400);await g.dbg('stat',1,24);await g.dbg('stat',2,90);await g.dbg('stat',3,44);await g.dbg('stat',4,31);await g.dbg('stat',5,.06);for(const x of['cleaver','bearhood','slab'])await g.dbg('gear:'+x,2);
for(let i=0;i<160;i++){const s=await g.state();if(s.feast)await press('feast',4);else if(s.unbox)await press('unbox done',6);else if(s.window)await press('close',4);else if(i>8)break;else await g.step(8);}
await g.dbg('go',0,-6);await g.dbg('hush',30);await g.step(30);
if(/s/.test(what)){await press('squad',8);await press('stats',8);await shot('stats');for(const s of['Melee','Regen','Crit','Ward'])if(await p.evaluate(n=>{game.ex.Draw();return game.ex.Has(n);},'stat '+s)){await press('stat '+s,4);await shot('stats_'+s);}await press('close',4);if((await g.state()).window)await press('close',4);}
if(/w/.test(what)){await press('settings',8);await shot('set');await press('music',2);await press('buzz',3);await g.shot(name+'_set1'+L);await press('reset',4);await shot('set2');await press('close',4);
 await g.dbg('floor',2);await g.dbg('go',-9,-10);await g.step(5);await g.dbg('go',-12.5,-9.3);await g.step(8);await shot('tower');await press('close',4);
 await press('squad',8);await press('unit lisa',2);await press('about',20);await press('sources',8);await shot('seek');await press('close',4);if((await g.state()).window)await press('close',4);}
if(/o/.test(what))for(const w of['settings','today','map','seek','tower']){if(await press(w,8)===false)continue;await shot(w);await press('close',4);await g.step(4);}
console.log(JSON.stringify(await g.state()).slice(0,160));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
