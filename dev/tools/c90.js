// питомец у костра и на помосте: node c90.js ИМЯ ПИТОМЕЦ fire|title|win|yard КАДРОВ ШАГ. Кадры вырезаны вокруг питомца, снимать с DPR=2
const S=require('./shots.js');(async()=>{const[,,N,P='cub',M='fire',F='8',ST='12']=process.argv;const g=await S.start(+process.env.W||390,+process.env.H||844,M==='title'?'?test&title':'?test');const p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('close');}else if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else if(i>2)break;await g.step(6);}};
await g.step(4);await g.dbg('pet:'+P,+process.env.LV||6);
if(M!=='title'){await g.step(16);await clear();await g.dbg('heard',99);await clear();}
if(M==='fire'||M==='win'){const[x,y]=(process.env.AT||(M==='win'?'0,31':'1.5,-2')).split(',').map(Number);await g.dbg('go',x,y);await g.step(+process.env.WAIT||40);await clear();if(M==='win'){const b=JSON.parse(await p.evaluate(()=>game.ex.Where('bear')));await g.dbg('hp',3e7);await g.dbg('go',b.x,b.y-4);for(let i=0;i<40;i++){const s=await g.state();await clear();if(s.duel==='bear'&&!s.scene)break;await g.step(8);}await g.step(30);await g.dbg('kill:bear');}}
if(M==='yard'){await press('pet')||console.log('нет кнопки');await g.step(30);}
for(let i=0;i<+F;i++){await g.step(+ST);if(M==='yard'&&i===2){await p.evaluate(()=>{const c=document.querySelector('canvas'),x=c.width/2,y=c.height*.62;game.ex.Pointer(0,99,x,y);game.ex.Pointer(2,99,x,y);});await g.step(10);}await g.shot(N+'_'+i);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
