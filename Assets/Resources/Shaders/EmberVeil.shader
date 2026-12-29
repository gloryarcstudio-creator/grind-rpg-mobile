// Силуэт бойца, которого заслонило дерево, скала или дом. Рисуется после них и до самих бойцов, только там,
// где перед бойцом уже что-то стоит. Метка в трафарете не даёт рукам, плащам и соседям темнить одно место дважды.
// Второй проход отбрасывает тень: силуэт рисует та же лёгкая сетка, что и тень, лишних костей считать не нужно.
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
            struct v2f { float4 pos : SV_POSITION; fixed seen : TEXCOORD0; };

            v2f vert (appdata v)
            {
                v2f o;
                float3 world = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                o.pos = mul(UNITY_MATRIX_VP, float4(world, 1));
                // Глубина чуть ближе к камере: камни мостовой и цветы у самых ног преградой не считаются
                float4 closer = mul(UNITY_MATRIX_VP, float4(world + normalize(_WorldSpaceCameraPos - world) * 0.35, 1));
                o.pos.z = closer.z / closer.w * o.pos.w;
                // В сценах камера стоит у земли, и заслонённое там не важно: силуэты только при взгляде сверху
                o.seen = saturate((_WorldSpaceCameraPos.y - 9) * 0.2);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target { fixed4 c = lerp(fixed4(0.09, 0.2, 0.42, 0.6), fixed4(0.5, 0.05, 0.06, 0.55), _Foe); c.a *= i.seen; return c; }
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
