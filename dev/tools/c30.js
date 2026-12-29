// добыча: node c30.js СЦЕНА (k рубка каждого вида по кадрам, w рощицы в шести локациях, t Титан валит ели на ходу, m карта и мини-карта, g добыча вырастает снова, h подсказка новичку, l лёгкие сетки)
const S=require('./shots.js'),{execSync}=require('child_process');(async()=>{const q=process.argv[2]||'k';const g=await S.start(390,844);
const spots={};for(const l of execSync('dotnet /root/ember/tools/Tests/bin/Release/net8.0/Tests.dll plan').toString().split('\n')){const[a,id,x,y]=l.split(' ');if(a==='S'&&['fir','copper','rime','bloom','glass','shroom','rabbit'].includes(id))(spots[id]=spots[id]||[]).push([+x,+y]);}
const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());const r=await g.p.evaluate(n=>game.ex.Press(n),n);if(r===false)console.log('нет кнопки',n);await g.step(1);};
const hits={fir:26,copper:170,rime:800,bloom:1900,glass:5200,shroom:17000};
await g.step(20);await g.dbg('gates',9);
const only=process.argv[3]?process.argv[3].split(','):Object.keys(hits);
if(q==='k')for(const id of only){const[x,y]=spots[id][0];await g.dbg('go',x+.2,y-3.4);await g.dbg('hush',16);await g.step(24);await g.shot('g_'+id+'0');await g.dbg('stat',2,hits[id]);await g.axis(0,1);await g.step(12);await g.axis(0,0);
let n=0;for(let i=0;i<130&&n<10;i++){await g.step(1);if(i%7===4&&(i<32||i>40))await g.shot('g_'+id+(++n));}
await g.step(50);await g.shot('g_'+id+'a');await g.dbg('stat',2,-hits[id]);}
if(q==='w'||q==='l'){if(q==='l')await g.dbg('quality',0);for(const id of only){const p=spots[id];let i=0;for(const at of [p[0],p[4]||p[3],p[p.length-1]]){await g.dbg('go',at[0]-2.6,at[1]-2.8);await g.dbg('hush',16);await g.step(16);await g.shot('g_'+q+'_'+id+i++);}}}
if(q==='t'){await g.dbg('titan',1,1);const[x,y]=spots.fir[0];await g.dbg('go',x-.3,y-3.6);await g.dbg('hush',16);await g.step(10);await press('titan');await g.step(26);await g.axis(.1,1);for(let i=0;i<8;i++){await g.step(5);await g.shot('g_t'+i);}}
if(q==='m'){for(const id of['fir','copper']){for(const at of spots[id]){await g.dbg('go',at[0]-2.5,at[1]-2.5);await g.step(6);}}await g.shot('g_m0');await press('map');await g.step(6);await g.shot('g_m1');}
if(q==='h'){await g.dbg('gates',1,3);await g.dbg('heard',99);const[x,y]=spots.fir[7];await g.dbg('go',x-4,y-5);await g.axis(1,0);await g.step(45);await g.axis(-1,0);await g.step(45);await g.axis(0,0);for(let i=0;i<9&&!(await g.state()).kills;i++){await g.dbg('go',spots.rabbit[i][0],spots.rabbit[i][1]-1);await g.step(40);}console.log((await g.state()).kills,'побед');for(let i=0;i<14;i++){await g.dbg('go',x-2.6,y-3);await g.dbg('hush',16);await g.step(60);if(i>5)await g.shot('g_h'+(i-6));}}
if(q==='g')for(const id of only.slice(0,6)){const[x,y]=spots[id][0];await g.dbg('go',x+.2,y-1.7);await g.dbg('hush',16);await g.dbg('hp',1e6);await g.dbg('stat',2,99999);await g.step(40);await g.dbg('stat',2,-99999);await g.dbg('go',x+.4,y-3.6);await g.dbg('hush',16);await g.step(1764,.05);await g.dbg("hush",16);let n=0;
for(let i=0;i<260&&n<6;i++){await g.step(i<(+process.argv[4]||0)?1:4);if(i>=(+process.argv[4]||0))await g.shot('g_g'+id+(n++));}}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
