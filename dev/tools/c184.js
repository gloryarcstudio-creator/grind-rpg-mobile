// Герои на своих помостах: окно героя и праздник. NAME=имя node c184.js window|feast lisa,grom,… Рядом с SAVE=necro есть все герои
const S=require('./shots.js');const[,,K='window',L='lisa,grom']=process.argv,N=process.env.NAME||'hw',W=+(process.env.W||390),H=+(process.env.H||844);
(async()=>{const g=await S.start(W,H,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.talk>=0)await press('skip');else if(s.feast)await press('feast');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(8);}};
await clear();await g.step(150);await clear();
for(const h of L.split(',')){if(K==='feast'){await g.dbg('feast:'+h,0);await p.waitForTimeout(700);await g.step(26,1/30);await g.step(+(process.env.T||80),1/30);}else{await press('squad');await g.step(10);await press('unit '+h);await g.step(3);await press('about');await g.step(45,1/30);}
await g.shot(N+'_'+h);console.log(h,(await g.state()).window,(await g.state()).feast);await clear();await g.step(20);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
