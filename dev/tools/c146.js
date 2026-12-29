// Движения героя вблизи: node c146.js ИМЯ [ГЕРОЙ] → /tmp/shots/ИМЯ_0…N.jpg. Стоит, трогается, бежит, резко поворачивает, останавливается. Камера сбоку-сверху без панелей. FPS=20 кадров в секунду, NEAR, PITCH
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t146',H='iskra']=process.argv,g=await S.start(+E.W||480,+E.H||480),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else if(i>2)break;await g.step(6);}};
await g.step(20);if(H!=='iskra'){await g.dbg('hero:'+H,1);await g.dbg('team:'+H,0);}await clear();await g.dbg('gates',9);await g.dbg('heard',99);await g.dbg('stat',0,9e8);await clear();
const[x,y]=(E.AT||'0,26').split(',').map(Number);await g.dbg('go',x,y);await g.dbg('hush',18);await g.step(60);await clear();let n=0;const dt=1/(+E.FPS||20),sub=Math.max(1,Math.round(dt*60));
const shot=async()=>{const q=await g.state();await p.evaluate(s=>game.ex.Stage(s),['cam',+E.YAW||0,+E.PITCH||32,+E.NEAR||5.2,q.x,.9,q.y,40,+E.LAND||0,1].join(':'));const u=await p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.9);});require('fs').writeFileSync(`/tmp/shots/${N}_${n++}.jpg`,Buffer.from(u.split(',')[1],'base64'));};
const go=async(k)=>{for(let i=0;i<k;i++){await g.step(sub,1/60);await shot();}};
await shot();await g.axis(1,0);await go(11);await g.axis(-1,0);await go(8);await g.axis(0,-1);await go(8);await g.axis(0,0);await go(12);
console.log('кадров',n);await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
