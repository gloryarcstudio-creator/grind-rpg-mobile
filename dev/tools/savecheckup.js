// Проверка игры не трогает прогресс: покупаем, запускаем, прерываем, потом запускаем просьбой из меню Unity. node savecheckup.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p,w=ms=>p.waitForTimeout(ms);let bad=0;
const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'OK  ':'FAIL',n,x);};const press=async n=>{const r=await p.evaluate(n=>press(n),n);await w(700);return r;};
const save=()=>p.evaluate(()=>localStorage.getItem('ember.save'));const st=async()=>JSON.parse(await p.evaluate('state()'));
const part=(s,k)=>(new RegExp(';'+k+'=([^;]*)').exec(s||'')||[])[1];
await w(1200);await press('shop');await press('tab 3');await press('pay 3');await press('close');const a=await save();ok('покупка записана',part(a,'vip')==='200,0',part(a,'num'));
await press('settings');ok('кнопка проверки',await press('checkup'));await w(9000);let s=await st();ok('идёт обход, отряд большой',s.team>=4,JSON.stringify([s.x,s.y,s.team]));await p.screenshot({path:'/tmp/shots/scu.png'});
const b=await save();ok('сохранение во время обхода не меняется',part(b,'num')===part(a,'num')&&part(b,'vip')===part(a,'vip'),part(b,'num'));
let quit=false;for(let i=0;i<4&&!quit;i++)quit=await press('stop checkup'); // на время снимка плашка с кнопкой прячется
ok('прервать',quit);await w(2500);s=await st();ok('вернулся свой отряд',s.team===1&&s.gems>0,JSON.stringify([s.team,s.gems]));await w(6000);const c=await save();ok('и своё сохранение',part(c,'vip')==='200,0'&&part(c,'num')===part(a,'num'),part(c,'num'));
await p.evaluate(()=>localStorage.setItem('ember.checkup','1'));await p.reload();await S.ready(p);await w(9000);s=await st();ok('просьба из меню запускает обход сама',s.team>=4,JSON.stringify([s.x,s.y,s.team]));ok('просьба одноразовая',await p.evaluate(()=>localStorage.getItem('ember.checkup'))===null);
await p.reload();await S.ready(p);await w(2000);s=await st();ok('после закрытия посреди обхода прогресс цел',s.team===1&&part(await save(),'vip')==='200,0',JSON.stringify([s.team,s.gems]));
console.log(bad?'ПЛОХО '+bad:'ВСЁ ХОРОШО');await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
