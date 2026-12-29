// боевой порядок: отряд стоит в стае, враги не кончаются. node c45.js ЗЕМЛЯ(0..5) [метка] [кадров] — снимки s_МЕТКА_ЗЕМЛЯ_0..
const S=require('./shots.js');(async()=>{const q=+(process.argv[2]||0),tag=process.argv[3]||'n',n=+(process.argv[4]||5);const g=await S.start(390,844);
const who=['boar','imp','snowwolf','varan','hound','skeleton'][q],team=[['lisa','veresk'],['lisa','veresk','grom'],['lisa','grom','klyk'],['yara','sever','vikhr'],['zola','vikhr','bulat'],['zola','bulat','mara']][q];
await g.step(140);await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('slots',4);await g.dbg('hush',0);for(const h of team)await g.dbg('hero:'+h,3);
await g.dbg('stat',0,1e9);const d=[3,12,40,160,600,1500][q];for(const s of[2,3,4])await g.dbg('stat',s,d);
const w=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),who));await g.dbg('go',w.x,w.y-5.5);await g.step(20);await g.axis(0,1);await g.step(26);await g.axis(0,0);await g.step(20);
for(let i=0;i<n;i++){await g.step(13);await g.shot(`s_${tag}_${q}_${i}`);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
