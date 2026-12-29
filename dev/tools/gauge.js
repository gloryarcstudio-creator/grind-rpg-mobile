// Память и время кадра по частям. Сначала GAUGE=1 WebPreview/build.sh, потом WEB=/tmp/gauge/wwwroot node gauge.js [сцены через запятую]
const S=require('./shots.js');(async()=>{const list=(process.argv[2]||'field,rest,crowd,boss,crown,squad,shop').split(',');const g=await S.start(390,844);
const at=async(n,dy=3)=>{const w=JSON.parse(await g.p.evaluate(n=>game.ex.Where(n),n));await g.dbg('go',w.x,w.y-dy);};
await g.step(140);await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('slots',4);for(const h of['lisa','veresk','grom'])await g.dbg('hero:'+h,3);await g.dbg('stat',0,1e8);await g.step(60);
const run=async(name,n=240,each)=>{await g.p.evaluate(()=>game.ex.GaugeReset(true));for(let i=0;i<n;i+=30){if(each)await each(i);await g.step(30);}const r=await g.p.evaluate(()=>{const r=game.ex.GaugeRead();game.ex.GaugeReset(false);return r;});console.log('=== '+name+': '+r);};
for(const s of list){
 if(s==='rest'){await g.step(120);await run('костёр');}
 if(s==='field'){await g.dbg('hush',60);await g.axis(1,.4);await g.step(30);await run('бег по полю',240,async i=>g.axis(i%120<60?1:-1,.2));await g.axis(0,0);await g.step(200);await run('стоим в поле');}
 if(s==='storm'){await at(process.env.FOE||'sheep');await g.dbg('hush',60);await g.step(200);await run('ясно, бежим',240,async i=>g.axis(i%120<60?1:-1,.2));await g.dbg('storm',1);await g.step(240);await run('ненастье, бежим',240,async i=>g.axis(i%120<60?1:-1,.2));await g.axis(0,0);}
 if(s==='crowd'){await at('goblin');await g.step(40);await g.dbg('stout',1e9,20);await run('бой с толпой');}
 if(s==='boss'){await at('frost',4);await g.step(200);await g.dbg('stout',1e10,20);await run('босс');}
 if(s==='crown'){await at('imp');await g.step(40);await g.dbg('stout',1e9,20);for(const h of['lisa','veresk','grom','iskra'])await g.dbg('hero:'+h,30);await run('коронные приёмы',240,async i=>g.dbg('crown',.99));}
 if(s==='squad'||s==='shop'||s==='settings'){await g.dbg('hush',60);await g.step(200);await g.p.evaluate(()=>game.ex.Draw());console.log(s,await g.p.evaluate(s=>game.ex.Press(s),s));await g.step(20);await run('окно '+s);await g.p.evaluate(()=>game.ex.Draw());await g.p.evaluate(()=>game.ex.Press('close'));await g.step(20);}
}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
