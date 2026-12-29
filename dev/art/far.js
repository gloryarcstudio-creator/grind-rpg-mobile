// node far.js ПАПКА ЗЕМЛЯ… — снимает дали, собранные far.py: ПАПКА/N.bin в ПАПКА/N.png (цвет, глубина, свечение друг под другом)
const {chromium}=require('/opt/node-tools/node_modules/playwright'),fs=require('fs'),http=require('http'),path=require('path');const[,,dir,...lands]=process.argv;
const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0],f=u.startsWith('/far/')?path.join(dir,u.slice(5)):path.join(__dirname,u);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return;}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream'});r.end(d);});});
(async()=>{await new Promise(r=>srv.listen(0,r));const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();p.on('pageerror',e=>{console.log(e.message);process.exit(1);});p.on('console',m=>m.type()==='error'&&console.log(m.text().slice(0,400)));
await p.goto(`http://localhost:${srv.address().port}/far.html`);await p.waitForFunction('window.ready');
for(const n of lands){const o=JSON.parse(fs.readFileSync(path.join(dir,n+'.json')));const d=await p.evaluate(([n,w,h,o])=>far('/far/'+n+'.bin',w,h,o),[n,o.w,o.h,o]);fs.writeFileSync(path.join(dir,n+'.png'),Buffer.from(d.split(',')[1],'base64'));}
await b.close();srv.close();})();
