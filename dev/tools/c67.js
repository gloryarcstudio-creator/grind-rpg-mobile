// c67.js NAME BOSS CIRCLE [кадры через шаги]: босс в облике круга показывает свой приём. MEET=1 — сперва первая встреча, STAND=1 — отряд стоит
const S=require('./shots.js');(async()=>{const N=process.argv[2]||'c67',id=process.argv[3]||'bear',circle=+process.argv[4]||1;const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);for(let i=0;i<7;i++)await g.dbg('gem',i);await g.dbg('slots',4);for(const h of['lisa','grom','veresk'])await g.dbg('hero:'+h,3);await clear();
await g.dbg('circle',circle);await g.step(10);await g.dbg('gates',5,34);await g.dbg('heard',99);for(let i=0;i<7;i++)await g.dbg('lit',i);await g.dbg('stat',0,3e12);await g.step(20);await clear();
const w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id));await g.dbg('go',w.x,w.y-4.2);
if(process.env.MEET){for(let i=0;i<40;i++){await g.step(3);const s=await g.state();if(s.scene)break;}await g.step(36);await p.waitForTimeout(400);await g.step(2);await g.shot(N+'_m');}
for(let i=0;i<60;i++){const s=await g.state();if(s.scene){await g.step(10);continue;}if(s.talk>=0||s.window||s.feast)await clear();if(s.duel===id&&!s.scene)break;await g.step(8);}
await g.dbg('calm',99);await g.step(120);await p.waitForTimeout(400);await g.dbg('go',w.x,w.y-3.4);await g.step(6);await g.shot(N+'_0');
for(let k=0;k<(+process.env.TIMES||1);k++){await g.dbg('trick',circle>3?k:0);let n=1;for(const st of(process.argv[5]||'20,14,14,14,14,14').split(',').map(Number)){for(let i=0;i<st;i++){const s=i%4===0?JSON.parse(await p.evaluate(id=>game.ex.Where(id),id)):null;if(!process.env.STAND&&s){const me=await g.state();const dx=me.x-s.x,dy=me.y-s.y,d=Math.hypot(dx,dy)||1;await g.axis(-dy/d*.8,dx/d*.8);}await g.step(1);}await g.shot(N+'_'+(k*10+n++));}await g.axis(0,0);await g.step(120);}
console.log(JSON.stringify(await g.state()).slice(0,300));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
