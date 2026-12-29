// Окно отряда и предложения. c37.js s — сетка, вкладки, замена и лучший отряд, o — пять предложений и ярость, n — новичок с одним героем
const S=require('./shots.js');const w=process.argv[2]||'sno';const L=process.env.LG?'_'+process.env.LG:'';
(async()=>{const g=await S.start(390,+process.env.H||844);const press=async(n,k=4)=>{await g.p.evaluate(n=>{game.ex.Draw();if(!game.ex.Press(n))console.warn('нет кнопки '+n);},n);await g.step(k);};
await g.dbg('heard',99);await g.step(60);await g.dbg('hush',0);
if(/n/.test(w)){await press('squad');await g.shot('z_n0'+L);await press('unit lisa');await g.shot('z_n1'+L);await press('close');await g.dbg('beat:bear');await g.dbg('hero:lisa',1);await g.dbg('slots',2);await g.step(200);await g.shot('z_n2'+L);}
if(/s/.test(w)){await g.dbg('slots',4);for(const b of['bear','golem','frost'])await g.dbg('beat:'+b);await g.dbg('team:iskra,lisa,veresk,grom',9);await g.dbg('hero:iskra',26);await g.dbg('hero:klyk',5);await g.dbg('hero:yara',3);await g.dbg('hero:sever',2);await g.dbg('stat',2,140);await g.dbg('stat',3,90);await g.dbg('stat',4,170);await g.step(130);await g.shot('z_s0'+L);
 await press('squad');await g.shot('z_s1'+L);
 await press('unit yara');await press('join',8);await g.shot('z_s2'+L);await press('seat 1');await g.shot('z_s3'+L);await press('best');await g.shot('z_s4'+L);await press('close');await g.step(30);await g.shot('z_s5'+L);}
if(/o/.test(w)){await g.dbg('slots',4);for(const b of['bear','golem'])await g.dbg('beat:'+b);await g.dbg('team:iskra,lisa,grom',6);await g.dbg('go',0,-8);await g.step(40);for(const k of[1,2,3,4,5]){await g.dbg('offer',k);await g.step(20);await g.shot('z_o'+k+'a'+L);await press('offer',18);await g.shot('z_o'+k+'b'+L);await g.step(120);}}
console.log(JSON.stringify(await g.state()).slice(0,300));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
