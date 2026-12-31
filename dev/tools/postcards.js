// Открытки земель для окна «Сегодня»: посёлок с земли, как видит его путник. node postcards.js ИМЯ [земля] → /tmp/shots/ИМЯ_N.png, дальше art/postcards.py
// C='x,y,yaw,pitch,dist,high,fov' ставит камеру иначе, чем в таблице
const S=require('./shots.js'),fs=require('fs');const E=process.env;
const CAM=JSON.parse(fs.readFileSync(__dirname+'/postcards.json','utf8'));
const SKY=[6,0,1,2,3,4]; // чьё небо и даль: каждая земля видна такой, какой её показывает дорога к ней
(async()=>{const[,,N='pc',only='']=process.argv;const g=await S.start(+E.W||960,+E.H||1000);
await g.step(20);await g.dbg('heard',99);await g.dbg('quality',2);await g.dbg('gates',9,99);for(const b of['bear','golem','frost','king','dragon','necro'])await g.dbg('beat:'+b);for(let i=0;i<7;i++)await g.dbg('hearth',i);await g.dbg('stat',0,9e6);
for(let i=0;i<8;i++)await g.p.evaluate(()=>{game.ex.Draw();if(game.ex.Has('feast'))game.ex.Press('feast');for(let k=0;k<10;k++)game.ex.Step(1/30);});
for(const n of only?only.split(',').map(Number):[0,1,2,3,4,5])for(const[k,c]of(E.C?E.C.split(';').map(s=>s.split(',').map(Number)):[CAM[n]]).entries()){const[x,y,yaw,pitch,dist,high,fov,near,hx,hy]=c;
await g.dbg('go',hx??x,hy??(y-dist-2));await g.dbg('hush',14);await g.step(60);for(let i=0;i<4;i++){const s=await g.state();if(s.feast)await g.p.evaluate(()=>game.ex.Press('feast'));else if(s.window)await g.p.evaluate(()=>game.ex.Press('close'));else if(s.talk>=0)await g.p.evaluate(()=>game.ex.Press('skip'));await g.step(6);}
await new Promise(r=>setTimeout(r,+E.WAIT||1500));
for(const s of['hide:pet','hide:iskra','hide:ribbon','hide:rest:-','rings:0'])await g.p.evaluate(s=>game.ex.Stage(s),s);
const r=await g.p.evaluate(s=>game.ex.Stage(s),['cam',yaw,pitch,dist,x,high,y,fov,E.SKY??SKY[n],near||1].join(':'));if(r.startsWith('нет'))console.log(r);
await g.p.evaluate(()=>game.ex.Draw());await new Promise(r=>setTimeout(r,1500)); // даль грузится, когда её впервые покажут

const d=await g.p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');game.ex.Draw();c.width=s.width;c.height=s.height;c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/png');});fs.writeFileSync(`/tmp/shots/${N}_${n}${E.C?'_'+k:''}.png`,Buffer.from(d.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
