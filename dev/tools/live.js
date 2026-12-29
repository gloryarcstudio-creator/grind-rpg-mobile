(async()=>{const g=await require('./shots.js').start(390,844,'#debug');const p=g.p;await p.waitForTimeout(600);const st=()=>p.evaluate('state()');
await p.mouse.move(195,600);await p.mouse.down();for(const[x,y,t]of[[240,540,5000],[185,600,6000]]){await p.mouse.move(x,y,{steps:3});await p.waitForTimeout(t);}await p.mouse.up();await p.waitForTimeout(3000);
console.log(await st());const s=await p.evaluate(()=>localStorage.getItem('ember.save'));console.log(s&&s.slice(0,190));
await p.reload();await require('./shots.js').ready(p);console.log(await st());await p.waitForTimeout(900);console.log(await st());await p.screenshot({path:'/tmp/shots/l2.png'});
await p.setViewportSize({width:1200,height:760});await p.waitForTimeout(900);await p.screenshot({path:'/tmp/shots/l3.png'});await p.setViewportSize({width:320,height:568});await p.waitForTimeout(900);await p.screenshot({path:'/tmp/shots/l1.png'});await g.end();})();
