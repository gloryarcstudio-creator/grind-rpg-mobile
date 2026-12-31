// Звери в бою вблизи: node c339.js ИМЯ x,y wolf,boar,… ; каждого зовут по одному с севера, снимки ИМЯ_зверь_КАДР.jpg. Q=0 — слабая графика, WEB= другая сборка, T=кадры
const S=require('./shots.js');(async()=>{const[,,N,XY,L]=process.argv,E=process.env;const g=await S.start(720,1280,'?test'),p=g.p;await g.step(20);const[x,y]=XY.split(',').map(Number);
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
await g.dbg('gates',6,34);await g.dbg('heard',99);for(let i=0;i<7;i++)await g.dbg('lit',i);await g.dbg('hero:'+(E.HERO||'lisa'),3);await g.dbg('slots',1);await g.dbg('team:'+(E.HERO||'lisa'));await g.dbg('stat',0,3e6);if(E.Q)await g.dbg('quality',+E.Q);await g.dbg('go',x,y);await g.dbg('hush',14);await g.dbg('calm',1);
for(let i=0;i<30;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(8);}
for(const n of L.split(',')){await g.dbg('bring:'+n,+(E.DX||0),+(E.D||3.6));await g.dbg('stout',9e15,14);await g.dbg('hp',3e7);let was=0;for(const t of(E.T||'14,60,84').split(',')){await g.step(+t-was);was=+t;await g.dbg('hp',3e7);await g.shot(N+'_'+n+'_'+t);}await g.dbg('hush',14);await g.step(4);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
