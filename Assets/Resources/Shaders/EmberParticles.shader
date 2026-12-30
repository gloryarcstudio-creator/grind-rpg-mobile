// Частицы из атласа particles.png. Цвет уже умножен на прозрачность, у светящихся частиц альфа равна нулю.
// Красный канал атласа это форма, зелёный и синий наклон поверхности: дым и пыль освещены сверху слева.
// В целых частях координат лежат поворот картинки и износ: с ростом износа клуб рвётся от краёв к середине.
Shader "Ember/Particles"
{
    Properties { _MainTex ("Atlas", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue"="Transparent+10" "RenderType"="Transparent" "IgnoreProjector"="True" }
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
            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 way : TEXCOORD1; fixed4 color : COLOR; };

            v2f vert (appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                float2 whole = floor(v.uv * 0.5);
                o.uv = v.uv - whole * 2;
                float s, c;
                sincos(whole.x * 0.0245437, s, c);
                o.way = half3(-0.3 * c + 0.41 * s, 0.41 * c + 0.3 * s, whole.y / 255);
                o.color = v.color;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                half3 t = tex2D(_MainTex, i.uv).rgb;
                half worn = step(0.002, i.way.z), glows = step(i.color.a, 0.002);
                half shape = lerp(t.r, saturate((t.r - i.way.z) * lerp(2.4, 4, glows)), worn);
                half light = lerp(1 + dot(t.gb * 2 - 1, i.way.xy), lerp(1, 0.55 + t.r * 1.2, worn), glows);
                return half4(i.color.rgb * light, i.color.a) * shape;
            }
            ENDCG
        }
    }
}
