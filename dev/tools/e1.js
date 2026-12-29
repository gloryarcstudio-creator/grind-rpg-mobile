// Снаряжение: вещи на Искре, сундуки на карте, окно. node e1.js a|b|c|d
const S=require('./shots.js');
const press=async(g,n)=>{await g.p.evaluate('game.shot().length');const ok=await g.p.evaluate(n=>game.ex.Press(n),n);if(!ok)console.log('НЕ НАЖАЛОСЬ',n);await g.step(3);};
const state=async g=>JSON.parse(await g.p.evaluate('game.ex.State()'));
const near=async(g,id,n,dy=-2.6)=>{const e=JSON.parse(await g.p.evaluate(i=>game.ex.Where(i),id));await g.dbg('go',e.x+.6,e.y+dy);await g.step(n);return e;};
const scenes={
// первый сундук леса: круг, открытие, шлем сразу на Искре
a:async g=>{await g.step(140);await g.shot('e_start');await g.dbg('cache',0,2.6);await g.step(30);await g.shot('e_hoard0');await g.dbg('cache',0);await g.step(20);await g.shot('e_hoard1');for(let i=0;i<14&&(await state(g)).caches<1;i++)await g.step(3);await g.step(5);await g.shot('e_hoard2');await g.step(14);await g.shot('e_hoard3');await g.step(60);await g.shot('e_hoard4');console.log(JSON.stringify(await state(g)));},
// окно
b:async g=>{await g.step(140);await press(g,'gear');await g.shot('e_win0');await g.dbg('kill:bear');await press(g,'close');await g.step(6);for(const[n,l]of[['cap',4],['boards',2],['bearhood',1],['cleaver',3]])await g.dbg('gear:'+n,l);await g.dbg('gems',400);await g.step(150);await press(g,'gear');await press(g,'shelf 1');await press(g,'item bearhood');await g.shot('e_win1');await press(g,'master');await press(g,'buy gear');await g.step(110);await press(g,'unbox done');await g.step(8);await g.shot('e_win2');await press(g,'shelf 2');await press(g,'item mirror');await g.shot('e_win3');console.log(JSON.stringify(await state(g)));},
// четыре набора в бою
c:async g=>{await g.axis(0,.9);await g.step(50);await g.axis(0,0);await g.step(130);await g.dbg('stat',0,20000);await g.dbg('gates',3,17);const L=[['sword','cap','boards','boar'],['cleaver','bearhood','slab','wolf'],['icicle','icecrown','shell','yeti'],['sun','sandcrown','mirror','tomb']];for(let i=0;i<4;i++){for(let k=0;k<3;k++)await g.dbg('gear:'+L[i][k],3);await near(g,L[i][3],16,-2);await g.shot('e_set'+i);await g.step(7);await g.shot('e_fight'+i);}},
// без щита два клинка
d:async g=>{await g.dbg('stat',0,20000);await g.dbg('gates',3,17);await g.dbg('gear:sun',3);await g.dbg('bare',2);await near(g,'tomb',14,-2);await g.shot('e_dual');await g.dbg('cache',6,3);await g.step(20);await g.shot('e_hoard_sand');await g.dbg('cache',5,3);await g.step(20);await g.shot('e_hoard_snow');await g.dbg('cache',2,3);await g.step(20);await g.shot('e_hoard_stone');},
};
(async()=>{const g=await S.start();const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms');await g.end();})();
