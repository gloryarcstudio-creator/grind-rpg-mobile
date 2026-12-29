// Табличка, кнопка, кружок: всё, что рисуют картинки panel.png, button.png и circle.png из art/frames.py. Цвет задаёт код, а объём лежит в самой картинке:
// красный канал — насколько здесь светлее (верх), зелёный — насколько темнее (низ), синий — светлая грань по краю, альфа — форма.
// Те же числа стоят в dye() в tools/WebPreview/wwwroot/host.js.
Shader "Ember/Plate"
{
    Properties
    {
        [PerRendererData] _MainTex ("Shape", 2D) = "white" {}
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" "PreviewType"="Plane" "CanUseSpriteAtlas"="True" }
        Cull Off
        ZWrite Off
        ZTest [unity_GUIZTestMode]
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;

            struct appdata { float4 vertex : POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; };

            v2f vert (appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.color = v.color;
                o.uv = v.uv;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                half4 t = tex2D(_MainTex, i.uv);
                half3 c = i.color.rgb;
                half own = saturate(dot(c, half3(0.3, 0.55, 0.15)) * 5); // у чёрной тени граней нет
                half3 line_ = min(1, c * 1.45 + 0.16 * own);
                half3 o = lerp(c, min(1, c * 1.28 + 0.06 * own), t.r);
                o = lerp(o, c * 0.3, t.g);
                o = lerp(o, line_, t.b * step(0.05, own));
                return fixed4(o, t.a * i.color.a);
            }
            ENDCG
        }
    }
    FallBack "UI/Default"
}
