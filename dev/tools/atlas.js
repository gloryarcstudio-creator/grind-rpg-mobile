// Снимок всего мира с высоты для карты: node atlas.js [с какой полосы] [по какую] → /tmp/shots/map_ПОЛОСА_ЗЕМЛЯ.png, дальше art/atlas.py. Примета мира ложится рядом, map_stamp.txt
// Земля на снимке не искажена, а высота вытянута вверх: деревья и дома видны спереди, а метки ложатся точно на свои места
const S=require('./shots.js'),fs=require('fs');
const X0=-30,Y0=-18,WIDE=60,BAND=15,PX=2048/60,LEAN=.62,EDGE=[-99,36,80,123,168,212,999];
(async()=>{const from=+(process.argv[2]||0),to=+(process.argv[3]||19),g=await S.start(390,844);
await g.step(20);await g.dbg('stamp');const[stamp,boxes]=(await g.p.evaluate('self.copied')).split('|');fs.writeFileSync('/tmp/shots/map_stamp.txt',stamp);const chests=boxes.split(';').map(b=>b.split(',').map(Number)); // сундуки открывают один раз, на снимке им не место
await g.dbg('heard',99);await g.dbg('gates',9,99);for(const b of['bear','golem','frost','king','dragon','necro'])await g.dbg('beat:'+b);for(let i=0;i<7;i++)await g.dbg('hearth',i);await g.dbg('vip',9000);await g.dbg('hush',900);
for(let i=0;i<8;i++)await g.p.evaluate(()=>{game.ex.Draw();if(game.ex.Has('feast'))game.ex.Press('feast');for(let k=0;k<10;k++)game.ex.Step(1/30);});
for(let n=from;n<=to;n++){const mid=Y0+BAND*(n+.5);for(let land=0;land<6;land++){const a=EDGE[land],b=EDGE[land+1];if(mid+BAND/2<a-7||mid-BAND/2>b+7)continue; /* граница изогнута, см. Bounds.cs */
await g.dbg('go',0,Math.max(-10,Math.min(256,Math.max(a+2.5,Math.min(b-2.5,mid)))));await g.step(75);
const d=await g.p.evaluate(({X0,WIDE,BAND,PX,LEAN,mid,chests})=>{game.ex.Draw();const{gl,scene:sc,camera,guts:{THREE:T,G,sun,sunDir}}=game.world,hid=[],me=G.uHole.value.clone();
 G.uHole.value.set(9999,0,me.z,me.w); // круг просвета вокруг отряда в сторону, а вода и лава смотрят на его север
 for(const k in G)if(/^uGap/.test(k)&&Array.isArray(G[k].value))for(const v of G[k].value)v.set(0,0,0,0); // и просветов в крышах над бойцами тоже нет
 G.uCloud.value.z=0; // тень облака проплывёт, а карта останется; лучей солнца на ней тоже нет
 sc.traverse(m=>{if(m.kind===6&&m.visible&&m.geometry.boundingSphere?.radius>3&&m.geometry.boundingSphere.center.y>2){m.visible=false;hid.push(m);return;}const mine=(m.kind===2||m.kind===6)&&Math.hypot(m.position.x-me.x,m.position.z-me.z)<3.5;if(m.isMesh&&m.visible&&(m.isSkinnedMesh||mine||m.matrixWorld&&chests.some(c=>Math.hypot(m.position.x-c[0],m.position.z+c[1])<1.2)||[4,5,8,9].includes(m.kind))){m.visible=false;hid.push(m);}});
 const w=Math.round(WIDE*PX),h=Math.round(BAND*PX),old=gl.getSize(new T.Vector2()),s=sun.shadow.camera;
 const cam=new T.OrthographicCamera(-1,1,1,-1,.1,200);cam.position.set(0,90,-mid);cam.rotation.set(-Math.PI/2,0,0);cam.updateMatrixWorld(true);cam.matrixAutoUpdate=false;
 // x на снимке = x мира, y = север + высота*LEAN, ближе тот, кто выше
 const P=new T.Matrix4().set(2/WIDE,0,0,-(X0+WIDE/2)*2/WIDE, 0,2/BAND,LEAN*2/BAND,90*LEAN*2/BAND, 0,0,-2/200,-1, 0,0,0,1);
 cam.projectionMatrix.copy(P);cam.projectionMatrixInverse.copy(P).invert();gl.setSize(w,h,false);
 s.left=-34;s.right=34;s.top=22;s.bottom=-22;s.near=1;s.far=120;s.updateProjectionMatrix();sun.target.position.set(X0+WIDE/2,0,-mid);sun.target.updateMatrixWorld();sun.position.copy(sun.target.position).addScaledVector(sunDir,-60);sun.updateMatrixWorld();
 sun.shadow.mapSize.set(4096,4096);sun.shadow.map?.dispose();sun.shadow.map=null;gl.render(sc,cam);const d=gl.domElement.toDataURL('image/png');
 gl.setSize(old.x,old.y,false);for(const m of hid)m.visible=true;return d;},{X0,WIDE,BAND,PX,LEAN,mid,chests});
fs.writeFileSync(`/tmp/shots/map_${n}_${land}.png`,Buffer.from(d.split(',')[1],'base64'));}}
console.log('готово',from,to);await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
