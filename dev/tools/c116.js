// Любой зверь или залежь вблизи без панелей: node c116.js ИМЯ id:земля,… → /tmp/shots/ИМЯ_id.jpg. DIST=8 PITCH=40 YAW=0, WAIT кадров до снимка. Отряд стоит поодаль и не дерётся
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,name='u116',ids='copper:1']=process.argv;
const g=await S.start(+E.W||480,+E.H||400);await g.step(40);await g.dbg('heard',99);await g.dbg('quality',2);await g.dbg('gates',9);for(let i=0;i<7;i++)await g.dbg('hearth',i);await g.dbg('stat',0,9e8);await g.dbg('stat',6,-3);
const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());return g.p.evaluate(n=>game.ex.Press(n),n);};
for(const q of ids.split(',')){const[id,land]=q.split(':');const where=async()=>JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),id));let w=await where();if(!w){console.log('нет',id);continue;}
await g.dbg('go',w.x+(w.x>0?-1:1)*(+E.OFF||8),w.y-(+E.SOUTH||3));await g.step(+E.WAIT||70);
for(let k=0;k<4;k++){const s=await g.state();if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');await g.step(3);}
w=await where()||w;await g.p.evaluate(s=>game.ex.Stage(s),['cam',+E.YAW||0,+E.PITCH||40,+E.DIST||8,w.x,+E.UP||.7,w.y,40,+land||0,1].join(':'));
const d=await g.p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.92);});fs.writeFileSync(`/tmp/shots/${name}_${id}.jpg`,Buffer.from(d.split(',')[1],'base64'));await g.p.evaluate(s=>game.ex.Stage(s),'free');}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
