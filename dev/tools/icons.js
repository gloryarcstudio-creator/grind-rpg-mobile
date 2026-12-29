// Служебные картинки одним цветом: хвост ленты, блик, точка, сияние, кольцо, круг стика, затемнение краёв. Все остальные значки рисует art/signs.py. node icons.js ПАПКА [имена через запятую]
const {chromium}=require('/opt/node-tools/node_modules/playwright');const fs=require('fs');
const out=process.argv[2];
const I={
tail:`<path fill="#fff" d="M0 0H128V128H0L34 64Z"/><path fill="#fff" opacity=".3" d="M0 0H128V10H5Z"/><path fill="#7a7a7a" d="M84 100H128V128Z"/>`,
twinkle:`<path fill="#fff" d="M64 4C68 46 82 60 124 64 82 68 68 82 64 124 60 82 46 68 4 64 46 60 60 46 64 4Z"/>`,
dot:`<circle cx="64" cy="64" r="62" fill="#1b2430"/><circle cx="64" cy="64" r="44" fill="#fff"/>`,
glow:`<defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><rect width="128" height="128" fill="url(#g)"/>`,
ring:`<circle cx="64" cy="64" r="48" fill="none" stroke="#fff" stroke-width="26"/>`,
joy:`<circle cx="64" cy="64" r="60" fill="#fff" fill-opacity=".22"/><circle cx="64" cy="64" r="59" fill="none" stroke="#fff" stroke-width="4"/>`,
vignette:`<defs><radialGradient id="g"><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></radialGradient></defs><rect width="128" height="128" fill="url(#g)"/>`,
};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:128,height:128}});fs.mkdirSync(out,{recursive:true});const only=process.argv[3]&&process.argv[3].split(',');
for(const n of only||Object.keys(I)){await p.setContent(`<body style="margin:0"><svg width="128" height="128" viewBox="0 0 128 128" style="display:block;overflow:hidden">${I[n]}</svg>`);await p.screenshot({path:`${out}/${n}.png`,omitBackground:true});}
await b.close();})();
