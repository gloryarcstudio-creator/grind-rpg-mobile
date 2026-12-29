// Лагеря разбойников: node b19.js a|b|c|m. a — виды лагерей, b — тревога и бой, c — разгром, m — карты
const S=require('./shots.js');
const press=async(g,n)=>{await g.p.evaluate('game.shot().length');const ok=await g.p.evaluate(n=>game.ex.Press(n),n);if(!ok)console.log('НЕ НАЖАЛОСЬ',n);await g.step(2);return ok;};
const camps=[[-19,27],[20.8,60.5],[-20.6,64],[21.4,104],[-20.6,111],[-21,129.5],[20.9,143.5]];
const open=async g=>{await g.step(140);for(const b of['bear','golem','frost','king'])await g.dbg('beat:'+b);await g.step(5);};
const pick=(process.argv[3]||'0,1,2,3,4,5,6').split(',').map(Number);
const scenes={
a:async g=>{await open(g);await g.dbg('hp',1e9);for(const i of pick){const[x,y]=camps[i];await g.dbg('go',x,y-2.6);await g.dbg('calm');await g.step(12);await g.shot('b_camp'+i);}},
b:async g=>{await g.step(140);for(const h of['lisa','veresk'])await g.dbg('hero:'+h,3);await g.dbg('stat',2,20);await g.dbg('go',-6,22);await g.dbg('stat',0,400);await g.dbg('stat',2,14);await g.step(40);await g.shot('b_near');for(let i=0;i<9;i++){await g.axis(-1,.3);await g.step(i<3?16:8);await g.shot('b_alarm'+i);}await g.axis(0,0);for(let i=0;i<4;i++){await g.step(20);await g.shot('b_fight'+i);}},
c:async g=>{await g.step(140);for(const h of['lisa','veresk'])await g.dbg('hero:'+h,3);await g.dbg('stat',0,4000);await g.dbg('go',-16,27);await g.step(20);for(const m of['bandit','bandit','robber','robber','chief'])await g.dbg('kill:'+m);for(let i=0;i<8;i++){await g.step(i<4?5:14);await g.shot('b_rout'+i);}await g.step(120);await g.shot('b_after');await g.dbg('day',1);await g.step(30);await g.shot('b_day');console.log(JSON.stringify(await g.state()));},
// снимки для показа: отряд заходит через ворота
p:async g=>{await g.step(140);for(const b of['bear','golem','frost'])await g.dbg('win:'+b);await g.dbg('slots',4);for(const h of['lisa','veresk','grom'])await g.dbg('hero:'+h,3);await g.dbg('heard',9);for(const i of pick){const[k,[x,y],[dx,dy]]=[i,camps[i],[[1,-.35],[-1,.1],[1,.1],[-1,.1],[1,.1],[1,.05],[-1,.05]][i]];await g.dbg('stat',0,60000);await g.dbg('stat',2,[40,90,90,200,200,500,500][i]);await g.dbg('go',x+dx*9,y+dy*9);await g.dbg('calm');await g.step(40);await g.axis(-dx,-dy);for(let n=0;n<7;n++){await g.step(12);if(n==2)await g.axis(0,0);await g.shot('p_c'+k+'_'+n);}}},
m:async g=>{await open(g);for(const i of[0,3,5]){await g.dbg('go',camps[i][0],camps[i][1]-6);await g.step(30);}await g.dbg('lit');await g.step(10);await press(g,'map');await g.step(20);await g.shot('b_map');}
};
(async()=>{const g=await S.start(+process.env.W||undefined,+process.env.H||undefined);const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms');await g.end();})();
