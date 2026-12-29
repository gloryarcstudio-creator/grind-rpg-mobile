// Дали и облака за хозяевами земель: картина без освещения, _Tint — свет круга. Лава, окна замка и кристаллы насыщены цветом,
// поэтому ночью и на закате не темнеют вместе с горами.
Shader "Ember/Far"
{
    Properties
    {
        _MainTex ("Picture", 2D) = "white" {}
        _Tint ("Tint", Color) = (1,1,1,1)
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

            sampler2D _MainTex;
            fixed4 _Tint;
            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };

            v2f vert (appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = v.uv;
                o.color = v.color;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                fixed4 c = tex2D(_MainTex, i.uv) * i.color;
                fixed glow = smoothstep(0.52, 0.72, max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b)));
                c.rgb *= lerp(_Tint.rgb, fixed3(1, 1, 1), glow);
                c.a *= _Tint.a;
                return fixed4(c.rgb * c.a, c.a);
            }
            ENDCG
        }
    }
}
