// Рывки в важные мгновения: ватага напала, босс вышел и пал, башня, новая земля, отряд пал. node events.js [раз,два…]
const S=require('./shots.js');(async()=>{const only=(process.argv[2]||'raid,duel,win,tower,gate,fall,lands').split(',');const g=await S.start();const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
const watch=async(name,n)=>{const r=await p.evaluate(n=>{const o=[];for(let i=0;i<n;i++){const t=performance.now();game.ex.Step(1/30);const x=performance.now()-t;o.push([x,i]);}return o.sort((a,b)=>b[0]-a[0]).slice(0,4).map(a=>a[0].toFixed(0)+'@'+a[1]).join(' ');},n);console.log(name.padEnd(14),r);};
await g.step(20);await clear();await g.dbg('heard',99);await g.dbg('gates',1,34);await g.dbg('slots',4);for(const h of['lisa','grom','veresk'])await g.dbg('hero:'+h,3);await g.dbg('stat',0,9e6);await clear();await g.step(1500);await clear();
if(only.includes('raid')){await g.dbg('raid',0);await watch('ватага',120);await g.dbg('calm');await clear();}
const e=JSON.parse(await p.evaluate(()=>game.ex.Where('bear')));
if(only.includes('duel')){await g.dbg('stout',5e6,16);await g.dbg('go',e.x,e.y-14);await g.step(60);await clear();await p.evaluate(()=>game.ex.Axis(0,1));await watch('выход босса',120);await p.evaluate(()=>game.ex.Axis(0,0));await clear();}
if(only.includes('win')){await g.dbg('go',e.x,e.y-4);await g.step(40);await clear();await g.step(20);await g.dbg('kill:bear');await watch('босс пал',240);for(let i=0;i<8;i++){const s=await g.state();if(s.window==='spoils')await press('onward');else if(s.feast)await press('feast');else break;await watch(' дальше '+i,60);}await clear();}
if(only.includes('tower')){for(const b of['bear','golem'])await g.dbg('beat:'+b);await g.dbg('floor',1);await g.dbg('climb');await watch('на башню',90);await g.dbg('down');await watch('с башни',90);await clear();}
if(only.includes('lands')){await g.dbg('gates',5,34);for(const y of[45,95,130,176,220]){await g.dbg('go',0,y);await watch('земля y='+y,150);await clear();}}
if(only.includes('fall')){await g.dbg('hp',0);await watch('отряд пал',150);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
