// соседи болтают: SAVE=saves/necro.txt node tools/c207.js ИМЯ "ЗЕМЛЯ:ПАРА,…" КАДРОВ ШАГ (пара: 0 хозяйка и дровосек, 1 хозяйка и ребёнок, 2 дровосек и ребёнок; GAME=1 — весь экран игры; YAW DIST PITCH UP)
const S=require('/root/ember/tools/shots.js'),fs=require('fs');const E=process.env;const[,,N,W='0:0',F=8,D=0.4]=process.argv;(async()=>{const g=await S.start(E.GAME?390:460,E.GAME?844:400,'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<9;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.feast)await press('feast');else if(s.window==='spoils')await press('onward');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else break;await g.step(4);}};
await g.step(30);await clear();await g.dbg('gates',9,99);await g.dbg('calm',99);await g.dbg('heard',99);
for(const q of W.split(',')){const[land,k]=q.split(':').map(Number);const at=async i=>JSON.parse(await p.evaluate(a=>game.ex.Resident(...a),[land,i]));
 await g.dbg('board',land,3.2);await g.dbg('hush',14);await g.step(60);await clear();await g.dbg('meet',land,k);const a=await at(k==2?1:0),b=await at(k==0?1:2);console.log(q,a.x,a.y,b.x,b.y);const x=(a.x+b.x)/2,y=(a.y+b.y)/2;
 await g.dbg('go',x+1.4,y-3.4);await g.step(+(E.WAIT||(E.GAME?170:12)));
 for(let i=0;i<+F;i++){await g.step(Math.max(1,Math.round(+D*30)),1/30);if(E.GAME){await g.shot(`${N}_${land}${k}_${String(i).padStart(2,'0')}`);continue;}
  const u=await p.evaluate(s=>{game.ex.Stage(s);game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);const u=document.getElementById('gl').toDataURL('image/jpeg',.88);game.ex.Stage('');return u;},`cam:${E.YAW||0}:${E.PITCH||14}:${E.DIST||4.6}:${x}:${E.UP||1}:${y}:32:${land}:1`);fs.writeFileSync(`/tmp/shots/${N}_${land}${k}_${String(i).padStart(2,'0')}.jpg`,Buffer.from(u.split(',')[1],'base64'));}}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
