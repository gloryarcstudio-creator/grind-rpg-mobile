// Сколько миллисекунд код игры думает, открывая окна: первый раз и второй. node lag.js [секунд погулять до этого]
// Печатает для каждого окна: нажатие с первым кадром, худший из следующих 45 кадров; потом то же при втором открытии. Рисование не считается
const S=require('./shots.js');const E=process.env;(async()=>{const wait=+process.argv[2]||0;const g=await S.start();const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast){await g.step(60);await press('feast');}else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(50);if((await g.state()).window==='welcome')await press('fight');await clear();await g.dbg('heard',99);for(const b of['bear','golem','frost'])await g.dbg('beat:'+b,1);await g.dbg('gates',3,20);await g.dbg('slots',4);for(const h of['lisa','grom','veresk'])await g.dbg('hero:'+h,3);await g.dbg('gems',900);await clear();
for(let t=0;t<wait;t+=5){await g.step(150);await clear();}
const wins=(E.WINS||'today,squad,shop,tab 1,tab 2,tab 3,gear,pet,titan,tree,map,settings,vip').split(',');const rows={};
for(let round=0;round<2;round++)for(const w of wins){const r=await p.evaluate(w=>{game.ex.Draw();let t=performance.now();const ok=game.ex.Press(w);game.ex.Step(1/30);const a=performance.now()-t;t=performance.now();game.ex.Draw();const d=performance.now()-t;let m=0,k=0;for(let i=0;i<45;i++){t=performance.now();game.ex.Step(1/30);const x=performance.now()-t;if(x>m){m=x;k=i;}}return[ok,a,m,k,d];},w);
(rows[w]=rows[w]||[]).push(r);const next=wins[wins.indexOf(w)+1]||'';if(!next.startsWith('tab'))await clear();}
for(const w in rows)console.log(w.padEnd(9),rows[w].map(r=>(r[0]?'':'НЕТ ')+r[1].toFixed(0).padStart(5)+' мс, дальше до '+r[2].toFixed(0)+' (кадр '+r[3]+'), рис '+r[4].toFixed(0)).join('   | второй раз '));
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
