// c66.js NAME: готовый отряд отступил от босса. SAVE=сохранение в начале задания на босса
const S=require('./shots.js');(async()=>{const N=process.argv[2]||'c66';const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(40);await clear();const [x,y]=(process.argv[3]||'0,203.5').split(',').map(Number);
await g.dbg('heard',99);await g.dbg('hush',90);await g.dbg('rise',0);await g.step(30);for(const i of [0,2,3,4])await g.dbg('stat',i,+(process.argv[4]||60000));await g.step(60);await clear();
await g.dbg('go',x,y-6);await g.step(+(process.env.FIGHT||420));console.log('бой',JSON.stringify(await g.state()).slice(0,260));await g.shot(N+'_0');
const [bx,by]=(process.env.BACK||'0,-18').split(',').map(Number);await g.dbg('go',x+bx,y+by);await g.step(+(process.env.WAIT||750));await g.shot(N+'_1');for(let i=0;i<8;i++){await g.step(45);await g.shot(N+'_'+(2+i));}
console.log('после',JSON.stringify(await g.state()).slice(0,260));await g.end();})();
