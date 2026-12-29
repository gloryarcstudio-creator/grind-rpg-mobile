// c71s.js ИМЯ КРУГ ЗВЕРЬ ПОВАДКА СКОЛЬКО X Y [шаги]: чистая сцена, звери с повадкой нападают на отряд. STAT сила
const S=require('./shots.js');(async()=>{const [N,C,id,K,n,X,Y,ST='0,4,4,4,4,4,4,4']=process.argv.slice(2);const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('slots',4);for(const h of['lisa','grom','veresk'])await g.dbg('hero:'+h,3);await clear();
if(process.env.Q)await g.dbg('quality',+process.env.Q);if(process.env.PET)await g.dbg('pet:'+process.env.PET,30);await g.dbg('circle',+C);await g.step(10);await g.dbg('gates',5,34);await g.dbg('heard',99);for(let i=0;i<7;i++)await g.dbg('lit',i);await g.dbg('stat',0,3e12);for(const s of[2,3,4])await g.dbg('stat',s,+process.env.STAT||2e5);await g.step(20);await clear();
await g.dbg('go',+X,+Y);await g.dbg('stage:none',0,0);await g.step(260);await clear();await g.dbg('stage:'+id,+K,+n);await g.step(1);await p.waitForTimeout(400);
let i=0;for(const st of ST.split(',').map(Number)){await g.step(st);await g.shot(N+'_'+i++);}
console.log(JSON.stringify(JSON.parse(await p.evaluate(w=>game.ex.Where(w),'habit'+K))));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
