// порядок чисел в бою: node c31.js СЦЕНА (c толпа по кадрам, b босс (bear или necro), t Титан, w башня, l прибавки подряд)
const S=require('./shots.js');(async()=>{const q=process.argv[2]||'c';const g=await S.start(390,844);
const heroes={c:['lisa','grom','yara'],b:['zola','bulat','mara'],t:['lisa'],w:['zola','bulat','mara'],l:['lisa','veresk']}[q];
await g.step(140);await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('slots',4);for(const h of heroes)await g.dbg('hero:'+h,3);
const at=async(n,dy=4)=>{const w=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),n));await g.dbg('go',w.x,w.y-dy);return w;};
const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());const r=await g.p.evaluate(n=>game.ex.Press(n),n);if(r===false)console.log('нет кнопки',n);await g.step(1);};
const power=async(hp,d)=>{await g.dbg('stat',0,hp);for(const s of[2,3,4])await g.dbg('stat',s,d);};
if(q==='c'){await power(40000,260);await at('goblin',4);await g.axis(0,1);await g.step(40);await g.axis(0,0);for(let i=0;i<24;i++){await g.step(3);await g.shot('n_c'+i);}}
if(q==='b'){await power(900000,0);const[n,k]=process.argv[3]==='necro'?['necro',2500]:['bear',12];{for(const s of[2,3,4])await g.dbg('stat',s,k);await at(n,3.4);await g.step(170);for(let i=0;i<8;i++){await g.step(11);await g.shot('n_b_'+n+i);}}}
if(q==='t'){await power(60000,700);await g.dbg('titan',1,1);await at('goblin',4);await press('titan');await g.step(26);await g.axis(0,1);await g.step(18);await g.axis(0,0);for(let i=0;i<10;i++){await g.step(8);await g.shot('n_t'+i);}}
if(q==='w'){await power(900000,1500);for(const b of['bear','golem','frost','king','dragon','necro'])await g.dbg('beat:'+b);await g.dbg('floor',6);await g.dbg('day',1);await g.dbg('climb');await g.step(150);for(let i=0;i<10;i++){await g.step(14);await g.shot('n_w'+i);}}
if(q==='l'){await power(900,300);await at('sheep',2);for(let i=0;i<12;i++){await g.dbg('kill:near',5);await g.step(12);await g.shot('n_l'+i);if(i%3===2){const w=await at(['rabbit','boar','grouse','goat'][i/3|0],2);}}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
