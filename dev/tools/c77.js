// c77.js ИМЯ ЗЕМЛЯ,ЗЕМЛЯ…: логова боссов → /tmp/shots/ИМЯ<земля>_N.jpg. Обычно: подход с юга, встреча и бой со снимками через FIGHT шагов.
// GONE=1 — без босса; AT='[[dx,dy],…]' — точки от середины логова; BARE=1 — без интерфейса
const S=require('./shots.js'),fs=require('fs');(async()=>{const [N,L]=process.argv.slice(2),E=process.env;const g=await S.start(+E.W||390,+E.H||844);
const B=[['bear',1,29.5],['golem',0,73.5],['frost',0,117],['king',0,160.5],['dragon',0,203.5],['necro',0,249.5]];
await g.step(140);await g.dbg('heard',99);await g.dbg('gates',9,34);await g.dbg('hush',0);if(E.TEAM)await g.dbg('team:'+E.TEAM,9);await g.dbg('stat',0,9e6);
const save=async n=>{if(!E.BARE){await g.p.waitForTimeout(150);return g.shot(n);}
const d=await g.p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');c.width=s.width;c.height=s.height;game.ex.Draw();c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/jpeg',.9);});fs.writeFileSync(`/tmp/shots/${n}.jpg`,Buffer.from(d.split(',')[1],'base64'));};
for(const l of L.split(',')){const [id,x,y]=B[+l];if(E.GONE){await g.dbg('gone:'+id);let k=0;
for(const [a,b] of JSON.parse(E.AT||'[[0,-7.5],[0,0]]')){await g.dbg('go',x+a,y+b);await g.step(24);await save(N+l+'_'+k++);}continue;}
await g.dbg('go',x,y-9.5);await g.step(30);await save(N+l+'_0');await g.dbg('go',x,y-4.5);await g.step(40);await save(N+l+'_1');await g.step(150);let k=2;
for(const n of (E.FIGHT||'40,60,60').split(',')){await g.step(+n);await save(N+l+'_'+k++);}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,400));process.exit(1)});
