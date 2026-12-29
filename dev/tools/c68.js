// c68.js ИМЯ ЗЕМЛЯ(0..5) [t|w|b]: t — следы (отряд бегает петлёй), w — погода по нарастающей, b — птицы. CALM=1 — без зверей, CIRCLE=n
const S=require('./shots.js');(async()=>{const N=process.argv[2]||'c68',z=+(process.argv[3]||0),what=process.argv[4]||'t';const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('heard',99);await g.dbg('slots',4);if(process.env.CIRCLE)await g.dbg('circle',+process.env.CIRCLE);await g.dbg('gates',9,10);for(let i=0;i<7;i++)await g.dbg('hearth',i);
for(const h of['lisa','grom','veresk'])await g.dbg('hero:'+h,3);await g.dbg('stat',0,3e8);await clear();
const at=process.env.AT?{x:+process.env.AT.split(',')[0],y:+process.env.AT.split(',')[1]}:JSON.parse(await p.evaluate(n=>game.ex.Where(n),['sheep','beetle','yeti','varan','hound','skeleton'][z]));
await g.dbg('go',at.x,at.y);if(!process.env.WILD)await g.dbg('hush',30);await g.step(30);await clear();await g.step(60);await clear();
const run=async(n,f)=>{for(let i=0;i<n;i++){const[x,y]=f(i/n);await g.axis(x,y);await g.step(1);}await g.axis(0,0);};
if(what==='t'){await run(110,k=>[Math.cos(k*6.5),Math.sin(k*6.5)]);await g.shot(N+'_0');await run(50,k=>[.5,.86]);await g.shot(N+'_1');await run(60,k=>[-.9,-.3]);await g.step(20);await g.shot(N+'_2');}
if(what==='w'){await g.dbg('storm',1);await g.step(100);for(let i=0;i<2;i++){await run(45,k=>[i%2?.7:-.7,.6]);await g.step(12);await g.shot(N+'_'+i);}}
if(what==='b'){for(let i=0;i<10;i++){await run(14,k=>[.1,.95]);await g.shot(N+'_'+i);}}
console.log(JSON.stringify(await g.state()).slice(0,160));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
