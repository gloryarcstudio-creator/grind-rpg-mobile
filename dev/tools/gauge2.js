// Самые долгие кадры в дороге: отряд идёт по земле пешком и врагов видит впервые. WEB=/tmp/gauge/wwwroot node gauge2.js [земля 0..5]
const S=require('./shots.js');(async()=>{const q=+(process.argv[2]||0),g=await S.start(390,844);
const who=[['boar','wolf','bandit','hedgehog','grouse','deer'],['imp','beetle','turtle','imp_archer','ram'],['ram','snowwolf','spirit','snowowl','yeti'],['camel','varan','goblin','djinn','tomb','rider'],['ashgoat','hound','cinder','stoker','salamander'],['paledeer','skeleton','ghost','butcher','bonemage']][q];
const at=async n=>JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),n));
const tap=()=>g.p.evaluate(()=>{game.ex.Draw();game.ex.Pointer(0,1,innerWidth/2,innerHeight*.93);game.ex.Step(1/30);game.ex.Pointer(2,1,innerWidth/2,innerHeight*.93);}); // окно со звездой или подарком
await g.step(140);await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('slots',4);for(const h of['lisa','veresk','grom'])await g.dbg('hero:'+h,3);await g.dbg('stat',0,1e8);
const a=await at(who[0]);if(a)await g.dbg('go',a.x,a.y-6);await g.step(240);
await g.p.evaluate(()=>game.ex.GaugeReset(true));
for(const n of who){let last=1e9;for(let i=0;i<30;i++){const w=await at(n);if(!w)break;const s=JSON.parse(await g.p.evaluate(()=>game.ex.State())),dx=w.x-s.x,dy=w.y-s.y,d=Math.hypot(dx,dy);if(d<2.5)break;const slip=last-d<.3?(i%2?1:-1)*1.2:0,k=Math.atan2(dy,dx)+slip;last=d;if(slip&&i%5===4)await tap();await g.axis(Math.cos(k),Math.sin(k));await g.step(15);}await g.axis(0,0);await g.step(30);}
const e=JSON.parse(await g.p.evaluate(()=>game.ex.State()));console.log(JSON.stringify(e).slice(0,200));await g.shot('g2_'+q);console.log('=== земля '+q+'\n'+(await g.p.evaluate(()=>game.ex.GaugeRead())).split('\n').slice(0,6).join('\n')+'\n'+await g.p.evaluate(()=>game.ex.GaugePeaks()));
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
