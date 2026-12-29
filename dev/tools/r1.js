// новые правила: node r1.js a|b|c  (замки, костёр в бою, возрождения, победа над боссом)
const S=require('./shots.js');
const tap=async(g,x,y)=>{await g.p.evaluate(()=>game.ex.Draw());await g.p.mouse.click(x,y);};
const run={
a:async g=>{await g.step(200);await g.dbg('go',9,11.5);await g.step(60);await g.shot('r0');await g.dbg('go',0,33);await g.dbg('stat',0,9000);await g.step(40);await g.shot('r1');
 await g.dbg('go',5,3);await g.step(20);await g.dbg('kill:near',5.5);await g.step(50);await g.shot('r2');await g.dbg('spend',9,1);await g.step(40);await g.shot('r3');await g.dbg('spend',9,0);await g.step(20);await g.shot('r4');},
b:async g=>{await g.step(130);await g.dbg('stat',0,400);await g.dbg('lit',1);await g.dbg('go',-11,14.5);await g.step(40);await g.dbg('go',-8.5,17.6);await g.dbg('hp',150);await g.step(14);await g.shot('r5');await g.step(22);await g.shot('r6');await g.dbg('kill:near',7);await g.step(120);await g.shot('r15');console.log(await g.state());},
c:async g=>{await g.step(140);await g.dbg('stat',0,900);await g.dbg('go',3,24);await g.step(10);await g.dbg('kill:bear');for(let i=0;i<5;i++){await g.step(i?48:20);await g.shot('r'+(7+i));}
 await g.dbg('go',-19,24.5);await g.step(60);await g.shot('r12');await g.dbg('gems',90);await g.p.evaluate('game.shot().length');await g.p.evaluate("game.ex.Press('squad')");await g.step(2);await g.step(3);await g.shot('r13');await tap(g,367,75);await g.p.keyboard.press('Escape');},
e:async g=>{await g.step(130);await g.dbg('stat',0,90000);await g.dbg('kill:bear');await g.step(300);await g.dbg('go',20,57.5);await g.step(40);await g.shot('r20');await g.dbg('go',0,77);await g.step(40);await g.shot('r21');await g.dbg('kill:golem');await g.step(150);await g.shot('r22');await g.dbg('go',21,101.5);await g.step(200);await g.shot('r23');},
d:async g=>{await g.step(140);await g.dbg('gems',90);await g.p.evaluate('game.shot().length');await g.p.evaluate("game.ex.Press('shop')");await g.step(2);await g.step(3);await g.shot('r14');}};
(async()=>{const g=await S.start();const t=Date.now();await run[process.argv[2]](g);console.log(process.argv[2],Date.now()-t,'ms');await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
