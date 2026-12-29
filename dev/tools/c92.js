// победа над боссом кадр за кадром: node c92.js ИМЯ БОСС КАДРОВ ШАГ. TEAM=a,b,c CIRCLE=n AT=dx,dy отряд от босса, HOLD=n сколько кадров драться до удара, NEXT=n с кадра n жать «Дальше»/«Забрать», TAP=n коснуться экрана на кадре n, AGAIN=1 повторная победа, TITAN=1 вожак в облике Титана
const S=require('./shots.js');(async()=>{const [N,id='bear',F='16',ST='8']=process.argv.slice(2),E=process.env;const g=await S.start(+E.W||390,+E.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);if(E.CIRCLE)await g.dbg('circle',+E.CIRCLE);const ids=['bear','golem','frost','king','dragon','necro'],k=ids.indexOf(id);await g.dbg('slots',Math.max(4,(E.TEAM||'').split(',').length));await clear();await g.dbg('heard',99);if(E.OPEN)await g.dbg('gates',6,34);else if(k>0)await g.dbg('gates',k,34);
for(const h of(E.TEAM||'iskra,lisa,grom').split(',').filter(Boolean))await g.dbg('hero:'+h,3);if(E.TEAM)await g.dbg('team:'+E.TEAM,9);await g.dbg('stat',0,9e6);await clear();
const e=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id)),at=(E.AT||'0,-4').split(',').map(Number);await g.dbg('go',e.x+at[0],e.y+at[1]);await g.dbg('stout',5e6,16);for(let i=0;i<60;i++){await clear();const s=await g.state();if(s.duel===id&&!s.scene)break;await g.step(6);}
await g.step(+E.HOLD||20);
if(E.AGAIN){await g.dbg('kill:'+id);for(let i=0;i<60;i++){await g.step(10);const s=await g.state();if(s.window==='spoils')await press('onward');else if(s.feast)await press('feast');else if(s.scene)await press(i%2?'passage':'triumph');else if(i>12&&!s.window&&!s.scene)break;}
await g.dbg('rise');await g.step(10);await clear();await g.dbg('go',e.x+at[0],e.y+at[1]);await g.step(30);await clear();}
if(E.TITAN){await g.dbg('titan',2,1);await g.step(8);await press('titan');await g.step(8);await press('rising');await g.step(90);}
await g.dbg('kill:'+id);
for(let i=0;i<+F;i++){await g.step(+ST);await g.shot(N+'_'+i);const s=await g.state();if(i%4==0||s.window)console.log(i,s.window||'',s.scene||'',s.talk);if(s.feast&&!E.KEEP&&i%3==2)await press('feast');if(E.NEXT&&s.window==='spoils'&&i>+E.NEXT)await press('onward');if(E.TAP&&i===+E.TAP)await press('triumph');}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
