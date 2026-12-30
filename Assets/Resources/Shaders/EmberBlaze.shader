// Живое пламя костров, жаровен и факелов: лист, который сам поворачивается к камере, а язычки, просветы и цвета рисует шум.
// Лист строит Blaze.cs: по ширине от -1 до 1, по высоте от 0 до 1. _Tint.rgb — цвет тела пламени, альфа — сила огня: слабый ниже и уже.
// _Flash.rgb — цвет края, _Flash.a — свой сдвиг у каждого листа, чтобы соседние горели вразнобой.
Shader "Ember/Blaze"
{
    Properties
    {
        _Tint ("Body, alpha is the strength", Color) = (1,0.55,0.1,1)
        _Flash ("Edge, alpha is the phase", Color) = (0.85,0.13,0.03,0)
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" "DisableBatching"="True" }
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
            half4 _Flash;
            float4 _Wind;
            sampler2D _Shade;

            struct appdata { float4 vertex : POSITION; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };

            v2f vert (appdata v)
            {
                v2f o;
                // Середина низа и размеры листа — из матрицы предмета. Поперёк лист смотрит на камеру, вверх чуть откинут от неё: сверху огонь виден во весь рост
                float3 at = float3(unity_ObjectToWorld[0][3], unity_ObjectToWorld[1][3], unity_ObjectToWorld[2][3]);
                float wide = length(float3(unity_ObjectToWorld[0][0], unity_ObjectToWorld[1][0], unity_ObjectToWorld[2][0])), tall = length(float3(unity_ObjectToWorld[0][1], unity_ObjectToWorld[1][1], unity_ObjectToWorld[2][1]));
                float3 side = UNITY_MATRIX_V[0].xyz, up = normalize(lerp(float3(0, 1, 0), UNITY_MATRIX_V[1].xyz, 0.45));
                o.pos = UnityWorldToClipPos(at + side * (v.vertex.x * wide) + up * (v.vertex.y * tall));
                o.uv = v.vertex.xy;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                // начало картины: отсюда tools/WebPreview/blaze.py переносит её в превью
                float t = _Wind.x, own = _Flash.a * 7.31, power = _Tint.a;
                float2 p = i.uv;
                p.y /= max(power, 0.05);
                // Струя гнёт всё пламя, чем выше, тем сильнее
                float bend = tex2D(_Shade, float2(p.x * 0.08 + own, p.y * 0.13 - t * 0.19)).b - 0.44;
                p.x += bend * (0.10 + 1.15 * p.y);
                // Язычки вытянуты вверх: крупный шум бежит снизу, мелкий вдвое быстрее рвёт края
                float big = tex2D(_Shade, float2(p.x * 0.40 + own * 1.7, p.y * 0.15 - t * 0.33)).b - 0.44, small = tex2D(_Shade, float2(p.x * 0.88 + own * 0.6, p.y * 0.30 - t * 0.62)).b - 0.44;
                float n = big * 1.25 + small * 0.85, x = abs(p.x), y = p.y, far = i.uv.x * i.uv.x, top = i.uv.y * i.uv.y;
                // Тело: к верху сходится; шум решает, где язык тянется выше, а где просвет. К краям листа тело убывает круто, иначе видна прямая граница. Снизу огонь тает: он выходит из углей, а не стоит на полу
                float body = 0.98 - y * 1.12 - x * x * (0.62 + 1.1 * y) - 0.10 * x + n * (0.35 + 1.75 * y) - far * far * far * 1.9 - top * top * top * 1.1;
                half a = smoothstep(0.02, 0.085, body) * smoothstep(0.01, 0.20, y - 0.24 * far + n * 0.12);
                half3 core = _Tint.rgb * 1.15 + half3(0.10, 0.27, 0.16);
                half3 c = lerp(_Flash.rgb, _Tint.rgb, smoothstep(0.05, 0.20, body));
                c = lerp(c, core, smoothstep(0.26, 0.44, body));
                c = lerp(c, lerp(core, half3(1, 1, 0.92), 0.62), smoothstep(0.52, 0.80, body));
                c = lerp(_Tint.rgb, c, smoothstep(0.02, 0.30, y)); // у самых углей огонь рыжий, а не белый
                a *= 1 - 0.22 * smoothstep(0.45, 1, y);
                // конец картины
                return fixed4(c * a, a * 0.94);
            }
            ENDCG
        }
    }
    FallBack Off
}
