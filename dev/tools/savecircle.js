// сохранение второго круга переживает перезагрузку: node savecircle.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const t=Math.floor(Date.now()/1000);
await p.addInitScript(t=>{if(sessionStorage.seeded)return;sessionStorage.seeded=1;localStorage.setItem('ember.save',`v=2;t=${t};day=${Math.floor(t/86400)};stat=9140,2,900,120,80,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1100;num=57,4,1,4,240,0,0,0,1;beat=bear:2,golem:1,frost:1,wolf:12;dead=0:15;rev=0:2;circle=1;since=bear:1,wolf:6;vip=0,0`);},t);
await p.reload();await S.ready(p);await p.waitForTimeout(7000);const a=JSON.parse(await p.evaluate('state()')),s=await p.evaluate(()=>localStorage.getItem('ember.save'));
await p.reload();await S.ready(p);await p.waitForTimeout(800);const b=JSON.parse(await p.evaluate('state()'));
const ok=(n,c,x)=>console.log(c?'OK  ':'FAIL',n,x);ok('круг загрузился',a.circle===1&&a.quest===4&&a.max===303069,JSON.stringify(a));ok('круг записался',/;circle=1;since=bear:1,wolf:6/.test(s),s);ok('и загрузился снова',b.circle===1&&b.quest===4,b.circle);
await p.screenshot({path:'/tmp/shots/sc.png'});await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
