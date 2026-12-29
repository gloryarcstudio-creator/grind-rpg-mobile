// знаки над полем: слабости врагов, цвет удара, таймеры. node c39.js ЗЕМЛЯ (0..5) — встреча, бой и таймеры на этой земле
const S=require('./shots.js');(async()=>{const q=+(process.argv[2]||0);const g=await S.start(390,844);
const who=['wolf','imp','snowwolf','varan','hound','skeleton'][q],team=[['lisa','veresk'],['lisa','veresk','grom'],['lisa','veresk','grom'],['yara','sever','vikhr'],['zola','vikhr','bulat'],['zola','bulat','mara']][q];
await g.step(140);await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('slots',4);await g.dbg('hush',0);for(const h of team)await g.dbg('hero:'+h,3);
const hp=[600,6000,2e4,1e5,4e5,1e6][q],d=[14,60,220,900,3500,8000][q];await g.dbg('stat',0,hp);for(const s of[2,3,4])await g.dbg('stat',s,d);
const at=async(n,dy=4)=>{const w=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),n));await g.dbg('go',w.x,w.y-dy);};
await at(who,5.5);await g.step(20);await g.shot(`r_${q}a`);await g.axis(0,1);await g.step(26);await g.axis(0,0);
for(let i=0;i<4;i++){await g.step(7);await g.shot(`r_${q}b${i}`);}
await g.dbg('kill:near',7);await g.step(75);await g.shot(`r_${q}c`);
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
