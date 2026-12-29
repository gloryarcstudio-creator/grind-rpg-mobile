// Опасное место на земле: край горит красным, земля внутри трескается, и трещины разгораются от того места, откуда придёт удар.
// Когда жар дошёл до края, пора бить. Форму и числа даёт Zones.cs.
// _Tint — цвет жара в трещинах, альфа — насколько отметка видна. _Flash: x — сколько прошло до удара (меньше нуля — безопасное место),
// y — радиус или полуширина, z — внутренний радиус, длина полосы или половина угла, w — форма: 0 круг, 1 кольцо, 2 полоса, 3 сектор, 4 полоса разбега со стрелами.
Shader "Ember/Peril"
{
    Properties
    {
        _Tint ("Heat in the cracks", Color) = (1,0.6,0.2,1)
        _Flash ("Ready, size, length, shape", Vector) = (0,1,1,0)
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
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float2 world : TEXCOORD1; };

            v2f vert (appdata v)
            {
                v2f o;
                float3 w = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                o.pos = UnityWorldToClipPos(w);
                o.uv = v.uv;
                o.world = w.xz;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                const float pad = 0.4;
                float ready = max(_Flash.x, 0), size = _Flash.y, more = _Flash.z, kind = _Flash.w, d, q, reach = size;
                half start = 1, arrows = 0;
                if (kind > 1.5 && kind < 2.5 || kind > 3.5)
                {
                    // Полоса: у начала рамки нет, полосы веером сходятся там, где стоит босс
                    float2 m = float2(i.uv.x * (size + pad), more * 0.5 + i.uv.y * (more * 0.5 + pad));
                    d = min(size - abs(m.x), more - m.y);
                    q = m.y / more;
                    reach = more;
                    start = smoothstep(0, 1.3, m.y);
                    if (kind > 3.5)
                    {
                        float v = frac((m.y + abs(m.x) * 0.8) / 1.7 - _Wind.x * 1.3);
                        arrows = smoothstep(0, 0.06, v) * (1 - smoothstep(0.24, 0.3, v)) * (1 - smoothstep(size * 0.66, size * 0.72, abs(m.x)));
                    }
                }
                else
                {
                    float2 m = i.uv * (size + pad);
                    float r = length(m);
                    d = size - r;
                    q = r / size;
                    if (kind > 0.5 && kind < 1.5) { d = min(d, r - more); q = (r - more) / (size - more); }
                    if (kind > 2.5) d = min(d, r * sin(clamp(more - abs(atan2(m.x, m.y)), -1.5, 1.5)));
                }
                half3 s = tex2D(_Shade, i.world * 0.16 * clamp(2.6 / size, 1, 1.4)).rgb, // на маленьком круге и клетки мельче
                       heart = _Tint.rgb, red = _Flash.x < 0 ? heart : half3(1, 0.2, 0.07);
                half beat = 0.5 + 0.5 * sin(_Wind.x * 11), inside = smoothstep(-0.02, 0.02, d);
                half along = q + (s.b - 0.44) * 0.3, gone = ready * 1.1;
                half lit = 1 - smoothstep(gone - 0.08, gone, along), front = exp(-abs(along - gone) * reach * 3.5) * saturate(ready * 8);
                half away = s.r + max(0, 0.56 - s.b) * 0.7; // трещины разной толщины, часть и вовсе обрывается
                half crack = (1 - smoothstep(0.02, 0.1 + 0.2 * ready, away)) * lit, white = (1 - smoothstep(0, 0.03 + 0.08 * ready, away)) * lit;
                // Слои кладутся один на другой: c уже умножен на плотность
                half a = inside * (0.3 + 0.2 * lit), k;
                half3 c = red * half3(0.74, 0.5, 0.6) * a;
                k = exp(-max(d, 0) * 2.4) * inside * 0.5; c = lerp(c, red, k); a = lerp(a, 1, k);
                k = crack * inside * (0.6 + 0.35 * ready); c = lerp(c, lerp(red, heart, 0.62), k); a = lerp(a, 1, k);
                k = white * inside; c = lerp(c, lerp(heart, 1, 0.6), k); a = lerp(a, 1, k);
                k = front * inside * 0.6; c = lerp(c, lerp(red, heart, 0.6), k); a = lerp(a, 1, k);
                k = arrows * inside * 0.7; c = lerp(c, lerp(red, 1, 0.35), k); a = lerp(a, 1, k);
                k = inside * (1 - smoothstep(0.075, 0.105, d)); c = lerp(c, lerp(red, half3(1, 0.75, 0.45), beat * 0.65), k); a = lerp(a, 1, k);
                // Снаружи тёмная кромка: край виден и на снегу, и на лаве
                k = (1 - inside) * exp(min(d, 0) * 11) * 0.5; c = lerp(c, red * 0.12, k); a = lerp(a, 1, k);
                c += heart * inside * smoothstep(0.86, 1, ready) * 0.3;
                k = _Tint.a * start;
                return fixed4(c * k, a * k);
            }
            ENDCG
        }
    }
    FallBack Off
}
