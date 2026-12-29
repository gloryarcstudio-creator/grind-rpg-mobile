// Сколько игрок ждёт и нажимает после победы над боссом: node c158.js ИМЯ БОСС [СЕКУНД] → лента событий и снимок каждой остановки /tmp/shots/ИМЯ_N.jpg. Каждую остановку закрывает через WAIT секунд (1,2)
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t158',id='bear',SEC='60']=process.argv;const g=await S.start(+E.W||430,+E.H||932),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const key=s=>s.talk>=0?'talk':s.scene?'scene':s.unbox?'unbox':s.feast?'feast':s.window||'';
const ways={talk:['talk'],scene:['tour'],unbox:['unbox','unbox done'],feast:['feast'],spoils:['onward'],welcome:['fight']};
const shut=async k=>{for(const n of[...(ways[k]||[]),'onward','close','titan done','feast','tour','skip'])if(await press(n))return n;return '';};
await g.step(60);for(let i=0;i<30;i++){const k=key(await g.state());if(!k)break;await shut(k);await g.step(6);}
const ids=['bear','golem','frost','king','dragon','necro'],k=ids.indexOf(id);if(k)await g.dbg('gates',k,34);await g.dbg('stat',0,9e6);await g.dbg('stat',6,-3);
for(let i=0;i<20;i++){const k=key(await g.state());if(!k)break;await shut(k);await g.step(6);}
const e=JSON.parse(await p.evaluate(id=>game.ex.Where(id),id));await g.dbg('go',e.x,e.y-4);
for(let i=0;i<60;i++){const s=await g.state(),k=key(s);if(s.duel===id&&!k)break;if(k)await shut(k);await g.step(6);}
await g.step(30);await g.dbg('kill:'+id);let t=0,n=0,taps=0,held=0,free=0,was='',line=[];
while(t<+SEC){await g.step(3);t+=.1;const s=await g.state(),k=key(s);if(k)held+=.1;else free+=.1;const now=k+(k?'':s.window);
 if(k&&k!==was){line.push(t.toFixed(1)+' '+k);await g.step(24);t+=.8;held+=.8;await g.shot(N+'_'+String(n++).padStart(2,'0'));await g.step(12);t+=.4;held+=.4;const by=await shut(k);taps++;line.push('  нажато '+by+' в '+t.toFixed(1));was='';await g.step(3);t+=.1;continue;}
 was=now;if(!k&&Math.round(t*10)%30===0&&n<40)await g.shot(N+'_'+String(n++).padStart(2,'0'));}
console.log(id,'нажатий',taps,'занято',held.toFixed(1),'с, свободно',free.toFixed(1),'с\n'+line.join('\n'));await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
