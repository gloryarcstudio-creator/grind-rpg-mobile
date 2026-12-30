// Силуэт бойца, которого заслонило дерево, скала или дом. Рисуется после них и до самих бойцов, только там,
// где перед бойцом уже что-то стоит. Метка в трафарете не даёт рукам, плащам и соседям темнить одно место дважды.
// Второй проход обводит силуэт светлой чертой: без неё он похож на пятно. Черта ложится туда, где метки ещё нет, поэтому идёт только по краю.
// Третий проход отбрасывает тень: силуэт рисует та же лёгкая сетка, что и тень, лишних костей считать не нужно.
Shader "Ember/Veil"
{
    Properties
    {
        _Foe ("Enemy", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Geometry+10" "RenderType"="Opaque" "IgnoreProjector"="True" }
        Pass
        {
            ZTest Greater
            ZWrite Off
            Blend SrcAlpha OneMinusSrcAlpha
            // Старший бит: нижними пользуются маски интерфейса
            Stencil { Ref 128 ReadMask 128 WriteMask 128 Comp NotEqual Pass Replace }

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float _Foe;
            struct appdata { float4 vertex : POSITION; };
            struct v2f { float4 pos : SV_POSITION; fixed2 seen : TEXCOORD0; };

            v2f vert (appdata v)
            {
                v2f o;
                float3 world = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                o.pos = mul(UNITY_MATRIX_VP, float4(world, 1));
                // Глубина чуть ближе к камере: камни мостовой и цветы у самых ног преградой не считаются
                float4 closer = mul(UNITY_MATRIX_VP, float4(world + normalize(_WorldSpaceCameraPos - world) * 0.35, 1));
                o.pos.z = closer.z / closer.w * o.pos.w;
                // В сценах камера стоит у земли, и заслонённое там не важно: силуэты только при взгляде сверху
                o.seen = fixed2(saturate((_WorldSpaceCameraPos.y - 9) * 0.2), saturate(world.y * 0.5));
                return o;
            }

            // К голове силуэт светлее: видно, где у него верх
            fixed4 frag (v2f i) : SV_Target
            {
                fixed4 c = lerp(fixed4(0.05, 0.22, 0.58, 0.58), fixed4(0.5, 0.05, 0.06, 0.52), _Foe);
                c.rgb += lerp(fixed3(0.10, 0.20, 0.26), fixed3(0.22, 0.09, 0.05), _Foe) * i.seen.y;
                c.a *= i.seen.x;
                return c;
            }
            ENDCG
        }
        Pass
        {
            ZTest Greater
            ZWrite Off
            Cull Off
            Blend SrcAlpha OneMinusSrcAlpha
            Stencil { Ref 128 ReadMask 128 WriteMask 128 Comp NotEqual Pass Replace }

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float _Foe;
            struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; };
            struct v2f { float4 pos : SV_POSITION; fixed seen : TEXCOORD0; };

            v2f vert (appdata v)
            {
                v2f o;
                float3 world = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                o.pos = mul(UNITY_MATRIX_VP, float4(world, 1));
                float2 way = mul((float3x3)UNITY_MATRIX_VP, UnityObjectToWorldNormal(v.normal)).xy * _ScreenParams.xy;
                o.pos.xy += way / max(length(way), 0.0001) * (2 * max(1.1, _ScreenParams.y * 0.0017) * o.pos.w) / _ScreenParams.xy;
                float4 closer = mul(UNITY_MATRIX_VP, float4(world + normalize(_WorldSpaceCameraPos - world) * 0.35, 1));
                o.pos.z = closer.z / closer.w * o.pos.w;
                o.seen = saturate((_WorldSpaceCameraPos.y - 9) * 0.2);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target { fixed4 c = lerp(fixed4(0.55, 0.82, 1, 0.9), fixed4(1, 0.45, 0.36, 0.85), _Foe); c.a *= i.seen; return c; }
            ENDCG
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" }

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_shadowcaster
            #include "UnityCG.cginc"

            struct v2f { V2F_SHADOW_CASTER; };

            v2f vert (appdata_base v)
            {
                v2f o;
                TRANSFER_SHADOW_CASTER_NORMALOFFSET(o)
                return o;
            }

            float4 frag (v2f i) : SV_Target { SHADOW_CASTER_FRAGMENT(i) }
            ENDCG
        }
    }
}
