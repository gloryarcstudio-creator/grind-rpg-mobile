// Общий свет игры: мягкий переход тени, тёплый отсвет костра, светлый контур.
#ifndef EMBER_COMMON
#define EMBER_COMMON

float4 _Fire;      // xyz — ближайший горящий очаг, w — радиус света
float4 _FireColor;
float4 _Edge;      // rgb — свет сзади, который обводит бойцов и зверей, w — на сколько они светлее всего вокруг
float4 _Own;       // rgb — насколько свет на живых отличается от света на земле: красный закат не должен перекрашивать самих бойцов
float4 _Floor;     // rgb — цвет дороги в этой земле, w — насколько камни и плитка под ногами спокойнее
float4 _HolePos;   // xyz — точка отряда, w — радиус просвета в кронах
float4 _Wind;      // x — время, y — сила, z больше нуля, когда низкой камере мешает всё, что стоит между ней и точкой _HolePos: столько метров перед точкой не трогать, w — на сколько метров больше для живых

// Просветы: крыша или вышка растворяется ровно там, где за ней стоит боец. xy — середина бойца на экране, z — единица, делённая на радиус, w — далеко ли он от камеры
#define EMBER_GAPS 10
float4 _Gap[EMBER_GAPS];
float _GapLean;    // насколько голова стоящего бойца ближе к камере, чем пояс

// 0 — здесь боец, 1 — здесь никого. deep — далеко ли от камеры сама крыша, leafy — 1 у кроны: в ней просвет шире
half EmberGap (float2 at, float deep, half leafy)
{
    float2 wide = float2(_ScreenParams.x / _ScreenParams.y * 1.3, 1);
    float k = 1;
    for (int i = 0; i < EMBER_GAPS; i++)
    {
        float2 to = at - _Gap[i].xy, q = to * wide * _Gap[i].z;
        k = min(k, dot(q, q) * (1 - 0.28 * leafy) + step(_Gap[i].w * (1 - to.y * _GapLean) - 0.3, deep));
    }
    return smoothstep(0.55, 1, k);
}

sampler2D _Shade;   // мягкие пятна в синем канале: по ним плывут тени облаков и бегут порывы ветра
float4 _Cloud;      // xy — куда уплыли облака, z — как густа их тень, w — куда добежал ветер

// Чем больше число, тем раньше этот кусок уходит из просвета. У куска свой тон, поэтому просвет выламывается целыми кусками, а не точками.
// У ствола и ядра кроны (leafy = 1) срез плавный
half EmberChip (float3 p, half3 n, half leafy)
{
    half3 a = abs(n);
    float2 q = a.y > max(a.x, a.z) ? p.xz : a.x > a.z ? p.zy : p.xy;
    half3 s = tex2Dlod(_Shade, float4((q + p.yx * 0.17) * (0.6 + 0.3 * leafy), 0, 1)).rgb;
    return lerp(0.05 + s.g * 0.72 + (1 - smoothstep(0, 0.3, s.r)) * 0.1, 0.24 + saturate((s.b - 0.2) * 1.7) * 0.64, leafy);
}

// Павший рассыпается по трещинам: сперва между кусками проступает свет, потом куски выпадают один за другим. left — сколько тела
// осталось. Возвращает, как близко точка к краю пролома: там жар ярче всего
half EmberBreak (float3 p, half3 n, half left)
{
    half3 a = abs(n);
    float2 q = a.y > max(a.x, a.z) ? p.xz : a.x > a.z ? p.zy : p.xy;
    half3 s = tex2D(_Shade, q * 0.62 + p.yx * 0.11).rgb;
    half r = 0.01 + s.g * 0.66 + (1 - smoothstep(0, 0.55, s.r)) * 0.32;
    clip(left - r);
    return smoothstep(left - 0.13, left, r) * (1 - 0.8 * smoothstep(0.06, 0.34, s.r)); // светится сама трещина, а не весь кусок
}

