// Площадки Башни боссов: node t111.js ИМЯ 0..5. K=1..2 ярость и стая, N=1 идти прямо на север, ALONE=1 без отряда, CIRCLE=2..4 другой круг.
// Кадры ИМЯz_a…d: начало боя, приём, у северного борта, у западного
const S=require('./shots.js');(async()=>{const name=process.argv[2],Z=process.argv.slice(3).map(Number);const g=await S.start(390,844);
await g.step(140);if(process.env.CIRCLE)await g.dbg('circle',+process.env.CIRCLE);await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('slots',4);for(const h of process.env.ALONE?[]:['zola','bulat','mara'])await g.dbg('hero:'+h,3);
for(const b of['bear','golem','frost','king','dragon','necro'])await g.dbg('beat:'+b);await g.dbg('stat',0,900000);
for(const z of Z){await g.dbg("floor",z*3+(+process.env.K||0));await g.dbg('day',1);await g.dbg('climb');await g.step(130);await g.shot(name+z+'_a');await g.step(34);await g.shot(name+z+'_b');
await g.axis(process.env.N?0:.4,1);await g.step(66);await g.axis(0,0);await g.step(4);await g.shot(name+z+'_c');await g.axis(-1,-.2);await g.step(60);await g.axis(0,0);await g.step(3);await g.shot(name+z+'_d');await g.dbg('down');await g.step(60);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
