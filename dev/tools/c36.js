// Эволюция и коронные приёмы. c36.js c [герои] — каждый приём в бою, w — окно героя и полоски, f — праздник, p [герои] — показ на помосте
const S=require('./shots.js');const w=process.argv[2]||'cwfp';const L=process.env.LG?'_'+process.env.LG:'';
const T={iskra:[8,16,30,44],lisa:[10,17,24,36],veresk:[8,16,34,60],grom:[8,15,18,24],klyk:[8,13,16,22],sever:[14,34,60,76],yara:[8,11,15,24],vikhr:[12,30,60,100],zola:[14,24,29,36],bulat:[10,14,20,28],mara:[8,13,17,26],voron:[13,26,36,48]};
const who=process.argv[3]?process.argv[3].split(','):Object.keys(T);
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const press=async n=>{await g.p.evaluate(n=>{game.ex.Draw();if(!game.ex.Press(n))console.warn('нет кнопки '+n);},n);await g.step(4);};
await g.dbg('heard',99);await g.step(60);await g.dbg('gates',3,14);await g.dbg('slots',2);await g.dbg('hush',0);for(const b of['bear','golem','frost'])await g.dbg('beat:'+b);await g.dbg('stat',0,9e6);await g.dbg('stat',1,1e6);
const at=JSON.parse(await g.p.evaluate(i=>game.ex.Where(i),process.env.AT||'wolf'));
if(/c/.test(w))for(const h of who){await g.dbg('team:'+(h==='iskra'?'iskra':'iskra,'+h),30);await g.dbg('go',at.x,at.y-2.2);await g.dbg('stout',4e7,14);await g.step(50);await g.dbg('stout',4e7,14);await g.dbg('crown',h==='iskra'?1:0);if(h!=='iskra')await g.dbg('crown:'+h,1);
 let n=0,go=false;for(let i=0;i<90&&!go;i++){await g.step(1);go=(await g.p.evaluate(()=>game.ex.State())).includes('"feat":1');}
 if(!go)console.log(h,'приём не начался');for(const k of T[h]){await g.step(k-n);n=k;await g.shot('y_'+h+T[h].indexOf(k)+L);}await g.step(90);}
if(/w/.test(w)){await g.dbg('slots',4);await g.dbg('team:iskra,lisa,veresk,grom',18);await g.dbg('hero:iskra',31);await g.dbg('hero:grom',26);await g.dbg('hero:veresk',26);await g.dbg('crown',.6);await g.step(40);await g.dbg('crown:iskra',1);await g.step(30);await g.shot('y_w0'+L);
 await press('squad');await g.shot('y_w1'+L);await press('unit veresk');await press('about');await g.step(24);await g.shot('y_w2'+L);await press('next');await g.step(24);await g.shot('y_w3'+L);await press('close');await press('unit lisa');await press('about');await g.step(24);await g.shot('y_w4'+L);await press('close');await press('close');}
if(/p/.test(w)){await g.dbg('gems',99);await press('squad');for(const h of who){await press('unit '+h);await press('about');await g.step(20);await press('evolution');let n=4;for(const k of T[h].slice(0,3)){await g.step(k-n);n=k;await g.shot('y_p_'+h+T[h].indexOf(k)+L);}await press('close');}await press('close');}
if(/f/.test(w)){await g.dbg('team:iskra,zola',7);await g.step(20);await g.dbg('gain:zola');await g.step(30);await g.shot('y_f0'+L);await g.step(16);await g.shot('y_f1'+L);await g.step(26);await g.shot('y_f2'+L);await g.step(24);await g.shot('y_f3'+L);}
console.log(JSON.stringify(await g.state()).slice(0,300));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
