// Бой с боссом подряд, игровая камера: node c125.js ИМЯ БОСС [КАДРОВ] [ШАГ] → /tmp/shots/ИМЯ_КАДР.jpg. TEAM=a,b,c, CIRCLE=n — облик круга, WALK=1 отряд ходит кругами, AT=dx,dy — отряд от босса, RUN=1 — отряд отходит от красного, CALM=1 — без ярости
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t125',id='bear',F='24',ST='8']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else if(i>2)break;await g.step(6);}};
const ids=['bear','golem','frost','king','dragon','necro'],k=ids.indexOf(id);await g.step(20);if(E.CIRCLE)await g.dbg('circle',+E.CIRCLE);await g.dbg('slots',5);await clear();await g.dbg('heard',99);if(k)await g.dbg('gates',k,34);
const T=(E.TEAM||'lisa,veresk,grom,sever').split(',');for(const h of T)await g.dbg('hero:'+h,3);await g.dbg('team:'+T.join(','),9);await g.dbg('stat',0,9e6);await clear();
const e=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id)),at=(E.AT||'0,-4').split(',').map(Number);await g.dbg('go',e.x+at[0],e.y+at[1]);await g.dbg('stout',5e6,16);
for(let i=0;i<60;i++){await clear();const s=await g.state();if(s.duel===id&&!s.scene)break;await g.step(6);}
if(!E.CALM){await g.dbg('fury',.45,-1);for(let i=0;i<10;i++){await clear();await g.step(6);}}
for(let i=0;i<+F;i++){if(E.WALK)await g.axis(...(i%6<3?[[1,.2],[-.3,1],[-1,-.3],[.2,-1]][(i/6|0)%4]:[0,0]));await g.step(+ST);await g.shot(N+'_'+i);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
