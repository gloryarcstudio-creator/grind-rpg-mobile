// язык и мелочи телефона: node c32.js СЦЕНА (a настройки, кнопка «Назад», выход; t разговор, баннеры, заставки; s маленький экран; r язык помнится после перезапуска)
const S=require('./shots.js');(async()=>{const q=process.argv[2]||'a',small=q==='s';
const ok=(n,c,x)=>console.log(c?'OK  ':'FAIL',n,x===undefined?'':x);
if(q==='r'){const g=await S.start(390,844,'#debug'),p=g.p;const seen=()=>p.evaluate(()=>[localStorage.getItem('ember.lang'),localStorage.getItem('ember.save'),JSON.parse(state())]);
 const press=n=>p.evaluate(n=>self.press(n),n);await p.waitForTimeout(1500);await press('settings');await p.waitForTimeout(400);ok('кнопка языка',await press('language'));await p.waitForTimeout(2500);let[l,s,a]=await seen();ok('язык записан',l==='en',l);ok('игра записана',/^v=2/.test(s),s&&s.slice(0,40));await p.screenshot({path:'/tmp/shots/i_r0.png'});
 await p.reload();await S.ready(p);await p.waitForTimeout(2500);[l,s,a]=await seen();ok('после перезапуска тот же',l==='en',l);await p.screenshot({path:'/tmp/shots/i_r1.png'});await g.end();return;}
const g=await S.start(small?360:390,small?640:844);const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());const r=await g.p.evaluate(n=>game.ex.Press(n),n);if(r===false)console.log('нет кнопки',n);await g.step(2);return r;};
const back=async n=>{await g.p.evaluate(()=>game.ex.Back());await g.step(n||2);};
if(q==='a'){await g.step(30);await press('settings');await g.step(4);await g.shot('i_a0');await press('buzz');await press('privacy');await g.step(12);await g.shot('i_a1');await back();await g.step(4);await g.shot('i_a2');await back(6);await g.shot('i_a3');await press('stay');await g.step(4);await g.shot('i_a4');
 await g.dbg('gems',9000);await press('shop');await press('tab 1');await press('buy 0')||await press('chest 0');for(let i=0;i<6;i++){await g.step(20);await back();}await g.step(4);await g.shot('i_a5');await back(4);await g.shot('i_a6');}
if(q==='t'){await g.step(20);await g.dbg('go',1.2,.2);await g.step(30);await g.shot('i_t0');await g.step(40);await g.shot('i_t1');await back(6);await g.shot('i_t2');await g.dbg('go',4,20);for(let i=3;i<9;i++){await g.step(24);await g.shot('i_t'+i);}}
if(small){await g.step(20);for(const w of['settings','shop','squad','gear','map','vip']){await press(w);await g.step(4);await g.shot('i_s_'+w);await back();}await back(4);await g.shot('i_s_quit');}
await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
