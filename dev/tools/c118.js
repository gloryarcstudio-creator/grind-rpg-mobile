// Прибавки за врагов крупно: node c118.js ИМЯ 0,1,2 [КАДРОВ] [ШАГ]. Номера характеристик из Stat, все вылетают разом. AT=x,y место
const S=require('./shots.js');const E=process.env;(async()=>{const[,,N,ids='0,1,2',F='10',ST='3']=process.argv;const g=await S.start(+E.W||390,+E.H||844);const p=g.p;
await g.step(20);await g.dbg('gates',9,99);const[x,y]=(E.AT||'8,14').split(',').map(Number);await g.dbg('go',x,y);await g.step(20);await g.dbg('stat',0,3000);await g.dbg('hush');
for(let i=0;i<14;i++){const s=await g.state();if(!s.feast&&!s.unbox&&s.talk<0&&!s.scene)break;await p.evaluate(()=>game.ex.Draw());await p.evaluate(n=>game.ex.Press(n),s.talk>=0?'skip':s.feast?'feast':'unbox done');await g.step(10);}
await g.step(30);await g.dbg('power:'+ids);for(let i=0;i<+F;i++){await g.step(+ST);await g.shot(N+'_'+String(i).padStart(2,'0'));}await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
