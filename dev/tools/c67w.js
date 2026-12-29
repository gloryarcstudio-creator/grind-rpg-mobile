// c67w.js NAME CIRCLE BOSS: облик в окнах — портал перед кругом, карточка на карте, поражение, победа. LG=en — английский
const S=require('./shots.js');(async()=>{const N=process.argv[2]||'c67w',circle=+process.argv[3]||1,id=process.argv[4]||'golem';const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(6);}};
const snap=async n=>{await p.waitForTimeout(450);await g.step(3);await g.shot(N+n);};
await g.step(20);for(const h of['lisa','grom','veresk'])await g.dbg('hero:'+h,3);await g.dbg('heard',99);await clear();
if(circle>1)await g.dbg('circle',circle-1);await g.step(10);await g.dbg('stat',0,3e12);await g.dbg('win');await g.dbg('kill:necro');await g.step(160);await clear();await g.step(60);await clear();await g.dbg('win');
const q=JSON.parse(await p.evaluate(()=>game.ex.Goal()));await g.dbg('go',q.x,q.y-4);await g.step(20);for(let i=0;i<20;i++){const s=await g.state();if(!s.scene)break;await g.step(10);}await clear();await g.dbg('go',q.x,q.y);await g.step(30);console.log((await g.state()).window);await snap('_p');
await clear();await g.dbg('circle',1);await g.step(10);await g.dbg('gates',5,34);await g.dbg('heard',99);for(let i=0;i<7;i++)await g.dbg('lit',i);await g.dbg('stat',0,3e12);await g.step(20);await clear();
const w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id));await g.dbg('go',w.x,w.y-7);
for(let i=0;i<60;i++){const s=await g.state();if(s.scene){await g.step(10);continue;}if(s.talk>=0||s.window||s.feast)await clear();if(i>12&&!s.scene)break;await g.step(8);}
await g.dbg('calm',99);await press('map');await g.step(20);await p.evaluate(()=>game.ex.Draw());const [cx,cy]=(process.env.PIN||'195,360').split(',').map(Number);await p.mouse.move(cx,cy);await p.mouse.down();await g.step(2);await p.mouse.up();await g.step(10);await snap('_c');await press('close');await clear();
await g.dbg('hp',1);await g.dbg('fall:'+id,.3);await g.step(150);await snap('_d');console.log(JSON.stringify(await g.state()).slice(0,400));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
