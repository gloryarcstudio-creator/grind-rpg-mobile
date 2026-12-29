// То, что разлилось или раскрылось на земле: лужа яда, тлеющая земля и могила, из которой лезут мертвецы. Место и размер даёт Pools.cs.
// _Tint — цвет света, альфа — насколько видно. _Flash: x — жар, готовность, y — радиус, z — что это: 0 яд, 1 угли, 2 могила, w — во сколько раз яма сплющена.
Shader "Ember/Pool"
{
    Properties
    {
        _Tint ("Light", Color) = (0.6,1,0.3,1)
        _Flash ("Heat, size, kind, squash", Vector) = (1,1,0,1)
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Blend One OneMinusSrcAlpha
        ZWrite Off
        Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            half4 _Tint;
            float4 _Flash;
            float4 _Wind;
            sampler2D _Shade;

            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 world : TEXCOORD1; };

            v2f vert (appdata v)
            {
                v2f o;
                o.world = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                o.pos = UnityWorldToClipPos(o.world);
                o.uv = v.uv;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float3 to = _WorldSpaceCameraPos - i.world;
                float2 p = i.world.xz;
                // начало картины: отсюда tools/WebPreview/pool.py переносит её в превью
                float t = _Wind.x, size = _Flash.y, kind = _Flash.z, heat = _Flash.x;
                float2 m = i.uv * (size + 0.4);
                float r = length(m);
                float2 way = m / max(r, 0.001);
                float2 home = p - m * float2(1, _Flash.w);
                // Берег неровный, у каждой лужи свой
                float edge = size * (0.955 + 0.2 * (tex2D(_Shade, home * 0.37 + way * 0.14).b - 0.44)), d = edge - r;
                float2 drift = kind < 0.5 ? float2(0.013, 0.009) : float2(0, 0);
                float scale = kind < 0.5 ? 0.16 : kind < 1.5 ? 0.30 : 0.42;
                half3 s = tex2D(_Shade, p * scale + t * drift).rgb;
                half slow = tex2D(_Shade, p * scale * 1.7 - t * drift * 1.3 + s.b * 0.13 + 0.37).b;
                half inside = smoothstep(-0.02, 0.02, d), sun = dot(way, float2(-0.5, 0.86)), a = 0, k;
                half3 c = half3(0, 0, 0);
                if (kind < 0.5)
                {
                    // Яд: густая жижа с разводами, светлая у берега, в ней зреют и лопаются пузыри
                    half thick = s.b * 0.55 + slow * 0.45;
                    c = lerp(half3(0.04, 0.22, 0.06), half3(0.21, 0.60, 0.08), smoothstep(0.30, 0.58, thick));
                    c = lerp(c, half3(0.36, 0.80, 0.14), exp(-max(d, 0) * 2.6) * 0.8);
                    k = 1 - smoothstep(0.004, 0.04, abs(slow - 0.47)); c = lerp(c, _Tint.rgb, k * 0.55);
                    float2 g = p * 1.45, cell = floor(g);
                    float h = frac(sin(dot(cell, float2(127.1, 311.7))) * 43758.5453), h2 = frac(h * 57.31), age = frac(t * (0.32 + 0.3 * h) + h2), wide = 0.06 + 0.24 * age;
                    float2 q = frac(g) - 0.5 - (float2(h, h2) - 0.5) * 0.36;
                    float e = length(q) / wide;
                    half room = smoothstep(0.12, 0.3, d) * step(0.35, frac(h * 91.7)), whole = step(age, 0.88);
                    k = (1 - smoothstep(0.92, 1, e)) * whole * room; c = lerp(c, lerp(half3(0.20, 0.58, 0.09), half3(0.80, 1, 0.42), smoothstep(0.45, 0.98, e)), k);
                    k = (1 - smoothstep(0.16, 0.26, length(q / wide - float2(-0.34, 0.40)))) * whole * room; c = lerp(c, half3(1, 1, 0.9), k);
                    float burst = (age - 0.88) / 0.12;
                    k = (1 - smoothstep(0.02, 0.06, abs(length(q) - 0.30 - 0.12 * burst))) * (1 - whole) * room * (1 - burst); c = lerp(c, half3(0.80, 1, 0.42), k);
                    // Толщина: край вздут, со стороны солнца блестит
                    k = 1 - smoothstep(0.09, 0.15, d); c = lerp(c, lerp(half3(0.30, 0.66, 0.10), half3(0.92, 1, 0.55), saturate(0.55 + 0.6 * sun)), k);
                    k = smoothstep(0.14, 0.18, d) * (1 - smoothstep(0.20, 0.30, d)) * saturate(0.4 - sun); c = lerp(c, half3(0.02, 0.12, 0.05), k * 0.6);
                    k = smoothstep(0.17, 0.21, d) * (1 - smoothstep(0.26, 0.31, d)) * smoothstep(0.72, 0.9, sun); c = lerp(c, half3(1, 1, 0.92), k * 0.85);
                    a = inside * 0.95; c *= a;
                    k = (1 - inside) * exp(min(d, 0) * 9) * 0.55; c = lerp(c, half3(0.02, 0.09, 0.03), k); a = lerp(a, 1, k);
                }
                else if (kind < 1.5)
                {
                    // Угли: чёрная корка трескается, в трещинах ходит жар, край догорает
                    half blow = saturate(0.35 + slow * 1.1 + 0.18 * sin(t * 3 + s.g * 40)) * heat;
                    c = lerp(half3(0.10, 0.06, 0.06), half3(0.30, 0.17, 0.13), s.g);
                    k = 1 - smoothstep(0.02, 0.10 + 0.34 * blow, s.r); c = lerp(c, half3(1, 0.30, 0.04), k * saturate(heat * 1.5));
                    k = 1 - smoothstep(0, 0.03 + 0.17 * blow, s.r); c = lerp(c, half3(1, 0.80, 0.34), k * saturate(heat * 1.5));
                    k = exp(-max(d, 0) * 5) * heat; c = lerp(c, half3(1, 0.36, 0.05), k * 0.75);
                    k = (1 - smoothstep(0.04, 0.11, d)) * heat; c = lerp(c, half3(1, 0.84, 0.42), k);
                    a = inside * 0.94; c *= a;
                    k = (1 - inside) * exp(min(d, 0) * 7) * 0.7; c = lerp(c, half3(0.10, 0.03, 0.02), k); a = lerp(a, 1, k);
                    c += half3(1, 0.34, 0.06) * (1 - inside) * exp(min(d, 0) * 4.5) * 0.38 * heat;
                }
                else
                {
                    // Могила: видно дальнюю стенку из слоёв земли и дно, где клубится свет
                    float deep = 0.46 * size;
                    float2 far = m - to.xz / max(to.y, 0.1) * deep * float2(1, 1 / _Flash.w);
                    float below = edge * 0.93 - length(far);
                    half fell = saturate(d / max(d - min(below, 0), 0.001));
                    half3 wall = lerp(half3(0.44, 0.32, 0.22), half3(0.10, 0.07, 0.07), smoothstep(0, 0.9, fell)) * (0.80 + 0.35 * s.g);
                    wall *= 1 - 0.45 * (1 - smoothstep(0.02, 0.09, s.r)) - 0.3 * smoothstep(0.35, 0.5, frac(fell * 2.6 + s.b * 0.8)) * (1 - smoothstep(0.5, 0.65, frac(fell * 2.6 + s.b * 0.8)));
                    half mist = smoothstep(0.34, 0.66, tex2D(_Shade, far * 0.20 + home * 0.31 + t * float2(0.05, 0.034)).b * 0.6 + slow * 0.4);
                    half3 bottom = lerp(half3(0.01, 0.07, 0.05), _Tint.rgb, mist * (0.3 + 0.6 * heat));
                    wall += _Tint.rgb * fell * fell * 0.42 * (0.4 + 0.6 * heat);
                    c = lerp(wall, bottom, smoothstep(-0.02, 0.05, below));
                    a = inside; c *= a;
                    // Отвал: комья по краю, с солнечной стороны светлее
                    float out_ = -d + (s.g - 0.5) * 0.16 + (s.b - 0.44) * 0.3;
                    half lip = (1 - inside) * (1 - smoothstep(0.17, 0.21, out_));
                    half3 heap = lerp(half3(0.30, 0.22, 0.16), half3(0.62, 0.47, 0.34), saturate(s.g * 0.7 + 0.25 + 0.35 * sun)) * (0.55 + 0.45 * smoothstep(0.03, 0.16, s.r));
                    c = lerp(c, heap, lip); a = lerp(a, 1, lip);
                    k = (1 - inside) * (1 - lip) * exp(min(d + 0.18, 0) * 10) * 0.4; c = lerp(c, half3(0.05, 0.04, 0.03), k); a = lerp(a, 1, k);
                }
                c *= _Tint.a; a *= _Tint.a;
                // конец картины
                return fixed4(c, a);
            }
            ENDCG
        }
    }
    FallBack Off
}
