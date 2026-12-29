// Вода в озере и оазисе. Сетку строит Waters.cs, в красном цвете точки лежит расстояние до берега.
// Узор берётся из lava.png: красный канал — сетка трещин, из неё выходит сеть света на дне, синий — мягкие пятна, из них волны.
// Очередь сразу после земли, а не «прозрачная»: иначе Unity не положит на воду тени деревьев и причала.
Shader "Ember/Water"
{
    Properties
    {
        _Lava ("Pattern", 2D) = "black" {}
        _Rain ("Rain", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Geometry+21" "RenderType"="Transparent" "IgnoreProjector"="True" }
        LOD 150
        Blend SrcAlpha OneMinusSrcAlpha
        ZWrite Off
        Cull Off
        CGPROGRAM
        #pragma surface surf Ember finalcolor:soft keepalpha nolightmap noforwardadd
        #pragma target 3.0
        #include "EmberCommon.cginc"

        sampler2D _Lava;
        half _Rain;

        struct Input { float4 color : COLOR; float3 worldPos; };

        void soft (Input IN, SurfaceOutput o, inout fixed4 color) { color.rgb = EmberSoft(color.rgb); }

        void surf (Input IN, inout SurfaceOutput o)
        {
            float2 p = IN.worldPos.xz;
            float t = _Wind.x, d = IN.color.r * 5 - 0.6;
            half lap = tex2D(_Lava, p * 0.13 + float2(t * 0.013, -t * 0.008)).b - 0.42, roll = tex2D(_Lava, p * 0.19 - float2(t * 0.015, t * 0.011)).b - 0.42;
            float2 push = float2(lap, roll);
            half sun = 1 - 0.75 * saturate(_Rain); // в дождь дно не играет и бликов нет
            // Кромка дышит: волна то заходит на песок, то отступает
            float deep = d - 0.05 * sin(t * 1.1 + p.x * 0.9 + p.y * 0.6) - lap * 0.16;
            half pool = smoothstep(-0.02, 0.02, deep);
            half3 c = lerp(half3(0.40, 0.80, 0.74), half3(0.13, 0.60, 0.70), smoothstep(0, 0.95, deep));
            c = lerp(c, half3(0.05, 0.36, 0.55), smoothstep(0.7, 2.8, deep)) * (1 + (lap + roll) * 0.45);
            // Сеть света на дне: чем глубже, тем слабее
            half a = tex2D(_Lava, p * 0.21 + push * 0.10 + t * 0.012).r, b = tex2D(_Lava, p * 0.16 + 0.5 - push * 0.08 - float2(t * 0.011, -t * 0.006)).r;
            half net = saturate(1 - a * 3.2) * saturate(1 - b * 1.7);
            c += half3(0.55, 0.75, 0.62) * (sun * net * net * lerp(0.75, 0.16, smoothstep(0.2, 2.2, deep)));
            // Небо в воде: широкие светлые полосы
            half sky = smoothstep(0.42, 0.72, tex2D(_Lava, p * float2(0.028, 0.062) + float2(t * 0.006, 0.3)).b + lap * 0.25);
            c = lerp(c, half3(0.62, 0.86, 0.92), sky * 0.2 * smoothstep(0.4, 1.6, deep));
            // Гребни: короткие белые мазки
            half crest = (1 - smoothstep(0.012, 0.03, abs(lap - roll * 0.8 - 0.03))) * smoothstep(0.1, 0.24, tex2D(_Lava, p * 0.09 + float2(-t * 0.01, 0.6)).b - 0.4);
            c = lerp(c, half3(0.9, 1, 1), crest * 0.7 * smoothstep(0.5, 1.1, deep));
            // Блики солнца
            c += smoothstep(0.80, 0.94, saturate(1 - a * 7) * saturate(1 - b * 7)) * 0.9 * sun * smoothstep(0.3, 0.9, deep);
            // Пена: у самой кромки и вторая волна, которая к ней подходит
            float turn = frac(t * 0.16 + lap * 0.5 + p.x * 0.05), coming = deep - (1 - turn) * 0.75;
            half foam = 1 - smoothstep(0.05, 0.085, deep + (b - 0.2) * 0.09);
            foam = max(foam, (1 - smoothstep(0.012, 0.035, abs(coming))) * sin(turn * 3.14159) * smoothstep(0.10, 0.26, a + roll * 0.3) * 0.8);
            // Дождь: круги от капель
            if (_Rain > 0.01)
            {
                float2 at = p * 1.7;
                float r = frac(sin(dot(floor(at), float2(12.99, 78.23))) * 43758.5), age = frac(t * 0.9 + r * 7);
                half away = length(frac(at) - 0.5 - (float2(r, frac(r * 9.1)) - 0.5) * 0.5);
                foam = max(foam, (1 - smoothstep(0.02, 0.05, abs(away - age * 0.32))) * (1 - age) * step(0.35, _Rain * (0.5 + r)) * 0.8);
            }
            c = lerp(c, half3(0.94, 1, 0.99), foam);
            // С низкой камеры вода отражает небо
            half low = 1 - saturate(normalize(_WorldSpaceCameraPos - IN.worldPos).y);
            c = lerp(c, half3(0.70, 0.86, 0.92), low * low * low * 0.8 * (1 - foam));
            // Мокрый берег
            half damp = smoothstep(-0.52, -0.06, d);
            o.Albedo = lerp(half3(0.12, 0.08, 0.05), c, pool);
            o.Normal = half3(0, 1, 0);
            o.Gloss = EmberCloud(IN.worldPos);
            o.Emission = o.Albedo * EmberFire(IN.worldPos, half3(0, 1, 0)) * pool;
            o.Alpha = lerp(damp * 0.42, max(foam, lerp(0.76, 0.97, smoothstep(0, 1.1, deep))), pool);
        }
        ENDCG
    }
    FallBack Off
}
