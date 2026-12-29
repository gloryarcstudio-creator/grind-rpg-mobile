// Игра бота от сохранения глазами игрока: кадр каждые N секунд. Сборка PILOT=1: SAVE=… WEB=… node c179.js ИМЯ СЕКУНД ШАГ
const S=require('./shots.js');const[,,N='run',T='60',E='6']=process.argv;
(async()=>{const g=await S.start(390,844,'?test');const p=g.p;const press=k=>p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);
const clear=async()=>{for(let i=0;i<10;i++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');}else if(s.talk>=0)await press('talk');else if(s.scene)await press('tour');else if(s.unbox){await press('unbox');await press('unbox done');}else if(s.feast)await press('feast');else if(s.dead)await press('rise');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(50);await clear();let i=0;for(let t=0;t<+T;t+=+E){await p.evaluate(s=>game.ex.Play(s),+E);await g.step(2);await g.shot(N+'_'+String(i++).padStart(2,'0'));await clear();}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
