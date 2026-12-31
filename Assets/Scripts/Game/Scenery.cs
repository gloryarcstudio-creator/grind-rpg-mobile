using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Земля, трава, деревья, стены, ворота, очаги и погода.</summary>
    public partial class Scenery
    {
        readonly World world;
        readonly Transform root;
        readonly Particles bits;
        public Gateways Gates { get; private set; }
        readonly MeshRenderer[] circles, glows, coals;
        /// <summary>Как разгорается холодный очаг.</summary>
        public Tinder Tinder { get; private set; }
        readonly bool[] burning;
        readonly List<Transform> grass = new List<Transform>();
        readonly List<GameObject> spots = new List<GameObject>();
        Portal portal;
        public Portal Portal { get { return portal; } }
        Hoards hoards;
        public Camps Camps;
        public readonly Skies Skies;
        /// <summary>Небу пора проясниться: впереди босс, набег или разговор.</summary>
        public bool Clear;
        readonly Mood mood;
        float weatherIn, sparkIn, lavaIn, warmth;
        int source = -1;

        // Прямоугольник, который покрывает карта земли
        const float X0 = Map.MinX - 9, Y0 = Map.MinY - 12, X1 = Map.MaxX + 9, Y1 = Map.MaxY + 14;
        public const float End = Y1; // дальше на север земля уже без красок

        public Scenery(World world, Transform root, Particles bits)
        {
            this.world = world;
            this.root = root;
            this.bits = bits;
            int fires = world.Map.Hearths.Count;
            circles = new MeshRenderer[fires]; glows = new MeshRenderer[fires]; coals = new MeshRenderer[fires];
            burning = new bool[fires];
            mood = Mood.Of(world.Circle);
            strain = Strain.Of(world.Circle);
            Strain.Wear(strain);
            Skies = new Skies(bits);
        }

        /// <summary>Строит местность. Это самая долгая часть загрузки, поэтому она поделена: после каждой части экран загрузки успевает перерисоваться. Отдаёт готовую долю.</summary>
        public IEnumerator<float> Build()
        {
            for (var part = Ground(); part.MoveNext();) yield return part.Current * 0.55f;
            Grass();
            Plan();
            // Экран заставки смотрит на север, поэтому туда готово больше. Дальше строится уже в игре, см. Approach в Rows.cs
            float south = world.Pos.y - 14, north = world.Pos.y + 42;
            for (int all = Mathf.Max(1, Bare(south, north)); Step(south, north, world.Pos.y);) yield return 0.55f + 0.35f * (1 - Bare(south, north) / (float)all);
            Lights();
            Hearths();
            Gates = new Gateways(world, root, bits);
            yield return 0.92f;
            foreach (var p in waters) Water(p);
            Rounds();
            Frozen();
            yield return 0.95f;
            portal = new Portal(world, root, bits);
            hoards = new Hoards(world, root, bits);
            yield return 1;
        }

        // ---------- Земля ----------
        static readonly Color forestA = MeshKit.Hex(0x3E5B2B), forestB = MeshKit.Hex(0x58742F), forestPath = MeshKit.Hex(0x94724A);
        // Рыжий лес: поляны чуть выгорели, в тени трава тёмная, под деревьями ковёр их листвы (порядок как у tree0..tree4). Всё это тусклее героев: рыжей Искры и Лисы на рыжем не видно
        static readonly Color glade = MeshKit.Hex(0x7A7838), thicket = MeshKit.Hex(0x32553A);
        static readonly Color[] litter = { MeshKit.Hex(0x86603A), MeshKit.Hex(0x656A36), MeshKit.Hex(0x8E7A40), MeshKit.Hex(0x74463A), MeshKit.Hex(0x6E7238) };
        static readonly Color stoneA = MeshKit.Hex(0x4E5E70), stoneB = MeshKit.Hex(0x6D8094), stonePath = MeshKit.Hex(0xB39A6E);
        static readonly Color snowA = MeshKit.Hex(0x86A0BE), snowB = MeshKit.Hex(0xA2B7CE), snowPath = MeshKit.Hex(0x6483A5);

        static readonly Color sandA = MeshKit.Hex(0xC29C78), sandB = MeshKit.Hex(0xD0B28C), sandRed = MeshKit.Hex(0xBE7C60), sandPath = MeshKit.Hex(0xA47C64);
        static readonly Color oasisA = MeshKit.Hex(0x4F7434), oasisB = MeshKit.Hex(0x6B8C3C), wetSand = MeshKit.Hex(0x6E5434);
        static readonly Color ashA = MeshKit.Hex(0x453D46), ashB = MeshKit.Hex(0x5E5254), ashRed = MeshKit.Hex(0x5E403E), ashPath = MeshKit.Hex(0x867E84);
        static readonly Color lakeA = MeshKit.Hex(0x3F6B2E), lakeB = MeshKit.Hex(0x5E8636), wetEarth = MeshKit.Hex(0x4A3E2A), snowRim = MeshKit.Hex(0xC4D6E6), iceEdge = MeshKit.Hex(0x98BCD0), iceDeep = MeshKit.Hex(0x6590AE);
        static readonly Color moorA = MeshKit.Hex(0x3A4656), moorB = MeshKit.Hex(0x55606A), moorHeath = MeshKit.Hex(0x6A5578), moorEarth = MeshKit.Hex(0x4C3F48), moorPath = MeshKit.Hex(0x8E8288), moorDead = MeshKit.Hex(0x393244), moorFloor = MeshKit.Hex(0x7A7684), lampLight = MeshKit.Hex(0xF09A3C);
        static readonly Color[] roads = { forestPath, stonePath, snowPath, sandPath, ashPath, moorPath };
        /// <summary>Цвет утоптанной дороги в этой земле.</summary>
        internal static Color Road(int land) { return roads[land]; }
        static readonly Color groveA = MeshKit.Hex(0x4C8A30), groveB = MeshKit.Hex(0x6FA83C), vaultA = MeshKit.Hex(0x3C4A86), vaultB = MeshKit.Hex(0x4E62A4);

        /// <summary>Земля в логове каждого босса.</summary>
        static readonly Color[] lairs = { MeshKit.Hex(0x755236), MeshKit.Hex(0x8E8270), MeshKit.Hex(0xB9CEE0), MeshKit.Hex(0xD6B890), MeshKit.Hex(0x46393A) };

        /// <summary>Цвет земли в точке, в альфе — густота травы, а на Огненной горе (от AshFrom до GraveFrom) — близость лавы.</summary>
        static Color Soil(Map map, float x, float y)
        {
            float wave = Mathf.Sin(x * 0.45f + y * 0.21f) + Mathf.Sin(y * 0.52f - x * 0.33f), fine = Mathf.Sin(x * 1.7f + y * 0.9f) + Mathf.Sin(y * 1.9f - x * 1.1f);
            float n = Mathf.Clamp01(wave * 0.22f + fine * 0.08f + 0.5f);
            float edge = y + Mathf.Sin(x * 0.7f) * 1.2f + fine * 0.35f;
            float toStone = Mathf.InverseLerp(Map.Zone2 - 2f, Map.Zone2 + 2.5f, edge - Map.Bend(1, x)), toSnow = Mathf.InverseLerp(Map.Zone3 - 5f, Map.Zone3 + 3f, edge - Map.Bend(2, x));
            float sunny = Mathf.Sin(x * 0.21f - y * 0.13f + 0.7f) + Mathf.Sin(y * 0.27f + x * 0.11f + 2.1f) + fine * 0.15f;
            Color wood = Color.Lerp(Color.Lerp(forestA, forestB, n), sunny > 0 ? glade : thicket, Mathf.InverseLerp(0.3f, 1.5f, Mathf.Abs(sunny)) * 0.6f);
            Color c = Color.Lerp(Color.Lerp(wood, Color.Lerp(stoneA, stoneB, n), toStone), Color.Lerp(snowA, snowB, n), toSnow);
            Color path = Color.Lerp(Color.Lerp(forestPath, stonePath, toStone), snowPath, toSnow);
            float grass = Mathf.Lerp(Mathf.Lerp(0.8f + n * 0.2f, Mathf.Clamp01((n - 0.52f) * 4f) * 0.75f, toStone), Mathf.Clamp01((n - 0.7f) * 5f) * 0.4f, toSnow);
            // В каменоломне трава растёт островками, под ней земля зеленее
            c = Color.Lerp(c, Color.Lerp(MeshKit.Hex(0x5E8A2E), snowB, toSnow), toStone * grass * 0.7f);
            float d = map.PathDist(new V2(x, y)) + wave * 0.18f;
            if (toSnow > 0 && y < Map.Zone4) d = Mathf.Lerp(d, Sledway.Dist(map, new V2(x, y)) - 0.25f + wave * 0.08f, toSnow);
            foreach (var h in map.Hearths) d = Mathf.Min(d, V2.Dist(h.Pos, new V2(x, y)) - 2.0f);
            d = Mathf.Min(d, V2.Dist(map.Altar, new V2(x, y)) - 2.7f);
            d = Mathf.Min(d, V2.Dist(map.SoulTree, new V2(x, y)) - 0.6f);
            d = Mathf.Min(d, V2.Dist(Map.Plaza, new V2(x, y)) - Map.PlazaRadius);
            foreach (var s in Content.Shrines) d = Mathf.Min(d, V2.Dist(s.Front, new V2(x, y)) - 0.2f);
            if (x < -1 && y < 0) d = Mathf.Min(d, Mathf.Min(Map.RoadDist(new V2(x, y)) + wave * 0.12f, V2.Dist(Map.TowerDoor, new V2(x, y)) - 1.3f)); // тропа к башне боссов
            float off = Mathf.InverseLerp(1.0f, 1.75f, d);
            if (toSnow > 0)
            {
                // Перевал: в низинах ветер сдул снег до льда, по краям проталины снег белее
                float low = Crust.Low(x, y, fine), ice = Crust.Glaze(low) * toSnow;
                c = Color.Lerp(c, snowRim, Mathf.InverseLerp(0.45f, 0.95f, low) * toSnow * 0.55f);
                c = Color.Lerp(c, Color.Lerp(iceEdge, iceDeep, Mathf.InverseLerp(1.1f, 1.9f, low)), ice);
                grass *= 1 - ice;
            }
            c = Color.Lerp(path, c, off);
            if (toSnow > 0)
            {
                // Замёрзший ручей течёт поперёк санного пути
                c = Color.Lerp(c, snowRim, Sledway.Brook(x, y, 0.3f) * toSnow * 0.7f);
                float stream = Sledway.Brook(x, y) * toSnow;
                c = Color.Lerp(c, Color.Lerp(iceEdge, iceDeep, stream * 0.7f), stream);
                grass *= 1 - stream;
            }
            foreach (var h in map.Caches) d = Mathf.Min(d, V2.Dist(h, new V2(x, y)) - 0.1f); // у сундука трава примята
            float lawn = Mathf.InverseLerp(1.25f, 2.0f, d);
            c.a = grass * lawn;
            Banks(ref c, x, y, n, wave);
            float toSand = Mathf.InverseLerp(Map.Zone4 - 3f, Map.Zone4 + 2.5f, edge - Map.Bend(3, x));
            if (toSand > 0) c = Color.Lerp(c, Sand(x, y, n, wave, fine, off), toSand);
            float ashY = y - Map.Bend(4, x), moorY = y - Map.Bend(5, x);
            float toAsh = Mathf.InverseLerp(Map.Zone5 - 3f, Map.Zone5 + 2.5f, edge - y + ashY);
            if (toAsh > 0)
            {
                float thick = c.a;
                c = Color.Lerp(c, Ash(x, y, n, fine, off), toAsh);
                c.a = ashY < AshFrom ? thick * (1 - toAsh) : Melt(x, y);
            }
            float toMoor = Mathf.InverseLerp(Map.Zone6 - 3f, Map.Zone6 + 2.5f, edge - y + moorY);
            if (toMoor > 0)
            {
                float melt = c.a;
                Color m = Moor(x, y, n, wave, fine, off);
                c = Color.Lerp(c, m, toMoor);
                c.a = moorY < GraveFrom ? melt : m.a * lawn * Mathf.InverseLerp(Map.Zone6 - 1.5f, Map.Zone6 + 1f, moorY);
            }
            foreach (var o in map.Courts)
            {
                // Логово босса: земля утоптана, трава не растёт. Круг некроманта уже закрашен вместе с погостом
                if (o.Land == 5 || Mathf.Abs(y - o.At.y) > 9) continue;
                float bare = Mathf.InverseLerp(o.R + 1.1f, o.R - 0.9f, V2.Dist(o.At, new V2(x, y)) + wave * 0.3f + fine * 0.12f);
                if (bare <= 0) continue;
                float a = c.a;
                c = Color.Lerp(c, MeshKit.Shade(lairs[o.Land], 0.88f + n * 0.24f), bare * 0.92f);
                c.a = o.Land == 4 ? a : a * (1 - bare);
            }
            foreach (var z in map.Vips)
            {
                // Золотые звери видны на сочной траве рощи и на синем полу сокровищницы. Стены VIP-зон стоят прямо, кроме северной
                float rug = Mathf.Clamp01(Gateways.Rug(z, x, y) * 4 + 1); // сквозь ковёр трава не растёт
                c.a *= 1 - rug;
                float k = Mathf.Clamp01((Mathf.Min(Mathf.Min(x - z.X0, y - z.Y0), Mathf.Min(Map.LineY(z.Line, x) - y, Map.SideX(y, 1) + 0.4f - x)) + wave * 0.12f) * 1.1f);
                if (k <= 0) continue;
                bool grove = z.Line == 2;
                c = Color.Lerp(c, grove ? Color.Lerp(groveA, groveB, n) : Color.Lerp(vaultA, vaultB, n), k * 0.92f);
                c.a = grove ? Mathf.Max(c.a, k * (0.72f + 0.28f * n)) * (1 - rug) : c.a * (1 - k);
            }
            return c;
        }

        /// <summary>Берега: у лесного озера мокрая земля и густая трава, под льдом перевала синева и снежная кромка.</summary>
        static void Banks(ref Color c, float x, float y, float n, float wave)
        {
            var at = new V2(x, y);
            if (Mathf.Abs(y - Map.Lake.Mid.y) < 10)
            {
                float shore = Map.Lake.Dist(at) + wave * 0.16f, green = Mathf.InverseLerp(3.4f, 0.9f, shore), wet = Mathf.InverseLerp(0.7f, 0.1f, shore);
                float thick = Mathf.Max(c.a, green * (0.8f + 0.2f * n));
                c = Color.Lerp(c, Color.Lerp(lakeA, lakeB, n), green * 0.8f);
                if (Map.OnPier(at)) wet = 1;
                c = Color.Lerp(c, wetEarth, wet);
                c.a = thick * (1 - wet);
            }
            if (Mathf.Abs(y - Map.Ice.Mid.y) < 8)
            {
                float shore = Map.Ice.Dist(at) + wave * 0.12f, drift = Mathf.InverseLerp(1.5f, 0.35f, Mathf.Abs(shore - 0.35f)), cold = Mathf.InverseLerp(0.1f, -0.5f, shore);
                float thick = c.a * Mathf.InverseLerp(0.2f, 1.4f, shore);
                c = Color.Lerp(Color.Lerp(c, snowRim, drift * 0.7f), Color.Lerp(iceEdge, iceDeep, Mathf.InverseLerp(-0.4f, -2.2f, shore)), cold);
                c.a = thick;
            }
        }

        /// <summary>Пески: светлые гребни, терракотовые пятна, розоватая тропа и зелёный берег оазиса.</summary>
        static Color Sand(float x, float y, float n, float wave, float fine, float off)
        {
            float patch = Mathf.Clamp01((Mathf.Sin(x * 0.31f - y * 0.17f + 1.3f) + Mathf.Sin(y * 0.37f + x * 0.12f) + fine * 0.2f - 0.5f) * 0.9f);
            Color c = Color.Lerp(Color.Lerp(sandA, sandB, n), sandRed, patch * 0.7f);
            c = Color.Lerp(sandPath, c, off);
            c.a = Mathf.Clamp01((n - 0.86f) * 6f) * 0.35f * off;
            float shore = Map.Spring.Dist(new V2(x, y)) + wave * 0.25f;
            float green = Mathf.InverseLerp(4.6f, 2.0f, shore) * off;
            if (green > 0)
            {
                float thick = green * (0.75f + 0.25f * n);
                c = Color.Lerp(c, Color.Lerp(oasisA, oasisB, n), green * 0.9f);
                c.a = Mathf.Max(c.a, thick);
            }
            float wet = Mathf.InverseLerp(0.75f, 0.15f, shore);
            if (wet > 0) { c = Color.Lerp(c, wetSand, wet); c.a *= 1 - wet; }
            return c;
        }

        static readonly string[] BendNames = { "_BendA", "_BendB", "_BendC", "_BendD" };

        /// <summary>Отсюда и до погоста альфа карты земли означает лаву, а не траву. Плитки травы на горе не ставятся.</summary>
        const float AshFrom = Map.Zone5 - 2f, GraveFrom = Map.Zone6 - 2f;

        /// <summary>Погост: тёмная трава, рыжеватые прогалины сырой земли, каменный пол часовни и голый круг некроманта.</summary>
        static Color Moor(float x, float y, float n, float wave, float fine, float off)
        {
            float patch = Mathf.Clamp01((Mathf.Sin(x * 0.29f - y * 0.23f + 2.1f) + Mathf.Sin(y * 0.33f + x * 0.21f) + fine * 0.25f - 0.35f) * 0.9f);
            float heath = Mathf.Clamp01((Mathf.Sin(x * 0.41f + y * 0.17f + 0.6f) + Mathf.Sin(y * 0.29f - x * 0.36f + 1.9f) - 0.55f) * 1.1f); // вереск растёт лиловыми пятнами
            Color c = Color.Lerp(moorPath, Color.Lerp(Color.Lerp(Color.Lerp(moorA, moorB, n), moorHeath, heath * 0.55f), moorEarth, patch * 0.75f), off);
            float thick = (0.72f + 0.28f * n) * (1 - patch * 0.85f);
            var at = new V2(x, y);
            float bare = Mathf.InverseLerp(Map.RingRadius + 0.9f, Map.RingRadius - 0.7f, V2.Dist(Map.Ring, at) + wave * 0.16f);
            c = Color.Lerp(c, MeshKit.Shade(moorDead, 0.9f + n * 0.25f), bare);
            float floor = Mathf.Clamp01(Mathf.Min(4.1f - Mathf.Abs(x - Map.Chapel.x), 2.9f - Mathf.Abs(y - Map.Chapel.y)) * 3f);
            c = Color.Lerp(c, MeshKit.Shade(moorFloor, 0.86f + n * 0.2f), floor);
            c.a = thick * (1 - bare) * (1 - floor);
            return c;
        }

        /// <summary>Гора: серый пепел, рыжие пятна жжёной земли, светлая тропа.</summary>
        static Color Ash(float x, float y, float n, float fine, float off)
        {
            float patch = Mathf.Clamp01((Mathf.Sin(x * 0.27f + y * 0.19f + 0.7f) + Mathf.Sin(y * 0.41f - x * 0.15f) + fine * 0.25f - 0.4f) * 0.8f);
            return Color.Lerp(ashPath, Color.Lerp(Color.Lerp(ashA, ashB, n), ashRed, patch * 0.65f), off);
        }

        /// <summary>Близость лавы для шейдера земли: половина — кромка, единица — глубина, ноль — дальше двух метров от берега.</summary>
        static float Melt(float x, float y)
        {
            V2 deep;
            float d = Map.LavaDist(new V2(x, y), out deep);
            return Mathf.Clamp01(0.5f - d / (d < 0 ? 1.2f : 4f));
        }

        /// <summary>Цвет для миникарты: светлее, потому что на неё не падает солнце.</summary>
        public static Color GroundColor(Map map, float x, float y)
        {
            var at = new V2(x, y);
            if (Map.OnPier(at) && Map.Lake.Dist(at) < 0.3f) return MeshKit.Hex(0xB98A58);
            if (Map.Ice.Dist(at) < 0) return MeshKit.Hex(0xA8DCF4);
            bool water = Map.Spring.Dist(at) < 0 || Map.Lake.Dist(at) < 0, lava = y > AshFrom && Melt(x, y) > 0.5f;
            lava &= !OverBridge(x, y);
            Color c = water ? MeshKit.Hex(0x3FB2C4) : lava ? MeshKit.Hex(0xFF7A22) : MeshKit.Shade(Soil(map, x, y), 1.4f);
            c.a = 1;
            return c;
        }

        IEnumerator<float> Ground()
        {
            const float cell = 0.4f;
            int w = Mathf.CeilToInt((X1 - X0) / cell), h = Mathf.CeilToInt((Y1 - Y0) / cell);
            var px = new Color[w * h];
            for (int j = 0; j < h; j++)
            {
                for (int i = 0; i < w; i++)
                {
                    float x = X0 + (i + 0.5f) * cell, y = Y0 + (j + 0.5f) * cell;
                    Color c = Soil(world.Map, x, y);
                    if (strain != null) c = strain.Soil(c, x, y, y - Map.Bend(4, x) > AshFrom && y - Map.Bend(5, x) < GraveFrom ? 0 : c.a); // на горе альфа значит лаву
                    px[j * w + i] = c;
                }
                if (j % 24 == 23) yield return 0.5f * j / h;
            }
            // Под рыжими деревьями лежит ковёр листвы: трава берёт цвет отсюда же и почти вся спрятана под листьями
            for (int t = 0; t < world.Map.Props.Count; t++)
            {
                Prop p = world.Map.Props[t];
                if (p.Kind != PropKind.Tree) continue;
                float r = 1.5f + 1.15f * p.Scale;
                Color fallen = strain == null ? litter[Variety(t + 2) % 5] : strain.Litter(Variety(t + 13) / 5);
                for (int j = Mathf.Max(0, (int)((p.A.y - r - Y0) / cell)); j <= Mathf.Min(h - 1, (int)((p.A.y + r - Y0) / cell)); j++)
                    for (int i = Mathf.Max(0, (int)((p.A.x - r - X0) / cell)); i <= Mathf.Min(w - 1, (int)((p.A.x + r - X0) / cell)); i++)
                    {
                        float x = X0 + (i + 0.5f) * cell, y = Y0 + (j + 0.5f) * cell;
                        float k = Mathf.Clamp01((1 - V2.Dist(p.A, new V2(x, y)) / r) * 2.2f + (Mathf.Sin(x * 2.9f + y * 1.7f) + Mathf.Sin(y * 3.3f - x * 2.1f)) * 0.14f);
                        Color c = px[j * w + i];
                        float grown = Mathf.InverseLerp(0.02f, 0.4f, c.a); // на тропе и у костра листву вымели
                        c = Color.Lerp(c, fallen, k * (0.2f + 0.45f * grown));
                        c.a = px[j * w + i].a * (1 - 0.72f * k);
                        px[j * w + i] = c;
                    }
            }
            // Под деревьями и камнями земля темнее, а трава ниже
            foreach (var p in world.Map.Props)
            {
                if (p.Kind == PropKind.Oasis || p.Kind == PropKind.Lava || p.Kind == PropKind.Pond) continue;
                float r = p.R + 0.9f;
                V2 lo = new V2(Mathf.Min(p.A.x, p.B.x) - r, Mathf.Min(p.A.y, p.B.y) - r), hi = new V2(Mathf.Max(p.A.x, p.B.x) + r, Mathf.Max(p.A.y, p.B.y) + r);
                for (int j = Mathf.Max(0, (int)((lo.y - Y0) / cell)); j <= Mathf.Min(h - 1, (int)((hi.y - Y0) / cell)); j++)
                    for (int i = Mathf.Max(0, (int)((lo.x - X0) / cell)); i <= Mathf.Min(w - 1, (int)((hi.x - X0) / cell)); i++)
                    {
                        V2 at = new V2(X0 + (i + 0.5f) * cell, Y0 + (j + 0.5f) * cell);
                        float k = Mathf.Clamp01(1 - (V2.Dist(Map.Closest(p, at), at) - p.R * 0.6f) / (r - p.R * 0.6f));
                        Color c = MeshKit.Shade(px[j * w + i], 1 - 0.34f * k * k);
                        c.a = at.y - Map.Bend(4, at.x) < AshFrom || at.y - Map.Bend(5, at.x) >= GraveFrom ? px[j * w + i].a * (1 - 0.6f * k) : px[j * w + i].a;
                        px[j * w + i] = c;
                    }
            }
            // Фонари и свечи погоста: тёплый круг лежит и на земле, и на траве, потому что трава берёт цвет отсюда же
            foreach (var o in Lanterns())
            {
                float r = o.z;
                for (int j = Mathf.Max(0, (int)((o.y - r - Y0) / cell)); j <= Mathf.Min(h - 1, (int)((o.y + r - Y0) / cell)); j++)
                    for (int i = Mathf.Max(0, (int)((o.x - r - X0) / cell)); i <= Mathf.Min(w - 1, (int)((o.x + r - X0) / cell)); i++)
                    {
                        float k = Mathf.Clamp01(1 - V2.Dist(new V2(o.x, o.y), new V2(X0 + (i + 0.5f) * cell, Y0 + (j + 0.5f) * cell)) / r);
                        k *= k * (3 - 2 * k);
                        Color c = px[j * w + i], lit = new Color(Mathf.Min(1, c.r * 0.95f + lampLight.r * 0.55f), Mathf.Min(1, c.g * 0.9f + lampLight.g * 0.55f), Mathf.Min(1, c.b * 0.8f + lampLight.b * 0.55f), c.a);
                        px[j * w + i] = Color.Lerp(c, lit, k);
                    }
            }
            Glades(px, w, h, cell);
            foreach (var p in world.Map.Hearths)
                for (int j = 0; j < h; j++)
                {
                    float y = Y0 + (j + 0.5f) * cell;
                    if (Mathf.Abs(y - p.Pos.y) > 2) continue;
                    for (int i = 0; i < w; i++)
                    {
                        float d = V2.Dist(p.Pos, new V2(X0 + (i + 0.5f) * cell, y));
                        if (d < 1.9f) { float melt = px[j * w + i].a; px[j * w + i] = MeshKit.Shade(px[j * w + i], Mathf.Lerp(0.45f, 1f, d / 1.9f)); px[j * w + i].a = melt; }
                    }
                }
            yield return 0.55f;
            var bytes = new Color32[px.Length];
            for (int i = 0; i < px.Length; i++) bytes[i] = px[i];
            var map = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            map.SetPixels32(bytes);
            map.Apply(false);
            var near = new float[px.Length];
            foreach (var p in world.Map.Props)
            {
                if (p.Kind == PropKind.Oasis || p.Kind == PropKind.Lava || p.Kind == PropKind.Pond) continue;
                float r = p.R + 0.8f;
                for (int j = Mathf.Max(0, (int)((Mathf.Min(p.A.y, p.B.y) - r - Y0) / cell)); j <= Mathf.Min(h - 1, (int)((Mathf.Max(p.A.y, p.B.y) + r - Y0) / cell)); j++)
                    for (int i = Mathf.Max(0, (int)((Mathf.Min(p.A.x, p.B.x) - r - X0) / cell)); i <= Mathf.Min(w - 1, (int)((Mathf.Max(p.A.x, p.B.x) + r - X0) / cell)); i++)
                    {
                        V2 at = new V2(X0 + (i + 0.5f) * cell, Y0 + (j + 0.5f) * cell);
                        near[j * w + i] = Mathf.Max(near[j * w + i], Mathf.Clamp01(1.3f - V2.Dist(Map.Closest(p, at), at) / r));
                    }
            }
            var kind = new Texture2D(w, h, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            for (int j = 0; j < h; j++)
            {
                if (j % 32 == 31) yield return 0.6f + 0.25f * j / h;
                for (int i = 0; i < w; i++)
                {
                    // У камней и стен песок наметён гладко, а плиты засыпаны
                    Color c = Crust.At(world.Map, X0 + (i + 0.5f) * cell, Y0 + (j + 0.5f) * cell);
                    float k = 1 - near[j * w + i];
                    bytes[j * w + i] = new Color(c.r * k, c.g * k, c.b, c.a);
                }
            }
            kind.SetPixels32(bytes);
            kind.Apply(false);
            var rect = new Vector4(X0, Y0, 1f / (w * cell), 1f / (h * cell));
            // Снег, песок, пепел и погост начинаются там же, где стоят изогнутые стены
            Gfx.Ground.SetVector("_Lines", new Vector4(Map.Zone3, Map.Zone4, Map.Zone5, Map.Zone6));
            for (int k = 0; k < 4; k++) Gfx.Ground.SetVector(BendNames[k], new Vector4(Map.BendPart(2, k), Map.BendPart(3, k), Map.BendPart(4, k), Map.BendPart(5, k)));
            Gfx.Ground.SetTexture("_Map", map); Gfx.Ground.SetTexture("_Kind", kind); Gfx.Ground.SetVector("_Rect", rect);
            Gfx.Grass.SetTexture("_Map", map); Gfx.Grass.SetVector("_Rect", rect);

            // Куски, как у всей местности: на экране видны два-четыре, остальные отсекает камера
            const float wide = (X1 - X0) / 3, strip = 20.75f;
            for (float y = Y0; y < Y1; y += strip)
            {
                yield return 0.87f + 0.13f * (y - Y0) / (Y1 - Y0);
                for (int i = 0; i < 3; i++)
                {
                    float x = X0 + wide * i;
                    var m = new MeshKit();
                    m.Quad(new Vector3(x + wide, 0, y), new Vector3(x, 0, y), new Vector3(x, 0, y + strip), new Vector3(x + wide, 0, y + strip), Color.white, Color.white);
                    Crust.Drift(world.Map, new V2(x, y), new V2(x + wide, y + strip), m);
                    Sledway.Lay(world.Map, new V2(x, y), new V2(x + wide, y + strip), m);
                    Still(Gfx.Make("ground", m.Build("ground"), Gfx.Ground, root));
                }
            }
        }

        /// <summary>Плитки травы едут за камерой по сетке. Где травы нет, шейдер прячет стебли под землю.</summary>
        const float Tile = 4f;
        void Grass()
        {
            for (int i = 0; i < 48; i++)
            {
                var r = Gfx.Make("grass", Blades(i % 2, 1), Gfx.Grass, root);
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.gameObject.SetActive(false);
                grass.Add(r.transform);
            }
        }

        readonly Dictionary<int, Mesh> blades = new Dictionary<int, Mesh>();
        float thick = 1;

        /// <summary>Плитка травы, в которой осталась доля травинок. Травинки в файле перемешаны, поэтому редеет вся плитка.</summary>
        Mesh Blades(int kind, float share)
        {
            StaticModel all = Models.Env("grass" + kind);
            if (share >= 1) return all.Mesh;
            int key = kind * 100 + Mathf.RoundToInt(share * 100);
            Mesh m;
            if (blades.TryGetValue(key, out m)) return m;
            var some = new int[(int)(all.Triangles.Length / 3 * share) * 3];
            System.Array.Copy(all.Triangles, some, some.Length);
            m = new Mesh { name = "grass", vertices = all.Points, normals = all.Normals, colors32 = all.Colors, triangles = some };
            m.RecalculateBounds();
            return blades[key] = m;
        }

        /// <summary>Переключает траву и пятна вместо теней, когда меняется качество картинки.</summary>
        void Dress()
        {
            if (thick != Quality.Grass)
            {
                thick = Quality.Grass;
                for (int i = 0; i < grass.Count; i++) grass[i].GetComponent<MeshFilter>().sharedMesh = Blades(i % 2, thick);
            }
            if (spots.Count > 0 && spots[0].activeSelf != Quality.Spots) foreach (var s in spots) s.SetActive(Quality.Spots);
        }

        void PlaceGrass(Vector3 focus)
        {
            bool bare = Map.OnArena(new V2(focus.x, focus.z)); // на вершине башни земли нет
            int cx = Mathf.RoundToInt(focus.x / Tile), cz = Mathf.RoundToInt((focus.z + 1.5f) / Tile), n = 0;
            for (int j = -3; j <= 4; j++)
                for (int i = -2; i <= 2; i++)
                {
                    int gx = cx + i, gz = cz + j, h = Mathf.Abs(gx * 73856093 ^ gz * 19349663);
                    if (bare || gz * Tile > AshFrom + 0.5f + Map.Bend(4, gx * Tile) && gz * Tile < GraveFrom + Map.Bend(5, gx * Tile)) continue; // на горе трава не растёт
                    // Чётность плитки выбирает рисунок, поворот прячет повтор
                    Transform t = Free(h & 1, ref n);
                    if (t == null) continue;
                    t.position = new Vector3(gx * Tile, 0, gz * Tile);
                    t.rotation = Quaternion.Euler(0, (h >> 1 & 3) * 90, 0);
                }
            for (int i = 0; i < grass.Count; i++) { bool on = (used & 1L << i) != 0; if (grass[i].gameObject.activeSelf != on) grass[i].gameObject.SetActive(on); }
            used = 0;
        }
        long used;
        Transform Free(int kind, ref int n)
        {
            for (int i = kind; i < grass.Count; i += 2) if ((used & 1L << i) == 0) { used |= 1L << i; return grass[i]; }
            for (int i = 1 - kind; i < grass.Count; i += 2) if ((used & 1L << i) == 0) { used |= 1L << i; return grass[i]; }
            return null;
        }

        // ---------- Деревья, камни, заборы (по рядам их ставит Rows.cs) ----------
        static readonly string[] shining =
        {
            "lamp0", "lamp1", "lamp2", "minecart1", "anvil0", "chains0", "hearse0", "shed4", "barrels1",
            "hive0", "menhir0", "menhir1", "menhir2", "dolmen0", "icethrone0", "colossus0", "stela0", "clutch0", "trove0", "nest0", "bonethrone0", "pyre0",
            "riches0", "riches1", "giltpost0",
        };

        /// <summary>Вливает предмет в кусок местности, а его силуэт в общий кусок теней.</summary>
        static void Merge(Dictionary<int, MeshKit> chunks, Dictionary<int, MeshKit> casters, V2 at, Quaternion turn, float size, StaticModel model)
        {
            Chunk(chunks, at).At(Gfx.W(at), turn, size).Add(model);
            Chunk(casters, at).At(Gfx.W(at), turn, size).Add(model.Get(Part.Shade));
        }

        /// <summary>Статуи, корни, кости и камни святынь вливаются в общие куски своей местности. Ивы стоят отдельно, как все деревья.</summary>
        IEnumerator<float> Landmarks(Dictionary<int, MeshKit> chunks, Dictionary<int, MeshKit> hot, Dictionary<int, MeshKit> casters, Dictionary<int, MeshKit> dark)
        {
            foreach (var s in world.Map.Sights)
            {
                if (s.Model == "boat0" || !Here(s.At)) continue; // лодка качается на воде, её двигает Sights
                yield return 0;
                StaticModel shade = Models.Shade(s.Model), model = s.Model.StartsWith("willow") ? Coat(s.Model, (int)(s.At.x * 7)) : Models.Env(s.Model);
                Vector3 at = Gfx.W(s.At);
                Quaternion turn = Quaternion.Euler(0, s.Turn, 0);
                if (shade == null) Merge(s.Model.StartsWith("chapel") || s.Model.StartsWith("ruin") ? hot : chunks, casters, s.At, turn, s.Scale, model);
                else
                {
                    MeshRenderer r = Gfx.Make("prop", model.Mesh, Gfx.Leaves, root, false);
                    r.receiveShadows = true;
                    r.transform.position = at;
                    r.transform.rotation = turn;
                    r.transform.localScale = Vector3.one * s.Scale;
                    r.gameObject.isStatic = true;
                    Chunk(casters, s.At).At(at, turn, s.Scale).Add(shade);
                }
                if (s.Model.StartsWith("statue") || s.Model == "root1" || s.Model == "root3" || shade != null) Spots.Still(Chunk(dark, s.At), s.At, 1.5f * s.Scale);
            }
            for (int i = 0; i < Content.Shrines.Length; i++)
            {
                ShrineDef d = Content.Shrines[i];
                if (!Here(d.At)) continue;
                yield return 0;
                Merge(chunks, casters, d.At, Quaternion.Euler(0, Sights.Face(d), 0), 1, Models.Env("shrine" + i));
                Spots.Still(Chunk(dark, d.At), d.At, 1.2f);
            }
        }

        const float ChunkSize = 12f;
        static MeshKit Chunk(Dictionary<int, MeshKit> chunks, V2 at)
        {
            int key = Mathf.FloorToInt((at.x + 100) / ChunkSize) * 1000 + Mathf.FloorToInt((at.y + 100) / ChunkSize);
            MeshKit m;
            if (!chunks.TryGetValue(key, out m)) chunks[key] = m = new MeshKit();
            return m;
        }

        static int Variety(int seed) { return Mathf.Abs(seed * 7919) >> 2; }

        /// <summary>Ограда и вышка логова в каждой земле: лес, каменоломня, перевал, пустыня, Огненная гора, погост.</summary>
        static readonly string[] Yards = { "palisade", "scrapwall", "icewood", "ragwall", "grate", "bonefence" }, Watch = { "tower0", "tower3", "tower4", "tower5", "tower1", "tower2" };

        static string File(Prop p, int seed)
        {
            int n = Variety(seed);
            switch (p.Kind)
            {
                case PropKind.Tree: return "tree" + n % 5;
                case PropKind.Pine: return "pine" + n % 2;
                case PropKind.SnowPine: return "snowpine" + n % 2;
                case PropKind.Bush: return "bush" + n % 3;
                case PropKind.Rock: return (p.A.y < Map.Zone2 ? "rock" : "grey") + n % 2;
                case PropKind.SnowRock: return "snowrock" + n % 2;
                case PropKind.Stump: return "stump0";
                case PropKind.Tent: return "tent0";
                case PropKind.Shack: return "tent3";
                case PropKind.Nomad: return "tent1";
                case PropKind.Palm: return "palm" + n % 2;
                case PropKind.Cactus: return "cactus" + n % 2;
                case PropKind.Thorn: return "thorn" + n % 3;
                case PropKind.SandRock: return "sandrock" + n % 2;
                case PropKind.Pillar: return "pillar0";
                case PropKind.Column: return "column" + n % 2;
                case PropKind.Basalt: return "basalt" + n % 2;
                case PropKind.LavaRock: return "lavarock" + n % 2;
                case PropKind.Charred: return "charred" + n % 2;
                case PropKind.Obsidian: return "obsidian" + n % 2;
                case PropKind.Ribs: return "ribs0";
                case PropKind.Skull: return "dskull0";
                case PropKind.Forge: return "tent2";
                case PropKind.Grave: return "grave" + n % 8;
                case PropKind.DeadTree: return "deadtree" + n % 3;
                case PropKind.Yew: return "yew" + n % 2;
                case PropKind.Crypt: return "crypt0";
                case PropKind.Tower: return Watch[Map.ZoneOf(p.A)];
                case PropKind.Booty: return "booty" + Map.ZoneOf(p.A);
                case PropKind.Yurt: return "yurt0";
                case PropKind.Kiln: return "kiln0";
                default: return "cart0";
            }
        }

        /// <summary>Звено частокола: колья смотрят наружу лагеря, у некоторых щит или рогатка.</summary>
        static void Palisade(MeshKit m, MeshKit dark, Prop p, int seed, string model)
        {
            Vector3 a = Gfx.W(p.A), b = Gfx.W(p.B), d = b - a;
            float r = MeshKit.Hash(seed * 17 + 5);
            Quaternion turn = Quaternion.Euler(0, Mathf.Atan2(d.z, -d.x) * Mathf.Rad2Deg, 0);
            float size = d.magnitude / 1.3f * 1.03f;
            StaticModel link = Models.Env(model + (r < 0.62f ? 0 : r < 0.8f ? 1 : 2));
            m.At((a + b) * 0.5f, turn, size).Add(link, 0.92f + r * 0.14f);
            dark.At((a + b) * 0.5f, turn, size).Add(link.Get(Part.Shade));
        }

        static void LongWall(MeshKit m, MeshKit dark, Prop p, int seed)
        {
            Vector3 a = Gfx.W(p.A), d = Gfx.W(p.B) - a;
            float len = d.magnitude;
            Quaternion face = Quaternion.Euler(0, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, 0);
            bool fence = p.Kind == PropKind.Fence, ice = p.Kind == PropKind.IceWall, sand = p.Kind == PropKind.SandWall, basalt = p.Kind == PropKind.BasaltWall, grave = p.Kind == PropKind.GraveWall;
            int n = Mathf.Max(1, Mathf.RoundToInt(len / (fence ? 0.52f : 1.15f)));
            for (int i = 0; i < n; i++)
            {
                float r = MeshKit.Hash(seed * 13 + i), q = MeshKit.Hash(seed * 29 + i * 3);
                Quaternion turn = face * Quaternion.Euler(fence ? (q - 0.5f) * 8 : 0, fence ? (r - 0.5f) * 30 : (r - 0.5f) * 10 + (ice || q > 0.5f ? 180 * Mathf.Round(q) : 0), fence ? (r - 0.5f) * 7 : 0);
                Vector3 at = a + d * ((i + 0.5f) / n);
                float size = fence ? 0.92f + q * 0.16f : 1f;
                StaticModel link = Models.Env(fence ? "post" + (int)(r * 2.99f) : ice ? "ice" + (int)(r * 1.99f) : sand ? "sandwall" + (i + seed) % 2 : basalt ? "basaltwall" + (i + seed) % 2 : grave ? "gravewall" + (i + seed) % 2 : "wall" + (int)(r * 1.99f));
                m.At(at, turn, size).Add(link, 0.9f + q * 0.18f);
                dark.At(at, turn, size).Add(link.Get(Part.Shade));
            }
        }

        /// <summary>Сорта цветов: ромашки, колокольчики, золотые чаши.</summary>
        static readonly string[] Blooms = { "flowers", "flowers1", "flowers2" };

        /// <summary>Цветы, грибы, папоротник, листья, камешки: только украшение, сквозь них можно ходить.</summary>
        IEnumerator<float> Decor(Dictionary<int, MeshKit> plain, Dictionary<int, MeshKit> glow)
        {
            int done = 0;
            for (int i = 0; i < 2380; i++)
            {
                float x = Mathf.Lerp(Map.MinX + 1, Map.MaxX - 1, MeshKit.Hash(i * 7 + 11)), y = Mathf.Lerp(Map.MinY + 1, Map.MaxY - 4, MeshKit.Hash(i * 7 + 12)), r = MeshKit.Hash(i * 7 + 13);
                var at = new V2(x, y);
                if (!Here(at)) continue;
                if (++done % 12 == 0) yield return 0;
                float path = Map.ZoneOf(at) == 2 ? Mathf.Min(world.Map.PathDist(at), Sledway.Dist(world.Map, at) - 0.9f) : world.Map.PathDist(at);
                if (!Vacant(at)) continue;
                int zone = Map.ZoneOf(at);
                bool shiny = false;
                string name;
                if (path < 1.5f) { if (r > 0.4f) continue; name = zone == 0 ? (r < 0.2f ? "leaves" : "pebbles") : zone == 1 ? "pebbles1" : zone == 2 ? "pebbles2" : zone == 3 ? "pebbles3" : zone == 4 ? "pebbles4" : r < 0.22f ? "deadleaves" : "pebbles5"; }
                else if (zone == 0) name = r < 0.3f ? "leaves" : r < 0.52f ? "flowers" : r < 0.76f ? "fern" : r < 0.86f ? "mushrooms" : r < 0.94f ? "pebbles" : "log";
                else if (zone == 1) { shiny = r > 0.9f; name = r < 0.5f ? "pebbles1" : r < 0.6f ? "bones" : r < 0.76f ? "fern" : r < 0.82f ? "log" : r < 0.9f ? "leaves" : "crystal"; }
                else if (zone == 3) name = r < 0.36f ? "pebbles3" : r < 0.88f ? "drybush" : r < 0.94f ? "hornskull" : "bones";
                else if (zone == 4) { shiny = r > 0.62f && r < 0.94f; name = r < 0.44f ? "pebbles4" : r < 0.62f ? "burntbush" : r < 0.76f ? "cinders" : r < 0.85f ? "fireflower" : r < 0.94f ? "lavacrack" : "bones"; }
                else if (zone == 5) { shiny = r > 0.86f; name = r < 0.24f ? "deadleaves" : r < 0.46f ? "drygrass" : r < 0.6f ? "pebbles5" : r < 0.68f ? "rose" : r < 0.75f ? "skulls" : r < 0.8f ? "bones" : r < 0.86f ? "fern" : r < 0.95f ? "glowshroom" : "candles"; }
                else { shiny = r > 0.86f; name = r < 0.24f ? "drift" : r < 0.5f ? "tussock" : r < 0.6f ? "berries" : r < 0.81f ? "pebbles2" : r < 0.86f ? "bones" : "icecrystal"; }
                if (name.StartsWith("pebbles") && (zone == 2 || MeshKit.Hash(i * 7 + 15) < 0.5f)) continue; // мелких камней немного: сплошная крошка рябит под ногами, а на снегу его комья похожи на кубики
                string own = Instead(name, i);
                if (own != null) { name = own; shiny = true; }
                else if (name == "flowers") name = Blooms[(int)(MeshKit.Hash(i * 7 + 16) * 2.99f)];
                else if (name == "mushrooms" && MeshKit.Hash(i * 7 + 16) < 0.45f) name = "mushrooms1";
                var m = Chunk(shiny ? glow : plain, at);
                m.At(Gfx.W(at, name == "leaves" ? 0.01f : 0), Quaternion.Euler(0, r * 3600, 0), 0.8f + MeshKit.Hash(i * 7 + 14) * 0.5f);
                m.Add(shiny ? Models.Env(name) : Coat(name, i, name == "leaves" || name == "deadleaves"));
            }
            Plant(glow);
            // Кувшины у шатров, камыш и кувшинки оазиса
            foreach (var p in world.Map.Props)
                if (p.Kind == PropKind.Nomad) Place(plain, "pots", p.A + new V2(p.A.x > 0 ? -1.9f : 1.9f, -0.5f), p.Turn, 1.1f);
            for (int i = 0; i < 26; i++)
            {
                float a = i * 2.39996f, far = i < 17 ? Map.OasisRadius + (MeshKit.Hash(i + 900) - 0.35f) * 0.7f : Map.OasisRadius * (0.35f + MeshKit.Hash(i + 900) * 0.45f);
                Place(plain, i < 17 ? "reeds" : "lily", Map.Oasis + new V2(Mathf.Cos(a), Mathf.Sin(a)) * far, i * 77, 0.9f + MeshKit.Hash(i + 950) * 0.5f, i < 17 ? 0f : 0.05f);
            }
            // Лесное озеро: камыш по берегу, кувшинки на воде. Место у мостков свободно
            for (int i = 0; i < 44; i++)
            {
                float a = i * 2.39996f, q = MeshKit.Hash(i + 700), rim = Map.Lake.Rim(a);
                bool shore = i < 26;
                V2 at = Map.Lake.Mid + new V2(Mathf.Cos(a), Mathf.Sin(a)) * (shore ? rim + (q - 0.55f) * 0.7f : rim * (0.45f + q * 0.45f));
                if (Mathf.Abs(at.x - Map.Pier.x) < Map.DeckHalf + 0.5f && at.y < Map.Pier.y + 6.2f || V2.Dist(at, new V2(14, 28.6f)) < 1.9f) continue;
                Place(plain, shore ? "reeds" : "lily", at, i * 77, 0.9f + MeshKit.Hash(i + 750) * 0.6f, shore ? 0f : 0.05f);
            }
            // Замёрзшее озеро: сугробы и ледяные кристаллы по кромке
            for (int i = 0; i < 26; i++)
            {
                float a = i * Mathf.PI / 13, q = MeshKit.Hash(i + 800);
                if (q < 0.25f) continue;
                V2 at = Map.Ice.Mid + new V2(Mathf.Cos(a), Mathf.Sin(a)) * (Map.Ice.Rim(a) + 0.35f + q * 0.3f);
                Place(q > 0.86f ? glow : plain, q > 0.86f ? "icecrystal" : "drift", at, i * 77, 0.8f + q * 0.7f);
            }
            yield return 0;
            for (var part = Paving.Lay(world.Map, at => Here(at) ? Chunk(plain, at) : null, laying * ChunkSize - 100, (laying + 1) * ChunkSize - 100); part.MoveNext();) yield return 0;
            if ((laying + 1) * ChunkSize - 100 > Map.Zone3 && laying * ChunkSize - 100 < Map.Zone4) Sledway.Dress(world.Map, (name, at, turn, size) => Place(plain, name, at, turn, size));
            yield return 0;
            foreach (var c in world.Map.Courts) Place(glow, "court" + c.Land, c.At, 0, 1);
            yield return 0;
            Heat(plain, glow);
            yield return 0;
            Candles(glow);
        }

        /// <summary>Кладёт мелочь в свой кусок. Чужому ряду она достанется, когда дойдёт до него.</summary>
        void Place(Dictionary<int, MeshKit> chunks, string name, V2 at, float turn, float size, float up = 0)
        {
            if (!Here(at)) return;
            var m = Chunk(chunks, at);
            m.At(Gfx.W(at, up), Quaternion.Euler(0, turn, 0), size);
            m.Add(Models.Env(name));
        }

        static bool OverBridge(float x, float y) { foreach (var b in Map.Bridges) if (Mathf.Abs(x - b.x) < Map.BridgeHalf + 0.2f && Mathf.Abs(y - b.y) < 2.8f) return true; return false; }

        /// <summary>Мосты через лаву, гейзеры и камни по берегам.</summary>
        void Heat(Dictionary<int, MeshKit> plain, Dictionary<int, MeshKit> glow)
        {
            float from = laying * ChunkSize - 100;
            if (from + ChunkSize < Map.Zone5 - 12 || from > Map.Zone6 + 6) return; // лава течёт только на Огненной горе
            foreach (var b in Map.Bridges)
            {
                if (!Here(b)) continue;
                MeshRenderer r = Gfx.Make("bridge", Models.Env("bridge0").Mesh, Gfx.Solid, root);
                r.transform.position = Gfx.W(b);
                r.gameObject.isStatic = true;
                Kindle("fire_bridge", root, Gfx.W(b), Quaternion.identity, 1);
            }
            foreach (var v in world.Map.Vents) Place(glow, "vent0", v, v.x * 50, 1.35f);
            int seed = 0;
            for (float x = Map.MinX - 6; x < Map.MaxX + 6; x += 0.62f)
                for (int side = -1; side <= 1; side += 2)
                {
                    seed++;
                    bool bridge = false;
                    foreach (var b in Map.Bridges) if (Mathf.Abs(x - b.x) < Map.BridgeHalf + 0.6f) bridge = true;
                    if (!bridge) Bank(plain, glow, new V2(x, Map.RiverY(x) + side * (Map.RiverHalf + 0.25f)), seed);
                }
            foreach (var o in Map.Pools)
                for (int i = 0; i < 18; i++)
                {
                    float a = i * Mathf.PI / 9;
                    Bank(plain, glow, (Mathf.Cos(a) * (o.B.x - o.A.x) + Mathf.Sin(a) * (o.B.y - o.A.y) > 0 ? o.B : o.A) + new V2(Mathf.Cos(a), Mathf.Sin(a)) * (o.R + 0.2f), ++seed);
                }
        }

        List<Vector3> posts;
        /// <summary>Фонари вдоль тропы погоста: x, y и поворот.</summary>
        List<Vector3> Lamps()
        {
            if (posts != null) return posts;
            var all = posts = new List<Vector3>();
            float gone = 0;
            int side = 1;
            for (int i = 1; i < world.Map.Path.Count; i++)
            {
                V2 a = world.Map.Path[i - 1], b = world.Map.Path[i], d = (b - a).Norm;
                for (float far = V2.Dist(a, b), t = 0; t < far; t += 0.5f)
                {
                    gone += 0.5f;
                    if (gone < 7.5f) continue;
                    V2 at = a + d * t + new V2(d.y, -d.x) * (side * 2.1f);
                    bool free = at.y > Map.Zone6 + 2 && V2.Dist(at, Map.Ring) > Map.RingRadius + 0.6f && V2.Dist(world.Map.Resolve(at, 0.3f, world.Map.Gates.Count, Content.Vips.Length), at) < 0.01f;
                    foreach (var h in world.Map.Hearths) if (V2.Dist(h.Pos, at) < 4) free = false;
                    if (!free) continue;
                    gone = 0;
                    side = -side;
                    all.Add(new Vector3(at.x, at.y, side < 0 ? 180 : 0));
                }
            }
            return all;
        }

        /// <summary>Круги тёплого света на погосте: x, y и радиус. Фонарь висит сбоку от столба.</summary>
        List<Vector3> Lanterns()
        {
            var all = new List<Vector3>();
            foreach (var o in Lamps()) all.Add(new Vector3(o.x + (o.z > 90 ? 0.6f : -0.6f), o.y, 3f));
            foreach (var p in world.Map.Props) if (p.Kind == PropKind.Grave && (p.A.x * 7 + p.A.y * 13) % 5 < 1.4f) all.Add(new Vector3(p.A.x, p.A.y - 0.6f, 1.5f));
            all.Add(new Vector3(Map.Chapel.x - 2.8f, Map.Chapel.y, 2.6f));
            return all;
        }

        /// <summary>Огни погоста: фонари вдоль тропы, свечи у святыни в часовне и по краю круга некроманта, сам круг.</summary>
        void Candles(Dictionary<int, MeshKit> glow)
        {
            if ((laying + 1) * ChunkSize - 100 < Map.Zone6 - 6) return;
            foreach (var o in Lamps()) Place(glow, "gravelamp", new V2(o.x, o.y), o.z, 1);
            for (int i = 0; i < 6; i++) Place(glow, "candles", Map.Chapel + new V2(i % 2 == 0 ? 3.3f : -3.3f, -1.9f + (i / 2) * 1.9f + (i % 2) * 0.3f), i * 70, 0.9f + MeshKit.Hash(i + 640) * 0.3f);
            for (int i = 0; i < 12; i++)
            {
                float a = (i * 30 + 15) * Mathf.Deg2Rad;
                Place(glow, "candles", Map.Ring + new V2(Mathf.Cos(a), Mathf.Sin(a)) * (Map.RingRadius - 0.1f), i * 97, 0.8f + MeshKit.Hash(i + 660) * 0.35f);
            }
        }

        /// <summary>Тёплый свет под фонарями и у свечей, знак в круге некроманта.</summary>
        void Lights()
        {
            var warm = new MeshKit();
            foreach (var o in Lanterns())
            {
                Color core = new Color(1, 0.62f, 0.24f, 0.42f), mid = new Color(1, 0.5f, 0.18f, 0.16f), rim = new Color(1, 0.4f, 0.15f, 0);
                for (int i = 0; i < 16; i++)
                {
                    float a = i * Mathf.PI / 8, b = a + Mathf.PI / 8;
                    Vector3 c = new Vector3(o.x, 0, o.y), u = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * o.z, v = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)) * o.z;
                    warm.Tri(c, c + v * 0.42f, c + u * 0.42f, core, mid, mid);
                    warm.Quad(c + u * 0.42f, c + v * 0.42f, c + v, c + u, mid, rim);
                }
            }
            lamps = Gfx.Make("lamp light", warm.Build("lamp light"), Gfx.Shine, root, false);
            lamps.transform.position = new Vector3(0, 0.045f, 0);
            // Знак на голой земле: то же око, что у Морока на плаще, в двух кольцах
            var m = new MeshKit();
            Color line = See(MeshKit.Hex(0x5CF08A), 0.34f), none = See(line, 0);
            const float outer = Map.RingRadius - 1f, inner = outer - 0.75f;
            foreach (float r in new[] { outer, inner }) { m.Ring(r - 0.16f, r, 72, none, line); m.Ring(r, r + 0.05f, 72, line, line); m.Ring(r + 0.05f, r + 0.22f, 72, line, none); }
            // Око во весь круг: веки, спираль вместо зрачка и лучи
            V2 was = default(V2), low = default(V2);
            for (int i = 0; i <= 28; i++)
            {
                float x = -1 + i / 14f, y = 0.5f * (1 - Mathf.Pow(Mathf.Abs(x), 1.7f));
                V2 up = new V2(x, y) * (inner - 0.1f), down = new V2(x, -y) * (inner - 0.1f);
                if (i > 0) { Strip(m, was, up, 0.1f, 0.1f, line); Strip(m, low, down, 0.1f, 0.1f, line); }
                was = up;
                low = down;
            }
            for (int i = 0; i <= 34; i++)
            {
                float a = i * 0.36f, far = inner * (0.03f + 0.36f * i / 34f);
                var at = new V2(Mathf.Cos(a), Mathf.Sin(a)) * far;
                if (i > 0) Strip(m, was, at, 0.05f + 0.0018f * i, 0.05f + 0.0018f * (i + 1), line);
                was = at;
            }
            for (int side = -1; side <= 1; side += 2)
                for (int i = -2; i <= 2; i++)
                {
                    float a = (90 - i * 23) * Mathf.Deg2Rad, reach = 0.2f - 0.03f * Mathf.Abs(i);
                    var d = new V2(Mathf.Cos(a), side * Mathf.Sin(a));
                    Strip(m, d * (inner * 0.66f), d * (inner * (0.68f + reach)), 0.16f, 0.02f, line);
                }
            // Между кольцами ромбы и насечки
            for (int i = 0; i < 36; i++)
            {
                float a = (90 + i * 10) * Mathf.Deg2Rad, mid = (inner + outer) * 0.5f;
                var d = new V2(Mathf.Cos(a), Mathf.Sin(a));
                if (i % 3 != 0) { Strip(m, d * (mid - 0.12f), d * (mid + 0.12f), 0.05f, 0.05f, line); continue; }
                Strip(m, d * mid, d * (mid + 0.25f), 0.15f, 0.01f, line);
                Strip(m, d * mid, d * (mid - 0.25f), 0.15f, 0.01f, line);
            }
            seal = Gfx.Make("seal", m.Build("seal"), Gfx.Shine, root, false);
            seal.transform.position = Gfx.W(Map.Ring, 0.05f);
        }

        MeshRenderer seal, lamps;

        /// <summary>Знак на земле тлеет, а пока жив некромант и идёт бой, разгорается.</summary>
        void Seal(float time, Vector3 focus)
        {
            bool here = focus.z > Map.Zone6 - 16;
            if (lamps.gameObject.activeSelf != here) lamps.gameObject.SetActive(here);
            if (here)
            {
                float lit = 0.92f + 0.05f * Mathf.Sin(time * 7.3f) + 0.04f * Mathf.Sin(time * 11.9f); // огонь дышит
                Gfx.Color(lamps, new Color(lit, lit, lit, 1), Color.clear);
            }
            bool near = (seal.transform.position - focus).sqrMagnitude < 24 * 24;
            if (seal.gameObject.activeSelf != near) seal.gameObject.SetActive(near);
            if (!near) return;
            bool wakes = world.Duel != null && world.Duel.Def.Body == Body.Necro;
            sealHeat = Mathf.MoveTowards(sealHeat, wakes ? 1 : 0, Time.deltaTime * 0.8f);
            float k = 0.5f + 0.9f * sealHeat + Mathf.Sin(time * (1.4f + sealHeat * 2)) * 0.12f;
            Gfx.Color(seal, new Color(k, k, k, Mathf.Clamp01(k)), Color.clear);
        }
        float sealHeat;

        /// <summary>Камень на берегу лавы: крупный с раскалёнными трещинами или горсть мелких.</summary>
        void Bank(Dictionary<int, MeshKit> plain, Dictionary<int, MeshKit> glow, V2 at, int seed)
        {
            float r = MeshKit.Hash(seed * 17 + 3), q = MeshKit.Hash(seed * 23 + 5);
            if (r < 0.3f) return;
            bool big = r > 0.62f;
            Place(big ? glow : plain, big ? "lavarock" + seed % 2 : "pebbles4", at + new V2((q - 0.5f) * 0.4f, (MeshKit.Hash(seed * 31) - 0.5f) * 0.3f), q * 360, big ? 0.2f + q * 0.17f : 1.1f + q * 0.7f, big ? -0.05f : 0);
        }

        /// <summary>Искры и дым над лавой: точка выбирается наугад рядом с отрядом, вне лавы ничего не летит.</summary>
        void Simmer(float dt, Vector3 focus)
        {
            if (focus.z < AshFrom - 9 || focus.z > GraveFrom + 12 || Map.OnArena(new V2(focus.x, focus.z))) return;
            lavaIn -= dt;
            for (int guard = 0; lavaIn <= 0 && guard < 4; guard++)
            {
                lavaIn += 0.025f;
                float x = focus.x + (R - 0.5f) * 13, z = focus.z + (R - 0.4f) * 22;
                if (z < AshFrom || Melt(x, z) < 0.6f || OverBridge(x, z)) continue;
                Vector3 at = new Vector3(x, 0.05f, z);
                float k = R;
                if (k < 0.5f) bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.9f, 1.1f + R * 1.7f, (R - 0.5f) * 0.6f), 0.9f + R, 0.1f, 0.03f, new Color(1f, 0.78f, 0.32f, 1f), new Color(1f, 0.3f, 0.06f, 0.2f), true, 0, 0.5f, 0, 0, 1.8f);
                else if (k < 0.86f) bits.Emit(Particles.Flame, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.3f, 0.7f + R * 0.5f, 0), 0.6f + R * 0.3f, 0.5f + R * 0.5f, 0.12f, new Color(1f, 0.5f, 0.1f, 0.42f), new Color(0.9f, 0.14f, 0.02f, 0.05f), true, 0, 0.3f, (R - 0.5f) * 0.6f, R - 0.5f, 0.4f);
                else bits.Emit(Particles.Haze, Particles.Pose.Camera, at + Vector3.up * 0.4f, new Vector3(0.25f, 0.7f, 0), 2.2f, 0.6f, 2f, new Color(0.2f, 0.15f, 0.16f, 0.17f), new Color(0.24f, 0.2f, 0.22f, 0), false, 0, 0, R * 6, 0.4f, 0.4f);
            }
            lavaIn = Mathf.Max(lavaIn, -0.05f);
        }

        /// <summary>Полоса вдоль берега: края заданы долей пути от середины и отступом в метрах.</summary>
        static void Belt(MeshKit m, Pond p, float from, float inset, float to, float outset, Color a, Color b)
        {
            const int sides = 60;
            float was = p.Rim(0);
            for (int i = 0; i < sides; i++)
            {
                float u = i * Mathf.PI * 2 / sides, v = (i + 1) * Mathf.PI * 2 / sides, now = p.Rim(v);
                Vector3 d0 = new Vector3(Mathf.Cos(u), 0, Mathf.Sin(u)), d1 = new Vector3(Mathf.Cos(v), 0, Mathf.Sin(v));
                Vector3 in0 = d0 * (was * from + inset), in1 = d1 * (now * from + inset), out0 = d0 * (was * to + outset), out1 = d1 * (now * to + outset);
                m.Tri(in0, out1, out0, a, b, b);
                if (from > 0) m.Tri(in0, in1, out1, a, a, b);
                was = now;
            }
        }

        static Color See(Color c, float a) { c.a = a; return c; }

        /// <summary>Круги, которые расходятся по воде.</summary>
        void Rounds()
        {
            if (ripples[0] != null) return;
            var wave = new MeshKit();
            Color line = new Color(1, 1, 1, 0.34f), gone = new Color(1, 1, 1, 0);
            wave.Ring(0.93f, 0.97f, 40, gone, line);
            wave.Ring(0.97f, 1f, 40, line, gone);
            Mesh mesh = wave.Build("ripple");
            for (int i = 0; i < ripples.Length; i++) ripples[i] = Gfx.Make("ripple", mesh, Gfx.Flat, root, false);
        }

        /// <summary>Сам лёд с трещинами и пузырьками рисует шейдер земли, здесь только снежная кромка озера.</summary>
        void Frozen()
        {
            Pond p = Map.Ice;
            var m = new MeshKit();
            Color pale = See(MeshKit.Hex(0xC8EAFA), 0), snow = See(MeshKit.Hex(0xF2FAFF), 0.85f);
            Belt(m, p, 0.9f, 0, 1, 0, pale, snow);
            Belt(m, p, 1, 0, 1, 0.4f, snow, See(snow, 0));
            Gfx.Make("ice", m.Build("ice"), Gfx.Flat, root, false).transform.position = Gfx.W(p.Mid, 0.035f);
        }

        /// <summary>Плоская полоска на земле от a до b.</summary>
        static void Strip(MeshKit m, V2 a, V2 b, float wideA, float wideB, Color c)
        {
            V2 d = (b - a).Norm, side = new V2(-d.y, d.x);
            Vector3 a0 = Gfx.W(a + side * (wideA / 2), 0.004f), a1 = Gfx.W(a - side * (wideA / 2), 0.004f), b0 = Gfx.W(b + side * (wideB / 2), 0.004f), b1 = Gfx.W(b - side * (wideB / 2), 0.004f);
            m.Tri(a0, b0, a1, c, c, c);
            m.Tri(a1, b0, b1, c, c, c);
        }

        readonly MeshRenderer[] ripples = new MeshRenderer[5];
        float glintIn;

        /// <summary>Круги и блики на ближайшей воде, на льду только блики.</summary>
        void Ripple(float dt, float time, Vector3 focus)
        {
            Pond pool = focus.z > 70 ? Map.Spring : Map.Lake;
            if (sea != null) sea.SetFloat(RainId, Skies.Rain);
            Vector3 at = Gfx.W(pool.Mid);
            bool near = (at - focus).sqrMagnitude < 17 * 17, ice = (Gfx.W(Map.Ice.Mid) - focus).sqrMagnitude < 15 * 15;
            for (int i = 0; i < ripples.Length; i++)
            {
                if (ripples[i].gameObject.activeSelf != near) ripples[i].gameObject.SetActive(near);
                if (!near) continue;
                float t = time * 0.16f + i / (float)ripples.Length, k = t - Mathf.Floor(t), a = (i * 2.4f + Mathf.Floor(t) * 1.7f);
                float size = Mathf.Lerp(0.25f, 1.5f, k), far = (pool.Rim(a) - 1.7f) * MeshKit.Hash(i * 31 + (int)t);
                ripples[i].transform.position = at + new Vector3(Mathf.Cos(a) * far, 0.055f, Mathf.Sin(a) * far);
                ripples[i].transform.localScale = new Vector3(size, 1, size);
                Gfx.Color(ripples[i], new Color(1, 1, 1, Mathf.Sin(k * Mathf.PI)), Color.clear);
            }
            glintIn -= dt;
            if (!near && !ice || glintIn > 0) return;
            glintIn = near ? 0.11f : 0.22f;
            if (!near) { pool = Map.Ice; at = Gfx.W(pool.Mid); }
            float b = R * Mathf.PI * 2, d = Mathf.Sqrt(R) * (pool.Rim(b) - 0.4f);
            bits.Emit(Particles.Star, Particles.Pose.Camera, at + new Vector3(Mathf.Cos(b) * d, 0.12f, Mathf.Sin(b) * d), Vector3.zero, 0.5f, 0.05f, 0.3f, new Color(1, 1, 1, 0.9f), new Color(0.8f, 1, 1, 0), true, 0, 0, R * 6);
        }

        static void Still(MeshRenderer r) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.gameObject.isStatic = true; }

        // ---------- Очаги и ворота ----------
        /// <summary>Модель очага для каждого места карты: сначала стартовый лагерь, дальше по очагу на землю.</summary>
        static readonly int[] Fires = { 0, 1, 2, 3, 4, 5, 6 };
        /// <summary>Пламя под каждую модель: под котлом оно ниже и шире, в открытой чаше выше.</summary>
        static readonly Bonfire.Shape[] Shapes =
        {
            new Bonfire.Shape(1.05f, 0.42f, 0, true), new Bonfire.Shape(1.0f, 0.36f), new Bonfire.Shape(0.82f, 0.36f, 0.20f), new Bonfire.Shape(0.92f, 0.40f, 0.05f, true),
            new Bonfire.Shape(1.15f, 0.42f), new Bonfire.Shape(1.1f, 0.38f), new Bonfire.Shape(0.92f, 0.40f, 0, true)
        };
        Bonfire flames;

        void Hearths()
        {
            var zone = new MeshKit();
            Color rim = new Color(1f, 0.82f, 0.4f, 0.8f), warm = new Color(1f, 0.72f, 0.25f, 0.16f);
            zone.Ring(1.1f, 3.2f, 48, new Color(1f, 0.75f, 0.3f, 0.02f), warm);
            zone.Ring(3.2f, 3.28f, 48, rim, rim);
            zone.Ring(3.28f, 3.5f, 48, new Color(1f, 0.82f, 0.4f, 0.35f), new Color(1f, 0.82f, 0.4f, 0f));
            Mesh zoneMesh = zone.Build("hearth circle");
            var halo = new MeshKit();
            halo.Ring(0f, 1.4f, 32, new Color(1f, 0.55f, 0.2f, 0.55f), new Color(1f, 0.45f, 0.15f, 0.2f));
            halo.Ring(1.4f, 3.6f, 32, new Color(1f, 0.45f, 0.15f, 0.2f), new Color(1f, 0.4f, 0.1f, 0f));
            Mesh haloMesh = halo.Build("hearth halo"), coalMesh = Models.Env("embers0").Mesh;
            flames = new Bonfire(root, bits);
            Tinder = new Tinder(root, bits);

            for (int i = 0; i < circles.Length; i++)
            {
                Vector3 at = Gfx.W(world.Map.Hearths[i].Pos);
                Gfx.Make("hearth", Models.Env("hearth" + Fires[i]).Mesh, Gfx.Painted("hearth" + Fires[i], false), root).transform.position = at;
                coals[i] = Gfx.Make("coals", coalMesh, Gfx.Lit, root, false); // в холодном очаге только зола
                coals[i].transform.position = at;
                coals[i].gameObject.SetActive(false);
                circles[i] = Gfx.Make("circle", zoneMesh, Gfx.Flat, root, false);
                circles[i].transform.position = at + Vector3.up * 0.05f; // ниже подстилок (art/camp.py), чтобы свет не ложился поверх рисунка
                glows[i] = Gfx.Make("halo", haloMesh, Gfx.Shine, root, false);
                glows[i].transform.position = at + Vector3.up * 0.045f;
            }
        }

        /// <summary>Этот оттенок говорит шейдеру EmberLit, что зверь из золота: синего больше полутора.</summary>
        public static readonly Color Gilt = new Color(1f, 1f, 4f, 1f);

        /// <summary>Рисовать ли круги отдыха у очагов. На заставке подсказки не нужны.</summary>
        public bool Rings = true;
        /// <summary>Насколько круг костра зеленеет, пока огонь лечит. См. Mending.cs.</summary>
        public float Mend;

        static float R { get { return Random.value; } }

        public void Tick(float dt, float time, Vector3 focus)
        {
            Skies.Tick(dt, Map.ZoneOf(new V2(focus.x, focus.z)), focus, Clear);
            Gfx.Wind(time, Skies.Wind);
            Dress();
            if (!Map.OnArena(new V2(focus.x, focus.z))) Approach(focus.z);
            PlaceGrass(focus);
            int fire = -1;
            float best = 24 * 24, caught = world.LightProgress;
            int catching = -1;
            for (int i = 0; i < circles.Length; i++)
            {
                bool lit = world.Lit[i];
                Vector3 at = Gfx.W(world.Map.Hearths[i].Pos);
                float d = (at - focus).sqrMagnitude;
                bool near = d < 26 * 26;
                circles[i].gameObject.SetActive(near && Rings);
                bool loading = !lit && Rings && world.AtHearth == i;
                glows[i].gameObject.SetActive(near && (lit || loading));
                if (!lit && !burning[i]) coals[i].gameObject.SetActive(loading);
                if (!near) continue;
                if (lit && !burning[i]) { burning[i] = true; coals[i].gameObject.SetActive(true); if (world.AtHearth == i && Rings) { flames.Kindle(); Tinder.Flare(at); } }
                if (loading) { catching = i; best = d; fire = i; }
                if (lit && d < best) { best = d; fire = i; }
                float f = Mathf.Sin(time * 11 + i) * 0.08f + Mathf.Sin(time * 17.3f) * 0.06f;
                bool blocked = lit && world.AtHearth == i && world.Recovering && world.InCombat; // в бою круг краснеет
                Gfx.Color(circles[i], blocked ? new Color(1f, 0.3f, 0.26f, 0.95f + f) : lit ? Color.Lerp(new Color(1, 1, 1, 0.8f + f), new Color(0.6f, 1.25f, 0.55f, 1f + f), world.AtHearth == i ? Mend : 0) : new Color(0.55f, 0.6f, 0.7f, 0.5f), Color.clear);
                if (loading)
                {
                    // зола темнеет докрасна, вокруг ложится тёплый свет
                    Gfx.Color(glows[i], new Color(1, 1, 1, (0.75f + f) * caught), Color.clear);
                    glows[i].transform.localScale = Vector3.one * (0.55f + 0.45f * caught);
                    Gfx.Color(coals[i], new Color(0.35f + 0.65f * caught, 0.16f + 0.7f * caught * caught, 0.12f + 0.5f * caught * caught, 1), Color.clear);
                }
                if (!lit) continue;
                glows[i].transform.localScale = Vector3.one;
                Gfx.Color(glows[i], new Color(1, 1, 1, 0.75f + f), Color.clear);
                float breath = 0.86f + 0.14f * Mathf.Sin(time * 2.3f + i); // жар то ярче, то тусклее
                Gfx.Color(coals[i], new Color(1, breath, breath * breath, 1), Color.clear);
            }
            // Источник света один: ближний очаг, иначе портал, иначе лава, иначе факел отряда, если в этом круге темно
            const int fromPortal = 10, fromTorch = 11, fromLava = 12, fromCamp = 13, fromBowls = 14, fromAshes = 15;
            bool aloft = Map.OnArena(new V2(focus.x, focus.z));
            int burns = fire;
            V2 lava = new V2(0, 0);
            float shore = !aloft && focus.z > AshFrom - 8 ? Map.LavaDist(new V2(focus.x, focus.z), out lava) : 99;
            if (shore < 8 && (shore + 2) * (shore + 2) < best) fire = -1; // лава ближе очага
            bool dark = mood.Torch > 0;
            int now = fire >= 0 && (!dark || best < 11 * 11) ? fire : portal.Power > 0.05f && (portal.Center - focus).sqrMagnitude < 12 * 12 ? fromPortal : shore < 8 ? fromLava : dark ? fromTorch : -1;
            if (Camps != null && Camps.Power > 0 && (Camps.Light - focus).sqrMagnitude < (fire >= 0 ? best : 11 * 11) && now != fromPortal && now != fromLava) now = fromCamp;
            if (aloft) now = dark ? fromTorch : fromBowls;
            if (Fallen > 0.02f) now = fromAshes; // отряд пал: над ним тлеют последние искры
            if (now != source) { source = now; warmth = 0; }
            warmth = Mathf.MoveTowards(warmth, 1, dt * 1.5f);
            float flicker = 1 + Mathf.Sin(time * 9.7f) * 0.06f + Mathf.Sin(time * 23.1f) * 0.05f;
            if (source < 0) Gfx.FireAt(new Vector3(0, -100, 0), 1, Color.clear);
            else if (source == fromPortal) Gfx.FireAt(portal.Center + Vector3.back, 9f, Lit(portal.Light, 0.75f * portal.Power * warmth));
            else if (source == fromLava) Gfx.FireAt(Gfx.W(lava, 0.9f), 9.5f, Lit(new Color(0.72f, 0.28f, 0.08f, 1), flicker * warmth * Mathf.Clamp01((8 - shore) * 0.4f)));
            else if (source == fromBowls) Gfx.FireAt(Gfx.W(Map.Arena(Map.ZoneOf(world.Pos)), 3f), 13f, Lit(new Color(0.5f, 0.28f, 0.12f, 1), flicker * warmth));
            else if (source == fromCamp) Gfx.FireAt(Camps.Light, 7.5f, Lit(Camps.Tone, flicker * warmth * Camps.Power));
            else if (source == fromAshes) { Gfx.FireAt(Gfx.W(world.Pos, 1.5f), 6.5f, Lit(new Color(0.95f, 0.46f, 0.18f, 1), (flicker + Mathf.Sin(time * 3.1f) * 0.12f) * Fallen)); Embers(dt); }
            else if (source == fromTorch) Gfx.FireAt(Gfx.W(world.Pos, 2.4f), 9f, Lit(strain == null ? new Color(0.85f, 0.52f, 0.27f, 1) : strain.Torch, flicker * warmth * mood.Torch * 1.35f));
            else Gfx.FireAt(Gfx.W(world.Map.Hearths[source].Pos, 1.1f), 8.5f, Lit(new Color(0.85f, 0.45f, 0.17f, 1), flicker * warmth * (source == catching ? caught * 0.85f : 1)));
            // первый язычок показывается не сразу, а после второго удара по камню
            float young = catching >= 0 ? Mathf.Clamp01((caught - 0.36f) / 0.64f) : 1;
            Tinder.Tick(dt, time, catching >= 0 ? caught : -1, catching >= 0 ? Gfx.W(world.Map.Hearths[catching].Pos) : Vector3.zero);
            if (burns >= 0 && young > 0) flames.Burn(dt, time, Gfx.W(world.Map.Hearths[burns].Pos), Shapes[Fires[burns]], catching >= 0 ? 0.22f + 0.43f * young : 1);
            else flames.Out();
            portal.Tick(dt, time, focus);
            hoards.Tick(dt, time, focus);

            Gates.Tick(dt, time, focus);
            Ripple(dt, time, focus);
            Simmer(dt, focus);
            Seal(time, focus);
            Breathe(dt, time, focus);
            Weather(dt, focus);
        }

        float gloom = -1, shown = -1, blaze, blazeShown, fallenShown, skyShown, emberIn;
        /// <summary>Насколько погас мир после поражения, от 0 до 1.</summary>
        public float Fallen;

        void Embers(float dt)
        {
            emberIn -= dt;
            if (emberIn > 0) return;
            emberIn = 0.09f;
            float a = R * Mathf.PI * 2, r = 0.2f + R * 1.1f;
            bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(world.Pos, 0.15f) + new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r), new Vector3((R - 0.5f) * 0.5f, 0.7f + R * 0.8f, (R - 0.5f) * 0.5f), 1.3f + R * 0.8f, 0.05f + R * 0.05f, 0.01f, new Color(1f, 0.6f, 0.22f, 0.9f * Fallen), new Color(1f, 0.3f, 0.1f, 0), true);
        }

        /// <summary>После окна героев свет возвращается, и сумрак надо наложить заново.</summary>
        public void Relight() { shown = -1; }

        /// <summary>Свет дальних земель: на горе дымный красный закат, на погосте лиловые сумерки. Ночью и так темно, там они почти не заметны.</summary>
        public void Shade(Light sun, Camera cam, float dt)
        {
            bool arena = Map.OnArena(world.Pos);
            int land = Map.ZoneOf(world.Pos);
            // краска идёт за взглядом камеры, а не за отрядом: в пролёте через ворота новая земля сразу в своём свете
            Vector3 eye = cam.transform.position, ahead = cam.transform.forward;
            float see = eye.z + ahead.z * (ahead.y < -0.1f ? Mathf.Min(Mathf.Max(14, eye.y * 1.6f), eye.y / -ahead.y) : 14);
            float want = arena ? (land == 5 ? 1 : 0) : Mathf.InverseLerp(Map.Zone6 - 4, Map.Zone6 + 5, see);
            float smoke = arena ? (land == 4 ? 1 : 0) : Mathf.InverseLerp(Map.Zone5 - 4, Map.Zone5 + 5, see) * (1 - want);
            Outline(land, gloom < 0 ? 1 : dt * 1.5f);
            blaze = gloom < 0 ? smoke : Mathf.MoveTowards(blaze, smoke, dt);
            gloom = gloom < 0 ? want : Mathf.MoveTowards(gloom, want, dt);
            if (Mathf.Abs(gloom - shown) + Mathf.Abs(blaze - blazeShown) < 0.002f && Fallen == fallenShown && Skies.Tone == skyShown) return;
            shown = gloom;
            blazeShown = blaze;
            skyShown = Skies.Tone;
            fallenShown = Fallen;
            float weak = (this.mood.Torch > 0.5f ? 0.4f : 1) * (1 - Fallen), k = gloom * weak, f = blaze * weak;
            Mood mood = Fallen > 0 ? this.mood.Ashes(Fallen) : this.mood;
            mood.Apply(sun, cam);
            sun.color = Dye(Dye(mood.Sun, 0.80f, 0.82f, 1.04f, k), 0.99f, 0.87f, 0.84f, f);
            // ночью над могилами луна светит ярче, иначе тёмные рясы сливаются с вереском
            sun.intensity = mood.Power * (this.mood.Torch > 0.5f ? 1 + 0.9f * k : 1 - 0.10f * k);
            RenderSettings.ambientSkyColor = Dye(Dye(mood.Sky, 0.92f, 0.90f, 1.06f, k), 0.88f, 0.80f, 0.94f, f);
            RenderSettings.ambientEquatorColor = Dye(Dye(mood.Side, 0.94f, 0.90f, 1.10f, k), 0.95f, 0.80f, 0.90f, f);
            RenderSettings.ambientGroundColor = Dye(Dye(mood.Low, 0.94f, 0.92f, 1.14f, k), 1.18f, 0.84f, 0.78f, f);
            cam.backgroundColor = Dye(Dye(mood.Back, 0.52f, 0.50f, 1.05f, k), 0.62f, 0.34f, 0.32f, f);
            if (Fallen <= 0) Skies.Shade(sun, this.mood.Torch > 0.5f ? 0.55f : 1);
            Color sky = RenderSettings.ambientSkyColor, side = RenderSettings.ambientEquatorColor;
            float s = sun.intensity * 0.62f;
            Gfx.Own(new Color(sun.color.r * s + (sky.r + side.r) * 0.3f, sun.color.g * s + (sky.g + side.g) * 0.3f, sun.color.b * s + (sky.b + side.b) * 0.3f, 1), OwnLight * (1 - Fallen));
        }

        /// <summary>Какая часть окраски света не ложится на бойцов и зверей: на горе и на погосте они иначе одного цвета с землёй.</summary>
        const float OwnLight = 0.75f;

        /// <summary>Каким светом обведены живые в каждой земле и насколько сильно (в альфе): на тёмной горе и на погосте ярче всего, на снегу и песке почти никак.</summary>
        static readonly Color[] edges = { new Color(1f, 0.90f, 0.62f, 0.85f), new Color(0.90f, 0.94f, 1f, 0.75f), new Color(0.92f, 0.97f, 1f, 0.45f), new Color(1f, 0.92f, 0.74f, 0.5f), new Color(0.84f, 0.92f, 1f, 1.3f), new Color(1f, 0.84f, 0.58f, 1.5f) };
        static readonly float[] lifts = { 0.06f, 0.05f, 0, 0, 0.24f, 0.18f };
        static readonly Color moonEdge = new Color(0.56f, 0.72f, 1f, 1.7f);
        Color edge, road;
        float lift;

        /// <summary>Контровой свет, чтобы бойцы и звери не сливались с землёй.</summary>
        void Outline(int land, float k)
        {
            float night = mood.Torch > 0.5f ? 0.6f : 0;
            edge = Color.Lerp(edge, Color.Lerp(edges[land], moonEdge, night), k);
            lift = Mathf.Lerp(lift, Mathf.Max(lifts[land], night * 0.2f), k);
            Gfx.Edge(edge, edge.a * (1 - 0.7f * Fallen), lift);
            road = Color.Lerp(road, roads[land], k);
            Gfx.Floor(road, 1);
        }

        static Color Dye(Color c, float r, float g, float b, float k) { return new Color(c.r * Mathf.Lerp(1, r, k), c.g * Mathf.Lerp(1, g, k), c.b * Mathf.Lerp(1, b, k), 1); }

        static Color Lit(Color c, float k) { return new Color(c.r * k, c.g * k, c.b * k, 1); }

        /// <summary>Листья в лесу, пепел в каменоломне, снег на перевале, песок на ветру в пустыне, хлопья пепла и искры на горе, туман и блуждающие огни на погосте.</summary>
        void Weather(float dt, Vector3 focus)
        {
            int zone = Map.ZoneOf(new V2(focus.x, focus.z));
            sparkIn -= dt;
            if (mood.Spark.a > 0 && sparkIn <= 0)
            {
                // Светлячки, искры или огоньки сияния: медленно плывут и гаснут
                sparkIn = 0.13f;
                Color c = mood.Spark;
                bits.Emit(Particles.Glow, Particles.Pose.Camera, new Vector3(focus.x + (R - 0.5f) * 13, 0.3f + R * 1.6f, focus.z + (R - 0.4f) * 20), new Vector3((R - 0.5f) * 0.7f, 0.15f + R * 0.35f, (R - 0.5f) * 0.7f), 3.2f + R * 1.5f, 0.12f, 0.04f, new Color(c.r, c.g, c.b, 0.95f), new Color(c.r, c.g, c.b, 0f), true, 0, 0, 0, 0, 1.3f);
            }
            weatherIn -= dt;
            if (weatherIn > 0) return;
            weatherIn = zone == 0 ? 0.28f : zone == 1 ? 0.16f : zone == 2 ? 0.05f : zone == 3 ? 0.07f : zone == 4 ? 0.06f : 0.11f;
            var at = new Vector3(focus.x + (R - 0.5f) * 13, 0, focus.z + (R - 0.4f) * 20);
            if (zone == 0)
            {
                Color c = strain == null ? MeshKit.Hex(R < 0.4f ? 0xD6A04A : R < 0.7f ? 0xC06A42 : 0xBFA052) : Strain.Ramp(strain.Crowns[(int)(R * 2.99f)], 0.35f + R * 0.4f);
                bits.Emit(Particles.Maple, Particles.Pose.Camera, at + Vector3.up * (4 + R * 2), new Vector3(0.5f, -0.95f, -0.2f), 4.6f, 0.34f, 0.32f, c, c, false, 0, 0, R * 6, 1.5f + R * 2, 1.4f);
            }
            else if (zone == 1) bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Vector3.up * R, new Vector3(0.3f, 0.55f, 0), 4.5f, 0.09f, 0.05f, new Color(1f, 0.62f, 0.3f, 0.9f), new Color(1f, 0.4f, 0.2f, 0f), true, 0, 0, 0, 0, 0.9f);
            else if (zone == 3)
            {
                float gust = 0.75f + 0.45f * Mathf.Sin(Time.unscaledTime * 0.5f);
                if (R < 0.17f) bits.Emit(Particles.Haze, Particles.Pose.Camera, at + new Vector3(-3, 0.5f + R * 0.5f, 0), new Vector3(2.6f * gust, 0.1f, 0.5f), 2.6f, 1f, 3f, new Color(0.93f, 0.76f, 0.5f, 0.12f * gust), new Color(0.93f, 0.76f, 0.5f, 0), false, 0, 0, R * 6, 0.3f, 0.6f);
                else bits.Emit(Particles.Glow, Particles.Pose.Camera, at + new Vector3(-3, 0.15f + R * R * 2.4f, 0), new Vector3((3.6f + R * 2) * gust, 0.12f, 0.7f), 1.9f, 0.075f, 0.05f, new Color(1f, 0.86f, 0.6f, 0.85f), new Color(1f, 0.82f, 0.55f, 0.1f), false, 0, 0, 0, 0, 0.8f);
            }
            else if (zone == 4)
            {
                if (R < 0.6f) { float grey = 0.24f + R * 0.3f; bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Vector3.up * (4.5f + R), new Vector3(0.55f, -1f - R * 0.5f, 0.1f), 4.2f, 0.1f + R * 0.07f, 0.09f, new Color(grey, grey * 0.92f, grey * 0.92f, 0.95f), new Color(grey, grey, grey, 0.6f), false, 0, 0, R * 6, 1f, 1.2f); }
                else bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Vector3.up * R, new Vector3(0.6f, 0.9f + R * 0.7f, 0), 3.4f, 0.085f, 0.04f, new Color(1f, 0.6f, 0.2f, 1f), new Color(1f, 0.25f, 0.05f, 0f), true, 0, 0, 0, 0, 1.5f);
            }
            else if (zone == 5)
            {
                float k = R;
                if (k < 0.3f) bits.Emit(Particles.Haze, Particles.Pose.Camera, at + new Vector3(-1.5f, 0.35f + R * 0.3f, 0), new Vector3(0.42f + R * 0.3f, 0.02f, 0.1f), 6f, 2f, 4.4f, new Color(0.78f, 0.76f, 0.94f, 0.15f), new Color(0.78f, 0.76f, 0.94f, 0), false, 0, 0, R * 6, 0.12f, 0.3f);
                else if (k < 0.72f) bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Vector3.up * (0.2f + R), new Vector3((R - 0.5f) * 0.6f, 0.22f + R * 0.3f, (R - 0.5f) * 0.6f), 4f, 0.13f + R * 0.07f, 0.04f, new Color(0.5f, 1f, 0.62f, 0.95f), new Color(0.2f, 0.9f, 0.6f, 0f), true, 0, 0, 0, 0, 1.3f);
                else { Color c = MeshKit.Hex(R < 0.5f ? 0x9A3E4A : 0x5E4468); bits.Emit(Particles.Leaf, Particles.Pose.Camera, at + Vector3.up * (4 + R * 2), new Vector3(0.7f, -0.9f, -0.1f), 4.8f, 0.22f, 0.2f, c, c, false, 0, 0, R * 6, 1.5f + R * 2, 1.4f); }
            }
            else bits.Emit(R < 0.3f ? Particles.Snow : Particles.Glow, Particles.Pose.Camera, at + Vector3.up * 6, new Vector3(-0.7f, -1.7f - R * 0.5f, 0), 3.4f, 0.13f + R * 0.06f, 0.12f, new Color(1, 1, 1, 0.9f), new Color(1, 1, 1, 0.75f), false, 0, 0, R * 6, 0.8f, 0.8f);
        }
    }
}
