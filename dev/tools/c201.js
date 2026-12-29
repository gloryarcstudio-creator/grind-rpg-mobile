// c201.js NAME "шлем оружие щит;…" HERO X Y — ведущий в вещах: со спины и сбоку, вблизи и с обычной камеры
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,NAME,SETS,HERO='iskra',X='-7',Y='197']=process.argv;const g=await S.start(640,560,'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<9;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else break;await g.step(4);}};
await g.step(30);await clear();await g.dbg('gates',9,99);await g.dbg('slots',5);for(const h of HERO.split(','))await g.dbg('hero:'+h,3);await g.dbg('team:'+HERO,9);await g.dbg('go',+X,+Y);await g.step(60);await clear();await g.dbg('stat',0,9e8);await g.dbg('hush',14);await g.step(60);await clear();
const land=y=>[36,80,123,168,212].filter(b=>y>b).length,V=(E.VIEWS||'cam:180:30:5:0:1:0:34 cam:150:38:5:0:1.2:0:34 cam:20:12:5:0:1.2:0:34').split(' ');
await p.evaluate(()=>{self.reel=[];});const L=SETS.split(';');
for(const s of L){for(const i of[0,1,2])await g.dbg('bare',i);for(const id of s.trim().split(/\s+/))await g.dbg('gear:'+id,3);await g.step(4);await clear();
 await g.axis(...(E.AXIS||'0,-1').split(',').map(Number));await g.step(+(E.RUN||24),.05);const st=await g.state();
 for(const v of V){const a=v.split(':');const c=['cam',a[1],a[2],a[3],st.x+ +a[4],a[5],st.y+ +a[6],a[7],land(st.y),1].join(':');
 await p.evaluate(async s=>{game.ex.Stage(s);game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);const im=new Image();im.src=document.getElementById('gl').toDataURL('image/jpeg',.95);await im.decode();reel.push(await createImageBitmap(im));game.ex.Stage('');},c);}
 await g.axis(0,0);await g.step(2);await g.dbg('go',+X,+Y);await g.step(10);}
const u=await p.evaluate(c=>{const w=300,a=reel[0],h=Math.round(w*a.height/a.width),o=document.createElement('canvas');o.width=c*w;o.height=Math.ceil(reel.length/c)*h;const x=o.getContext('2d');reel.forEach((b,i)=>x.drawImage(b,0,0,b.width,b.height,i%c*w,(i/c|0)*h,w,h));return o.toDataURL('image/jpeg',.9);},+E.C||6);
fs.writeFileSync('/tmp/shots/'+NAME+'.jpg',Buffer.from(u.split(',')[1],'base64'));await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
