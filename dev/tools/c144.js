// Отряд на ходу во всех землях, игровая камера без панелей: node c144.js ИМЯ → /tmp/shots/ИМЯ_ЗЕМЛЯ.jpg. TEAM=iskra,lisa кто идёт (по умолчанию одна Искра), LEVEL уровень героев, AT="x,y …" свои места, DIR=x,y куда бегут, CROP=.6 какая часть кадра
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t144']=process.argv,g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else if(i>2)break;await g.step(6);}};
await g.step(20);if(E.TEAM){await g.dbg('slots',5);for(const h of E.TEAM.split(','))await g.dbg('hero:'+h,+E.LEVEL||1);}else if(E.LEVEL)await g.dbg('hero:iskra',+E.LEVEL);await clear();
await g.dbg('gates',9);await clear();await g.dbg('heard',99);await g.dbg('stat',0,9e8);await clear();const d=(E.DIR||'-.35,1').split(',').map(Number);let i=0;
for(const q of(E.AT||'5,16 -4,24 -3,56 3,64 2,100 -4,108 -1,142 5,150 1,188 -5,194 2,232 -4,240').split(' ')){const[x,y]=q.split(',').map(Number);await g.dbg('go',x,y);await g.dbg('hush',16);await g.step(24);await clear();await g.axis(d[0],d[1]);await g.step(20);
const u=await p.evaluate(c=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);const G=document.getElementById('gl'),C=document.createElement('canvas'),s=G.width*c;C.width=C.height=600;C.getContext('2d').drawImage(G,(G.width-s)/2,G.height*.44-s/2,s,s,0,0,600,600);return C.toDataURL('image/jpeg',.92);},+E.CROP||.8);
require('fs').writeFileSync(`/tmp/shots/${N}_${i++}.jpg`,Buffer.from(u.split(',')[1],'base64'));await g.axis(0,0);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
