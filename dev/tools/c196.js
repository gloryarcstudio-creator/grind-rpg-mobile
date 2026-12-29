// Титан в деле: node c196.js ИМЯ [X Y] [ВРАГИ] [КАДРОВ] [ШАГ] → /tmp/shots/ИМЯ.jpg лентой, по C в ряд. FIELD=1 — камера игры без панелей, иначе сбоку и низко (YAW, PITCH, DIST, UP);
// HP — здоровье врагов, CROWD=1 — оставить всех, кто там живёт, RUN="dx,dy" — бежит в эту сторону, OFF=1 — снять, как он рассыпается, KEEP=1 — отдельные кадры ИМЯ_N.jpg, TEAM, CIRCLE, SAVE, LATE — подождать кадров
const S=require('./shots.js'),fs=require('fs');const E=process.env;(async()=>{const[,,N='ti',X='-4',Y='14',K='wolf:5',F='24',D='0.066']=process.argv;const g=await S.start(+(E.W||640),+(E.H||560),'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let k=0;k<12;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.window==='spoils')await press('onward');else if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else break;await g.step(4);}};
await g.step(30);await clear();if(E.CIRCLE)await g.dbg('circle',+E.CIRCLE);await g.dbg('heard',99);await g.dbg('gates',9,99);if(E.TEAM){await g.dbg('slots',4);for(const h of E.TEAM.split(','))await g.dbg('hero:'+h,3);await g.dbg('team:'+E.TEAM,9);}
await g.dbg('stat',0,9e12);await g.dbg('titan',+(E.LEVEL||1),1);await g.dbg('go',+X,+Y);if(!E.CROWD)await g.dbg('hush',14);await g.step(40);await clear();await g.dbg('hp',9e12);
await press('titan');await g.step(4);for(let i=0;i<12&&(await g.state()).scene;i++){await press('tour');await g.step(10);}
if(K!=='-'){const[id,n]=K.split(':');for(let i=0;i<+(n||1);i++){const a=i*2.4;await g.dbg('bring:'+id,Math.cos(a)*(2+i*.25),1.2+Math.sin(a)*(1.8+i*.2));}await g.dbg('stout',+(E.HP||9e9),9);}
if(E.RUN){const[a,b]=E.RUN.split(',').map(Number);await g.axis(a,b);}
await g.step(+(E.LATE||6),1/30);if(E.OFF)await g.dbg('titan',+(E.LEVEL||1),0);
const land=y=>[36,80,123,168,212].filter(b=>y>b).length;await p.evaluate(()=>{self.reel=[];});
for(let i=0;i<+F;i++){await g.step(2,+D/2);const s=await g.state();
 if(E.KEEP){await g.shot(N+'_'+String(i).padStart(2,'0'));continue;}
 await p.evaluate(async s=>{if(s)game.ex.Stage(s);game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);self.most=Math.max(self.most||0,w.gl.info.render.triangles);const im=new Image();im.src=document.getElementById('gl').toDataURL('image/jpeg',.95);await im.decode();reel.push(await createImageBitmap(im));if(s)game.ex.Stage('');},E.FIELD?'':['cam',+(E.YAW||-50),+(E.PITCH||20),+(E.DIST||11),s.x,+(E.UP||1.2),s.y+(+E.AHEAD||.6),36,land(s.y),1].join(':'));}
if(!E.KEEP){const u=await p.evaluate(([c,wd])=>{const w=wd,a=reel[0],h=Math.round(w*a.height/a.width),o=document.createElement('canvas');o.width=c*w;o.height=Math.ceil(reel.length/c)*h;const x=o.getContext('2d');reel.forEach((b,i)=>x.drawImage(b,i%c*w,(i/c|0)*h,w,h));return o.toDataURL('image/jpeg',.9);},[+(E.C||6),+(E.CELL||310)]);fs.writeFileSync('/tmp/shots/'+N+'.jpg',Buffer.from(u.split(',')[1],'base64'));console.log('треугольников в самом тяжёлом кадре',await p.evaluate(()=>most));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
