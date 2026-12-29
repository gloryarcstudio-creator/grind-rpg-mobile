// сохранение прежней версии, где питомцев не было: node savepet0.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const t=Math.floor(Date.now()/1000);
await p.addInitScript(t=>{if(sessionStorage.k)return;sessionStorage.k=1;localStorage.setItem('ember.save',`v=2;t=${t};day=${Math.floor(t/86400)};stat=9140,2,900,120,80,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1100;num=57,2,1,9,240,0,0,0,1;beat=bear:2,golem:1,wolf:12;dead=;rev=;circle=0;since=bear:2,golem:1,wolf:12;vip=0,0`);},t);
await p.reload();await S.ready(p);await p.waitForTimeout(1500);const a=JSON.parse(await p.evaluate('state()'));
console.log(a.pets===2&&a.pet!==''&&a.quest===10?'OK  ':'FAIL','старое сохранение получило питомцев побеждённых боссов, задание сдвинулось на одно',JSON.stringify(a));await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
