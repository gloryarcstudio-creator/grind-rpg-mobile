// c84.js ИМЯ "x,y;x,y…" КАДРОВ ШАГ: звери живут своей жизнью. Отряд стоит поодаль, снимок раз в ШАГ кадров. CIRCLE круг, STAT сила
const S=require('./shots.js');(async()=>{const [N,AT,F='4',ST='40']=process.argv.slice(2);const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('slots',4);for(const h of['lisa','grom'])await g.dbg('hero:'+h,3);await clear();if(process.env.CIRCLE)await g.dbg('circle',+process.env.CIRCLE);
await g.dbg('gates',5,34);await g.dbg('heard',99);for(let i=0;i<7;i++)await g.dbg('lit',i);for(const s of[0,2])await g.dbg('stat',s,+process.env.STAT||4000);await clear();
let k=0;for(const a of AT.split(';')){const [x,y]=a.split(',').map(Number);await g.dbg('go',x,y);await g.step(+process.env.WAIT||150);await clear();for(let i=0;i<+F;i++){await g.step(+ST);await g.shot(N+'_'+k+'_'+i);}k++;}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
