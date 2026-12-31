"""Собирает шейдеры так же, как Unity: разворачивает surface-шейдер в проходы и подключает настоящие файлы CGIncludes.
Сами файлы (лицензия MIT) в архив не входят: git clone --depth 1 https://github.com/TwoTailsGames/Unity-Built-in-Shaders
python3 full.py ПАПКА/CGIncludes      (нужен glslangValidator из пакета glslang-tools)"""
import re, os, subprocess, sys, tempfile
INC = os.path.abspath(sys.argv[1]); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../UnityProject/Assets/Resources/Shaders/'); bad = 0
TOOL = '#define tex2Dlod(s, c) tex2D(s, (c).xy) // glslang этой функции не знает, в Unity она есть\n'
HEAD = TOOL + '''#include "HLSLSupport.cginc"
#include "UnityShaderVariables.cginc"
#include "UnityShaderUtilities.cginc"
#include "UnityCG.cginc"
#include "Lighting.cginc"
#include "AutoLight.cginc"
#define INTERNAL_DATA
#define WorldReflectionVector(data,normal) data.worldRefl
#define WorldNormalVector(data,normal) normal
'''
# Поля Input: что Unity кладёт в каждое
FILL = {'uv_Skin': 'surfIN.uv_Skin = IN.pack0.xy;', 'color': 'surfIN.color = IN.color;', 'worldPos': 'surfIN.worldPos = worldPos;', 'worldNormal': 'surfIN.worldNormal = IN.worldNormal;',
        'viewDir': 'surfIN.viewDir = normalize(UnityWorldSpaceViewDir(worldPos));', 'screenPos': 'surfIN.screenPos = IN.screenPos;', 'burns': 'surfIN.burns = IN.pack0.z;'}
# Проходы и ключевые слова: солнце с тенью и без, дополнительный свет, карта теней
PASSES = [('FORWARDBASE', ['DIRECTIONAL']), ('FORWARDBASE', ['DIRECTIONAL', 'SHADOWS_SCREEN', 'LIGHTPROBE_SH']), ('FORWARDBASE', ['DIRECTIONAL', 'SHADOWS_SCREEN', 'INSTANCING_ON']),
          ('FORWARDADD', ['POINT']), ('FORWARDADD', ['DIRECTIONAL', 'SHADOWS_SCREEN']), ('SHADOWCASTER', ['SHADOWS_DEPTH']), ('SHADOWCASTER', ['SHADOWS_DEPTH', 'INSTANCING_ON'])]

