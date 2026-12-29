// дорога глазами игрока без интерфейса: node road.js ИМЯ ОТ ДО [ШАГ] → /tmp/shots/ИМЯ_N.jpg (номера точек тропы Map.Path)
const S=require('./shots.js'),fs=require('fs');(async()=>{const[,,name='road',from='0',to='5',step='1']=process.argv;const g=await S.start(+process.env.W||390,+process.env.H||844);
const src=fs.readFileSync('/root/ember/UnityProject/Assets/Scripts/Core/Map.cs','utf8').split('Path.AddRange(new[]')[1].split('});')[0];
const path=[...src.matchAll(/new V2\((-?[\d.]+)f?, (-?[\d.]+)f?\)/g)].map(m=>[+m[1],+m[2]]);
await g.step(140);await g.dbg('heard',99);await g.dbg('gates',9);await g.dbg('hush',0);await g.dbg('stat',0,9e6);
const list=process.env.AT?JSON.parse(process.env.AT):path.slice(+from,+to+1).filter((p,i)=>i%+step===0);
for(let i=0;i<list.length;i++){await g.dbg('go',list[i][0],list[i][1]);await g.step(24);const d=await g.p.evaluate(()=>{const c=document.createElement('canvas'),s=document.getElementById('gl');c.width=s.width;c.height=s.height;game.ex.Draw();c.getContext('2d').drawImage(s,0,0);return c.toDataURL('image/jpeg',.9);});fs.writeFileSync(`/tmp/shots/${name}_${i}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
console.log(list.length,'точек');await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
