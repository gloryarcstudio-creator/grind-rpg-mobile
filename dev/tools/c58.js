// окно отряда. node c58.js ИМЯ [w — середина игры | n — самое начало | s — замены, пополнение и ведущий на глазах | v — пятеро и VIP]
const S=require('./shots.js');const [name,what='w']=process.argv.slice(2);
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);if(!r)console.log('нет',n);await g.step(3);return r;};
const shot=async(n,k=22)=>{await p.waitForTimeout(500);await g.step(2);await g.step(k);await g.shot(name+'_'+n);};
await g.step(60);await g.dbg('heard',99);
if(what==='n'){await press('squad');await shot('n1');await press('unit lisa');await shot('n2');}
else{await g.dbg('gates',4,99);await g.dbg('stat',0,3e4);await g.dbg('gems',900);await g.dbg('slots',what==='w'?3:4);for(const b of['bear','golem'])await g.dbg('beat:'+b);for(const [h,n] of[['lisa',3],['veresk',2],['grom',6],['klyk',1]])await g.dbg('hero:'+h,n);if(what==='v'){await g.dbg('vip',500);for(const h of['sever','bulat'])await g.dbg('hero:'+h,3);}await g.dbg('pet:cub',90);await g.dbg('team:'+(what==='v'?'iskra,lisa,veresk,grom,bulat':'iskra,lisa'),1);await g.step(20);await press('squad');}
if(what==='w'){await shot('w1',40);await press('unit lisa');await shot('w2',14);await press('unit sever');await shot('w3',4);await press('unit mara');await shot('w4',4);await press('unit grom');await shot('w5',4);}
if(what==='s'){await shot('s1');await press('unit grom');await press('join');for(let i=0;i<4;i++){await g.step(7);await g.shot(name+'_s'+(i+2));}await press('unit veresk');await press('join');await g.step(40);await press('unit klyk');await press('join');await g.step(6);await g.shot(name+'_s6');await press('seat 1');await g.step(12);await g.shot(name+'_s7');await g.step(30);await press('unit grom');await press('lead');await g.step(10);await g.shot(name+'_s8');await g.step(40);await g.shot(name+'_s9');}
if(what==='v'){await shot('v1',40);await press('best');await g.step(14);await g.shot(name+'_v2');await shot('v3',40);await press('about');await shot('v4');await press('close');await shot('v5');}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,700));process.exit(1)});