def expand(body, model, opts, shadow):
    names = re.findall(r'(\w+)(?:\s*:\s*\w+)?;', re.search(r'struct Input\s*\{(.*?)\}', body, re.S)[1])
    own = 'out Input' in body      # свои поля Input, посчитанные в вершинах, Unity передаёт сама
    vs = 'Input custom; vert(v, custom); o.pack0.z = custom.burns;' if own else 'vert(v);' if 'vertex:vert' in opts else ''
    fill = ' '.join(FILL[n] for n in names if not (shadow and n == 'screenPos'))
    extra = '' if shadow else ' float4 screenPos : TEXCOORD2; half3 sh : TEXCOORD3; UNITY_LIGHTING_COORDS(4,5)'
    skin = 'uv_Skin' in names      # Unity сама заводит _Skin_ST и передаёт развёртку
    s = body + ('\nfloat4 _Skin_ST;' if skin else '') + '''
struct v2f_surf { ''' + ('float4 pack0 : TEXCOORD0; ' if skin else '') + ('V2F_SHADOW_CASTER;' if shadow else 'UNITY_POSITION(pos);') + ''' float3 worldNormal : TEXCOORD6; float3 worldPos : TEXCOORD7; float4 color : COLOR0;''' + extra + ''' UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };
v2f_surf vert_surf (appdata_full v) {
  UNITY_SETUP_INSTANCE_ID(v); v2f_surf o; UNITY_INITIALIZE_OUTPUT(v2f_surf,o); UNITY_TRANSFER_INSTANCE_ID(v,o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
  ''' + vs + '''
  float3 worldPos = mul(unity_ObjectToWorld, v.vertex).xyz; float3 worldNormal = UnityObjectToWorldNormal(v.normal);
  o.worldPos.xyz = worldPos; o.worldNormal = worldNormal; o.color = v.color;
  ''' + ('o.pack0.xy = v.texcoord.xy * _Skin_ST.xy + _Skin_ST.zw; ' if skin else '') + ('TRANSFER_SHADOW_CASTER_NORMALOFFSET(o)' if shadow else 'o.pos = UnityObjectToClipPos(v.vertex); o.screenPos = ComputeScreenPos(o.pos); UNITY_TRANSFER_LIGHTING(o,v.texcoord1.xy);') + '''
  return o; }
fixed4 frag_surf (v2f_surf IN) : SV_Target {
  UNITY_SETUP_INSTANCE_ID(IN); UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
  Input surfIN; UNITY_INITIALIZE_OUTPUT(Input,surfIN); float3 worldPos = IN.worldPos.xyz;
  ''' + ('fixed3 lightDir = normalize(UnityWorldSpaceLightDir(worldPos));' if not shadow else '') + fill + '''
  SurfaceOutput o; UNITY_INITIALIZE_OUTPUT(SurfaceOutput,o); o.Albedo = 0.0; o.Emission = 0.0; o.Specular = 0.0; o.Alpha = 0.0; o.Gloss = 0.0; o.Normal = IN.worldNormal;
  surf (surfIN, o);
'''
    if shadow: return s + '  SHADOW_CASTER_FRAGMENT(IN) }'
    s += '''  UNITY_LIGHT_ATTENUATION(atten, IN, worldPos) fixed4 c = 0;
  #ifdef UNITY_PASS_FORWARDBASE
  c.rgb += o.Albedo * IN.sh; c.rgb += o.Emission;
  #endif
  c += Lighting%s (o, lightDir, atten); c.a = o.Alpha;
''' % model
    if 'finalcolor:soft' in opts: s += '  soft (surfIN, o, c);\n'
    return s + '  UNITY_OPAQUE_ALPHA(c.a); return c; }'

def run(name, code, entry, stage, defs):
    global bad
    d = tempfile.mkdtemp(); p = os.path.join(d, 'x.' + stage); open(p, 'w').write(code)
    r = subprocess.run(['glslangValidator', '-D', '-V', '-e', entry, '--source-entrypoint', entry, '--auto-map-bindings', '--auto-map-locations', '-I' + INC, '-I' + D, *['-D' + x for x in defs], '-o', '/dev/null', p], capture_output=True, text=True)
    out = '\n'.join(l for l in r.stdout.split('\n') if 'ERROR' in l)
    if r.returncode: bad += 1; print('ОШИБКА', name, stage, ' '.join(defs)); print(out[:900])
    return r.returncode == 0

for f in sorted(os.listdir(D)):
    if not f.endswith('.shader'): continue
    s = open(D + f).read(); body = s[s.index('CGPROGRAM') + 9:s.index('ENDCG')]; surf = re.search(r'#pragma surface (\w+) (\w+)(.*)', body); clean = re.sub(r'#pragma.*', '', body); good = 0; total = 0
    base = ['SHADER_API_D3D11=1', 'SHADER_TARGET=30', 'UNITY_VERSION=60000085', 'SHADER_STAGE_X=1']
    if surf:
        for ps, keys in PASSES:
            if ps == 'FORWARDADD' and 'noforwardadd' in surf[3]: continue
            if ps == 'SHADOWCASTER' and 'addshadow' not in surf[3]: continue
            code = HEAD + expand(clean, surf[2], surf[3], ps == 'SHADOWCASTER')
            for e, st in (('vert_surf', 'vert'), ('frag_surf', 'frag')): total += 1; good += run(f, code, e, st, base + ['UNITY_PASS_' + ps + '=1'] + [k + '=1' for k in keys])
    else:
        for part in re.findall(r'CGPROGRAM(.*?)ENDCG', s, re.S):
            keys = ['UNITY_PASS_SHADOWCASTER=1', 'SHADOWS_DEPTH=1'] if 'multi_compile_shadowcaster' in part else []
            for e, st in (('vert', 'vert'), ('frag', 'frag')): total += 1; good += run(f, '#include "HLSLSupport.cginc"\n#include "UnityShaderVariables.cginc"\n#include "UnityShaderUtilities.cginc"\n' + re.sub(r'#pragma.*', '', part), e, st, base + keys)
    print(f, f'{good} из {total}')
sys.exit(bad > 0)