// Тень облака над этой точкой: 0 — солнце. Солнца в ней меньше, а свет неба прежний, как в тени дерева
// Насколько точка лежит под ногами: 1 у самой земли, 0 выше голени
bool EmberPaved (float x) { return x >= 2 && (x < 3 || x >= 6 && x < 7); } // камень и обожжённая плитка: ковры, шкуры и доски остаются яркими
float EmberLow (float y) { return (1 - smoothstep(0.12, 0.34, y)) * _Floor.w; }

half EmberCloud (float3 p)
{
    float2 q = p.xz * 0.021 + _Cloud.xy;
    return smoothstep(0.45, 0.62, tex2D(_Shade, q).b + (tex2D(_Shade, q * 2.7 + 0.3).b - 0.44) * 0.28) * _Cloud.z;
}

// Просвет в кроне: больше нуля там, где луч проходит между листьями. Пятно тянется вдоль луча, поэтому дыра сквозная,
// а ветер понемногу переставляет листья, и солнечные пятна под деревом дрожат
half EmberLace (float3 p, float3 light)
{
    float2 q = p.xz - light.xz * (p.y / max(light.y, 0.2));
    q += sin(_Wind.x * float2(1.3, 1.7) + q.yx * 0.9) * (0.05 * _Wind.y);
    return tex2D(_Shade, q * 0.62).b + (tex2D(_Shade, q * 1.9 + 0.4).b - 0.44) * 0.6 - 0.54;
}

// Порыв ветра: светлая волна, которая бежит по траве
half EmberGust (float2 p)
{
    return smoothstep(0.48, 0.72, tex2Dlod(_Shade, float4(p * float2(0.034, 0.055) - _Cloud.w * float2(1, 0.4), 0, 0)).b);
}

half4 LightingEmber (SurfaceOutput s, half3 lightDir, half atten)
{
    half side = dot(s.Normal, lightDir);
    atten = lerp(atten, 1, min(s.Specular, 1) * (1 - smoothstep(0, 0.26, side))); // у бойцов (Specular = 1) там, где свет скользит вдоль лица, своя тень рвётся ступенями: её заменяет плавная граница света
    atten = lerp(atten, 1, max(s.Specular - 1, 0)); // кожа (Specular больше 1): тень от шляпы и капюшона мягче, глаза видно
    half d = smoothstep(-0.12, 0.62, side) * atten * (1 - s.Gloss); // в Gloss лежит тень облака
    return half4(s.Albedo * _LightColor0.rgb * d, s.Alpha);
}

half3 EmberFire (float3 p, half3 n)
{
    float3 to = _Fire.xyz - p;
    float d = length(to);
    half a = saturate(1 - d / max(_Fire.w, 0.01));
    return _FireColor.rgb * a * a * (0.35 + 0.65 * saturate(dot(n, to / max(d, 0.01))));
}

half3 EmberRim (half3 albedo, half3 n, half3 view)
{
    half r = 1 - saturate(dot(n, view));
    return half3(0.55, 0.62, 0.75) * (r * r * r * 0.35 * (0.4 + 0.6 * saturate(n.y + 0.3))) * (albedo * 0.7 + 0.3);
}

// Контровой свет для живых: загораются верхние и задние края тела, поэтому тёмный зверь виден и на тёмной земле
half3 EmberEdge (half3 albedo, half3 n, half3 view, half hair)
{
    half r = 1 - saturate(dot(n, view)), stage = saturate(-_Edge.w); // на помосте свет стоит сзади сбоку, напротив солнца, как на портретах
    half3 from = lerp(half3(0, 0.55, 0.83), half3(0.88, 0.14, 0.45), stage);
    return _Edge.rgb * (smoothstep(0.36 + 0.10 * stage, 0.72 + 0.10 * stage, r) * (0.25 - 0.2 * stage + (0.75 + 0.2 * stage) * saturate(dot(n, from))) * (1 - stage * smoothstep(0.6, 0.9, n.y)) * (albedo * 0.88 + (0.12 + 0.10 * stage) * (1 - 0.9 * hair * stage))) * (1 - 0.38 * hair * stage); // земля и помост контура не ловят
}

