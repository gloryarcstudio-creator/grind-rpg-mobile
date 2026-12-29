// питомцы в сохранении: node savepet.js (новое сохранение дважды и старое, где питомцев ещё не было)
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const t=Math.floor(Date.now()/1000);
const ok=(n,c,x)=>console.log(c?'OK  ':'FAIL',n,x);const get=async()=>[JSON.parse(await p.evaluate('state()')),await p.evaluate(()=>localStorage.getItem('ember.save'))];
const base=`v=2;t=${t};day=${Math.floor(t/86400)};stat=9140,2,900,120,80,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1100;num=57,2,1,9,240,0,0,0,1;beat=bear:2,golem:1,wolf:12;dead=;rev=;circle=0;since=bear:2,golem:1,wolf:12;vip=0,0`;
const put=async(s,ms)=>{await p.evaluate(s=>{window.onbeforeunload=null;self.hold=s;},s);await p.addInitScript(s=>{if(sessionStorage.k===s)return;sessionStorage.k=s;localStorage.setItem('ember.save',s);},s);await p.reload();await S.ready(p);await p.waitForTimeout(ms);return get();};
let[a,s]=await put(base+';pets=cub:30,stone:5;pet=stone,0',7000);ok('питомцы загрузились',a.pets===2&&a.pet==='stone',JSON.stringify(a));ok('и записались',/;pets=cub:30,stone:\d+;pet=stone/.test(s),s);
await p.reload();await S.ready(p);await p.waitForTimeout(800);[a]=await get();ok('и загрузились снова',a.pets===2&&a.pet==='stone',a.pet);await p.screenshot({path:'/tmp/shots/sp.png'});await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
