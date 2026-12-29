// Обход земли глазами игровой камеры без панелей и врагов: node c162.js ИМЯ "x,y x,y …" → /tmp/shots/ИМЯ_N.jpg. PITCH, DIST
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,N='t162',L='0,0']=process.argv;const g=await S.start(+E.W||480,+E.H||480),p=g.p;const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<8;k++){const s=await g.state();if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else break;await g.step(4);}};
await g.step(40);await g.dbg('heard',99);await g.dbg('quality',2);await g.dbg('gates',9);await g.dbg('stat',0,9e8);await clear();let i=0;
for(const q of L.split(' ')){const[x,y]=q.split(',').map(Number);await g.dbg('go',x,y);await g.dbg('hush',22);await g.step(18);await clear();await g.step(8);await clear();const land=[36,80,123,168,212].filter(b=>y>b).length;
await p.evaluate(s=>game.ex.Stage(s),['cam',0,+E.PITCH||53,+E.DIST||17,x,.6,y,38,land,1].join(':'));
const d=await p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.92);});fs.writeFileSync(`/tmp/shots/${N}_${i++}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
