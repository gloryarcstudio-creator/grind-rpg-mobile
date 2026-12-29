using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>
    /// Границы земель. Они не прямые: стена между землями изгибается, а боковые то отступают в лес, то подходят к тропе.
    /// У ворот граница всегда ровная, у лагерей боковая стена отодвинута наружу. Числа от MinX до Zone6 в Map остались
    /// серединой, от которой всё отсчитывается.
    /// </summary>
    public partial class Map
    {
        /// <summary>Насколько боковая стена может отойти наружу.</summary>
        public const float Swell = 3;

        /// <summary>Дальше этого стена между землями от своей середины не уходит.</summary>
        const float Sway = 4.2f;

        /// <summary>
        /// Изгиб каждой границы с юга на север: сдвиг слева вблизи тропы, добавка слева у края, то же справа. Плюс это на север.
        /// Правые края второй и третьей границы только на севере: там VIP-уголки.
        /// </summary>
        static readonly float[][] bends =
        {
            new[] { 0.6f, 0.9f, 0f, 5f }, new[] { -1.2f, 4.6f, 1.6f, -3f }, new[] { 2.2f, -5.2f, 1.2f, 1.8f }, new[] { -1f, -2f, 0.8f, 1.1f },
            new[] { -1.4f, 4.2f, 0.4f, -2.8f }, new[] { 1.4f, -4.2f, -1.6f, 2.4f }, new[] { 0.6f, -1.2f, 0f, -4f },
        };

        /// <summary>Боковые стены: широта и на сколько стена отошла наружу. Минус это внутрь.</summary>
        static readonly float[] west =
        {
            -20, 0.5f, -9, 0.5f, -3, -1, 4, -4.5f, 11, -5, 17, -1.2f, 22, 1, 28, 2, 34, 1.5f, 40, -3.5f, 47, -5, 52, 0, 56, 0.8f, 63, 2.2f, 70, 1, 77, -3.8f, 84, -5.5f,
            91, -4.5f, 97, -0.4f, 104, 1, 111, 2.4f, 118, 1, 124, 1.2f, 130, 2.5f, 137, 1, 143, 0, 150, -4.2f, 156, -5, 162, -0.8f, 167, 1, 174, 2.2f, 181, 0.5f, 186, 0, 194, 1.6f,
            201, 0.5f, 208, -2.6f, 213, 0.2f, 219, 2.5f, 225, 0.5f, 231, 0.6f, 243, 2.4f, 252, 1, 264, 1,
        };
        static readonly float[] east =
        {
            -20, -4, -13, -5, -7, -5.5f, -1, -4, 5, 0.2f, 10, 0.8f, 15, -2, 21, 1.4f, 28, 0.6f, 34, 0.6f, 41, 1.2f, 46, -3.5f, 51, 0.4f, 60, 2.4f, 67, 0.8f, 73, 0, 81, 0, 87, -5.2f,
            92, -2, 96, 0.4f, 104, 2.4f, 112, 0.6f, 116, 0, 124, 0.5f, 130, 2.2f, 137, 0.6f, 143, 2.4f, 150, 1, 157, 0.6f, 162, -2.6f, 168, 0.4f, 174, 2.4f, 180, 0.8f, 187, -1.4f,
            193, 0.5f, 200, 2.4f, 207, 0.6f, 215, 1.8f, 220, 0.6f, 226, 0.6f, 233, 2.4f, 240, 0.6f, 247, 1.8f, 254, -3, 260, -5, 264, -5,
        };

        const int First = -20;
        static readonly float[] left = Line(west), right = Line(east);

        /// <summary>Сдвиг стены на каждом метре широты.</summary>
        static float[] Line(float[] knots)
        {
            var all = new float[285];
            int k = 0;
            for (int i = 0; i < all.Length; i++)
            {
                float y = First + i;
                while (k + 4 < knots.Length && y > knots[k + 2]) k += 2;
                all[i] = knots[k + 1] + (knots[k + 3] - knots[k + 1]) * Smooth(knots[k], knots[k + 2], y);
            }
            return all;
        }

        static float Smooth(float from, float to, float v)
        {
            float t = (v - from) / (to - from);
            return t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
        }

        /// <summary>Где стоит боковая стена на этой широте: расстояние от середины карты. side меньше нуля это запад.</summary>
        public static float SideX(float y, float side)
        {
            float at = y - First;
            var all = side < 0 ? left : right;
            int i = (int)at;
            if (at <= 0) return MaxX + all[0];
            if (i >= all.Length - 1) return MaxX + all[all.Length - 1];
            return MaxX + all[i] + (all[i + 1] - all[i]) * (at - i);
        }

        /// <summary>Сколько места от точки до боковой стены. Меньше нуля: точка за стеной.</summary>
        public static float Aside(V2 p) { return SideX(p.y, p.x) - Math.Abs(p.x); }

        /// <summary>Насколько граница i отошла на север на этой долготе. 0 это южный край карты, 1–5 стены между землями, 6 северный край.</summary>
        public static float Bend(int i, float x)
        {
            float far = Math.Abs(x);
            if (far <= BendFrom) return 0;
            var b = bends[i];
            int k = x < 0 ? 0 : 2;
            return b[k] * Smooth(BendFrom, BendMid, far) + b[k + 1] * Smooth(BendMid, MaxX, far);
        }

        public const float BendFrom = 4, BendMid = 14;

        /// <summary>Сдвиги четырёх границ для шейдера земли. part: 0 и 1 слева вблизи и у края, 2 и 3 справа.</summary>
        public static float BendPart(int i, int part) { return bends[i][part]; }

        /// <summary>Широта границы i на этой долготе.</summary>
        public static float LineY(int i, float x) { return (i == 6 ? MaxY - 3 : Edges[i]) + Bend(i, x); }

        /// <summary>В какой земле точка.</summary>
        public static int ZoneOf(V2 p)
        {
            int zone = 0;
            for (int i = 1; i < 6; i++)
                if (p.y >= Edges[i] + Sway || p.y > Edges[i] - Sway && p.y >= LineY(i, p.x)) zone = i;
                else break;
            return zone;
        }

        /// <summary>Сколько до ближайшей стены между землями, не считая краёв карты.</summary>
        public static float ToLine(V2 p)
        {
            float best = 99;
            for (int i = 1; i < 6; i++) best = Math.Min(best, Math.Abs(p.y - LineY(i, p.x)));
            return best;
        }

        /// <summary>Точка внутри стен, а не в лесу за ними.</summary>
        public static bool Inside(V2 p) { return Aside(p) > 0 && p.y > LineY(0, p.x) && p.y < LineY(6, p.x); }

        /// <summary>Держит точку внутри стен, даже если рывок пронёс её сквозь них.</summary>
        static V2 Keep(V2 p)
        {
            float wide = SideX(p.y, p.x) - 0.9f;
            p.x = Math.Max(-wide, Math.Min(wide, p.x));
            p.y = Math.Max(LineY(0, p.x) + 1, Math.Min(LineY(6, p.x) - 1, p.y));
            return p;
        }

        /// <summary>Широта, на которой граница i подходит к боковой стене.</summary>
        static float Corner(int i, float side)
        {
            float y = LineY(i, side * MaxX);
            for (int n = 0; n < 6; n++) y = LineY(i, side * SideX(y, side));
            return y;
        }

        // ---------- Изгиб готовой карты ----------

        /// <summary>Земля при прямых границах. По ней карта расставляется, до изгиба.</summary>
        static int Strip(V2 p) { return p.y < Zone2 ? 0 : p.y < Zone3 ? 1 : p.y < Zone4 ? 2 : p.y < Zone5 ? 3 : p.y < Zone6 ? 4 : 5; }

        static readonly PropKind[] WallKinds = { PropKind.Fence, PropKind.Wall, PropKind.IceWall, PropKind.SandWall, PropKind.BasaltWall, PropKind.GraveWall };

        bool bowed;

        /// <summary>
        /// Меняет прямые стены на изогнутые, когда всё уже расставлено. Враги, лагеря и посёлки остаются на своих местах,
        /// с дороги отходят только те, кого задела новая стена: бои и номера врагов в сохранениях от этого не меняются.
        /// </summary>
        void Bow()
        {
            Props.RemoveAll(p => p.Kind == PropKind.Palisade || Array.IndexOf(WallKinds, p.Kind) >= 0);
            for (int side = -1; side <= 1; side += 2)
                for (int land = 0; land < 6; land++) SideWall(land, side);
            for (int i = 0; i <= 6; i++) CrossWall(i);
            foreach (var z in Vips)
            {
                z.Line = z.Y1 == Zone3 ? 2 : 3;
                z.X1 = MaxX + Swell;
                Wall(WallKinds[z.Line - 1], z.X0, z.Y0, z.X0, LineY(z.Line, z.X0));
                Wall(WallKinds[z.Line - 1], z.X0, z.Y0, z.Gate.A.x, z.Y0);
                Wall(WallKinds[z.Line - 1], z.Gate.B.x, z.Y0, SideX(z.Y0, 1), z.Y0);
            }
            // Дереву у новой стены или в чужой земле не место
            Props.RemoveAll(p => Wild(p) && (ZoneOf(p.A) != Strip(p.A) || Aside(p.A) < p.R + 0.65f || ToLine(p.A) < p.R + 0.65f || !Inside(p.A)));
            // Частокол доходит до новой стены
            foreach (var d in Dens) Palisade(d);
            foreach (var s in Spawns) if (!Settled(s, s.Pos)) s.Pos = Nearby(s);
            Thicken(new Random(20299));
            foreach (var z in Vips) Furnish(z);
            grid.Clear();
            foreach (var p in Props) Insert(p);
            bowed = true;
        }

        class Piece { public string Model; public float X, In, Turn, R, Half; }

        /// <summary>Обстановка VIP-зон. X — место вдоль стены, In — насколько отступить от северной стены внутрь, у хоругвей от южной, со знаком минус.</summary>
        static readonly Piece[][] rooms =
        {
            new[]
            {
                new Piece { Model = "gildtree0", X = 14.3f, In = 1.05f, Turn = 20, R = 0.35f }, new Piece { Model = "gildtree1", X = 17.4f, In = 0.85f, Turn = 140, R = 0.35f },
                new Piece { Model = "gildtree0", X = 21.7f, In = 0.85f, Turn = 250, R = 0.35f }, new Piece { Model = "gildtree1", X = 25.1f, In = 1.1f, Turn = 75, R = 0.35f },
                new Piece { Model = "giltpost0", X = 16f, In = -0.95f, Turn = 0, R = 0.4f }, new Piece { Model = "giltpost0", X = 23f, In = -0.95f, Turn = 0, R = 0.4f },
            },
            new[]
            {
                new Piece { Model = "riches0", X = 14.5f, In = 1.15f, Turn = 160, R = 0.7f, Half = 0.5f }, new Piece { Model = "riches1", X = 17.4f, In = 1f, Turn = 184, R = 0.55f, Half = 0.6f },
                new Piece { Model = "riches0", X = 21.7f, In = 1.05f, Turn = 188, R = 0.7f, Half = 0.5f }, new Piece { Model = "riches1", X = 24.9f, In = 1.15f, Turn = 205, R = 0.55f, Half = 0.6f },
                new Piece { Model = "giltpost0", X = 16f, In = -0.95f, Turn = 0, R = 0.4f }, new Piece { Model = "giltpost0", X = 23f, In = -0.95f, Turn = 0, R = 0.4f },
            },
        };

        /// <summary>Золотые берёзы рощи, сокровища вдоль дальней стены и хоругви по сторонам калитки. Стоят у стен и зверям не мешают.</summary>
        void Furnish(VipZone z)
        {
            foreach (var o in rooms[z.Line - 2])
            {
                V2 at = new V2(o.X, o.In < 0 ? z.Y0 - o.In : LineY(z.Line, o.X) - o.In), along = new V2((float)Math.Cos(o.Turn * Math.PI / 180), -(float)Math.Sin(o.Turn * Math.PI / 180)) * o.Half;
                Props.Add(new Prop { Kind = PropKind.Wayside, Model = o.Model, A = at - along, B = at + along, R = o.R, Turn = o.Turn });
            }
        }

        /// <summary>Стене зверь не мешает, и он не оказался в чужой земле.</summary>
        bool Settled(SpawnDef s, V2 p)
        {
            float r = s.Def.Radius + (s.Def.Rooted ? 1.5f : 0.8f); // вокруг добычи отряд обходит
            return Aside(p) > r && ToLine(p) > r && p.y > LineY(0, p.x) + r && p.y < LineY(6, p.x) - r && ZoneOf(p) == Strip(s.Pos);
        }

        /// <summary>Ближайшее свободное место для того, кого задела стена.</summary>
        V2 Nearby(SpawnDef s)
        {
            for (int ring = 1; ring < 40; ring++)
                for (int n = 0; n < 24; n++)
                {
                    double a = Math.PI * n / 12;
                    V2 p = s.Pos + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * (ring * 0.3f);
                    if (Settled(s, p) && Free(s, p)) return p;
                }
            return s.Pos;
        }

        bool Free(SpawnDef s, V2 p)
        {
            float r = s.Def.Radius;
            if (NearHearth(p, 5.5f) || PathDist(p) < (s.Def.Aggro > 0 ? 2.4f : 1.4f) || OnBridge(p)) return false;
            foreach (var o in Props) if (Close(o, p, o.R + r + (s.Def.Rooted ? 0.95f : 0.4f))) return false;
            foreach (var o in Spawns) if (o != s && Close(o.Pos, p, o.Def.Rooted && s.Def.Rooted ? r * 2 + 0.85f : 1.7f)) return false;
            foreach (var z in Vips) if (z.Has(p.x, p.y, 1) != z.Has(s.Pos.x, s.Pos.y, 1)) return false;
            foreach (var d in Dens) if (d.Has(p, 1.4f) != d.Has(s.Pos, 1.4f)) return false;
            foreach (var c in Caches) if (V2.Dist(c, p) < 2.4f) return false;
            foreach (var w in Ponds) if (w.Dist(p) < r + 0.9f) return false;
            V2 deep;
            return V2.Dist(Oasis, p) > OasisRadius + 1.4f && (ZoneOf(p) != 4 || LavaDist(p, out deep) > r + 0.8f);
        }

        /// <summary>Деревья и камни там, где стена отошла наружу или уступила место, иначе у неё остались бы голые полосы.</summary>
        void Thicken(Random dice)
        {
            for (int i = 0, left = 80; i < 4000 && left > 0; i++)
            {
                var p = new V2(((float)dice.NextDouble() * 2 - 1) * (MaxX + Swell - 1.2f), MinY + 1.2f + (float)dice.NextDouble() * (MaxY - MinY - 4));
                double roll = dice.NextDouble();
                float scale = 0.8f + (float)dice.NextDouble() * 0.5f, turn = (float)dice.NextDouble() * 360;
                // Старая середина земли и так засажена
                if (Math.Abs(p.x) < MaxX - 2.5f && Math.Abs(p.y - Edges[Math.Max(1, Strip(p))]) > 3 && (Strip(p) == 5 || Math.Abs(p.y - Edges[Strip(p) + 1]) > 3)) continue;
                float r;
                PropKind kind = Growing(ZoneOf(p), roll, scale, out r);
                if (Aside(p) < r + 0.8f || ToLine(p) < r + 0.8f || p.y < LineY(0, p.x) + r + 0.8f || p.y > LineY(6, p.x) - r - 0.8f || PathDist(p) < 3.6f || NearSpawn(p, r + 1.5f) || NearHearth(p, 4.6f) || OnBridge(p)) continue;
                bool free = true;
                foreach (var o in Props) if (Close(o, p, o.R + r + (Array.IndexOf(WallKinds, o.Kind) >= 0 ? 0.3f : 1.35f))) { free = false; break; }
                foreach (var z in Vips) free &= !z.Has(p.x, p.y, r + 1.2f) && V2.Dist(p, z.Gate.Mid) > r + 3.6f;
                foreach (var d in Dens) free &= !d.Has(p, r + 1.1f) && V2.Dist(d.Gate, p) > r + 3;
                foreach (var c in Caches) free &= V2.Dist(c, p) > r + 2;
                foreach (var w in Ponds) free &= w.Dist(p) > r + 0.9f;
                foreach (var s in Content.Shrines) free &= V2.Dist(s.Front, p) > r + 1.9f;
                V2 deep;
                if (!free || ZoneOf(p) == 4 && LavaDist(p, out deep) < r + 0.8f) continue;
                Props.Add(new Prop { Kind = kind, A = p, B = p, R = r, Scale = scale, Turn = turn });
                left--;
            }
        }

        /// <summary>Что растёт или лежит в этой земле.</summary>
        static PropKind Growing(int zone, double roll, float scale, out float r)
        {
            r = 0.42f;
            if (zone == 0) { if (roll < 0.55) return PropKind.Tree; if (roll < 0.75) return PropKind.Pine; if (roll < 0.9) { r = 0.45f; return PropKind.Bush; } r = 0.8f * scale; return PropKind.Rock; }
            if (zone == 1) { if (roll < 0.35) return PropKind.Pine; if (roll < 0.5) { r = 0.45f; return PropKind.Bush; } r = 0.8f * scale; return PropKind.Rock; }
            if (zone == 2) { if (roll < 0.68) return PropKind.SnowPine; r = 0.8f * scale; return PropKind.SnowRock; }
            if (zone == 3) { if (roll < 0.4) { r = 0.45f * scale; return PropKind.Cactus; } if (roll < 0.8) { r = 0.95f * scale; return PropKind.SandRock; } r = 0.35f; return PropKind.Palm; }
            if (zone == 4) { if (roll < 0.5) return PropKind.Charred; r = 0.85f * scale; return roll < 0.8 ? PropKind.Basalt : PropKind.LavaRock; }
            if (roll < 0.45) return PropKind.DeadTree;
            r = 0.5f * scale;
            return PropKind.Yew;
        }

        /// <summary>Боковая стена одной земли.</summary>
        void SideWall(int land, int side)
        {
            float from = Corner(land, side), to = Corner(land + 1, side);
            int n = (int)Math.Ceiling((to - from) / 4);
            for (int i = 0; i < n; i++)
            {
                float a = from + (to - from) * i / n, b = from + (to - from) * (i + 1) / n;
                Wall(WallKinds[land], side * SideX(a, side), a, side * SideX(b, side), b);
            }
        }

        /// <summary>Стена поперёк карты. Между землями посередине остаются ворота.</summary>
        void CrossWall(int index)
        {
            float gate = index % 6 == 0 ? 0 : 2.6f;
            for (int side = -1; side <= 1; side += 2)
            {
                float to = SideX(Corner(index, side), side);
                const int n = 6;
                for (int i = 0; i < n; i++)
                {
                    float a = side * (gate + (to - gate) * i / n), b = side * (gate + (to - gate) * (i + 1) / n);
                    Wall(WallKinds[Math.Min(5, index)], a, LineY(index, a), b, LineY(index, b));
                }
            }
        }
    }
}
