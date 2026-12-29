// Лагеря Огненной горы: node c25.js a|b|c|d|m. a — виды, b — горшки и пламя, c — молот кузнеца, d — тревога и разгром, m — карты
const S=require('./shots.js');
const press=async(g,n)=>{await g.p.evaluate('game.shot().length');const ok=await g.p.evaluate(n=>game.ex.Press(n),n);if(!ok)console.log('НЕ НАЖАЛОСЬ',n);await g.step(2);return ok;};
const camps=[[22.5,173],[-22,194.5],[22.5,200.5]];
const open=async g=>{await g.step(140);for(const b of['bear','golem','frost','king'])await g.dbg('beat:'+b);await g.step(5);await press(g,'feast').catch(()=>0);};
const team=async g=>{await g.dbg('slots',4);for(const h of['lisa','veresk','grom'])await g.dbg('hero:'+h,12);await g.dbg('heard',99);await g.dbg('stat',0,9e5);await g.dbg('hp',1e9);};
const scenes={
a:async g=>{await open(g);await team(g);for(const i of(process.argv[3]||'0,1,2').split(',').map(Number)){const[x,y]=camps[i];await g.dbg('go',x+(x>0?-2:2),y-2.6);await g.dbg('calm');await g.step(12);await g.shot('c_camp'+i);}},
b:async g=>{await open(g);await team(g);await g.dbg('go',14.5,173);await g.step(30);for(let i=0;i<14;i++){await g.step(12);await g.shot('c_pot'+i);}},
c:async g=>{await open(g);await team(g);await g.dbg('go',-15,195);await g.step(30);await g.axis(-1,0);await g.step(40);await g.axis(0,0);for(let i=0;i<20;i++){await g.step(10);await g.shot('c_ham'+i);}},
d:async g=>{await open(g);await team(g);await g.dbg('stat',2,60000);await g.dbg('stat',1,60000);await g.dbg('go',15.5,200);await g.step(14);await g.shot('c_alarm0');await g.step(24);await g.shot('c_alarm1');for(let i=0;i<40;i++){await g.step(30);const s=await g.state();if(i%6==0)await g.shot('c_rout'+i);}await g.shot('c_rout');},
// снимки для показа: лагерь ещё спокоен, потом бой
p:async g=>{await g.dbg('slots',4);for(const h of['zola','grom','sever'])await g.dbg('hero:'+h,6);await g.dbg('stat',0,900000);await g.dbg('gates',4,6);await g.dbg('heard',99);await g.dbg('go',-3,168);await g.dbg('hush',16);await g.step(170);
 for(const[i,x,y]of[[0,19.4,172],[1,-19,193.4],[2,19.6,199.6]]){await g.dbg('go',x,y);await g.step(2);await g.shot('c_p'+i);await g.dbg('go',-3,168);await g.step(30);}
 await g.dbg('go',-15.4,194);for(let k=0;k<12;k++){await g.step(9);await g.shot('c_q'+k);}},
m:async g=>{await open(g);await g.dbg('lit');for(const[x,y]of camps){await g.dbg('go',x,y-5);await g.step(30);}await press(g,'map');await g.step(20);await g.shot('c_map');await g.p.evaluate(()=>game.ex.Draw());await g.p.evaluate(([x,y])=>game.ex.TapMap(x,y),[-17.6,191.8]);await g.step(20);await g.shot('c_map1');}
};
(async()=>{const g=await S.start(+process.env.W||undefined,+process.env.H||undefined);const t=Date.now();try{await scenes[process.argv[2]](g);}catch(e){console.log('FAIL',e);}console.log(process.argv[2],Date.now()-t,'ms',g.errors||'');process.exit(0);})();
