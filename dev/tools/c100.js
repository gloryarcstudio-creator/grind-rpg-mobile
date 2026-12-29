// большая карта: стаи, поиск характеристики и карточки. node c100.js ИМЯ [уровень открытых земель]. FOG=1 — туман не открыт
const S=require('./shots.js');(async()=>{const[,,N='m',G='9']=process.argv;const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
await g.step(20);await g.dbg('slots',4);for(const h of['iskra','yara','sever'])await g.dbg('hero:'+h,9);await g.dbg('heard',99);await g.dbg('gates',+G,99);if(!process.env.FOG)await g.dbg('unfog');await g.dbg('stat',0,9e8);
for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');await g.step(6);}
await press('map');await g.step(30);await g.shot(N+'_0');await press('seek Melee');await g.step(12);await g.shot(N+'_1');await press('seek Melee');await g.step(4);
const box=await p.evaluate(()=>{const c=game.world.gl.domElement;return[c.clientWidth,c.clientHeight];});
for(const[i,q]of(process.env.TAPS||'0.31,0.36 0.5,0.46').split(' ').entries()){const[x,y]=q.split(',').map(Number);await p.mouse.click(x*box[0],y*box[1]);await g.step(8);await g.shot(N+'_'+(i+2));}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
