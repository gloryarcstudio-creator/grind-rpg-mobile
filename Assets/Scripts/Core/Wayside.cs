using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>
    /// То, что стоит у дороги: указатели, возы, колодец, вагонетки, сани, навесы торговцев, катафалк.
    /// Расставлены после всех врагов и рощиц, поэтому номера и места в сохранениях не меняются.
    /// </summary>
    public partial class Map
    {
        struct Item
        {
            public readonly string Model;
            public readonly V2 Near;
            /// <summary>Насколько предмет широк и насколько вытянут вдоль своей оси.</summary>
            public readonly float R, Half;
            /// <summary>Поворот. У вытянутых он считается от направления дороги.</summary>
            public readonly float Turn;
            public Item(string model, float x, float y, float r, float half = 0, float turn = 0) { Model = model; Near = new V2(x, y); R = r; Half = half; Turn = turn; }
        }

        static readonly Item[] Along =
        {
            // Рыжий лес
            new Item("well0", 6, -7, 0.85f, 0, 20), new Item("lamp0", 2.5f, 1.5f, 0.16f, 0, 180), new Item("signpost0", 5.5f, 5.5f, 0.16f, 0, 10), new Item("hay0", 7.5f, 7.5f, 0.85f),
            new Item("wagon0", 4, 13, 0.7f, 0.9f, 8), new Item("hay0", -6, 12.5f, 0.85f, 0, 70), new Item("signpost0", -1, 20.5f, 0.16f, 0, -15), new Item("lamp0", -3.2f, 22.5f, 0.16f),
            new Item("wagon0", 6, 23, 0.7f, 0.9f, 170),
            // Старая каменоломня
            new Item("signpost0", 3.2f, 38.6f, 0.16f, 0, 8), new Item("lamp0", -7.5f, 43.5f, 0.16f), new Item("minecart0", -2, 48.5f, 0.55f, 1.2f, 12), new Item("blocks0", -6, 47.5f, 1, 0, 30),
            new Item("crane0", 8, 51, 0.8f, 0, 35), new Item("blocks0", 3, 57, 1, 0, 200), new Item("minecart0", 11.5f, 60, 0.55f, 1.2f, -10), new Item("crane0", 5, 67.5f, 0.8f, 0, -40),
            // Снежный перевал
            new Item("lamp1", -3, 82, 0.16f), new Item("snowman0", 7.8f, 84, 0.5f, 0, 190), new Item("sledge0", 5, 91.5f, 0.55f, 0.7f, 10), new Item("cairn0", 1, 91, 0.45f), new Item("cairn0", -7.5f, 97.5f, 0.45f, 0, 90),
            new Item("sledge0", -3, 102, 0.55f, 0.7f, 175), new Item("cairn0", 4.5f, 106, 0.45f, 0, 40),
            // Знойные пески
            new Item("lamp0", 3.3f, 125, 0.16f, 0, 180), new Item("awning0", 1, 130, 1.25f, 0, 12), new Item("obelisk0", -2, 137, 0.6f, 0, 15), new Item("awning0", 9, 141.5f, 1.25f, 0, -14), new Item("obelisk0", -3, 145, 0.6f, 0, 60), new Item("obelisk0", -8, 150, 0.6f, 0, -20),
            // Огненная гора
            new Item("lamp2", 3.2f, 169.5f, 0.16f, 0, 180), new Item("anvil0", -7, 178, 0.85f, 0, 15), new Item("chains0", 1.5f, 177.5f, 0.2f, 1.3f, 90), new Item("minecart1", 5, 181.5f, 0.55f, 1.2f, 14),
            new Item("chains0", -5, 190, 0.2f, 1.3f, 90), new Item("lamp2", 1.2f, 192, 0.16f, 0, 180), new Item("minecart1", 6.5f, 199, 0.55f, 1.2f, -12),
            // Старый погост
            new Item("hearse0", 6, 219, 0.65f, 0.7f, 10), new Item("coffins0", -4, 223, 0.9f, 0, 20), new Item("coffins0", 0, 235, 0.9f, 0, -30), new Item("hearse0", -6.5f, 236, 0.65f, 0.7f, 170),
        };

        /// <summary>Половина ширины мостовой: ближе к середине дороги ничего не стоит.</summary>
        public const float Pavement = 1.25f;

        void Wayside()
        {
            var dice = new Random(20260);
            foreach (var item in Along)
            {
                Prop best = null;
                float score = 1e9f;
                var around = Neighbours(item.Near, Span(8, item));
                var living = Living(item.Near, Span(8, item) + 7);
                for (int i = 0; i < 900; i++)
                {
                    double a = dice.NextDouble() * Math.PI * 2, r = Math.Sqrt(dice.NextDouble()) * 8;
                    var p = item.Near + new V2((float)(Math.Cos(a) * r), (float)(Math.Sin(a) * r));
                    float turn = item.Turn + (item.Half > 0 ? Heading(p) : 0) + ((float)dice.NextDouble() - 0.5f) * 12;
                    double rad = turn * Math.PI / 180;
                    V2 axis = new V2((float)Math.Sin(rad), (float)Math.Cos(rad)) * item.Half;
                    var prop = new Prop { Kind = PropKind.Wayside, Model = item.Model, A = p - axis, B = p + axis, R = item.R, Turn = turn };
                    float way = Math.Min(PathDist(prop.A), Math.Min(PathDist(prop.B), PathDist(p))) - item.R - Pavement;
                    if (way < 0.15f || way > 3.4f || Strip(p) != Strip(item.Near)) continue;
                    float bad = V2.Dist(p, item.Near) + way * 0.8f;
                    if (bad > score || !Vacant(prop, around, living)) continue;
                    foreach (var o in around) if (Natural(o) && Crowded(prop, o)) bad += 0.9f;
                    if (bad > score) continue;
                    best = prop;
                    score = bad;
                }
                if (best == null) continue;
                Yield(best, false);
                Props.Add(best);
                Insert(best);
            }
        }

        /// <summary>Куда здесь идёт дорога, в градусах от севера.</summary>
        public float Heading(V2 p)
        {
            float best = 1e9f, turn = 0, reach = Reach(p);
            for (int i = 1; i < Path.Count; i++)
            {
                if (Beyond(Path[i - 1], Path[i], p, reach)) continue;
                float d = V2.Dist(OnSegment(Path[i - 1], Path[i], p), p);
                if (d >= best) continue;
                best = d;
                V2 way = Path[i] - Path[i - 1];
                turn = (float)(Math.Atan2(way.x, way.y) * 180 / Math.PI);
            }
            return turn;
        }

        /// <summary>Докуда искать соседей, если предмет ставится не дальше r от задуманного места.</summary>
        static float Span(float r, Item item) { return r + item.Half + item.R + 1.6f + 1; }

        /// <summary>Между предметом и соседом не пройти.</summary>
        static bool Crowded(Prop p, Prop o)
        {
            if (Math.Abs(o.A.y - p.A.y) > 14) return false;
            float reach = o.R + p.R + 1.6f + Math.Abs(p.B.y - p.A.y);
            if (Apart(o, p.A) > reach) return false;
            for (int k = 0; k <= 2; k++)
            {
                V2 at = p.A + (p.B - p.A) * (k * 0.5f);
                if (Close(o, at, o.R + p.R + (o.Kind == PropKind.Folk ? 1.6f : 0.95f))) return true;
            }
            return false;
        }

        /// <summary>Предмет никому не мешает: ни врагам, ни костру, ни сундуку, ни воротам.</summary>
        bool Vacant(Prop p, bool wild = false, float free = 6.8f) { return Vacant(p, Props, Spawns, wild, free); }

        /// <summary>То же, когда соседи уже отобраны.</summary>
        bool Vacant(Prop p, List<Prop> around, List<SpawnDef> living, bool wild = false, float free = 6.8f)
        {
            foreach (var o in around) if (Crowded(p, o) && !(wild ? Soft(o) : Natural(o))) return false;
            for (int k = 0; k <= 2; k++)
            {
                V2 at = p.A + (p.B - p.A) * (k * 0.5f);
                if (Math.Abs(at.x) > MaxX - 2 || at.y < MinY + 2 || at.y > MaxY - 6 || NearHearth(at, 3.9f + p.R) || OnBridge(at)) return false;
                foreach (float y in new[] { Zone2, Zone3, Zone4, Zone5, Zone6 }) if (Math.Abs(at.y - y) < (Math.Abs(at.x) < 3 ? 5 : 1.4f + p.R)) return false;
                foreach (var s in living) if (Close(s.Pos, at, (s.Def.Boss ? free : s.Def.Radius + 0.9f) + p.R)) return false;
                foreach (var z in Vips) if (z.Has(at.x, at.y, p.R + 1.5f)) return false;
                foreach (var d in Dens) if (d.Has(at) || V2.Dist(d.Gate, at) < 5.5f + p.R) return false;
                foreach (var c in Caches) if (V2.Dist(c, at) < 2.4f + p.R) return false;
                foreach (var s in Content.Shrines) if (V2.Dist(s.Front, at) < 1.9f + p.R || V2.Dist(s.At, at) < 1.6f + p.R) return false;
                foreach (var s in Sights) if (V2.Dist(s.At, at) < 1.7f * s.Scale + p.R) return false;
                V2 deep;
                if (V2.Dist(Altar, at) < 3.6f + p.R || V2.Dist(SoulTree, at) < TreeRadius + p.R || V2.Dist(Plaza, at) < PlazaRadius + 0.8f + p.R || V2.Dist(TowerDoor, at) < 2.8f + p.R || RoadDist(at) < 1.4f + p.R) return false;
                if (Lake.Dist(at) < 1 + p.R || Ice.Dist(at) < 0.8f + p.R || V2.Dist(Oasis, at) < OasisRadius + 1.5f + p.R || at.y > Zone5 && at.y < Zone6 && LavaDist(at, out deep) < 0.9f + p.R || V2.Dist(Portal, at) < 5) return false;
            }
            return true;
        }
    }
}
