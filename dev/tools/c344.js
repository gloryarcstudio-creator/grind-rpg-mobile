// святыня вблизи: готовая, отдаёт силу, действует и уснула. node c344.js ИМЯ номер [кадры после касания] → /tmp/shots/c344_ИМЯ.jpg; Q=0 слабая графика, UI=1 с табличкой
const S=require('./shots.js');const P=[[17.2,30.2,180],[-5,60.6,180],[-11.2,115.3,180],[6,151.2,180],[-6.9,176.1,180],[16.2,222.2,270]];
(async()=>{const name=process.argv[2],i=+process.argv[3],F=(process.argv[4]||'3,10,20,36').split(',').map(Number),W=+process.env.W||720,H=+process.env.H||1280;const g=await S.start(W/2,H/2);const[x,y,t]=P[i],a=t*Math.PI/180,fx=x+Math.sin(a)*1.15,fy=y+Math.cos(a)*1.15;
await g.step(20);await g.dbg('heard',99);await g.dbg('gates',9,99);await g.dbg('stat',0,9e6);if(process.env.Q)await g.dbg('quality',+process.env.Q);
const back=2.4,go=async()=>{await g.dbg('go',x+Math.sin(a)*(1.15+back),y+Math.cos(a)*(1.15+back));await g.dbg('hush',9);};
let m=0;const snap=async()=>{await g.dbg('hush',9);const f=`c344_${name}_${m++}`;if(process.env.UI)return g.shot(f);const d=await g.p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');c.width=s.width;c.height=s.height;game.ex.Draw();c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/jpeg',.92);});require('fs').writeFileSync(`/tmp/shots/${f}.jpg`,Buffer.from(d.split(',')[1],'base64'));};
await go();await g.step(50);await new Promise(r=>setTimeout(r,1500));await g.step(20);await snap();await g.dbg('go',fx,fy);let n=0;for(const f of F){await g.step(f-n);n=f;await snap();}
await g.p.evaluate(()=>{for(let k=0;k<700;k++)game.ex.Step(1);});await go();await g.step(60);await snap();
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,500));process.exit(1)});
