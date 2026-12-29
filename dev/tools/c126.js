// Как бежит отряд, игровая камера: node c126.js ИМЯ [КАДРОВ] [ШАГ] → /tmp/shots/ИМЯ_КАДР.jpg. TEAM=a,b,c, LEAD=герой, ON=босс — на его пустой арене, AT=dx,dy от неё, NEAR=8 вблизи без панелей, DIR=x,y куда, SLOW=.4 шагом, FOES=a,b,c — кто гонится следом (FAR — с какого расстояния, SLOW=0 — отряд ждёт)
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='t126',F='8',ST='3']=process.argv;const g=await S.start(+E.W||430,+E.H||860),p=g.p;
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
const clear=async()=>{for(let i=0;i<14;i++){const s=await g.state();if(s.feast)await press('feast');else if(s.unbox)await press('unbox done');else if(s.talk>=0)await press('skip');else if(s.scene)await press('tour');else if(s.window)await press('close');else break;await g.step(6);}};
await g.step(20);await g.dbg('gates',9);await g.dbg('slots',5);await clear();await g.dbg('heard',99);
const T=(E.TEAM||'lisa,veresk,grom,sever').split(',');for(const h of T)await g.dbg('hero:'+h,1);await g.dbg('team:'+T.join(','),9);await g.dbg('stat',0,9e6);await g.dbg('hush',1);await clear();
const at=(E.AT||'0,0').split(',').map(Number),w=JSON.parse(await p.evaluate(id=>game.ex.Where(id),E.ON||'frost'));await g.dbg('gone:'+(E.ON||'frost'),1);at[0]+=w.x;at[1]+=w.y;const d=(E.DIR||'0,-1').split(',').map(Number),k=+(E.SLOW??1);await g.dbg('go',at[0],at[1]);await g.dbg('hush',1);await g.dbg('calm',1);await clear();await g.step(20);
const fo=(E.FOES||'').split(',').filter(Boolean);for(let i=0;i<fo.length;i++){const o=(i-(fo.length-1)/2)*2.1;await g.dbg('bring:'+fo[i],-d[0]*(E.FAR||2.6)-d[1]*o,-d[1]*(E.FAR||2.6)+d[0]*o);}if(fo.length)await g.dbg('stout',9e8,8);
await g.axis(d[0]*k,d[1]*k);await g.step(+E.WAIT||24);for(let i=0;i<+F;i++){await g.step(+ST);if(!E.NEAR){await g.shot(N+'_'+i);continue;}
const q=await g.state();await p.evaluate(s=>game.ex.Stage(s),['cam',+E.YAW||0,+E.PITCH||42,+E.NEAR,q.x-d[0]*(E.BACK||1),.8,q.y-d[1]*(E.BACK||1),40,0,1].join(':'));
const u=await p.evaluate(()=>{game.ex.Draw();const w=game.world;w.gl.render(w.scene,w.camera);return document.getElementById('gl').toDataURL('image/jpeg',.92);});require('fs').writeFileSync(`/tmp/shots/${N}_${i}.jpg`,Buffer.from(u.split(',')[1],'base64'));}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,600));process.exit(1)});
