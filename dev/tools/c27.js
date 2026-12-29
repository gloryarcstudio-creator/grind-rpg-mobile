// Старый погост: node c27.js v|b|s|c|m|l. v — виды земли, b — бой с некромантом, s — его приёмы по одному, c — лагеря, m — карты и окна, l — Мара
const S=require('./shots.js');
const press=async(g,n)=>{await g.p.evaluate('game.shot().length');const ok=await g.p.evaluate(n=>game.ex.Press(n),n);if(!ok)console.log('НЕ НАЖАЛОСЬ',n);await g.step(2);return ok;};
const open=async(g,all)=>{await g.step(140);for(const b of['bear','golem','frost','king','dragon',...(all?['necro']:[])])await g.dbg('beat:'+b);await g.dbg('gates',all?6:5,1);await g.step(5);await press(g,'feast').catch(()=>0);};
const team=async(g,l=['zola','bulat','sever'])=>{await g.dbg('slots',4);for(const h of l)await g.dbg('hero:'+h,12);await g.dbg('heard',99);await g.dbg('stat',0,9e6);await g.dbg('hp',1e9);};
const look=async(g,n,x,y,quiet)=>{await g.dbg('go',x,y);if(quiet)await g.dbg('hush',22);await g.dbg('calm');await g.step(quiet?90:10);await g.shot(n);};
const views=[[0,212.5],[0,216],[-10,222],[9.5,221],[15,232],[-18,232],[4,240],[-15,246],[17,246],[0,247],[0,253.5],[20,254]];
const scenes={
v:async g=>{await open(g);await team(g);for(const i of(process.argv[3]||views.map((_,i)=>i).join()).split(',').map(Number))await look(g,'g_v'+i,...views[i],true);},
b:async g=>{await open(g);await team(g);await g.dbg('go',0,243.5);const n=+process.argv[3]||24;for(let i=0;i<n;i++){await g.step(12);await g.shot('g_b'+i);const s=await g.state();if(i%4==0)console.log(i,JSON.stringify(s).slice(0,260));}},
s:async g=>{await open(g);await team(g);await g.dbg('go',0,245.5);await g.step(150);for(const m of(process.argv[3]||'0,1,2,3').split(',')){await g.dbg('hp',1e9);await g.dbg('go',0,246);if(m==3){await g.dbg('fury',.5,-1);}else await g.dbg('fury',.9,+m);await g.dbg('slam');for(let i=0;i<14;i++){await g.step(8);await g.shot('g_s'+m+'_'+i);}}},
c:async g=>{await open(g);await team(g);const s=await g.state();for(const[i,x,y]of[[0,21.2,230.5],[1,-21,240.5]]){await look(g,'g_c'+i,x,y);for(let k=0;k<5;k++){await g.step(12);await g.shot('g_c'+i+'_'+k);}}},
m:async g=>{await open(g);await team(g);await g.dbg('lit');await g.dbg('go',0,222);await g.step(20);await press(g,'map');await g.step(20);await g.shot('g_map');await press(g,'close').catch(()=>0);await g.step(5);for(const w of['squad','pets']){await press(g,w);await g.step(10);await g.shot('g_'+w);await press(g,'close');await g.step(3);}},
l:async g=>{await open(g,true);await team(g,['mara','grom','veresk']);await g.dbg('pet:mosol',5);await g.dbg('go',-15,224);for(let i=0;i<12;i++){await g.step(9);await g.shot('g_l'+i);}}
};
(async()=>{const g=await S.start(+process.env.W||undefined,+process.env.H||undefined);const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms',g.errors||'');process.exit(0);})();
