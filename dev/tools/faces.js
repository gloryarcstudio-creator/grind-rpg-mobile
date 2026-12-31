// Где видны лица врагов и боссов: node faces.js ИМЯ b|t|d|s|r|w (r отметки возрождения, w где искать героя, b доска заказов, t башня, d полоса босса и разбор поражения, s добыча с босса). SAVE, PORT, WEB
// BY — где стоит босс (мороз 117, царь 160.5)
const S=require('./shots.js');(async()=>{const[,,N='faces',Q='btds',L='2']=process.argv,E=process.env,land=+L;const g=await S.start(+(E.W||390),+(E.H||844),'?test'),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());const r=await p.evaluate(n=>game.ex.Press(n),n);await g.step(2);return r;};
const clear=async()=>{for(let k=0;k<14;k++){const s=await g.state();if(s.window==='welcome'){await g.step(40);await press('fight');await g.step(20);}else if(s.feast)await press('feast');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else return;await g.step(6);}};
await g.step(30);await clear();await g.dbg('heard',99);await g.dbg('hush',12);
if(Q.includes('b')){await g.dbg('board',land,3);await g.step(30);await g.dbg('hush',12);await clear();await g.dbg('board',land,0);await g.step(20);await g.shot(N+'_b0');await press('close');await g.dbg('order',land*3,12);await g.step(8);await g.shot(N+'_b1');await clear();}
if(Q.includes('t')){await g.dbg('hush',12);await g.dbg('go',-9,-10);await g.step(8);await clear();await g.dbg('go',-12.5,-9.3);await g.step(30);await g.shot(N+'_t0');await clear();}
if(Q.includes('d')){const y=+(E.BY||29.5);await g.dbg('go',0,y-9);await g.step(10);await clear();await g.dbg('go',0,y-5);for(let i=0;i<6;i++){await g.step(20);await clear();}await g.shot(N+'_d0');await g.dbg('hp',1);for(let i=0;i<40;i++){await g.step(8);if((await g.state()).dead)break;}await g.step(+(E.LIE||110));await g.shot(N+'_d1');}
if(Q.includes('s')){await g.dbg('go',0,24.5);await g.step(20);await clear();await g.dbg('kill:bear');for(let i=0;i<30;i++){await g.step(10);const s=await g.state();if(s.window==='spoils')break;}await g.step(40);await g.shot(N+'_s0');}
if(Q.includes('r')){const[x,y]=(E.AT||'9,43').split(',').map(Number);await g.dbg('go',x,y);await g.step(10);await clear();for(let i=0;i<3;i++){await g.dbg('kill:near',14);await g.step(20);await clear();}await g.step(50);await clear();await g.step(10);await g.shot(N+'_r0');}
if(Q.includes('w')){await press('squad');await press('unit '+(E.WHO||'klyk'));await g.step(8);await press('join');await g.step(20);await g.shot(N+'_w0');}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
