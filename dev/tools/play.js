// Проигрывает игру с нуля автоматом и снимает экран, как видит игрок. Нужна сборка PILOT=1 WebPreview/build.sh.
// NEWBIE=1 — идёт только за стрелкой задания, как новичок.
// WEB=/tmp/pilot/wwwroot node play.js минут шаг_секунд [имя]
const S=require('./shots.js');const mins=+process.argv[2]||5,every=+process.argv[3]||20,name=process.argv[4]||'pl';
(async()=>{const g=await S.start(390,844,process.env.SAVE?'?test':'?test&fresh');if(process.env.NEWBIE)await g.p.evaluate(()=>game.ex.Newbie(true));let t=0,next=+process.env.FROM||0,team=150,n=0,seen={},wall=Date.now(),last='';const lim=(+process.env.WALL||100)*1000;const C=process.env.CLASH?require('./clash.js'):null;if(C)await C.on(g.p); // CLASH=1: без картинок, зато список надписей, которые налезают друг на друга
const tap=async k=>{const r=await g.p.evaluate(k=>{game.ex.Draw();return game.ex.Press(k);},k);await g.step(3);t+=.1;return r;};
const cut=async why=>{if(C)return;if(t<(+process.env.FROM||0))return;const f=name+'_'+String(n++).padStart(2,'0');await g.shot(f);console.log(f,(t/60).toFixed(1)+'м',why);};
while(t<mins*60&&Date.now()-wall<lim){const s=await g.state();

 if(s.dead){if(!seen.dead){seen.dead=1;await g.step(60);t+=2;await cut('поражение');}else{await g.step(36);t+=1.2;}await tap('rise');await g.step(12);t+=.4;continue;}
 const key=s.talk>=0?'talk':s.window==='spoils'?'spoils':s.scene?'scene':s.unbox?'unbox':s.feast?'feast':s.window||'';
  if(await g.p.evaluate(()=>{game.ex.Draw();return game.ex.Has('titan done');})){if(!seen.wake){seen.wake=1;await g.step(110);await cut('Титан проснулся');}await tap('titan done');await g.step(12);t+=.4;continue;}
 if(key){if(!seen[key+s.quest]&&t>=(+process.env.FROM||0)){seen[key+s.quest]=1;await g.step(14);t+=.5;await cut('окно '+key);}
  if(s.window==='welcome'){await g.step(50);await tap('fight');await g.step(50);}else if(key==='talk')await tap('talk');else if(key==='spoils')await tap('onward');else if(key==='scene')await tap('tour');else if(key==='unbox'){await tap('unbox');await tap('unbox done');}else if(key==='feast')await tap('feast');else await tap('close');await g.step(12);t+=.4;continue;}
 if(t>=next){next+=every;await cut(last+` hp ${s.hp}/${s.max} побед ${s.kills} задание ${s.quest} отряд ${s.team}`);}
 last=await g.p.evaluate(n=>game.ex.Play(n),Math.max(.1,Math.min(C?.5:5,next-t)));t+=parseFloat(last);
 // свободные кристаллы и бесплатные наборы тратим, как обычный игрок, раз в две минуты собираем лучший отряд
 if(s.gems>=50&&s.window===''&&await tap('shop')){for(const k of['kit 2 0','kit 0 0','kit 1 0'])await tap(k);await tap('tab 1');for(let k=0;k<4;k++)await tap('chest 0');await g.step(6);}
 else if(t>=team){team=t+120;if(await tap('squad')){await tap('best');if(t>every)await cut('отряд');await tap('close');}}
}
if(C)await C.tell(g.p);console.log('всего',(t/60).toFixed(1)+'м игры за',((Date.now()-wall)/1000).toFixed(0)+'с',JSON.stringify(await g.state()).slice(0,260));await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
