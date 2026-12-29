// Дорога мимо лагеря, который не по силам: SAVE=сохранение node c141.js ИМЯ X Y [СКОЛЬКО_ВОЛКОВ_УБРАТЬ] → мир с дорожкой и карта с пунктиром
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t141',X='-19.4',Y='15.1',K='3']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<30;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.window==='welcome')await press('fight');else if(s.window)await press('close');else break;await g.step(12);}};
await g.step(40);await clear();await g.dbg('heard',99);await g.dbg('go',+X,+Y);await g.step(10);for(let i=0;i<+K;i++){await g.dbg('go',+X,+Y);await g.dbg(E.KILL||'kill:near');await g.step(4);}if(E.HUSH)await g.dbg('hush',+E.HUSH);await g.dbg('unfog');await g.step(120);await clear();await g.step(30);await g.shot(N+'_w');
await press('map');await g.step(60);await g.shot(N+'_m');const s=await g.state();console.log(JSON.stringify(s).slice(0,400));
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
