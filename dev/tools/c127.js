// Стойки и победные жесты в окнах героев: node c127.js ИМЯ герой,герой… → /tmp/shots/ИМЯ_ГЕРОЙ.jpg. JOY=1 ещё и кадры радости ИМЯ_ГЕРОЙ_0…3
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='c127',L='iskra']=process.argv;const g=await S.start(+E.W||390,+E.H||844),p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);return r;};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('gates',9);await g.dbg('slots',5);await clear();await g.dbg('heard',99);for(const b of['bear','golem','frost','king','dragon','necro'])await g.dbg('beat:'+b);await clear();
for(const h of L.split(',')){await g.dbg('hero:'+h,3);await clear();if(!await press('squad'))console.log('FAIL squad');await g.step(10);if(!await press('unit '+h))console.log('FAIL unit',h);if(!await press('about'))console.log('FAIL about',h);await g.step(30);await g.shot(N+'_'+h);
if(E.JOY)for(let i=0;i<4;i++){if(!i)await press(E.JOY);await g.step(8);await g.shot(N+'_'+h+'_'+i);}
await press('close');await clear();}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
