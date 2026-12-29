// башня в сохранении: старое сохранение открывает двери, подъём тратит попытку сразу, перезапуск посреди боя её не возвращает, дань одна в день. node savetower.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const t=Math.floor(Date.now()/1000);let bad=0;
const ok=(n,c,x)=>{if(!c)bad++;console.log(c?'OK  ':'FAIL',n,x);};const saved=()=>p.evaluate(()=>/tower=([0-9,]*)/.exec(localStorage.getItem('ember.save')||'')?.[1]||'');
const load=async s=>{await p.evaluate(()=>{window.onbeforeunload=null;});await p.addInitScript(s=>{const k='k'+s.length;if(sessionStorage[k])return;sessionStorage[k]=1;localStorage.setItem('ember.save',s);},s);await p.reload();await S.ready(p);};
const press=async n=>{const r=await p.evaluate(n=>press(n),n);await p.waitForTimeout(400);return r;};
// идём к двери клавишами, как в браузере
const at=()=>p.evaluate(()=>JSON.parse(state()));const door=async()=>{for(const [x,y] of[[-7,-9.6],[-12.5,-9.2]]){for(let i=0;i<200;i++){const a=await at(),dx=x-a.x,dy=y-a.y;if(Math.hypot(dx,dy)<.7)break;const k=[];if(Math.abs(dx)>.4)k.push(dx>0?'ArrowRight':'ArrowLeft');if(Math.abs(dy)>.4)k.push(dy>0?'ArrowUp':'ArrowDown');for(const q of k)await p.keyboard.down(q);await p.waitForTimeout(90);for(const q of k)await p.keyboard.up(q);}}await p.waitForTimeout(700);console.log('у двери',JSON.stringify(await at()).slice(0,60));};
const day=Math.floor(t/86400),base=`v=2;t=${t};day=${day};stat=91400,20,9000,9420,9380,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1110;num=57,2,2,9,240,0,0,0,0;beat=bear:2,golem:1,wolf:12;dead=;rev=;circle=0;since=bear:2,golem:1,wolf:12;vip=0,0;folk=9,01100`;
let s='';// PART=1 — до подъёма, PART=2 — перезапуск посреди боя и победа; без PART всё подряд (долго: 5 минут). DPR=0.3 ускоряет
if(process.env.PART!=='2'){await load(base);for(let i=0;i<60&&!(await saved());i++)await p.waitForTimeout(500);ok('старое сохранение: этажей нет, попытки целы',await saved()==='0,0,0,0,0',await saved());
await load(base+`;tower=4,0,${day},1,0`);await p.waitForTimeout(5600);ok('башня прочитана',await saved()===`4,0,${day},1,0`,await saved());
await door();
await press('tribute');s=await saved();ok('дань взята и записана сразу',s===`4,${day},${day},1,0`,s);
await press('climb');await p.waitForTimeout(500);s=await saved();ok('подъём записан сразу, попытка потрачена',s===`4,${day},${day},2,0`,s);
}
else{await load(base+`;tower=4,${day},${day},1,0`);await door();await press('climb');await p.waitForTimeout(500);}
if(process.env.PART!=='1'){await p.reload();await S.ready(p);await p.waitForTimeout(5600);s=await saved();const now=await at();ok('после перезапуска посреди боя отряд у огня, попытка не вернулась',s===`4,${day},${day},2,0`&&now.x<60,s+' x='+now.x);
await door();await press('climb');for(let i=0;i<60&&(await saved())[0]==='4';i++)await p.waitForTimeout(500);s=await saved();ok('победа записана сразу и вернула попытку',s===`5,${day},${day},2,0`,s);
}
await g.end();if(bad)process.exit(1);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
