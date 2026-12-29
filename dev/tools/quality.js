// Выбор качества картинки: сам спускается на медленном телефоне, не портит картинку зря, слушается кнопки. node quality.js
const S=require('./shots.js');(async()=>{const g=await S.start(),ok=(n,v)=>{console.log(v?'ok  ':'FAIL',n);if(!v)process.exitCode=1;};
const run=async(fps,sec)=>{await g.p.evaluate(f=>game.ex.Real(1/f),fps);await g.step(Math.round(sec*fps),1/fps);return(await g.state()).look;};
ok('быстрый телефон остаётся на красивой',await run(60,20)===2);
ok('медленный спускается на среднюю',await run(30,8)===1);
ok('стало лучше, но мало: дальше на быструю',await run(37,8)===0);
ok('ниже быстрой некуда',await run(20,20)===0);
const press=async n=>{await g.p.evaluate('game.shot().length');const r=await g.p.evaluate(n=>game.ex.Press(n),n);if(!r)ok('кнопка '+n,false);await g.step(3,1/60);return(await g.state()).look;};
await press('settings');await g.shot('q_set0');const seen=[];for(let i=0;i<4;i++)seen.push(await press('look'));ok('кнопка: '+seen,seen.join()==='2,1,0,2');await g.shot('q_set1');await press('close');
const a=await run(30,7),b=await run(30,7),c=await run(30,30);ok('частоту держит сам телефон (30 кадров): возвращается красивая: '+[a,b,c],a===1&&b===2&&c===2);
await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
