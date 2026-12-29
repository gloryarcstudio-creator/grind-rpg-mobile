// Одна и та же сцена на трёх ступенях качества. node q1.js 0|1|2
const S=require('./shots.js');(async()=>{const q=+process.argv[2],g=await S.start();await g.dbg('quality',q);await g.dbg('slots',3);await g.dbg('hero:lisa',2);await g.dbg('hero:veresk',3);await g.dbg('stat',0,900);await g.dbg('gates',3,17);
for(const[n,x,y]of[['a',5,14],['b',2,50],['c',0,96],['d',8,133]]){await g.dbg('go',x,y);await g.step(40);await g.shot('q_'+n+q);}await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
