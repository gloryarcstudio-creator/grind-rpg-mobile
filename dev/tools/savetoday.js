// возвращение после перерыва: окно открывается само, отдых и новый день посчитаны, через минуту перерыва окна нет, отдых живёт в сохранении. node savetoday.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;let bad=0;
const ok=(n,c,x)=>{if(!c)bad++;console.log(c?'OK  ':'FAIL',n,x);};const at=()=>p.evaluate(()=>JSON.parse(state()));
const saved=k=>p.evaluate(k=>new RegExp(k+'=([^;]*)').exec(localStorage.getItem('ember.save')||'')?.[1]||'',k);
const load=async s=>{await p.evaluate(()=>{window.onbeforeunload=null;});await p.addInitScript(s=>{const k='k'+s.length+s.slice(0,20);if(sessionStorage[k])return;sessionStorage[k]=1;localStorage.setItem('ember.save',s);},s);await p.reload();await S.ready(p);};
const press=async n=>{const r=await p.evaluate(n=>press(n),n);await p.waitForTimeout(300);return r;};
const till=async(f,x)=>{for(let i=0;i<60;i++){if(await f()===x)return;await p.waitForTimeout(500);}};
const t=Math.floor(Date.now()/1000),day=Math.floor(t/86400);
const base=(ago,d,x='')=>`v=2;t=${t-ago};day=${d};pace=1;stat=9140,20,900,120,80,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1100000;num=57,2,1,9,240,0,0,0,0;beat=bear:1,wolf:12;dead=0:15,1:9000,2:0;rev=0:2,2:6;circle=0;since=bear:1,wolf:12;vip=0,0;folk=9,0110000${x}`;
await load(base(12600,day-1,';rest=3'));await p.waitForTimeout(1500);let a=await at();ok('после трёх с половиной часов окно открылось само',a.window==='welcome',a.window);await p.screenshot({path:'/tmp/shots/t_back.jpg',type:'jpeg',quality:80});
await till(()=>saved('rest'),'24');ok('отдых записан: 3 было и 21 прибавился',await saved('rest')==='24',await saved('rest'));ok('день новый',await saved('day')===String(day),await saved('day'));
ok('удвоение',await press('rest more')!==false,'');await press('fight');await till(async()=>(await at()).window,'');a=await at();ok('окно закрылось',a.window==='',a.window);await till(()=>saved('rest'),'45');ok('отдых удвоен и записан',await saved('rest')==='45',await saved('rest'));
await load(base(60,day));await p.waitForTimeout(1500);a=await at();ok('после минуты окна нет',a.window==='',a.window);
await g.end();if(bad)process.exit(1);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
