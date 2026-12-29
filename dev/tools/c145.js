// Кнопки по бокам в бою: node c145.js ИМЯ [ВРАГИ] [X,Y] → /tmp/shots/ИМЯ_0…7.jpg: до боя, как кнопки съёживаются, бой, после боя. TEAM, OFFER=1 с предложением слева
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t145',L='wolf,wolf,boar',AT='-3,24']=process.argv,g=await S.start(+E.W||390,+E.H||844),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else if(i>2)break;await g.step(6);}};
await g.step(20);await g.dbg('slots',5);for(const h of(E.TEAM||'iskra,lisa,veresk,grom').split(','))await g.dbg('hero:'+h,6);await clear();await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('vip',40);await g.dbg('stat',0,9e8);await clear();
const[x,y]=AT.split(',').map(Number);await g.dbg('go',x,y);await g.dbg('hush',14);await g.step(150);await clear();let n=0;const shot=()=>g.shot(N+'_'+n++);await shot();
const A=L.split(',');for(let i=0;i<A.length;i++)await g.dbg('bring:'+A[i],2.2*Math.cos(i*1.7+.3),2.4*Math.sin(i*1.7+.3));await g.dbg('stout',+E.TOUGH||9e5,9);
await g.step(3);await shot();await g.step(3);await shot();await g.step(3);await shot();await g.step(30);await shot();await g.step(60);await shot();await g.dbg('hush',14);await g.step(94);await shot();await g.step(8);await shot();
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
