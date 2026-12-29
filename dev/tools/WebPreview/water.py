# переносит воду и лёд в world.js: из шейдеров Unity в GLSL
import re
P='/root/ember/tools/WebPreview/wwwroot/world.js';s=open(P).read()
src=open('/root/ember/UnityProject/Assets/Resources/Shaders/EmberWater.shader').read()
b=src[src.index('float2 p = IN.worldPos.xz;'):src.index('            o.Albedo = lerp')]
b=re.sub(r'//.*','',b)
b=b.replace('IN.worldPos.xz','vec2(vP.x,-vP.z)').replace('IN.color.r','vC.r').replace('_Wind.x','uWind.x').replace('_WorldSpaceCameraPos - IN.worldPos','cameraPosition-vP').replace('_Rain','uRain').replace('_Lava','uLava')
b=re.sub(r'\bhalf3\b|\bfloat3\b','vec3',b);b=re.sub(r'\bfloat2\b|\bhalf2\b','vec2',b);b=re.sub(r'\bhalf\b','float',b)
b=re.sub(r'\btex2D\b','texture2D',b);b=re.sub(r'\blerp\b','mix',b);b=re.sub(r'\bfrac\b','fract',b)
b=re.sub(r'saturate\(','clamp01(',b)
b=re.sub(r'(?<![\w.])(\d+)(?![\w.])',r'\1.',b)     # целые числа в дробные
b=b.replace('vec3 c =','c =').replace('float a =','float a =')
b=re.sub(r'\s+',' ',b);b=re.sub(r' ?([=+\-*/(),;{}<>]) ?',r'\1',b)
b+='float damp2=damp;c=mix(vec3(.12,.08,.05),c,pool);clear=mix(damp*.42,max(foam,mix(.76,.97,smoothstep(0.,1.1,deep))),pool);'.replace('float damp2=damp;','')
mark='// вода'
code='#elif defined(WATER)\n'+b+'\n'
if '#elif defined(WATER)' in s: s=re.sub(r'#elif defined\(WATER\)\n.*?\n(?=#elif !defined\(GRASS\))',lambda m:code,s,flags=re.S)
else:
    s=s.replace('#elif !defined(GRASS)\nfloat hot=0.;',code+'#elif !defined(GRASS)\nfloat hot=0.;',1)
    s=s.replace('float glow=0.;\n#ifdef GROUND','float glow=0.,clear=1.;\n#ifdef GROUND',1)
    s=s.replace("+.3*(1.-exp(-max(o-.7,0.)/.3)),1.);}`;","+.3*(1.-exp(-max(o-.7,0.)/.3)),clear);}`;",1)
    s=s.replace('uniform vec4 uWind,uGap[10],uView;','uniform vec4 uWind,uGap[10],uView;uniform float uRain;float clamp01(float v){return clamp(v,0.,1.);}',1)
    s=s.replace('uTread:{value:null}};','uTread:{value:null},uRain:{value:0}};',1)
    s=s.replace('// Сначала то, что заслоняет, потом силуэты',"// EmberWater.shader\nshared[99]=solid({WATER:1},THREE.DoubleSide);Object.assign(shared[99],{transparent:true,depthWrite:false});\n// Сначала то, что заслоняет, потом силуэты",1)
    s=s.replace("else if(n==='_Lines')","else if(n==='_Rain')G.uRain.value=x;else if(n==='_Lines')",1)
    s=s.replace('map(kind,n,src){if(kind>11){','map(kind,n,src){if(kind>11&&kind<99){',1)
def glsl(b):
    b=re.sub(r'//.*','',b).replace('UNITY_BRANCH','').replace('_WorldSpaceCameraPos - IN.worldPos','vec3(cameraPosition.x-vP.x,cameraPosition.y-vP.y,vP.z-cameraPosition.z)')
    b=b.replace('_Wind.x','uWind.x').replace('_Lava','uLava').replace('_Cloud','uCloud')
    b=re.sub(r'\bhalf3\b|\bfloat3\b','vec3',b);b=re.sub(r'\bfloat2\b|\bhalf2\b','vec2',b);b=re.sub(r'\bhalf\b','float',b)
    b=re.sub(r'\btex2Dgrad\b','textureGrad',b);b=re.sub(r'\btex2D\b','texture2D',b);b=re.sub(r'\blerp\b','mix',b);b=re.sub(r'\bfrac\b','fract',b);b=re.sub(r'\bdd([xy])\(',lambda m:'dFd'+m[1]+'(',b)
    b=re.sub(r'saturate\(','clamp01(',b);b=re.sub(r'(?<![\w.])(\d+)(?![\w.])',r'\1.',b);b=re.sub(r'\s+',' ',b);return re.sub(r' ?([=+\-*/(),;{}<>]) ?',r'\1',b).strip()
# лёд и позёмка перевала живут в земле
src=open('/root/ember/UnityProject/Assets/Resources/Shaders/EmberGround.shader').read()
g=src[src.index('half ice = snow * kind.g;'):src.index('            half3 glow = 0;')]
code='/*лёд*/'+glsl(g)+'/*лёд всё*/\n'
if '/*лёд*/' in s: s=re.sub(r'/\*лёд\*/.*?/\*лёд всё\*/\n',lambda m:code,s,flags=re.S)
else:
    a='trod*loose)*(1.+slope*loose*.55);\n';assert s.count(a)==1;s=s.replace(a,a+code)
open(P,'w').write(s);print(code[:1200])
