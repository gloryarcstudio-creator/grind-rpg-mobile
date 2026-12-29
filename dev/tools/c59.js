// кнопки приходят по одной. node c59.js ИМЯ [w — с начала: лавка, отряд, сегодня, сундук VIP, снаряжение, Титан | o — окно открыли, пока кнопка летит]
const S=require('./shots.js');const [name,what='w']=process.argv.slice(2);
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844,'?test&fresh');const p=g.p;
const has=n=>p.evaluate(n=>{game.ex.Draw();return game.ex.Has(n);},n),press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(3);return r;};
const all=['shop','squad','today','daily','gear','titan','tree'];const row=async t=>{const l=[];for(const n of all)if(await has(n))l.push(n);console.log(t,'на месте:',l.join(' ')||'ничего');};
await g.step(40);await p.waitForTimeout(500);await g.step(2);await g.shot(name+'_'+what+'0');await row('начало');
const calm=async()=>{for(let k=0;k<40;k++){const s=await g.state();if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.feast)await press('feast');else break;await g.step(14);}};
await g.dbg('go',0,0);await g.dbg('heard',99);await calm();
if(what==='w'){let n=0;for(let q=1;q<6;q++){await g.dbg('gates',0,q);await g.dbg('kill:near',7);let seen=0;for(let i=0;i<46;i++){await g.step(6);await calm();const d=await p.evaluate(()=>game.ex.Arriving?.()??'');if(d&&d!==seen){seen=d;await p.waitForTimeout(300);await g.step(14);await g.shot(name+'_w'+(++n));if(n===1)for(let k=0;k<3;k++){await g.step(k?5:22);await g.shot(name+'_f'+(k+1));}}}await row('задание '+q);}await g.shot(name+'_w9');}
if(what==='o'){await g.dbg('gates',0,1);for(let i=0;i<60;i++){await g.step(4);await calm();if(await p.evaluate(()=>game.ex.Arriving?.()??''))break;}await g.step(10);await press('settings');await g.step(6);await row('под окном');await press('close');await g.step(10);await row('после');await g.shot(name+'_o1');}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,700));process.exit(1)});
