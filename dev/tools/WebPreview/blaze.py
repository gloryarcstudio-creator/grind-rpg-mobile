# переносит EmberBlaze.shader (живое пламя костров и чаш) в world.js: из шейдера Unity в GLSL
import re
P='/root/ember/tools/WebPreview/wwwroot/world.js';s=open(P).read()
b=open('/root/ember/UnityProject/Assets/Resources/Shaders/EmberBlaze.shader').read()
b=b[b.index('float t = _Wind.x'):b.index('// конец картины')]
b=re.sub(r'//.*','',b).replace('_Wind.x','uWind.x').replace('_Shade','uLava').replace('_Tint','uTint').replace('_Flash','uFlash').replace('i.uv','u')
b=re.sub(r'\bhalf3\b|\bfloat3\b','vec3',b);b=re.sub(r'\bfloat2\b|\bhalf2\b','vec2',b);b=re.sub(r'\bhalf\b','float',b)
b=re.sub(r'\btex2D\b','texture2D',b);b=re.sub(r'\blerp\b','mix',b);b=re.sub(r'\bfrac\b','fract',b);b=re.sub(r'saturate\(','clamp01(',b)
b=re.sub(r'(?<![\w.])(\d+)(?![\w.])',r'\1.',b);b=re.sub(r'\s+',' ',b);b=re.sub(r' ?([=+\-*/(),;{}<>?:]) ?',r'\1',b).strip()
code="// EmberBlaze.shader: живое пламя\nconst blaze=()=>new THREE.ShaderMaterial({...over,uniforms:{uWind:G.uWind,uLava:G.uLava,uTint:{value:new THREE.Vector4(1,1,1,1)},uFlash:v4()},vertexShader:'varying vec2 u;void main(){vec3 side=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),up=normalize(mix(vec3(0.,1.,0.),vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]),.45));u=position.xy;gl_Position=projectionMatrix*viewMatrix*vec4(modelMatrix[3].xyz+side*(u.x*length(modelMatrix[0].xyz))+up*(u.y*length(modelMatrix[1].xyz)),1.);}',fragmentShader:`varying vec2 u;uniform vec4 uWind,uTint,uFlash;uniform sampler2D uLava;float clamp01(float v){return clamp(v,0.,1.);}\nvoid main(){"+b+"gl_FragColor=vec4(c*a,a*.94);}`});\n"
if '// EmberBlaze.shader' in s: s=re.sub(r'// EmberBlaze\.shader.*?\n(?=// Силуэты)',lambda m:code,s,flags=re.S)
else:
    s=s.replace('// Силуэты заслонённых',code+'// Силуэты заслонённых',1);a='kind===105?pool():';assert a in s;s=s.replace(a,a+'kind===108?blaze():',1)
open(P,'w').write(s);print(code[:1200])
