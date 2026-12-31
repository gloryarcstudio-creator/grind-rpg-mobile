// Бой с боссом по кадрам: node c334.js ИМЯ golem 0,60,120,180 ; снимки ИМЯ_golem_КАДР. DY — откуда подходит отряд, Q=0 — слабая графика
const S=require('./shots.js');(async()=>{const[,,N,B,T='0,40,80,120']=process.argv,E=process.env;const g=await S.start(+(E.W||720),+(E.H||1280),'?test'),p=g.p;await g.step(20);
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
await g.dbg('gates',6,34);await g.dbg('heard',99);for(let i=0;i<7;i++)await g.dbg('lit',i);await g.dbg('stat',0,3e6);await g.dbg('slots',4);for(const h of(E.TEAM||'lisa,grom').split(','))await g.dbg('hero:'+h,3);
const w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),B));await g.dbg('go',w.x,w.y-(+(E.DY||5)));if(E.Q)await g.dbg('quality',+E.Q);
for(let i=0;i<60;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');if(s.duel===B&&!s.scene)break;await g.step(8);}
await g.dbg('hp',3e7);let was=0;for(const t of T.split(',')){await g.step(+t-was);was=+t;await g.dbg('hp',3e7);await g.shot(N+'_'+B+'_'+t.padStart(3,'0'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
