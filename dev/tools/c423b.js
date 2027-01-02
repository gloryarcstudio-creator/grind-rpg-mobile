// Подъём в Башню через окно: окно, подъём, победа, окно наверху, выход. node c423b.js ИМЯ → ИМЯ_0..4.jpg и состояние в журнале
const S=require('./shots.js'),fs=require('fs');(async()=>{const E=process.env,[,,N]=process.argv;const g=await S.start(720,1558,'?test',{save:fs.readFileSync(E.SAVE||'saves/necro.txt','utf8')}),p=g.p;await g.step(20);
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};const say=async w=>{const s=await g.state();console.log(w,JSON.stringify({window:s.window,x:s.x,y:s.y,tower:s.tower,floor:s.floor,feast:s.feast,dead:s.dead}));};
for(let k=0;k<12;k++){const s=await g.state();if(s.window==='welcome'){await g.step(50);await press('fight');await g.step(50);}else if(s.feast)await press('feast');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');else break;await g.step(8);}
await g.dbg('floor',2);await g.dbg('stat',0,9e9);await g.dbg('hp',9e9);await g.dbg('go',-12.5,-7.4);await g.step(40);await say('окно');await g.shot(N+'_0');
console.log('подъём',await press('climb'));await g.step(90);await say('наверху');await g.shot(N+'_1');
for(const w of['bear','wolf','wolf','wolf'])await g.dbg('kill:'+w,0);await g.step(150);await say('победа');await g.shot(N+'_2');
for(let k=0;k<6;k++){const s=await g.state();if(s.window==='tower')break;if(s.window)console.log(s.window,await press('close'));else console.log('floor out',await press('floor out'));await g.step(20);}
await say('окно наверху');await g.step(30);await g.shot(N+'_3');console.log('выход',await press('leave'));await g.step(70);await say('внизу');await g.shot(N+'_4');await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,400));process.exit(1)});
