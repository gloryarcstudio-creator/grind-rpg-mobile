// Гибель врагов в обычном кадре игры: node fall.js ИМЯ "враг,враг,враг;враг,враг,враг" [X,Y] → /tmp/shots/ИМЯ.jpg, строка на тройку.
// Q=0 слабая графика, TEAM=герои, SAVE, PORT, K=номера кадров (по 1/30 с после удара), DIE=1 умирают от ударов отряда, а не разом.
const S=require('./shots.js');(async()=>{const E=process.env,[,,N='fall',SETS='raider,bandit,wolf',AT='0,5']=process.argv,g=await S.start(720,900),[x,y]=AT.split(',').map(Number);
const K=(E.K||'1,3,5,7,10,14,20,28,40').split(',').map(Number),fs=require('fs'),rows=[];let s;
for(let k=0;k<14;k++){await g.step(6);s=await g.state();const p=n=>g.p.evaluate(n=>{game.ex.Draw();return game.ex.Press(n)},n);if(s.window==='welcome'){await g.step(40);await p('fight');await g.step(30);}else if(s.feast)await p('feast');else if(s.unbox)await p('unbox done');else if(s.talk>=0)await p('skip');else if(s.scene)await p('tour');else if(s.window)await p('close');else if(k>3)break;}
await g.dbg('quality',+(E.Q||2));await g.dbg('heard',99);await g.dbg('team:'+(E.TEAM||'lisa,iskra'),3);await g.dbg('stat',0,9e8);await g.dbg('hp',9e15);await g.dbg('go',x,y);await g.dbg('hush',12);await g.dbg('calm',1);await g.step(110);
const L=SETS.split(';');for(let r=0;r<L.length;r++){await g.dbg('hush',12);const v=L[r].split(','),at=[[-2.1,2.6],[.1,3.4],[2.2,2.6]];for(let i=0;i<v.length;i++)await g.dbg('bring:'+v[i],...at[i]);await g.dbg('stout',9e15,14);await g.step(+(E.WAIT||16));await g.dbg(E.DIE?'stout':'kill:near',E.DIE?1:8,E.DIE?14:0);let t=0;for(const k of K){await g.step(k-t);t=k;await g.shot(`${N}_${r}_${k}`);}await g.step(70);}
await g.end();require('child_process').execFileSync('python3',['-c',`
from PIL import Image
K=${JSON.stringify(K)};R=${L.length}
o=Image.new('RGB',(len(K)*300,R*260))
for r in range(R):
    for c,k in enumerate(K):
        im=Image.open(f'/tmp/shots/${N}_{r}_{k}.jpg');w,h=im.size;s=w*.8;o.paste(im.crop((int(w*.1),int(h*.16),int(w*.1+s),int(h*.16+s*260/300))).resize((300,260),3),(c*300,r*260))
o.save('/tmp/shots/${N}.jpg',quality=88);print(o.size)`],{stdio:'inherit'});process.exit(0)})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,400));process.exit(1)});
