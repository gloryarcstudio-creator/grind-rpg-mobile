// След клинка: сплошная белая кромка у самого лезвия, а к хвосту след рвётся на пряди вдоль взмаха, как мазок сухой кистью.
// Ленту строит Sweeps.cs. uv.x — где на пути это место (пряди стоят на месте, а не едут за клинком), uv.y — от рукояти 0 до острия 1.
// Альфа вершины — сколько следа осталось: 1 у клинка, 0 в хвосте. _Tint.a < 1 гасит весь след разом.
Shader "Ember/Trail"
{
    Properties
    {
        _Tint ("Tint, alpha is what is left", Color) = (1,1,1,1)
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
            sampler2D _Shade;

            struct appdata { float4 vertex : POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; };

            v2f vert (appdata v)
            {
                v2f o;
                float3 w = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                o.pos = UnityWorldToClipPos(w);
                // След лежит точно у клинка, но по глубине ближе к камере: иначе его съедает тело, по которому бьют
                float4 ahead = UnityWorldToClipPos(w + normalize(_WorldSpaceCameraPos - w) * 0.8);
                o.pos.z = ahead.z / ahead.w * o.pos.w;
                o.color = v.color;
                o.uv = v.uv;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                half left = i.color.a - 1 + _Tint.a, reach = i.uv.y;
                float2 q = float2(i.uv.x * 0.06, i.uv.y * 1.3 + i.uv.x * 0.02);
                half strand = (tex2D(_Shade, q).b * 0.5 + tex2D(_Shade, q * float2(1.3, 2.9) + 0.37).b * 0.5 - 0.44) * 2.4;
                half body = left * 1.75 - 0.3 + strand * (1.25 - left * 0.75) - (1 - smoothstep(0, 0.7, reach)) * (1.3 - left * 0.55);
                half a = smoothstep(0.08, 0.3, body) * smoothstep(1, 0.95, reach) * saturate(left * 6);
                half3 own = i.color.rgb * _Tint.rgb;
                half core = smoothstep(0.5, 1.3, body + strand * 0.35 + (reach - 0.72) * 1.1);
                half3 c = lerp(own, half3(1, 1, 1), core);
                a *= 0.74 + 0.26 * core; // цветная часть прозрачнее, чтобы врага под ней было видно
                return fixed4(c * a, a * 0.88);
            }
            ENDCG
        }
    }
    FallBack Off
}
