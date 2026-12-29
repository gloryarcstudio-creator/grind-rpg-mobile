// день по местному времени: node day.js <часовой пояс>. Сохранение, полночь, новый день после перезагрузки
const S=require('./shots.js');const{chromium}=require('/opt/node-tools/node_modules/playwright');const tz=process.argv[2];
(async()=>{const o=chromium.launch.bind(chromium);chromium.launch=async a=>{const b=await o(a);const n=b.newPage.bind(b);b.newPage=q=>n({...q,timezoneId:tz});return b;};
const g=await S.start(390,844,'?test');const p=g.p;const now=()=>p.evaluate(()=>{const d=new Date();return{local:d.toLocaleString('ru'),day:Math.round(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/864e5)}});
await g.step(40);let s=await g.state(),n=await now();console.log(tz,n.local,'день игры',s.day,s.day===n.day?'OK':'FAIL ждали '+n.day);
// убить всё рядом, исчерпать запас, перевести часы на полночь
await g.dbg('go',5,3);await g.step(5);await g.dbg('spend',9,0);await g.dbg('kill:near',9);await g.step(1500);
const alive=()=>p.evaluate(()=>JSON.parse(game.ex.State()).alive);const a0=await alive();
const left=await p.evaluate(()=>{const d=new Date(),m=new Date(d);m.setHours(24,0,0,0);return m-d;});
await p.evaluate(ms=>{const N=Date.now,D=Date;const shift=ms+2000;Date.now=()=>N()+shift;self.Date=class extends D{constructor(...a){if(a.length)super(...a);else super(N()+shift);}static now(){return N()+shift;}};},left);
await g.step(60);await g.dbg('go',0,-10);await g.step(60);s=await g.state();const a1=await alive();console.log('после полуночи: день',s.day,s.day===n.day+1?'OK':'FAIL','живых было',a0,'стало',a1,a1>a0?'OK':'FAIL');
await g.shot('day');await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
