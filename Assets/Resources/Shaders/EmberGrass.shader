// Трава: цвет и густоту берёт из карты земли, качается на ветру, расступается перед отрядом и ложится там, где прошли (_Tread рисует Tread.cs).
Shader "Ember/Grass"
{
    Properties
    {
        _Map ("Colors", 2D) = "white" {}
        _Rect ("Map rect", Vector) = (0,0,1,1)
        _Tread ("Tread", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        LOD 150
        Cull Off
        CGPROGRAM
        #pragma surface surf Ember finalcolor:soft vertex:vert nolightmap noforwardadd
        #pragma target 3.0
        #include "EmberCommon.cginc"

        sampler2D _Map, _Tread;
        float4 _Rect;

        struct Input
        {
            float4 color : COLOR;
            float3 worldPos;
        };

        void vert (inout appdata_full v)
        {
            float3 w = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
            half4 map = tex2Dlod(_Map, float4((w.xz - _Rect.xy) * _Rect.zw, 0, 0));
            float tip = 1 - v.color.a;
            float high = smoothstep(0.12, 0.75, map.a);
            float2 away = w.xz - _HolePos.xz;
            float near = saturate(1 - length(away) / 0.9);
            float trod = tex2Dlod(_Tread, float4(w.xz / 25.6, 0, 0)).r * saturate(12.4 - max(abs(away.x), abs(away.y)));
            w.y = w.y * (0.35 + 0.65 * high) * (1 - max(near * 0.6, trod * 0.74)) - (high < 0.05 ? 1 : 0);
            w.xz += normalize(away + 0.001) * (near * tip * 0.22) + float2(sin(w.x * 5.1 + w.z * 3.7), cos(w.x * 4.3 - w.z * 5.9)) * (trod * tip * 0.17);
            w += EmberSway(w, tip * 1.15 * (1 - trod * 0.8));
            half gust = EmberGust(w.xz) * tip * (1 - trod);
            w += float3(0.17, -0.05, 0.07) * gust;
            v.vertex.xyz = mul(unity_WorldToObject, float4(w, 1)).xyz;
            v.normal = mul((float3x3)unity_WorldToObject, float3(0, 1, 0));
            v.color.rgb = lerp(half3(0.57, 0.57, 0.57), v.color.rgb, 0.32) * map.rgb * lerp(half3(1.72, 1.72, 1.72), half3(1.86, 1.83, 1.5), tip * (1 - trod * 0.5)) * (1 - trod * 0.16) * (1 + gust * 0.34);
        }

        void soft (Input IN, SurfaceOutput o, inout fixed4 color) { color.rgb = EmberSoft(color.rgb); }

        void surf (Input IN, inout SurfaceOutput o)
        {
            o.Albedo = IN.color.rgb;
            o.Emission = IN.color.rgb * EmberFire(IN.worldPos, half3(0, 1, 0));
            o.Gloss = EmberCloud(IN.worldPos);
            o.Alpha = 1;
        }
        ENDCG
    }
}
