const S=require('./shots.js');const team=async(g,...hs)=>{await g.dbg('slots',4);for(const[h,n]of hs)await g.dbg('hero:'+h,n);await g.dbg('stat',0,3000);};
const seq=async(g,n,c,k)=>{for(let i=0;i<c;i++){await g.shot(n+i);await g.step(k);}};
const run={
a:async g=>{await team(g,['grom',6]);await g.dbg('go',0,26);await g.step(28);await seq(g,'d',12,2);},
b:async g=>{await team(g,['lisa',2],['grom',6],['veresk',5]);await g.dbg('go',1,-6);await g.step(175);await g.shot('e0');await g.step(30);await g.shot('e1');await g.dbg('go',4,8);await g.step(8);await g.axis(1,.4);await g.step(20);await seq(g,'f',6,4);},
c:async g=>{await team(g,['lisa',5],['klyk',6],['sever',5]);await g.dbg('gates',1,4);await g.dbg('go',2,50);await g.step(24);await seq(g,'h',12,3);}};
(async()=>{const g=await S.start();await run[process.argv[2]](g);await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
