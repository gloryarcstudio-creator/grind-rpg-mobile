using System;
using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Старая дорога под ногами: в лесу булыжник, в каменоломне тёсаные плиты, в песках глазурованная плитка,
    /// на горе шестигранный базальт, на погосте битые плиты. У костров и ворот она целая, между ними местами вросла в землю.
    /// Камни не выше 3,5 см: круги ударов и дорожка к заданию лежат над ними.
    /// </summary>
    public static class Paving
    {
        /// <summary>Как уложена дорога: шаг рядов, места камней поперёк, насколько камни сбиты с места, поворот наугад и размер камня для проверки соседей.</summary>
        class Way
        {
            public float Step, Shift, Jitter, Spin, Size;
            public float[] Across;
        }

        static readonly Way[] ways =
        {
            new Way { Step = 0.47f, Shift = 0.23f, Jitter = 0.10f, Spin = 180, Size = 0.46f, Across = new[] { -1.06f, -0.55f, -0.03f, 0.49f, 0.98f } },
            new Way { Step = 0.56f, Shift = 0.32f, Jitter = 0.03f, Spin = 5, Size = 0.46f, Across = new[] { -0.98f, -0.34f, 0.32f, 0.96f } },
            new Way { Step = 0.36f, Shift = 0, Jitter = 0, Spin = 0, Size = 0.26f, Across = new float[0] }, // шаг оставлен, чтобы дороги дальше легли как лежали
            new Way { Step = 0.55f, Shift = 0f, Jitter = 0.012f, Spin = 2, Size = 0.50f, Across = new[] { -1.10f, -0.55f, 0f, 0.55f, 1.10f } },
            new Way { Step = 0.665f, Shift = 0.385f, Jitter = 0f, Spin = 0, Size = 0.62f, Across = new[] { -1.15f, -0.385f, 0.385f, 1.15f } },
            new Way { Step = 0.74f, Shift = 0.36f, Jitter = 0.08f, Spin = 180, Size = 0.66f, Across = new[] { -0.98f, -0.20f, 0.60f } },
        };

        struct Point { public V2 At, Dir; }

        /// <summary>
        /// Кладёт дорогу между from и to с юга на север. chunk отдаёт кусок, в который ложится камень, или null, если камень не отсюда.
        /// Ряды считаются от начала дороги, поэтому кусками она ложится так же, как вся сразу.
        /// </summary>
        public static IEnumerator<float> Lay(Map map, Func<V2, MeshKit> chunk, float from, float to)
        {
            if (lined != map) { road = Line(map); lined = map; }
            List<Point> line = road;
            int busy = 0;
            var last = new Queue<Vector3>();
            float next = 0;
            int row = 0;
            for (int i = 0; i < line.Count; i++)
            {
                if (i * Grain < next) continue;
                V2 mid = line[i].At, dir = line[i].Dir, side = new V2(dir.y, -dir.x);
                int land = Map.ZoneOf(mid);
                Way way = ways[land];
                next = i * Grain + way.Step;
                row++;
                if (land == 2) continue; // через перевал ведёт санный путь: Sledway
                if (mid.y < from - 3 || mid.y > to + 3) continue;
                if (++busy % 2 == 0) yield return 0;
                float whole = Whole(map, mid, i * Grain);
                if (whole <= 0) continue;
                float heading = Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg;
                for (int k = 0; k < way.Across.Length; k++)
                {
                    int seed = row * 31 + k * 7;
                    float r = MeshKit.Hash(seed), q = MeshKit.Hash(seed + 3), rim = Mathf.Abs(way.Across[k]) > 0.8f ? 0.62f : 1;
                    if (MeshKit.Hash(seed + 5) > whole * rim) continue;
                    V2 at = mid + side * (way.Across[k] + (row % 2 == 0 ? way.Shift : 0) - way.Shift * 0.5f + (r - 0.5f) * way.Jitter * 2) + dir * ((q - 0.5f) * way.Jitter * 2);
                    if (!Free(map, at, land)) continue;
                    // На поворотах ряды сходятся: камень, который лёг бы на соседа, пропускаем
                    bool taken = false;
                    foreach (Vector3 o in last) if ((o.x - at.x) * (o.x - at.x) + (o.y - at.y) * (o.y - at.y) < o.z * way.Size * 0.72f) { taken = true; break; }
                    if (taken) continue;
                    last.Enqueue(new Vector3(at.x, at.y, way.Size));
                    if (last.Count > 60) last.Dequeue();
                    MeshKit m = chunk(at);
                    if (m == null) continue;
                    float turn = land == 4 ? (int)(q * 5.99f) * 60 : way.Spin == 180 ? r * 360 : (r - 0.5f) * 2 * way.Spin + (q > 0.5f ? 180 : 0);
                    m.At(Gfx.W(at), Quaternion.Euler(0, heading + turn, 0), land == 4 ? 1 : land == 0 ? 0.82f + q * 0.30f : 0.92f + q * 0.14f);
                    m.Add(Models.Env("cob" + land + "_" + Sort(MeshKit.Hash(seed + 9))), 0.93f + MeshKit.Hash(seed + 11) * 0.14f, Scenery.Road(land), 0.42f); // камни ближе к цвету земли: на пёстрой мостовой терялись бойцы
                }
            }
        }

        const float Grain = 0.05f, Bend = 1.6f;
        const int Sorts = 5; // сколько разных камней у каждой мостовой

        /// <summary>Какой камень ляжет: первые, целые, чаще, последние, расколотые, реже.</summary>
        static int Sort(float r) { return Mathf.Min(Sorts - 1, (int)(Mathf.Pow(r, 1.6f) * Sorts)); }
        static Map lined;
        static List<Point> road;

        /// <summary>Середина дороги через каждые пять сантиметров. Углы тропы скруглены.</summary>
        static List<Point> Line(Map map)
        {
            var line = new List<Point>();
            left = 0;
            List<V2> path = map.Path;
            V2 from = path[0];
            for (int i = 1; i < path.Count; i++)
            {
                V2 a = path[i - 1], b = path[i];
                float len = V2.Dist(a, b), cut = i + 1 < path.Count ? Mathf.Min(Bend, len * 0.45f) : 0;
                V2 to = b - (b - a) * (cut / len);
                Walk(line, from, to);
                if (i + 1 == path.Count) break;
                V2 c = path[i + 1], after = b + (c - b) * (Mathf.Min(Bend, V2.Dist(b, c) * 0.45f) / V2.Dist(b, c)), was = to;
                for (int k = 1; k <= 12; k++)
                {
                    float t = k / 12f;
                    V2 p = to * ((1 - t) * (1 - t)) + b * (2 * t * (1 - t)) + after * (t * t);
                    Walk(line, was, p);
                    was = p;
                }
                from = after;
            }
            return line;
        }

        static float left;
        static void Walk(List<Point> line, V2 a, V2 b)
        {
            float len = V2.Dist(a, b);
            if (len < 1e-4f) return;
            V2 dir = (b - a) * (1 / len);
            float s = left;
            for (; s < len; s += Grain) line.Add(new Point { At = a + dir * s, Dir = dir });
            left = s - len;
        }

        /// <summary>Насколько цела дорога: у костров и ворот вся на месте, дальше кусками, местами её нет совсем.</summary>
        static float Whole(Map map, V2 p, float s)
        {
            float a = MeshKit.Hash(900 + (int)(s / 6)), b = MeshKit.Hash(901 + (int)(s / 6)), t = s / 6 - (int)(s / 6);
            float k = Mathf.Lerp(a, b, t * t * (3 - 2 * t)) * 1.5f - 0.15f;
            foreach (var h in map.Hearths) k = Mathf.Max(k, 1.35f - V2.Dist(h.Pos, p) * 0.09f);
            foreach (var g in map.Gates) k = Mathf.Max(k, 1.3f - V2.Dist(g.Mid, p) * 0.09f);
            return Mathf.Clamp01(k);
        }

        /// <summary>Мостовая обходит кострища, арены боссов, лаву, мосты и всё, что стоит на земле.</summary>
        static bool Free(Map map, V2 p, int land)
        {
            foreach (var h in map.Hearths) if (V2.Dist(h.Pos, p) < 1.7f) return false;
            foreach (var c in map.Courts) if (V2.Dist(c.At, p) < c.R - 0.1f) return false;
            foreach (var s in map.Spawns) if (s.Def.Rooted && V2.Dist(s.Pos, p) < s.Def.Radius + 0.4f) return false;
            foreach (var o in map.Props) if (o.Kind != PropKind.Bridge && Mathf.Abs(o.A.y - p.y) < 8 && V2.Dist(Map.Closest(o, p), p) < o.R + 0.32f) return false;
            foreach (var b in Map.Bridges) if (Mathf.Abs(p.x - b.x) < Map.BridgeHalf + 0.9f && Mathf.Abs(p.y - b.y) < 3.2f) return false;
            V2 deep;
            if (land == 4 && Map.LavaDist(p, out deep) < 0.9f) return false;
            return Map.ZoneOf(p) == land && V2.Dist(map.Altar, p) > 2.9f && V2.Dist(Map.Plaza, p) > Map.PlazaRadius + 0.4f && V2.Dist(map.Portal, p) > 9.5f && Map.Lake.Dist(p) > 0.3f && Map.Ice.Dist(p) > 0.3f;
        }
    }
}
