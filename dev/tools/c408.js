// Окна вокруг боя с боссом: победа, что открылось, поражение. SAVE=… node c408.js ИМЯ БОСС X,Y
const S=require('./shots.js');const[,,N='w',B='bear',P='0,24']=process.argv;const[X,Y]=P.split(',').map(Number);
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);let n=0;const cut=async w=>{const f=N+'_'+String(n++).padStart(2,'0');await g.shot(f);console.log(f,w);};
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.dead){await g.step(40);await press('rise');await g.step(10);}else if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.unbox)await press('unbox done');else if(s.feast)await press('feast');else if(s.window)await press('close');else return;await g.step(4);}};
await g.step(20);await clear();
if(!process.env.LOSE){await g.dbg('go',X,Y);await g.step(30);await clear();await g.dbg('kill:'+B,1);for(let i=0;i<9;i++){await g.step(45);await cut('победа '+i);}
for(let i=0;i<7;i++){const s=await g.state();console.log(s.window,s.scene,s.talk);if(!await press('onward'))if(!await press('tour'))await press('talk');for(let k=0;k<3;k++){await g.step(40);await cut('дальше '+i+' '+k);}}}
await clear();await g.step(20);await clear();await g.dbg('go',X,Y);await g.step(20);await clear();await g.step(20);await g.dbg('hp',1);for(let i=0;i<4;i++){await g.step(50);await cut('поражение '+i);}
await g.end();})().catch(e=>{console.log('FAIL',String(e).slice(0,300));process.exit(1);});
