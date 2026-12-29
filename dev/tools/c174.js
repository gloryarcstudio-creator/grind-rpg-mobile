// Какие надписи лежат друг на друге: SAVE=… WEB=<сборка с автоматом после overpatch.sh> node c174.js ИМЯ [СЕКУНД] [СЕКУНД_ДО] [ШАГ]
// WANT="слова|слова" снимает кадры, где они есть. Каждые ШАГ секунд игры сравнивает рамки всех надписей: две надписи внахлёст либо плашка или значок, нарисованные поверх чужих слов. Печатает самые частые пары и снимает худшие кадры.
const S=require('./shots.js');const[,,N='over',T='60',W='4',D='0.5']=process.argv;
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<20;i++){const s=await g.state();if(s.dead){await g.step(40);await press('rise');await g.step(10);}else if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.window==='spoils')await press('onward');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.unbox)await press('unbox done');else if(s.feast)await press('feast');else if(s.window)await press('close');else return s;await g.step(4);}return await g.state();};
await g.step(20);await clear();for(let t=0;t<+W;t+=2){await p.evaluate(n=>game.ex.Play(n),2);await clear();}
await p.evaluate(()=>{self.drawn=[];});let n=0,bad=0,area=0;let shots=0;const crops=new Map(),pairs=new Map(),worst=[];
for(let t=0;t<+T;t+=+D){await p.evaluate(d=>{game.ex.Play(d);},+D);await clear();
const r=await p.evaluate(()=>{game.ex.Draw();const o=[],k=s=>s.replace(/\d[\d.,:]*/g,'#').replace(/\n/g,'/').slice(0,34);const d=self.drawn,t=d.filter(w=>w[0]==='t'&&w[1].trim());
const cut=(a,b)=>Math.max(0,Math.min(a[4],b[4])-Math.max(a[2],b[2]))*Math.max(0,Math.min(a[5],b[5])-Math.max(a[3],b[3])),big=a=>Math.max(1,(a[4]-a[2])*(a[5]-a[3]));
for(const a of t){const z=()=>[a[2],a[3],a[4],a[5]];for(const b of t)if(b[7]>a[7]){const c=cut(a,b);if(c>.12*Math.min(big(a),big(b)))o.push([k(a[1])+' × '+k(b[1]),c,...z()]);}
const all=self.innerWidth?Math.max(...d.map(b=>big(b))):1;for(const b of d)if(b[0]!=='t'&&big(b)<all*.2&&b[7]>a[7]&&b[0]!=='o'){const c=cut(a,b);if(c>.25*big(a)&&!d.some(q=>q[0]==='t'&&q[7]>b[7]&&q[7]-b[7]<6&&cut(a,q)>.12*Math.min(big(a),big(q))))o.push([k(a[1])+' под '+(b[0]==='i'?'значком '+(([...(self.names||[])][+b[1]])||b[1]):b[0]==='b'?'плашкой':b[0]),c,...z()]);}}
return o;});
if(process.env.WANT&&shots<8&&await p.evaluate(w=>self.drawn.some(q=>q[0]==='t'&&new RegExp(w).test(q[1])&&q[6]>.9),process.env.WANT)){await g.shot(N+'_w'+shots++);}
if(r.length){const seen=new Set(),take=[];for(const q of r)if((crops.get(q[0])||0)<3&&!seen.has(q[0])){seen.add(q[0]);crops.set(q[0],(crops.get(q[0])||0)+1);take.push(q);}
if(take.length)await p.evaluate(async([take,n])=>{const im=new Image();im.src=game.shot();await im.decode();self.reel=self.reel||[];for(const q of take){const cx=(q[2]+q[4])/2,cy=(q[3]+q[5])/2,W=im.width*.42,H=W*.62;reel.push([q[0]+' '+n,await createImageBitmap(im,Math.max(0,Math.min(im.width-W,cx-W/2)),Math.max(0,cy-H/2),W,H)]);}},[take,n]);}
n++;if(r.length)bad++;const seen=new Set();let s=0;for(const[k,c]of r){s+=c;if(!seen.has(k)){seen.add(k);pairs.set(k,(pairs.get(k)||0)+1);}}area+=s;
if(s>0){worst.push([s,n,[...seen].join(' | ')]);worst.sort((a,b)=>b[0]-a[0]);if(worst.length>4)worst.pop();}}
console.log(N,'кадров',n,'с нахлёстом',bad,(bad/n*100).toFixed(0)+'%','среднее место',(area/n/1000).toFixed(1));
for(const[k,c]of[...pairs].sort((a,b)=>b[1]-a[1]).slice(0,+process.env.TOP||22))console.log('  ',c,k);
for(const w of worst)console.log('  худший',w[1],w[2].slice(0,200));
const u=await p.evaluate(()=>{if(!self.reel)return null;const c=8,w=246,h=170,l=reel.slice(0,48),o=document.createElement('canvas');o.width=c*w;o.height=Math.ceil(l.length/c)*h;const x=o.getContext('2d');x.font='13px sans-serif';l.forEach(([t,b],i)=>{const X=i%c*w,Y=(i/c|0)*h;x.drawImage(b,X,Y+16,w-2,h-18);x.fillStyle='#fff';x.fillText(t.slice(0,38),X+2,Y+12);});return o.toDataURL('image/jpeg',.9);});if(u)require('fs').writeFileSync('/tmp/shots/'+N+'_pairs.jpg',Buffer.from(u.split(',')[1],'base64'));
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
