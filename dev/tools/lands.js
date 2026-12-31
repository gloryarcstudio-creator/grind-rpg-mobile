// картинки земель для окна победы: снимает посёлок каждой земли без интерфейса. DPR=2 node lands.js [земля] → /tmp/shots/land_*.png, дальше art/lands.py
// золотые зоны VIP: N=3 WIDE=1 DPR=2 VIP=1 AT='[[8,"",19.2,74.6],[9,"",19.2,114.9]]'. Чтобы звери за аркой не просвечивали красным, у копии world.js (WEB=папка) силуэты veil() делаются прозрачными
// WAIT — сколько миллисекунд ждать картинок моделей (по умолчанию 2500): без этого хозяин земли снимется без рисунка
// другое место: AT='[[6,"shrine:1",0,0]]', номер картинки, приметное место или пусто, сдвиг
const S=require('./shots.js'),fs=require('fs');(async()=>{const only=process.argv[2];const g=await S.start(900,700);
await g.step(20);await g.dbg('heard',99);await g.dbg('gates',9,99);for(const b of['bear','golem','frost','king','dragon','necro'])await g.dbg('beat:'+b);for(let i=0;i<7;i++)await g.dbg('hearth',i);await g.dbg('stat',0,9e6);if(process.env.Q)await g.dbg('quality',+process.env.Q);if(process.env.VIP)await g.dbg('vip',9000);
for(let i=0;i<8;i++)await g.p.evaluate(()=>{game.ex.Draw();if(game.ex.Has('feast'))game.ex.Press('feast');for(let k=0;k<10;k++)game.ex.Step(1/30);});
const list=process.env.AT?JSON.parse(process.env.AT):[1,2,3,4,5].map(n=>[n,'board']);
for(const[n,at,dx,dy]of list){if(only&&+only!==n)continue;
if(at==='board'){await g.dbg('board',n,+process.env.DY||1);await g.dbg('hush',1);}
else{let x=dx,y=dy;if(at){const w=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),at));x+=w.x;y+=w.y;}await g.dbg('go',x,y);}
await g.step(+process.env.N||90);await new Promise(r=>setTimeout(r,+process.env.WAIT||2500));const d=await g.p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');c.width=s.width;c.height=s.height;game.ex.Draw();c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/png');});fs.writeFileSync(`/tmp/shots/land_${n}.png`,Buffer.from(d.split(',')[1],'base64'));console.log(n);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
