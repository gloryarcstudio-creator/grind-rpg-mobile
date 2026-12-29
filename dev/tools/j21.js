// Гибель врага, усиление и настройки: node j21.js a|b|c|d
const S=require('./shots.js');
const press=async(g,n)=>{await g.p.evaluate('game.shot().length');const ok=await g.p.evaluate(n=>game.ex.Press(n),n);if(!ok)console.log('НЕ НАЖАЛОСЬ',n);await g.step(2);return ok;};
const scenes={
// a — волк и разбойник: удар, полёт, рассыпание
a:async g=>{await g.step(140);await g.dbg('heard',9);await g.dbg('stat',0,3000);await g.dbg('stat',2,60);await g.dbg('go',14,17);for(let i=0;i<24;i++){await g.step(4);await g.shot('j_a'+i);}},
// b — карточки усиления: герой, вещь, питомец, очередь из трёх
b:async g=>{await g.step(140);await g.dbg('heard',9);await g.dbg('beat:bear');await g.dbg('slots',3);await g.dbg('hero:lisa',2);await g.dbg('stat',0,3000);await g.dbg('go',5,-1);await g.step(200);
 await g.dbg('hero:iskra',2);await g.dbg('gain:iskra');for(let i=0;i<10;i++){await g.step(i<4?3:10);await g.shot('j_b'+i);}
 await g.dbg('gear:sword',1);await g.dbg('forge:sword');await g.step(12);await g.shot('j_bg');await g.step(90);await g.dbg('pet:cub',1);await g.step(100);await g.dbg('raise',30);await g.step(12);await g.shot('j_bp');
 await g.step(100);await g.dbg('hero:lisa',5);await g.dbg('gain:lisa');await g.dbg('gain:iskra');await g.dbg('forge:sword');await g.step(12);await g.shot('j_bq0');await g.step(45);await g.shot('j_bq1');await g.step(45);await g.shot('j_bq2');},
// c — разные враги рассыпаются: сцена у босса, лагерь, голем
c:async g=>{await g.step(140);await g.dbg('heard',9);await g.dbg('stat',0,90000);await g.dbg('stat',2,900);for(const b of['bear','golem','frost','king'])await g.dbg('beat:'+b);await g.dbg('gates');
 for(const [n,x,y] of [['sheep',0,0],['wolf',0,0],['deer',0,0],['bear',0,0]]){const w=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),n));if(!w){console.log('нет',n);continue;}await g.dbg('go',w.x,w.y-(n==='bear'||n==='golem'?2.6:1.2));const boss=n==='bear'||n==='golem';await g.step(boss?150:3);if(boss)await g.dbg('kill:'+n);for(let i=0;i<14;i++){await g.step(boss?6:4);await g.shot('j_c_'+n+i);}}},
// d — настройки и цена кадра
d:async g=>{await g.step(140);await press(g,'settings');await g.step(6);await g.shot('j_d0');await press(g,'fps 120');await g.step(6);await g.shot('j_d1');console.log('rate',await g.p.evaluate('game.ex.Rate()'));await press(g,'fps 30');console.log('rate',await g.p.evaluate('game.ex.Rate()'));},
// p — снимки для показа: рассыпается олень, рассыпается Шатун, карточка усиления
p:async g=>{await g.step(140);await g.dbg('heard',9);await g.dbg('slots',4);for(const h of['lisa','veresk'])await g.dbg('hero:'+h,3);await g.dbg('hero:iskra',4);await g.dbg('stat',0,9000);await g.dbg('stat',2,90);await g.axis(.4,1);await g.step(80);await g.axis(0,0);
 let w=JSON.parse(await g.p.evaluate(()=>game.ex.Where('deer')));await g.dbg('go',w.x,w.y-1.6);await g.step(4);await g.dbg('kill:near',2.6);for(let i=0;i<8;i++){await g.step(3);await g.shot('j_p_deer'+i);}
 await g.step(120);await g.dbg('go',4,-1);await g.step(150);await g.dbg('gain:lisa');for(let i=0;i<4;i++){await g.step(8);await g.shot('j_p_card'+i);}
 w=JSON.parse(await g.p.evaluate(()=>game.ex.Where('bear')));await g.dbg('go',w.x,w.y-2.8);await g.step(160);await g.dbg('kill:bear');for(let i=0;i<10;i++){await g.step(6);await g.shot('j_p_bear'+i);}},
};
module.exports={scenes,press};
if(require.main===module)(async()=>{const g=await S.start(+process.env.W||undefined,+process.env.H||undefined);const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms');await g.end();})();
