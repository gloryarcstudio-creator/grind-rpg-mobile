// Сундук новобранца глазами новичка: node c333s.js ИМЯ [номер сундука] ; кадры открытия
const S=require('./shots.js');(async()=>{const[,,N='c333s',K='0',T='10,30,50,70,90,120,160,200']=process.argv,E=process.env;const g=await S.start(+(E.W||720),+(E.H||1280),'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
await g.step(30);for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(8);}
await g.dbg('gems',9000);console.log(await press('shop'));await g.step(6);console.log(await press('tab 1'));await g.step(6);console.log(await press('chest '+K));let was=0;for(const t of T.split(',')){await g.step(+t-was);was=+t;await g.shot(N+'_'+t.padStart(3,'0'));}
await press('unbox');await g.step(30);await g.shot(N+'_x1');await press('unbox done');await g.step(30);await g.shot(N+'_x2');
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,400));process.exit(1)});
