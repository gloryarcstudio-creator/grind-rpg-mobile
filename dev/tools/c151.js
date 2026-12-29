// Карточки карты: SAVE=файл node c151.js ИМЯ ЗЕМЛИ(0,1,2) [ШАГ_М] — нажимает карту по сетке, снимает каждую новую карточку в /tmp/shots/ИМЯ_N.jpg и печатает слова, которым тесно (TIGHT=1)
const S=require('./shots.js');(async()=>{const[,,N='card',L='0',ST='4']=process.argv,g=await S.start(390,844),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(2);return r;};
await g.step(40);await press('fight');for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}
await p.evaluate(()=>{self.clash=(d,n,texts,lines,ctx,c)=>{const o=[];for(let i=0;i<n;i++){const k=i*24;if(d[k]!==5||d[k+12]<.45)continue;const s=texts[d[k+13]];if(s&&s.trim())o.push(s);}self.words=o;};});
await g.dbg('lit');await g.step(10);await press('map');await g.step(20);const had=new Set();let n=0;const Y=[-14,36,80,123,168,212,262];
const words=()=>p.evaluate(()=>{game.ex.Draw();return self.words.join('|')});
for(const z of L.split(',').map(Number)){await press('land '+z);await g.step(25);await g.shot(N+'_'+n++);
for(let y=Y[z]+2;y<Y[z+1];y+=+ST)for(let x=-22;x<=22;x+=+ST){await p.evaluate(([x,y])=>{game.ex.Draw();game.ex.TapMap(x,y)},[x,y]);await g.step(2);const w=(await words()).split('|').slice(-14).join('|').replace(/\d+/g,'#');if(had.has(w))continue;had.add(w);await g.shot(N+'_'+n++);if(n>70)break;}}
console.log('снимков',n);await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
