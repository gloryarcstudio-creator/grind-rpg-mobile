// Броня и лавка: звери, которые её дают, окно отряда и три вкладки лавки. node a1.js a|b|c|d
const S=require('./shots.js');const tap=async(g,x,y)=>{await g.p.mouse.click(x,y);await g.step(3);};
const press=async(g,n)=>{await g.p.evaluate('game.shot().length');const ok=await g.p.evaluate(n=>game.ex.Press(n),n);if(!ok)console.log('НЕ НАЖАЛОСЬ',n);await g.step(3);};
const near=async(g,id,n,dy=-2.6)=>{const e=JSON.parse(await g.p.evaluate(i=>game.ex.Where(i),id));await g.dbg('go',e.x+.6,e.y+dy);await g.step(n);return e;};
const scenes={
a:async g=>{await g.step(140);await g.shot('a_shop0');await press(g,'shop');await g.shot('a_shop1');await g.dbg('gems',400);await press(g,'kit Melee 0');await press(g,'kit Hp 2');await g.step(4);await g.shot('a_shop2');await press(g,'tab 1');await g.shot('a_shop3');await press(g,'tab 2');await g.shot('a_shop4');},
b:async g=>{await g.dbg('stat',0,900);await near(g,'hedgehog',25);await g.shot('a_hog');await g.step(20);await g.shot('a_hog2');await g.dbg('gates',2,9);await near(g,'turtle',30,-3);await g.shot('a_turtle');await g.step(14);await g.shot('a_turtle2');},
c:async g=>{await g.dbg('stat',0,9000);await g.dbg('gates',3,17);await near(g,'snowowl',26,-4);await g.shot('a_owl');await g.step(16);await g.shot('a_owl2');await near(g,'sandturtle',30,-3);await g.shot('a_sturtle');await near(g,'sandowl',30,-4);await g.shot('a_sowl');await g.step(12);await g.shot('a_sowl2');},
d:async g=>{await g.dbg('stat',0,900);await g.dbg('kill:bear');await g.dbg('hero:lisa',2);await g.dbg('hero:veresk',3);for(const[i,v]of[[5,12],[7,4],[8,31]])await g.dbg('stat',i,v);await g.dbg('gems',500);await g.step(170);await press(g,'squad');await g.shot('a_squad');await press(g,'close');await press(g,'shop');await g.shot('a_shop5');await press(g,'tab 1');await press(g,'chest 1');await g.step(6);await g.shot('a_shop6');},
};
(async()=>{const g=await S.start();const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms');await g.end();})();
