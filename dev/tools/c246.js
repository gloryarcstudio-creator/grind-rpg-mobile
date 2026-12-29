// Открытие сундука по кадрам: SAVE=saves/necro.txt NAME=имя node c246.js 0|2 "2,8,30,60" — номер сундука и сколько шагов после нажатия до каждого снимка
const S=require('./shots.js');(async()=>{const g=await S.start(+(process.env.W||390),+(process.env.H||844),'?test'),p=g.p,press=n=>p.evaluate(n=>{game.ex.Draw();return game.ex.Press(n)},n);await g.step(150);
for(let k=0;k<9;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.window)await press('close');else break;await g.step(4);}
if(process.env.Q)await g.dbg('quality',+process.env.Q);for(const n of['shop','tab 1','chest '+(process.argv[2]||0)]){await press(n);await g.step(6);}await g.step(60,.03);const N=process.env.NAME||'c246';await g.shot(N+'_0');
const s=await g.state();console.log('unbox',JSON.stringify(s.unbox));let i=1,was=0;for(const b of['unbox open','unbox','open']){if(await press(b)){console.log('press',b);break;}}
for(const k of(process.argv[3]||'4,10,24,60').split(',')){await g.step(+k-was,.03);was=+k;await g.shot(N+'_'+i++);}await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
