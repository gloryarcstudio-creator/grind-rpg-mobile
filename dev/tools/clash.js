// Какие надписи на экране игры налезают друг на друга. Подключается к странице превью: CLASH=1 node play.js МИНУТ ШАГ ИМЯ.
// Надпись считается задетой, если нарисованное позже закрывает от 12 до 95 процентов её места: закрытую целиком не видно, и она не мешает.
exports.on=p=>p.evaluate(()=>{self.blind=true;const met=new Map();self.clashes=met;self.frames=0;
 self.clash=(d,n,texts,lines,ctx,c)=>{const H=c.height,all=[];ctx.setTransform(1,0,0,1,0,0);
  for(let i=0;i<n;i++){const k=i*24,t=d[k],w=d[k+7],h=d[k+8],a=d[k+12];if(a<.45||t===3)continue;const sx=d[k+1],sy=d[k+4],x0=d[k+5],y1=H-d[k+6],y0=y1-sy*h;
   let r=[x0,y0,x0+sx*w,y1],name='';if(t===5){const s=d[k+14];ctx.font=`800 ${s}px Rubik`;const l=lines(d[k+13],s,w),tw=Math.max(...l.map(q=>ctx.measureText(q).width)),lh=s*1.185*l.length;if(!tw)continue;const al=d[k+15],x=al===0?0:al===2?w-tw:(w-tw)/2,y=(h-lh)*d[k+17]/2;r=[x0+sx*x,y0+sy*y+sy*s*.2,x0+sx*(x+tw),y0+sy*(y+lh)-sy*s*.2];name=texts[d[k+13]];}
   else if(t===1||t===0||t===2){if(w<=2||h<=2)continue;if(t===2)r=[r[0]+(r[2]-r[0])*.15,r[1]+(r[3]-r[1])*.15,r[2]-(r[2]-r[0])*.15,r[3]-(r[3]-r[1])*.15];}
   if(r[2]<0||r[0]>c.width||r[3]<0||r[1]>H)continue;all.push({t,r,name,i,big:(r[2]-r[0])*(r[3]-r[1])});}
  self.frames++;const seen=new Set();
  for(let i=0;i<all.length;i++){const A=all[i];if(A.t!==5||A.big<60)continue;let worst=null,part=.12;
   for(let j=i+1;j<all.length;j++){const B=all[j];const w=Math.min(A.r[2],B.r[2])-Math.max(A.r[0],B.r[0]),h=Math.min(A.r[3],B.r[3])-Math.max(A.r[1],B.r[1]);if(w<=0||h<=0)continue;const q=w*h/A.big;if(q>.95&&B.t!==5){worst=null;break;}if(q>part&&(B.t===5||B.t<2||B.t===2)){part=q;worst=B;}}
   if(worst){const g=s=>s.replace(/\d+([.,:]\d+)*[KMкс]?/g,'#').replace(/\n/g,'/').slice(0,40);let near='';if(worst.t!==5){for(let j=all.indexOf(worst)+1;j<Math.min(all.length,all.indexOf(worst)+6);j++)if(all[j].t===5){near=g(all[j].name);break;}}const key=g(A.name)+'  ×  '+(worst.t===5?g(worst.name):['плашка','плашка','картинка'][worst.t]+' у «'+near+'»');if(!seen.has(key)){seen.add(key);met.set(key,(met.get(key)||0)+1);}}}
 };});
exports.tell=async(p,top=40)=>{const r=await p.evaluate(()=>[self.frames,[...self.clashes].sort((a,b)=>b[1]-a[1])]);console.log('кадров',r[0],'разных наложений',r[1].length,'всего на кадр',(r[1].reduce((s,q)=>s+q[1],0)/r[0]).toFixed(2));for(const[k,n]of r[1].slice(0,top))console.log(String(n).padStart(5),k);};
