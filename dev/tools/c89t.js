// Окно «Сегодня»: node c89t.js ИМЯ [земли через запятую], SAVE=файл
const S=require('./shots.js');(async()=>{const n=process.argv[2]||'c89t',g=await S.start(+process.env.W||390,+process.env.H||844);await g.step(20);
const press=b=>g.p.evaluate(b=>{game.ex.Draw();return game.ex.Press(b)},b);
await press('fight');await g.step(70);if(process.env.HUSH)await g.dbg('hush',900);await press('today');await g.step(20);
for(const l of(process.argv[3]||'0').split(',')){await press('view '+l);await g.step(4);await g.shot(n+'_'+l);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
