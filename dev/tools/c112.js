// враги вблизи, на просторе и в бою: node c112.js ИМЯ id,id,… [кадров]. FAR=3 SIDE=.4 — откуда смотреть, STOUT=1 — звери не гибнут, пока смотрим, CIRCLE=n, W/H/DPR как везде. id как в Content.cs, меченые mark_N
const S=require('./shots.js');(async()=>{const[N,ids,K=4]=process.argv.slice(2);const g=await S.start(+process.env.W||390,+process.env.H||600);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(3);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(4);}};
await g.step(20);await g.dbg('heard',99);await g.dbg('slots',3);if(process.env.CIRCLE)await g.dbg('circle',+process.env.CIRCLE);await g.dbg('gates',9,10);for(let i=0;i<7;i++)await g.dbg('hearth',i);
await g.dbg('hero:lisa',3);await g.dbg('hero:grom',3);await g.dbg('stat',0,3e8);await clear();
for(const id of ids.split(',')){const w=JSON.parse(await p.evaluate(n=>game.ex.Where(n),id));if(!w){console.log('нет',id);continue;}
await g.dbg('go',w.x+(+process.env.SIDE||.4),w.y-(+process.env.FAR||2.6));await g.step(4);const hard=()=>process.env.STOUT&&g.dbg('stout',4e10,16);await hard();await clear();await g.step(process.env.STOUT?84:12);await hard();await clear();for(let k=0;k<+K;k++){await g.shot(N+'_'+id+k);await g.step(+process.env.GAP||9);}
await g.dbg('kill:'+id);await g.step(9);await g.shot(N+'_'+id+'x');}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
