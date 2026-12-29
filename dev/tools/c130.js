// Гибель вблизи: node c130.js ИМЯ зверь,зверь… [КАДРОВ] [ШАГ] → /tmp/shots/ИМЯ_ЗВЕРЬ_КАДР.jpg, каждые ШАГ/60 с после смертельного удара. SPOT=x,y — где,
// DT — шаг времени (.0166 — как на телефоне). NEAR — вблизи (расстояние камеры), иначе обычная камера; AT=dx,dy — где стоит враг относительно отряда; TEAM; WAIT — сколько шагов ждать на месте, пока не уйдёт название земли; BLOW=1 — бьёт сам отряд, а не команда kill
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t130',L='rabbit,wolf',F='8',ST='6']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('gates',9);if(E.TEAM){await g.dbg('slots',5);for(const h of E.TEAM.split(','))await g.dbg('hero:'+h,20);}await clear();await g.dbg('heard',99);await g.dbg('stat',0,9e8);await clear();
const[x,y]=(E.SPOT||'0,12').split(',').map(Number),[dx,dy]=(E.AT||'0,1.9').split(',').map(Number);
for(const id of L.split(',')){await g.dbg('go',x,y);await g.dbg('hush',14);await clear();await g.step(+E.WAIT||20);await g.dbg('bring:'+id,dx,dy);await g.step(E.BLOW?1:14);
if(!E.BLOW)await g.dbg('kill:'+id);
for(let i=0;i<+F;i++){await g.step(+ST,+E.DT||0);if(!E.NEAR){await g.shot(`${N}_${id}_${i}`);continue;}
const q=await g.state();await p.evaluate(s=>game.ex.Stage(s),['cam',+E.YAW||0,+E.PITCH||44,+E.NEAR,q.x+dx*.7,.7,q.y+dy*.7,40,0,1].join(':'));
const u=await p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.92);});require('fs').writeFileSync(`/tmp/shots/${N}_${id}_${i}.jpg`,Buffer.from(u.split(',')[1],'base64'));}
await g.step(90);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
