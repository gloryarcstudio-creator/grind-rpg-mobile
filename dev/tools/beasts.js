// Звери в игре без надписей, рядом друг с другом, глазами игровой камеры: node beasts.js ИМЯ x,y "wolf,boar,deer" [приближение 1..3] → /tmp/shots/ИМЯ.jpg
// WEB= старая сборка для сравнения, GAP= шаг между зверями, PITCH= наклон камеры, DY= насколько выше отряда, Q=0 слабая графика, RAW=1 обычная камера боя, T= через сколько кадров
const S=require('./shots.js'),fs=require('fs');const E=process.env;
(async()=>{const[,,N,XY,L,K='1']=process.argv;const g=await S.start(+E.W||900,+E.H||700,'?test'),p=g.p;await g.step(20);const[x,y]=XY.split(',').map(Number),A=L.split(',');
for(let i=0;i<12;i++){const s=await g.state();const n=s.window==='welcome'?'fight':s.feast?'feast':s.unbox?'unbox done':s.window?'close':s.talk?'talk':0;if(!n)break;if(n==='fight')await g.step(50);await p.evaluate(n=>{game.ex.Draw();game.ex.Press(n);},n);await g.step(n==='fight'?50:10);}
if(E.Q)await g.dbg('quality',+E.Q);await g.dbg('hp',9e12);await g.dbg('go',x,y);await g.dbg('hush',16);await g.dbg('calm',1);await g.step(40);await new Promise(r=>setTimeout(r,1500));
const w=+E.GAP||2.4,st=s=>p.evaluate(s=>game.ex.Stage(s),s);for(let i=0;i<A.length;i++)await g.dbg('bring:'+A[i],(i-(A.length-1)/2)*w,+E.DY||4.5);await g.dbg('stout',9e15,14);await g.step(+E.T||4);
for(const s of['hide:pet','hide:ribbon','rings:0'])await st(s);
const r=E.RAW?'':await st(['cam',0,+E.PITCH||52,22/K,x,.9,y+(+E.DY||4.5),30,0,1].join(':'));if(r.startsWith('нет'))console.log(r);await p.evaluate(()=>game.ex.Draw());await new Promise(r=>setTimeout(r,1500));
const d=await p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');game.ex.Draw();c.width=s.width;c.height=s.height;c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/jpeg',.93);});fs.writeFileSync(`/tmp/shots/${N}.jpg`,Buffer.from(d.split(',')[1],'base64'));
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