// Металл на героях и вещах (альфа вершины 250 из 255, метит art/polish.py): красит вещь отражение воображаемого неба. Внизу тёмная земля, дальше резкая
// черта горизонта, над ней яркая полоса, выше небо глуше, по бокам светлые окна, край ярче середины. Цвет у металла свой, в тени он гуще, у золота и эмали
// он ярче, чем у стали. worn — сколько света на рисунке: протёртое блестит, грязное нет. spark — блик солнца
// at — место на рисунке в его точках: по нему ложится лист царапин (art/scar.py), вблизи они тоньше, чем может сам рисунок
sampler2D _Scar;
half3 EmberMetal (half3 own, half3 n, half3 view, half3 light, half worn, float2 at, out half spark)
{
    half3 away = reflect(-view, n);
    half scar = tex2D(_Scar, at / 110).r - 0.5;
    // Горизонт чуть волнистый, иначе он виден линейкой. Мазки с рисунка сдвигают отражение: блик ломается о них, как на картине
    half y = away.y + 0.1 * sin(away.x * 2.6 - away.z * 1.7) + clamp((worn - 0.5) * 0.3 + scar * 0.5, -0.2, 0.2), band = (y - 0.21) / 0.17;
    half e = lerp(0.2 + 0.34 * smoothstep(-0.9, -0.1, y), 0.46 + 0.92 * exp(-band * band) + 0.22 * smoothstep(0.72, 1, y), smoothstep(-0.06, 0.06, y));
    half turned = 1 - saturate(dot(n, view));
    e += 0.55 * smoothstep(0.72, 0.95, abs(away.x) * 0.92 + away.y * 0.25) + 0.3 * turned * turned * turned;
    // Мягкое светлое пятно на выпуклом месте, как его ставят на портретах. Края пятна рваные: их ломают мазки листа
    half lamp = dot(n, normalize(view + light * 0.35 + half3(0, 0.55, 0))) + scar * 0.07;
    e = (0.84 + 0.32 * worn) * (1 + scar * 0.9) * e * 0.9 + 0.42 * smoothstep(0.86, 0.985, lamp) + 0.5 * smoothstep(0.97, 0.999, lamp);
    e -= 0.45 * max(e - 1, 0);
    half h = max(dot(away, light), 0.001);
    spark = (pow(h, 70) * 1.25 + pow(h, 9) * 0.26) * (0.6 + 0.8 * worn);
    half top = max(own.r, max(own.g, own.b)), low = min(own.r, min(own.g, own.b));
    own *= 1 + 0.42 * (1 - low / max(top, 0.02)) * (1 - top * 0.6);
    return own * lerp(own * 0.45 + 0.02, half3(1.16, 1.16, 1.16), saturate(e * 1.02)) * (0.3 + 0.86 * e) + top * 0.3 * max(e - 0.8, 0);
}

