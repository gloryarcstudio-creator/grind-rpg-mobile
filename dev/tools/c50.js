// витрина лавки: node c50.js СЦЕНА [метка]. p сила в начале и позже, h герои, s души, c кристаллы, b покупка по кадрам, w все вкладки
const S=require('./shots.js');(async()=>{const q=process.argv[2]||'w',N='s50'+(process.argv[3]||'')+'_';const g=await S.start(+process.env.W||390,+process.env.H||844);
const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());const r=await g.p.evaluate(n=>game.ex.Press(n),n);if(r===false)console.log('нет кнопки',n);await g.step(1);};
const shot=async n=>{await g.p.evaluate(()=>game.ex.Draw());await g.p.waitForTimeout(400);await g.shot(N+n);};
await g.step(40);await g.dbg('heard',99);
if(q==='p'){await g.dbg('gems',150);await press('shop');await g.step(20);await shot('p1');await press('close');}
for(const b of['bear','golem','frost'])await g.dbg('beat:'+b);await g.dbg('gates',3);for(const h of['lisa','veresk'])await g.dbg('hero:'+h,2);await g.dbg('gems',2600);await g.step(200);
for(let i=0;i<8;i++)await g.p.evaluate(()=>{game.ex.Draw();if(game.ex.Has('feast'))game.ex.Press('feast');for(let k=0;k<20;k++)game.ex.Step(1/30);});
await press('shop');await g.step(16);
if(q==='p'){await shot('p2');await press('kit Melee 2');for(let i=0;i<4;i++){await g.step(4);await shot('k'+i);}}
const tab=async(n,k)=>{await press('tab '+n);await g.step(24);await shot(k);};
if(q==='w'){await shot('w0');await tab(1,'w1');await tab(2,'w2');await tab(3,'w3');}
if(q==='h')await tab(1,'h');if(q==='s'){await tab(2,'s');await press('souls 2');for(let i=0;i<4;i++){await g.step(6);await shot('s'+i);}}
if(q==='c')await tab(3,'c');
if(q==='b'){await tab(3,'b');await press('pay 4');for(let i=0;i<6;i++){await g.step(6);await shot('b'+i);}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
