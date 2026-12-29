// Один и тот же бой до и после: стрелок сбоку от отряда. SAVE=… WEB=… node c177.js ИМЯ X Y СТРЕЛОК DX DY [БЛИЖНИЙ DX DY]
const S=require('./shots.js');const[,,N,X,Y,A,AX,AY,B,BX,BY]=process.argv;
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
await g.step(50);for(let i=0;i<12;i++){const s=await g.state();if(s.window==='welcome')await press('fight');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.feast)await press('feast');else if(s.window)await press('close');else break;await g.step(20);}
await g.dbg('hush');await g.dbg('calm');await g.dbg('stout');await g.dbg('go',+X,+Y);await g.step(60);await g.dbg('bring:'+A,+AX,+AY);if(B)await g.dbg('bring:'+B,+BX,+BY);
for(let i=0;i<5;i++){await g.step(24);await g.shot(N+'_'+i);}await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
