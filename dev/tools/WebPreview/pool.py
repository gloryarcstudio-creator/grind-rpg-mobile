# переносит EmberPool.shader (лужи яда, угли, могилы) в world.js: из шейдера Unity в GLSL
import re
P='/root/ember/tools/WebPreview/wwwroot/world.js';s=open(P).read()
b=open('/root/ember/UnityProject/Assets/Resources/Shaders/EmberPool.shader').read()
b=b[b.index('float t = _Wind.x'):b.index('// конец картины')]
b=re.sub(r'//.*','',b).replace('_Wind.x','uWind.x').replace('_Shade','uLava').replace('_Tint','uTint').replace('_Flash','uFlash').replace('i.uv','u')
b=re.sub(r'\bhalf3\b|\bfloat3\b','vec3',b);b=re.sub(r'\bfloat2\b|\bhalf2\b','vec2',b);b=re.sub(r'\bhalf\b','float',b)
b=re.sub(r'\btex2D\b','texture2D',b);b=re.sub(r'\blerp\b','mix',b);b=re.sub(r'\bfrac\b','fract',b);b=re.sub(r'saturate\(','clamp01(',b)
b=re.sub(r'(?<![\w.])(\d+)(?![\w.])',r'\1.',b);b=re.sub(r'\s+',' ',b);b=re.sub(r' ?([=+\-*/(),;{}<>?:]) ?',r'\1',b).strip()
code="// EmberPool.shader: лужи яда, угли и могилы\nconst pool=()=>new THREE.ShaderMaterial({...over,uniforms:{uWind:G.uWind,uLava:G.uLava,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:{value:new THREE.Vector4(1,1,0,1)}},vertexShader:'varying vec2 u;varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);u=uv;w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',fragmentShader:`varying vec2 u;varying vec3 w;uniform vec4 uWind,uTint,uFlash;uniform sampler2D uLava;float clamp01(float v){return clamp(v,0.,1.);}\nvoid main(){vec3 to=vec3(cameraPosition.x-w.x,cameraPosition.y-w.y,w.z-cameraPosition.z);vec2 p=vec2(w.x,-w.z);"+b+"gl_FragColor=vec4(c,a);}`});\n"
if '// EmberPool.shader' in s: s=re.sub(r'// EmberPool\.shader.*?\n(?=// Силуэты)',lambda m:code,s,flags=re.S)
else:
    s=s.replace('// Силуэты заслонённых',code+'// Силуэты заслонённых',1);a='kind===104?peril():';assert a in s;s=s.replace(a,a+'kind===105?pool():',1)
open(P,'w').write(s);print(code[:900])
