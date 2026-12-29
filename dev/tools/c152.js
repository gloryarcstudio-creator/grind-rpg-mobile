// Табличка задания с полоской готовности на всех заданиях: SAVE=файл node c152.js ИМЯ [СКОЛЬКО] — листает задания круга и снимает табличку; слова длиннее строки занимают место имени
const S=require('./shots.js');(async()=>{const[,,N='q',M='6']=process.argv,g=await S.start(390,844),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(2);return r;};
await g.step(40);await press('fight');for(let k=0;k<+M;k++){for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}
await g.step(40);await g.shot(N+'_'+k);await g.dbg('down');await g.step(90);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
