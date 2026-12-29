(async()=>{const g=await require('./shots.js').start();
const tap=async(x,y)=>{await g.p.evaluate(()=>game.ex.Draw());await g.p.mouse.click(x,y);await g.step(2);};
await g.dbg('slots',3);for(const[h,n]of[['lisa',2],['grom',5]])await g.dbg('hero:'+h,n);await g.dbg('gems',34);await g.dbg('stat',0,400);
await g.p.evaluate('game.shot().length');await g.p.evaluate("game.ex.Press('shop')");await g.step(2);await g.shot('d1');await tap(352,345);await g.step(8);await g.shot('d1');await tap(349,273);await g.p.evaluate('game.shot().length');await g.p.evaluate("game.ex.Press('shop')");await g.step(2);await tap(349,273);await g.step(5);await g.shot('d2');
await tap(26,117);await g.shot('d3');await g.p.mouse.click(349,375);await g.step(2);
await g.dbg('go',1,26);await g.dbg('hp',400);let shot=false;for(let i=0;i<500;i++){await g.step(1);if(i==196){await g.shot('d4');shot=1}if(i==222)await g.shot('d5');}
await g.dbg('hp',1);for(let i=0;i<200;i++){await g.step(1);if((await g.state()).dead)break;}await g.step(35);await g.shot('d6');await g.step(70);await g.shot('d7');
// настоящий палец: джойстик
await g.p.mouse.move(200,600);await g.p.mouse.down();await g.p.mouse.move(240,540,{steps:4});await g.step(25);await g.shot('d8');const a=await g.state();await g.p.mouse.up();console.log(a);
await g.end();})();
