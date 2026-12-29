// Эффекты вблизи: пыль, дым, огонь, осколки, буря. NAME=имя node c186.js сцена,сцена [шаг кадра] [сколько]
// fx:имя:земля(Y) показать один эффект: blast erupt vent quake shatter roar grab vanish flare pounce wave dust muzzle impact rise
// сцены: fire очаг, death гибель зверей, slam удар босса (slam:golem), storm:Y буря в земле, smoke:X:Y дым над местом, run:X:Y пыль под ногами, fight:X:Y драка
const S=require('./shots.js');const E=process.env,[,,L='fire,death',D='3',C='8']=process.argv,N=E.NAME||'fx';
(async()=>{const g=await S.start(+E.W||390,+E.H||844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.talk>=0)await press('skip');else if(s.feast)await press('feast');else if(s.scene)await press('tour');else if(s.window==='spoils')await press('onward');else if(s.window)await press('close');else break;await g.step(8);}};
await clear();await g.step(150);await clear();await g.dbg('stout');if(E.HUSH!=='0')await g.dbg('hush');
const film=async(n,k=+C,d=+D)=>{for(let i=0;i<k;i++){await g.step(d,1/30);await g.shot(N+'_'+n+'_'+String(i).padStart(2,'0'));}};
for(const what of L.split(',')){const[k,a,b]=what.split(':');const n=what.replace(/[:.\-]/g,'');
if(k==='fire'){await g.dbg('go',+(a||0),+(b||-2));await g.step(40);await film(n);}
if(k==='smoke'){await g.dbg('go',+a,+b);await g.step(90);await film(n);}
if(k==='run'){await g.dbg('go',+a,+b);await g.step(20);await g.axis(1,.3);await g.step(20);await film(n);await g.axis(0,0);}
if(k==='storm'){await g.dbg('go',0,+a);await g.step(60);await clear();await g.dbg('storm');await g.step(150);await clear();await film(n);}
if(k==='death'){await g.dbg('go',+(a||0),+(b||8));await g.step(60);await g.dbg('kill:near');await film(n);}
if(k==='slam'){const at={bear:[1,29.5],golem:[0,73.5],frost:[0,117],king:[0,160.5],dragon:[0,203.5],necro:[0,249.5]}[a];await g.dbg('go',at[0],at[1]-3);await g.step(60);await clear();await g.step(+(b||60));await film(n,+C*2);}
if(k==='fx'){if(b){await g.dbg('go',+(process.env.X||0),+b);await g.step(50);await clear();}await g.dbg('fx:'+a,+(E.DX||0),+(E.DY||4.4));await film(n);}
if(k==='fight'){await g.dbg('go',+a,+b);await g.step(45);await film(n,+C*2);}
await g.step(20);await clear();}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
