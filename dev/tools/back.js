// вид со спины: TEAM=a,b,c,d node back.js ИМЯ x,y ; отряд идёт вверх, снимок в 3.5 раза крупнее обычного
const S=require('/root/ember/tools/shots.js');(async()=>{const[,,N,XY]=process.argv,E=process.env,g=await S.start(720,1280,'?test'),p=g.p;await g.step(20);
for(let k=0;k<12;k++){const s=await g.state();if(s.window)await p.evaluate(()=>{game.ex.Draw();game.ex.Press('close')});else if(s.talk>=0)await p.evaluate(()=>{game.ex.Draw();game.ex.Press('skip')});else break;await g.step(8);}
await g.dbg('slots',4);await g.dbg('team:'+E.TEAM,1);if(E.STARS)for(const h of E.TEAM.split(','))await g.dbg('hero:'+h,+E.STARS);const[x,y]=XY.split(',').map(Number);await g.dbg('go',x,y);await g.dbg('stat',0,9e12);await g.dbg('hush',30);await g.dbg('calm',1);await g.step(+E.T||200);
await g.axis(0,1);await g.step(+E.F||34);await g.shot(N);await g.end();process.exit(0)})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
