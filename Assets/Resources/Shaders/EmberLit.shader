// Персонажи и предметы. Цвет берётся из вершин, альфа вершин — свечение (255 — нет) или, при _Sway, гибкость на ветру. 236–247 особые: язык пламени от кончика к корню, 248 волосы, 250 и 251 металл и глянец.
// _Flash — вспышка при ударе, _Hole — растворяет крону, которая закрывает отряд. _Cover — крыша, вышка или скала: растворяется только там, где за ней боец (EmberGap), по краям просвета виден силуэт из EmberVeil.
// Когда камера у самой земли (_Wind.z больше нуля), растворяется всё, что стоит между ней и героем кадра, кроме последних _Wind.z метров. У живых (_Cover = 0) запас больше.
Shader "Ember/Lit"
{
    Properties
    {
        _Tint ("Tint, alpha below 1 crumbles, blue above 1.5 is gold", Color) = (1,1,1,1)
        _Flash ("Flash", Color) = (0,0,0,0)
        _Hole ("See-through", Float) = 0
        _Sway ("Wind", Float) = 0
        _Cover ("Part of the scenery", Float) = 0
        _Skin ("Painted map of a hero, grey changes nothing", 2D) = "gray" {}
        _Kit ("Painted map of weapons, helmets and shields", 2D) = "gray" {}
        _Grain ("Stone, wood, cloth and bone drawn on things", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        LOD 150
        CGPROGRAM
        #pragma surface surf Ember finalcolor:soft vertex:vert addshadow fullforwardshadows nolightmap
        #pragma target 3.0
        #include "EmberCommon.cginc"

        half4 _Tint; // синий больше полутора означает золото
        fixed4 _Flash;
        float _Hole;
        float _Sway;
        float _Cover;
        half _Grain;     // 1 — на вещах виден рисунок камня, дерева, ткани и кости (EmberMatter)
        sampler2D _Skin; // рисунок героя: во сколько раз точка светлее или темнее цвета вершины, 0.5 — как есть
        float4 _Skin_TexelSize, _Kit_TexelSize;
        sampler2D _Kit;  // такой же рисунок снаряжения, один на всех: его точки сдвинуты по ширине на единицу

        struct Input
        {
            float4 color : COLOR;
            float3 worldPos;
            float3 worldNormal;
            float3 viewDir;
            float4 screenPos;
            float2 uv_Skin;
            half burns; // 1 — точка внутри языка пламени: метка стоит на всех трёх углах треугольника
        };

        // Насколько точка p вне просвета: 0 — он весь здесь, 1 — ничего не закрывает. spot и deep — где она на экране и как далеко.
        // bare — насколько рядом просвет: там видна изнанка кроны
        half Seen (float3 p, float2 spot, float deep, out half bare)
        {
            float3 ray = _HolePos.xyz - _WorldSpaceCameraPos, to = p - _WorldSpaceCameraPos;
            float reach = length(ray), ahead = dot(to, ray / reach);
            float d = length(to - ray / reach * ahead); // расстояние от луча «камера — отряд» до точки
            half seen = 1;
            bare = _Hole * step(0.15, p.y) * (1 - smoothstep(_HolePos.w * 0.7, _HolePos.w * 1.5, d));
            if (_Wind.z > 0.5 ? p.y > 0.12 && ahead < reach - _Wind.z - _Wind.w * (1 - _Cover) : _Hole > 0.5 && p.y > 0.15 && p.z < _HolePos.z)
                seen = smoothstep(_HolePos.w * (0.5 + 0.12 * _Hole), _HolePos.w * (1 + 0.12 * _Hole), d);
            if (_Cover > 0.5 && p.y > 0.4 - 0.25 * _Hole)
            {
                half gap = EmberGap(spot, deep, _Hole);
                seen = _Hole > 0.5 ? seen * gap : min(seen, gap); // соседние просветы в кроне сливаются в один
            }
            bare = max(bare, _Hole * (1 - seen));
            return seen;
        }

        void vert (inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            #ifdef UNITY_PASS_SHADOWCASTER
            if (_Hole > 0.5 && v.texcoord.x < -0.5 && unity_LightShadowBias.z == 0) // в глубине сцены просвет есть, а тень у кроны целая
            #else
            if (_Hole > 0.5 && v.texcoord.x < -0.5)
            #endif
            {
                // Лист над отрядом съёживается в свою середину (ModelFiles.Leafage), у каждого своя очередь
                float2 code = float2(-v.texcoord.x - 1, v.texcoord.y), high = floor(code / float2(4096, 256));
                float3 mid = float3(high.x, high.y, code.x - high.x * 4096) / 128 - 16;
                float late = (code.y - high.y * 256) / 255;
                float4 at = mul(UNITY_MATRIX_VP, mul(unity_ObjectToWorld, float4(mid, 1))), on = ComputeScreenPos(at);
                half bare, seen = Seen(mul(unity_ObjectToWorld, float4(mid, 1)).xyz, on.xy / max(on.w, 0.001), on.w, bare);
                v.vertex.xyz = lerp(mid, v.vertex.xyz, smoothstep(0.08 + 0.5 * late, 0.42 + 0.5 * late, seen));
                v.texcoord.xy = float2(0, -1);
            }
            if (_Sway > 0.5)
            {
                float3 w = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                v.vertex.xyz += mul((float3x3)unity_WorldToObject, EmberSway(w, 1 - v.color.a) + EmberFlutter(w, 1 - v.color.a));
            }
            else if (_Cover < 0.5 && _Hole < 0.5 && EmberBurns(v.color))
            {
                o.burns = 1;
                // кончики языков пламени пляшут
                float rise = (0.96863 - v.color.a) * 23.18, t = _Wind.x;
                float3 w = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                v.vertex.xyz += mul((float3x3)unity_WorldToObject, float3(sin(t * 7.3 + w.y * 9 + w.x * 4), 0.35 * sin(t * 9.1 + w.x * 7), cos(t * 6.1 + w.z * 8)) * (rise * rise * 0.03));
            }
            else if (EmberPaved(v.texcoord.x))
            {
                // камни мостовой и плитка лежат под ногами: их бока почти не спорят со светом, иначе бойцы теряются в ряби
                float low = EmberLow(mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).y);
                v.normal = normalize(lerp(normalize(v.normal), normalize(mul((float3x3)unity_WorldToObject, float3(0, 1, 0))), low * 0.55));
            }
        }

        void soft (Input IN, SurfaceOutput o, inout fixed4 color) { color.rgb = EmberSoft(color.rgb); }

        void surf (Input IN, inout SurfaceOutput o)
        {
            half cut = 1, bare = 0; // сколько осталось до края просвета и насколько он близко
            #ifndef UNITY_PASS_SHADOWCASTER
            half seen = Seen(IN.worldPos, IN.screenPos.xy / max(IN.screenPos.w, 0.001), IN.screenPos.w, bare);
            if (seen < 0.99 && IN.uv_Skin.y > -0.5) // листья уже съёжились сами
            {
                half chip = EmberChip(IN.worldPos, normalize(IN.worldNormal), _Hole);
                cut = seen - (_Hole > 0.5 ? 0.55 + 0.45 * chip : chip); // ядро кроны и ветки уходят раньше листьев, их срез прячется под листвой
                clip(cut);
            }
            #else
            // Крона пропускает солнце: тень под деревом кружевная. У глубины сцены (в ней смещения теней нет) дыр не бывает
            if (_Sway > 0.5 && IN.color.a < 0.93 && unity_LightShadowBias.z != 0) clip(-EmberLace(IN.worldPos, _WorldSpaceLightPos0.xyz));
            #endif
            half hot = 0;
            half3 heat = 0;
            if (_Tint.a < 0.999)
            {
                hot = EmberBreak(IN.worldPos, normalize(IN.worldNormal), _Tint.a);
                heat = dot(_Flash.rgb, 1) > 0.01 ? _Flash.rgb : half3(1, 0.8, 0.4); // чем светится пролом: у огненных жаром, у ледяных холодом
            }
            half glow = _Sway > 0.5 ? 0 : 1 - IN.color.a;
            half3 n = normalize(IN.worldNormal), view = normalize(IN.viewDir), edge = 0;
            half turned = 1 - saturate(dot(n, view)), flash = _Flash.a < 0 ? -_Flash.a * (0.45 + 0.55 * turned) : _Flash.a;
            half glint = 0, spark = 0, sheen = 0, made = _Sway > 0.5 || _Hole > 0.5 ? 0 : floor(IN.color.a * 255 + 0.5); // 248 волосы, 250 металл, 251 глянец
            if (_Cover > 0.5 && (made < 249.5 || made > 251.5)) made = 0; // у построек блестят только золото, сталь и глянец
            half3 raw = IN.color.rgb;
            half drawn = IN.uv_Skin.x > 0.0005 && IN.uv_Skin.x < 2 ? 1 : 0; // у точки есть рисунок
            half3 magma = 0, ink = 0.5;
            if (drawn > 0)
            {
                ink = IN.uv_Skin.x > 1 ? tex2D(_Kit, IN.uv_Skin - float2(1, 0)).rgb : tex2D(_Skin, IN.uv_Skin).rgb;
                raw *= ink * 2;
                // 249: камень с лавой внутри. Рыжее на рисунке светится само и медленно дышит
                if (made == 249)
                {
                    // У спящего Титана тон тёмный: жар в его трещинах гаснет, и остаются чёрные щели
                    half seam = saturate((ink.r - ink.b) * 1.5 - 0.35), alive = smoothstep(0.55, 0.95, _Tint.r);
                    magma = lerp(half3(1, 0.2, 0.02), half3(1, 0.7, 0.22), saturate(ink.g * 1.5 - 0.35)) * (seam * alive * (1.05 + 0.3 * sin(_Time.y * 1.9 + IN.worldPos.y * 2.6 + IN.worldPos.x * 1.7)));
                    raw *= 1 - 0.85 * saturate(seam * 2) * (1 - alive);
                }
            }
            #ifndef UNITY_PASS_SHADOWCASTER
            bool fiery = IN.burns > 0.99;
            if (fiery) // язык пламени: своего рисунка у него нет, цвет и кромку даёт бегущий шум
            {
                half body;
                raw = EmberFlame(IN.color.rgb, (0.96863 - IN.color.a) * 23.18, IN.worldPos, abs(dot(n, view)), body);
                clip(body - 0.16);
                glow = 1;
            }
            if (IN.uv_Skin.x >= 2 && _Grain > 0.5) raw *= EmberMatter(IN.worldPos, n, IN.uv_Skin, raw);
            if (EmberPaved(IN.uv_Skin.x)) raw = lerp(raw, _Floor.rgb * 1.1, EmberLow(IN.worldPos.y) * 0.4);
            #endif
            half3 paint = raw * _Tint.rgb;
            if (made == 250) // рисунок на металле приглушён: блеск рисует отражение, а от рисунка остаются царапины, грязь и протёртые края
            {
                paint = EmberMetal(lerp(paint, IN.color.rgb * _Tint.rgb * (0.85 + dot(ink, 0.1)), 0.62 * drawn), n, view, _WorldSpaceLightPos0.xyz, saturate(dot(ink, 0.34)),
                    _Cover > 0.5 ? float2(IN.worldPos.x + IN.worldPos.z * 0.7, IN.worldPos.y + IN.worldPos.z * 0.45) * 60.5 : IN.uv_Skin.x > 1 ? (IN.uv_Skin - float2(1, 0)) * _Kit_TexelSize.zw : IN.uv_Skin * _Skin_TexelSize.zw, spark);
                if (_Cover > 0.5) // постройки не обведены контуром и стоят в тени: земля подсвечивает золото снизу тёплым
                {
                    half low = saturate(0.5 - 0.5 * reflect(-view, n).y);
                    paint = paint * 1.1 + IN.color.rgb * half3(1, 0.72, 0.4) * (0.09 + 0.3 * low * low);
                }
            }
            else if (made == 248) sheen = EmberSilk(n, view, _WorldSpaceLightPos0.xyz, saturate(dot(ink, 0.34)));
            else if (made == 251) spark = EmberGloss(n, view, _WorldSpaceLightPos0.xyz);
            bool gilt = _Tint.b > 1.5;
            if (gilt)
            {
                half a = IN.color.a;
                if (a < 0.02) { paint = half3(0.06, 0.9, 0.8) * smoothstep(0.03, 0.5, dot(raw, half3(0.3, 0.55, 0.15))) * 1.4 + raw * 0.35; gilt = false; } // глаза: бирюза
                else if (a > 0.1 && a < 0.2 || a > 0.45 && a < 0.66) { paint = raw * 1.15; gilt = false; } // самоцветы и лёд остаются собой
                else
                {
                    paint = EmberGold(raw, saturate(dot(ink, 0.34)), made, n, view, _WorldSpaceLightPos0.xyz, IN.worldPos,
                        IN.uv_Skin.x > 1 ? (IN.uv_Skin - float2(1, 0)) * _Kit_TexelSize.zw : IN.uv_Skin * _Skin_TexelSize.zw, glint, spark);
                    if (made != 248) made = 250;
                }
            }
            half3 c = lerp(paint, _Flash.rgb, flash);
            c = lerp(c, heat, hot * 0.8);
            half frost = saturate(_Tint.a - 1), rime = 0;
            if (frost > 0.001)
            {
                // Иней ложится сверху, снизу остаются свои цвета, только холоднее
                rime = smoothstep(0.7 - 0.45 * frost, 1.05, n.y + 0.1 * turned) * frost;
                c = lerp(lerp(c, c * half3(0.62, 0.84, 1.06) + half3(0.01, 0.05, 0.1), frost), half3(0.8, 0.92, 1), rime * 0.7);
            }
            c = lerp(c, c * 0.6 + half3(0.4, 0.37, 0.3), (1 - smoothstep(0.05, 0.14, cut)) * (1 - _Hole)); // светлый скол по краю просвета
            c *= lerp(1, clamp(0.36 / max(max(c.r, max(c.g, c.b)), 0.03), 1, 5), bare * 0.85); // внутри кроны светлее: видны листья, а не чёрная изнанка
            if (_Cover < 0.5) { half lift = max(_Edge.w, 0); c = c * (1 + lift) + _Edge.rgb * (0.14 * lift); edge = IN.burns > 0.99 ? 0 : EmberEdge(c, n, view, made > 247 && made < 249 ? 1 : 0) * (made > 185 && made < 196 ? 1 - 0.75 * saturate(-_Edge.w) : 1); } // на помосте кожа контрового света почти не ловит: иначе крыло носа горит полосой; волосы ловят его только светлыми местами: в просветах между прядями цветных полос нет
            o.Albedo = c * (1 - glow) * (_Cover < 0.5 ? 1 + _Own.rgb : 1);
            o.Emission = c * (1.25 * glow) + magma * (1 - flash) + heat * (hot * hot * 0.9) + _Flash.rgb * (flash * 0.6) + half3(1, 0.86, 0.5) * (glint * 0.7) + (gilt ? c * 0.06 : 0) + (made == 250 ? c * 0.1 + spark * (c * 0.6 + 0.4) * _LightColor0.rgb * 0.55 : made == 248 ? sheen * (1.12 - 1.1 * dot(c, half3(0.3, 0.55, 0.15))) * (c * 0.85 + half3(0.11, 0.09, 0.08)) * _LightColor0.rgb * 0.9 : spark * (c * 0.5 + 0.5) * _LightColor0.rgb * 0.5) + (half3(0.3, 0.68, 1) * (turned * turned * 0.6 * frost) + EmberRim(c, n, view) + edge + c * EmberFire(IN.worldPos, n)) * (1 - glow);
            o.Gloss = EmberCloud(IN.worldPos) * (_Cover < 0.5 ? 0.6 : 1); // бойцы темнеют слабее, их должно быть видно
            o.Specular = _Cover < 0.5 && _Sway < 0.5 ? (made > 185 && made < 196 ? 1.55 : 1) : 0; // 187 и 194 — кожа
            o.Alpha = 1;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
