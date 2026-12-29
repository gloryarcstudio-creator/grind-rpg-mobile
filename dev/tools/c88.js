// Карта: node c88.js ИМЯ [земли через запятую] [сколько земель открыто] → миникарта в пути и большая карта. SAVE=файл — с готовым сохранением
const S=require('./shots.js');(async()=>{const n=process.argv[2]||'c88',lands=(process.argv[3]||'0').split(',').map(Number),open=+(process.argv[4]||0);
const g=await S.start(+process.env.W||390,+process.env.H||844);const press=async b=>{const r=await g.p.evaluate(b=>{game.ex.Draw();return game.ex.Press(b)},b);if(!r)console.log('нет кнопки',b);};
await g.step(20);if(process.env.SAVE)await press('close');await g.dbg('hush',900);if(open)await g.dbg('gates',open,99);if(!process.env.SAVE)await g.dbg('hearth',0);
const way=process.env.WAY?JSON.parse(process.env.WAY):process.env.SAVE?[]:[[0,2],[-6,8],[-12,12],[-14,18],[-8,24],[0,28],[8,22]];
for(const[x,y]of way){await g.dbg('go',x,y);await g.step(40);}
if(process.env.ALL)await g.dbg('unfog');await g.step(30);await g.shot(n+'_way');
for(const l of lands){if(l>=0){await press('map');await g.step(20);await press('land '+l);await g.step(60);const t=Date.now();await g.step(1);console.log('кадр карты',Date.now()-t,'мс');await g.shot(n+'_'+l);await press('close');await g.step(5);}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
