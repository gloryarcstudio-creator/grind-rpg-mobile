// Звери на отдыхе и на бегу, игровая камера: node c128.js ИМЯ зверь,зверь… [КАДРОВ] [ШАГ] → /tmp/shots/ИМЯ_КАДР.jpg. Звери встают полукругом перед отрядом и занимаются своим делом. ON=босс (golem) — чья пустая арена, FAR=5.5 как далеко, NEAR=9 вблизи без панелей, YAW, PITCH, LOOK=dx,dy куда смотрит камера, SIDE=1.2 насколько боком к камере, CHASE=20 — бегут за отрядом (DIR=x,y), WAIT=n шагов до съёмки
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t128',L='rabbit,wolf',F='8',ST='12']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('gates',9);await clear();await g.dbg('heard',99);await g.dbg('stat',0,9e6);await clear();
const at=(E.AT||'0,0').split(',').map(Number),w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),E.ON||'golem'));await g.dbg('gone:'+(E.ON||'golem'),1);at[0]+=w.x;at[1]+=w.y;await g.dbg('go',at[0],at[1]);await g.dbg('hush',12);await clear();await g.step(20);
const A=L.split(','),R=+E.FAR||5.5,d=(E.DIR||'0,-1').split(',').map(Number);
for(let i=0;i<A.length;i++){const a=(i-(A.length-1)/2)*(+E.SPAN||.62);await g.dbg('bring:'+A[i],Math.sin(a)*R*(E.CHASE?.6:1),Math.cos(a)*R);}await g.dbg('stout',9e8,14);await g.step(+E.WAIT||30);
if(E.CHASE)await g.axis(d[0],d[1]);else await g.dbg('whim',0,+(E.SIDE??1.2));await g.step(E.CHASE?+E.CHASE:4);const o=(E.LOOK||'0,4').split(',').map(Number);
for(let i=0;i<+F;i++){await g.step(+ST);if(!E.NEAR){await g.shot(N+'_'+i);continue;}
const q=await g.state();await p.evaluate(s=>game.ex.Stage(s),['cam',+E.YAW||0,+E.PITCH||38,+E.NEAR,q.x+o[0],.8,q.y+o[1],40,0,1].join(':'));
const u=await p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.92);});require('fs').writeFileSync(`/tmp/shots/${N}_${i}.jpg`,Buffer.from(u.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
