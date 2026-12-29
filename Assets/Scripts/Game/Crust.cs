using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Рельеф почвы. Карта говорит шейдеру земли, где лежит ветровая рябь, где плиты, а где щебень,
    /// сама фактура в env/soil.png. Здесь же наметы: пологие бугры песка и снега у камней и стен.
    /// </summary>
    public static class Crust
    {
        /// <summary>Где земля лежит низко: там плиты, глина и открытый лёд.</summary>
        public static float Low(float x, float y, float fine) { return Mathf.Sin(x * 0.23f + y * 0.31f + 0.8f) + Mathf.Sin(y * 0.19f - x * 0.37f + 2.2f) + fine * 0.13f; }

        /// <summary>На перевале ветер сдул снег с низин, и там голый лёд: ноль под снегом, единица на чистом льду.</summary>
        public static float Glaze(float low) { return Mathf.InverseLerp(0.95f, 1.2f, low); }

        /// <summary>Рельеф в точке: красный — рябь, зелёный — плиты, синий — щебень, альфа — пологие дюны и заструги, а в каменоломне пласты сланца.</summary>
        public static Color At(Map map, float x, float y)
        {
            var at = new V2(x, y);
            float wave = Mathf.Sin(x * 0.45f + y * 0.21f) + Mathf.Sin(y * 0.52f - x * 0.33f), fine = Mathf.Sin(x * 1.7f + y * 0.9f) + Mathf.Sin(y * 1.9f - x * 1.1f);
            float edge = y + Mathf.Sin(x * 0.7f) * 1.2f + fine * 0.35f, toSnow = Mathf.InverseLerp(Map.Zone3 - 4f, Map.Zone3 + 3f, edge - Map.Bend(2, x));
            float path = map.PathDist(at) + wave * 0.18f;
            if (toSnow > 0 && y < Map.Zone4) path = Mathf.Lerp(path, Sledway.Dist(map, at) - 0.5f, toSnow);
            foreach (var h in map.Hearths) path = Mathf.Min(path, V2.Dist(h.Pos, at) - 2.4f);
            path = Mathf.Min(path, V2.Dist(map.Altar, at) - 2.7f);
            float off = Mathf.InverseLerp(0.9f, 2.4f, path);
            // Низины с плитами: крупные пятна, которые не совпадают ни с тропой, ни с пятнами цвета
            float low = Low(x, y, fine);
            Color c = Color.clear;
            // Лес: щебень на тропе
            c.b = 0.55f * (1 - off);
            float toStone = Mathf.InverseLerp(Map.Zone2 - 1f, Map.Zone2 + 2.5f, edge - Map.Bend(1, x));
            if (toStone > 0)
            {
                float slab = Mathf.InverseLerp(0.35f, 0.8f, low) * off;
                c = Color.Lerp(c, new Color(0, slab * 0.8f, Mathf.Lerp(0.75f, 0.2f, slab), 0.7f * off * (1 - 0.6f * slab)), toStone);
            }
            if (toSnow > 0)
            {
                float ice = Mathf.Max(Glaze(low) * off, Sledway.Brook(x, y));
                c = Color.Lerp(c, new Color(Mathf.InverseLerp(-0.7f, 0.5f, low) * off * 0.62f * (1 - ice), ice, 0, 0.8f * off * (1 - ice)), toSnow);
            }
            // Озеро перевала: чистый лёд до самых сугробов
            if (Mathf.Abs(y - Map.Ice.Mid.y) < 8) c = Color.Lerp(c, new Color(0, 1, 0, 0), Mathf.InverseLerp(0.15f, -0.55f, Map.Ice.Dist(at) + wave * 0.12f));
            float toSand = Mathf.InverseLerp(Map.Zone4 - 3f, Map.Zone4 + 2.5f, edge - Map.Bend(3, x));
            if (toSand > 0)
            {
                float pan = Mathf.InverseLerp(0.75f, 1.15f, low) * off, shore = Mathf.InverseLerp(2.2f, 4.6f, Map.Spring.Dist(at) + wave * 0.25f);
                float loose = off * shore * (1 - pan);
                c = Color.Lerp(c, new Color(loose, pan * shore, Mathf.Clamp01(0.35f * (1 - off) + 0.6f * Mathf.InverseLerp(0.4f, 0.8f, low) * (1 - pan)) * shore, loose), toSand);
            }
            float toAsh = Mathf.InverseLerp(Map.Zone5 - 3f, Map.Zone5 + 2.5f, edge - Map.Bend(4, x));
            if (toAsh > 0)
            {
                float slab = Mathf.InverseLerp(0.1f, 0.7f, low) * off;
                c = Color.Lerp(c, new Color(0, slab * 0.8f, Mathf.Lerp(0.8f, 0.25f, slab), 0), toAsh);
            }
            float toMoor = Mathf.InverseLerp(Map.Zone6 - 3f, Map.Zone6 + 2.5f, edge - Map.Bend(5, x));
            if (toMoor > 0)
            {
                float mud = Mathf.InverseLerp(0.7f, 1.1f, low) * off;
                c = Color.Lerp(c, new Color(0, mud * 0.7f, 0.5f * (1 - off), 0), toMoor);
            }
            foreach (var o in map.Courts)
            {
                float d = V2.Dist(o.At, at) - o.R;
                if (d > 1.5f) continue;
                // У Хозяина Стужи под ногами замёрзшее зеркало, у остальных утоптанная земля
                c = o.Land == 2 ? Color.Lerp(new Color(0, 1, 0, 0), c, Mathf.InverseLerp(-0.7f, 0.1f, d + wave * 0.1f)) : Color.Lerp(new Color(0, 0, 0.25f, 0), c, Mathf.InverseLerp(-0.5f, 1.5f, d));
            }
            return c;
        }

        /// <summary>Высота намета у стены по землям: в каменоломне и на горе это осыпь, в лесу и на погосте всё закрывает трава.</summary>
        static readonly float[] heaps = { 0, 0.18f, 0.44f, 0.38f, 0.18f, 0 };

        /// <summary>Ветер во всех землях дует слева снизу, поэтому за камнем намет длиннее.</summary>
        static readonly V2 lee = new V2(0.7f, 0.71f);

        static float Wave(float x, float y) { return Mathf.Sin(x * 1.9f + y * 0.7f) * 0.5f + Mathf.Sin(y * 2.3f - x * 1.1f + 1.7f) * 0.3f + Mathf.Sin(x * 4.3f + y * 3.1f) * 0.2f; }

        /// <summary>Лежат ли в этой земле наметы.</summary>
        public static bool Heaped(V2 at) { return heaps[Map.ZoneOf(at)] > 0; }

        /// <summary>Бывает ли у предмета намет: у воды, над лавой и у того, что стоит на своём помосте, его нет.</summary>
        static bool Drifts(Prop p)
        {
            switch (p.Kind)
            {
                case PropKind.Oasis: case PropKind.Pond: case PropKind.Lava: case PropKind.Bridge: case PropKind.Portal: case PropKind.Hoard: case PropKind.Altar:
                case PropKind.Folk: case PropKind.Brazier: case PropKind.SoulTree: case PropKind.Spire: case PropKind.Standard: return false;
            }
            V2 mid = (p.A + p.B) * 0.5f;
            if (p.Kind == PropKind.Relic && p.R < 0.34f || p.R < 0.25f || heaps[Map.ZoneOf(mid)] <= 0) return false;
            return Map.Spring.Dist(mid) > p.R + 1 && Map.Ice.Dist(mid) > p.R + 0.6f;
        }

        /// <summary>
        /// Наметы ложатся в сетку земли и рисуются её шейдером, поэтому сливаются с ней по цвету.
        /// Там, где ходит отряд, они не выше щиколотки, к камню поднимаются круче.
        /// </summary>
        public static void Drift(Map map, V2 from, V2 to, MeshKit m)
        {
            foreach (var p in map.Props)
            {
                V2 mid = (p.A + p.B) * 0.5f;
                if (mid.x < from.x || mid.x >= to.x || mid.y < from.y || mid.y >= to.y || !Drifts(p)) continue;
                int land = Map.ZoneOf(mid);
                float high = heaps[land];
                if (V2.Dist(p.A, p.B) < 0.05f) Heap(m, p.A, p.R, high * Mathf.Sqrt(Mathf.Clamp(p.R, 0.35f, 1.5f)), land == 2 ? 1.05f : 0.95f);
                else Bank(m, p.A, p.B, p.R, high * (p.Kind == PropKind.Palisade ? 0.75f : 1));
            }
        }

        const int Around = 14, Steps = 5;

        /// <summary>Бугор вокруг камня: внутри круга он прячется под моделью, снаружи сходит на нет.</summary>
        static void Heap(MeshKit m, V2 at, float r, float high, float reach)
        {
            var p = new Vector3[Around * Steps];
            for (int i = 0; i < Around; i++)
            {
                float a = i * Mathf.PI * 2 / Around;
                var d = new V2(Mathf.Cos(a), Mathf.Sin(a));
                float side = d.x * lee.x + d.y * lee.y, w = Wave(at.x * 3 + d.x * 1.3f, at.y * 3 + d.y * 1.3f);
                float far = r + reach * (0.8f + 0.42f * side + 0.3f * w) * (0.7f + 0.3f * Mathf.Min(r, 1.3f)), tall = high * (1 + 0.18f * side + 0.22f * w), near = r * 0.45f;
                for (int j = 0; j < Steps; j++)
                {
                    float t = j / (Steps - 1f), k = t * t * (3 - 2 * t);
                    V2 q = at + d * Mathf.Lerp(near, far, t);
                    p[j * Around + i] = Gfx.W(q, j == Steps - 1 ? -0.015f : tall * (1 - k));
                }
            }
            m.Sheet(p, Around, true, false, Color.white);
        }

        static readonly float[] across = { -1, -0.56f, 0, 0.56f, 1 };

        /// <summary>Вал вдоль стены. Его ширина и высота зависят от места на карте, поэтому у соседних звеньев они сходятся.</summary>
        static void Bank(MeshKit m, V2 a, V2 b, float r, float high)
        {
            float len = V2.Dist(a, b);
            V2 d = (b - a).Norm, side = new V2(-d.y, d.x);
            int cols = Mathf.Max(3, Mathf.CeilToInt((len + 0.8f) / 0.95f) + 1);
            var p = new Vector3[cols * across.Length];
            for (int i = 0; i < cols; i++)
            {
                float t = Mathf.Lerp(-0.4f, len + 0.4f, i / (cols - 1f)), end = Mathf.Clamp01(Mathf.Min(t + 0.4f, len + 0.4f - t) / 0.4f);
                V2 on = a + d * t;
                float w = Wave(on.x, on.y);
                for (int j = 0; j < across.Length; j++)
                {
                    float s = across[j], wide = r + 0.62f + 0.34f * w * (s < 0 ? 1 : -0.8f) + 0.12f * (s * (side.x * lee.x + side.y * lee.y)), k = 1 - s * s;
                    p[j * cols + i] = Gfx.W(on + side * (s * wide), j == 0 || j == across.Length - 1 ? -0.015f : high * (0.8f + 0.35f * w) * k * k * end - 0.015f * (1 - end));
                }
            }
            m.Sheet(p, cols, false, true, Color.white);
        }
    }
}
