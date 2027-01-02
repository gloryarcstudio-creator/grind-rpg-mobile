// Трёхмерная часть: повторяет шейдеры из Assets/Resources/Shaders на three.js.
import * as THREE from './three.module.min.js';
THREE.ColorManagement.enabled=false;
const ROOF=5; // выше этого теней на предметах почти нет
const everywhere=new THREE.Sphere(new THREE.Vector3(),1e5);
export function World(canvas){
const gl=new THREE.WebGLRenderer({canvas,antialias:true,stencil:true,powerPreference:'high-performance'});gl.outputColorSpace=THREE.LinearSRGBColorSpace;gl.shadowMap.enabled=true;gl.shadowMap.type=THREE.PCFSoftShadowMap;gl.setPixelRatio(1);
const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(30,1,5,80);
const sun=new THREE.DirectionalLight(0xffffff,1),sunDir=new THREE.Vector3(0,-1,0);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;scene.add(sun,sun.target);
// Лёгкие двойники для теней лежат в слое 1: его видит только проход теней
{const pass=gl.shadowMap.render;gl.shadowMap.render=(l,s,c)=>{c.layers.enable(1);pass.call(gl.shadowMap,l,s,c);c.layers.disable(1);};}
let shade=2;
// Карта теней накрывает только то, что видно на экране: от земли до крыш, не дальше прежней границы. Лишние предметы в неё не рисуются, а тени выходят чётче
const tilt=new THREE.Matrix4(),ray=new THREE.Vector3(),sideX=new THREE.Vector3(),sideY=new THREE.Vector3(),sideZ=new THREE.Vector3(),none=new THREE.Vector3();
function aim(k){
 const c=sun.shadow.camera,m=sun.shadow.mapSize,most=k[14]*.84;tilt.lookAt(ray.copy(sunDir).negate(),none,camera.up).extractBasis(sideX,sideY,sideZ);camera.updateMatrixWorld();
 let l=1e9,r=-1e9,b=1e9,t=-1e9;for(let i=0;i<8;i++){ray.set(i&1?1:-1,i&2?1:-1,.5).unproject(camera).sub(camera.position).normalize();const floor=k[11]+(i&4?ROOF:0),deep=ray.y<-1e-3?(floor-camera.position.y)/ray.y:1e9;ray.multiplyScalar(Math.max(0,Math.min(deep,k[14]))).add(camera.position);const x=ray.dot(sideX),y=ray.dot(sideY);l=Math.min(l,x);r=Math.max(r,x);b=Math.min(b,y);t=Math.max(t,y);}
 // Размер меняется ступенями, а середина стоит на сетке точек: на ходу края теней не дрожат
 const w=Math.min(most,Math.ceil(r-l+.6)),h=Math.min(most,Math.ceil(t-b+.6)),dx=w/m.x,dy=h/m.y,x=Math.round((l+r)/2/dx)*dx,y=Math.round((b+t)/2/dy)*dy;
 c.left=-w/2;c.right=w/2;c.top=h/2;c.bottom=-h/2;c.near=1;c.far=80;c.updateProjectionMatrix();sun.shadow.radius=Math.max(1,.0155*m.x/w);
 ray.set(k[10],k[11],k[12]);sun.target.position.copy(sideX).multiplyScalar(x).addScaledVector(sideY,y).addScaledVector(sideZ,ray.dot(sideZ));sun.position.copy(sun.target.position).addScaledVector(sunDir,-40);}
// 0 — без теней, 1 — простые, 2 — мягкие и подробные
function shadows(v){if(v===shade)return;shade=v;sun.castShadow=v>0;const n=v>1?2048:1024;if(sun.shadow.mapSize.x!==n){sun.shadow.mapSize.set(n,n);sun.shadow.map?.dispose();sun.shadow.map=null;}sun.shadow.normalBias=v>1?.03:.05;}
const v3=()=>({value:new THREE.Vector3()}),v4=()=>({value:new THREE.Vector4(0,0,0,0)});
// Общие значения: один объект на все материалы, поэтому меняются сразу везде
const G={uHole:v4(),uFire:v4(),uGap:{value:Array.from({length:10},()=>new THREE.Vector4())},uView:v4(),uFireC:v3(),uEdge:v4(),uOwn:v3(),uWind:v4(),uCloud:v4(),uSky:v3(),uSide:v3(),uLow:v3(),uSun:v3(),uL:v3(),uMap:{value:null},uDetail:{value:null},uAtlas:{value:null},uRect:v4(),uLines:{value:new THREE.Vector4(1000,1000,1000,1000)},uBendA:v4(),uBendB:v4(),uBendC:v4(),uBendD:v4(),uSoil:{value:null},uKind:{value:null},uLava:{value:null},uMatter:{value:null},uScar:{value:null},uGrain:{value:1},uFloor:v4(),uTread:{value:null},uRain:{value:0}};
const VERT=`
#if defined(SKIN)||defined(MATTER)
varying vec2 vU;
#endif
attribute vec4 color;varying vec4 vC;varying float vB;varying vec3 vN,vP;uniform vec4 uHole,uWind,uRect,uCloud,uTint,uFlash;uniform sampler2D uMap,uTread,uLava;
#ifdef HOLE
uniform vec4 uGap[10],uView;
#endif
#include <common>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
vec3 sway(vec3 w,float k){float a=uWind.x*1.7+w.x*.55-w.z*.4,g=sin(a)+.5*sin(a*2.3+w.y*1.5);return vec3(g,-abs(g)*.15,-g*.5)*(k*.075*uWind.y);}
vec3 flutter(vec3 w,float k){float b=uWind.x*4.6+dot(w,vec3(9.1,7.3,-8.7)),v=.55+.45*sin(uWind.x*1.1+w.x*.9-w.z*.7);return vec3(sin(b),sin(b*1.31+1.7)*.7,-cos(b*.87))*(k*k*.022*v*uWind.y);}
void main(){vC=color;
#if defined(SKIN)||defined(MATTER)
vU=uv;
#endif
#include <skinbase_vertex>
#include <beginnormal_vertex>
#include <skinnormal_vertex>
#include <begin_vertex>
#include <skinning_vertex>
#ifdef HOLE
if(uv.x<-.5){vec2 code=vec2(-uv.x-1.,uv.y),high=floor(code/vec2(4096.,256.));vec3 mid=vec3(high.x,high.y,code.x-high.x*4096.)/128.-16.;mid.z=-mid.z;float late=(code.y-high.y*256.)/255.;vec4 mw=modelMatrix*vec4(mid,1.),at=projectionMatrix*viewMatrix*mw;
float seen=1.;vec3 r=uHole.xyz-cameraPosition,t=mw.xyz-cameraPosition;float reach=length(r);r/=reach;
if(uWind.z>.5?mw.y>.12&&dot(t,r)<reach-uWind.z:mw.y>.15&&mw.z>uHole.z)seen=smoothstep(uHole.w*.62,uHole.w*1.12,length(t-r*dot(t,r)));
if(uView.z>0.&&mw.y>.15){vec2 spot=at.xy/max(at.w,.001)*.5+.5;float k=1.;for(int i=0;i<10;i++){vec2 to=spot-uGap[i].xy,q=to*vec2(uView.x/uView.y*1.3,1.)*uGap[i].z;k=min(k,dot(q,q)*.72+step(uGap[i].w*(1.-to.y*uView.z)-.3,at.w));}seen*=smoothstep(.55,1.,k);}
transformed=mix(mid,transformed,smoothstep(.08+.5*late,.42+.5*late,seen));vU=vec2(0.,-1.);}
#endif
vec4 worldPosition=modelMatrix*vec4(transformed,1.);vN=normalize(mat3(modelMatrix)*objectNormal);
#ifdef BLOOM
if(color.a<=.5){float late=color.a*2.1,up=1.-clamp(uTint.a*1.7-late*.7,0.,1.),down=clamp(uFlash.a*1.5-late*.5,0.,1.);up=1.-up*up*up;worldPosition.y-=1.35*length(modelMatrix[1].xyz)*(1.-up-.12*sin(up*3.14159)+down*down);}
#endif
#if !defined(SWAY)&&!defined(HOLE)&&!defined(COVER)&&!defined(BLOOM)&&!defined(GRASS)&&!defined(GROUND)&&!defined(WATER)
vB=0.;vec3 warm=abs(color.rgb-vec3(1.,.4588,.0824)),dead=abs(color.rgb-vec3(.1765,.7647,.6706));if(color.a>.9236&&color.a<.9706&&(max(warm.r,max(warm.g,warm.b))<.012||max(dead.r,max(dead.g,dead.b))<.012)){vB=1.;float rise=(.96863-color.a)*23.18;vec3 w=worldPosition.xyz;float t=uWind.x;worldPosition.xyz+=vec3(sin(t*7.3+w.y*9.+w.x*4.),.35*sin(t*9.1+w.x*7.),-cos(t*6.1-w.z*8.))*(rise*rise*.03);}
#endif
#ifdef SWAY
worldPosition.xyz+=sway(worldPosition.xyz,1.-color.a)+flutter(worldPosition.xyz,1.-color.a);
#endif
#ifdef GRASS
vec3 w=worldPosition.xyz;vec4 m=texture2D(uMap,(vec2(w.x,-w.z)-uRect.xy)*uRect.zw);float tip=1.-color.a,high=smoothstep(.12,.75,m.a);vec2 away=w.xz-uHole.xz;float near=clamp(1.-length(away)/.9,0.,1.),trod=texture2D(uTread,vec2(w.x,-w.z)/25.6).r*clamp(12.4-max(abs(away.x),abs(away.y)),0.,1.);
w.y=w.y*(.35+.65*high)*(1.-max(near*.6,trod*.74))-(high<.05?1.:0.);w.xz+=normalize(away+.001)*(near*tip*.22)+vec2(sin(w.x*5.1-w.z*3.7),-cos(w.x*4.3+w.z*5.9))*(trod*tip*.17);w+=sway(w,tip*1.15*(1.-trod*.8));float gust=smoothstep(.48,.72,texture2D(uLava,vec2(w.x,-w.z)*vec2(.034,.055)-uCloud.w*vec2(1.,.4)).b)*tip*(1.-trod);w+=vec3(.17,-.05,-.07)*gust;worldPosition.xyz=w;vN=vec3(0.,1.,0.);vC.rgb=mix(vec3(.57),vC.rgb,.32)*m.rgb*mix(vec3(1.72),vec3(1.86,1.83,1.5),tip*(1.-trod*.5))*(1.-trod*.16)*(1.+gust*.34);
#endif
vP=worldPosition.xyz;vec3 transformedNormal=normalMatrix*objectNormal;gl_Position=projectionMatrix*viewMatrix*worldPosition;
#include <shadowmap_vertex>
}`;
const FRAG=`
uniform sampler2D uLava;
#if defined(SKIN)||defined(MATTER)
varying vec2 vU;
#endif
#ifdef MATTER
uniform sampler2D uMatter;uniform float uGrain;uniform vec4 uFloor;uniform mat4 modelMatrix;
float drifts(float al,float ac){float w=ac*7.6+1.5*sin(al*1.7+ac*1.1)+.7*sin(al*4.6-ac*2.3);return smoothstep(.05,.75,.5+.5*sin(w))*.7+smoothstep(.1,.8,.5+.5*sin(w*2.6+1.9*sin(al*3.1)+1.3))*.3;}
vec3 snowy(vec3 p,vec3 n){float top=smoothstep(.35,.8,n.y);vec2 g=vec2(p.x,-p.z);float al=dot(g,vec2(.82,.57)),m=mix(drifts(al,p.y*1.7),drifts(al,dot(g,vec2(-.57,.82))),top);return mix(vec3(.78,.88,.99),vec3(1.02,1.01,1.),m)*mix(vec3(.84,.92,1.02),vec3(1.),top);}
vec3 mossy(vec3 p,vec3 n){vec3 w=abs(n);w*=w*w;w/=w.x+w.y+w.z+.001;vec3 g=vec3(p.xy,-p.z),q=g+.05*sin(g.yzx*9.),dx=dFdx(g),dy=dFdy(g);
vec3 big=textureGrad(uLava,q.zy*1.5,dx.zy*1.5,dy.zy*1.5).rgb*w.x+textureGrad(uLava,q.xz*1.5,dx.xz*1.5,dy.xz*1.5).rgb*w.y+textureGrad(uLava,q.xy*1.5,dx.xy*1.5,dy.xy*1.5).rgb*w.z,fine=textureGrad(uLava,q.zy*4.7,dx.zy*4.7,dy.zy*4.7).rgb*w.x+textureGrad(uLava,q.xz*4.7,dx.xz*4.7,dy.xz*4.7).rgb*w.y+textureGrad(uLava,q.xy*4.7,dx.xy*4.7,dy.xy*4.7).rgb*w.z;
float m=smoothstep(.02,.5,big.r)*.62+smoothstep(0.,.7,fine.r)*.38;return mix(vec3(.46,.60,.52),vec3(1.16,1.12,.92),m)*(.90+.22*big.g)*(.94+.12*fine.g);}
vec3 matter(vec3 p,vec3 n,vec2 code,vec3 raw){if(code.y<0.)return snowy(p,n);float moss=code.x<3.?smoothstep(.03,.10,raw.g-max(raw.r,raw.b)):0.;if(moss>.98)return mossy(p,n);float kind=floor(code.x)-1.,az=(fract(code.x)-.02)/.96*3.14159,el=((code.y-.01)/.98-.5)*3.14159;vec3 d=normalize(mat3(modelMatrix)*vec3(cos(az)*cos(el),sin(el),-sin(az)*cos(el)));vec3 e1=abs(d.y)>.95?vec3(1.,0.,0.):normalize(vec3(d.z,0.,-d.x)),e2=cross(d,e1),ac=e1,al=d;e1=normalize(cross(e2,d));float a=dot(n,e1),b=dot(n,e2),x=abs(a),y=abs(b);bool end=abs(dot(n,d))>.76;if(end){ac=e1;al=e2;}else if(min(x,y)>.414*max(x,y))ac=(e2*(a<0.?-1.:1.)-e1*(b<0.?-1.:1.))*.7071;else ac=x>y?e2:e1;
vec3 way=kind<1.5?vec3(.6,.6,1.):kind<2.5?vec3(1.25,.6,1.):kind<3.5?vec3(1.1,1.1,1.):kind<4.5?vec3(1.2):kind<5.5?vec3(1.1,1.1,.6):vec3(2.8,1.1,.9);vec4 mask=kind<1.5||kind>4.5&&kind<5.5?vec4(1.,0.,0.,0.):kind<2.5||kind>5.5?vec4(0.,1.,0.,0.):kind<3.5?vec4(0.,0.,1.,0.):vec4(0.,0.,0.,1.);if(end&&mask.g>0.){mask=vec4(0.,0.,0.,1.);way=vec3(2.,2.,1.3);}
vec3 px=dFdx(p),py=dFdy(p);float m=dot(textureGrad(uMatter,vec2(dot(p,ac),dot(p,al))*way.xy,vec2(dot(px,ac),dot(px,al))*way.xy,vec2(dot(py,ac),dot(py,al))*way.xy),mask);vec3 o=1.+(m*2.-1.)*way.z*vec3(1.08,1.,.84);return moss>.01?mix(o,mossy(p,n),moss):o;}
#endif
#ifdef SKIN
uniform sampler2D uSkin,uKit,uScar;
#elif defined(COVER)
uniform sampler2D uScar;
#endif
varying vec4 vC;varying float vB;varying vec3 vN,vP;uniform vec4 uHole,uFire,uRect,uTint,uFlash,uEdge;uniform vec3 uFireC,uOwn,uSky,uSide,uLow,uSun,uL;uniform sampler2D uMap,uDetail,uSoil,uKind,uTread;uniform vec4 uCloud;uniform vec4 uLines,uBendA,uBendB,uBendC,uBendD;uniform vec4 uWind,uGap[10],uView;uniform float uRain;float clamp01(float v){return clamp(v,0.,1.);}
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
float cloud(vec3 w){vec2 q=vec2(w.x,-w.z)*.021+uCloud.xy;return smoothstep(.45,.62,texture2D(uLava,q).b+(texture2D(uLava,q*2.7+.3).b-.44)*.28)*uCloud.z;}
vec3 flame(vec3 key,float rise,vec3 at,float face,out float body){vec2 p=vec2(dot(at,vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0])),dot(at,vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1])));float t=uWind.x,n=(texture2D(uLava,p*vec2(1.5,.7)-vec2(0.,t*.55)).b-.44)*1.25+(texture2D(uLava,p*vec2(3.4,1.5)+vec2(.3,-t*1.05)).b-.44)*.85;
body=face*(1.-.3*rise)+.25-.35*rise+n*(.75+.7*rise);vec3 deep=key*key*vec3(.92,.62,.5),core=min(sqrt(key)*1.16+vec3(0.,.07,.02),1.);vec3 c=mix(deep,key,smoothstep(.20,.56,body));c=mix(c,core,smoothstep(.58,.94,body));return mix(c,mix(core,vec3(1.),.5),smoothstep(1.04,1.34,body));}
float silk(vec3 n,vec3 view,float lock){vec3 t=normalize(vec3(0.,-1.,0.)+n*(n.y+.0001)+vec3(.001,0.,0.));float w=(lock-.5)*.5;vec3 a=normalize(t+n*(w+.10)),b=normalize(t+n*(w-.16));float x=dot(a,normalize(uL+view)),y=dot(b,normalize(view+vec3(0.,.55,0.)));return(pow(max(1.-x*x,.001),46.)*.75+pow(max(1.-y*y,.001),26.)*.34)*clamp(lock*1.9-.35,0.,1.4)*clamp(dot(n,view)*1.6,0.,1.);}
vec3 metal(vec3 own,vec3 n,vec3 view,float worn,float scar,out float spark){vec3 r=reflect(-view,n);float y=r.y+.10*sin(r.x*2.6+r.z*1.7)+clamp((worn-.5)*.3+scar*.5,-.2,.2),sky=smoothstep(-.06,.06,y),e=mix(.20+.34*smoothstep(-.9,-.1,y),.46+.92*exp(-pow((y-.21)/.17,2.))+.22*smoothstep(.72,1.,y),sky),h=max(dot(r,uL),0.),side=smoothstep(.72,.95,abs(r.x)*.92+r.y*.25);e+=side*.55+.3*pow(1.-clamp(dot(n,view),0.,1.),3.);float lamp=dot(n,normalize(view+uL*.35+vec3(0.,.55,0.)))+scar*.07;e*=(.84+.32*worn)*(1.+scar*.9);e=e*.9+.42*smoothstep(.86,.985,lamp)+.5*smoothstep(.97,.999,lamp);e-=.45*max(e-1.,0.);spark=(pow(h,70.)*1.25+pow(h,9.)*.26)*(.6+.8*worn);float top=max(own.r,max(own.g,own.b)),low=min(own.r,min(own.g,own.b));own*=1.+.42*(1.-low/max(top,.02))*(1.-top*.6);return own*mix(own*.45+vec3(.02),vec3(1.16),clamp(e*1.02,0.,1.))*(.30+.86*e)+vec3(top*.30)*max(e-.8,0.);}
vec3 fire(vec3 n){vec3 t=uFire.xyz-vP;float d=length(t),a=clamp(1.-d/max(uFire.w,.01),0.,1.);return uFireC*a*a*(.35+.65*clamp(dot(n,t/max(d,.01)),0.,1.));}
vec3 gold(vec3 own,float h,float made,vec3 n,vec3 v,vec3 at,float scar,out float glint,out float spark){
vec3 px=dFdx(at),py=dFdy(at),a=cross(py,n),b=cross(n,px);float det=dot(px,a);vec3 m=normalize(abs(det)*n-sign(det)*(dFdx(h)*a+dFdy(h)*b)*.0085+n*1e-7);
float lum=dot(own,vec3(.3,.55,.15)),t=clamp(lum*1.5,0.,1.);vec3 g=made==251.?vec3(.95,.87,.66):mix(mix(vec3(.60,.28,.05),vec3(.92,.55,.10),smoothstep(.03,.36,t)),vec3(1.,.70,.22),smoothstep(.45,1.,t));
vec3 c=metal(g*(.62+.76*h),m,v,clamp(h*1.1-.05,0.,1.),scar*.6,spark);float low_=clamp(.5-.5*reflect(-v,m).y,0.,1.);c+=g*vec3(1.,.55,.22)*(.16*low_*low_);
float run=fract(dot(at,vec3(.13,.22,-.09))-uWind.x*.33);glint=smoothstep(0.,.035,run)*(1.-smoothstep(.05,.11,run))*clamp(reflect(-v,n).y+.45,0.,1.)*(.35+1.3*h);return c;}
#if defined(SWAY)&&!defined(FIRM)||defined(HOLE)
#define LEAFY 1.
#else
#define LEAFY 0.
#endif
void main(){float cut=1.,bare=0.;
#if !defined(GROUND)&&!defined(GRASS)&&!defined(BLOOM)
#if defined(SWAY)&&!defined(FIRM)||defined(HOLE)
bool veils=vP.y>.15&&vP.z>uHole.z;
#else
bool veils=false;
#endif
#if defined(SWAY)||defined(HOLE)||defined(COVER)
float kept=0.;
#else
float kept=uWind.w;
#endif
float seen=1.;{vec3 r=uHole.xyz-cameraPosition,t=vP-cameraPosition;float reach=length(r);r/=reach;bare=LEAFY*step(.15,vP.y)*(1.-smoothstep(uHole.w*.7,uHole.w*1.5,length(t-r*dot(t,r))));
if(uWind.z>.5?vP.y>.12&&dot(t,r)<reach-uWind.z-kept:veils)seen=smoothstep(uHole.w*mix(.5,.62,LEAFY),uHole.w*mix(1.,1.12,LEAFY),length(t-r*dot(t,r)));}
#if defined(COVER)||defined(FIRM)||defined(HOLE)||defined(SWAY)
if(uView.z>0.&&vP.y>mix(.4,.15,LEAFY)){vec2 at=gl_FragCoord.xy/uView.xy;float deep=1./gl_FragCoord.w,k=1.;for(int i=0;i<10;i++){vec2 to=at-uGap[i].xy,q=to*vec2(uView.x/uView.y*1.3,1.)*uGap[i].z;k=min(k,dot(q,q)*mix(1.,.72,LEAFY)+step(uGap[i].w*(1.-to.y*uView.z)-.3,deep));}k=smoothstep(.55,1.,k);seen=LEAFY>.5?seen*k:min(seen,k);}
#endif
#ifdef HOLE
if(seen<.99&&vU.y>-.5){
#else
if(seen<.99){
#endif
vec3 w=vec3(vP.x,vP.y,-vP.z),a=abs(vN);vec2 q=a.y>max(a.x,a.z)?w.xz:a.x>a.z?w.zy:w.xy;vec3 s=textureLod(uLava,(q+w.yx*.17)*(.6+.3*LEAFY),1.).rgb;cut=seen-mix(.05+s.g*.72+(1.-smoothstep(0.,.3,s.r))*.1,.24+clamp((s.b-.2)*1.7,0.,1.)*.64,LEAFY);if(LEAFY>.5)cut=seen-.55-.45*(.24+clamp((s.b-.2)*1.7,0.,1.)*.64);if(cut<0.)discard;}
#endif
vec3 n=normalize(vN),c=vC.rgb,rim=vec3(0.);float glow=0.,clear=1.;
#ifdef GROUND
vec2 p=vec2(vP.x,-vP.z);vec3 wide=texture2D(uDetail,p*.061).rgb,fine=texture2D(uDetail,p*.21).rgb;float far=abs(p.x),n01=smoothstep(4.,14.,far),f01=smoothstep(14.,26.,far);vec4 land=vec4(p.y)-uLines-(p.x<0.?uBendA*n01+uBendB*f01:uBendC*n01+uBendD*f01);vec2 bend=(vec2(fine.g,land.z>0.&&land.w<0.?fine.b:fine.r)-.5)*.9+(wide.rb-.5)*.8,q=p+bend;vec4 m=texture2D(uMap,(q-uRect.xy)*uRect.zw);float snow=smoothstep(-2.,3.,land.x+(wide.b-.5)*8.),ash=smoothstep(-2.,3.,land.z+(wide.b-.5)*8.),melt=land.w+bend.y<-2.?ash*m.a:0.,green=m.a-melt,sand=smoothstep(-2.,3.,land.y+(wide.b-.5)*8.)*(1.-ash),dune=sand*(1.-green);snow*=(1.-sand)*(1.-ash);
vec3 k=vec3(green*(1.-snow),(1.-green)*(1.-snow)*(1.-dune*.75),snow+dune*.75);vec4 kind=texture2D(uKind,(q-uRect.xy)*uRect.zw);m.rgb=mix(vec3(.80,.88,.97),m.rgb*vC.rgb,vC.a);c=m.rgb*(1.+(dot(fine,k)*2.-1.)*mix(.75,.42-.2*kind.r,max(snow,dune))+(dot(wide,k)*2.-1.)*.3);
vec2 from=abs(p-vec2(uHole.x,-uHole.z));float trod=texture2D(uTread,p/25.6).r,slope=texture2D(uTread,(p+vec2(-.064,-.077))/25.6).r-trod;vec2 g=vec2(p.x*.978+p.y*.208,p.y*.978-p.x*.208)+vec2(sin(p.y*.31+1.3),sin(p.x*.27))*.5;vec3 soil=texture2D(uSoil,g/6.4).rgb*2.-1.;float swell=texture2D(uSoil,p/43.+.31).r*2.-1.,rise=soil.r*kind.r*(1.-trod)*mix(.5,.3,snow)+soil.g*kind.g*mix(.62,-.5,snow)+soil.b*kind.b*.8+swell*kind.a*mix(.3,.16,snow)+dot(vec2(n.x,-n.z),vec2(-.64,-.77))*.6;c*=(1.+rise)*mix(vec3(1.),mix(mix(vec3(1.06,.97,.9),vec3(1.02,.9,.95),dune),vec3(.93,.98,1.07),clamp(snow+kind.g*(1.-sand),0.,1.)),clamp(-rise*2.,0.,1.));float slate=smoothstep(-47.,-42.,land.x+(wide.b-.5)*8.)*(1.-snow)*(1.-sand)*(1.-ash)*(1.-green)*kind.a*1.4,bed=p.x*.27+p.y*.62+sin(p.x*.53+p.y*.21)*.55+sin(p.y*.71-p.x*.37+1.7)*.4+(fine.r-.5)*.24,ply=fract(bed);c*=1.+slate*((fract(floor(bed)*.618)-.5)*.34-.45*(1.-smoothstep(.02,.12,ply))+.2*smoothstep(.7,.98,ply));float roll=fract(p.y*.25+p.x*.1+sin(p.x*.41+p.y*.13+.4)*.4+sin(p.y*.19-p.x*.23+1.1)*.5+(fine.b-.5)*.05),lee=(1.-smoothstep(0.,.4,roll))*smoothstep(0.,.02,roll);c*=mix(vec3(1.),vec3(.78,.64,.66),lee*dune*kind.a)*(1.+.16*smoothstep(.55,.96,roll)*dune*kind.a);float crest=fract(p.x*.52-p.y*.3+sin(p.y*.37+p.x*.21)*.5+sin(p.x*.29-p.y*.17+2.)*.6+(fine.b-.5)*.08),blown=snow*kind.a*smoothstep(-.35,.35,swell);c*=mix(vec3(1.),vec3(.7,.83,.98),(1.-smoothstep(0.,.34,crest))*smoothstep(0.,.02,crest)*blown)*(1.+.14*smoothstep(.6,.97,crest)*blown);c=mix(m.rgb*(1.+(dot(wide,k)*2.-1.)*.3),c,.5);float loose=clamp(snow+dune+(ash-melt)*.8+(1.-green)*.3,0.,1.)*clamp(12.4-max(from.x,from.y),0.,1.);c*=mix(vec3(1.),mix(vec3(.72,.66,.62),vec3(.62,.72,.88),snow),trod*loose)*(1.+slope*loose*.55);
/*лёд*/float ice=snow*kind.g;vec2 ix=dFdx(p),iy=dFdy(p);if(snow>0.02){vec2 along=vec2(p.x*0.7+p.y*0.71,p.y*0.7-p.x*0.71),ax=vec2(ix.x*0.7+ix.y*0.71,ix.y*0.7-ix.x*0.71),ay=vec2(iy.x*0.7+iy.y*0.71,iy.y*0.7-iy.x*0.71);if(ice>0.02){vec3 eye=vec3(cameraPosition.x-vP.x,cameraPosition.y-vP.y,vP.z-cameraPosition.z);vec2 tilt=eye.xz/max(eye.y,1.);float haze=textureGrad(uLava,(p-tilt*0.9)*0.075+0.2,ix*0.075,iy*0.075).b;vec3 body=mix(vec3(0.60,0.77,0.84),vec3(0.34,0.53,0.66),smoothstep(0.26,0.62,haze));float inner=1.-smoothstep(0.,0.16,textureGrad(uLava,(p-tilt*0.55)*0.13+0.6,ix*0.13,iy*0.13).r);float outer=(1.-smoothstep(0.004,0.03,textureGrad(uLava,p*0.098+(fine.rb-0.5)*0.02,ix*0.098,iy*0.098).r))*mix(0.25,1.,smoothstep(0.34,0.56,textureGrad(uLava,p*0.11+0.4,ix*0.11,iy*0.11).b));body=mix(body,vec3(0.70,0.86,0.93),inner*0.42);vec2 cell=(p-tilt*0.3)*1.9,seat=fract(cell)-0.5;float r=fract(sin(dot(floor(cell),vec2(12.99,78.23)))*43758.5);float away=length(seat-(vec2(r,fract(r*9.1))-0.5)*0.6),wide1=0.05+0.11*fract(r*5.3);body=mix(body,vec3(0.86,0.96,1.),step(0.62,r)*(1.-smoothstep(wide1*0.8,wide1,away))*mix(0.28,0.6,smoothstep(wide1*0.45,wide1*0.8,away)));float sky=smoothstep(0.42,0.66,textureGrad(uLava,(p-eye.xz*0.8)*0.03+uCloud.xy*2.,ix*0.054,iy*0.054).b);body=mix(body,vec3(0.80,0.92,0.98),sky*0.34);body=mix(body,vec3(0.95,1.,1.),outer*0.85);c=mix(c,body,smoothstep(0.25,0.8,ice)*0.94);}float strand=smoothstep(0.50,0.74,textureGrad(uLava,along*vec2(0.035,0.19)-vec2(uCloud.w*0.7,0.),ax*vec2(0.035,0.19),ay*vec2(0.035,0.19)).b);strand*=smoothstep(0.36,0.60,textureGrad(uLava,along*0.03-vec2(uCloud.w*0.4,0.5),ax*0.03,ay*0.03).b);c=mix(c,vec3(0.96,0.99,1.),strand*snow*mix(0.35,0.6,ice));}/*лёд всё*/
if(-uHole.z>uLines.z-28.&&-uHole.z<uLines.w+22.){vec2 rag=(fine.rb-.5)*.022;float t=uWind.x,cleft=texture2D(uLava,p*.085+rag).r,burnt=1.-smoothstep(.02,.3,cleft),core=1.-smoothstep(.012,.055,cleft),twig=1.-smoothstep(.01,.045,texture2D(uLava,p*.17+.3+rag*1.6).r),heat=texture2D(uLava,p*.043+vec2(-t*.01,t*.005)).b,hot=smoothstep(.47,.54,melt),spill=melt*2.*(1.-hot),rock=ash*(1.-smoothstep(-3.,2.,land.w)),seam=smoothstep(.58,.8,texture2D(uLava,p*.017+.37).b)*rock;
float live=clamp(smoothstep(.3,.95,spill)*(.45+.8*heat)+seam*(.66+.2*sin(t*1.1+heat*9.)),0.,1.)*mix(.5,1.,smoothstep(2.5,7.,length(vP.xz-uHole.xz))),blaze=max(core,twig*smoothstep(.3,.8,live)*.75)*live;c*=(1.-rock*(burnt*.3+core*.3+twig*.22))*(1.-.5*smoothstep(.3,.47,melt));rim=(mix(vec3(.8,.12,.02),vec3(1.,.52,.12),smoothstep(.35,.95,blaze))*blaze+vec3(1.,.3,.06)*(burnt*burnt*live*.15+spill*spill*spill*(.13+.04*sin(t*1.7+p.x))))*(1.-hot);vec2 gx=dFdx(p),gy=dFdy(p);
if(hot>0.){vec2 u=p*.12-vec2(t*.0196,0.)+(heat-.5)*.05,ux=gx*.12,uy=gy*.12;vec3 slab=textureGrad(uLava,u,ux,uy).rgb;float gap=mix(.15,.58,smoothstep(.32,.72,heat))+.1*(1.-smoothstep(.5,.72,melt)),top=smoothstep(gap-.03,gap+.03,slab.r),brim=1.-smoothstep(gap,gap+.22,slab.r),lid=smoothstep(gap-.03,gap+.03,textureGrad(uLava,u+vec2(0.,.018),ux,uy).r)*(1.-top),slant=slab.r-textureGrad(uLava,u-vec2(.0096,.0115),ux,uy).r;
float edge=textureGrad(uMap,(q+vec2(0.,.42)-uRect.xy)*uRect.zw,gx*uRect.zw,gy*uRect.zw).a,bank=hot*(1.-smoothstep(.47,.54,edge)),solid=max(max(top,lid),bank),vein=pow(clamp(1.-textureGrad(uLava,p*.31+vec2(-t*.0507,.4),gx*.31,gy*.31).r*5.,0.,1.),2.)*smoothstep(.4,.7,heat),rough=textureGrad(uSoil,(p-vec2(t*.163,0.))/5.3,gx/5.3,gy/5.3).b-.5;
vec3 crust=vec3(.2,.155,.185)*(.62+.72*slab.g)*(1.+1.1*rough)*(1.+clamp(slant*4.2,-.6,1.5)*brim);crust=mix(crust,vec3(.1,.05,.055),lid);crust=mix(crust,mix(vec3(.12,.07,.08),vec3(.3,.2,.2),1.-smoothstep(.42,.54,edge)),bank);
float skin=textureGrad(uLava,p*.23-vec2(t*.05,0.)+(heat-.5)*.2,gx*.23,gy*.23).r,h=(1.-clamp(slab.r/gap,0.,1.))*.62+heat*.75-skin*.34;vec3 v=mix(vec3(.56,.07,.02),vec3(.93,.25,.03),smoothstep(.24,.64,h));v=mix(v,vec3(1.,.52,.1),smoothstep(.64,.92,h));v=mix(v,vec3(1.,.82,.34),smoothstep(.92,1.18,h));
vec2 at=p/1.45-vec2(t*.11,0.);float r=fract(sin(dot(floor(at),vec2(12.99,78.23)))*43758.5),age=fract(t*.24+r*7.),size=(.1+.13*r)*smoothstep(0.,.7,age)+.001;vec2 to=(fract(at)-.5-(vec2(r,fract(r*9.1))-.5)*.6)*1.45;float away=length(to),blob=(1.-smoothstep(size-.025,size,away))*step(age,.74),pop=(1.-smoothstep(.02,.05,abs(away-size-(age-.74)*1.1)))*step(.74,age)*(1.-smoothstep(.74,.94,age));
v=mix(v,mix(vec3(.8,.17,.02),vec3(1.,.66,.2),clamp(.5+dot(to,vec2(-.4,.75))/size,0.,1.)),blob);v+=vec3(.3,.26,.12)*((1.-smoothstep(.02,.055,length(to-vec2(-.3,.42)*size)))*blob+pop);
c=mix(c,crust*solid,hot);rim+=hot*(v*(1.-solid)+vec3(.62,.12,.02)*(lid*(.35+.8*heat)+brim*brim*top*.5*(.5+heat)+bank*.45*smoothstep(.4,.54,edge)+vein*top*.9));}}
#elif defined(WATER)
vec2 p=vec2(vP.x,-vP.z);float t=uWind.x,d=vC.r*5.-0.6;float lap=texture2D(uLava,p*0.13+vec2(t*0.013,-t*0.008)).b-0.42,roll=texture2D(uLava,p*0.19-vec2(t*0.015,t*0.011)).b-0.42;vec2 push=vec2(lap,roll);float sun=1.-0.75*clamp01(uRain);float deep=d-0.05*sin(t*1.1+p.x*0.9+p.y*0.6)-lap*0.16;float pool=smoothstep(-0.02,0.02,deep);c=mix(vec3(0.40,0.80,0.74),vec3(0.13,0.60,0.70),smoothstep(0.,0.95,deep));c=mix(c,vec3(0.05,0.36,0.55),smoothstep(0.7,2.8,deep))*(1.+(lap+roll)*0.45);float a=texture2D(uLava,p*0.21+push*0.10+t*0.012).r,b=texture2D(uLava,p*0.16+0.5-push*0.08-vec2(t*0.011,-t*0.006)).r;float net=clamp01(1.-a*3.2)*clamp01(1.-b*1.7);c+=vec3(0.55,0.75,0.62)*(sun*net*net*mix(0.75,0.16,smoothstep(0.2,2.2,deep)));float sky=smoothstep(0.42,0.72,texture2D(uLava,p*vec2(0.028,0.062)+vec2(t*0.006,0.3)).b+lap*0.25);c=mix(c,vec3(0.62,0.86,0.92),sky*0.2*smoothstep(0.4,1.6,deep));float crest=(1.-smoothstep(0.012,0.03,abs(lap-roll*0.8-0.03)))*smoothstep(0.1,0.24,texture2D(uLava,p*0.09+vec2(-t*0.01,0.6)).b-0.4);c=mix(c,vec3(0.9,1.,1.),crest*0.7*smoothstep(0.5,1.1,deep));c+=smoothstep(0.80,0.94,clamp01(1.-a*7.)*clamp01(1.-b*7.))*0.9*sun*smoothstep(0.3,0.9,deep);float turn=fract(t*0.16+lap*0.5+p.x*0.05),coming=deep-(1.-turn)*0.75;float foam=1.-smoothstep(0.05,0.085,deep+(b-0.2)*0.09);foam=max(foam,(1.-smoothstep(0.012,0.035,abs(coming)))*sin(turn*3.14159)*smoothstep(0.10,0.26,a+roll*0.3)*0.8);if(uRain>0.01){vec2 at=p*1.7;float r=fract(sin(dot(floor(at),vec2(12.99,78.23)))*43758.5),age=fract(t*0.9+r*7.);float away=length(fract(at)-0.5-(vec2(r,fract(r*9.1))-0.5)*0.5);foam=max(foam,(1.-smoothstep(0.02,0.05,abs(away-age*0.32)))*(1.-age)*step(0.35,uRain*(0.5+r))*0.8);}c=mix(c,vec3(0.94,1.,0.99),foam);float low=1.-clamp01(normalize(cameraPosition-vP).y);c=mix(c,vec3(0.70,0.86,0.92),low*low*low*0.8*(1.-foam));float damp=smoothstep(-0.52,-0.06,d);c=mix(vec3(.12,.08,.05),c,pool);clear=mix(damp*.42,max(foam,mix(.76,.97,smoothstep(0.,1.1,deep))),pool);
#elif defined(BLOOM)
vec3 at=vec3(vP.x,vP.y,-vP.z);float warm=c.r-c.b,ember=clamp(warm*2.2-1.,0.,1.)*step(vC.a,.5);vec3 w3=pow(abs(n),vec3(4.));w3/=w3.x+w3.y+w3.z;vec3 grain=texture2D(uLava,at.zy*.8).rgb*w3.x+texture2D(uLava,at.xz*.8).rgb*w3.y+texture2D(uLava,at.xy*.8).rgb*w3.z;float vein=1.-smoothstep(0.,.22,grain.r),rough=(grain.b-.44)*1.05+(grain.g-.5)*.14-vein*.07;c=mix(c*uTint.rgb*(1.+rough*(clamp(warm*8.+1.1,0.,1.)*clamp(1.55-c.g*1.1,0.,1.)))+vein*.16*clamp(-warm*3.-.2,0.,1.)*clamp(1.3-c.g,0.,1.),c,ember);float hot=0.;if(vC.a>.5){float ahead=uTint.a*1.25-clamp((vC.a-.55)/.45,0.,1.);if(ahead<0.)discard;hot=1.-smoothstep(0.,.22,ahead);float crumb=clamp((texture2D(uLava,vec2(vP.x,-vP.z)*1.3+vP.y*vec2(.9,.6)).b-.15)*1.7,0.,1.);if(crumb+.01<uFlash.a*1.02)discard;c=mix(c,dot(c,vec3(.35,.5,.15))*vec3(.95,.72,.45),clamp(uFlash.a*1.6,0.,1.));}
float turned=1.-clamp(dot(n,normalize(cameraPosition-vP)),0.,1.);rim=c*.12+uFlash.rgb*(hot*.85+turned*turned*.42)+vC.rgb*(ember*.8);
#elif !defined(GRASS)

float drawn=0.;vec3 magma=vec3(0.),ink_=vec3(.5);float scar_=0.;
#ifdef SKIN
if(vU.x>.0005&&vU.x<2.){vec3 ink=(vU.x>1.?texture2D(uKit,vU-vec2(1.,0.)):texture2D(uSkin,vU)).rgb;c*=ink*2.;drawn=1.;ink_=ink;scar_=texture2D(uScar,(vU.x>1.?(vU-vec2(1.,0.))*vec2(textureSize(uKit,0)):vU*vec2(textureSize(uSkin,0)))/110.).r-.5;if(floor(vC.a*255.+.5)==249.){float seam=clamp((ink.r-ink.b)*1.5-.35,0.,1.),alive=smoothstep(.55,.95,uTint.r);magma=mix(vec3(1.,.2,.02),vec3(1.,.7,.22),clamp(ink.g*1.5-.35,0.,1.))*(seam*alive*(1.05+.3*sin(uWind.x*1.9+vP.y*2.6+vP.x*1.7)));c*=1.-.85*clamp(seam*2.,0.,1.)*(1.-alive);}}
#endif
#ifdef MATTER
if(vU.x>=2.&&uGrain>.5)c*=matter(vP,n,vU,c);
#ifndef SWAY
if(vU.x>=2.&&vU.x<3.||vU.x>=6.&&vU.x<7.){float low=(1.-smoothstep(.12,.34,vP.y))*uFloor.w;c=mix(c,uFloor.rgb*1.1,low*.4);n=normalize(mix(n,vec3(0.,1.,0.),low*.55));}
#endif
#endif
bool fiery=false;
#if !defined(SWAY)&&!defined(HOLE)&&!defined(COVER)
fiery=vB>.99;if(fiery){float body;c=flame(vC.rgb,(.96863-vC.a)*23.18,vP,abs(dot(n,normalize(cameraPosition-vP))),body);if(body<.16)discard;}
#endif
float hot=0.;vec3 heat=vec3(0.);if(uTint.a<.999){vec3 w=vec3(vP.x,vP.y,-vP.z),a=abs(n);vec2 q=a.y>max(a.x,a.z)?w.xz:a.x>a.z?w.zy:w.xy;vec3 s=texture2D(uLava,q*.62+w.yx*.11).rgb;float h=.01+s.g*.66+(1.-smoothstep(0.,.55,s.r))*.32;if(h>uTint.a)discard;hot=smoothstep(uTint.a-.13,uTint.a,h)*(1.-.8*smoothstep(.06,.34,s.r));heat=dot(uFlash.rgb,vec3(1.))>.01?uFlash.rgb:vec3(1.,.8,.4);}
float turned=1.-clamp(dot(n,normalize(cameraPosition-vP)),0.,1.),flash=uFlash.a<0.?-uFlash.a*(.45+.55*turned):uFlash.a,frost=clamp(uTint.a-1.,0.,1.);bool gilt=uTint.b>1.5;float glint=0.,sheen=0.;float spark=0.,made=floor(vC.a*255.+.5);vec3 paint=c*uTint.rgb;
#ifdef COVER
made=made>249.5&&made<251.5?made:0.;if(made==250.)scar_=texture2D(uScar,vec2(vP.x-vP.z*.7,vP.y-vP.z*.45)*.55).r-.5;
#endif
#if !defined(SWAY)&&!defined(HOLE)
if(made==250.){float worn=drawn>.5?clamp(dot(ink_,vec3(.34)),0.,1.):.5;paint=metal(mix(paint,vC.rgb*uTint.rgb*(dot(ink_,vec3(.1))+.85),.62*drawn),n,normalize(cameraPosition-vP),worn,scar_,spark);
#ifdef COVER
float low_=clamp(.5-.5*reflect(normalize(vP-cameraPosition),n).y,0.,1.);paint=paint*1.1+vC.rgb*vec3(1.,.72,.4)*(.09+.30*low_*low_);
#endif
}else if(made==248.){spark=silk(n,normalize(cameraPosition-vP),drawn>.5?clamp(dot(ink_,vec3(.34)),0.,1.):.5);sheen=spark;spark=0.;}else if(made==251.){float h=max(dot(reflect(-normalize(cameraPosition-vP),n),uL),0.);spark=pow(h,22.)*.30+pow(h,4.)*.07;}
#endif
if(gilt){if(vC.a<.02){gilt=false;paint=vec3(.06,.9,.8)*smoothstep(.03,.5,dot(c,vec3(.3,.55,.15)))*1.4+c*.35;}else if(vC.a>.1&&vC.a<.2||vC.a>.45&&vC.a<.66){gilt=false;paint=c*1.15;}else{float h_=drawn>.5?clamp(dot(ink_,vec3(.34)),0.,1.):.5;paint=gold(c,h_,made,n,normalize(cameraPosition-vP),vP,scar_,glint,spark);if(made!=248.)made=250.;}}
c=mix(paint,uFlash.rgb,flash);c=mix(c,heat,hot*.8);c=mix(c,c*.6+vec3(.4,.37,.3),(1.-smoothstep(.05,.14,cut))*(1.-LEAFY));c*=mix(1.,clamp(.36/max(max(c.r,max(c.g,c.b)),.03),1.,5.),max(bare,LEAFY*(1.-seen))*.85);if(frost>.001)c=mix(mix(c,c*vec3(.62,.84,1.06)+vec3(.01,.05,.1),frost),vec3(.8,.92,1.),smoothstep(.7-.45*frost,1.05,n.y+.1*turned)*frost*.7);
#ifndef SWAY
glow=fiery?1.:1.-vC.a;
#endif
#if !defined(SWAY)&&!defined(HOLE)&&!defined(COVER)
c=c*(1.+max(uEdge.w,0.))+uEdge.rgb*(.14*max(uEdge.w,0.));
#endif
float r=turned;rim=vec3(.3,.68,1.)*(r*r*.6*frost)+vec3(.55,.62,.75)*(r*r*r*.35*(.4+.6*clamp(n.y+.3,0.,1.)))*(c*.7+.3)+heat*(hot*hot*.9)+magma*(1.-flash)+uFlash.rgb*flash*.6+vec3(1.,.86,.5)*(glint*.7)+(gilt?c*.06:vec3(0.))+(made==250.?c*.10+spark*(c*.6+.4)*uSun*.55:sheen>0.?sheen*(1.12-1.1*dot(c,vec3(.3,.55,.15)))*(c*.85+vec3(.11,.09,.08))*uSun*.9:spark*(c*.5+.5)*uSun*.5);
#if !defined(SWAY)&&!defined(HOLE)&&!defined(COVER)
if(!fiery){float stage=clamp(-uEdge.w,0.,1.);rim+=uEdge.rgb*(made>185.&&made<196.?1.-.75*stage:made>247.&&made<249.?1.-.38*stage:1.)*(smoothstep(.36+.10*stage,.72+.10*stage,r)*(.25-.2*stage+(.75+.2*stage)*clamp(dot(n,mix(vec3(0.,.55,-.83),vec3(.88,.14,-.45),stage)),0.,1.))*(1.-stage*smoothstep(.6,.9,n.y))*(c*.88+(.12+.10*stage)*(made>247.&&made<249.?1.-.9*stage:1.)));}
#endif

#endif
vec3 amb=n.y>0.?mix(uSide,uSky,n.y):mix(uSide,uLow,-n.y);vec3 body=c;
#if !defined(SWAY)&&!defined(HOLE)&&!defined(COVER)&&!defined(GROUND)&&!defined(GRASS)&&!defined(WATER)
body*=1.+uOwn;
#endif
float shade=cloud(vP);
#if !defined(SWAY)&&!defined(HOLE)&&!defined(COVER)&&!defined(GROUND)&&!defined(GRASS)&&!defined(WATER)
shade*=.6;
#endif
float sunlit=getShadowMask();
#if !defined(COVER)&&!defined(GROUND)&&!defined(GRASS)&&!defined(WATER)&&!defined(SWAY)
sunlit=mix(1.,sunlit,smoothstep(.0,.26,dot(n,uL)));
#ifndef BLOOM
if(made>185.&&made<196.)sunlit=mix(sunlit,1.,.55);
#endif
#endif
vec3 o=body*(amb+uSun*(smoothstep(-.12,.62,dot(n,uL))*sunlit*(1.-shade)))+c*fire(n)+rim;o=mix(o,c*1.08,glow);gl_FragColor=vec4(min(o,.7)+.3*(1.-exp(-max(o-.7,0.)/.3)),clear);}`;
const light=()=>THREE.UniformsUtils.clone(THREE.UniformsLib.lights);
const solid=(defines,side)=>new THREE.ShaderMaterial({lights:true,defines:defines.GROUND||defines.GRASS||defines.WATER||defines.BLOOM?defines:{MATTER:1,...defines},vertexShader:VERT,fragmentShader:FRAG,shadowSide:THREE.FrontSide,side:side??THREE.FrontSide,uniforms:{...light(),...G,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:v4()}});
const over={transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor};
const flat=add=>new THREE.ShaderMaterial({...over,uniforms:{uTint:{value:new THREE.Vector4(1,1,1,1)}},vertexShader:'attribute vec4 color;varying vec4 c;uniform vec4 uTint;void main(){c=color*uTint;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec4 c;void main(){gl_FragColor=vec4(c.rgb*c.a,c.a*${add?'0.':'1.'});}`});
// EmberFar.shader: дали и облака. Пока картина не приехала, её не видно
const far=()=>new THREE.ShaderMaterial({...over,visible:false,uniforms:{uTint:{value:new THREE.Vector4(1,1,1,1)},uPic:{value:null}},vertexShader:'attribute vec4 color;varying vec4 c;varying vec2 u;void main(){c=color;u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec4 c;varying vec2 u;uniform sampler2D uPic;uniform vec4 uTint;void main(){vec4 p=texture2D(uPic,u)*c;float g=smoothstep(.52,.72,max(p.r,max(p.g,p.b))-min(p.r,min(p.g,p.b)));p.rgb*=mix(uTint.rgb,vec3(1.),g);p.a*=uTint.a;gl_FragColor=vec4(p.rgb*p.a,p.a);}'});
const shared=[solid({}),solid({SWAY:1}),null,solid({GROUND:1}),solid({GRASS:1},THREE.DoubleSide),new THREE.ShaderMaterial({...over,uniforms:{uAtlas:G.uAtlas},vertexShader:'attribute vec4 color;varying vec4 c;varying vec2 u;varying vec3 w;void main(){c=color;vec2 q=floor(uv*.5);u=uv-q*2.;float a=q.x*.0245437,s=sin(a),k=cos(a);w=vec3(-.3*k+.41*s,.41*k+.3*s,q.y/255.);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec4 c;varying vec2 u;varying vec3 w;uniform sampler2D uAtlas;void main(){vec3 t=texture2D(uAtlas,u).rgb;float o=step(.002,w.z),g=step(c.a,.002);gl_FragColor=vec4(c.rgb*mix(1.+dot(t.gb*2.-1.,w.xy),mix(1.,.55+t.r*1.2,o),g),c.a)*mix(t.r,clamp((t.r-w.z)*mix(2.4,4.,g),0.,1.),o);}'}),null,solid({HOLE:1})];
// EmberGhost.shader: огонь, призрачные серпы и ветер, вихрь и саван у духов. mode — то же, что _Burn
const ghost=mode=>new THREE.ShaderMaterial({...over,side:THREE.FrontSide,uniforms:{uWind:G.uWind,uLava:G.uLava,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:v4()},vertexShader:`attribute vec4 color;varying vec4 c;varying vec3 w,n;uniform vec4 uWind;
#include <skinning_pars_vertex>
void main(){c=color;vec3 objectNormal=normal,transformed=position;
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
w=(modelMatrix*vec4(transformed,1.)).xyz;${mode===1?'vec2 s=sin(uWind.x*vec2(11.,9.3)-w.y*5.+vec2(-w.z,w.x)*4.)*(.09*color.a);w.x+=s.x;w.z-=s.y;':mode===3?'vec2 s=sin(uWind.x*vec2(1.7,2.1)+w.y*2.6+vec2(-w.z,w.x))*(.07*color.a);w.x+=s.x;w.z-=s.y;':''}n=normalize(mat3(modelMatrix)*(objectNormal/max(vec3(dot(modelMatrix[0],modelMatrix[0]),dot(modelMatrix[1],modelMatrix[1]),dot(modelMatrix[2],modelMatrix[2])),1e-6)));gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,fragmentShader:`varying vec4 c;varying vec3 w,n;uniform vec4 uWind,uTint,uFlash;uniform sampler2D uLava;void main(){float f=clamp(dot(normalize(n),normalize(cameraPosition-w)),0.,1.),t=c.a,side=w.x-w.z*.8,a,cover;vec3 o,own=c.rgb*uTint.rgb;
${mode===1?`vec2 q=vec2(side*.62,w.y*.34-uWind.x*.9);float k=(texture2D(uLava,q).b*.6+texture2D(uLava,q*2.3+.4).b*.4-.44)*2.;float body=f*1.05+.42-t*.95+k*1.1-uFlash.a*1.7-(1.-smoothstep(0.,.3,uTint.a*1.3-t))*2.-(1.-smoothstep(0.,.2,t))*.75;a=smoothstep(.12,.42,body);o=mix(uFlash.rgb,own,smoothstep(.22,.66,body));o=mix(o,mix(own,vec3(1.),.62),smoothstep(.8,1.35,body));cover=.85;`
:mode===3?`float k=(texture2D(uLava,vec2(side*.45,w.y*.55+uWind.x*.16)).b*.6+texture2D(uLava,vec2(side*1.3+.4,w.y*1.1+uWind.x*.27)).b*.4-.44)*2.,body=1.06-t*1.15+k*(.15+t*.95)-uFlash.a*1.8,rim=smoothstep(.35,.95,1.-f);a=smoothstep(.06,.5,body)*(.42+.58*clamp(rim*.8+1.-t*2.4,0.,1.));o=mix(own*(.8+.2*f),uFlash.rgb,max(rim*.75,(1.-smoothstep(.1,.5,body))*.8));cover=.78;`
:mode===2?`float layer=c.b,run=uWind.x*(.7+.5*layer),k=(texture2D(uLava,vec2(c.r+c.g*.75+run,c.g*1.15+layer*.37)).b*.55+texture2D(uLava,vec2(c.r*2.+c.g*1.6+run*2.1,c.g*2.9+layer*.61)).b*.45-.44)*2.,body=t*.95-.52+k*1.65+f*.28-uFlash.a*1.7;a=smoothstep(.12,.34,body)*smoothstep(.02,.35,f);vec3 m=normalize(n);o=mix(uFlash.rgb,uTint.rgb,smoothstep(.2,1.05,body+m.y*.25-m.x*.3))*(.7+.3*layer);o+=smoothstep(1.,1.4,body)*.1;cover=.94;`
:`float k=texture2D(uLava,vec2(side*.5-uWind.x*.4,w.y*.9)).b;float sharp=f-(1.-smoothstep(0.,.4,uTint.a*1.2-t))-(1.-smoothstep(0.,.45,t+.45-uFlash.a*1.5))*.9;a=smoothstep(.1,.55,sharp)*clamp(.5+k*.9,0.,1.);o=mix(uFlash.rgb,own,smoothstep(.1,.6,sharp))*(.75+k*.45);{float core=smoothstep(.45,1.,sharp);o+=core*core*.22;}cover=.62;`}gl_FragColor=vec4(o*a,a*cover);}`});
// EmberTrail.shader: след клинка, к хвосту рвётся на пряди
const trail=()=>new THREE.ShaderMaterial({...over,uniforms:{uLava:G.uLava,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:v4()},vertexShader:'attribute vec4 color;varying vec4 c;varying vec2 u;void main(){c=color;u=uv;vec3 w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);vec4 k=projectionMatrix*viewMatrix*vec4(w+normalize(cameraPosition-w)*.8,1.);gl_Position.z=k.z/k.w*gl_Position.w;}',fragmentShader:`varying vec4 c;varying vec2 u;uniform vec4 uTint;uniform sampler2D uLava;void main(){float left=c.a-1.+uTint.a,reach=u.y;vec2 q=vec2(u.x*.06,u.y*1.3+u.x*.02);
float strand=(texture2D(uLava,q).b*.5+texture2D(uLava,q*vec2(1.3,2.9)+.37).b*.5-.44)*2.4,body=left*1.75-.3+strand*(1.25-left*.75)-(1.-smoothstep(0.,.7,reach))*(1.3-left*.55),a=smoothstep(.08,.3,body)*(1.-smoothstep(.95,1.,reach))*clamp(left*6.,0.,1.);
float core=smoothstep(.5,1.3,body+strand*.35+(reach-.72)*1.1);vec3 o=mix(c.rgb*uTint.rgb,vec3(1.),core);a*=.74+.26*core;gl_FragColor=vec4(o*a,a*.88);}`});
// EmberPeril.shader: опасное место на земле
const peril=()=>new THREE.ShaderMaterial({...over,uniforms:{uWind:G.uWind,uLava:G.uLava,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:v4()},vertexShader:'varying vec2 u,w;void main(){vec4 p=modelMatrix*vec4(position,1.);u=uv;w=vec2(p.x,-p.z);gl_Position=projectionMatrix*viewMatrix*p;}',fragmentShader:`varying vec2 u,w;uniform vec4 uWind,uTint,uFlash;uniform sampler2D uLava;
void main(){const float pad=.4;float ready=max(uFlash.x,0.),size=uFlash.y,more=uFlash.z,kind=uFlash.w,d,q,reach=size,start=1.,arrows=0.;
if(kind>1.5&&kind<2.5||kind>3.5){vec2 m=vec2(u.x*(size+pad),more*.5+u.y*(more*.5+pad));d=min(size-abs(m.x),more-m.y);q=m.y/more;reach=more;start=smoothstep(0.,1.3,m.y);if(kind>3.5){float v=fract((m.y+abs(m.x)*.8)/1.7-uWind.x*1.3);arrows=smoothstep(0.,.06,v)*(1.-smoothstep(.24,.3,v))*(1.-smoothstep(size*.66,size*.72,abs(m.x)));}}
else{vec2 m=u*(size+pad);float r=length(m);d=size-r;q=r/size;if(kind>.5&&kind<1.5){d=min(d,r-more);q=(r-more)/(size-more);}if(kind>2.5)d=min(d,r*sin(clamp(more-abs(atan(m.x,m.y)),-1.5,1.5)));}
vec3 s=texture2D(uLava,w*.16*clamp(2.6/size,1.,1.4)).rgb,heart=uTint.rgb,red=uFlash.x<0.?heart:vec3(1.,.2,.07);float beat=.5+.5*sin(uWind.x*11.),inside=smoothstep(-.02,.02,d),along=q+(s.b-.44)*.3,gone=ready*1.1,lit=1.-smoothstep(gone-.08,gone,along),front=exp(-abs(along-gone)*reach*3.5)*clamp(ready*8.,0.,1.),away=s.r+max(0.,.56-s.b)*.7,crack=(1.-smoothstep(.02,.1+.2*ready,away))*lit,white=(1.-smoothstep(0.,.03+.08*ready,away))*lit,a=inside*(.3+.2*lit),k;vec3 c=red*vec3(.74,.5,.6)*a;
k=exp(-max(d,0.)*2.4)*inside*.5;c=mix(c,red,k);a=mix(a,1.,k);
k=crack*inside*(.6+.35*ready);c=mix(c,mix(red,heart,.62),k);a=mix(a,1.,k);
k=white*inside;c=mix(c,mix(heart,vec3(1.),.6),k);a=mix(a,1.,k);
k=front*inside*.6;c=mix(c,mix(red,heart,.6),k);a=mix(a,1.,k);
k=arrows*inside*.7;c=mix(c,mix(red,vec3(1.),.35),k);a=mix(a,1.,k);
k=inside*(1.-smoothstep(.075,.105,d));c=mix(c,mix(red,vec3(1.,.75,.45),beat*.65),k);a=mix(a,1.,k);
k=(1.-inside)*exp(min(d,0.)*11.)*.5;c=mix(c,red*.12,k);a=mix(a,1.,k);
c+=heart*inside*smoothstep(.86,1.,ready)*.3;k=uTint.a*start;gl_FragColor=vec4(c*k,a*k);}`});
// EmberPool.shader: лужи яда, угли и могилы
const pool=()=>new THREE.ShaderMaterial({...over,uniforms:{uWind:G.uWind,uLava:G.uLava,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:{value:new THREE.Vector4(1,1,0,1)}},vertexShader:'varying vec2 u;varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);u=uv;w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',fragmentShader:`varying vec2 u;varying vec3 w;uniform vec4 uWind,uTint,uFlash;uniform sampler2D uLava;float clamp01(float v){return clamp(v,0.,1.);}
void main(){vec3 to=vec3(cameraPosition.x-w.x,cameraPosition.y-w.y,w.z-cameraPosition.z);vec2 p=vec2(w.x,-w.z);float t=uWind.x,size=uFlash.y,kind=uFlash.z,heat=uFlash.x;vec2 m=u*(size+0.4);float r=length(m);vec2 way=m/max(r,0.001);vec2 home=p-m*vec2(1.,uFlash.w);float edge=size*(0.955+0.2*(texture2D(uLava,home*0.37+way*0.14).b-0.44)),d=edge-r;vec2 drift=kind<0.5?vec2(0.013,0.009):vec2(0.,0.);float scale=kind<0.5?0.16:kind<1.5?0.30:0.42;vec3 s=texture2D(uLava,p*scale+t*drift).rgb;float slow=texture2D(uLava,p*scale*1.7-t*drift*1.3+s.b*0.13+0.37).b;float inside=smoothstep(-0.02,0.02,d),sun=dot(way,vec2(-0.5,0.86)),a=0.,k;vec3 c=vec3(0.,0.,0.);if(kind<0.5){float thick=s.b*0.55+slow*0.45;c=mix(vec3(0.04,0.22,0.06),vec3(0.21,0.60,0.08),smoothstep(0.30,0.58,thick));c=mix(c,vec3(0.36,0.80,0.14),exp(-max(d,0.)*2.6)*0.8);k=1.-smoothstep(0.004,0.04,abs(slow-0.47));c=mix(c,uTint.rgb,k*0.55);vec2 g=p*1.45,cell=floor(g);float h=fract(sin(dot(cell,vec2(127.1,311.7)))*43758.5453),h2=fract(h*57.31),age=fract(t*(0.32+0.3*h)+h2),wide=0.06+0.24*age;vec2 q=fract(g)-0.5-(vec2(h,h2)-0.5)*0.36;float e=length(q)/wide;float room=smoothstep(0.12,0.3,d)*step(0.35,fract(h*91.7)),whole=step(age,0.88);k=(1.-smoothstep(0.92,1.,e))*whole*room;c=mix(c,mix(vec3(0.20,0.58,0.09),vec3(0.80,1.,0.42),smoothstep(0.45,0.98,e)),k);k=(1.-smoothstep(0.16,0.26,length(q/wide-vec2(-0.34,0.40))))*whole*room;c=mix(c,vec3(1.,1.,0.9),k);float burst=(age-0.88)/0.12;k=(1.-smoothstep(0.02,0.06,abs(length(q)-0.30-0.12*burst)))*(1.-whole)*room*(1.-burst);c=mix(c,vec3(0.80,1.,0.42),k);k=1.-smoothstep(0.09,0.15,d);c=mix(c,mix(vec3(0.30,0.66,0.10),vec3(0.92,1.,0.55),clamp01(0.55+0.6*sun)),k);k=smoothstep(0.14,0.18,d)*(1.-smoothstep(0.20,0.30,d))*clamp01(0.4-sun);c=mix(c,vec3(0.02,0.12,0.05),k*0.6);k=smoothstep(0.17,0.21,d)*(1.-smoothstep(0.26,0.31,d))*smoothstep(0.72,0.9,sun);c=mix(c,vec3(1.,1.,0.92),k*0.85);a=inside*0.95;c*=a;k=(1.-inside)*exp(min(d,0.)*9.)*0.55;c=mix(c,vec3(0.02,0.09,0.03),k);a=mix(a,1.,k);}else if(kind<1.5){float blow=clamp01(0.35+slow*1.1+0.18*sin(t*3.+s.g*40.))*heat;c=mix(vec3(0.10,0.06,0.06),vec3(0.30,0.17,0.13),s.g);k=1.-smoothstep(0.02,0.10+0.34*blow,s.r);c=mix(c,vec3(1.,0.30,0.04),k*clamp01(heat*1.5));k=1.-smoothstep(0.,0.03+0.17*blow,s.r);c=mix(c,vec3(1.,0.80,0.34),k*clamp01(heat*1.5));k=exp(-max(d,0.)*5.)*heat;c=mix(c,vec3(1.,0.36,0.05),k*0.75);k=(1.-smoothstep(0.04,0.11,d))*heat;c=mix(c,vec3(1.,0.84,0.42),k);a=inside*0.94;c*=a;k=(1.-inside)*exp(min(d,0.)*7.)*0.7;c=mix(c,vec3(0.10,0.03,0.02),k);a=mix(a,1.,k);c+=vec3(1.,0.34,0.06)*(1.-inside)*exp(min(d,0.)*4.5)*0.38*heat;}else{float deep=0.46*size;vec2 far=m-to.xz/max(to.y,0.1)*deep*vec2(1.,1./uFlash.w);float below=edge*0.93-length(far);float fell=clamp01(d/max(d-min(below,0.),0.001));vec3 wall=mix(vec3(0.44,0.32,0.22),vec3(0.10,0.07,0.07),smoothstep(0.,0.9,fell))*(0.80+0.35*s.g);wall*=1.-0.45*(1.-smoothstep(0.02,0.09,s.r))-0.3*smoothstep(0.35,0.5,fract(fell*2.6+s.b*0.8))*(1.-smoothstep(0.5,0.65,fract(fell*2.6+s.b*0.8)));float mist=smoothstep(0.34,0.66,texture2D(uLava,far*0.20+home*0.31+t*vec2(0.05,0.034)).b*0.6+slow*0.4);vec3 bottom=mix(vec3(0.01,0.07,0.05),uTint.rgb,mist*(0.3+0.6*heat));wall+=uTint.rgb*fell*fell*0.42*(0.4+0.6*heat);c=mix(wall,bottom,smoothstep(-0.02,0.05,below));a=inside;c*=a;float out_=-d+(s.g-0.5)*0.16+(s.b-0.44)*0.3;float lip=(1.-inside)*(1.-smoothstep(0.17,0.21,out_));vec3 heap=mix(vec3(0.30,0.22,0.16),vec3(0.62,0.47,0.34),clamp01(s.g*0.7+0.25+0.35*sun))*(0.55+0.45*smoothstep(0.03,0.16,s.r));c=mix(c,heap,lip);a=mix(a,1.,lip);k=(1.-inside)*(1.-lip)*exp(min(d+0.18,0.)*10.)*0.4;c=mix(c,vec3(0.05,0.04,0.03),k);a=mix(a,1.,k);}c*=uTint.a;a*=uTint.a;gl_FragColor=vec4(c,a);}`});
// EmberBlaze.shader: живое пламя
const blaze=()=>new THREE.ShaderMaterial({...over,uniforms:{uWind:G.uWind,uLava:G.uLava,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:v4()},vertexShader:'varying vec2 u;void main(){vec3 side=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),up=normalize(mix(vec3(0.,1.,0.),vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]),.45));u=position.xy;gl_Position=projectionMatrix*viewMatrix*vec4(modelMatrix[3].xyz+side*(u.x*length(modelMatrix[0].xyz))+up*(u.y*length(modelMatrix[1].xyz)),1.);}',fragmentShader:`varying vec2 u;uniform vec4 uWind,uTint,uFlash;uniform sampler2D uLava;float clamp01(float v){return clamp(v,0.,1.);}
void main(){float t=uWind.x,own=uFlash.a*7.31,power=uTint.a;vec2 p=u;p.y/=max(power,0.05);float bend=texture2D(uLava,vec2(p.x*0.08+own,p.y*0.13-t*0.19)).b-0.44;p.x+=bend*(0.10+1.15*p.y);float big=texture2D(uLava,vec2(p.x*0.40+own*1.7,p.y*0.15-t*0.33)).b-0.44,small=texture2D(uLava,vec2(p.x*0.88+own*0.6,p.y*0.30-t*0.62)).b-0.44;float n=big*1.25+small*0.85,x=abs(p.x),y=p.y,far=u.x*u.x,top=u.y*u.y;float body=0.98-y*1.12-x*x*(0.62+1.1*y)-0.10*x+n*(0.35+1.75*y)-far*far*far*1.9-top*top*top*1.1;float a=smoothstep(0.02,0.085,body)*smoothstep(0.01,0.20,y-0.24*far+n*0.12);vec3 core=uTint.rgb*1.15+vec3(0.10,0.27,0.16);vec3 c=mix(uFlash.rgb,uTint.rgb,smoothstep(0.05,0.20,body));c=mix(c,core,smoothstep(0.26,0.44,body));c=mix(c,mix(core,vec3(1.,1.,0.92),0.62),smoothstep(0.52,0.80,body));c=mix(uTint.rgb,c,smoothstep(0.02,0.30,y));a*=1.-0.22*smoothstep(0.45,1.,y);gl_FragColor=vec4(c*a,a*.94);}`});
// EmberSlash.shader: следы ударов
const slash=()=>new THREE.ShaderMaterial({...over,uniforms:{uWind:G.uWind,uLava:G.uLava,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:v4()},vertexShader:'varying vec2 u;void main(){u=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec2 u;uniform vec4 uWind,uTint,uFlash;uniform sampler2D uLava;float clamp01(float v){return clamp(v,0.,1.);}
void main(){float k=uFlash.a,kind=uFlash.r*4.,own=uFlash.g*5.17;vec2 p=u;float a=0.,hot=0.,edge=0.;if(kind<1.5){float claws=step(0.5,kind),lane=claws*clamp(floor(p.y/0.5+0.5),-1.,1.);float go=clamp01(k*3.6-claws*(lane+1.)*0.16),die=clamp01((k-0.24)/0.76);float x=(p.x+lane*0.13)/(0.97-claws*(0.13+0.07*abs(lane))),bow=mix(0.26,0.13,claws)*(1.-x*x);float s=clamp01(x*0.5+0.5),d=p.y-lane*0.5-bow+mix(0.10,0.07,claws);float wide=mix(0.27,0.175,claws)*pow(max(sin(3.1416*pow(s,0.8)),0.0001),1.15)*(1.-die*0.45)+0.0001;float reach=clamp01((d/wide+1.)*0.5),out_=abs(d)/wide;float n=(texture2D(uLava,vec2(s*0.16+own,d*1.5+own*0.7)).b*0.6+texture2D(uLava,vec2(s*0.34+own*1.3,d*3.4)).b*0.4-0.44)*2.3;float body=reach*1.55-0.28+n*(0.95-reach*0.55)-die*(1.75-s*0.55)-(1.-smoothstep(0.,0.16,s))*0.5;a=smoothstep(0.05,0.24,body)*smoothstep(1.,0.90,out_)*smoothstep(go*1.12,go*1.12-0.14,s)*step(abs(x),1.);hot=smoothstep(0.62,1.12,body+n*0.2)*(1.-die*0.7);edge=1.-smoothstep(0.10,0.55,body);}else if(kind<2.5){float r=length(p),turn=atan(p.y,p.x)*0.15915,tooth=turn*11.+0.5,at=floor(tooth),f=abs(fract(tooth)-0.5)*2.;float odd=fract(sin((at+step(5.5,at)*-11.)*12.9898+own*7.1)*43758.5);float go=clamp01(k*4.),die=clamp01((k-0.20)/0.80),far=(0.46+0.50*odd*odd)*(0.45+0.55*go)*(1.+die*0.12);float n=(texture2D(uLava,vec2(turn*2.,r*0.7-k*0.5+own)).b-0.44)*1.6;float rim=mix(far,0.26*(0.5+0.5*go),smoothstep(0.,1.,pow(f,0.62))),hole=die*(0.30+0.62*far)+n*0.10*die;float body=rim-r;a=smoothstep(0.,0.045,body)*smoothstep(-0.03,0.05,r-hole*1.15+0.02*(1.-step(0.001,die)))*smoothstep(1.02,0.80,die+n*0.3);hot=smoothstep(0.03,0.20,body+(0.40-r)*0.45)*(1.-die*0.8);edge=1.-smoothstep(0.02,0.09,body);}else{float x=p.x/0.94,gum=0.50*(1.-x*x)-0.06,cell=clamp(floor(p.x/0.36+0.5),-2.,2.),c0=cell*0.36;float side=abs(cell),len=side>1.5?0.72:side>0.5?0.38:0.54,root=0.50*(1.-c0*c0*1.13)-0.06;float t=clamp01((root+0.03-p.y)/len),lean=c0*-0.24*t*t,wide=(side>1.5?0.165:0.150)*pow(max(1.-t,0.),0.68)*(0.90+0.10*t);float fang=min(wide-abs(p.x-c0-lean),gum+0.05-p.y),band=0.075*(1.-x*x)-abs(p.y-gum);float body=max(fang,band*step(abs(x),1.));a=smoothstep(0.,0.022,body)*smoothstep(1.,0.78,k);hot=smoothstep(0.01,0.07,fang+(c0+lean-p.x)*0.30)*smoothstep(-0.02,0.10,root-p.y)*step(0.,fang);edge=1.-smoothstep(0.012,0.045,body);}vec3 c=mix(uTint.rgb,vec3(1.,1.,1.),hot*0.92);c=mix(c,uTint.rgb*uTint.rgb*0.62,edge*0.75);a*=uTint.a*(0.80+0.20*hot);gl_FragColor=vec4(c*a,a*.96);}`});
// Силуэты заслонённых бойцов: EmberVeil.shader
const veil=(c,hi,hem)=>new THREE.ShaderMaterial({side:hem?THREE.DoubleSide:THREE.FrontSide,uniforms:{uView:G.uView},blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,depthWrite:false,depthFunc:THREE.GreaterDepth,stencilWrite:true,stencilRef:128,stencilFuncMask:128,stencilWriteMask:128,stencilFunc:THREE.NotEqualStencilFunc,stencilZPass:THREE.ReplaceStencilOp,vertexShader:`uniform vec4 uView;varying float up;varying vec3 vn,vp;
#include <skinning_pars_vertex>
void main(){vec3 objectNormal=normal,transformed=position;
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
vec3 w=(modelMatrix*vec4(transformed,1.)).xyz;up=clamp(w.y*.5,0.,1.);vn=mat3(modelMatrix)*objectNormal;vp=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
${hem?'vec2 way=(mat3(projectionMatrix*viewMatrix)*normalize(mat3(modelMatrix)*objectNormal)).xy*uView.xy;gl_Position.xy+=way/max(length(way),.0001)*(2.*max(1.1,uView.y*.0017)*gl_Position.w)/uView.xy;':''}
vec4 c=projectionMatrix*viewMatrix*vec4(w+normalize(cameraPosition-w)*.35,1.);gl_Position.z=c.z/c.w*gl_Position.w;}`,fragmentShader:`varying float up;varying vec3 vn,vp;void main(){gl_FragColor=vec4(${c});
${hem?'':`vec3 n=normalize(vn);float k=clamp(dot(n,vec3(-.30,.80,.52))*.62+.30,0.,1.),e=1.-clamp(dot(n,normalize(cameraPosition-vp)),0.,1.);k=clamp(k*k*(.62+.38*up)+e*e*.55,0.,1.);gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(${hi}),k);`}
gl_FragColor.a*=clamp((cameraPosition.y-9.)*.2,0.,1.);}`});
// Тень кроны из EmberLit.shader: качается вместе с деревом и пропускает солнце
const lace=new THREE.ShaderMaterial({uniforms:{uWind:G.uWind,uLava:G.uLava,uL:G.uL},vertexShader:`attribute vec4 color;varying vec3 p;varying float k;uniform vec4 uWind;
`+VERT.split('\n').filter(l=>l.startsWith('vec3 sway')||l.startsWith('vec3 flutter')).join('\n')+`
void main(){k=1.-color.a;vec4 w=modelMatrix*vec4(position,1.);w.xyz+=sway(w.xyz,k)+flutter(w.xyz,k);p=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`#include <packing>
varying vec3 p;varying float k;uniform vec4 uWind;uniform sampler2D uLava;uniform vec3 uL;
void main(){if(k>.07){vec2 q=vec2(p.x,-p.z)-vec2(uL.x,-uL.z)*(p.y/max(uL.y,.2));q+=sin(uWind.x*vec2(1.3,1.7)+q.yx*.9)*(.05*uWind.y);if(texture2D(uLava,q*.62).b+(texture2D(uLava,q*1.9+.4).b-.44)*.6>.54)discard;}gl_FragColor=packDepthToRGBA(gl_FragCoord.z);}`});
// Тень того, что растёт: EmberBloom.shader
const bloomed=u=>new THREE.ShaderMaterial({uniforms:{uTint:u.uTint,uFlash:u.uFlash,uLava:G.uLava},vertexShader:`attribute vec4 color;varying float a;varying vec3 p;uniform vec4 uTint,uFlash;void main(){a=color.a;vec4 w=modelMatrix*vec4(position,1.);if(a<=.5){float late=a*2.1,up=1.-clamp(uTint.a*1.7-late*.7,0.,1.),down=clamp(uFlash.a*1.5-late*.5,0.,1.);up=1.-up*up*up;w.y-=1.35*length(modelMatrix[1].xyz)*(1.-up-.12*sin(up*3.14159)+down*down);}p=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`#include <packing>
varying float a;varying vec3 p;uniform vec4 uTint,uFlash;uniform sampler2D uLava;void main(){if(a>.5&&(uTint.a*1.25<clamp((a-.55)/.45,0.,1.)||clamp((texture2D(uLava,vec2(p.x,-p.z)*1.3+p.y*vec2(.9,.6)).b-.15)*1.7,0.,1.)+.01<uFlash.a*1.02))discard;gl_FragColor=packDepthToRGBA(gl_FragCoord.z);}`});
shared[8]=veil('.03,.10,.34,.72','.52,.80,1.');shared[9]=veil('.24,.02,.05,.72','1.,.52,.36');shared[10]=solid({COVER:1});shared[11]=solid({SWAY:1,FIRM:1});
// EmberWater.shader
shared[99]=solid({WATER:1},THREE.DoubleSide);Object.assign(shared[99],{transparent:true,depthWrite:false});
// Сначала то, что заслоняет, потом силуэты, потом бойцы и земля, как в Gfx.cs
const order=k=>k===99?20.5:k===100?20:k===2||k===6||k>11?21:k===5?22:k===0||k===3||k===4?20:k===8||k===9?10:0;
const geos=new Map(),objs=new Map(),rigs=new Map();
// Герои с рисованной текстурой: вид 200 и дальше — обычный боец, 1000 и дальше — стоит на месте и заслоняет других
const skins=new Map(),grey=new THREE.DataTexture(new Uint8Array([128,128,128,255]),1,1);grey.needsUpdate=true;const sheets=new Map(),kits=new Map();const base=k=>k<200?k:k<1000?0:10;
const own=(m,sk)=>{const d=sk?{SKIN:1}:{},s=solid({...d,...(m.kind===1?{SWAY:1}:m.kind===11?{SWAY:1,FIRM:1}:m.kind===10?{COVER:1}:{})});if(sk){s.uniforms.uSkin=skins.get(sk)??{value:grey};s.uniforms.uKit=kits.get(sk)??{value:grey};}return s;};
const copy=v=>{const u=v.slice();return u.buffer.byteLength===u.byteLength?u.buffer:u.buffer.slice(u.byteOffset,u.byteOffset+u.byteLength)};
const flipZ=a=>{for(let i=2;i<a.length;i+=3)a[i]=-a[i];return a;};
const burn=k=>k===102?1:k===106?2:k===107?3:0;
// Контур бойца: EmberInk.shader. Вторая сетка на том же скелете, изнанкой наружу
const inks=[,1,2,3].map(who=>new THREE.ShaderMaterial({side:THREE.BackSide,transparent:false,blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,uniforms:{uView:G.uView,uWind:G.uWind},vertexShader:`uniform vec4 uView,uWind;
#include <skinning_pars_vertex>
void main(){vec3 objectNormal=normal,transformed=position;
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
vec3 out_=normalize(mat3(modelMatrix)*objectNormal),w=(modelMatrix*vec4(transformed,1.)).xyz+out_*.015;vec4 at=projectionMatrix*viewMatrix*vec4(w,1.);mat4 vp=projectionMatrix*viewMatrix;vec2 way=(mat3(vp)*out_).xy*uView.xy;
float wide=max(1.1,uView.y*${who>2?'.0018':'.0016'})*step(uWind.z,.5);at.xy+=way/max(length(way),.0001)*(2.*wide*at.w)/uView.xy;
vec4 back=vp*vec4(w-normalize(cameraPosition-w)*.3,1.);at.z=back.z/back.w*at.w;gl_Position=at;}`,fragmentShader:`uniform vec4 uWind;void main(){float beat=.5+.5*sin(uWind.x*4.);gl_FragColor=${who>2?'vec4(1.,.80+.10*beat,.22+.33*beat,.96)':who>1?'vec4(.17,.035,.03,.85)':'vec4(.03,.045,.13,.85)'};}`}));
inks[4]=veil('.55,.82,1.,.9','0.,0.,0.',1);inks[5]=veil('1.,.45,.36,.85','0.,0.,0.',1);
function line(m,slot,who,at){let o=m[slot];if(!who){if(o)o.visible=false;return;}
 if(!o){o=m[slot]=new THREE.SkinnedMesh(m.geometry,inks[who]);o.bind(m.skeleton,new THREE.Matrix4());o.boundingSphere=m.boundingSphere;o.matrixAutoUpdate=false;scene.add(o);}
 o.visible=true;o.renderOrder=at;o.material=inks[who];o.geometry=m.geometry;o.matrix.copy(m.matrix);o.matrixWorldNeedsUpdate=true;}
function inked(m,d,k){const live=d[k+17]>.998&&m.isSkinnedMesh;line(m,'rim',live&&(m.kind===8||m.kind===9)?m.kind-4:0,order(m.kind)+.05);line(m,'ink',live?d[k+3]>>3&3:0,21);}
function create(d,k,id){const kind=base(d[k+2]),g=geos.get(d[k+1]),r=rigs.get(id);let m;
 if(r&&r.length===1){m=new THREE.SkinnedMesh(g,kind>100?ghost(burn(kind)):shared[0]);m.bind(objs.get(r[0]).skeleton,new THREE.Matrix4());g.boundingSphere??g.computeBoundingSphere();m.boundingSphere=g.boundingSphere.clone();m.boundingSphere.radius*=1.6;}
 else if(r){m=new THREE.SkinnedMesh(g,shared[0]);const bones=[];for(let i=0;i<r.length;i+=9){const b=new THREE.Bone();b.position.set(r[i+1],r[i+2],r[i+3]);b.quaternion.set(r[i+4],r[i+5],r[i+6],r[i+7]);(r[i]<0?m:bones[r[i]]).add(b);bones.push(b);}m.updateMatrixWorld(true);m.bind(new THREE.Skeleton(bones),new THREE.Matrix4());bones.forEach((b,j)=>b.scale.setScalar(r[j*9+8]));g.boundingSphere??g.computeBoundingSphere();m.boundingSphere=g.boundingSphere.clone();m.boundingSphere.radius*=1.6;}
 else m=new THREE.Mesh(g,kind===2||kind===6?flat(kind===6):kind===100?solid({BLOOM:1}):kind===103?trail():kind===104?peril():kind===105?pool():kind===108?blaze():kind===109?slash():kind>100?ghost(burn(kind)):shared[kind]);
 m.kind=kind;if(kind===1&&!r)m.customDepthMaterial=lace;if(kind===100)m.customDepthMaterial=bloomed(m.material.uniforms);m.castShadow=!!(d[k+3]&1);m.receiveShadow=!!(d[k+3]&2);m.layers.set(d[k+3]&4?1:0);m.renderOrder=order(kind)+d[k+22]*.1;if(kind===5)m.frustumCulled=false;m.matrixAutoUpdate=false;scene.add(m);objs.set(id,m);return m;}
function objects(d,n){for(let i=0;i<n;i++){const k=i*24,id=d[k];let m=objs.get(id);if(d[k+1]<0){if(m){m.visible=false;if(m.ink)m.ink.visible=false;if(m.rim)m.rim.visible=false;}continue;}
 m??=create(d,k,id);m.visible=true;m.geometry=geos.get(d[k+1]);m.position.set(d[k+4],d[k+5],d[k+6]);m.quaternion.set(d[k+7],d[k+8],d[k+9],d[k+10]);m.scale.set(d[k+11],d[k+12],d[k+13]);m.updateMatrix();m.matrixWorldNeedsUpdate=true;
 if(m.kind>99){const u=m.material.uniforms;u.uTint.value.set(d[k+14],d[k+15],d[k+16],d[k+17]);u.uFlash.value.set(d[k+18],d[k+19],d[k+20],d[k+21]);}
 else if(m.kind===2||m.kind===6||m.kind>11)m.material.uniforms.uTint.value.set(d[k+14],d[k+15],d[k+16],d[k+17]);
 else if(m.kind!==base(d[k+2])||m.kind>7&&m.kind<10){m.kind=base(d[k+2]);m.own?.dispose();m.own=null;m.castShadow=!!(d[k+3]&1);m.layers.set(d[k+3]&4?1:0);m.renderOrder=order(m.kind);m.material=shared[m.kind];}
 else if(m.kind<2||m.kind>9){m.castShadow=!!(d[k+3]&1);const sk=d[k+2]>199?d[k+2]:0;if((m.sk??0)!==sk){m.sk=sk;m.own?.dispose();m.own=null;}const tinted=sk||d[k+21]!==0||d[k+17]!==1||d[k+14]<1||d[k+15]<1||d[k+16]!==1;if(tinted){m.own??=own(m,sk);m.material=m.own;m.own.uniforms.uTint.value.set(d[k+14],d[k+15],d[k+16],d[k+17]);m.own.uniforms.uFlash.value.set(d[k+18],d[k+19],d[k+20],d[k+21]);}else m.material=shared[m.kind];}
 if(m.ink||m.rim||d[k+3]>7||m.kind===8||m.kind===9)inked(m,d,k);}}
return{gl,scene,camera,guts:{THREE,G,sun,sunDir,objs},
 mesh(id,p,n,c,t,w,ix){const g=new THREE.BufferGeometry(),pos=flipZ(new Float32Array(copy(p))),count=pos.length/3;g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  if(n.length)g.setAttribute('normal',new THREE.BufferAttribute(flipZ(new Float32Array(copy(n))),3));
  let col=copy(c);if(!c.length)col=new Uint8Array(count*4).fill(255);else if(col.byteLength===count*16){const f=new Float32Array(col),u=new Uint8Array(count*4);for(let i=0;i<u.length;i++)u[i]=Math.max(0,Math.min(255,f[i]*255));col=u;}else col=new Uint8Array(col);g.setAttribute('color',new THREE.BufferAttribute(col,4,true));
  if(t.length)g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(copy(t)),2));
  if(w.length){const b=copy(w),f=new Float32Array(b),q=new Int32Array(b),si=new Uint8Array(count*4),sw=new Float32Array(count*4);for(let i=0;i<count;i++)for(let k=0;k<4;k++){sw[i*4+k]=f[i*8+k];si[i*4+k]=q[i*8+4+k];}g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4));}
  const src=new Int32Array(copy(ix)),dst=count>65535?new Uint32Array(src.length):new Uint16Array(src.length);for(let i=0;i<src.length;i+=3){dst[i]=src[i];dst[i+1]=src[i+2];dst[i+2]=src[i+1];}g.setIndex(new THREE.BufferAttribute(dst,1));
  if(t.length&&!w.length)for(const k of['position','uv','color'])g.attributes[k].setUsage(THREE.DynamicDrawUsage);else g.computeBoundingSphere();geos.set(id,g);},
 free(id){geos.get(id)?.dispose();geos.delete(id);},
 live(id,p,t,c,n){const g=geos.get(id),a=g.attributes;g.boundingSphere=everywhere;a.position.array.set(flipZ(new Float32Array(copy(p))));if(t.length){a.uv.array.set(new Float32Array(copy(t)));a.uv.needsUpdate=true;}if(n.length){a.normal.array.set(flipZ(new Float32Array(copy(n))));a.normal.needsUpdate=true;}a.color.array.set(new Uint8Array(copy(c)));a.position.needsUpdate=a.color.needsUpdate=true;},
 rig(id,v){rigs.set(id,new Float32Array(copy(v)));},
 param(kind,n,x,y,z,w){if(n==='_Grain')G.uGrain.value=x;else if(n==='_Rect')G.uRect.value.set(x,y,z,w);else if(n==='_Rain')G.uRain.value=x;else if(n==='_Lines')G.uLines.value.set(x,y,z,w);else if(n.startsWith('_Bend'))G['u'+n.slice(1)].value.set(x,y,z,w);},
 map(kind,n,src){if(n==='_Skin'||n==='_Kit'){if(n==='_Kit'){const had=sheets.get(src);if(had){kits.set(kind,had);return;}}const t=new THREE.Texture(src),u={value:grey};t.anisotropy=4;if(n==='_Kit'){sheets.set(src,u);kits.set(kind,u);}else skins.set(kind,u);const on=()=>{t.needsUpdate=true;u.value=t;};if(src.complete&&src.naturalWidth)on();else src.addEventListener('load',on);return;}if(kind>11&&kind<99){const m=shared[kind]??=far(),u=m.uniforms.uPic,t=new THREE.Texture(src);t.anisotropy=4;u.value?.dispose();u.value=t;const on=()=>{if(u.value!==t)return;t.needsUpdate=true;m.visible=true;};m.visible=false;if(src.complete&&src.naturalWidth)on();else src.addEventListener('load',on);return;}
  const own={_Map:G.uMap,_Kind:G.uKind}[n];if(own){own.value?.dispose();const w=src.width,h=src.height,d=new Uint8Array(w*h*4);for(let y=0;y<h;y++)d.set(src.raw.subarray((h-1-y)*w*4,(h-y)*w*4),y*w*4);const t=new THREE.DataTexture(d,w,h);t.magFilter=t.minFilter=THREE.LinearFilter;t.needsUpdate=true;own.value=t;return;}
  const t=new THREE.Texture(src);t.needsUpdate=true;if(n==='_Detail'){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;G.uDetail.value=t;}else if(n==='_Soil'){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;G.uSoil.value=t;}else if(n==='_Matter'){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;t.premultiplyAlpha=false;G.uMatter.value=t;}else if(n==='_Scar'){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;G.uScar.value=t;}else if(n==='_Lava'){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;G.uLava.value=t;}else G.uAtlas.value=t;},
 raw(id,w,h,v){let t=G.uTread.value;if(!t){t=new THREE.DataTexture(new Uint8Array(w*h),w,h,THREE.RedFormat);t.magFilter=t.minFilter=THREE.LinearFilter;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.unpackAlignment=1;G.uTread.value=t;}t.image.data.set(v);t.needsUpdate=true;},
 env(e){const q=e[18];G.uSun.value.set(e[0]*q,e[1]*q,e[2]*q);G.uSky.value.set(e[3],e[4],e[5]);G.uSide.value.set(e[6],e[7],e[8]);G.uLow.value.set(e[9],e[10],e[11]);scene.background=new THREE.Color(e[12],e[13],e[14]);sunDir.set(e[15],e[16],e[17]);G.uL.value.copy(sunDir).negate().normalize();sun.shadow.intensity=e[19];},
 size(w,h){gl.setSize(Math.round(w),Math.round(h),false);camera.aspect=w/h;},
 draw(o,n,b,bn,k){objects(o,n);for(let i=0;i<bn;){const m=objs.get(b[i]),c=b[i+1],s=m.skeleton.bones;s[0].position.set(b[i+2],b[i+3],b[i+4]);i+=5;for(let j=0;j<c;j++,i+=4)s[j].quaternion.set(b[i],b[i+1],b[i+2],b[i+3]);}
  camera.position.set(k[0],k[1],k[2]);camera.quaternion.set(k[3],k[4],k[5],k[6]);camera.fov=k[7];camera.near=k[8];camera.far=k[9];camera.updateProjectionMatrix();G.uHole.value.set(k[10],k[11],k[12],k[13]);G.uFire.value.set(k[16],k[17],k[18],k[19]);G.uFireC.value.set(k[20],k[21],k[22]);G.uEdge.value.set(k[72],k[73],k[74],k[75]);G.uOwn.value.set(k[76],k[77],k[78]);G.uCloud.value.set(k[80],k[81],k[82],k[83]);G.uFloor.value.set(k[84],k[85],k[86],k[87]);G.uWind.value.set(k[24],k[25],k[26],k[23]);G.uView.value.set(canvas.width,canvas.height,k[29],0);for(let i=0;i<10;i++)G.uGap.value[i].fromArray(k,32+i*4);
  aim(k);shadows(k[27]);gl.render(scene,camera);}
};}
