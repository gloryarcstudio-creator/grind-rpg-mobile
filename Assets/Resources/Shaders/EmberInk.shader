// Контур бойца: тонкая тёмная черта вокруг фигуры, чтобы её было видно на пёстрой земле. У своих она синеватая, у врагов бурая,
// у жителя, который ждёт разговора, золотая и шире.
// Рисуется изнанка лёгкой сетки (той же, что отбрасывает тень), раздутая по нормалям. Полная сетка стоила бы вдесятеро больше треугольников.
// Изнанка отодвинута вглубь, поэтому черта идёт по краю фигуры, а не вокруг каждой пряди, и у самых ног сходит на нет.
Shader "Ember/Ink"
{
    Properties
    {
        _Who ("1 ours, 2 enemies, 3 wants to talk", Float) = 1
        _Tint ("Alpha below 1 means the body is crumbling", Color) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "Queue"="Geometry+25" "RenderType"="Opaque" "IgnoreProjector"="True" }
        Pass
        {
            Cull Front
            Blend SrcAlpha OneMinusSrcAlpha

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float _Who;
            half4 _Tint;
            float4 _Wind; // x — время, z больше нуля — камера стоит у земли, там контур не нужен

            struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; };

            float4 vert (appdata v) : SV_POSITION
            {
                float3 outward = UnityObjectToWorldNormal(v.normal);
                // Лёгкая сетка местами на сантиметр уже тела, поэтому сначала раздута в метрах, потом в точках экрана
                float3 world = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz + outward * 0.015;
                float4 at = mul(UNITY_MATRIX_VP, float4(world, 1));
                float2 way = mul((float3x3)UNITY_MATRIX_VP, outward).xy * _ScreenParams.xy;
                float wide = max(1.1, _ScreenParams.y * (_Who > 2.5 ? 0.0027 : 0.0016)) * step(0.999, _Tint.a) * step(_Wind.z, 0.5);
                at.xy += way / max(length(way), 0.0001) * (2 * wide * at.w) / _ScreenParams.xy;
                float4 back = mul(UNITY_MATRIX_VP, float4(world - normalize(_WorldSpaceCameraPos - world) * 0.3, 1));
                at.z = back.z / back.w * at.w;
                return at;
            }

            fixed4 frag () : SV_Target
            {
                half beat = 0.5 + 0.5 * sin(_Wind.x * 4);
                return _Who > 2.5 ? fixed4(1, 0.80 + 0.10 * beat, 0.22 + 0.33 * beat, 0.96) : _Who > 1.5 ? fixed4(0.17, 0.035, 0.03, 0.85) : fixed4(0.03, 0.045, 0.13, 0.85);
            }
            ENDCG
        }
    }
}
