// c75.js ИМЯ КОМАНДА X Y DX DY [ID МНОГО]: отряд бежит по чистой земле и останавливается, потом бьётся с ID. Плащи, волосы, знаки. Q=0 быстрая картинка
const S=require('./shots.js');(async()=>{const [N,T,X,Y,DX,DY,id,n]=process.argv.slice(2);const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('slots',4);await g.dbg('gates',5,34);await g.dbg('heard',99);for(const h of T.split(','))await g.dbg('hero:'+h,3);await g.dbg('team:'+T,3);await clear();
if(process.env.Q)await g.dbg('quality',+process.env.Q);await g.dbg('stat',0,3e12);for(const s of[2,3,4])await g.dbg('stat',s,+process.env.STAT||5);await g.dbg('go',+X,+Y);await g.dbg('stage:none',0,0);await g.step(260);await clear();
await g.dbg('calm',60);await g.axis(+DX,+DY);await g.step(16);await g.shot(N+'_0');await g.step(8);await g.shot(N+'_1');await g.axis(-DX,-DY);await g.step(14);await g.shot(N+'_2');await g.axis(0,0);await g.step(40);await g.shot(N+'_3');
if(id){await g.dbg('stage:'+id,0,+n);await g.step(1);await p.waitForTimeout(400);for(let i=4;i<8;i++){await g.step(12);await g.shot(N+'_'+i);}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
