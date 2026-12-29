// Темп: настройки с быстрым ростом, бой обычным отрядом каждой земли. c33.js s — окно, 1..6 — земля
const S=require('./shots.js');const w=process.argv[2]||'s';
const L={2:['imp',1100,900,['lisa','veresk']],3:['snowwolf',5000,4000,['lisa','veresk','grom']],4:['varan',22000,17000,['grom','klyk','sever']],5:['hound',80000,60000,['sever','yara','vikhr']],6:['skeleton',300000,220000,['zola','bulat','vikhr']]};
(async()=>{const g=await S.start(390,844);await g.step(120);
if(w==='s'){const press=async n=>{await g.p.evaluate(n=>{game.ex.Draw();if(!game.ex.Press(n))console.warn('нет кнопки '+n);},n);await g.step(4);};
 await press('settings');await g.shot('p_s0');await press('fast');await g.step(20);await g.shot('p_s1');await press('close');await g.step(30);await g.shot('p_s2');}
for(const k of w.split('').filter(c=>L[c])){const [id,hp,at,hs]=L[k];await g.dbg('heard',99);await g.dbg('gates',+k-1);await g.dbg('slots',4);for(const h of hs)await g.dbg('hero:'+h,3);await g.dbg('stat',0,hp);for(const i of[2,3,4])await g.dbg('stat',i,at/4);
 const e=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),id));await g.dbg('go',e.x,e.y-4.5);await g.axis(0,1);await g.step(24);await g.axis(0,0);for(let i=0;i<4;i++){await g.step(30);await g.shot('p_'+k+i);}console.log(k,JSON.stringify(await g.state()).slice(0,200));}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