// Золото зверей VIP: тот же металл с отражением неба, а шерсть на нём выгравирована: рисунок листа слегка наклоняет нормаль. Тёмное на звере становится
// червонным золотом, светлое бледным, рога, копыта и носы (251) белым золотом. Раз в три секунды по телу пробегает блик, glint — сколько его здесь.
// own — своя окраска, h — светлота рисунка, made — метка вещи, at — место в мире, uv — место на рисунке в его точках
half3 EmberGold (half3 own, half h, half made, half3 n, half3 view, half3 light, float3 at, float2 uv, out half glint, out half spark)
{
    float3 px = ddx(at), py = ddy(at), a = cross(py, n), b = cross(n, px);
    float det = dot(px, a);
    half3 m = normalize(abs(det) * n - sign(det) * (ddx(h) * a + ddy(h) * b) * 0.0085 + n * 1e-7);
    half t = saturate(dot(own, half3(0.3, 0.55, 0.15)) * 1.5);
    half3 g = made == 251 ? half3(0.95, 0.87, 0.66)
        : lerp(lerp(half3(0.6, 0.28, 0.05), half3(0.92, 0.55, 0.1), smoothstep(0.03, 0.36, t)), half3(1, 0.7, 0.22), smoothstep(0.45, 1, t));
    half3 c = EmberMetal(g * (0.62 + 0.76 * h), m, view, light, saturate(h * 1.1 - 0.05), uv, spark);
    half low = saturate(0.5 - 0.5 * reflect(-view, m).y);
    c += g * half3(1, 0.55, 0.22) * (0.16 * low * low);
    float run = frac(dot(at, float3(0.13, 0.22, 0.09)) - _Wind.x * 0.33);
    glint = smoothstep(0, 0.035, run) * (1 - smoothstep(0.05, 0.11, run)) * saturate(reflect(-view, n).y + 0.45) * (0.35 + 1.3 * h);
    return c;
}

// Язык пламени: альфа от 236 у кончика до 247 у корня и один из двух цветов огня, живого или мёртвого. Метки ставит art/flame.py, другие вещи таких пар не занимают
bool EmberBurns(float4 c)
{
    float3 warm = abs(c.rgb - float3(1, 0.4588, 0.0824)), dead = abs(c.rgb - float3(0.1765, 0.7647, 0.6706));
    return c.a > 0.9236 && c.a < 0.9706 && (max(warm.r, max(warm.g, warm.b)) < 0.012 || max(dead.r, max(dead.g, dead.b)) < 0.012);
}

// Пламя на шлемах, плечах и зверях. rise: 0 у корня языка, 1 у кончика, face: насколько поверхность повёрнута к камере, key — цвет тела огня.
// body — толщина огня в точке: где она меньше 0.16, языка нет. Шум бежит вверх по экрану, поэтому кромка рвётся и язычки живые
half3 EmberFlame(half3 key, half rise, float3 at, half face, out half body)
{
    float2 p = float2(dot(at, UNITY_MATRIX_V[0].xyz), dot(at, UNITY_MATRIX_V[1].xyz));
    float t = _Wind.x;
    half n = (tex2D(_Shade, p * float2(1.5, 0.7) - float2(0, t * 0.55)).b - 0.44) * 1.25 + (tex2D(_Shade, p * float2(3.4, 1.5) + float2(0.3, -t * 1.05)).b - 0.44) * 0.85;
    body = face * (1 - 0.3 * rise) + 0.25 - 0.35 * rise + n * (0.75 + 0.7 * rise);
    half3 deep = key * key * half3(0.92, 0.62, 0.5), core = min(sqrt(key) * 1.16 + half3(0, 0.07, 0.02), 1);
    half3 c = lerp(deep, key, smoothstep(0.2, 0.56, body));
    c = lerp(c, core, smoothstep(0.58, 0.94, body));
    return lerp(c, lerp(core, 1, 0.5), smoothstep(1.04, 1.34, body));
}

// Волосы и бороды (альфа 248, метит art/skins.py): шёлковый блеск поперёк прядей. Прядь свисает вниз по телу, поэтому блик ложится кольцом вокруг головы
// и вспыхивает на изгибах, а нарисованные волоски (lock) рвут его на тонкие нити. Два блика: резкий от солнца и мягкий со стороны зрителя
half EmberSilk (half3 n, half3 view, half3 light, half lock)
{
    half3 t = normalize(half3(0.001, -1, 0) + n * (n.y + 0.0001));
    half w = (lock - 0.5) * 0.5;
    half x = dot(normalize(t + n * (w + 0.1)), normalize(light + view)), y = dot(normalize(t + n * (w - 0.16)), normalize(view + half3(0, 0.55, 0)));
    return (pow(max(1 - x * x, 0.001), 46) * 0.75 + pow(max(1 - y * y, 0.001), 26) * 0.34) * clamp(lock * 1.9 - 0.35, 0, 1.4) * saturate(dot(n, view) * 1.6);
}

