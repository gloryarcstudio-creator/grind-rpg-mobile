// Первый босс глазами новичка: встреча, бой, победа, награда, новые герои, сундук. node c333.js ИМЯ [босс=bear] ; снимки ИМЯ_00… и подпись, что на экране
const S=require('./shots.js');(async()=>{const[,,N='c333',B='bear']=process.argv,E=process.env;const g=await S.start(+(E.W||720),+(E.H||1280),E.SAVE?'?test':'?test&fresh'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};let k=0;
const cut=async w=>{const f=N+'_'+String(k++).padStart(2,'0');await g.shot(f);const s=await g.state();console.log(f,w,s.window||'',s.scene?'scene':'',s.talk>=0?'talk':'',s.feast?'feast':'',s.unbox?'unbox':'');};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(40);await press('fight');await g.step(20);}else if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else return;await g.step(6);}};
await g.step(20);await clear();if(!E.SAVE){await g.dbg('heard',2);await g.dbg('lit',0);await g.dbg('lit',1);}await g.dbg('stat',0,4000);await g.dbg('stat',1,40);await clear();
const w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),B));await g.dbg('go',w.x,w.y-9);await g.step(12);await clear();await g.dbg('go',w.x,w.y-6);
for(let i=0;i<30;i++){await g.step(4);if((await g.state()).scene)break;}for(const t of[14,24,24]){await g.step(t);await cut('выход');}
for(let i=0;i<20&&(await g.state()).scene;i++)await g.step(8);for(const t of[20,50,50]){await g.step(t);await cut('бой');}
await g.dbg('hp',4000);await g.dbg('kill:'+B);let last='';for(let i=0;i<70&&k<30;i++){await g.step(i<8?10:12);const s=await g.state();const key=[s.window,s.scene,s.talk>=0,s.feast,s.unbox].join();if(key!==last||i%5===0)await cut('после');last=key;
 if(i%5===4){if(s.window==='spoils')await press('onward');else if(s.feast)await press('feast');else if(s.talk>=0)await press('talk');else if(s.unbox){await press('unbox');await press('unbox done');}else if(s.window)await press('close');}}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
