// что делают на отдыхе: node rest.js ИМЯ X Y ВРАГ КАДРОВ ШАГ (YAW DIST PITCH LATE)
const S=require('/root/ember/tools/shots.js'),fs=require('fs');const E=process.env;const[,,N,X,Y,K,F=8,D=0.4]=process.argv;(async()=>{const g=await S.start(480,480,'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<9;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.feast)await press('feast');else if(s.window==='spoils')await press('onward');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else break;await g.step(4);}};
await g.step(30);await clear();await g.dbg('gates',9,99);await g.dbg('stat',0,9e14);await g.dbg('hp',9e14);await g.dbg('slots',1);await g.dbg('hero:iskra',1);await g.dbg('team:iskra',1);await g.dbg('go',+X,+Y);await g.step(30);await clear();
const w=JSON.parse(await p.evaluate(k=>game.ex.Where(k),K));console.log(K,JSON.stringify(w));await g.dbg('go',w.x+7.5,w.y-1);await g.step(40);await clear();await g.step(+(E.LATE||60),1/30);await clear();
const w2=JSON.parse(await p.evaluate(k=>game.ex.Where(k),K));const im=[];
for(let i=0;i<+F;i++){await g.step(Math.round(+D*30),1/30);const u=await p.evaluate(s=>{game.ex.Stage(s);game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);const u=document.getElementById('gl').toDataURL('image/jpeg',.88);game.ex.Stage('');return u;},`cam:${E.YAW||60}:${E.PITCH||16}:${E.DIST||7}:${w2.x}:${E.UP||1.2}:${w2.y}:32:${[36,80,123,168,212].filter(b=>w2.y>b).length}:1`);fs.writeFileSync(`/tmp/shots/${N}_${i}.jpg`,Buffer.from(u.split(',')[1],'base64'));}
await g.end();process.exit(0);})()
