// бои с боссами: node b16.js СЦЕНА (b медведь: выход, ярость, рывок, оглушение; g голем; f Хозяин Стужи; k Царь-скорпион; d дракон; w победа и окно с добычей; s маленький экран, p картинки с полным отрядом)
const S=require('./shots.js');(async()=>{const q=process.argv[2]||'b';const size={s:[360,640],l:[844,844]}[q]||[390,844];const g=await S.start(...size);
const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());const r=await g.p.evaluate(n=>game.ex.Press(n),n);if(r===false)console.log('нет кнопки',n);await g.step(1);};
const where=id=>g.p.evaluate(id=>game.ex.Where(id),id).then(JSON.parse);
const calm=async()=>{for(let i=0;i<8;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else break;await g.step(20);}};
const till=async(f,k=200,what='')=>{for(let i=0;i<k;i++){const s=await g.state();if(f(s))return true;await g.step(1);}console.log('не дождались',what,JSON.stringify(await g.state()).slice(0,900));return false;};
const open=async(gates,quest)=>{await g.dbg('gates',gates,quest);await g.dbg('heard',99);for(let i=0;i<5;i++)await g.dbg('lit',i);await g.dbg('stat',0,1e8);await g.step(30);await calm();};
const go=async(x,y,n)=>{await g.dbg('go',x,y);await g.step(n);};
const shot=n=>g.shot('b_'+q+n);
const id={b:'bear',g:'golem',f:'frost',k:'king',d:'dragon',w:'bear',s:'bear',l:'golem'}[q];const n={bear:0,golem:1,frost:2,king:3,dragon:4}[id];
if(q==='p'){await open(4,24);await g.dbg('slots',4);for(const[h,c]of[['lisa',12],['veresk',6],['sever',5],['yara',4]])await g.dbg('hero:'+h,c);await g.dbg('gear:icicle',4);await g.dbg('gear:slab',3);await g.dbg('pet:cub',6);await calm();await g.axis(.5,.5);await g.step(60);await g.axis(0,0);await g.step(90);
 for(const id of['golem','frost','king','bear']){const p=await where(id);await go(p.x+.4,p.y-3.4,1);await till(s=>s.scene,40,'выход');await till(s=>!s.scene,120,'конец');await g.step(12);await g.dbg('hp',1e8);await g.dbg('fury',.44,id==='bear'?1:0);await till(s=>s.act&&s.act!=='None'||id==='bear',90,'приём');for(let k=0;k<7;k++){await g.step(id==='king'?14:9);await shot(id+k);}await g.dbg('kill:'+id);for(let i=0;i<60;i++){await g.step(6);if((await g.state()).window==='spoils')break;}await g.step(20);await shot(id+'w');await press('onward');await g.step(10);await calm();}await g.end();return;}
await open(n,[0,8,14,18,24][n]);const p=await where(id);
await go(p.x,p.y-4.6,1);await till(s=>s.scene,40,'выход');await g.step(9);await shot(0);await g.step(17);await shot(1);await g.step(18);await shot(2);
await till(s=>!s.scene,120,'конец выхода');await g.step(20);await shot(3);
if('bgfks'.includes(q)||q==='l'){await g.dbg('calm',9);await g.step(30);await g.dbg('fury',.49,-1);await till(s=>s.fury,200,'ярость');await g.step(14);await shot(4);await till(s=>s.act!=='None'&&s.act,120,'приём');}
if(q==='b'||q==='s'){await g.step(6);await shot(5);await g.step(18);await shot(6);await g.step(9);await shot(7);await g.step(5);await shot(8);await g.step(40);
 // у дерева: врезается и сидит оглушённый
 for(let k=0;k<6;k++){await g.dbg('go',2.2,33.6);await g.step(30);await g.dbg('fury',.4,0);await till(s=>s.act==='Rush',120,'рывок');await till(s=>s.act!=='Rush',120,'конец');if((await g.state()).stun){await g.step(3);await shot(9);await g.step(24);await shot(10);break;}await g.step(30);}}
if(q==='g'||q==='l'){await g.step(8);await shot(5);await g.step(22);await shot(6);await g.step(10);await shot(7);await g.step(5);await shot(8);await g.step(16);await shot(9);await g.step(10);await shot(10);}
if(q==='f'){await g.step(8);await shot(5);await g.step(28);await shot(6);await g.step(11);await shot(7);await g.step(6);await shot(8);await g.step(12);await shot(9);await g.step(14);await shot(10);}
if(q==='k'){await g.step(8);await shot(5);await g.step(12);await shot(6);await till(s=>s.under,60,'под песком');await g.axis(.3,-1);await g.step(18);await shot(7);await g.step(20);await g.axis(0,0);await g.step(14);await shot(8);await till(s=>!s.under,90,'наверх');await g.step(3);await shot(9);await g.step(9);await shot(10);}
if(q==='d'){await g.dbg('calm',9);await g.dbg('fury',.6,-1);await till(s=>s.fury,200,'ярость');await g.step(14);await shot(4);await till(s=>s.rain,200,'дождь');await g.step(40);await shot(5);await g.step(150);await g.dbg('flame',1);await till(s=>s.breath,90,'дыхание');await g.step(44);await shot(6);}
if(q==='w'){await g.dbg('fury',.04,-1);await g.step(20);await g.dbg('kill:bear');await g.step(6);await shot(4);await g.step(30);await shot(5);await till(s=>s.window==='spoils',400,'окно');await g.step(20);await shot(6);await press('onward');await g.step(20);await shot(7);console.log(JSON.stringify(await g.state()).slice(0,300));}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
