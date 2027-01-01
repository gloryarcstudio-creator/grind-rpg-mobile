// Окно новой земли после победы над боссом: KILL=golem SAVE=saves/bear.txt node c362.js ИМЯ → ИМЯ_0.. по снимку на каждый шаг показа
const S=require('./shots.js'),E=process.env;(async()=>{const N=process.argv[2];E.SAVE=E.SAVE||'saves/bear.txt';const g=await S.start(+E.W||390,+E.H||844,'?test'),p=g.p;await g.step(30);
const press=n=>p.evaluate(n=>{game.ex.Draw();return game.ex.Press(n);},n);let s;
for(let i=0;i<8;i++){s=await g.state();const n=s.window==='welcome'?'fight':s.window?'close':s.talk?'talk':0;if(!n)break;await press(n);await g.step(30);}
await g.dbg('hp',9e9);await g.dbg('kill:'+(E.KILL||'golem'));for(let i=0;i<200;i++){s=await g.state();if(s.window==='spoils')break;await g.step(6);}
let k=0;for(let i=0;i<9;i++){s=await g.state();const n=s.window==='spoils'?'onward':s.feast?'feast':s.unbox?'unbox done':s.window?'close':s.talk?'talk':0;console.log(i,s.window,!!s.feast,n);if(!n&&i>3)break;await g.step(150);await g.shot(N+'_'+k++);if(n)await press(n);await g.step(60);}
await g.end?.();process.exit(0);})().catch(e=>{console.log('FAIL',e);process.exit(1);});
