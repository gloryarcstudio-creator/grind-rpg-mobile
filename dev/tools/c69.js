// окно «Сегодня»: SAVE=файл node c69.js ИМЯ "view 0,chore 8,…" — снимок окна и после каждой кнопки. DONE=1 — дела этой земли уже сделаны, W и H — размер экрана
const S=require('./shots.js');(async()=>{const N=process.argv[2]||'c69';const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(4);return r;};
const calm=async()=>{for(let i=0;i<30;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.window)await press('close');else if(i>8)break;await g.step(8);}};
const shot=async n=>{await g.step(14);await p.waitForTimeout(450);await g.step(3);await g.shot(n);};
await g.step(30);await calm();
if(process.env.DONE){const s=await g.state(),z=+process.env.DONE-1;await g.dbg('quiet',z,1);for(const b of[['bear','golem','frost','king','dragon','necro'][z]])await g.dbg('kill:'+b);await g.step(40);await calm();}
console.log('today',await press('today'));await shot(N+'_0');
for(const b of(process.argv[3]||'').split(',').filter(x=>x)){if(!(await g.state()).window)await press('today');const ok=await press(b),s=await g.state();console.log(b,ok,'окно:'+s.window,'метка:'+s.flag,'место:'+s.x+';'+s.y);await shot(N+'_'+b.replace(/\W/g,''));}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,400));process.exit(1)});
