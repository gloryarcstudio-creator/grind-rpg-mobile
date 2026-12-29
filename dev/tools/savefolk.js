// разговоры в сохранении: задание не рассказывают дважды, подарок даётся один раз, старое сохранение продолжается. node savefolk.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const t=Math.floor(Date.now()/1000);let bad=0;
const ok=(n,c,x)=>{if(!c)bad++;console.log(c?'OK  ':'FAIL',n,x);};const get=async()=>[JSON.parse(await p.evaluate('state()')),await p.evaluate(()=>localStorage.getItem('ember.save'))];
const line=s=>((s||'').match(/;folk=[^;]*/)||[''])[0];
const until=async(f,n=500)=>{for(let i=0;i<n;i++){const[a,s]=await get();if(f(a,s))return[a,s];await p.waitForTimeout(40);}return get();};
const load=async s=>{await p.evaluate(()=>{window.onbeforeunload=null;});await p.addInitScript(s=>{if(sessionStorage.k===s)return;sessionStorage.k=s;if(s)localStorage.setItem('ember.save',s);},s);await p.reload();await S.ready(p);};
const talk=async()=>{for(let i=0;i<40;i++){const[a]=await get();if(a.talk<0)return;await p.evaluate("press('talk')");await p.waitForTimeout(300);}};
let[a,s]=await get();ok('новая игра ждёт разговора',a.heard===-1&&a.quest===0,a.heard);
await p.keyboard.down('ArrowUp');await p.keyboard.down('ArrowRight');[a]=await until(a=>a.talk===0);await p.keyboard.up('ArrowUp');await p.keyboard.up('ArrowRight');ok('подошли к Мирону, он заговорил',a.talk===0,a.x+' '+a.y);
await talk();[a,s]=await until(a=>!a.scene&&a.heard===0);ok('задание принято и сразу записано',a.heard===0&&line(s)===';folk=0,0000000',line(s));
await p.reload();await S.ready(p);[a,s]=await until(a=>a.title);ok('после перезапуска не повторяет',a.heard===0&&a.talk===-1&&!a.scene,line(s));
const day=Math.floor(t/86400),base=`v=2;t=${t};day=${day};stat=9140,2,900,120,80,24,0;own=iskra:3,lisa:2;team=iskra,lisa;lit=1100;num=57,2,1,9,240,0,0,0,1;beat=bear:2,golem:1,wolf:12;dead=;rev=;circle=0;since=bear:2,golem:1,wolf:12;vip=0,0`;
await load(base);[a,s]=await until((a,s)=>line(s)!=='');ok('старое сохранение продолжает задание',a.heard===9&&a.quest>=9,a.quest+' '+line(s));
// отряд стоит у лесного очага, Рада слева сверху от огня
await p.waitForTimeout(500);const gems=a.gems;console.log('стоим',a.x,a.y);for(let i=0;i<60;i++){[a]=await get();if(a.talk>=0)break;const k=a.x>-8.6?'ArrowLeft':a.y<19.6?'ArrowUp':'';if(!k)break;await p.keyboard.down(k);await p.waitForTimeout(70);await p.keyboard.up(k);}[a]=await until(a=>a.talk>=0,100);ok('Рада благодарит за Шатуна',a.talk===1,a.x+' '+a.y);
await talk();[a,s]=await until((a,s)=>/,010000/.test(line(s)));ok('подарок пришёл один раз',a.gems===gems+15&&/,0100000$/.test(line(s)),gems+' -> '+a.gems+' '+line(s));
await p.reload();await S.ready(p);await p.waitForTimeout(3000);[a,s]=await get();ok('после перезапуска второго подарка нет',a.gems===gems+15&&a.talk===-1,a.gems);
await g.end();if(bad)process.exit(1);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
