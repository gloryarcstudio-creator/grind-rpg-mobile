// сцены по зонам: node g2.js a|b
const S=require('./shots.js');const team=async(g,...hs)=>{await g.dbg('slots',4);for(const[h,n]of hs)await g.dbg('hero:'+h,n);await g.dbg('stat',0,3000);};
const run={
a:async g=>{await g.step(130);await g.shot('a0');await team(g,['lisa',2],['grom',6],['veresk',5]);await g.dbg('go',4,4);await g.axis(.3,1);await g.step(45);await g.shot('a1');await g.step(20);await g.axis(0,0);for(let i=0;i<4;i++){await g.step(9);await g.shot('a'+(2+i));}},
b:async g=>{await team(g,['lisa',2],['grom',6],['veresk',5]);await g.dbg('gates',1,4);await g.dbg('go',2,48);await g.step(30);await g.axis(0,1);await g.step(40);await g.axis(0,0);await g.shot('b0');await g.step(14);await g.shot('b1');await g.dbg('go',1,69);await g.step(50);await g.shot('b2');
 await g.dbg('gates',2,6);await g.dbg('go',3,82);await g.step(30);await g.shot('b3');await g.dbg('go',0,96);await g.step(50);await g.shot('b4');await g.dbg('go',0,113);await g.step(60);await g.shot('b5');},
c:async g=>{await team(g,['lisa',2],['grom',6],['veresk',5]);await g.dbg('go',1,-6);await g.step(170);await g.shot('c0');await g.dbg('go',0,26);await g.step(25);await g.shot('c1');await g.step(22);await g.shot('c2');await g.dbg('slam');await g.step(20);await g.shot('c3');await g.dbg('hp',1);await g.step(40);await g.shot('c4');await g.step(25);await g.shot('c5');}};
(async()=>{const g=await S.start();const t=Date.now();await run[process.argv[2]](g);console.log(process.argv[2],Date.now()-t,'ms',JSON.stringify(await g.state()));await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
