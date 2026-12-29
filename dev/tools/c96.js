// c96.js NAME 0,1,2 [кадры через шаги]: разговор с жителем. 0 — первый разговор с Мироном, 1..6 — благодарность за босса. LG=en, W, H
const fs=require('fs');const who=(process.argv[3]||'0,1').split(',').map(Number),N=process.argv[2]||'c96';
if(who[0]>0&&!process.env.SAVE){const t=Math.floor(Date.now()/1000),day=Math.floor(t/86400);process.env.SAVE='/tmp/c96_'+process.pid+'.txt';fs.writeFileSync(process.env.SAVE,`v=2;t=${t};day=${day};stat=914000,2,90000,12000,8000,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1111111;num=57,2,1,40,240,0,0,0,1;beat=bear:2,golem:2,frost:2,king:2,dragon:2,necro:1;dead=;rev=;circle=0;since=bear:2,golem:2,frost:2,king:2,dragon:2;vip=0,0`);}
const S=require('./shots.js');(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p,F=(process.argv[4]||'14,60,90').split(',').map(Number);
const at=[[1.9,-2.7],[-8.9,20.2],[-7,42.2],[6,86.2],[-7.5,129.2],[6.5,176.2],[-7,219.2]];
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
await g.step(20);if(process.env.Q)await g.dbg('quality',+process.env.Q);if(who[0]>0)await g.dbg('heard',99);if(who[0]>0){await g.dbg('gates',7,40);await g.dbg('calm',99);}
for(const i of who){const q=JSON.parse(await p.evaluate(i=>game.ex.Folk?game.ex.Folk(i):'null',i))||{x:at[i][0],y:at[i][1]};
 for(let k=0;k<10;k++){const s=await g.state();if(s.feast)await press('feast');else if(s.window)await press('close');else break;await g.step(6);}
 await g.dbg('go',q.x+(i%2?.9:-.9),q.y-1.6);let s;for(let k=0;k<60;k++){await g.step(2);s=await g.state();if(s.talk>=0)break;}console.log(i,'talk',s.talk,s.x,s.y);
 await p.waitForTimeout(700);let n=0;for(const f of F){await g.step(f-n);n=f;await p.waitForTimeout(500);await g.step(1);await g.shot(N+i+'_'+f);if(f>=F[1]){await press('talk');await press('talk');await g.step(20);}}
 for(let k=0;k<8&&(await g.state()).talk>=0;k++)await press('skip');await g.step(80);}
await g.b.close();process.exit(0);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
