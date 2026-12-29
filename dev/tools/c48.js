// набег на посёлок: node c48.js СЦЕНА [метка] [земля 0..5]. m приход ватаги, s осада, f бой, t спасение и благодарность, l разграблен, a осада в трёх землях, начиная с этой, b карта
const S=require('./shots.js');(async()=>{const q=process.argv[2]||'m',tag=process.argv[3]||'',land=+(process.argv[4]||0);const g=await S.start(+process.env.W||390,+process.env.H||844);
const pic=g.shot;g.shot=async n=>{await g.p.evaluate(()=>game.ex.Draw());await g.p.waitForTimeout(500);await pic(n);};const N='h48'+tag+'_',B=['bear','golem','frost','king','dragon','necro'];await g.step(20);await g.dbg('gates',6,99);
for(const b of B)await g.dbg('beat:'+b);for(let i=0;i<7;i++)await g.dbg('hearth',i);
await g.dbg('stat',0,3e7);const lead=()=>g.p.evaluate(()=>game.ex.Raid()).then(JSON.parse);
const strong=async()=>{for(const h of ['lisa','grom','veresk','klyk'])await g.dbg('hero:'+h,3);await g.dbg('slots',4);await g.dbg('team:lisa,grom,veresk',2);};
const go=async(l,dy)=>{await g.dbg('board',l,dy);await g.dbg('hush',1);await g.step(40);await g.dbg('raid',l);};
if(q==='m'){await go(land,3);for(let i=0;i<4;i++){await g.step(i?40:14);await g.shot(N+land+'_'+i);}let r=await lead();await g.dbg('go',r.x+1.5,r.y-5);await g.dbg('hush',0);await g.step(12);await g.shot(N+land+'_4');await g.step(30);await g.shot(N+land+'_5');}
if(q==='s'||q==='a')for(const l of q==='a'?[land,land+1,land+2]:[land]){await go(l,3);for(let i=0;i<60;i++){await g.step(30);const r=await lead();if(r.busy>=6||r.land<0)break;}await g.dbg('sack',.62);await g.step(130);await g.shot(N+'s'+l);console.log(JSON.stringify(await lead()));if(q==='s'){await g.dbg('sack',.25);await g.step(90);await g.shot(N+'s'+l+'b');}else{await g.dbg('sack',.001);await g.step(30);await g.step(500);}}
if(q==='f'){await strong();await go(land,3);for(let i=0;i<60;i++){await g.step(30);if((await lead()).busy>=5)break;}for(let i=0;i<6;i++){const r=await lead();if(i%2==0&&r.land>=0)await g.dbg('go',r.x+1.2,r.y-1.6);await g.step(22);await g.shot(N+'f'+land+'_'+i);}}
if(q==='t'){await strong();await go(land,3);for(let i=0;i<60;i++){await g.step(30);if((await lead()).busy>=5)break;}{const r=await lead();await g.dbg('go',r.x+1.5,r.y-1.5);await g.step(6);}await g.dbg('rout',0);for(let i=0;i<50;i++){await g.step(10);if((await lead()).land<0)break;}for(let i=0;i<6;i++){await g.step(i?45:12);await g.shot(N+'t'+land+'_'+i);}}
if(q==='l'){await go(land,3);await g.step(200);await g.dbg('sack',.0005);for(let i=0;i<4;i++){await g.step(i?50:20);await g.shot(N+'l'+land+'_'+i);}}
if(q==='b'){await go(land,3);await g.step(200);await g.p.evaluate(()=>{game.ex.Draw();game.ex.Press('map')});await g.step(20);await g.shot(N+'b'+land);}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
