// Снаряжение дракона и наборы. node s17.js a|b|c|d|e|f
const S=require('./shots.js');
const press=async(g,n)=>{await g.p.evaluate('game.shot().length');const ok=await g.p.evaluate(n=>game.ex.Press(n),n);if(!ok)console.log('НЕ НАЖАЛОСЬ',n);await g.step(3);};
const state=async g=>JSON.parse(await g.p.evaluate('game.ex.State()'));
const near=async(g,id,n,dy=-2.6)=>{const e=JSON.parse(await g.p.evaluate(i=>game.ex.Where(i),id));await g.dbg('go',e.x+.6,e.y+dy);await g.step(n);return e;};
const wear=async(g,l,n=3)=>{for(const x of l)await g.dbg('gear:'+x,n);};
const SETS=[['sword','cap','boards'],['cleaver','bearhood','slab'],['icicle','icecrown','shell'],['sun','sandcrown','mirror'],['fang','wyrmhelm','scales']];
const rich=async g=>{await g.step(140);await g.dbg('stat',0,1e6);await g.dbg('stat',2,3000);await g.dbg('gates',4,20);};
const scenes={
// окно: начало игры, половина набора, набор дракона, надеть набор одной кнопкой
a:async g=>{await g.step(140);await press(g,'gear');await g.shot('s_win0');await press(g,'shelf 0');await press(g,'item fang');await g.shot('s_win1');await press(g,'close');await rich(g);for(const s of SETS)await wear(g,s,2);await g.dbg('gems',400);await g.step(150);await press(g,'gear');await g.step(6);await g.shot('s_win2');await press(g,'item icicle');await press(g,'wear set');await g.step(6);await g.shot('s_win3');await press(g,'shelf 1');await press(g,'item icecrown');await press(g,'shelf 0');await press(g,'item cleaver');await press(g,'wear');await g.step(6);await g.shot('s_win4');console.log(JSON.stringify(await state(g)));},
// сияние каждого набора и клинок
b:async g=>{await rich(g);await g.dbg('go',0,8);for(let i=1;i<5;i++){await wear(g,SETS[i]);await g.step(i==1?150:120);await g.shot('s_aura'+i);}},
// волна огня дракона
c:async g=>{await rich(g);await wear(g,SETS[4]);await g.step(150);await near(g,'hound',2,-1.5);let n=0;for(let i=0;i<60&&n<5;i++){await g.step(3);const s=await state(g);if(s.flare||n){await g.shot('s_flare'+n);n++;}}console.log('кадров волны',n);},
// рёв
d:async g=>{await rich(g);await wear(g,['wyrmhelm']);await g.step(150);await g.dbg('stat',2,-2900);await near(g,'yeti',70,-1.4);await g.dbg('hp',400000);for(let i=0;i<6;i++){await g.step(i?6:3);await g.shot('s_roar'+i);}},
// лёд
e:async g=>{await rich(g);await wear(g,SETS[2]);await g.step(150);await g.dbg('stat',2,-2900);await near(g,'yeti',10,-1.4);let n=0;for(let i=0;i<160&&n<5;i++){await g.step(3);const s=await state(g);if(s.ice||n){await g.shot('s_ice'+n);n++;}}console.log('кадров льда',n);},
// клинки вблизи, лицом к камере
g:async g=>{await rich(g);await g.dbg('go',0,8);for(let i=2;i<5;i++){await wear(g,SETS[i]);await g.step(100);await g.axis(.5,-.6);await g.step(9);await g.shot('s_run'+i);await g.axis(0,0);await g.step(10);await g.shot('s_blade'+i);await g.axis(0,.9);await g.step(12);await g.axis(0,0);}},
// снимок отряда с набором дракона
h:async g=>{await rich(g);for(const[h,n]of[['lisa',12],['veresk',6],['sever',5]]){await g.dbg('slots',4);await g.dbg('hero:'+h,n);}await wear(g,SETS[4]);await g.dbg('pet:drake',1);await g.step(150);await g.dbg('heard',-1);await near(g,'hound',2,-1.2);let n=0;for(let i=0;i<90&&n<7;i++){await g.step(2);const s=await state(g);if(s.flare||n){await g.shot('s_party'+n);n++;}}},
// первая победа над драконом: трофей и баннер набора
f:async g=>{await rich(g);await wear(g,['wyrmhelm','scales']);await g.step(150);await g.dbg('kill:dragon');for(let i=0;i<4;i++){await g.step(40);await g.shot('s_kill'+i);}await press(g,'onward');await g.step(80);await press(g,'onward');for(let i=0;i<3;i++){await g.step(25);await g.shot('s_after'+i);}},
};
(async()=>{const g=await S.start(+process.env.W||undefined,+process.env.H||undefined);const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms');await g.end();})();
