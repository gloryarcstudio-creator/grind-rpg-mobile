// ворота с интерфейсом: замок над печатью, VIP-калитка закрыта, открывается, снова закрыта: node c80u.js ИМЯ
const S=require('./shots.js');(async()=>{const N=process.argv[2]||'gu';const g=await S.start(+process.env.W||390,+process.env.H||844);
await g.step(60);if(process.env.Q)await g.dbg('quality',+process.env.Q);await g.dbg('heard',99);await g.dbg('hush',0);await g.dbg('stat',0,9e6);for(const b of['bear','golem','frost','king','dragon'])await g.dbg('gone:'+b);
await g.dbg('go',0,31);await g.step(150);await g.shot(N+'_0');await g.dbg('go',0,75);await g.step(150);await g.shot(N+'_1');
for(const[k,x,y]of JSON.parse(process.env.AT||'[[2,19.5,110],[3,19.5,70]]')){await g.dbg('go',x,y);await g.dbg('hush',12);await g.step(150);await g.shot(N+'_'+k);}
await g.dbg('vip',99999);for(let i=0;i<5;i++){await g.step(16);await g.shot(N+'_v'+i);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,400));process.exit(1)});
