// снимки золотых зон для окна VIP → /tmp/shots/vip_zone1.png и vip_zone2.png, дальше art/lands.py ОТКУДА КУДА
// WIDE=1 DPR=2 node vippics.js [имя]
const S=require('./shots.js'),fs=require('fs');(async()=>{const only=process.argv[2];const g=await S.start(900,700);
await g.step(20);await g.dbg('heard',99);await g.dbg('gates',9,99);for(const b of['bear','golem','frost','king','dragon','necro'])await g.dbg('beat:'+b);for(let i=0;i<7;i++)await g.dbg('hearth',i);await g.dbg('stat',0,9e6);await g.dbg('vip',9000);
for(let i=0;i<8;i++)await g.p.evaluate(()=>{game.ex.Draw();for(const b of['feast','vip done','close'])if(game.ex.Has(b))game.ex.Press(b);for(let k=0;k<20;k++)game.ex.Step(1/30);});
const save=async n=>{const d=await g.p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');c.width=s.width;c.height=s.height;game.ex.Draw();c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/png');});fs.writeFileSync(`/tmp/shots/vip_${n}.png`,Buffer.from(d.split(',')[1],'base64'));console.log(n);};
const want=n=>!only||only===n;
if(want('zone1')){await g.dbg('go',18.2,71);await g.step(24);await save('zone1');}
if(want('zone2')){await g.dbg('go',18.6,113);await g.step(24);await save('zone2');}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
