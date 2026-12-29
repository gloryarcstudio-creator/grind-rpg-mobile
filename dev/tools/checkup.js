// Проверка игры, которую игра проводит сама: node checkup.js [имя]. Снимает кадр каждого шага и печатает отчёт
const{start}=require('./shots');(async()=>{const n=process.argv[2]||'ck';const g=await start(+process.env.W||390,+process.env.H||844);
await g.step(30);await g.dbg('gems',77);await g.step(200);const was=await g.state();
await g.p.evaluate('game.ex.Draw();game.ex.Press("settings")');await g.step(4);await g.shot(n+'_set');console.log('кнопка',await g.p.evaluate('game.ex.Draw();game.ex.Press("checkup")'));
let i=0;for(;i<600;i++){await g.p.evaluate(()=>{game.ex.Real(1/30);for(let k=0;k<10&&!self.snap;k++){game.ex.Step(1/30);self.snap=game.ex.Snapshot();}});
 const s=await g.p.evaluate('const q=self.snap;self.snap=null;q');if(s){await g.shot(n+'_'+s.replace(/\D/g,''));}
 const st=await g.state();if(st.window&&await g.p.evaluate('game.ex.Draw();game.ex.Has("copy")'))break;}
await g.step(4);await g.shot(n+'_end');await g.p.evaluate('game.ex.Draw();game.ex.Press("copy")');console.log(await g.p.evaluate('self.copied'));
const now=await g.state();console.log('кристаллы до и после',was.gems,now.gems,'победы',was.kills,now.kills);await g.end();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
