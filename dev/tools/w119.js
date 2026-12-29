// Окна новичка: node w119.js ИМЯ. Один-два героя, как в первые минуты
const S=require('./shots.js');const E=process.env;(async()=>{const[,,N]=process.argv;const g=await S.start(+E.W||390,+E.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(b=>game.ex.Press(b),b);await g.step(6);return r;};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await clear();if(E.GATES)await g.dbg('gates',+E.GATES,20);await g.dbg('heard',99);await clear();await g.dbg('gems',0,500);
for(const b of(E.BEAT||'').split(',').filter(Boolean))await g.dbg('beat:'+b,1);if(E.SLOTS)await g.dbg('slots',+E.SLOTS);for(const h of(E.HEROES||'').split(',').filter(Boolean))await g.dbg('hero:'+h,1);await clear();
let i=0;for(const w of(E.WINS||'heroes,shop').split(',')){console.log(w,await press(w));await g.step(40);await g.shot(N+'_'+i++);if(E.TAB){for(const t of E.TAB.split(',')){console.log(t,await press(t));await g.step(30);await g.shot(N+'_'+i++);}}await clear();}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