// Глянец кожи, рога, камней и глаз (альфа 251): только блик, своя окраска остаётся
half EmberGloss (half3 n, half3 view, half3 light)
{
    half h = max(dot(reflect(-view, n), light), 0.001);
    return pow(h, 22) * 0.3 + pow(h, 4) * 0.07;
}

// Мягкий предел яркости: снег и блики не выгорают в белое пятно
half3 EmberSoft (half3 c)
{
    return min(c, 0.7) + 0.3 * (1 - exp(-max(c - 0.7, 0) / 0.3));
}

// Качание на ветру: weight — насколько гибкая вершина
float3 EmberSway (float3 world, float weight)
{
    float a = _Wind.x * 1.7 + world.x * 0.55 + world.z * 0.4;
    float gust = sin(a) + 0.5 * sin(a * 2.3 + world.y * 1.5);
    return float3(gust, -abs(gust) * 0.15, gust * 0.5) * (weight * 0.075 * _Wind.y);
}

// Дрожь листвы: соседние листья колышутся вразнобой, порыв пробегает по кроне волной
float3 EmberFlutter(float3 world, float weight)
{
    float b = _Wind.x * 4.6 + dot(world, float3(9.1, 7.3, 8.7));
    float wave = 0.55 + 0.45 * sin(_Wind.x * 1.1 + world.x * 0.9 + world.z * 0.7);
    return float3(sin(b), sin(b * 1.31 + 1.7) * 0.7, cos(b * 0.87)) * (weight * weight * 0.022 * wave * _Wind.y);
}

sampler2D _Matter; // общий лист art/matter.py: красный камень, зелёный дерево, синий ткань, прозрачность кость; 0.5 — цвет как есть

// Снег на вещах: мягкие надутые ветром валики, на боках они лежат слоями. Впадины и бока голубеют, гребни белые.
half EmberDrifts (float along, float across)
{
    float wave = across * 7.6 + 1.5 * sin(along * 1.7 + across * 1.1) + 0.7 * sin(along * 4.6 - across * 2.3);
    return smoothstep(0.05, 0.75, 0.5 + 0.5 * sin(wave)) * 0.7 + smoothstep(0.1, 0.8, 0.5 + 0.5 * sin(wave * 2.6 + 1.9 * sin(along * 3.1) + 1.3)) * 0.3;
}

half3 EmberSnow (float3 p, half3 n)
{
    half top = smoothstep(0.35, 0.8, n.y);
    float along = dot(p.xz, float2(0.82, 0.57));
    half m = lerp(EmberDrifts(along, p.y * 1.7), EmberDrifts(along, dot(p.xz, float2(-0.57, 0.82))), top);
    return lerp(half3(0.78, 0.88, 0.99), half3(1.02, 1.01, 1), m) * lerp(half3(0.84, 0.92, 1.02), 1, top);
}

// Мох: подушки с тёмными щелями, на них мелкий ворс и пятна посветлее. Ячейки берутся из листа теней (_Shade) с трёх сторон
half3 EmberMoss (float3 p, half3 n)
{
    half3 w = abs(n); w *= w * w; w /= w.x + w.y + w.z + 0.001;
    float3 q = p + 0.05 * sin(p.yzx * 9.0); // чтобы ячейки не стояли ровной сеткой
    float3 dx = ddx(p), dy = ddy(p);
    half3 big = tex2Dgrad(_Shade, q.zy * 1.5, dx.zy * 1.5, dy.zy * 1.5).rgb * w.x + tex2Dgrad(_Shade, q.xz * 1.5, dx.xz * 1.5, dy.xz * 1.5).rgb * w.y + tex2Dgrad(_Shade, q.xy * 1.5, dx.xy * 1.5, dy.xy * 1.5).rgb * w.z;
    half3 fine = tex2Dgrad(_Shade, q.zy * 4.7, dx.zy * 4.7, dy.zy * 4.7).rgb * w.x + tex2Dgrad(_Shade, q.xz * 4.7, dx.xz * 4.7, dy.xz * 4.7).rgb * w.y + tex2Dgrad(_Shade, q.xy * 4.7, dx.xy * 4.7, dy.xy * 4.7).rgb * w.z;
    half m = smoothstep(0.02, 0.5, big.r) * 0.62 + smoothstep(0.0, 0.7, fine.r) * 0.38;
    return lerp(half3(0.46, 0.60, 0.52), half3(1.16, 1.12, 0.92), m) * (0.90 + 0.22 * big.g) * (0.94 + 0.12 * fine.g);
}

