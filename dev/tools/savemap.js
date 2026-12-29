// карта в сохранении: открытое место остаётся открытым, перенос запоминает очаг, старая карта читается. node savemap.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const t=Math.floor(Date.now()/1000);let bad=0;
const ok=(n,c,x)=>{if(!c)bad++;console.log(c?'OK  ':'FAIL',n,x);};const state=async()=>JSON.parse(await p.evaluate('state()'));const fog=()=>p.evaluate(()=>localStorage.getItem('ember.fog'));
const open=s=>[...Buffer.from(s||'','base64')].reduce((n,b)=>n+b.toString(2).split('1').length-1,0);
const until=async(f,n=300)=>{for(let i=0;i<n;i++){const a=await state();if(f(a))return a;await p.waitForTimeout(40);}return state();};
const load=async(s,f)=>{await p.evaluate(()=>{window.onbeforeunload=null;});await p.addInitScript(([s,f])=>{if(sessionStorage.k===s)return;sessionStorage.k=s;localStorage.setItem('ember.save',s);if(f)localStorage.setItem('ember.fog',f);},[s,f]);await p.reload();await S.ready(p);};
const day=Math.floor(t/86400),base=`v=2;t=${t};day=${day};stat=9140,2,900,120,80,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1110;num=57,2,2,9,240,0,0,0,2;beat=bear:2,golem:1,wolf:12;dead=;rev=;circle=0;since=bear:2,golem:1,wolf:12;vip=0,0;folk=9,01100`;
await load(base);let a=await state();ok('стоим у третьего очага',a.y>36,a.x+' '+a.y);await p.waitForTimeout(5600);const first=open(await fog());ok('карта вокруг очагов открыта и записана',first>150,first+' клеток');
await p.evaluate("press('map')");a=await until(a=>a.window==='map');ok('лупа открывает карту',a.window==='map',a.window);
await p.evaluate("press('land 0')");await p.waitForTimeout(900);await p.evaluate('tapMap(0,-4)');await p.waitForTimeout(200);await p.evaluate("press('travel')");a=await until(a=>a.y<0);ok('перенеслись в лагерь, окно закрылось',a.y<0&&a.window==='',a.x+' '+a.y+' '+a.window);
await p.waitForTimeout(5600);await p.reload();await S.ready(p);a=await state();ok('после перезапуска отряд в лагере',a.y<0,a.x+' '+a.y);const again=open(await fog());ok('открытое не пропало',again>=first,first+' -> '+again);
// карта прошлых версий: три локации, 79 строк вместо 96
const old=Buffer.alloc(Math.ceil(30*75/8));for(let i=0;i<30*40;i++)old[i>>3]|=1<<(i%8);await load(base.replace('own=iskra:3','own=iskra:4'),old.toString('base64'));await p.waitForTimeout(5600);const kept=open(await fog());ok('карта из старой версии читается',kept>=1200,kept+' клеток');
await g.end();if(bad)process.exit(1);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
