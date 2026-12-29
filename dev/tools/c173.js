// Походка отряда сбоку: бежит вправо, камера рядом. Подряд F кадров через шаг D секунд, по C в ряд.
// SAVE=сохранение WEB=сборка node c173.js ИМЯ X Y [КАДРОВ] [ШАГ] (PITCH, DIST, STOP=1 — отпускает джойстик на первом кадре, PET=cub)
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,N='gait',X='0',Y='2',F='12',D='0.066']=process.argv;const g=await S.start(640,360,'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<9;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else break;await g.step(4);}};
await g.step(30);await clear();if(E.PET)await g.dbg('pet:'+E.PET);await g.dbg('go',+X-6,+Y);await g.dbg('hush',40);await g.step(30);await clear();await g.step(20);await g.dbg('hush',40);
const land=y=>[36,80,123,168,212].filter(b=>y>b).length;await g.axis(1,0);await g.step(45,1/30);if(E.STOP)await g.axis(0,0);
await p.evaluate(()=>{self.reel=[];});let info=[];
for(let i=0;i<+F;i++){await g.step(2,+D/2);const s=await g.state();const x=s.x??s.pos?.[0],y=s.y??s.pos?.[1];info.push([x,y]);
 await p.evaluate(async s=>{game.ex.Stage(s);game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);const im=new Image();im.src=document.getElementById('gl').toDataURL('image/jpeg',.95);await im.decode();reel.push(await createImageBitmap(im));game.ex.Stage('');},['cam',0,+E.PITCH||22,+E.DIST||8,x-(+E.OFF||.9),.7,y,34,land(y),1].join(':'));}
const u=await p.evaluate(c=>{const w=480,a=reel[0],ch=a.height*.7,h=Math.round(w*ch/a.width),o=document.createElement('canvas');o.width=c*w;o.height=Math.ceil(reel.length/c)*h;const x=o.getContext('2d');reel.forEach((b,i)=>x.drawImage(b,0,a.height*.12,b.width,ch,i%c*w,(i/c|0)*h,w,h));return o.toDataURL('image/jpeg',.9);},+E.C||4);
fs.writeFileSync('/tmp/shots/'+N+'.jpg',Buffer.from(u.split(',')[1],'base64'));console.log(JSON.stringify(info.slice(0,3)));await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
