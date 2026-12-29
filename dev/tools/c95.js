// Герои в ряд вблизи. node c95.js ИМЯ кто,кто [клип:секунда] ; виды: перед, зад, бок, крупно
const S=require('./shots.js');const E=process.env;(async()=>{const[,,name='h',who='iskra,lisa,veresk,grom',clip='Idle:0.4']=process.argv;const T=who.split(',');
const g=await S.start(+E.W||900,+E.H||620);const stage=s=>g.p.evaluate(s=>game.ex.Stage(s),s);const press=async n=>{await g.p.evaluate(()=>game.ex.Draw());return g.p.evaluate(n=>game.ex.Press(n),n);};
await g.step(30);await g.dbg('heard',99);await g.dbg('quality',+(E.Q||2));await g.dbg('gates',9);await g.dbg('slots',5);await g.dbg('stat',0,9e8);for(const h of T)await g.dbg('hero:'+h,+E.COPIES||9);for(const x of(E.GEAR||'').split(',').filter(Boolean))await g.dbg('gear:'+x);
if(E.MOOD)await g.dbg('circle',+E.MOOD);await g.dbg('team:'+T.join(','),0);
for(let i=0;i<12;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.window)await press('close');else if(s.talk>=0)await press('skip');await g.step(6);}
const X=+(E.X||0),Y=+(E.Y||-3.5);await g.dbg('go',X,Y);await g.step(20);
const[c,t]=clip.split(':');const views=(E.VIEWS||'front,back,side,face').split(',');const gap=+E.GAP||1.15;let k=0;
for(const v of views){const face=v==='back'?0:v==='side'?250:v==='q'?215:180;for(let i=0;i<T.length;i++)await stage(['actor',T[i],c,t,X+(i-(T.length-1)/2)*gap,Y,face,1].join(':'));await stage('hide:pet');await stage('hide:rest:none');
const close=v==='face'||v==='nape';const f2=v==='nape'?0:null;if(f2!==null)for(let i=0;i<T.length;i++)await stage(['actor',T[i],c,t,X+(i-(T.length-1)/2)*gap,Y,f2,1].join(':'));
await stage(['cam',0,close?6:10,close?+E.ND||4.2:+E.FD||6.4,X,close?+E.HY||1.5:.98,Y,close?26:26,0,1].join(':'));
await g.p.evaluate(()=>{game.ex.Draw();const w=game.world;for(const id of['ui','hud']){const e=document.getElementById(id);if(e)e.style.display='none';}w.gl.render(w.scene,w.camera);});
const d=await g.p.evaluate(()=>{const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.9);});require('fs').writeFileSync('/tmp/shots/'+name+'_'+v+'.jpg',Buffer.from(d.split(',')[1],'base64'));console.log(name+'_'+v);}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,800));process.exit(1)});
