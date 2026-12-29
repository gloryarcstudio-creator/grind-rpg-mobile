// мощь Титана в сохранении: алтарь, заряд, превращение, прерванное закрытием игры, и старое сохранение. node savetitan.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const t=Math.floor(Date.now()/1000);let bad=0;
const ok=(n,c,x)=>{if(!c)bad++;console.log(c?'OK  ':'FAIL',n,x);};const get=async()=>[JSON.parse(await p.evaluate('state()')),await p.evaluate(()=>localStorage.getItem('ember.save'))];
const base=`v=2;t=${t};day=${Math.floor(t/86400)};stat=9140,2,900,120,80,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1100;num=57,2,1,9,240,0,0,0,1;beat=bear:2,golem:1,wolf:12;dead=;rev=;circle=0;since=bear:2,golem:1,wolf:12;vip=0,0`;
const put=async(s,ms)=>{await p.evaluate(()=>{window.onbeforeunload=null;});await p.addInitScript(s=>{if(sessionStorage.k===s)return;sessionStorage.k=s;localStorage.setItem('ember.save',s);},s);await p.reload();await S.ready(p);await p.waitForTimeout(ms);return get();};
const line=s=>(s.match(/;titan=[^;]*/)||[''])[0];
let[a,s]=await put(base,6500);for(let i=0;i<20&&!line(s);i++){await p.waitForTimeout(1000);[a,s]=await get();}ok('старое сохранение без Титана',a.titan===0&&a.found===0&&line(s)===';titan=0,0,0,0000000,0000000',line(s));
[a,s]=await put(base+';titan=0,0,0,1110100,1100000',6500);ok('найденные самоцветы на месте',a.found===4&&a.placed===2,line(s));
[a,s]=await put(base+';titan=3,1,1,1111111,1111111',800);ok('уровень и заряд',a.titan===3&&a.rage===1,line(s));
await p.screenshot({path:'/tmp/shots/st0.png'});await p.mouse.click(351,686);await p.waitForTimeout(6500);[a,s]=await get();ok('превратился, в записи заряд целый',a.giant>0&&a.rage===0&&line(s)===';titan=3,1,1,1111111,1111111',a.giant+' '+line(s));await p.screenshot({path:'/tmp/shots/st1.png'});
await p.reload();await S.ready(p);await p.waitForTimeout(800);[a,s]=await get();ok('после перезапуска снова заряжен',a.giant===0&&a.rage===1&&a.titan===3,line(s));
await g.end();if(bad)process.exit(1);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
