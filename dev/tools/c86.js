// бой кадр за кадром: node c86.js ИМЯ БОСС|stage:ID X Y КАДРОВ ШАГ. Отряд из SAVE, STOUT здоровье врагов, WAIT кадров до первого снимка
const S=require('./shots.js');(async()=>{const[,,N,who,X,Y,F='12',ST='2']=process.argv;const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else if(i>2)break;await g.step(6);}};
await g.step(20);await g.dbg('slots',5);if(process.env.TEAM)for(const h of process.env.TEAM.split(','))await g.dbg('hero:'+h,20);await clear();await g.dbg('heard',99);await g.dbg('gates',5,34);await g.dbg('stat',0,9e8);await clear();
if(who.startsWith('stage:')){await g.dbg('go',+X,+Y-9);await g.step(30);await clear();const[,id,h,n]=who.split(':');await g.dbg('stage:'+id,+h,+n);await g.step(4);}
else{await g.dbg('rise');await g.step(6);await g.dbg('go',+X,+Y-6.5);await g.step(30);await press('meet');await g.step(60);await clear();}
await g.dbg('stout',+process.env.STOUT||5e6,16);for(let i=0;i<4;i++){await g.step(+process.env.WAIT/4||20);await clear();}
for(let i=0;i<+F;i++){await g.step(+ST);await g.shot(N+'_'+String(i).padStart(2,'0'));}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
