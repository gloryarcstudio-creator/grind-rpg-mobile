// покупка в лавке переживает перезагрузку, «Начать заново» оставляет VIP: node savevip.js
const S=require('./shots.js');(async()=>{const g=await S.start(390,844,'#debug');const p=g.p;const w=ms=>p.waitForTimeout(ms);
const press=async n=>{if(!await p.evaluate(n=>press(n),n))console.log('FAIL не нажалось',n);await w(900);};const save=()=>p.evaluate(()=>localStorage.getItem('ember.save'));
const vip=s=>(/;vip=([^;]*)/.exec(s||'')||[])[1];const ok=(n,c,x)=>console.log(c?'OK  ':'FAIL',n,x);
await w(1500);await press('shop');await press('tab 3');await press('pay 3');let s=await save();ok('запись сразу после покупки',vip(s)==='200,0',vip(s));
// новый уровень VIP показывают отдельной сценой, её закрывают касанием
const rise=async()=>{let was=false;for(let i=0;i<80;i++){const now=await p.evaluate(()=>press('vip done'));if(was&&!now)return true;was=was||now;await w(300);}return false;};
ok('праздник нового уровня VIP закрыт',await rise(),'');
await press('close');await press('daily');s=await save();const day=vip(s);
// кадры здесь идут медленно, поэтому праздника ждём, а не считаем секунды
const feast=async want=>{for(let i=0;i<40;i++){if(JSON.parse(await p.evaluate('state()')).feast===want)return true;await w(300);}return false;};
const shut=async()=>{for(let i=0;i<60;i++){if(!JSON.parse(await p.evaluate('state()')).unbox)return true;for(const n of['unbox','unbox done'])await p.evaluate(n=>press(n),n);await w(300);}return false;};
ok('сундук открыт и закрыт',await shut(),'');ok('праздник первой звезды',await feast(true),'');await w(4000);await p.screenshot({path:'/tmp/shots/w_feast.png'});await press('feast');ok('праздник закрыт',await feast(false),'');
ok('ежедневный сундук записан',/^200,\d{5}$/.test(day),day);
await p.reload();await S.ready(p);await w(1200);const st=await p.evaluate('state()');ok('после перезагрузки VIP и кристаллы на месте',vip(await save())===day,JSON.stringify(st).slice(0,160));await p.screenshot({path:'/tmp/shots/w0.png'});
await press('settings');await press('reset');await p.screenshot({path:'/tmp/shots/w1.png'});await press('reset');await w(120);await p.screenshot({path:'/tmp/shots/w3.png'});await w(9000);s=await save();const fresh=JSON.parse(await p.evaluate('state()'));ok('новая игра началась с начала',fresh.kills===0&&fresh.gems===0,JSON.stringify(fresh).slice(0,120));ok('«Начать заново» оставляет VIP',vip(s)===day,s);await p.screenshot({path:'/tmp/shots/w2.png'});await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
