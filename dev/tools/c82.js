// встреча с боссом. node c82.js ИМЯ БОСС,БОСС… (0 медведь … 5 некромант) [dx dy отряда от босса]: кадры сцены. AT=шаги через запятую, CIRCLE=n — облик круга, TEAM=a,b,c
const S=require('./shots.js');(async()=>{const[N,L,dx=0,dy=-5]=process.argv.slice(2),E=process.env;const g=await S.start(+E.W||390,+E.H||844);
const B=[['bear',1,29.5],['golem',0,73.5],['frost',0,117],['king',0,160.5],['dragon',0,203.5],['necro',0,249.5]];
await g.step(20);if(E.CIRCLE)await g.dbg('circle',+E.CIRCLE);await g.dbg('slots',4);await g.dbg('heard',99);await g.dbg('gates',9,34);for(const h of(E.TEAM||'').split(',').filter(Boolean))await g.dbg('hero:'+h,3);if(E.TEAM)await g.dbg('team:'+E.TEAM,9);await g.dbg('stat',0,9e6);
for(let i=0;i<14;i++){const s=await g.state();const b=s.feast?'feast':s.talk>=0?'skip':s.window?'close':'';if(!b)break;await g.p.evaluate(b=>{game.ex.Draw();game.ex.Press(b);},b);await g.step(6);}
for(const l of L.split(',')){const[id,x,y]=B[+l];await g.dbg('go',x+ +dx,y+ +dy);for(let i=0;i<80;i++){await g.step(1);if((await g.state()).scene)break;}
let was=0,k=0;for(const t of(E.AT||'12,30,60,95,125').split(',')){await g.step(+t-was);was=+t;await g.p.waitForTimeout(100);await g.shot(N+l+'_'+k++);}await g.step(Math.max(20,170-was));}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
