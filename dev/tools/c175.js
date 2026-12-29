// Видно ли того, кто бьёт отряд: играет автоматом и печатает, где на экране враг в миг удара. Нужна сборка PILOT=1.
// SAVE=сохранение WEB=/tmp/pilot/wwwroot node c175.js [СЕКУНД]
const S=require('./shots.js');const[,,F='60']=process.argv;
(async()=>{const g=await S.start(+process.env.W||195,+process.env.H||422,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.dead){await g.step(40);await press('rise');await g.step(10);}else if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.window==='spoils')await press('onward');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.unbox)await press('unbox done');else if(s.feast)await press('feast');else if(s.window)await press('close');else return;await g.step(6);}};
await g.step(20);await clear();let t=0;while(t<+F){t+=parseFloat(await p.evaluate(()=>game.ex.Play(2)))||.1;await clear();}
console.log(await p.evaluate(()=>game.ex.SightSay()));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
