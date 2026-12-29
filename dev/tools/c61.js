// камера и полоски: node c61.js ИМЯ ЧТО. 0..5 отряд в драке в этой земле, s Искра одна в лесу, t трое с немногими копиями, b босс. STORM=1 — в ненастье
const S=require('./shots.js');const [name,what='s']=process.argv.slice(2);const z=/\d/.test(what)?+what:-1;const L=process.env.LG?'_'+process.env.LG:'';
(async()=>{const g=await S.start(+process.env.W||390,+process.env.H||844);const p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());await p.evaluate(n=>game.ex.Press(n),n);await g.step(4);};
const calm=async()=>{for(let i=0;i<120;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.window)await press('close');else if(i>8)break;else await g.step(8);}};
await g.step(30);await g.dbg('heard',99);await g.dbg('slots',4);await g.dbg('gates',9);for(let i=1;i<7;i++)await g.dbg('hearth',i);await g.axis(0,1);await g.step(30);await g.axis(0,0);
if(z>=0){await g.dbg('team:grom,lisa,veresk,bulat',30);const k=[1,8,30,90,250,700][z];await g.dbg('stat',0,6000*k);for(const s of[2,3,4])await g.dbg('stat',s,3*k);}
if(what==='s'){await g.dbg('gates',0,4);await g.dbg('stat',0,150);await g.dbg('stat',2,6);}
if(what==='t'){await g.dbg('gates',1,8);await g.dbg('team:iskra,lisa,veresk',4);await g.dbg('stat',0,1500);for(const s of[2,3,4])await g.dbg('stat',s,14);}
if(what==='b'){await g.dbg('team:iskra,lisa,veresk',4);await g.dbg('stat',0,3000);}
await calm();const storm=async()=>{if(process.env.STORM){await g.dbg('gates',9,10);await g.dbg('storm',1);await g.step(190);}};
const foes=z>=0?[['wolf','boar','robber'],['imp','beetle','brute'],['yeti','goblin','spirit'],['scorpion','varan','rider'],['zealot','hound','cinder'],['skeleton','butcher','ghost']][z]:what==='s'?['sheep','wolf','deer']:what==='t'?['wolf','boar','robber']:['bear'];
for(let i=0;i<foes.length;i++){const w=JSON.parse(await p.evaluate(n=>game.ex.Where(n),foes[i]));if(!w)continue;await g.dbg('go',w.x,w.y-4);await g.step(24);await calm();if(!i)await storm();for(let k=0;k<3;k++){await g.shot(name+what+'_'+i+k+L);await g.step(14);}}
console.log(what,JSON.stringify(await g.state()).slice(0,120));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
