// Логотип игры: node logo.js ПАПКА рисует logo_ru.png, logo_en.png и logo_uk.png, прозрачный фон,
// и launch.png, пламя без слов для экрана запуска: система показывает его раньше, чем игра узнаёт язык.
// Буквы стоят по дуге: крайние крупнее средних, под ними борт, за ними пламя костра.
const {chromium}=require('/opt/node-tools/node_modules/playwright');const fs=require('fs'),path=require('path');
const out=process.argv[2],W=1024,H=640;
const font=fs.readFileSync(path.join(__dirname,'../UnityProject/Assets/Resources/Fonts/Rubik-ExtraBold.ttf')).toString('base64');
const NAMES={logo_ru:['ОТРЯД','ИСКРЫ'],logo_en:['EMBER','SQUAD'],logo_uk:['ЗАГІН','ІСКРИ'],launch:null};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:W,height:H}});fs.mkdirSync(out,{recursive:true});
for(const name in NAMES){
 await p.setContent(`<style>@font-face{font-family:R;src:url(data:font/ttf;base64,${font});font-weight:800}body{margin:0}</style><canvas id=c width=${W} height=${H}></canvas>`);
 await p.evaluate(async([lines,W,H])=>{
  await document.fonts.load('800 100px R','ИE');
  const x=document.getElementById('c').getContext('2d');x.lineJoin='round';x.textBaseline='alphabetic';x.textAlign='left';
  // Пламя за словами: три слоя, у каждого языки разной высоты
  const flame=(k,c)=>{x.save();x.translate(W/2,452);x.scale(k,k);x.beginPath();x.moveTo(-330,60);
   x.bezierCurveTo(-400,-60,-330,-130,-292,-232);x.bezierCurveTo(-262,-170,-238,-150,-214,-140);x.bezierCurveTo(-206,-240,-150,-280,-128,-364);x.bezierCurveTo(-92,-310,-70,-280,-58,-236);
   x.bezierCurveTo(-30,-300,-26,-360,14,-428);x.bezierCurveTo(26,-340,92,-300,104,-226);x.bezierCurveTo(122,-260,130,-290,138,-330);x.bezierCurveTo(190,-270,210,-220,214,-140);x.bezierCurveTo(246,-160,268,-190,286,-236);
   x.bezierCurveTo(330,-130,398,-60,330,60);x.closePath();x.fillStyle=c;x.fill();if(k===1){x.lineWidth=26;x.strokeStyle='#26121c';x.stroke();x.fill();}x.restore();};
  flame(1,'#d8361a');flame(.86,'#ff7a1e');flame(.68,'#ffb52e');flame(.46,'#ffe08a');
  // Искры
  for(const[a,c,r]of[[150,70,11],[232,36,7],[826,58,10],[892,120,7],[106,150,7],[770,22,6],[930,214,9],[70,250,8]]){x.save();x.translate(a,c);x.rotate(.78);x.fillStyle='#26121c';x.fillRect(-r-5,-r-5,2*r+10,2*r+10);x.fillStyle='#ffc93c';x.fillRect(-r,-r,2*r,2*r);x.restore();}
  const word=(text,size,y,wide,top,bottom,rim)=>{
   const letters=[...text],n=letters.length,scale=i=>1+.17*Math.pow(Math.abs(i-(n-1)/2)/((n-1)/2),1.6);x.font='800 '+size+'px R';
   const w=letters.map((l,i)=>x.measureText(l).width*scale(i)),gap=size*.06,sum=w.reduce((a,b)=>a+b,0)+gap*(n-1),fit=Math.min(1,wide/sum);
   let at=W/2-sum*fit/2;const put=letters.map((l,i)=>{const c=at+w[i]*fit/2;at+=(w[i]+gap)*fit;return{l,c,s:scale(i)*fit,r:(i-(n-1)/2)*.022,w:x.measureText(l).width};});
   const each=(f,dy=0)=>{for(const q of put){x.save();x.translate(q.c,y+dy);x.rotate(q.r);x.scale(q.s,q.s);x.translate(-q.w/2,size*.35);f(q);x.restore();}};
   each(q=>{x.strokeStyle='#26121c';x.lineWidth=size*.27;x.strokeText(q.l,0,0);},size*.045);
   for(let d=size*.1;d>=0;d-=2)each(q=>{x.strokeStyle='#26121c';x.lineWidth=size*.19;x.strokeText(q.l,0,0);},d);
   for(let d=size*.085;d>0;d-=1.5)each(q=>{x.fillStyle=x.strokeStyle=rim;x.lineWidth=size*.07;x.strokeText(q.l,0,0);},d);
   each(q=>{x.strokeStyle='#fff4d2';x.lineWidth=size*.07;x.strokeText(q.l,0,0);const g=x.createLinearGradient(0,-size*.72,0,0);g.addColorStop(0,top);g.addColorStop(.49,top);g.addColorStop(.51,bottom);g.addColorStop(1,bottom);x.fillStyle=g;x.fillText(q.l,0,0);});
  };
  if(!lines)return;
  word(lines[0],172,272,640,'#ffffff','#dfe9f5','#7f93ad');
  word(lines[1],250,476,900,'#ffd84a','#ff9a1f','#b3380f');
 },[NAMES[name],W,H]);
 fs.writeFileSync(`${out}/${name}.png`,Buffer.from((await p.evaluate(()=>document.getElementById('c').toDataURL('image/png'))).split(',')[1],'base64'));
}
await b.close();})();
