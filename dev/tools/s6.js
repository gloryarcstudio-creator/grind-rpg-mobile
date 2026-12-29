(async()=>{const g=await require('./shots.js').start();await g.p.waitForTimeout(400);
await g.dbg('slots',4);for(const[h,n]of[['lisa',2],['grom',5],['veresk',2]])await g.dbg('hero:'+h,n);await g.dbg('stat',0,400);
await g.step(100);await g.dbg('go',1,25);await g.step(60);await g.shot('e1');await g.dbg('slam');await g.step(26);await g.shot('e2');await g.step(16);await g.shot('e3');
await g.dbg('gates',2,6);await g.dbg('stat',0,3000);await g.dbg('stat',2,100);await g.dbg('go',14,58);await g.step(60);await g.shot('e4');
await g.dbg('go',0,70);await g.step(70);await g.shot('e5');await g.dbg('go',20,58);await g.step(75);await g.shot('e6');await g.dbg('go',16,106);await g.step(60);await g.shot('e7');await g.dbg('go',4,87);await g.step(105);await g.shot('e8');
await g.end();})();
