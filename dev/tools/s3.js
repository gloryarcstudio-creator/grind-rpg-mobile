(async()=>{const g=await require('./shots.js').start();
const tap=async(x,y)=>{await g.p.evaluate(()=>game.ex.Draw());await g.p.mouse.click(x,y);};
for(const[h,n]of[['lisa',2],['grom',6],['veresk',1]]){await g.dbg('slots',4);await g.dbg('hero:'+h,n);}await g.dbg('gems',64);await g.dbg('offer');
await g.dbg('stat',0,600);await g.axis(.4,1);await g.step(60);await g.axis(0,0);await g.step(150);await g.shot('c1');
await g.p.evaluate('game.shot().length');await g.p.evaluate("game.ex.Press('squad')");await g.step(2);await g.step(3);await g.shot('c2');await tap(367,75);await g.p.evaluate('game.shot().length');await g.p.evaluate("game.ex.Press('shop')");await g.step(2);await g.step(2);
await g.shot('c3');await g.p.keyboard.press('a');
await g.dbg('go',1,26);
// закрыть окно крестиком
await g.p.mouse.click(357,237);await g.step(2);let i=0;for(;i<400;i++){await g.step(1);const s=await g.p.evaluate(()=>{const e=game.ex;return 0});if(i==205)await g.shot('c4');}
await g.shot('c5');await g.dbg('hp',1);await g.step(70);await g.shot('c6');console.log(await g.state());
await g.end();})();
