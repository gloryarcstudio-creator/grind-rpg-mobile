using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Чем святыня усиливает отряд. Порядок записан в сохранениях.</summary>
    public enum Bless { Swift, Might, Guard, Bounty, Eye, Rest }

    /// <summary>Святыня: стоит в приметном месте и раз в день на время усиливает отряд.</summary>
    public class ShrineDef
    {
        public Bless Id;
        public string Icon;
        string place, name, text;
        public string Place { get { return Lang.T(place); } set { place = value; } }
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public string Text { get { return Lang.T(text); } set { text = value; } }
        public float Power;
        public int Color;
        public V2 At;
        /// <summary>Куда смотрит камень, в градусах. Перед ним надо встать.</summary>
        public float Turn;
        public V2 Front { get { double a = Turn * Math.PI / 180; return At + new V2((float)Math.Sin(a), (float)Math.Cos(a)) * 1.15f; } }
    }

    public static partial class Content
    {
        /// <summary>Сколько секунд действует святыня и как близко к ней надо подойти.</summary>
        public const float BlessTime = 240, ShrineReach = 1.35f;

        public static readonly ShrineDef[] Shrines =
        {
            new ShrineDef { Id = Bless.Swift, Place = "Тихое озеро", Name = "Лёгкий шаг", Text = "Отряд бегает на 25% быстрее", Icon = "speed", Power = 0.25f, Color = 0x5CE0FF, At = new V2(17.2f, 30.2f), Turn = 180 },
            new ShrineDef { Id = Bless.Might, Place = "Сад статуй", Name = "Твёрдая рука", Text = "Урон героев выше на 30%", Icon = "melee", Power = 0.3f, Color = 0xFFB43C, At = new V2(-5, 60.6f), Turn = 180 },
            new ShrineDef { Id = Bless.Guard, Place = "Ледяное зеркало", Name = "Ледяная кожа", Text = "Удары врагов слабее на 25%", Icon = "armor", Power = 0.25f, Color = 0x8FB8FF, At = new V2(-11.2f, 115.3f), Turn = 180 },
            new ShrineDef { Id = Bless.Bounty, Place = "Колючий сад", Name = "Щедрая земля", Text = "Победы дают вдвое больше силы", Icon = "up", Power = 1, Color = 0x7CF05A, At = new V2(6, 151.2f), Turn = 180 },
            new ShrineDef { Id = Bless.Eye, Place = "Кости праотца", Name = "Драконий глаз", Text = "Сильный удар чаще на 25%", Icon = "crit", Power = 0.25f, Color = 0xFF6A3C, At = new V2(-6.9f, 176.1f), Turn = 180 },
            new ShrineDef { Id = Bless.Rest, Place = "Старая часовня", Name = "Тихая молитва", Text = "Раны затягиваются вчетверо быстрее", Icon = "regen", Power = 3, Color = 0x8CFFC0, At = Map.Chapel + new V2(2.7f, 0), Turn = 270 },
        };
    }

    /// <summary>Озеро: несколько кругов, слившихся в одно пятно. По льду ходят, в воду зайти нельзя.</summary>
    public class Pond
    {
        public V2 Mid;
        public V2[] At;
        public float[] R;
        public bool Ice;

        /// <summary>До берега, внутри меньше нуля. Стыки кругов сглажены.</summary>
        public float Dist(V2 p)
        {
            const float soft = 0.9f;
            float d = V2.Dist(p, At[0]) - R[0];
            for (int i = 1; i < At.Length; i++)
            {
                float e = V2.Dist(p, At[i]) - R[i], h = Math.Max(0, Math.Min(1, 0.5f + 0.5f * (e - d) / soft));
                d = e + (d - e) * h - soft * h * (1 - h);
            }
            return d;
        }

        /// <summary>Расстояние от середины до берега в эту сторону.</summary>
        public float Rim(double angle)
        {
            var way = new V2((float)Math.Cos(angle), (float)Math.Sin(angle));
            float lo = 0, hi = 9;
            for (int i = 0; i < 14; i++) { float m = (lo + hi) / 2; if (Dist(Mid + way * m) < 0) lo = m; else hi = m; }
            return lo;
        }
    }

    /// <summary>Крупная вещь на карте: какая модель, где стоит и куда повёрнута.</summary>
    public class Sight
    {
        public string Model;
        public V2 At;
        public float Turn, Scale = 1;
    }

    public partial class Map
    {
        /// <summary>Лесное озеро с мостками.</summary>
        public static readonly Pond Lake = new Pond { Mid = new V2(17.2f, 29.6f), At = new[] { new V2(15.3f, 29.3f), new V2(18.9f, 30), new V2(17.2f, 28.8f) }, R = new[] { 3f, 3.4f, 3f } };
        /// <summary>Замёрзшее озеро перевала.</summary>
        public static readonly Pond Ice = new Pond { Ice = true, Mid = new V2(-9.8f, 114.8f), At = new[] { new V2(-11.3f, 113.7f), new V2(-8.9f, 114.9f), new V2(-10.6f, 116.3f) }, R = new[] { 2.7f, 3.2f, 2.6f } };
        public static readonly Pond[] Ponds = { Lake, Ice };
        /// <summary>Оазис тоже озеро, просто круглое.</summary>
        public static readonly Pond Spring = new Pond { Mid = Oasis, At = new[] { Oasis }, R = new[] { OasisRadius } };
        /// <summary>Мощёный круг в саду статуй.</summary>
        public static readonly V2 Plaza = new V2(-5, 58.3f);
        public const float PlazaRadius = 2.7f;

        /// <summary>Мостки: дорожка от берега и площадка посреди воды. Числа повторяют модель pier0 в масштабе PierScale.</summary>
        public const float PierScale = 0.9f, PierHalf = 1.15f * PierScale, DeckHalf = 1.75f * PierScale;
        public static readonly V2 Pier = new V2(17.2f, 25);
        const float DeckFrom = 3.45f * PierScale, DeckTo = 6.15f * PierScale;

        public static bool OnPier(V2 p)
        {
            float x = Math.Abs(p.x - Pier.x), y = p.y - Pier.y;
            return y > -0.8f && (y < DeckFrom ? x < PierHalf : y < DeckTo && x < DeckHalf);
        }

        /// <summary>Приметные вещи, которые рисует игра. Препятствия от них лежат в Props.</summary>
        public readonly List<Sight> Sights = new List<Sight>();

        /// <summary>Точка модели на карте. Модели зеркальны по x: так их сохраняет art/emdl.py.</summary>
        static V2 Local(Sight s, float x, float z)
        {
            double a = s.Turn * Math.PI / 180;
            float c = (float)Math.Cos(a), n = (float)Math.Sin(a);
            x *= -s.Scale; z *= s.Scale;
            return s.At + new V2(x * c + z * n, z * c - x * n);
        }

        Sight See(string model, float x, float y, float turn, float scale = 1)
        {
            var s = new Sight { Model = model, At = new V2(x, y), Turn = turn, Scale = scale };
            Sights.Add(s);
            return s;
        }

        void Hard(Sight s, float r, float x, float z, float x2 = 0, float z2 = 0, bool line = false)
        {
            Props.Add(new Prop { Kind = PropKind.Relic, A = Local(s, x, z), B = line ? Local(s, x2, z2) : Local(s, x, z), R = r * s.Scale });
        }

        void Statue(int kind, float x, float y, float turn)
        {
            var s = See("statue" + kind, x, y, turn);
            Hard(s, 0.74f, 0, 0);
            if (kind == 3) Hard(s, 0.3f, 0.75f, 0.7f, 1.35f, 0.5f, true);
        }

        void Root(int kind, float x, float y, float turn, float scale = 1)
        {
            var s = See("root" + kind, x, y, turn, scale);
            if (kind == 0) { Hard(s, 0.42f, -2.9f, 0.15f); Hard(s, 0.42f, 2.95f, -0.15f); }
            else if (kind == 1 || kind == 3) Hard(s, 1.25f, 0, 0);
            else Hard(s, 0.42f, 0.05f, 0.1f);
        }

        /// <summary>
        /// Приметные места, по одному в каждой локации. Живность вокруг не меняется, поэтому номера врагов в сохранениях прежние:
        /// деревья уступают место, а кто оказался внутри, того вытолкнет Resolve.
        /// </summary>
        void Landmarks()
        {
            int from = Props.Count;
            // Рыжий лес: озеро с мостками, ивы по берегам
            for (int i = 0; i < Lake.At.Length; i++) Props.Add(new Prop { Kind = PropKind.Pond, A = Lake.At[i], B = Lake.At[i], R = Lake.R[i] });
            float side = PierHalf + 0.12f, deck = DeckHalf + 0.12f;
            for (int k = -1; k <= 1; k += 2)
            {
                Rail(k * side, 0.6f, k * side, DeckFrom); Rail(k * side, DeckFrom, k * deck, DeckFrom); Rail(k * deck, DeckFrom, k * deck, DeckTo);
            }
            Rail(-deck, DeckTo, deck, DeckTo);
            See("pier0", Pier.x, Pier.y, 0, PierScale);
            See("boat0", 14, 28.6f, -28);
            foreach (var w in new[] { new V2(12.2f, 32.6f), new V2(22.6f, 32.9f), new V2(12.6f, 25.6f), new V2(22.2f, 27) })
            {
                See("willow0", w.x, w.y, w.x * 77 + w.y * 31, 0.95f + (w.x * 7 % 1) * 0.3f);
                Props.Add(new Prop { Kind = PropKind.Relic, A = w, B = w, R = 0.45f });
            }

            // Старая каменоломня: сад статуй и двое стражей у очага
            See("plaza0", Plaza.x, Plaza.y, 0);
            Statue(0, -8.6f, 60.2f, 125); Statue(1, -1.5f, 60.3f, 235); Statue(2, -8.7f, 56.2f, 60); Statue(3, -1.4f, 56.2f, 300);
            var arch = See("arch0", -5, 54.6f, 0);
            Hard(arch, 0.42f, -1.59f, 0); Hard(arch, 0.42f, 1.59f, 0);
            Statue(1, 4, 38.6f, 215); Statue(0, -9.6f, 39.4f, 130);

            // Снежный перевал: мамонт, вмёрзший в озеро
            var beast = See("mammoth0", -8.3f, 117, 205, 0.85f);
            Hard(beast, 0.62f, 0, 0.15f); Hard(beast, 0.85f, 0, -1, 0, -3.3f, true);
            Hard(beast, 0.16f, 0.5f, 1.2f, 1.2f, 2.2f, true); Hard(beast, 0.16f, -0.5f, 1.2f, -1.2f, 2.2f, true);

            // Знойные пески: каменные арки, гриб, занесённая песком кошка и терновый сад, одна арка стоит прямо над тропой
            Root(0, 0.95f, 136.5f, 42, 1.12f);
            Root(0, 6, 153.4f, 0); Root(3, 9, 150.7f, 40); Root(4, 2.6f, 151.6f, 200); Root(4, 8.6f, 147.6f, 20, 0.85f);
            Root(1, -9.3f, 144.2f, 150, 0.9f); Root(2, -23.7f, 141.3f, 330);

            // Огненная гора: рёбра дракона, под ними можно пройти
            var bones = See("wyrm0", -11.6f, 171.6f, 80);
            for (int k = -1; k <= 1; k += 2) Hard(bones, 0.16f, k * 1.78f, -2.9f, k * 1.78f, 1.9f, true);
            Hard(bones, 0.62f, 0, 4.9f, 0, 6, true); Hard(bones, 0.25f, 0, 3.4f, 0, 4.3f, true); Hard(bones, 0.2f, 0.1f, -4.3f, 1.4f, -7.2f, true);

            foreach (var s in Content.Shrines) Props.Add(new Prop { Kind = PropKind.Relic, A = s.At, B = s.At, R = 0.6f });

            // Деревья, камни и обломки уступают место
            var hard = Props.GetRange(from, Props.Count - from);
            Props.RemoveAll(p =>
            {
                if (!Wild(p)) return false;
                foreach (var h in hard) if (Close(h, p.A, h.R + p.R + 0.95f)) return true;
                foreach (var w in Ponds) if (w.Dist(p.A) < p.R + 0.9f) return true;
                foreach (var s in Content.Shrines) if (V2.Dist(s.Front, p.A) < p.R + 1.9f) return true;
                return V2.Dist(p.A, new V2(-5, 57.8f)) < 4.6f + p.R || V2.Dist(OnSegment(Pier, Pier - new V2(0, 3), p.A), p.A) < p.R + 1.5f || V2.Dist(OnSegment(Local(bones, 0, -4), Local(bones, 0, 5), p.A), p.A) < p.R + 2.4f;
            });
        }

        static bool Wild(Prop p) { return Natural(p) || p.Kind == PropKind.Basalt || p.Kind == PropKind.LavaRock || p.Kind == PropKind.Charred || p.Kind == PropKind.Obsidian || p.Kind == PropKind.Ribs || p.Kind == PropKind.Skull || p.Kind == PropKind.Grave || p.Kind == PropKind.DeadTree || p.Kind == PropKind.Yew; }

        void Rail(float x, float y, float x2, float y2) { Props.Add(new Prop { Kind = PropKind.Bridge, A = Pier + new V2(x, y), B = Pier + new V2(x2, y2), R = 0.1f }); }
    }

    public partial class World
    {
        readonly int[] blessDay = new int[Content.Shrines.Length];
        /// <summary>Сколько секунд ещё действует каждое благословение.</summary>
        public readonly float[] Blessed = new float[Content.Shrines.Length];

        /// <summary>До святыни можно дойти: её локация открыта.</summary>
        public bool ShrineOpen(int i) { return Map.ZoneOf(Content.Shrines[i].At) <= OpenGates; }
        /// <summary>Сегодня святыня ещё не отдала силу.</summary>
        public bool ShrineReady(int i) { return Day > blessDay[i]; }
        public float BlessPower(Bless b) { return Blessed[(int)b] > 0 ? Content.Shrines[(int)b].Power : 0; }

        void TickShrines(float dt)
        {
            for (int i = 0; i < Blessed.Length; i++)
            {
                if (Blessed[i] > 0)
                {
                    Blessed[i] = Math.Max(0, Blessed[i] - dt);
                    if (Blessed[i] == 0) Emit(new GameEvent { Type = Ev.BlessFaded, Unit = i, From = Pos });
                }
                if (Dead || !ShrineReady(i) || V2.Dist(Pos, Content.Shrines[i].Front) > Content.ShrineReach) continue;
                blessDay[i] = Day;
                Blessed[i] = Content.BlessTime;
                Emit(new GameEvent { Type = Ev.Blessed, Unit = i, From = Content.Shrines[i].At });
            }
        }

        void SaveShrines(System.Text.StringBuilder sb)
        {
            sb.Append(";bless=");
            for (int i = 0; i < Blessed.Length; i++) sb.Append(i > 0 ? "," : "").Append(blessDay[i]).Append(':').Append((int)Math.Ceiling(Blessed[i]));
        }

        void LoadShrines(Dictionary<string, string> map)
        {
            Array.Clear(blessDay, 0, blessDay.Length);
            Array.Clear(Blessed, 0, Blessed.Length);
            string s;
            if (!map.TryGetValue("bless", out s) || s == "") return;
            string[] all = s.Split(',');
            for (int i = 0; i < all.Length && i < Blessed.Length; i++)
            {
                string[] two = all[i].Split(':');
                blessDay[i] = int.Parse(two[0]);
                Blessed[i] = Math.Min(Content.BlessTime, int.Parse(two[1]));
            }
        }
    }
}
