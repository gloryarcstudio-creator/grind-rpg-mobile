// Земли без врагов и надписей, глазами игровой камеры: node c412.js ИМЯ "x,y;x,y;…" → /tmp/shots/ИМЯ_0.jpg… PITCH= наклон, FAR= как далеко камера, WEB= старая сборка, Q=0 слабая графика
const S=require('./shots.js'),fs=require('fs');const E=process.env;
(async()=>{const[,,N,L]=process.argv;const g=await S.start(+E.W||900,+E.H||700,'?test'),p=g.p;await g.step(20);
for(let i=0;i<12;i++){const s=await g.state();const n=s.window==='welcome'?'fight':s.feast?'feast':s.unbox?'unbox done':s.window?'close':s.talk?'talk':0;if(!n)break;if(n==='fight')await g.step(50);await p.evaluate(n=>{game.ex.Draw();game.ex.Press(n);},n);await g.step(n==='fight'?50:10);}
if(E.Q)await g.dbg('quality',+E.Q);await g.dbg('unfog',1);const st=s=>p.evaluate(s=>game.ex.Stage(s),s);let k=0;
for(const a of L.split(';')){const[x,y]=a.split(',').map(Number);await g.dbg('go',x,y);await g.dbg('hush',22);await g.step(30);await new Promise(r=>setTimeout(r,1200));await g.dbg('hush',22);await g.step(4);
for(const s of['hide:pet','hide:ribbon','rings:0'])await st(s);await st(['cam',0,+E.PITCH||50,+E.FAR||17,x,.5,y+1,34,0,1].join(':'));await p.evaluate(()=>game.ex.Draw());await new Promise(r=>setTimeout(r,500));
const d=await p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');game.ex.Draw();c.width=s.width;c.height=s.height;c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/jpeg',.92);});fs.writeFileSync(`/tmp/shots/${N}_${k++}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
