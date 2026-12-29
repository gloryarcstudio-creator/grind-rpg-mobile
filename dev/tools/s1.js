(async()=>{require('fs').mkdirSync('/tmp/shots',{recursive:true});const g=await require('./shots.js').start();
await g.step(20);await g.shot('01');console.log(await g.state());
await g.axis(0.2,1);await g.step(70);await g.axis(0,0);await g.step(12);await g.shot('02');console.log(await g.state());
await g.dbg('go',-9,4);await g.step(100);await g.shot('03');
const ms=await g.p.evaluate(()=>{const a=performance.now();for(let i=0;i<60;i++)game.ex.Step(1/60);const b=performance.now();for(let i=0;i<5;i++)game.ex.Draw();return[(b-a)/60,(performance.now()-b)/5]});console.log('step ms, draw ms (software gl)',ms);
await g.end();})();