// Рисунок породы по месту в мире. code пишет art/matter.py: порода и единица в целой части, направление волокон в остальном (MeshKit.Turned).
// Лист ложится на грань так, чтобы волокна шли вдоль вещи; у круглых вещей он повёрнут восемью ступенями. Светлое чуть теплее, тёмное холоднее.
half3 EmberMatter (float3 p, half3 n, float2 code, half3 raw)
{
    if (code.y < 0) return EmberSnow(p, n);
    half moss = code.x < 3 ? smoothstep(0.03, 0.10, raw.g - max(raw.r, raw.b)) : 0; // зелёное на камне — мох
    if (moss > 0.98) return EmberMoss(p, n);
    float kind = floor(code.x) - 1, az = (frac(code.x) - 0.02) / 0.96 * 3.14159, el = ((code.y - 0.01) / 0.98 - 0.5) * 3.14159;
    float3 d = float3(cos(az) * cos(el), sin(el), sin(az) * cos(el));
    d = normalize(mul((float3x3)unity_ObjectToWorld, d));
    float3 e1 = abs(d.y) > 0.95 ? float3(1, 0, 0) : normalize(float3(d.z, 0, -d.x)), e2 = cross(d, e1), across = e1, along = d;
    e1 = normalize(cross(e2, d));
    float a = dot(n, e1), b = dot(n, e2), x = abs(a), y = abs(b);
    bool end = abs(dot(n, d)) > 0.76; // торец
    if (end) { across = e1; along = e2; }
    else if (min(x, y) > 0.414 * max(x, y)) across = (e2 * (a < 0 ? -1 : 1) - e1 * (b < 0 ? -1 : 1)) * 0.7071;
    else across = x > y ? e2 : e1;
    // порода: сколько листов в метре поперёк и вдоль, сила
    half3 way = kind < 1.5 ? half3(0.60, 0.60, 1) : kind < 2.5 ? half3(1.25, 0.60, 1) : kind < 3.5 ? half3(1.1, 1.1, 1) : kind < 4.5 ? half3(1.2, 1.2, 1.2) : kind < 5.5 ? half3(1.1, 1.1, 0.6) : half3(2.8, 1.1, 0.9);
    half4 mask = kind < 1.5 || kind > 4.5 && kind < 5.5 ? half4(1, 0, 0, 0) : kind < 2.5 || kind > 5.5 ? half4(0, 1, 0, 0) : kind < 3.5 ? half4(0, 0, 1, 0) : half4(0, 0, 0, 1);
    if (end && mask.g > 0) { mask = half4(0, 0, 0, 1); way = half3(2, 2, 1.3); }
    float3 px = ddx(p), py = ddy(p);
    half m = dot(tex2Dgrad(_Matter, float2(dot(p, across), dot(p, along)) * way.xy, float2(dot(px, across), dot(px, along)) * way.xy, float2(dot(py, across), dot(py, along)) * way.xy), mask);
    half3 o = 1 + (m * 2 - 1) * way.z * half3(1.08, 1, 0.84);
    return moss > 0.01 ? lerp(o, EmberMoss(p, n), moss) : o;
}

#endif
