// окно питомцев. node c57.js ИМЯ [w — свои и чужие | f — угощение и рост | o — все питомцы на поляне по очереди | n — в самом начале, когда никого нет | g — питомец пришёл]
const S=require('./shots.js');const [name,what='w']=process.argv.slice(2);
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);if(!r)console.log('нет',n);await g.step(3);return r;};
const shot=async(n,k=22)=>{await p.waitForTimeout(500);await g.step(2);await g.step(k);await g.shot(name+'_'+n);};
await g.step(60);await g.dbg('heard',99);await g.dbg('stat',0,3e4);
if(what==='g'){await g.dbg('kill:bear');for(let i=0,k=0;i<60&&k<3;i++){await g.step(12);const t=await p.evaluate(()=>{game.ex.Draw();return game.ex.Has('feast');});if(t){await g.step(8);await g.shot(name+'_g'+(++k));await g.step(24);await g.shot(name+'_g'+(++k));await press('feast');await g.step(20);await g.shot(name+'_g'+(++k));}else await p.evaluate(()=>{for(const n of['spoils','continue','take','next'])game.ex.Press(n);});}}
else if(what==='n'){await press('pet');await shot('n1');await press('pet fire');await shot('n2');}
else{await g.dbg('gates',4,99);await g.dbg('gems',900);for(const b of['bear','golem','frost'])await g.dbg('beat:'+b);for(const [i,x] of what==='o'?[['cub',900],['stone',500],['pup',300],['fawn',200],['owl',90],['drake',400],['mosol',60],['fire',12]]:[['stone',40],['pup',9],['cub',130]])await g.dbg('pet:'+i,x);await g.step(20);await press('pet');}
if(what==='w'){await shot('w1',50);await press('pet pup');await g.step(8);await g.shot(name+'_w2');await shot('w3',40);await press('pet drake');await shot('w4');await press('pet fawn');await shot('w5');await press('pet fire');await shot('w6');}
if(what==='f'){await press('pet pup');await g.step(40);await press('feed');for(let i=0;i<6;i++){await g.step(5);await g.shot(name+'_f'+(i+1));}await press('feed');await press('feed');await g.step(30);await press('use');await shot('f7',6);}
if(what==='o'){let k=0;for(const i of['cub','stone','pup','fawn','owl','drake','mosol','fire']){await press('pet '+i);await g.step(48);await g.shot(name+'_o'+(++k));}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,700));process.exit(1)});
