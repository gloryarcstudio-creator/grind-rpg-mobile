const S=require('./shots.js');(async()=>{const N=process.argv[2],save=process.argv[3];const g=await S.start(390,844),p=g.p;await g.step(+process.argv[4]||60);await g.shot(N+'_w');
const press=async n=>{await p.evaluate(()=>game.ex.Draw());return p.evaluate(n=>game.ex.Press(n),n);};
if(process.argv[5]){for(const c of process.argv[5].split(';')){if(c[0]=='!'){await press(c.slice(1));}else{const a=c.split('=');await g.dbg(a[0],...a.slice(1).map(Number));}await g.step(40);}await g.shot(N+'_x');}
await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,300));process.exit(1)});
