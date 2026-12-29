// любые окна по кнопкам: SAVE=файл node c70.js ИМЯ "shop,tab 1,odds 0,back,chest 0" — снимок после каждой, W и H — размер экрана
const S=require('./shots.js');(async()=>{const N=process.argv[2];const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(4);return r;};
await g.step(30);for(let i=0;i<30;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else if(i>8)break;await g.step(8);}
let k=0;for(const b of process.argv[3].split(',')){console.log(b,await press(b));await g.step(16);await p.waitForTimeout(500);await g.step(3);await g.shot(N+'_'+k++);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,400));process.exit(1)});
