// души в сохранении: старое сохранение получает души боссов, дары и бесплатная душа переживают перезапуск. node savesouls.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const t=Math.floor(Date.now()/1000);let bad=0;
const ok=(n,c,x)=>{if(!c)bad++;console.log(c?'OK  ':'FAIL',n,x);};const saved=()=>p.evaluate(()=>/soul=([0-9,]*)/.exec(localStorage.getItem('ember.save')||'')?.[1]||'');
const load=async s=>{await p.evaluate(()=>{window.onbeforeunload=null;});await p.addInitScript(s=>{if(sessionStorage.k===s)return;sessionStorage.k=s;localStorage.setItem('ember.save',s);},s);await p.reload();await S.ready(p);};
const day=Math.floor(t/86400);
await load(`v=2;t=${t};day=${day};stat=9140,2,900,120,80,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1110;num=57,2,2,9,240,0,0,0,0;beat=bear:2,golem:1,wolf:12;dead=;rev=;circle=0;since=bear:2,golem:1,wolf:12;vip=0,0;folk=9,01100`);
for(let i=0;i<60&&!(await saved());i++)await p.waitForTimeout(500);ok('старое сохранение получило души Шатуна и Голема',(await saved()).startsWith('7,0,0'),await saved());
await p.evaluate("press('shop')");await p.waitForTimeout(300);await p.evaluate("press('tab 2')");await p.waitForTimeout(300);await p.evaluate("press('souls 0')");await p.waitForTimeout(300);await p.evaluate("press('to tree')");await p.waitForTimeout(300);await p.evaluate("press('grow')");await p.waitForTimeout(300);await p.evaluate("press('grow')");await p.waitForTimeout(500);
const mine=await saved();ok('бесплатная душа взята, Сила второго уровня',mine.startsWith(`5,${day},2,0`)||/^5,\d+,2,0/.test(mine),mine);
await p.reload();await S.ready(p);await p.waitForTimeout(5600);ok('после перезапуска всё на месте',await saved()===mine,await saved());
await g.end();if(bad)process.exit(1);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
