// окно карты с открытым туманом, шесть земель подряд: node c99.js ИМЯ
const S=require('./shots.js');(async()=>{const[,,N='m99']=process.argv;const g=await S.start(390,844);const p=g.p;const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
await g.step(20);await g.dbg('slots',4);for(const h of['iskra','yara','sever'])await g.dbg('hero:'+h,9);await g.dbg('heard',99);await g.dbg('gates',9,99);await g.dbg('unfog');await g.dbg('stat',0,9e8);
for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');await g.step(6);}
let i=0;for(const y of[8,55,100,145,190,235]){await g.dbg('go',i==1?6:0,y);await g.step(20);for(let k=0;k<6;k++){const s=await g.state();if(s.talk>=0)await press('skip');else if(s.window)await press('close');await g.step(4);}
await press('map');await g.step(30);await g.shot(N+'_'+i++);await press('close');await g.step(10);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,500));process.exit(1)});
