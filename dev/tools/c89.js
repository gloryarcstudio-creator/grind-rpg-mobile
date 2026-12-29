// Возвращение у костра: node c89.js ИМЯ [кадры через шаг]. SAVE=файл обязателен, DIRECT=1 — без заставки, AGO=секунд перерыва
const S=require('./shots.js'),fs=require('fs');(async()=>{const n=process.argv[2]||'c89';
if(process.env.AGO){let s=fs.readFileSync(process.env.SAVE,'utf8');const t=Math.floor(Date.now()/1000);s=s.replace(/(^|;)t=\d+/,`$1t=${t-process.env.AGO}`);process.env.SAVE='/tmp/saves/c89_'+process.pid+'.txt';fs.writeFileSync(process.env.SAVE,s);}
const g=await S.start(+process.env.W||390,+process.env.H||844,process.env.DIRECT?'?test':'?test&title');await g.step(20);
const press=b=>g.p.evaluate(b=>{game.ex.Draw();return game.ex.Press(b)},b);
if(!process.env.DIRECT){await g.shot(n+'_0');await press('front');}
for(const[i,k]of[[1,14],[2,14],[3,14],[4,30],[5,60]]){await g.step(k);await g.shot(n+'_'+i);}
console.log('окно',(await g.state()).window);
if(process.env.MORE){console.log('ещё отдых',await press('rest more'));await g.step(8);await g.shot(n+'_m1');await g.step(40);await g.shot(n+'_m2');}
console.log('уходим',await press(process.env.GO||'fight'));for(let i=0;i<4;i++){await g.step(14);await g.shot(n+'_e'+i);}
console.log('окно после',(await g.state()).window);await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
