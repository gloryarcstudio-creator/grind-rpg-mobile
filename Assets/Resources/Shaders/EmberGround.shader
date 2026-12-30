// Земля: крупный цвет из карты _Map (её рисует Scenery), мелкая фактура из detail.png.
// Каналы фактуры: красный — трава, зелёный — тропа и камешки, синий — снег.
// Рельеф лежит в soil.png: красный — ветровая рябь, зелёный — плиты и глина, синий — щебень. Где его сколько, говорит карта _Kind (Crust.cs).
// На Огненной горе травы нет, и альфа карты значит другое: где под ногами лава. Её узор лежит в lava.png.
// На погосте за горой альфа снова означает траву.
// Цвет вершин у ровной земли белый. У санного пути он темнит колею, а альфа говорит, сколько поверх свежего снега.
// _Tread — свежие следы вокруг отряда, их рисует Tread.cs.
Shader "Ember/Ground"
{
    Properties
    {
        _Map ("Colors", 2D) = "white" {}
        _Detail ("Detail", 2D) = "gray" {}
        _Soil ("Soil relief", 2D) = "gray" {}
        _Kind ("Where the relief is", 2D) = "black" {}
        _Lava ("Lava", 2D) = "black" {}
        _Tread ("Tread", 2D) = "black" {}
        _Rect ("Map rect", Vector) = (0,0,1,1)
        _Lines ("Snow, sand, ash and graveyard lines", Vector) = (1000, 1000, 1000, 1000)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        LOD 150
        CGPROGRAM
        #pragma surface surf Ember finalcolor:soft fullforwardshadows nolightmap
        #pragma target 3.0
        #include "EmberCommon.cginc"

        sampler2D _Map, _Detail, _Soil, _Kind, _Lava, _Tread;
        float4 _Rect; // xy — угол карты в мире, zw — 1/размер
        float4 _Lines; // откуда начинается снег, где он сменяется песком, песок пеплом, а пепел землёй погоста
        float4 _BendA, _BendB, _BendC, _BendD; // как эти границы изгибаются: слева вблизи тропы и у края, потом справа

        static const half _Calm = 0.5;

        struct Input { float3 worldPos; float3 worldNormal; fixed4 color : COLOR; };

        void soft (Input IN, SurfaceOutput o, inout fixed4 color) { color.rgb = EmberSoft(color.rgb); }

        void surf (Input IN, inout SurfaceOutput o)
        {
            float2 p = IN.worldPos.xz;
            half3 wide = tex2D(_Detail, p * 0.061).rgb;
            half3 fine = tex2D(_Detail, p * 0.21).rgb;
            // Границы изогнуты так же, как стены: см. Map.Bend
            float far = abs(p.x), near01 = smoothstep(4, 14, far), far01 = smoothstep(14, 26, far);
            float4 land = p.y - _Lines - (p.x < 0 ? _BendA * near01 + _BendB * far01 : _BendC * near01 + _BendD * far01);
            // Рваный край между травой и тропой
            float2 bend = (float2(fine.g, land.z > 0 && land.w < 0 ? fine.b : fine.r) - 0.5) * 0.9 + (wide.rb - 0.5) * 0.8;
            float2 q = p + bend;
            half4 map = tex2D(_Map, (q - _Rect.xy) * _Rect.zw);
            half snow = smoothstep(-2, 3, land.x + (wide.b - 0.5) * 8);
            half ash = smoothstep(-2, 3, land.z + (wide.b - 0.5) * 8), melt = land.w + bend.y < -2 ? ash * map.a : 0, green = map.a - melt;
            half sand = smoothstep(-2, 3, land.y + (wide.b - 0.5) * 8) * (1 - ash), dune = sand * (1 - green);
            snow *= (1 - sand) * (1 - ash);
            half3 w = half3(green * (1 - snow), (1 - green) * (1 - snow) * (1 - dune * 0.75), snow + dune * 0.75);
            half d = dot(fine, w) * 2 - 1, big = dot(wide, w) * 2 - 1;
            half4 kind = tex2D(_Kind, (q - _Rect.xy) * _Rect.zw);
            map.rgb = lerp(half3(0.80, 0.88, 0.97), map.rgb * IN.color.rgb, IN.color.a);
            half3 c = map.rgb * (1 + d * lerp(0.75, 0.42 - 0.2 * kind.r, max(snow, dune)) + big * 0.3);
            // Следы: рыхлая земля внутри темнее, дальняя от солнца стенка светлее, ближняя в тени
            float2 from = abs(p - _HolePos.xz);
            half trod = tex2D(_Tread, p / 25.6).r, slope = tex2D(_Tread, (p + float2(-0.064, -0.077)) / 25.6).r - trod;
            // Рельеф: солнечный бок гребня светлее, теневой темнее, у песка теплее, у снега и камня холоднее. Плитка повёрнута и чуть гнётся, чтобы повтор не бросался в глаза
            float2 g = float2(p.x * 0.978 + p.y * 0.208, p.y * 0.978 - p.x * 0.208) + float2(sin(p.y * 0.31 + 1.3), sin(p.x * 0.27)) * 0.5;
            half3 soil = tex2D(_Soil, g / 6.4).rgb * 2 - 1;
            half swell = tex2D(_Soil, p / 43 + 0.31).r * 2 - 1;
            half rise = soil.r * kind.r * (1 - trod) * lerp(0.5, 0.3, snow) + soil.g * kind.g * lerp(0.62, -0.5, snow) + soil.b * kind.b * 0.8 + swell * kind.a * lerp(0.3, 0.16, snow)
                + dot(IN.worldNormal.xz, half2(-0.64, -0.77)) * 0.6; // бок намёта к солнцу светлее
            c *= (1 + rise) * lerp(half3(1, 1, 1), lerp(lerp(half3(1.06, 0.97, 0.9), half3(1.02, 0.9, 0.95), dune), half3(0.93, 0.98, 1.07), saturate(snow + kind.g * (1 - sand))), saturate(-rise * 2));
            // каменоломня: сланец выходит на поверхность наклонными пластами, у каждого тёмный край и светлая спина
            half slate = smoothstep(-47, -42, land.x + (wide.b - 0.5) * 8) * (1 - snow) * (1 - sand) * (1 - ash) * (1 - green) * kind.a * 1.4;
            float bed = p.x * 0.27 + p.y * 0.62 + sin(p.x * 0.53 + p.y * 0.21) * 0.55 + sin(p.y * 0.71 - p.x * 0.37 + 1.7) * 0.4 + (fine.r - 0.5) * 0.24;
            half ply = frac(bed);
            c *= 1 + slate * ((frac(floor(bed) * 0.618) - 0.5) * 0.34 - 0.45 * (1 - smoothstep(0.02, 0.12, ply)) + 0.2 * smoothstep(0.7, 0.98, ply));
            // пески: дюны идут грядами, пологий бок светлый до самого гребня, за гребнем лежит розовая тень
            half roll = frac(p.y * 0.25 + p.x * 0.1 + sin(p.x * 0.41 + p.y * 0.13 + 0.4) * 0.4 + sin(p.y * 0.19 - p.x * 0.23 + 1.1) * 0.5 + (fine.b - 0.5) * 0.05), lee = (1 - smoothstep(0, 0.4, roll)) * smoothstep(0, 0.02, roll);
            c *= lerp(half3(1, 1, 1), half3(0.78, 0.64, 0.66), lee * dune * kind.a) * (1 + 0.16 * smoothstep(0.55, 0.96, roll) * dune * kind.a);
            // перевал: заструги, снежные волны от ветра. Они лежат пятнами, за гребнем синяя тень
            half crest = frac(p.x * 0.52 - p.y * 0.3 + sin(p.y * 0.37 + p.x * 0.21) * 0.5 + sin(p.x * 0.29 - p.y * 0.17 + 2) * 0.6 + (fine.b - 0.5) * 0.08), blown = snow * kind.a * smoothstep(-0.35, 0.35, swell);
            c *= lerp(half3(1, 1, 1), half3(0.7, 0.83, 0.98), (1 - smoothstep(0, 0.34, crest)) * smoothstep(0, 0.02, crest) * blown) * (1 + 0.14 * smoothstep(0.6, 0.97, crest) * blown);
            // Земля спокойнее бойцов: от всей мелкой фактуры остаётся доля, крупные пятна цвета не меняются
            c = lerp(map.rgb * (1 + big * 0.3), c, _Calm);
            half loose = saturate(snow + dune + (ash - melt) * 0.8 + (1 - green) * 0.3) * saturate(12.4 - max(from.x, from.y));
            c *= lerp(half3(1, 1, 1), lerp(half3(0.72, 0.66, 0.62), half3(0.62, 0.72, 0.88), snow), trod * loose) * (1 + slope * loose * 0.55);
            // Перевал: голый лёд в низинах, на озере и в логове Хозяина Стужи, а поверху ветер гонит позёмку
            half ice = snow * kind.g;
            float2 ix = ddx(p), iy = ddy(p);
            UNITY_BRANCH
            if (snow > 0.02)
            {
                float2 along = float2(p.x * 0.7 + p.y * 0.71, p.y * 0.7 - p.x * 0.71), ax = float2(ix.x * 0.7 + ix.y * 0.71, ix.y * 0.7 - ix.x * 0.71), ay = float2(iy.x * 0.7 + iy.y * 0.71, iy.y * 0.7 - iy.x * 0.71);
                UNITY_BRANCH
                if (ice > 0.02)
                {
                    // Взгляд уходит в толщу: чем глубже слой, тем сильнее он сдвинут от точки на поверхности
                    float3 eye = _WorldSpaceCameraPos - IN.worldPos;
                    float2 tilt = eye.xz / max(eye.y, 1);
                    half haze = tex2Dgrad(_Lava, (p - tilt * 0.9) * 0.075 + 0.2, ix * 0.075, iy * 0.075).b;
                    half3 body = lerp(half3(0.60, 0.77, 0.84), half3(0.34, 0.53, 0.66), smoothstep(0.26, 0.62, haze));
                    // Трещины: белые на поверхности, мутные в глубине
                    half inner = 1 - smoothstep(0, 0.16, tex2Dgrad(_Lava, (p - tilt * 0.55) * 0.13 + 0.6, ix * 0.13, iy * 0.13).r);
                    half outer = (1 - smoothstep(0.004, 0.03, tex2Dgrad(_Lava, p * 0.098 + (fine.rb - 0.5) * 0.02, ix * 0.098, iy * 0.098).r)) * lerp(0.25, 1, smoothstep(0.34, 0.56, tex2Dgrad(_Lava, p * 0.11 + 0.4, ix * 0.11, iy * 0.11).b));
                    body = lerp(body, half3(0.70, 0.86, 0.93), inner * 0.42);
                    // Застывшие пузырьки воздуха
                    float2 cell = (p - tilt * 0.3) * 1.9, seat = frac(cell) - 0.5;
                    float r = frac(sin(dot(floor(cell), float2(12.99, 78.23))) * 43758.5);
                    half away = length(seat - (float2(r, frac(r * 9.1)) - 0.5) * 0.6), wide1 = 0.05 + 0.11 * frac(r * 5.3);
                    body = lerp(body, half3(0.86, 0.96, 1), step(0.62, r) * (1 - smoothstep(wide1 * 0.8, wide1, away)) * lerp(0.28, 0.6, smoothstep(wide1 * 0.45, wide1 * 0.8, away)));
                    // Небо отражается: облака едут по льду вместе с камерой
                    half sky = smoothstep(0.42, 0.66, tex2Dgrad(_Lava, (p - eye.xz * 0.8) * 0.03 + _Cloud.xy * 2, ix * 0.054, iy * 0.054).b);
                    body = lerp(body, half3(0.80, 0.92, 0.98), sky * 0.34);
                    body = lerp(body, half3(0.95, 1, 1), outer * 0.85);
                    // У берега лёд белёсый и присыпан снегом
                    c = lerp(c, body, smoothstep(0.25, 0.8, ice) * 0.94);
                }
                // Позёмка: длинные рваные пряди снега бегут по ветру, на льду их видно лучше
                half strand = smoothstep(0.50, 0.74, tex2Dgrad(_Lava, along * float2(0.035, 0.19) - float2(_Cloud.w * 0.7, 0), ax * float2(0.035, 0.19), ay * float2(0.035, 0.19)).b);
                strand *= smoothstep(0.36, 0.60, tex2Dgrad(_Lava, along * 0.03 - float2(_Cloud.w * 0.4, 0.5), ax * 0.03, ay * 0.03).b);
                c = lerp(c, half3(0.96, 0.99, 1), strand * snow * lerp(0.35, 0.6, ice));
            }
            half3 glow = 0;
            if (_HolePos.z > _Lines.z - 28 && _HolePos.z < _Lines.w + 22)
            {
                // На берегу лавы земля обожжена, трещины светятся
                float t = _Wind.x;
                half2 rag = (fine.rb - 0.5) * 0.022;
                half cleft = tex2D(_Lava, p * 0.085 + rag).r, burnt = 1 - smoothstep(0.02, 0.3, cleft), core = 1 - smoothstep(0.012, 0.055, cleft); // щель и обожжённая земля вдоль неё
                half twig = 1 - smoothstep(0.01, 0.045, tex2D(_Lava, p * 0.17 + 0.3 + rag * 1.6).r), heat = tex2D(_Lava, p * 0.043 + float2(-t * 0.01, t * 0.005)).b;
                half hot = smoothstep(0.47, 0.54, melt), spill = melt * 2 * (1 - hot);
                // Пятнами по всей горе жар поднимается к самой земле: там трещины между плитами тлеют и дышат
                half rock = ash * (1 - smoothstep(-3, 2, land.w)), seam = smoothstep(0.58, 0.8, tex2D(_Lava, p * 0.017 + 0.37).b) * rock;
                half live = saturate(smoothstep(0.3, 0.95, spill) * (0.45 + 0.8 * heat) + seam * (0.66 + 0.2 * sin(t * 1.1 + heat * 9))) * lerp(0.5, 1, smoothstep(2.5, 7, length(p - _HolePos.xz))), // у самого отряда жар тише: там дерутся
                      fire = max(core, twig * smoothstep(0.3, 0.8, live) * 0.75) * live;
                // Земля вдоль щели спеклась дочерна, сама щель жёлтая посередине и красная к краям, вокруг лежит только слабый отсвет
                c *= (1 - rock * (burnt * 0.3 + core * 0.3 + twig * 0.22)) * (1 - 0.5 * smoothstep(0.3, 0.47, melt));
                glow = (lerp(half3(0.8, 0.12, 0.02), half3(1, 0.52, 0.12), smoothstep(0.35, 0.95, fire)) * fire + half3(1, 0.3, 0.06) * (burnt * burnt * live * 0.15 + spill * spill * spill * (0.13 + 0.04 * sin(t * 1.7 + p.x)))) * (1 - hot);
                float2 gx = ddx(p), gy = ddy(p);
                UNITY_BRANCH
                if (hot > 0) // остальная земля этого не считает
                {
                    // Каменные плиты с толщиной медленно плывут по расплаву. Плиты освещены солнцем, как земля, светится только расплав.
                    // Где жарче, там плиты мельче и расплав между ними шире
                    float2 u = p * 0.12 - float2(t * 0.0196, 0) + (heat - 0.5) * 0.05, ux = gx * 0.12, uy = gy * 0.12;
                    half3 slab = tex2Dgrad(_Lava, u, ux, uy).rgb;
                    half gap = lerp(0.15, 0.58, smoothstep(0.32, 0.72, heat)) + 0.1 * (1 - smoothstep(0.5, 0.72, melt));
                    half top = smoothstep(gap - 0.03, gap + 0.03, slab.r), brim = 1 - smoothstep(gap, gap + 0.22, slab.r);
                    half lid = smoothstep(gap - 0.03, gap + 0.03, tex2Dgrad(_Lava, u + float2(0, 0.018), ux, uy).r) * (1 - top); // торец плиты, его видно со стороны камеры
                    half slant = slab.r - tex2Dgrad(_Lava, u - float2(0.0096, 0.0115), ux, uy).r; // край к солнцу светлый, от солнца тёмный
                    half edge = tex2Dgrad(_Map, (q + float2(0, 0.42) - _Rect.xy) * _Rect.zw, gx * _Rect.zw, gy * _Rect.zw).a, bank = hot * (1 - smoothstep(0.47, 0.54, edge)), solid = max(max(top, lid), bank);
                    half vein = pow(saturate(1 - tex2Dgrad(_Lava, p * 0.31 + float2(-t * 0.0507, 0.4), gx * 0.31, gy * 0.31).r * 5), 2) * smoothstep(0.4, 0.7, heat);
                    half rough = tex2Dgrad(_Soil, (p - float2(t * 0.163, 0)) / 5.3, gx / 5.3, gy / 5.3).b - 0.5;
                    half3 crust = half3(0.2, 0.155, 0.185) * (0.62 + 0.72 * slab.g) * (1 + 1.1 * rough) * (1 + clamp(slant * 4.2, -0.6, 1.5) * brim);
                    crust = lerp(crust, half3(0.1, 0.05, 0.055), lid);
                    crust = lerp(crust, lerp(half3(0.12, 0.07, 0.08), half3(0.3, 0.2, 0.2), 1 - smoothstep(0.42, 0.54, edge)), bank);
                    // Расплав: у камня тёмно-красный, посередине рыжий, жёлтый только в самых горячих местах
                    half skin = tex2Dgrad(_Lava, p * 0.23 - float2(t * 0.05, 0) + (heat - 0.5) * 0.2, gx * 0.23, gy * 0.23).r, h = (1 - saturate(slab.r / gap)) * 0.62 + heat * 0.75 - skin * 0.34;
                    half3 v = lerp(half3(0.56, 0.07, 0.02), half3(0.93, 0.25, 0.03), smoothstep(0.24, 0.64, h));
                    v = lerp(v, half3(1, 0.52, 0.1), smoothstep(0.64, 0.92, h));
                    v = lerp(v, half3(1, 0.82, 0.34), smoothstep(0.92, 1.18, h));
                    // Пузыри: надуваются, лопаются и оставляют кольцо
                    float2 at = p / 1.45 - float2(t * 0.11, 0);
                    float r = frac(sin(dot(floor(at), float2(12.99, 78.23))) * 43758.5), age = frac(t * 0.24 + r * 7), size = (0.1 + 0.13 * r) * smoothstep(0, 0.7, age) + 0.001;
                    float2 to = (frac(at) - 0.5 - (float2(r, frac(r * 9.1)) - 0.5) * 0.6) * 1.45;
                    half away = length(to), blob = (1 - smoothstep(size - 0.025, size, away)) * step(age, 0.74);
                    half pop = (1 - smoothstep(0.02, 0.05, abs(away - size - (age - 0.74) * 1.1))) * step(0.74, age) * (1 - smoothstep(0.74, 0.94, age));
                    v = lerp(v, lerp(half3(0.8, 0.17, 0.02), half3(1, 0.66, 0.2), saturate(0.5 + dot(to, float2(-0.4, 0.75)) / size)), blob);
                    v += half3(0.3, 0.26, 0.12) * ((1 - smoothstep(0.02, 0.055, length(to - float2(-0.3, 0.42) * size))) * blob + pop);
                    c = lerp(c, crust * solid, hot);
                    glow += hot * (v * (1 - solid) + half3(0.62, 0.12, 0.02) * (lid * (0.35 + 0.8 * heat) + brim * brim * top * 0.5 * (0.5 + heat) + bank * 0.45 * smoothstep(0.4, 0.54, edge) + vein * top * 0.9));
                }
            }
            o.Albedo = c;
            o.Emission = o.Albedo * EmberFire(IN.worldPos, half3(0, 1, 0)) + glow;
            o.Gloss = EmberCloud(IN.worldPos);
            o.Alpha = 1;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
