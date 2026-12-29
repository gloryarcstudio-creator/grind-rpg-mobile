using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>
    /// Логова боссов: берлога Шатуна, каменный круг Голема, ледяной трон Хозяина Стужи, засыпанный двор Царя-скорпиона,
    /// гнездо Огнекрыла и круг Морока. Предметы стоят по краю площадки, середина свободна для боя.
    /// Расставлены последними, поэтому номера и места врагов в сохранениях не меняются.
    /// </summary>
    public partial class Map
    {
        /// <summary>Площадка босса: где середина, в какой земле и какого радиуса пол.</summary>
        public class Court { public V2 At; public int Land; public float R; }
        public readonly List<Court> Courts = new List<Court>();

        /// <summary>Сколько места вокруг босса остаётся пустым: ближе этого не подступает ни один предмет.</summary>
        const float CourtFree = 5.75f;

        struct Post
        {
            public readonly int Land;
            public readonly string Model;
            /// <summary>Сторона света от босса в градусах, север ноль, по часовой стрелке, и расстояние до него.</summary>
            public readonly float Side, Far;
            /// <summary>Ширина и вытянутость. Отрицательная вытянутость: предмет лежит поперёк.</summary>
            public readonly float R, Half, Turn;
            public Post(int land, string model, float side, float far, float r, float half = 0, float turn = 0) { Land = land; Model = model; Side = side; Far = far; R = r; Half = half; Turn = turn; }
        }

        // У медведя восток держи свободным до девяти метров: отряд уходит туда от большого круга, и колода с берлогой его зажимали
        static readonly Post[] Around =
        {
            new Post(0, "den0", 90, 9f, 1.45f, 0, -14), new Post(0, "claw0", -50, 6.3f, 0.42f), new Post(0, "claw1", -122, 6.3f, 0.42f), new Post(0, "hive0", -45, 7.5f, 0.45f, 0.4f, 24),
            new Post(1, "menhir0", -48, 6.3f, 0.45f), new Post(1, "menhir1", 48, 6.3f, 0.5f), new Post(1, "dolmen0", -90, 7f, 0.85f, -0.3f), new Post(1, "menhir0", 88, 6.3f, 0.45f),
            new Post(1, "menhir1", -132, 6.4f, 0.5f), new Post(1, "menhir2", 132, 6.9f, 0.45f, 0.75f, 70),
            new Post(2, "icethrone0", 58, 7f, 0.95f, 0, -26), new Post(2, "frozen1", -52, 6.4f, 0.55f), new Post(2, "icefan0", 94, 6.6f, 0.45f, -0.7f),
            new Post(2, "icefan0", -136, 6.6f, 0.45f, -0.7f), new Post(2, "frozen0", 138, 6.5f, 0.55f),
            new Post(3, "colossus0", -52, 7.1f, 1.15f, 0, 18), new Post(3, "stela0", 50, 6.3f, 0.45f), new Post(3, "stela0", -96, 6.3f, 0.45f), new Post(3, "clutch0", 94, 6.9f, 0.9f),
            new Post(3, "stela1", -138, 6.9f, 0.4f, 0.8f, 80), new Post(3, "clutch0", 140, 6.9f, 0.9f, 0, 60),
            new Post(4, "trove0", -52, 7.3f, 1.15f, -0.4f), new Post(4, "nest0", 54, 7.2f, 1.2f), new Post(4, "pike0", -100, 6.4f, 0.5f), new Post(4, "pike0", 128, 6.4f, 0.5f), new Post(4, "pike0", 92, 6.5f, 0.5f),
            new Post(5, "bonethrone0", -50, 8.6f, 0.95f, 0, 18), new Post(5, "pyre0", 72, 8.3f, 0.5f), new Post(5, "pyre0", -104, 8.2f, 0.5f), new Post(5, "pyre0", 146, 8.3f, 0.5f), new Post(5, "pyre0", -146, 8.3f, 0.5f),
        };

        void Enclose()
        {
            foreach (var s in Spawns)
                if (s.Def.Boss && s.Def.Land == Strip(s.Pos)) Courts.Add(new Court { At = s.Pos, Land = s.Def.Land, R = s.Def.Land == 5 ? RingRadius : CourtFree });
            foreach (var item in Around)
            {
                Court court = Courts.Find(c => c.Land == item.Land);
                Prop best = null;
                float score = 1e9f;
                // Сначала задуманное место, потом всё дальше от него: мешать может ограда, сундук или чужая стая
                for (int far = 0; far <= 10; far++)
                    for (int side = -6; side <= 6; side++)
                    {
                        float bad = far * 0.3f + Math.Abs(side) * 0.45f;
                        if (bad >= score) continue;
                        double a = (item.Side + side * 4) * Math.PI / 180;
                        V2 to = new V2((float)Math.Sin(a), (float)Math.Cos(a)), p = court.At + to * (item.Far + far * 0.25f);
                        float turn = (float)(Math.Atan2(-to.x, -to.y) * 180 / Math.PI) + item.Turn;
                        double rad = (turn + (item.Half < 0 ? 90 : 0)) * Math.PI / 180;
                        V2 axis = new V2((float)Math.Sin(rad), (float)Math.Cos(rad)) * Math.Abs(item.Half);
                        var prop = new Prop { Kind = PropKind.Wayside, Model = item.Model, A = p - axis, B = p + axis, R = item.R, Turn = turn };
                        float way = Math.Min(PathDist(prop.A), Math.Min(PathDist(prop.B), PathDist(p))) - item.R - Pavement;
                        if (way < 0.15f || Strip(p) != item.Land || !Vacant(prop, true, court.R)) continue;
                        best = prop;
                        score = bad;
                    }
                if (best == null) continue;
                Yield(best);
                Props.Add(best);
                Insert(best);
            }
        }
    }
}
