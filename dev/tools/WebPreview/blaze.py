# переносит картины, нарисованные шейдером на плоском листе, в world.js, из шейдера Unity в GLSL:
# EmberBlaze.shader (живое пламя костров и чаш) и EmberSlash.shader (следы ударов). Запускать после каждой правки этих шейдеров.
import re
P='/root/ember/tools/WebPreview/wwwroot/world.js';s=open(P,encoding='utf-8').read()
def picture(name):
    b=open(f'/root/ember/UnityProject/Assets/Resources/Shaders/{name}.shader',encoding='utf-8').read();b=b[b.index('// начало картины'):b.index('// конец картины')]
    b=re.sub(r'//.*','',b).replace('_Wind.x','uWind.x').replace('_Shade','uLava').replace('_Tint','uTint').replace('_Flash','uFlash').replace('i.uv','u')
    b=re.sub(r'\bhalf3\b|\bfloat3\b','vec3',b);b=re.sub(r'\bfloat2\b|\bhalf2\b','vec2',b);b=re.sub(r'\bhalf\b','float',b);b=b.replace('atan2(','atan(')
    b=re.sub(r'\btex2D\b','texture2D',b);b=re.sub(r'\blerp\b','mix',b);b=re.sub(r'\bfrac\b','fract',b);b=re.sub(r'saturate\(','clamp01(',b)
    b=re.sub(r'(?<![\w.])(\d+)(?![\w.])',r'\1.',b);b=re.sub(r'\s+',' ',b);return re.sub(r' ?([=+\-*/(),;{}<>?:]) ?',r'\1',b).strip()
TURN="vec3 side=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),up=normalize(mix(vec3(0.,1.,0.),vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]),.45));u=position.xy;gl_Position=projectionMatrix*viewMatrix*vec4(modelMatrix[3].xyz+side*(u.x*length(modelMatrix[0].xyz))+up*(u.y*length(modelMatrix[1].xyz)),1.);"
FLAT="u=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);"
for name,what,func,kind,vert,cover in(('EmberBlaze','живое пламя','blaze',108,TURN,'.94'),('EmberSlash','следы ударов','slash',109,FLAT,'.96')):
    code=f"// {name}.shader: {what}\nconst {func}=()=>new THREE.ShaderMaterial({{...over,uniforms:{{uWind:G.uWind,uLava:G.uLava,uTint:{{value:new THREE.Vector4(1,1,1,1)}},uFlash:v4()}},vertexShader:'varying vec2 u;void main(){{{vert}}}',fragmentShader:`varying vec2 u;uniform vec4 uWind,uTint,uFlash;uniform sampler2D uLava;float clamp01(float v){{return clamp(v,0.,1.);}}\nvoid main(){{{picture(name)}gl_FragColor=vec4(c*a,a*{cover});}}`}});\n"
    if f'// {name}.shader' in s: s=re.sub(rf'// {name}\.shader.*?\n(?=// )',lambda m:code,s,count=1,flags=re.S)
    else:
        assert '// Силуэты заслонённых' in s;s=s.replace('// Силуэты заслонённых',code+'// Силуэты заслонённых',1);a='kind===108?blaze():';assert a in s;s=s.replace(a,a+f'kind==={kind}?{func}():',1)
    print(name,len(code))
open(P,'w',encoding='utf-8').write(s)
