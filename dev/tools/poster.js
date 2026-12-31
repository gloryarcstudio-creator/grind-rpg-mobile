// Картины экрана загрузки: WIDE=1 W=540 H=720 node poster.js ИМЯ ЗЕМЛЯ(0…5 или icon, снимок для иконки приложения) → /tmp/shots/ИМЯ_ЗЕМЛЯ_back.png (земля без бойцов и босса, тени от них остались), front_ и boss_ с концами black, white (слой на чёрном и на белом), dim (без солнца) и rim (солнце из-за спины)
// Дальше art/poster.py вырезает бойцов и складывает слои. Чистовик: W=720 H=960 DPR=2, выходит 1440 на 1920.
// Постановка лежит в poster.json: камера, босс, бойцы и свет на них. x, y и расстояния в метрах от босса, на юг минус; dx, dy сдвигают всю сцену
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,name='po',lands='0']=process.argv;const all=JSON.parse(fs.readFileSync((process.env.STAGE||__dirname+'/poster.json'),'utf8'));
{const land=lands;const c=all[land];const g=await S.start(+E.W||405,+E.H||720);const stage=async s=>{const r=await g.p.evaluate(s=>game.ex.Stage(s),s);if(r.startsWith('нет'))console.log(r);return r;};
await g.step(60);await g.dbg('heard',99);await g.dbg('quality',2);await g.dbg('gates',9);await g.dbg('slots',5);await g.dbg('stat',0,9e8);
for(const h of c.heroes)if(h.who!=='iskra')await g.dbg('hero:'+h.who,1);for(const x of c.gear||[])await g.dbg('gear:'+x);
await g.dbg('team:'+['iskra',...c.heroes.map(h=>h.who).filter(h=>h!=='iskra')].join(','),c.copies??20);      // копий столько, чтобы наряд был четвёртой звезды: на картине отряд во всей красе

const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());return g.p.evaluate(n=>game.ex.Press(n),n);};
for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');await g.step(6);}
const b=JSON.parse(await g.p.evaluate(b=>game.ex.Where(b),c.boss));await g.dbg('go',b.x+(c.from||0),b.y-(c.near||4));await g.step(c.wait||150);
for(let i=0;i<6;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.window)await press('close');await g.step(4);}
b.x+=c.dx||0;b.y+=c.dy||0;const f=v=>(+v).toFixed(3);const act=a=>stage(['actor',a.who,a.clip||'-',f(a.at||.4),f(b.x+a.x),f(b.y+a.y),f(a.face??180),f(a.size||1)].join(':'));
const boss=await act({who:c.boss,x:0,y:0,...c.bossPose});let ids='';for(const h of c.heroes)ids+=await act(h);await stage('hide:pet');await stage('hide:ribbon');await stage('hide:rest:'+c.boss);
const m=c.cam;await stage(['cam',m.yaw||0,m.pitch,m.dist,f(b.x+(m.x||0)),m.high,f(b.y+(m.y||0)),m.fov||40,c.land??land,m.clip||1].join(':'));
const shot=async(n,mode,ids)=>{const d=await g.p.evaluate(([ids,mode])=>{game.ex.Draw();const w=game.world,{THREE,objs}=w.guts,at=getComputedStyle(document.getElementById('gl')),k=devicePixelRatio;w.gl.setSize(Math.round(parseFloat(at.width)*k),Math.round(parseFloat(at.height)*k),false);const mine=new Set();for(const i of ids.split(' '))if(i&&objs.get(+i))mine.add(objs.get(+i));const undo=[],bg=w.scene.background;
 for(const o of objs.values())if(o.visible&&o.material&&o.material.depthFunc===THREE.GreaterDepth){undo.push(()=>o.visible=true);o.visible=false;} // силуэты заслонённых
 if(mode==='back')for(const o of mine){const m=o.material;undo.push(()=>o.material=m);o.material=Object.assign(m.clone(),{colorWrite:false,depthWrite:false});} // бойцов нет, а тени от них на земле остались
 else{for(const o of objs.values())if(!mine.has(o)){const v=o.visible;undo.push(()=>o.visible=v);o.visible=false;}w.scene.background=new THREE.Color(mode==='black'?0:0xffffff);}
 w.gl.render(w.scene,w.camera);const s=document.getElementById('gl').toDataURL('image/png');for(const f of undo)f();w.scene.background=bg;return s;},[ids,mode]);fs.writeFileSync('/tmp/shots/'+n,Buffer.from(d.split(',')[1],'base64'));};
await shot(`${name}_${land}_back.png`,'back',ids+' '+boss);const l=c.light||all.light;
for(const[who,own]of[['front',ids],['boss',boss]]){const key=who==='boss'&&(c.bossLight||all.bossLight)||l;for(const[m,s,bg]of[['black',key,'black'],['white',key,'white'],['dim',[key[0],key[1],0],'black'],['rim',c.rim||all.rim,'black']]){await stage(['sun',...s].join(':'));await shot(`${name}_${land}_${who}_${m}.png`,bg,own);}}
await g.end();}process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
