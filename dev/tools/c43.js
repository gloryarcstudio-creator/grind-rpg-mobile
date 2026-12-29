// Заставка: node c43.js имя [w h]. Кадры: занавес, заставка новичка, подъём камеры, начало игры,
// потом отряд из пяти героев у каждого очага. HEARTHS=0,3 — какие очаги, NEW=0 — без новичка
const{start}=require('./shots');(async()=>{const[n='f',w=390,h=844]=process.argv.slice(2);const g=await start(+w,+h,'?test&title');
const tap=()=>g.p.evaluate('game.ex.Draw();game.ex.Press("front")');
if(process.env.NEW!=='0'){await g.shot(n+'_0');await g.step(20);await g.shot(n+'_1');await tap();await g.step(12);await g.shot(n+'_2');await g.step(18);await g.shot(n+'_3');await g.step(40);await g.shot(n+'_4');}
else{await g.step(20);await tap();await g.step(60);}
if(process.env.HEARTHS!==''){await g.dbg('hush',30);await g.dbg('gates',6);for(const[id,k]of[['lisa',6],['grom',22],['yara',3],['bulat',12],['mara',44]])await g.dbg('hero:'+id,k);await g.dbg('slots',4);await g.dbg('vip',5000);
await g.dbg('team:iskra,lisa,grom,yara,mara');await g.dbg('pet:drake',3);await g.step(4);
for(const i of(process.env.HEARTHS||'0,1,2,3,4,5,6').split(',')){await g.dbg('hearth',+i);await g.dbg('front');await g.step(30);await g.shot(n+'_h'+i);}}
await g.end();})();
