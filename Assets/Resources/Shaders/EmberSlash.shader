// Следы ударов на том, по кому попали: росчерк клинка, три борозды от когтей, вспышка тупого удара, клыки.
// Всё рисуется на одном плоском листе лицом к камере (Strikes.cs, Trace): координаты листа от -1 до 1 по обеим сторонам.
// _Tint — цвет удара. _Flash.a — сколько жизни следа прошло, от 0 до 1. _Flash.r — что рисовать: 0 росчерк, 0.25 когти, 0.5 вспышка, 0.75 челюсть.
// _Flash.g — свой узор у каждого удара.
Shader "Ember/Slash"
{
    Properties
    {
        _Tint ("Colour", Color) = (1,0.8,0.4,1)
        _Flash ("Kind, seed, nothing, age", Color) = (0,0,0,0.2)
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
            half4 _Flash;
            sampler2D _Shade;

            struct appdata { float4 vertex : POSITION; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };

            v2f vert (appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = v.vertex.xy;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                // начало картины: отсюда tools/WebPreview/blaze.py переносит её в превью
                float k = _Flash.a, kind = _Flash.r * 4, own = _Flash.g * 5.17;
                float2 p = i.uv;
                half a = 0, hot = 0, edge = 0;
                if (kind < 1.5)
                {
                    // Росчерк: снаружи острая белая кромка, внутрь дуги тянутся рваные пряди. У когтей таких три, и бегут они вразнобой
                    float claws = step(0.5, kind), lane = claws * clamp(floor(p.y / 0.5 + 0.5), -1, 1);
                    float go = saturate(k * 3.6 - claws * (lane + 1) * 0.16), die = saturate((k - 0.24) / 0.76);
                    float x = (p.x + lane * 0.13) / (0.97 - claws * (0.13 + 0.07 * abs(lane))), bow = lerp(0.26, 0.13, claws) * (1 - x * x);
                    float s = saturate(x * 0.5 + 0.5), d = p.y - lane * 0.5 - bow + lerp(0.10, 0.07, claws);
                    float wide = lerp(0.27, 0.175, claws) * pow(max(sin(3.1416 * pow(s, 0.8)), 0.0001), 1.15) * (1 - die * 0.45) + 0.0001;
                    float reach = saturate((d / wide + 1) * 0.5), out_ = abs(d) / wide;
                    float n = (tex2D(_Shade, float2(s * 0.16 + own, d * 1.5 + own * 0.7)).b * 0.6 + tex2D(_Shade, float2(s * 0.34 + own * 1.3, d * 3.4)).b * 0.4 - 0.44) * 2.3;
                    float body = reach * 1.55 - 0.28 + n * (0.95 - reach * 0.55) - die * (1.75 - s * 0.55) - (1 - smoothstep(0, 0.16, s)) * 0.5;
                    a = smoothstep(0.05, 0.24, body) * smoothstep(1, 0.90, out_) * smoothstep(go * 1.12, go * 1.12 - 0.14, s) * step(abs(x), 1);
                    hot = smoothstep(0.62, 1.12, body + n * 0.2) * (1 - die * 0.7);
                    edge = 1 - smoothstep(0.10, 0.55, body);
                }
                else if (kind < 2.5)
                {
                    // Вспышка: зубцы разной длины, к концу жизни середина пустеет, а зубцы отрываются и гаснут
                    float r = length(p), turn = atan2(p.y, p.x) * 0.15915, tooth = turn * 11 + 0.5, at = floor(tooth), f = abs(frac(tooth) - 0.5) * 2;
                    float odd = frac(sin((at + step(5.5, at) * -11) * 12.9898 + own * 7.1) * 43758.5);
                    float go = saturate(k * 4), die = saturate((k - 0.20) / 0.80), far = (0.46 + 0.50 * odd * odd) * (0.45 + 0.55 * go) * (1 + die * 0.12);
                    float n = (tex2D(_Shade, float2(turn * 2, r * 0.7 - k * 0.5 + own)).b - 0.44) * 1.6;
                    float rim = lerp(far, 0.26 * (0.5 + 0.5 * go), smoothstep(0, 1, pow(f, 0.62))), hole = die * (0.30 + 0.62 * far) + n * 0.10 * die;
                    float body = rim - r;
                    a = smoothstep(0, 0.045, body) * smoothstep(-0.03, 0.05, r - hole * 1.15 + 0.02 * (1 - step(0.001, die))) * smoothstep(1.02, 0.80, die + n * 0.3);
                    hot = smoothstep(0.03, 0.20, body + (0.40 - r) * 0.45) * (1 - die * 0.8);
                    edge = 1 - smoothstep(0.02, 0.09, body);
                }
                else
                {
                    // Челюсть остриями вниз: десна дугой и пять клыков, крайние длиннее. Вторая такая же повёрнута на пол-оборота
                    float x = p.x / 0.94, gum = 0.50 * (1 - x * x) - 0.06, cell = clamp(floor(p.x / 0.36 + 0.5), -2, 2), c0 = cell * 0.36;
                    float side = abs(cell), len = side > 1.5 ? 0.72 : side > 0.5 ? 0.38 : 0.54, root = 0.50 * (1 - c0 * c0 * 1.13) - 0.06;
                    float t = saturate((root + 0.03 - p.y) / len), lean = c0 * -0.24 * t * t, wide = (side > 1.5 ? 0.165 : 0.150) * pow(max(1 - t, 0), 0.68) * (0.90 + 0.10 * t);
                    float fang = min(wide - abs(p.x - c0 - lean), gum + 0.05 - p.y), band = 0.075 * (1 - x * x) - abs(p.y - gum) ;
                    float body = max(fang, band * step(abs(x), 1));
                    a = smoothstep(0, 0.022, body) * smoothstep(1, 0.78, k);
                    hot = smoothstep(0.01, 0.07, fang + (c0 + lean - p.x) * 0.30) * smoothstep(-0.02, 0.10, root - p.y) * step(0, fang);
                    edge = 1 - smoothstep(0.012, 0.045, body);
                }
                half3 c = lerp(_Tint.rgb, half3(1, 1, 1), hot * 0.92);
                c = lerp(c, _Tint.rgb * _Tint.rgb * 0.62, edge * 0.75);
                a *= _Tint.a * (0.80 + 0.20 * hot);
                // конец картины
                return fixed4(c * a, a * 0.96);
            }
            ENDCG
        }
    }
    FallBack Off
}
