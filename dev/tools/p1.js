// питомцы: node p1.js a|b|c|d  (место внизу и окно; бой каждого питомца; медведь отпускает Топтыжку; VIP 7)
const S=require('./shots.js');
const tap=async(g,x,y,n=3)=>{await g.p.evaluate(()=>game.ex.Draw());await g.p.mouse.click(x,y);await g.step(n);};
const run={
a:async g=>{await g.step(4);await g.shot('p0');await tap(g,255,804);await g.shot('p1');await tap(g,348,170);
 await g.dbg('gems',95);await g.dbg('pet:cub',9);await g.dbg('pet:stone',400);await g.dbg('pet:pup',2000);await g.dbg('pet:cub',9);await g.step(50);await g.shot('p2');await tap(g,255,804);await g.shot('p3');console.log(JSON.stringify(await g.state()));},
b:async g=>{await g.dbg('stat',0,9000);await g.dbg('slots',3);await g.dbg('hero:lisa',2);await g.dbg('hero:grom',2);await g.dbg('gates',2,8);
 for(const[id,x,y]of[['cub',0,-2],['stone',3,48],['pup',5,84],['fawn',-7,20],['owl',0,5],['fire',5,88]]){await g.dbg('pet:'+id,200);await g.dbg('go',x,y);await g.axis(-.3,.5);await g.step(24);await g.shot('q_'+id);await g.axis(0,0);}},
c:async g=>{await g.dbg('stat',0,9000);await g.dbg('gates',0,7);await g.dbg('go',0,29);await g.step(30);await g.dbg('kill:bear');await g.step(8);await g.shot('b0');await g.step(12);await g.shot('b1');await g.step(110);await g.shot('b2');await tap(g,255,804);await g.shot('b3');await tap(g,92,460);await g.shot('b4');console.log(JSON.stringify(await g.state()));},
d:async g=>{await g.dbg('vip',1500);await g.step(110);await g.shot('v0');await tap(g,255,804);await g.shot('v1');await tap(g,348,170);await tap(g,75,117);await g.shot('v2');}};
(async()=>{const g=await S.start();const t=Date.now();await run[process.argv[2]](g);console.log(process.argv[2],Date.now()-t,'ms');await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
