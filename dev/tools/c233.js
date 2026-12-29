// очаг разгорается: node kindle.js ИМЯ x,y КАДРОВ ШАГОВ
const S=require('/root/ember/tools/shots.js');(async()=>{const[,,N,Q,F,K]=process.argv;const g=await S.start(390,844,'?test&fresh'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
await g.step(20);for(let i=0;i<40;i++){const s=await g.state();if(s.window==='welcome'){await g.step(20);await press('fight');await g.step(20);}else if(s.talk>=0){await press('talk');await g.step(4);}else if(s.scene){await press('tour');await g.step(4);}else break;}
if(process.env.TEAM)await g.dbg('team:'+process.env.TEAM,3);if(process.env.Q)await g.dbg('quality',+process.env.Q-1);
const[x,y]=Q.split(',').map(Number);await g.dbg('hush',30);await g.dbg("go",x,y);await g.dbg("hp",9e14);await g.step(+(process.env.SKIP||1));
for(let i=0;i<+F;i++){await g.step(+K);await g.shot(N+'_'+i);if(process.env.LEAVE&&i==+process.env.LEAVE){await g.dbg('go',x,y-6);}}
console.log(JSON.stringify(await g.state()).slice(0,200));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
