// Клетка с героем: node c333k.js ИМЯ cage_lisa ; подход, удары, свобода
const S=require('./shots.js');(async()=>{const[,,N='c333k',C='cage_lisa']=process.argv,E=process.env;const g=await S.start(+(E.W||720),+(E.H||1280),'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(8);}};
await g.step(30);await clear();const w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),C));console.log(w);await g.dbg('hush',6);await g.dbg('go',w.x,w.y-4);await g.step(20);await clear();await g.step(20);await g.shot(N+'_0');
await g.dbg('go',w.x,w.y-1.6);await g.step(14);await g.shot(N+'_1');await g.step(14);await g.shot(N+'_2');await g.dbg('kill:'+C);for(let i=3;i<8;i++){await g.step(i<5?6:22);await g.shot(N+'_'+i);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,400));process.exit(1)});
