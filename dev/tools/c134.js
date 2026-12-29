// Наездники в песках: node c134.js ИМЯ x,y [КАДРОВ] [ШАГ] → /tmp/shots/ИМЯ_КАДР.jpg. Отряд стоит в точке x,y и ждёт, пока наездник налетит. TEAM; WAIT — сколько шагов до первого кадра;
// DT — шаг времени; STOUT — здоровье врагов вокруг; BRING=dx,dy — убрать остальных зверей и поставить наездника рядом; FAR=м — смотреть издали: отряд стоит далеко, камера в точке x,y
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t134',P='-1,143',F='8',ST='6']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('gates',9);if(E.TEAM){await g.dbg('slots',5);for(const h of E.TEAM.split(','))await g.dbg('hero:'+h,40);}await clear();await g.dbg('heard',99);await clear();
const[x,y]=P.split(',').map(Number);const away=+E.FAR||0;
await g.dbg('go',x+(away?-0:0),y-(away||0));await g.dbg('stat',0,9e8);await g.dbg('hp',9e8);if(E.STOUT)await g.dbg('stout',+E.STOUT,14);await clear();if(E.BRING){await g.step(150);await g.dbg('hush',+E.HUSH||11);await g.step(4);const[bx,by]=E.BRING.split(',').map(Number);await g.dbg('bring:'+(E.WHO||'courser'),bx,by);}await g.step(+E.WAIT||90);await clear();
for(let i=0;i<+F;i++){await g.step(+ST,+E.DT||0);
if(!E.NEAR){await g.shot(`${N}_${i}`);continue;}
await p.evaluate(s=>game.ex.Stage(s),['cam',+E.YAW||0,+E.PITCH||44,+E.NEAR,(E.ON?+E.ON.split(',')[0]:0)+x,.7,(E.ON?+E.ON.split(',')[1]:0)+y,40,0,1].join(':'));
const u=await p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.92);});require('fs').writeFileSync(`/tmp/shots/${N}_${i}.jpg`,Buffer.from(u.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
