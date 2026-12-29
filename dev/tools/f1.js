// Первая минута глазами новичка: советы, рука, дорожка к цели. node f1.js a|b
const S=require('./shots.js');
const scenes={
a:async g=>{await g.step(20);await g.shot('f_0');await g.step(30);await g.shot('f_1');await g.axis(0,.9);await g.step(45);await g.axis(0,0);await g.step(12);await g.shot('f_2');
 // идём к ближайшему зверю сами: цель берём из состояния игры
 for(let i=0;i<60;i++){const s=await g.state();if(s.kills>0)break;const p=await g.p.evaluate('game.ex.Goal()').then(JSON.parse);const dx=p.x-s.x,dy=p.y-s.y,l=Math.hypot(dx,dy)||1;await g.axis(l>1.2?dx/l:0,l>1.2?dy/l:0);await g.step(8);}
 await g.axis(0,0);await g.step(20);await g.shot('f_3');await g.step(140);await g.shot('f_4');await g.step(100);await g.shot('f_5');},
b:async g=>{await g.dbg('stat',2,60);for(let i=0;i<400;i++){const s=await g.state();if(s.quest>=1)break;const p=await g.p.evaluate('game.ex.Goal()').then(JSON.parse);const dx=p.x-s.x,dy=p.y-s.y,l=Math.hypot(dx,dy)||1;await g.axis(l>1.2?dx/l:0,l>1.2?dy/l:0);await g.step(8);}
 await g.axis(0,0);for(let i=0;i<9;i++){await g.step(60);const t=await g.p.evaluate('game.ex.Tip()');console.log(i,t);if(t==='Quest'){await g.shot('f_6');break;}}
 await g.step(230);await g.dbg('gems',60);await g.step(50);console.log(await g.p.evaluate('game.ex.Tip()'));await g.shot('f_7');await g.dbg('go',-6,5);await g.dbg('hp',12);await g.step(40);console.log(await g.p.evaluate('game.ex.Tip()'));await g.shot('f_8');await g.dbg('go',-1,9);await g.dbg('hp',12);await g.step(40);await g.shot('f_8b');await g.dbg('go',-1,3.5);await g.dbg('hp',12);await g.step(20);await g.shot('f_8c');},
c:async g=>{await g.dbg('gates',1,9);await g.dbg('stat',0,900);await g.dbg('go',9,20);await g.step(70);await g.shot('f_9');await g.dbg('go',-19,60);await g.step(60);await g.shot('f_10');
 await g.p.mouse.click(26,117);await g.step(12);await g.shot('f_11');},
};
(async()=>{const g=await S.start();const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms');await g.end();})();
