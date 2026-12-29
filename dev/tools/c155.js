// Видно ли врага на его земле: node c155.js ИМЯ враг,враг… → /tmp/shots/ИМЯ_ВРАГ.jpg. Игровая камера, отряд стоит в FAR шагах к югу. Смотреть листом: python3 grid.py
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t155',L='wolf']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('gates',9);await clear();await g.dbg('heard',99);await g.dbg('stat',0,9e8);await clear();
for(const id of L.split(',')){const w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id));if(!w){console.log('нет',id);continue;}
await g.dbg('go',w.x,w.y-(+E.FAR||6));await g.dbg('stout',9e8,20);await clear();await g.step(+E.WAIT||50);await clear();await g.step(4);await g.shot(`${N}_${id}`);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
