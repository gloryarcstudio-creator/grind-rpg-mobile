// Звук. Браузер разрешает его только после первого касания, поэтому кольца (музыка и фон) ждут его в списке want.
export function Sound(){
 const files=new Map(),plain=new Map(),busy=new Map(),want=new Map(),live=new Map(),anchors=new Map();let ctx=null,out=null;
 const decode=name=>{const f=files.get(name);if(!f)return Promise.resolve(null);if(plain.has(name))return Promise.resolve(plain.get(name));
  if(!busy.has(name))busy.set(name,ctx.decodeAudioData(f.bytes.slice().buffer).then(b=>{busy.delete(name);plain.set(name,b);return b;},()=>{busy.delete(name);return null;}));return busy.get(name);};
 const play=(id,w,buf)=>{const f=files.get(w.name),s=ctx.createBufferSource(),g=ctx.createGain();s.buffer=buf;s.playbackRate.value=w.pitch;g.gain.value=w.volume;s.connect(g);
  let end=g;if(w.pan&&ctx.createStereoPanner){end=ctx.createStereoPanner();end.pan.value=w.pan;g.connect(end);}end.connect(out);
  if(!w.loop){s.start();return;}
  s.loop=true;s.loopStart=f.pad;s.loopEnd=f.pad+f.length;
  // Дорожки с одинаковым временем начала держатся вместе, даже если вторая разжалась позже
  const now=ctx.currentTime+.04;let a=anchors.get(w.at);if(a===undefined||!w.at){a=now;if(w.at){if(anchors.size>8)anchors.clear();anchors.set(w.at,a);}}
  s.start(now,f.pad+(now-a)%f.length);live.set(id,{s,g});};
 const start=id=>{const w=want.get(id);if(!ctx||!w)return;decode(w.name).then(b=>{if(b&&want.get(id)===w&&!live.has(id))play(id,w,b);});};
 const stop=id=>{const l=live.get(id);if(!l)return;live.delete(id);try{l.s.stop();}catch{}l.g.disconnect();};
 return{
  get ctx(){return ctx;},get out(){return out;},want,live,files,
  load(each){fetch('art/sound.wasm').then(r=>r.arrayBuffer()).then(b=>WebAssembly.compile(b)).then(m=>{const b=WebAssembly.Module.customSections(m,'sound')[0],d=new DataView(b),t=new TextDecoder();let o=0;
   while(o<b.byteLength){const n=d.getUint8(o),name=t.decode(new Uint8Array(b,o+1,n));o+=1+n;const pad=d.getFloat32(o,true),length=d.getFloat32(o+4,true),size=d.getUint32(o+8,true);files.set(name,{pad,length,bytes:new Uint8Array(b,o+12,size)});o+=12+size;each(name);}
   if(ctx)this.warm();}).catch(e=>console.warn('звук не загрузился',e));},
  async warm(){for(const n of files.keys())if(n.includes('/Sfx/'))await decode(n);},
  wake(){if(!ctx){try{ctx=new(self.AudioContext||self.webkitAudioContext)();}catch{return;}out=ctx.createGain();const top=ctx.createDynamicsCompressor();top.threshold.value=-3;top.knee.value=3;top.ratio.value=20;top.attack.value=.002;top.release.value=.12;out.connect(top);top.connect(ctx.destination);this.warm();for(const id of want.keys())start(id);}if(ctx.state!=='running')ctx.resume();},
  sleep(on){if(ctx)on?ctx.suspend():ctx.resume();},
  voice(id,name,loop,volume,pan,pitch,at){if(!loop){if(!ctx||ctx.state!=='running')return;const b=plain.get(name);if(b)play(id,{name,loop,volume,pan,pitch},b);return;}
   stop(id);want.set(id,{name,loop,volume,pan,pitch,at});start(id);},
  gain(id,v){const w=want.get(id),l=live.get(id);if(w)w.volume=v;if(l)l.g.gain.setTargetAtTime(v,ctx.currentTime,.03);},
  hush(id){const w=want.get(id);want.delete(id);stop(id);if(w&&w.name.includes('/Music/')&&![...want.values()].some(x=>x.name===w.name))plain.delete(w.name);}};
}
