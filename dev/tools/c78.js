// окно VIP: SAVE=файл node c78.js ИМЯ ОЧКИ "next,mile 3,…" — окно и снимок после каждой кнопки. ОЧКИ вида pay3 — купить набор 3 в лавке и снять праздник нового уровня
const S=require('./shots.js');(async()=>{const [N,P,L]=process.argv.slice(2);const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const has=n=>p.evaluate(n=>{game.ex.Draw();return game.ex.Has(n);},n),press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(4);return r;};
await g.step(30);for(let i=0;i<30;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else if(i>8)break;await g.step(8);}
if(+P)await g.dbg('vip',+P);else if(P.startsWith('pay')){await press('shop');await press('tab 3');await press('pay '+P.slice(3));for(let i=0;i<60&&!await has('vip done');i++)await g.step(4);for(const[n,k]of[['a',10],['b',22],['c',40]]){await g.step(k);await g.shot(N+'_up'+n);}await press('vip done');await g.step(10);if((await g.state()).window)await press('close');}
await press('vip');await g.step(16);await g.shot(N+'_0');let k=1;
for(const b of (L||'').split(',').filter(Boolean)){console.log(b,await press(b));await g.step(14);await g.shot(N+'_'+k++);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,400));process.exit(1)});
