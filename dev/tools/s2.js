(async()=>{const g=await require('./shots.js').start();
await g.step(20);await g.shot('b1');
// бой с овцами
await g.dbg('hero:lisa',2);await g.dbg('hero:grom',1);await g.dbg('slots',4);await g.dbg('hero:lisa',2);await g.dbg('hero:grom',1);await g.dbg('hero:veresk',1);await g.dbg('gems',95);
await g.dbg('stat',0,240);await g.dbg('go',-10,3);await g.step(90);await g.axis(0,1);await g.step(25);await g.axis(0,0);await g.step(34);await g.shot('b2');
await g.dbg('go',1,25.4);await g.step(20);for(let i=0;i<14;i++){await g.step(20);if(i==8)await g.shot('b3');}await g.shot('b4');console.log(await g.state());
await g.dbg('stat',0,3000);await g.dbg('stat',2,300);await g.dbg('gates',2,6);await g.dbg('go',17,53);await g.step(50);await g.shot('b5');
await g.dbg('go',-3,83);await g.dbg('hero:sever',5);await g.step(60);await g.shot('b6');await g.dbg('go',14,91);await g.step(60);await g.shot('b7');
await g.dbg('go',0,113);await g.step(150);await g.shot('b8');
await g.end();})();
