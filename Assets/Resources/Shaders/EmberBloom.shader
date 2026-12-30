// То, что вырастает там, куда пришлось заклинание: терновник, лёд, вздыбленная земля. Модели собирает art/strikes.py, время ведёт Strikes.cs.
// Альфа вершины говорит, когда кусок появится. Меньше половины — кусок выскакивает из земли, чем больше альфа, тем позже.
// Больше половины — побег растёт вдоль себя: 0.55 у корня, 1 на кончике, растущий край светится.
// _Tint.a — докуда выросло, от 0 до 1. _Flash.rgb — каким светом горят край и кромка, _Flash.a — насколько увяло.
Shader "Ember/Bloom"
{
    Properties
    {
        _Tint ("Tint, alpha is growth", Color) = (1,1,1,1)
        _Flash ("Edge light, alpha is decay", Color) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        LOD 150
        CGPROGRAM
        #pragma surface surf Ember finalcolor:soft vertex:vert addshadow nolightmap noforwardadd
        #pragma target 3.0
        #include "EmberCommon.cginc"

        half4 _Tint;
        half4 _Flash;

        struct Input { float4 color : COLOR; float3 worldPos; float3 worldNormal; float3 viewDir; };

        void vert (inout appdata_full v)
        {
            if (v.color.a > 0.5) return;
            float late = v.color.a * 2.1, up = 1 - saturate(_Tint.a * 1.7 - late * 0.7), down = saturate(_Flash.a * 1.5 - late * 0.5);
            up = 1 - up * up * up;
            v.vertex.y -= 1.35 * (1 - up - 0.12 * sin(up * 3.14159) + down * down);
        }

        void soft (Input IN, SurfaceOutput o, inout fixed4 color) { color.rgb = EmberSoft(color.rgb); }

        void surf (Input IN, inout SurfaceOutput o)
        {
            half3 c = IN.color.rgb, n = normalize(IN.worldNormal);
            // Камень узнаём по тёплому тону, лёд по холодному, жар в трещинах по огненному: жар не перекрашивает земля, и он светится сам
            half warm = c.r - c.b, ember = saturate(warm * 2.2 - 1) * step(IN.color.a, 0.5);
            half3 w = pow(abs(n), 4);
            w /= w.x + w.y + w.z;
            half3 grain = tex2D(_Shade, IN.worldPos.zy * 0.8).rgb * w.x + tex2D(_Shade, IN.worldPos.xz * 0.8).rgb * w.y + tex2D(_Shade, IN.worldPos.xy * 0.8).rgb * w.z;
            half vein = 1 - smoothstep(0, 0.22, grain.r), rough = (grain.b - 0.44) * 1.05 + (grain.g - 0.5) * 0.14 - vein * 0.07;
            half3 lit = c * _Tint.rgb * (1 + rough * (saturate(warm * 8 + 1.1) * saturate(1.55 - c.g * 1.1))) + vein * 0.16 * saturate(-warm * 3 - 0.2) * saturate(1.3 - c.g);
            c = lerp(lit, c, ember);
            half hot = 0;
            if (IN.color.a > 0.5)
            {
                half ahead = _Tint.a * 1.25 - saturate((IN.color.a - 0.55) / 0.45);
                clip(ahead);
                hot = 1 - smoothstep(0, 0.22, ahead);
                // Вянет: буреет и рассыпается лоскутами
                half crumb = saturate((tex2D(_Shade, IN.worldPos.xz * 1.3 + IN.worldPos.y * float2(0.9, 0.6)).b - 0.15) * 1.7);
                clip(crumb + 0.01 - _Flash.a * 1.02);
                c = lerp(c, dot(c, half3(0.35, 0.5, 0.15)) * half3(0.95, 0.72, 0.45), saturate(_Flash.a * 1.6));
            }
            half turned = 1 - saturate(dot(n, normalize(IN.viewDir)));
            o.Albedo = c * (1 + _Own.rgb);
            o.Emission = c * 0.12 + _Flash.rgb * (hot * 0.85 + turned * turned * 0.42) + c * EmberFire(IN.worldPos, n) + IN.color.rgb * (ember * 0.8);
            o.Gloss = EmberCloud(IN.worldPos) * 0.6;
            o.Alpha = 1;
        }
        ENDCG
    }
    FallBack Off
}
