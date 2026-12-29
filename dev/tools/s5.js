(async()=>{const g=await require('./shots.js').start();await g.p.waitForTimeout(500);
const tap=async(x,y)=>{await g.p.evaluate(()=>game.ex.Draw());await g.p.mouse.click(x,y);await g.step(2);};
await g.dbg('slots',3);for(const[h,n]of[['lisa',2],['grom',5]])await g.dbg('hero:'+h,n);await g.dbg('gems',34);await g.dbg('stat',0,400);
await g.step(90);await g.p.evaluate('game.shot().length');await g.p.evaluate("game.ex.Press('shop')");await g.step(2);await tap(352,345);await g.step(8);await g.shot('d1');await tap(349,273);
await g.dbg('go',1,26);await g.dbg('hp',460);let n=0;
for(let i=0;i<500&&n<2;i++){await g.step(1);await g.p.evaluate(()=>0);if(i==196){await g.shot('d2');n++}if(i==214){await g.shot('d3');n++}}
await g.dbg('hp',1);for(let i=0;i<200;i++){await g.step(1);if((await g.state()).dead)break;}await g.step(40);await g.shot('d4');await g.step(75);await g.shot('d5');
await g.p.mouse.move(200,600);await g.p.mouse.down();await g.p.mouse.move(240,540,{steps:4});await g.step(45);await g.shot('d6');await g.p.mouse.up();console.log(await g.state());
await g.dbg('gates',2,9);await g.dbg('stat',0,9000);await g.dbg('stat',2,300);await g.dbg('stat',5,40);await g.dbg('go',2,94);await g.step(70);await g.shot('d7');await g.dbg('go',0,112);await g.step(215);await g.shot('d8');
await g.end();})();
