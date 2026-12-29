// ворота между землями: node c80.js ИМЯ [shut|open|scene] [номера 0..4] → /tmp/shots/ИМЯ_N.jpg; scene снимает открытие по кадрам
const S=require('./shots.js'),fs=require('fs');(async()=>{const[,,name='gate',mode='shut',which='0,1,2,3,4']=process.argv;const g=await S.start(+process.env.W||390,+process.env.H||844);
const ys=[36,80,123,168,212],bosses=['bear','golem','frost','king','dragon'],away=+process.env.AWAY||4;
const save=async f=>{const d=await g.p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');c.width=s.width;c.height=s.height;game.ex.Draw();c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/jpeg',.9);});fs.writeFileSync(`/tmp/shots/${name}_${f}.jpg`,Buffer.from(d.split(',')[1],'base64'));};
await g.step(140);await g.dbg('heard',99);await g.dbg('hush',0);await g.dbg('stat',0,9e6);for(const b of [...bosses,'necro'])await g.dbg('gone:'+b);
for(const i of which.split(',').map(Number)){
 if(mode=='open')await g.dbg('gates',9);
 await g.dbg('go',+process.env.X||0,ys[i]-away+(+process.env.N||0));await g.step(40);
 if(mode!='scene'){await save(i);continue;}
 await g.dbg('gates',i+1,9);for(let f=0;f<(+process.env.F||24);f++){await g.step(+process.env.STEP||12);await save(i+'_'+String(f).padStart(2,'0'));}
}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
