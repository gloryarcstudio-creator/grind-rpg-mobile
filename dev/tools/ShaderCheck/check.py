# Проверяет синтаксис шейдеров без Unity: подставляет заглушки вместо её файлов и компилирует glslangValidator.
import re, os, subprocess, sys, tempfile
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../UnityProject/Assets/Resources/Shaders/')
STUB = '''
#define tex2Dlod(s, c) tex2D(s, (c).xy) // glslang не знает tex2Dlod
#define fixed half
#define fixed3 half3
#define fixed4 half4
float4x4 unity_ObjectToWorld, unity_WorldToObject, UNITY_MATRIX_VP; float3 _WorldSpaceCameraPos; float4 _ScreenParams, _WorldSpaceLightPos0; half4 _LightColor0;
struct appdata_full { float4 vertex : POSITION; float4 tangent : TANGENT; float3 normal : NORMAL; float4 texcoord : TEXCOORD0; float4 color : COLOR; };
struct SurfaceOutput { half3 Albedo; half3 Normal; half3 Emission; half Specular; half Gloss; half Alpha; };
float4 UnityObjectToClipPos(float4 p) { return mul(UNITY_MATRIX_VP, mul(unity_ObjectToWorld, p)); }
'''
bad = 0
for f in sorted(os.listdir(D)):
    if not f.endswith('.shader'): continue
    s = open(D + f).read(); body = s[s.index('CGPROGRAM') + 9:s.index('ENDCG')]
    surf = re.search(r'#pragma surface (\w+) (\w+)(.*)', body)
    body = re.sub(r'#pragma.*', '', body).replace('#include "UnityCG.cginc"', '')
    body = re.sub(r'#include "(\w+\.cginc)"', lambda m: open(D + m[1]).read(), body)
    if surf:
        fields = re.search(r'struct Input\s*\{(.*?)\}', body, re.S)[1]
        names = re.findall(r'(\w+)(?:\s*:\s*\w+)?;', fields)
        vs = 'vert(v);' if 'vertex:vert' in surf[3] else ''
        fill = ' '.join({'color': 'IN.color = i.color;', 'worldPos': 'IN.worldPos = i.wp;', 'worldNormal': 'IN.worldNormal = i.n;', 'viewDir': 'IN.viewDir = _WorldSpaceCameraPos - i.wp;', 'screenPos': 'IN.screenPos = i.pos;'}[n] for n in names)
        soft = 'fixed4 q = c; soft(IN, o, q); c = q;' if 'finalcolor:soft' in surf[3] else ''
        body += '''
struct V2F { float4 pos : SV_POSITION; float4 color : COLOR; float3 wp : TEXCOORD1; float3 n : TEXCOORD2; };
V2F mainv (appdata_full v) { V2F o; %s o.pos = UnityObjectToClipPos(v.vertex); o.color = v.color; o.wp = mul(unity_ObjectToWorld, v.vertex).xyz; o.n = mul((float3x3)unity_ObjectToWorld, v.normal); return o; }
half4 mainf (V2F i) : SV_Target { Input IN; %s SurfaceOutput o; o.Albedo = 0; o.Normal = i.n; o.Emission = 0; o.Specular = 0; o.Gloss = 0; o.Alpha = 0; surf(IN, o); half4 c = Lighting%s(o, _WorldSpaceLightPos0.xyz, 1); c.rgb += o.Emission; %s return c; }
''' % (vs, fill, surf[2], soft)
        entry = ('mainv', 'mainf')
    else: entry = ('vert', 'frag')
    props = re.search(r'Properties\s*\{(.*?)\n    \}|Properties \{(.*?)\}\n', s, re.S)
    for name in re.findall(r'(_\w+) \("', s[:s.index('SubShader')]):
        if not re.search(r'\b' + name + r'\b', body): print(f, 'свойство не используется:', name)
    for e, st in zip(entry, ('vert', 'frag')):
        p = os.path.join(tempfile.mkdtemp(), 'x.' + st); open(p, 'w').write(STUB + body)
        r = subprocess.run(['glslangValidator', '-D', '-V', '-e', e, '--source-entrypoint', e, '--auto-map-bindings', '--auto-map-locations', '-o', '/dev/null', p], capture_output=True, text=True)
        ok = r.returncode == 0; bad += not ok
        print(f, st, 'ок' if ok else '\n' + r.stdout[-1500:])
    if s.count('{') != s.count('}'): print(f, 'скобки не сходятся'); bad += 1
sys.exit(bad > 0)
