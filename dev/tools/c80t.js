// все пять ворот подряд без картинок: победа, добыча, сцена (целиком, касанием или лист закрыт кнопкой «Назад» телефона), проход в новую землю
const S=require('./shots.js');(async()=>{const g=await S.start();const p=g.p;const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(1);return r;};
const ys=[36,80,123,168,212],bosses=['bear','golem','frost','king','dragon'];let bad=0;const ok=(k,t)=>{if(!k)bad++;console.log(k?'ok  ':'FAIL',t);};
await g.step(60);await g.dbg('heard',99);await g.dbg('gates',0,9);await g.dbg('stat',0,9e6);
const clear=async()=>{for(let i=0;i<30;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.unbox)await press('unbox done');else if(s.window&&s.window!='spoils')await press('close');else return s;await g.step(8);}};
for(let i=0;i<5;i++){
 const way=['сцена','назад','касание','сцена','назад'][i];
 await g.dbg('go',0,ys[i]-2);await g.step(10);for(let k=0;k<40&&(await g.state()).scene;k++)await g.step(10);await g.axis(0,1);await g.step(60);await g.axis(0,0);let s=await g.state();ok(s.y<ys[i],`ворота ${i} закрыты: ${s.y}`);
 await g.dbg('go',0,ys[i]-15);await g.step(20);for(let k=0;k<40&&(await g.state()).scene;k++)await g.step(10);
 await g.dbg('kill:'+bosses[i]);for(let k=0;k<90&&(await clear()).window!='spoils';k++)await g.step(5);ok((await g.state()).window=='spoils','добыча');await g.step(60);
 // сначала уходит сцена победы, за ней новый питомец, и только потом камера идёт к воротам
 let k=0;for(;k<60&&!await press('onward');k++)await g.step(3);ok(k<60,'Дальше');
 for(k=0;k<140;k++){await g.step(3);s=await g.state();if(s.window)break;if(s.feast){await press('feast');continue;}if(way=='касание')await press('passage');}
 ok(s.window=='spoils',`Путь открыт через ${((k*3)/30).toFixed(1)} с, ${way}`);await g.step(100);if(way=='назад')await p.evaluate(()=>game.ex.Back());else ok(await press('onward'),'Вперёд');await g.step(25);
 await clear();s=await g.state();ok(!s.scene&&!s.window,'управление вернулось');
 await g.dbg('hush',14);await g.dbg('go',0,ys[i]-3);await g.step(4);await g.axis(0,1);await g.step(60);await g.axis(0,0);s=await g.state();ok(s.y>ys[i],`прошёл в ворота: ${s.y}`);await g.step(20);await clear();
}
console.log(bad?'ЕСТЬ ОШИБКИ '+bad:'всё прошло');await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
