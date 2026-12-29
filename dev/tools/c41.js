// удары и движения покадрово. node c41.js КОГО [команда через запятую] — бой, 16 кадров через 0,1 с, WAIT=шагов до съёмки; node c41.js idle — отряд скучает
const S=require('./shots.js');(async()=>{const who=process.argv[2]||'wolf',team=(process.argv[3]||'lisa,veresk,klyk').split(',').filter(x=>x);const g=await S.start(390,844);
const at=async(n,dx,dy)=>{const w=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),n));await g.dbg('go',w.x+dx,w.y+dy);};
await g.step(140);await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('slots',4);await g.dbg('hush',0);for(const h of team)await g.dbg('hero:'+h,3);
await g.dbg('stat',0,1e8);
if(who==='idle'){await g.dbg('hush',60);await g.axis(1,.6);await g.step(60);await g.axis(0,0);await g.step(230);for(let i=0;i<12;i++){await g.step(15);await g.shot(`m_idle${i}`);}await g.axis(1,0);await g.step(10);await g.shot('m_idle_go');}
else{await at(who,-.4,-3.4);await g.step(+(process.env.WAIT||24));for(let i=0;i<16;i++){await g.step(3);await g.shot(`m_${who}${i}`);}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
