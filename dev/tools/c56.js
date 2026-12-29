// окно Древа душ. node c56.js ИМЯ [w — росток и первые дары | m — средний возраст | f — всё раскрыто | u — покупка и рост | z — Древо спит]
const S=require('./shots.js');const [name,what='w']=process.argv.slice(2);
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);if(!r)console.log('нет',n);await g.step(3);return r;};
const shot=async(n,k=22)=>{await p.waitForTimeout(500);await g.step(2);await g.step(k);await g.shot(name+'_'+n);};
const feasts=async()=>{for(let i=0;i<14;i++)await p.evaluate(()=>{game.ex.Draw();if(game.ex.Has('feast'))game.ex.Press('feast');for(let k=0;k<20;k++)game.ex.Step(1/30);});};
const buy=async(id,n)=>{await press('boon '+id);for(let i=0;i<n;i++)await press('grow');};
await g.step(90);await g.dbg('heard',99);await g.dbg('stat',0,3e5);await g.dbg('gates',4,99);
await g.dbg('beat:bear');await g.dbg('kill:wolf');await feasts();
if(what==='w'){await press('tree');await shot('w1');await g.dbg('souls',9);await press('close');await press('tree');await shot('w2');await press('grow');await g.step(5);await g.shot(name+'_w3');await g.step(9);await g.shot(name+'_w4');await press('boon Bark');await shot('w5');}
if(what==='m'){await g.dbg('souls',400);await press('tree');await buy('Might',4);await buy('Sight',3);await buy('Vigor',5);await buy('Harvest',2);await buy('Thirst',3);await g.step(150);await press('boon Edge');await shot('m1');await press('boon Burst');await shot('m2');}
if(what==='f'){await g.dbg('souls',2000);await press('tree');for(const [i,n] of [['Might',10],['Sight',5],['Edge',5],['Burst',3],['Vigor',10],['Harvest',5],['Bark',5],['Veil',2],['Thirst',5],['Wisdom',5],['Plenty',5],['Call',4]])await buy(i,n);await g.step(170);await shot('f1');await press('boon Veil');await shot('f2');await press('boon Burst');await shot('f3');}
if(what==='u'){await g.dbg('souls',60);await press('tree');await buy('Might',2);await press('grow');for(let i=0;i<7;i++){await g.step(6);await g.shot(name+'_u'+(i+1));}await g.step(60);await g.shot(name+'_u8');await g.step(60);await g.shot(name+'_u9');}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,700));process.exit(1)});
