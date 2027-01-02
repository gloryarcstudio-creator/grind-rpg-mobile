// Победа над боссом новичком: какие сценки идут и кончаются ли они сами и по касанию. TAP=1 — касаться экрана.
const S=require('./shots.js');
(async()=>{const g=await S.start(390,844,'?test&fresh');
const say=async k=>{const s=await g.state();console.log(k,JSON.stringify({x:s.x,y:s.y,hp:s.hp,scene:s.scene,talk:s.talk,window:s.window,unbox:s.unbox,feast:s.feast,quest:s.quest,dead:s.dead}));return s;};
await g.step(30);await say('старт');
await g.p.evaluate(()=>{game.ex.Press('fight');});await g.step(60);await say('после окна');
await g.p.evaluate(()=>{game.ex.Debug('go',2,27);});await g.step(20);await say('у босса');
await g.p.evaluate(()=>{game.ex.Debug('kill:bear',0,0);});await g.step(5);
for(let i=0;i<60;i++){await g.step(30);if(process.env.TAP)await g.p.evaluate(()=>{game.ex.Draw();game.ex.Press('tour');});const s=await say((i+1)*.5+'с');if(!s.scene&&i>50)break;}
await g.shot('y419s_0');await g.end();})().catch(e=>{console.log('FAIL',String(e.stack).slice(0,600));process.exit(1)});
