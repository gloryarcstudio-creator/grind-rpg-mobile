// Плащи на бегу и в стойке, кадр за кадром. TEAM=grom WEB=… node capes.js ИМЯ [КАДРОВ] [ШАГ] (AXIS=0,1 VIEW=30:18:4.4)
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,N='cape',F='12',D='0.0333']=process.argv;const g=await S.start(480,560,'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<9;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else return;await g.step(12);}};
await g.step(30);await clear();await g.dbg('gates',9,99);await g.dbg('slots',5);const all=(E.TEAM||'grom').split(',');for(const h of all)await g.dbg('hero:'+h,3);
await p.evaluate(()=>{self.reel=[];});const land=y=>[36,80,123,168,212].filter(b=>y>b).length;
for(const h of all){await g.dbg('team:'+h,9);await g.dbg('go',+(E.X||6),+(E.Y||-1));await g.step(20,.05);await clear();await g.axis(...(E.AXIS||'0,1').split(',').map(Number));await g.step(+(E.RUN||16),.05);if(E.DO){await g.axis(0,0);await g.step(+(E.WAIT||2),.05);for(const d of E.DO.split(';'))await g.dbg(...d.split(' ').map((v,i)=>i?+v:v));}
 for(let i=0;i<+F;i++){await g.step(1,+D);const s=await g.state();const[yaw,pitch,dist]=(E.VIEW||'30:18:4.4').split(':');const c=['cam',yaw,pitch,dist,s.x,E.UP||1,s.y,34,land(s.y),1].join(':');
 await p.evaluate(async s=>{game.ex.Stage(s);game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);const im=new Image();im.src=document.getElementById('gl').toDataURL('image/jpeg',.95);await im.decode();reel.push(im);game.ex.Stage('');},c);}
 await g.axis(0,0);await g.step(4);}
const u=await p.evaluate(([c,cw])=>{const w=+cw,a=reel[0],h=Math.round(w*a.height/a.width),o=document.createElement('canvas');o.width=c*w;o.height=Math.ceil(reel.length/c)*h;const x=o.getContext('2d');reel.forEach((b,i)=>x.drawImage(b,(i%c)*w,Math.floor(i/c)*h,w,h));return o.toDataURL('image/jpeg',.9);},[+(E.C||F),+(E.CW||240)]);
fs.writeFileSync('/tmp/shots/'+N+'.jpg',Buffer.from(u.split(',')[1],'base64'));await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
