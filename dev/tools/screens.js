// Игра на экранах разной формы: W=768 H=1024 node screens.js имя. Поле, бой и все окна по очереди, снимки /tmp/shots/имя_*.jpg
const S=require('./shots.js');(async()=>{const q=process.argv[2]||'s',W=+process.env.W||390,H=+process.env.H||844,g=await S.start(W,H);
const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());const r=await g.p.evaluate(n=>game.ex.Press(n),n);if(r===false)console.log('нет кнопки',n);await g.step(2);return r;};
const shot=async n=>{await g.step(6);await g.shot(q+'_'+n);};
await g.step(150);await shot('first');await g.dbg('heard',99);await g.dbg('slots',6);for(const b of['bear','golem'])await g.dbg('beat:'+b);await g.dbg('gems',9000);for(const[h,n]of[['lisa',3],['veresk',2],['grom',6],['klyk',1]])await g.dbg('hero:'+h,n);await g.dbg('stat',0,9e4);await g.dbg('stat',2,300);await g.step(60);
for(let i=0;i<8;i++)await g.p.evaluate(()=>{game.ex.Draw();if(game.ex.Has('feast'))game.ex.Press('feast');for(let k=0;k<20;k++)game.ex.Step(1/30);});
await g.dbg('go',-12,17);await g.step(40);await shot('field');
await press('shop');for(let i=0;i<4;i++){await press('tab '+i);await shot('shop'+i);}await press('close');
for(const w of['squad','gear','pets','map','vip','settings','today','titan','seek']){if(await press(w)===false)continue;await shot(w);if(w==='squad'){await press('unit grom');if(await press('about')!==false){await g.step(24);await shot('hero');await press('close');}}await press('close');await g.step(4);}
const b=JSON.parse(await g.p.evaluate(()=>game.ex.Where('frost')));await g.dbg('gates',2);await g.dbg('go',b.x,b.y-6);await g.step(200);await shot('boss');
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
