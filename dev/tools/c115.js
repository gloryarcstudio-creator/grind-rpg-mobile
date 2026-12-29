// Логова разбойников без панелей: node c115.js ИМЯ [лагеря 0…3] → /tmp/shots/ИМЯ_N.jpg. Камера стоит над лагерем, отряд поодаль, чтобы люди были живы
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,name='u115',which='0,1,2,3']=process.argv;
const all=[[-19,27,10,-3],[-20.6,64,10,-2],[21.4,104,-10,-3],[-21,129.5,10,1],[22.5,200.5,-10,-2],[21.2,233.5,-10,-2]],land=[0,1,2,3,4,5];
const g=await S.start(+E.W||480,+E.H||420);await g.step(40);await g.dbg('heard',99);await g.dbg('quality',2);await g.dbg('gates',9);await g.dbg('stat',0,9e8);await g.dbg('stat',6,-3);
const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());return g.p.evaluate(n=>game.ex.Press(n),n);};
for(const i of which.split(',').map(Number)){const[x,y,dx,dy]=all[i];await g.dbg('go',x+dx,y+dy);await g.dbg('stout',9e8,30);await g.step(70);
for(let k=0;k<4;k++){const s=await g.state();if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');await g.step(3);}
await g.p.evaluate(s=>game.ex.Stage(s),['cam',+E.YAW||0,+E.PITCH||44,+E.DIST||17,x,.6,y,40,land[i],1].join(':'));
const d=await g.p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.92);});fs.writeFileSync(`/tmp/shots/${name}_${i}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
