// Четыре сундука и сцена открытия. node u18.js a|b|c|d|e|f
const S=require('./shots.js');
const press=async(g,n)=>{await g.p.evaluate('game.shot().length');const ok=await g.p.evaluate(n=>game.ex.Press(n),n);if(!ok)console.log('НЕ НАЖАЛОСЬ',n);await g.step(2);return ok;};
const state=async g=>JSON.parse(await g.p.evaluate('game.ex.State()'));
const shop=async g=>{await press(g,'shop');await press(g,'tab 1');await g.step(3);};
const done=async g=>{await g.p.evaluate('game.shot().length');return g.p.evaluate("game.ex.Has('unbox done')");};
const scenes={
// лавка в начале и после всех боссов
a:async g=>{await g.step(140);await g.dbg('gems',40);await shop(g);await g.shot('u_shop0');await press(g,'close');for(const b of['bear','golem','frost'])await g.dbg('win:'+b);await g.dbg('gems',600);await g.dbg('slots',3);await g.step(5);console.log(JSON.stringify(await state(g)));},
// один новобранец по кадрам
b:async g=>{await g.step(140);await g.dbg('gems',400);await shop(g);await press(g,'chest 0');for(let i=0;i<14;i++){await g.shot('u_one'+i);await g.step(i<3?4:i<6?8:6);}console.log(JSON.stringify(await state(g)));},
// пять героев: чемпион после хозяина стужи, сам идёт до конца, потом праздники новых героев
c:async g=>{await g.step(140);for(const b of['bear','golem','frost'])await g.dbg('beat:'+b);await g.dbg('gems',900);await g.step(5);await shop(g);await g.shot('u_shop1');await press(g,'chest 3');await g.step(38);await g.shot('u_five0');let n=0;for(;n<40&&!(await done(g));n++)await g.step(12);console.log('до итога тиков',38+n*12);await g.step(3);await g.shot('u_five1');await g.step(12);await g.shot('u_five2');await g.step(25);await g.shot('u_five3');await press(g,'unbox done');for(let i=0;i<4;i++){await g.step(40);await g.shot('u_feast'+i);if((await state(g)).feast)await press(g,'feast');}console.log(JSON.stringify(await state(g)));},
// всё сразу, ещё раз и нажатия
e:async g=>{await g.step(140);await g.dbg('beat:bear');await g.dbg('gems',900);await g.step(5);await shop(g);await press(g,'chest 1');await g.step(20);await press(g,'unbox');await g.step(30);await press(g,'unbox skip');for(let i=0;i<6;i++){await g.step(14);await g.shot('u_all'+i);}await press(g,'unbox more');let n=0;for(;n<30&&!(await done(g));n++){await g.step(8);await press(g,'unbox');}console.log('с нажатиями тиков',n*8);await g.step(30);await g.shot('u_all6');await press(g,'unbox done');for(let i=0;i<6;i++){await g.step(60);if((await state(g)).feast)await press(g,'feast');}await g.shot('u_all7');console.log(JSON.stringify(await state(g)));},
// снимки для показа
p:async g=>{await g.step(140);for(const b of['bear','golem','frost','king'])await g.dbg('beat:'+b);await g.dbg('gems',9000);for(const h of['lisa','veresk','grom'])await g.dbg('hero:'+h,3);await g.step(5);await shop(g);await g.shot('p_shop');await press(g,'chest 3');await g.step(33);await g.shot('p_shake');for(let k=0;k<5;k++){await g.step(k?39:36);for(let i=0;i<4;i++){await g.step(3);await g.shot('p_card'+k+'_'+i);}}for(let n=0;n<30&&!(await done(g));n++)await g.step(12);await g.step(22);await g.shot('p_sum');},
// сундук мастера и ежедневный
d:async g=>{await g.step(140);await g.dbg('gems',900);await g.step(3);await press(g,'gear');await press(g,'master');await press(g,'buy gear');for(let i=0;i<4;i++){await g.step(28);await g.shot('u_gear'+i);}await press(g,'unbox more');await g.step(100);await g.shot('u_gear4');await press(g,'unbox done');await g.step(4);await g.shot('u_gear5');await press(g,'close');await g.dbg('vip',5000);await g.step(200);await g.shot('u_day0');await press(g,'daily');for(let i=1;i<9;i++){await g.step(28);await g.shot('u_day'+i);}},
};
(async()=>{const g=await S.start(+process.env.W||undefined,+process.env.H||undefined);const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms');await g.end();})();
