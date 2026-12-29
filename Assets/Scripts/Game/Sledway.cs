using System;
using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Санный путь через перевал: утоптанный снег с двумя колеями между валами, которые наметает по краям, настилы через замёрзший ручей
    /// и вешки с лентами, чтобы не сбиться в метель. Снег рисует шейдер земли, поэтому он сливается с сугробами вокруг.
    /// Колея и дно пути не выше 3,5 см: круги ударов лежат над ними.
    /// </summary>
    public static class Sledway
    {
        const float Bend = 3.7f, Grain = 0.25f, Piece = 12;

        /// <summary>Поперечник от края к середине: отступ, высота, оттенок утоптанного снега и доля свежего. Вал в середине списка, колея ближе к концу.</summary>
        static readonly float[] away = { 2.30f, 1.98f, 1.68f, 1.42f, 1.20f, 0.84f, 0.60f, 0.51f, 0.38f, 0.29f, 0 };
        static readonly float[] high = { -0.015f, 0.050f, 0.095f, 0.055f, 0.013f, 0.029f, 0.030f, 0.007f, 0.007f, 0.030f, 0.035f };
        static readonly float[] shade = { 1, 1, 1, 1, 0.74f, 0.96f, 0.98f, 0.60f, 0.60f, 0.98f, 1 };
        static readonly float[] fresh = { 0, 0.55f, 1, 0.75f, 0.05f, 0, 0.12f, 0, 0, 0.10f, 0.30f };
        const int Crest = 4, Rut = 5;

        /// <summary>Настилы там, где путь пересекает ручей: место и половина длины.</summary>
        static readonly Vector3[] decks = { new Vector3(-0.5f, 93.62f, 1.9f), new Vector3(-0.5f, 102.75f, 1.9f) };
        /// <summary>Замёрзший ручей: рукав с юга и русло от озера.</summary>
        static readonly V2[][] brooks =
        {
            new[] { new V2(-8.6f, 86.2f), new V2(-6.4f, 88.6f), new V2(-3.2f, 90.6f), new V2(-0.5f, 93.6f), new V2(2.4f, 96.8f), new V2(3.6f, 100.2f) },
            new[] { new V2(-8f, 112.6f), new V2(-5.6f, 107.8f), new V2(-3f, 104.6f), new V2(-0.5f, 102.75f), new V2(3.6f, 100.2f), new V2(8f, 99.4f), new V2(12.4f, 97f) },
        };

        class Step { public V2 At, Dir; public float S, Tight, Open, Deck, Left, Right; }
        static List<Step> way;
        static Map laid;

        /// <summary>Середина пути каждые четверть метра. Повороты шире, чем у тропы на карте: сани круто не свернут.</summary>
        static List<Step> Way(Map map)
        {
            if (laid == map) return way;
            var line = new List<Step>();
            float left = 0, gone = 0;
            Action<V2, V2> walk = (a, b) =>
            {
                float len = V2.Dist(a, b);
                if (len < 1e-4f) return;
                V2 d = (b - a) * (1 / len);
                float s = left;
                for (; s < len; s += Grain) { line.Add(new Step { At = a + d * s, Dir = d, S = gone }); gone += Grain; }
                left = s - len;
            };
            List<V2> path = map.Path;
            int first = 1;
            while (path[first].y <= Map.Zone3) first++;
            V2 from = path[first - 1];
            for (int i = first; i < path.Count && path[i - 1].y < Map.Zone4; i++)
            {
                V2 a = path[i - 1], b = path[i];
                bool last = b.y >= Map.Zone4;
                V2 c = last ? b : path[i + 1];
                float cut = last ? 0 : Mathf.Min(Bend, Mathf.Min(V2.Dist(a, b), V2.Dist(b, c)) * 0.46f);
                V2 to = b + (a - b).Norm * cut, after = last ? b : b + (c - b).Norm * cut, was = to;
                walk(from, to);
                for (int k = 1; k <= 24 && !last; k++)
                {
                    float t = k / 24f;
                    V2 p = to * ((1 - t) * (1 - t)) + b * (2 * t * (1 - t)) + after * (t * t);
                    walk(was, p);
                    was = p;
                }
                from = after;
            }
            // Направление сглажено, иначе на изломах поперечники расходились бы веером
            var dirs = new V2[line.Count];
            for (int i = 0; i < line.Count; i++) dirs[i] = (line[Mathf.Min(line.Count - 1, i + 2)].At - line[Mathf.Max(0, i - 2)].At).Norm;
            for (int i = 0; i < line.Count; i++)
            {
                Step o = line[i];
                o.Dir = dirs[i];
                V2 n = dirs[Mathf.Min(line.Count - 1, i + 1)], m = dirs[Mathf.Max(0, i - 1)];
                o.Tight = (n.x * m.y - n.y * m.x) / (2 * Grain); // кривизна: вправо плюс, влево минус
                foreach (Vector3 d in decks) o.Deck = Mathf.Max(o.Deck, Mathf.Clamp01((d.z + 0.5f - V2.Dist(new V2(d.x, d.y), o.At)) * 2));
                o.Open = Open(map, o.At);
                o.Left = o.Right = 1;
            }
            // У саней, камней и ёлок свои намёты, рядом с ними вал сходит на нет
            foreach (var p in map.Props)
            {
                if (p.B.y < Map.Zone3 && p.A.y < Map.Zone3 || p.A.y > Map.Zone4) continue;
                foreach (Step o in line)
                {
                    if (Mathf.Abs(o.At.y - (p.A.y + p.B.y) * 0.5f) > 5) continue;
                    V2 brim = new V2(o.Dir.y, -o.Dir.x) * 1.8f, l = o.At - brim, r = o.At + brim;
                    o.Left = Mathf.Min(o.Left, Mathf.InverseLerp(p.R + 0.75f, p.R + 1.7f, V2.Dist(Map.Closest(p, l), l)));
                    o.Right = Mathf.Min(o.Right, Mathf.InverseLerp(p.R + 0.75f, p.R + 1.7f, V2.Dist(Map.Closest(p, r), r)));
                }
            }
            way = line;
            laid = map;
            return way;
        }

        /// <summary>Где путь есть: у костра, в воротах и в логове Хозяина Стужи он сходит на нет.</summary>
        static float Open(Map map, V2 p)
        {
            float k = Mathf.Min(Mathf.InverseLerp(Map.Zone3 + 0.7f, Map.Zone3 + 2.4f, p.y), Mathf.InverseLerp(Map.Zone4 - 0.7f, Map.Zone4 - 2.4f, p.y));
            foreach (var h in map.Hearths) k = Mathf.Min(k, Mathf.InverseLerp(2.7f, 4.4f, V2.Dist(h.Pos, p)));
            foreach (var c in map.Courts) k = Mathf.Min(k, Mathf.InverseLerp(c.R, c.R + 1.8f, V2.Dist(c.At, p)));
            return k;
        }

        /// <summary>Сколько от точки до середины пути. Вне перевала — до тропы на карте, у ворот одно плавно сменяет другое.</summary>
        public static float Dist(Map map, V2 p)
        {
            float trail = map.PathDist(p), k = Mathf.Min(Mathf.InverseLerp(Map.Zone3, Map.Zone3 + 3, p.y), Mathf.InverseLerp(Map.Zone4 + 1, Map.Zone4 - 2, p.y));
            if (k <= 0) return trail;
            float best = 99 * 99;
            foreach (Step o in Way(map)) if (Mathf.Abs(o.At.y - p.y) < 4) best = Mathf.Min(best, (o.At - p).SqrLen);
            return Mathf.Lerp(trail, Mathf.Min(trail + 3, Mathf.Sqrt(best)), k);
        }

        /// <summary>Лёд ручья: ноль на снегу, единица посередине русла.</summary>
        public static float Brook(float x, float y, float edge = 0)
        {
            if (y < 85 || y > 114 || x < -11 || x > 14) return 0;
            var p = new V2(x, y);
            float k = 0;
            for (int n = 0; n < brooks.Length; n++)
            {
                V2[] b = brooks[n];
                for (int i = 1; i < b.Length; i++)
                {
                    V2 d = b[i] - b[i - 1], at = p - b[i - 1];
                    float t = Mathf.Clamp01((at.x * d.x + at.y * d.y) / d.SqrLen), end = Mathf.Min(1, n == 0 && i == 1 ? t * 1.6f : i == b.Length - 1 && n == 1 ? (1 - t) * 1.6f : 1);
                    float wide = (0.72f + 0.2f * Mathf.Sin(x * 1.3f + y * 0.9f) + 0.12f * Mathf.Sin(y * 2.3f - x * 1.7f)) * end + edge;
                    k = Mathf.Max(k, Mathf.InverseLerp(wide + 0.3f, wide - 0.25f, V2.Dist(b[i - 1] + d * t, p)));
                }
            }
            return k;
        }

        static float Gust(float s, int side) { return Mathf.Sin(s * 0.61f + side * 2.1f) * 0.5f + Mathf.Sin(s * 1.37f - side * 1.3f + 0.7f) * 0.32f + Mathf.Sin(s * 2.9f + side) * 0.18f; }

        /// <summary>Кладёт путь в сетку земли: куски по три метра, у соседних общие края и одинаковый свет на стыке.</summary>
        public static void Lay(Map map, V2 from, V2 to, MeshKit m)
        {
            if (to.y < Map.Zone3 || from.y > Map.Zone4) return;
            List<Step> line = Way(map);
            int side = away.Length, rows = side * 2 - 1;
            for (int first = 0; first + 1 < line.Count; first += (int)Piece)
            {
                Step mid = line[Mathf.Min(line.Count - 1, first + (int)Piece / 2)];
                if (mid.At.x < from.x || mid.At.x >= to.x || mid.At.y < from.y || mid.At.y >= to.y) continue;
                int cols = Mathf.Min((int)Piece, line.Count - 1 - first) + 3; // по одному поперечнику за каждым краем: по ним считается свет
                var p = new Vector3[rows * cols];
                var c = new Color[p.Length];
                for (int i = 0; i < cols; i++)
                {
                    Step o = line[Mathf.Clamp(first + i - 1, 0, line.Count - 1)];
                    var across = new V2(o.Dir.y, -o.Dir.x);
                    float blown = Mathf.Clamp01(Gust(o.S * 0.8f, 9) * 1.2f); // местами колею присыпало
                    float weave = (Mathf.Sin(o.S * 0.52f) * 0.6f + Mathf.Sin(o.S * 1.21f + 1) * 0.4f) * 0.09f;
                    for (int j = 0; j < rows; j++)
                    {
                        int k = j < side ? j : rows - 1 - j, hand = j < side ? -1 : 1;
                        float drift = Mathf.Clamp01(0.62f + 0.75f * Gust(o.S, hand)) * (1 - 0.85f * o.Deck) * (hand < 0 ? o.Left : o.Right), off = away[k] * hand, open = o.Open;
                        if (k <= Crest) off += hand * (0.13f * Gust(o.S * 1.7f, hand + 5) - 0.05f); else if (k >= Rut) off += weave;
                        // На внутренней стороне поворота вал прижат к пути, чтобы снег не сложился складкой
                        float tight = o.Tight * hand;
                        if (tight > 0.05f) off = hand * Mathf.Min(Mathf.Abs(off), 0.82f / tight);
                        V2 at = o.At + across * off;
                        float h = k < Crest ? Mathf.Lerp(-0.015f, high[k], k == 0 ? 0 : drift) : Mathf.Lerp(high[k], 0.012f, o.Deck);
                        if (shade[k] < 0.7f) h = Mathf.Lerp(h, 0.02f, blown * 0.7f);
                        float white = Mathf.Max(fresh[k], k >= Rut ? blown * 0.45f : 0) * (k < Crest ? drift : 1 - o.Deck), dark = Mathf.Lerp(1, Mathf.Lerp(shade[k], k < Crest ? 1 : 0.56f, o.Deck), open);
                        p[j * cols + i] = Gfx.W(at, Mathf.Lerp(-0.015f, h, open));
                        c[j * cols + i] = new Color(dark, dark, dark, 1 - white * open);
                    }
                }
                m.Sheet(p, cols, c, 1);
            }
        }

        /// <summary>Настилы, столбики и вешки. put ставит модель: имя, место, поворот, размер.</summary>
        public static void Dress(Map map, Action<string, V2, float, float> put)
        {
            List<Step> line = Way(map);
            foreach (Vector3 d in decks)
            {
                int mid = 0;
                for (int i = 1; i < line.Count; i++) if (V2.Dist(line[i].At, new V2(d.x, d.y)) < V2.Dist(line[mid].At, new V2(d.x, d.y))) mid = i;
                const float step = 0.268f;
                int n = Mathf.FloorToInt(d.z / step);
                for (int i = -n; i <= n; i++)
                {
                    int seed = i * 13 + (int)(d.y * 7);
                    if (i != n && i != -n && MeshKit.Hash(seed) < 0.05f) continue; // одной-двух досок нет, под ними лёд
                    float q = MeshKit.Hash(seed + 1);
                    V2 dir, at = Along(line, mid, i * step, out dir);
                    at += new V2(dir.y, -dir.x) * ((q - 0.5f) * 0.14f);
                    put("cob2_" + (int)(MeshKit.Hash(seed + 2) * 2.99f), at, Heading(dir) + (q - 0.5f) * 3.4f + (q > 0.5f ? 180 : 0), 1);
                }
                for (int hand = -1; hand <= 1; hand += 2)
                {
                    for (int i = -1; i <= 1; i++)
                    {
                        V2 dir, at = Along(line, mid, i * 1.28f, out dir);
                        put("gatlog" + (i + 1 + (hand + 1) / 2) % 2, at + new V2(dir.y, -dir.x) * (hand * 1.03f), Heading(dir) + i * 1.5f, 1);
                    }
                    for (int end = -1; end <= 1; end += 2)
                    {
                        V2 dir, at = Along(line, mid, end * (d.z + 0.16f), out dir);
                        put("gatpost0", at + new V2(dir.y, -dir.x) * (hand * 1.2f), 8 * hand * end, 1);
                    }
                }
            }
            float gone = 3;
            int turn = 1, count = 0;
            foreach (Step o in line)
            {
                gone += Grain;
                if (gone < 4.6f || o.Open < 0.7f || o.Deck > 0) continue;
                V2 at = o.At + new V2(o.Dir.y, -o.Dir.x) * (turn * (Mathf.Abs(o.Tight) > 0.1f && o.Tight * turn > 0 ? 1.5f : 1.86f));
                bool free = Brook(at.x, at.y, 0.3f) <= 0 && V2.Dist(map.Resolve(at, 0.35f, map.Gates.Count, Content.Vips.Length), at) < 0.01f;
                foreach (Vector3 d in decks) if (V2.Dist(new V2(d.x, d.y), at) < d.z + 1.4f) free = false;
                if (!free) continue;
                gone = 0;
                turn = -turn;
                put("waypole" + (count % 4 == 2 ? 2 : count % 2), at, (MeshKit.Hash(count + 70) - 0.5f) * 36, 0.95f + MeshKit.Hash(count + 80) * 0.12f);
                count++;
            }
        }

        static float Heading(V2 dir) { return Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg; }

        /// <summary>Точка пути в стольких-то метрах от шага mid.</summary>
        static V2 Along(List<Step> line, int mid, float far, out V2 dir)
        {
            float at = Mathf.Clamp(mid + far / Grain, 0, line.Count - 1.001f);
            int i = (int)at;
            dir = line[i].Dir;
            return line[i].At + (line[i + 1].At - line[i].At) * (at - i);
        }
    }
}
