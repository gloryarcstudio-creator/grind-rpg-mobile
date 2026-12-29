// Прозрачные заклинания без освещения: огонь, призрачные серпы, ветер. Модели собирает art/strikes.py, время ведёт Strikes.cs.
// Альфа вершины — место вдоль языка, серпа или струи, от 0 у начала до 1 на кончике. Края мягкие, потому что трубка тает там, где отворачивается от камеры.
// _Tint.a — докуда дошёл передний край, _Flash.rgb — цвет краёв, _Flash.a — докуда растаял хвост. _Burn = 1 — пламя: язык рвётся на лоскуты и бежит вверх.
// Духам из art/souls.py: _Burn = 2 — вихрь (красный канал — угол по кругу, зелёный — высота, синий — слой, альфа — густота, _Tint и _Flash — свет и тень),
// _Burn = 3 — саван: к нижнему краю тает, края лоскутов светлее.
Shader "Ember/Ghost"
{
    Properties
    {
        _Tint ("Tint, alpha is the front", Color) = (1,1,1,1)
        _Flash ("Edge colour, alpha is the tail", Color) = (0,0,0,0)
        _Burn ("0 ghost, 1 fire, 2 whirl, 3 shroud", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Blend One OneMinusSrcAlpha
        ZWrite Off
        Cull Back
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            half4 _Tint;
            half4 _Flash;
            float _Burn;
            float4 _Wind;
            sampler2D _Shade;

            struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; fixed4 color : COLOR; };
            struct v2f { float4 pos : SV_POSITION; fixed4 color : COLOR; float3 world : TEXCOORD0; float3 normal : TEXCOORD1; };

            v2f vert (appdata v)
            {
                v2f o;
                float3 w = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                w.xz += sin(_Wind.x * float2(11, 9.3) - w.y * 5 + w.zx * 4) * (0.09 * v.color.a * (_Burn == 1)) + sin(_Wind.x * float2(1.7, 2.1) + w.y * 2.6 + w.zx) * (0.07 * v.color.a * (_Burn == 3));
                o.pos = UnityWorldToClipPos(w);
                o.color = v.color;
                o.world = w;
                o.normal = UnityObjectToWorldNormal(v.normal);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                half facing = saturate(dot(normalize(i.normal), normalize(_WorldSpaceCameraPos - i.world))), t = i.color.a;
                float side = i.world.x + i.world.z * 0.8;
                half3 c, own = i.color.rgb * _Tint.rgb;
                half a, cover;
                if (_Burn > 2.5)
                {
                    half n = (tex2D(_Shade, float2(side * 0.45, i.world.y * 0.55 + _Wind.x * 0.16)).b * 0.6 + tex2D(_Shade, float2(side * 1.3 + 0.4, i.world.y * 1.1 + _Wind.x * 0.27)).b * 0.4 - 0.44) * 2;
                    half body = 1.06 - t * 1.15 + n * (0.15 + t * 0.95) - _Flash.a * 1.8;
                    half rim = smoothstep(0.35, 0.95, 1 - facing);
                    a = smoothstep(0.06, 0.5, body) * (0.42 + 0.58 * saturate(rim * 0.8 + 1 - t * 2.4));
                    c = lerp(own * (0.8 + 0.2 * facing), _Flash.rgb, max(rim * 0.75, (1 - smoothstep(0.1, 0.5, body)) * 0.8));
                    cover = 0.78;
                }
                else if (_Burn > 1.5)
                {
                    half layer = i.color.b;
                    float turn = i.color.r, high = i.color.g, run = _Wind.x * (0.7 + 0.5 * layer);
                    half n = (tex2D(_Shade, float2(turn + high * 0.75 + run, high * 1.15 + layer * 0.37)).b * 0.55 + tex2D(_Shade, float2(turn * 2 + high * 1.6 + run * 2.1, high * 2.9 + layer * 0.61)).b * 0.45 - 0.44) * 2;
                    half body = t * 0.95 - 0.52 + n * 1.65 + facing * 0.28 - _Flash.a * 1.7;
                    a = smoothstep(0.12, 0.34, body) * smoothstep(0.02, 0.35, facing);
                    half3 n3 = normalize(i.normal);
                    c = lerp(_Flash.rgb, _Tint.rgb, smoothstep(0.2, 1.05, body + n3.y * 0.25 - n3.x * 0.3)) * (0.7 + 0.3 * layer);
                    c += smoothstep(1.0, 1.4, body) * 0.1;
                    cover = 0.94;
                }
                else if (_Burn > 0.5)
                {
                    float2 q = float2(side * 0.62, i.world.y * 0.34 - _Wind.x * 0.9);
                    half n = (tex2D(_Shade, q).b * 0.6 + tex2D(_Shade, q * 2.3 + 0.4).b * 0.4 - 0.44) * 2;
                    half body = facing * 1.05 + 0.42 - t * 0.95 + n * 1.1 - _Flash.a * 1.7 - (1 - smoothstep(0, 0.3, _Tint.a * 1.3 - t)) * 2 - (1 - smoothstep(0, 0.2, t)) * 0.75;
                    a = smoothstep(0.12, 0.42, body);
                    c = lerp(_Flash.rgb, own, smoothstep(0.22, 0.66, body));
                    c = lerp(c, lerp(own, 1, 0.62), smoothstep(0.8, 1.35, body)); // сердцевина светлее своего цвета
                    cover = 0.85;
                }
                else
                {
                    half n = tex2D(_Shade, float2(side * 0.5 - _Wind.x * 0.4, i.world.y * 0.9)).b;
                    // Спереди и сзади полоса сходится остриём: чем ближе край, тем уже серединка, которая остаётся видна
                    half ahead = _Tint.a * 1.2 - t, behind = t + 0.45 - _Flash.a * 1.5;
                    half sharp = facing - (1 - smoothstep(0, 0.4, ahead)) - (1 - smoothstep(0, 0.45, behind)) * 0.9;
                    a = smoothstep(0.1, 0.55, sharp) * saturate(0.5 + n * 0.9);
                    half core = smoothstep(0.45, 1, sharp);
                    c = lerp(_Flash.rgb, own, smoothstep(0.1, 0.6, sharp)) * (0.75 + n * 0.45) + core * core * 0.22;
                    cover = 0.62;
                }
                return fixed4(c * a, a * cover);
            }
            ENDCG
        }
    }
    FallBack Off
}
