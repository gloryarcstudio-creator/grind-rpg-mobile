// Разговор с жителем посёлка и он сам у костра. SAVE=сохранение, где его задание ещё не рассказано. node folk.js ИМЯ кто (W H Q=0 слабый телефон, WEB=)
const S=require('./shots.js');const E=process.env,ALL={miron:[1.9,-2.7],rada:[-8.9,20.2],marta:[-7,42.2],toivo:[6,86.2],zarina:[-7.5,129.2],kuzma:[6.5,176.3],savva:[-7,219.2]};
(async()=>{const[,,N='folk',w='miron']=process.argv;const g=await S.start(+(E.W||390),+(E.H||844),'?test'),p=g.p;const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
await g.step(10);let s=await g.state();for(let k=0;k<14&&(s.window||s.feast);k++){if(s.window==='welcome'){await g.step(40);await press('fight');}else if(s.feast)await press('feast');else await press('close');await g.step(14);s=await g.state();}
if(E.Q)await g.dbg('quality',+E.Q);const[x,y]=ALL[w];if(E.DO)for(const d of E.DO.split(';')){const[c,a,b]=d.split('=');await g.dbg(c,+a,+(b||0));}
if(!E.FAR){await g.dbg('go',x,y-3.4);await g.step(20);}await g.dbg('go',x+(x<0?.9:-.9),y-1.3);for(let i=0;i<60;i++){await g.step(2);s=await g.state();if(s.talk>=0)break;}
await g.step(+(E.WAIT||34));console.log(w,s.talk,s.window||'',s.x,s.y);await g.shot(N+'_'+w);if(E.STAND){for(let i=0;i<14;i++){s=await g.state();if(s.talk<0)break;await press('skip');await g.step(10);}await g.step(24);await g.shot(N+'_'+w+'_s');}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
