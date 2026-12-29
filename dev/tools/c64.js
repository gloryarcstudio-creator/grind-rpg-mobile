const S=require('./shots.js');(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;const press=async b=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(b=>game.ex.Press(b),b);await g.step(4);};
await g.step(40);for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');await g.step(6);}
let n=0;const pts=process.argv[3].split(';').map(q=>q.split(',').map(Number));for(const [x,y] of pts){await g.dbg('go',x,y);await g.step(45);await g.shot(process.argv[2]+'_'+n++);}
await g.end();})();
