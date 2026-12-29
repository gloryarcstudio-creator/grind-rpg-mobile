(async()=>{const S=require('./shots.js');const g=await S.start(390,844,'#debug');const p=g.p;
await p.waitForTimeout(3000);await p.reload();await S.ready(p);
for(let i=0;i<4;i++){await p.screenshot({path:`/tmp/shots/b${i}.png`,clip:{x:120,y:340,width:180,height:80}});console.log(i,await p.evaluate('state()'));await p.waitForTimeout(500);}
await g.end();})();
