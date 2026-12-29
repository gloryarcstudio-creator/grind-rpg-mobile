// Сливается ли враг с землёй: node c156.js ИМЯ враг,враг… Два снимка одного места, с врагом и без него (dbg hush): где они разные, там тело и его тень.
// Печатает для каждого: сколько точек тела, разницу по светлоте (dL, с знаком), по цвету (dC) и долю точек тела, которые почти не отличить от земли (blend). Картинка /tmp/shots/ИМЯ_ВРАГ.jpg
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,N='t156',L='wolf']=process.argv;const g=await S.start(480,420),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<8;k++){const s=await g.state();if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else break;await g.step(4);}};
await g.step(40);await g.dbg('heard',99);await g.dbg('quality',2);await g.dbg('gates',9);await g.dbg('stat',0,9e8);await g.dbg('stat',6,-3);await clear();
const land=y=>[36,80,123,168,212].filter(b=>y>b).length;
for(const id of L.split(',')){let w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id));if(!w){console.log('нет',id);continue;}
await g.dbg('go',w.x,w.y-15);await g.dbg('stout',9e8,30);await g.step(24);await clear();await g.step(30);await clear();await g.step(6);w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id));
const frame=async()=>{await p.evaluate(s=>game.ex.Stage(s),['cam',0,+E.PITCH||50,+E.DIST||9,w.x,.5,w.y,40,land(w.y),1].join(':'));return p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.95);});};
const a=await frame();await g.dbg('hush',18);await g.step(1,.001);const b=await frame();
fs.writeFileSync(`/tmp/shots/${N}_${id}.jpg`,Buffer.from(a.split(',')[1],'base64'));fs.writeFileSync(`/tmp/shots/${N}_${id}_0.jpg`,Buffer.from(b.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
