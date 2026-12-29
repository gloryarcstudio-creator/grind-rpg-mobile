// Дороги земель сверху: SAVE=сохранение WEB=сборка node roads.js ИМЯ "x,y x,y …" (PITCH=52 DIST=17 YAW=0 CIRCLE; герои убраны в сторону кадром, UI нет)
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,N='road',L='-3,95']=process.argv;const g=await S.start(+E.W||640,+E.H||640,'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<12;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window==='spoils')await press('onward');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(30);await clear();if(E.CIRCLE){await g.dbg('circle',+E.CIRCLE);await g.step(60);await clear();}await g.dbg('gates',9,99);await g.dbg('stat',0,9e12);
for(const b of['bear','golem','frost','king','dragon','necro'])await g.dbg('gone:'+b,1);
const land=y=>[36,80,123,168,212].filter(b=>y>b).length;let i=0;
for(const q of L.split(' ')){const[x,y]=q.split(',').map(Number);await g.dbg('go',x,y);await g.step(20);await clear();await g.dbg('hush',14);await g.step(90,1/30);await clear();
 const u=await p.evaluate(s=>{game.ex.Stage(s);game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);const u=document.getElementById('gl').toDataURL('image/jpeg',.92);game.ex.Stage('');return u;},['cam',+(E.YAW||0),+E.PITCH||52,+E.DIST||17,x+(+E.OX||0),0,y+(+E.OY||0),34,land(y),1].join(':'));
 fs.writeFileSync('/tmp/shots/'+N+'_'+(i++)+'.jpg',Buffer.from(u.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
