// все окна из настоящего сохранения бота, с проверкой тесных надписей: SAVE=файл TIGHT=1 node c62.js ИМЯ [a — окна отряда | b — лавка, карта, дела]
const S=require('./shots.js');const [name,what='ab']=process.argv.slice(2);const L=process.env.LG?'_'+process.env.LG:'';
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;let n=0;
const press=async(b,k=3)=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(b=>game.ex.Press(b),b);if(!r)console.log('нет кнопки',b);await g.step(k);return r;};
const has=b=>p.evaluate(b=>{game.ex.Draw();return game.ex.Has(b);},b);
const shot=async t=>{await p.waitForTimeout(350);await g.step(8);await g.shot(name+'_'+String(++n).padStart(2,'0')+L);console.log(n,t);};
const shut=async()=>{for(let i=0;i<5;i++){const s=await g.state();if(s.feast)await press('feast',4);else if(s.unbox)await press('unbox done',4);else if(s.talk>=0)await press('skip',4);else if(s.window)await press('close',4);else return;}};
await g.step(40);await g.dbg('hush',14);for(let i=0;i<30;i++){await shut();await g.step(6);}
await shot('поле');
const open=async(b,k=10)=>{await shut();if(!await has(b)){console.log('закрыто',b);return false;}return press(b,k);};
if(/a/.test(what)){
 if(await open('squad')){await shot('отряд');if(await press('stats',8))await shot('характеристики');}
 if(await open('squad')){await press('unit iskra',2);if(await press('about',16))await shot('карточка');if(await has('sources')){await press('sources',8);await shot('где искать');}}
 if(await open('gear'))for(let i=0;i<3;i++){await press('shelf '+i,8);await shot('снаряжение '+i);}
 if(await open('gear')&&await has('master')){await press('master',8);await shot('мастер');}
 if(await open('pet',20))await shot('питомец');
 if(await open('tree',20))await shot('древо');
 if(await open('titan',20))await shot('титан');}
if(/b/.test(what)){
 if(await open('shop'))for(let i=0;i<5;i++){if(i&&!await has('tab '+i))continue;if(i)await press('tab '+i,8);await shot('лавка '+i);}
 if(await open('today'))await shot('сегодня');
 if(await open('map')){await shot('карта');}
 if(await open('vip',40)){await shot('вип');}
 if(await open('settings'))await shot('настройки');
 await shut();await g.dbg('board',0,-2);await g.step(30);await shot('доска');}
console.log(JSON.stringify(await g.state()).slice(0,200));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
