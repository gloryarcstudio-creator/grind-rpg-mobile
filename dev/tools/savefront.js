// Заставка в настоящей странице: касание начинает игру, язык меняется на месте, прогресс не страдает. node savefront.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'?title#debug');const p=g.p,w=ms=>p.waitForTimeout(ms);let bad=0;
const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'OK  ':'FAIL',n,x);};const st=async()=>JSON.parse(await p.evaluate('state()'));const press=n=>p.evaluate(n=>press(n),n);
const until=async(f,ms=40000)=>{const t=Date.now();while(Date.now()-t<ms){if(await f())return true;await w(250);}return false;};
await w(3000);let s=await st();ok('заставка стоит, мир ждёт',s.scene===true,JSON.stringify([s.x,s.y,s.scene]));const day0=await st();await w(1500);ok('без касания ничего не меняется',(await st()).scene===true);
ok('язык на заставке',await press('frontlang'));await w(2500);s=await st();ok('после смены языка снова заставка',s.scene===true);await p.screenshot({path:'/tmp/shots/sf1.png'});
ok('украинский на заставке',await press('frontlang'));await w(2500);await p.screenshot({path:'/tmp/shots/sf1u.png'});
ok('назад к русскому',await press('frontlang'));await w(2500);
const b=await(await p.$('#ui')).boundingBox();await p.mouse.click(b.x+b.width/2,b.y+b.height*.55);
ok('касание поднимает камеру и начинает игру',await until(async()=>(await st()).scene===false));await w(1500);await p.screenshot({path:'/tmp/shots/sf2.png'});
ok('кнопки игры работают',await press('settings'));await w(500);await press('close');
await w(6000);const save=await p.evaluate(()=>localStorage.getItem('ember.save'));ok('прогресс записан',/^v=2/.test(save||''));
await p.reload();await S.ready(p);await w(2500);ok('после перезагрузки опять заставка',(await st()).scene===true);
console.log(bad?'ПЛОХО '+bad:'ВСЁ ХОРОШО');await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
