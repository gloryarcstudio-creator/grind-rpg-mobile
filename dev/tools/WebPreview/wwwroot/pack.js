// Пачки моделей. Какая модель в какой пачке, написано в loading/tips.js (self.packs, собирает pack.py): base — общие, 0..5 — земли, crew — отряд и спутники, rest — окна и редкое.
// Сжатые данные лежат в пустом модуле wasm, перед ними 15 байт и имя раздела (см. slim.py). Они разжимаются прямо во время скачивания.
// Сколько уже скачано: по этому числу едет полоса загрузки. Сколько весит каждый файл, написано в loading/tips.js (self.sizes)
export const tally={got:0,seen(){}};
export const unwrap=(url,name,type,signal)=>fetch(url,{signal}).then(r=>{let skip=15+name.length;return new Response(r.body.pipeThrough(new TransformStream({transform(c,k){tally.got+=c.length;tally.seen();if(skip>=c.length){skip-=c.length;return;}k.enqueue(skip?c.subarray(skip):c);skip=0;}})).pipeThrough(new DecompressionStream('gzip')),{headers:{'content-type':type||'application/octet-stream'}});});
export const files=(b,each)=>{const d=new DataView(b.buffer||b,b.byteOffset||0,b.byteLength),t=new TextDecoder(),a=new Uint8Array(d.buffer,d.byteOffset,d.byteLength);let o=0;while(o<a.length){const n=a[o],name=t.decode(a.subarray(o+1,o+1+n)),l=d.getUint32(o+1+n,true);each(name,a.subarray(o+5+n,o+5+n+l));o+=5+n+l;}};
// Модели лежат на странице, пока игра их не спросит, и отдаются ей по одной
export function Pack(give){
 const home=new Map(),held=new Map(),given=new Set(),way=new Map(),url=k=>'art/m_'+k+'.wasm';
 for(const[k,names]of Object.entries(self.packs))for(const n of names.split(' ')){const f=/^(Texts|Atlas)\//.test(n)?n:'Models/'+n;home.has(f)?home.get(f).push(k):home.set(f,[k]);} // общая для двух земель модель лежит в обеих пачках
 const open=(k,b)=>{const w=way.get(k);if(w.done)return;w.done=true;files(b,(n,d)=>{if(!given.has(n))held.set(n,d);});};
 const bring=k=>{k=''+k;if(!(k in self.packs))return;if(!way.has(k)){const stop=new AbortController(),w={stop,done:false};way.set(k,w);w.come=unwrap(url(k),'models',null,stop.signal).then(r=>r.arrayBuffer()).then(b=>open(k,b)).catch(e=>{if(!w.done)throw e;});}return way.get(k).come;};
 const hand=n=>{const d=held.get(n);if(!d)return false;held.delete(n);given.add(n);give(n,d);return true;};
 return{bring,
  // Игра просит модель прямо сейчас. Если её пачка ещё в пути, докачивает пачку, не отпуская кадра: такое бывает только на медленной сети
  want(n){if(hand(n))return;const L=home.get(n);if(!L||given.has(n))return;const k=L.find(k=>way.has(k))||L[0];if(!way.has(k))way.set(k,{done:false});const w=way.get(k);w.stop?.abort();
   const r=new XMLHttpRequest();r.open('GET',url(k),false);r.overrideMimeType('text/plain; charset=x-user-defined');r.send();const s=r.responseText,u=new Uint8Array(s.length-21);for(let i=0;i<u.length;i++)u[i]=s.charCodeAt(i+21);open(k,inflate(u));(self.hurried=self.hurried||[]).push(k+':'+n);hand(n);},
  // Остальное по одной пачке: отряд, соседние земли, окна, потом дальние земли
  async rest(around){const far=[0,1,2,3,4,5].sort((a,b)=>Math.abs(a-around[0])-Math.abs(b-around[0]));for(const k of['crew',...far.slice(0,3),'rest',...far.slice(3)])await bring(k)?.catch?.(()=>{});}};
}
// Распаковка gzip одним вызовом: у браузера для этого есть только способ с ожиданием
export function inflate(src){
 let p=10,bit=0,hold=0,at=0;const f=src[3];if(f&4)p+=2+(src[p]|src[p+1]<<8);if(f&8)while(src[p++]);if(f&16)while(src[p++]);if(f&2)p+=2;
 const e=src.length,out=new Uint8Array(new DataView(src.buffer,src.byteOffset).getUint32(e-4,true));
 const need=n=>{while(bit<n){hold|=src[p++]<<bit;bit+=8;}},bits=n=>{if(!n)return 0;need(n);const v=hold&(1<<n)-1;hold>>>=n;bit-=n;return v;};
 const tree=L=>{const count=new Uint16Array(16),next=new Uint16Array(16);let max=0;for(const l of L){count[l]++;if(l>max)max=l;}count[0]=0;for(let i=1,c=0;i<16;i++)next[i]=c=(c+count[i-1])<<1;const t=new Uint16Array(1<<max);
  for(let s=0;s<L.length;s++){const l=L[s];if(!l)continue;let c=next[l]++,r=0;for(let i=0;i<l;i++){r=r<<1|c&1;c>>=1;}for(;r<t.length;r+=1<<l)t[r]=s<<4|l;}t.max=max;return t;};
 const read=t=>{while(bit<t.max&&p<e){hold|=src[p++]<<bit;bit+=8;}const v=t[hold&(1<<t.max)-1],l=v&15;hold>>>=l;bit-=l;return v>>4;};
 const LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],LE=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],DE=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13],O=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
 for(let last=0;!last;){last=bits(1);const kind=bits(2);
  if(kind===0){p-=bit>>3;bit=0;hold=0;const n=src[p]|src[p+1]<<8;p+=4;out.set(src.subarray(p,p+n),at);p+=n;at+=n;continue;}
  let lit,dist;if(kind===1){const L=new Uint8Array(288);L.fill(8,0,144);L.fill(9,144,256);L.fill(7,256,280);L.fill(8,280);lit=tree(L);dist=tree(new Uint8Array(30).fill(5));}
  else{const a=bits(5)+257,b=bits(5)+1,c=bits(4)+4,C=new Uint8Array(19);for(let i=0;i<c;i++)C[O[i]]=bits(3);const t=tree(C),L=new Uint8Array(a+b);for(let i=0;i<a+b;){const s=read(t);if(s<16)L[i++]=s;else{const v=s===16?L[i-1]:0;let n=s===16?3+bits(2):s===17?3+bits(3):11+bits(7);while(n--)L[i++]=v;}}lit=tree(L.subarray(0,a));dist=tree(L.subarray(a));}
  for(;;){const s=read(lit);if(s<256){out[at++]=s;continue;}if(s===256)break;const l=LB[s-257]+bits(LE[s-257]),q=read(dist),d=DB[q]+bits(DE[q]);for(let i=0;i<l;i++,at++)out[at]=out[at-d];}}
 return out;
}
