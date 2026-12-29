(async()=>{const g=await require('./shots.js').start(390,844,'#debug');const p=g.p;
await p.waitForTimeout(500);
const t=Math.floor(Date.now()/1000);
await p.addInitScript(([t,old])=>{if(sessionStorage.seeded)return;sessionStorage.seeded=1;localStorage.setItem('ember.save',old?`v=1;t=${t};stat=140,2,30,12,0,4,0;own=iskra:3,grom:2;team=iskra,grom;lit=1100;num=57,2,0,3,0,240,0,0,0,1;slain=;dead=`:`v=2;t=${t};day=${Math.floor(t/86400)};stat=140,2,30,12,0,4,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1100;num=57,2,1,6,240,0,0,0,1;beat=bear:1,rabbit:9,sheep:6,wolf:7,cage_iskra:1;dead=0:15,1:0;rev=0:2,1:6,7:3`)},[t,process.argv[2]==='old']);
// перезагрузка без записи старого состояния
await p.reload();await require('./shots.js').ready(p);await p.waitForTimeout(800);
console.log(await p.evaluate('state()'));
const before=await p.evaluate(()=>localStorage.getItem('ember.save'));
await p.waitForTimeout(9000);
const after=await p.evaluate(()=>localStorage.getItem('ember.save'));console.log(before);console.log(after);
await p.reload();await require('./shots.js').ready(p);await p.waitForTimeout(800);console.log(await p.evaluate('state()'));
await p.screenshot({path:'/tmp/shots/s.png'});await g.end();})();
