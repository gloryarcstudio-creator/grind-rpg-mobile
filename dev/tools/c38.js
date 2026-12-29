// Подготовка к боссу: табличка задания с шагом и готовностью. c38.js b — перед каждым боссом, s — шаг за шагом перед Хозяином Стужи, d — совет после поражения
const S=require('./shots.js');const w=process.argv[2]||'bsd';const L=process.env.LG?'_'+process.env.LG:'';
(async()=>{const g=await S.start(390,+process.env.H||844);
await g.dbg('heard',99);await g.step(60);await g.dbg('hush',0);
if(/b/.test(w)){const at=[[0,5,0,8],[1,10,0,45],[1,11,0,55],[2,15,0,92],[3,20,0,130],[3,21,0,140],[4,26,0,176],[4,27,0,190],[5,31,0,225],[5,32,0,240]];
 for(let i=0;i<at.length;i++){const[gates,q,x,y]=at[i];await g.dbg('gates',gates,q);await g.dbg('heard',99);await g.dbg('slots',4);await g.dbg('go',x,y);await g.dbg('hp',9e9);await g.step(50);await g.shot('q_b'+i+L);}}
if(/s/.test(w)){await g.dbg('team:iskra,lisa,veresk,grom',9);await g.dbg('slots',4);for(const b of['bear','golem'])await g.dbg('beat:'+b);await g.dbg('gates',2,15);await g.dbg('heard',99);await g.dbg('stat',0,3000);await g.dbg('stat',2,300);await g.dbg('go',0,92);await g.step(300);await g.shot('q_s0'+L);
 for(let i=1;i<5;i++){await g.dbg('kill:ram',99);await g.step(20);await g.shot('q_s'+i+L);await g.step(100);await g.dbg('stat',0,900*i);await g.dbg('kill:snowwolf',99);await g.step(30);}
 await g.dbg('stat',0,60000);await g.dbg('stat',2,4000);await g.step(50);await g.shot('q_s5'+L);await g.step(150);await g.shot('q_s6'+L);}
if(/d/.test(w)){await g.dbg('gates',2,15);await g.dbg('heard',99);await g.dbg('go',0,113);for(let i=0;i<80;i++){await g.step(6);if((await g.state()).dead)break;}await g.step(40);await g.shot('q_d1'+L);}
console.log(JSON.stringify(await g.state()).slice(0,300));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
