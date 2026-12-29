// Карта мира без тумана: SAVE=файл [LG=en] node c169.js ИМЯ ЗЕМЛИ [ХАРАКТЕРИСТИКА] — снимает каждую землю, с характеристикой ещё и то, как карта её ищет
const S=require('./shots.js');(async()=>{const[,,N='map',L='0,1,2,3,4,5',ST='']=process.argv,g=await S.start(+(process.env.W||390),+(process.env.H||844)),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(2);return r;};
await g.step(40);await press('fight');for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}
if(!process.env.FOG)await g.dbg('unfog');await g.step(10);await press('map');await g.step(20);
for(const z of L.split(',')){await press('land '+z);await g.step(25);await g.shot(N+'_'+z);if(ST){await press('seek '+ST);await g.step(20);await g.shot(N+'_'+z+'s');await press('seek '+ST);}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
