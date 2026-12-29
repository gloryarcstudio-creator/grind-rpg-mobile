using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Лагерь лихих людей вокруг клетки с пленником: имя, место, размер, кто в нём живёт и сколько кристаллов за разгром.</summary>
    public class DenDef
    {
        /// <summary>Имя, как оно записано в коде: его берут, когда из одного описания делают другое.</summary>
        internal string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public V2 At;
        public float R;
        public int Crystals;
        /// <summary>Чем живёт лагерь: палатка, юрта северян, шатёр песков, плавильня горы или склеп погоста.</summary>
        public PropKind Home;
        /// <summary>Первые двое стоят у ворот, остальные у костра.</summary>
        public string[] Men;
    }

    /// <summary>Лагерь на карте: куда смотрят ворота и под какими номерами его люди записаны в списке врагов.</summary>
    public class Den
    {
        public DenDef Def;
        /// <summary>Направление от клетки к воротам.</summary>
        public V2 Out;
        public V2 Gate, Fire, Banner;
        public readonly List<int> Men = new List<int>();
        public bool Has(V2 p, float pad = 0) { return V2.Dist(p, Def.At) < Def.R + pad; }
        /// <summary>В чьей земле лагерь: от этого зависят ограда, огонь и знамя.</summary>
        public int Land { get { return Map.ZoneOf(Def.At); } }
        /// <summary>Лагерь горы: ограда из чёрного железа, чаша с углями и чёрное знамя с пламенем.</summary>
        public bool Fiery { get { return Land == 4; } }
        /// <summary>Двор нежити: кованая решётка, зелёный огонь и знамя с черепом.</summary>
        public bool Undead { get { return Land == 5; } }
    }

    public partial class Map
    {
        public readonly List<Den> Dens = new List<Den>();
        /// <summary>Половина ширины ворот лагеря.</summary>
        const float DenGate = 2.1f;

        /// <summary>
        /// Ставит лагеря разбойников. Они добавлены в самый конец: номера остальных врагов в сохранениях не сдвигаются.
        /// Звери, которые жили на этом месте, отходят за частокол, деревья и камни уступают место.
        /// </summary>
        void Lairs()
        {
            var dice = new Random(20268);
            foreach (var def in Content.Dens) if (Strip(def.At) < 4) Lair(def, dice);
        }

        /// <summary>Лагеря Огненной горы. Они появились позже меченых зверей, поэтому записаны после них.</summary>
        void HotLairs()
        {
            var dice = new Random(20270);
            foreach (var def in Content.Dens) if (Strip(def.At) == 4) Lair(def, dice);
        }

        void Lair(DenDef def, Random dice)
        {
            var den = new Den { Def = def };
            den.Out = (NearPath(def.At) - def.At).Norm;
            V2 side = new V2(den.Out.y, -den.Out.x);
            Dens.Add(den);

            Props.RemoveAll(p => (den.Land > 3 ? Wild(p) : Natural(p)) && (den.Has(p.A, p.R + 1.1f) || V2.Dist(p.A, def.At + den.Out * (def.R + 1.5f)) < p.R + 2.4f));
            Props.RemoveAll(p => (p.Kind == PropKind.Tent || p.Kind == PropKind.Nomad || p.Kind == PropKind.Cart) && den.Has(p.A));
            Palisade(den);

            // Клетка стоит в глубине, вокруг неё пожитки, у ворот вышка и знамя. Между вещами всегда можно пройти
            den.Fire = Room(def.At + den.Out * (def.R * 0.46f), 0.6f, Pass, den, dice);
            Props.Add(new Prop { Kind = PropKind.Brazier, A = den.Fire, B = den.Fire, R = 0.6f });
            den.Banner = Room(def.At + den.Out * (def.R - 1.3f) + side * (DenGate + 0.6f), 0.28f, Pass, den, dice);
            Props.Add(new Prop { Kind = PropKind.Standard, A = den.Banner, B = den.Banner, R = 0.28f });
            Stand(PropKind.Tower, def.At + den.Out * (def.R - 2.4f) - side * (DenGate + 1.5f), 1.05f, den, dice);
            Stand(def.Home, def.At - den.Out * 1.4f + side * (def.R * 0.62f), 1.3f, den, dice);
            Stand(PropKind.Booty, def.At - den.Out * 1.2f - side * (def.R * 0.58f), 0.95f, den, dice);
            den.Gate = def.At + den.Out * def.R;

            var beasts = new List<SpawnDef>();
            foreach (var s in Spawns) if (!s.Def.Boss && (s.Def.Hero == null || s.Def.Kin != null) && s.Def.Den == 0) beasts.Add(s);
            for (int i = 0; i < def.Men.Length; i++)
            {
                var man = Content.Enemy(def.Men[i]);
                float turn = (i - 2) * 2.1f + 0.6f;
                V2 want = i < 2 ? def.At + den.Out * (def.R - 2.2f) + side * (i == 0 ? 1.5f : -1.5f) : den.Fire + new V2((float)Math.Cos(turn), (float)Math.Sin(turn)) * 1.9f;
                den.Men.Add(Spawns.Count);
                Spawns.Add(new SpawnDef { Def = man, Pos = Room(want, man.Radius, 0.3f, den, dice) });
            }
            // Звери живут поодаль: охотник не поднимет лагерь случайно
            foreach (var s in beasts) if (den.Has(s.Pos, 1.4f) || Heard(s, den, 0.5f)) s.Pos = Outside(s, den, dice);
        }

        /// <summary>Между вещами лагеря остаётся проход такой ширины.</summary>
        const float Pass = 1.15f;

        /// <summary>Бой с этим зверем заметят из лагеря.</summary>
        bool Heard(SpawnDef s, Den den, float extra)
        {
            foreach (int i in den.Men) if (V2.Dist(Spawns[i].Pos, s.Pos) < Spawns[i].Def.Aggro + extra) return true;
            return false;
        }

        /// <summary>Частокол кольцом с воротами. Где мешают стены, вода, очаг или тропа, звено пропускается.</summary>
        void Palisade(Den den)
        {
            float r = den.Def.R, open = (float)Math.Asin(DenGate / r), front = (float)Math.Atan2(den.Out.y, den.Out.x);
            int n = Math.Max(6, (int)Math.Round((Math.PI * 2 - open * 2) * r / 1.3f));
            float step = (float)(Math.PI * 2 - open * 2) / n;
            for (int i = 0; i < n; i++)
            {
                float a = front + open + step * i, b = a + step;
                V2 from = den.Def.At + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * r, to = den.Def.At + new V2((float)Math.Cos(b), (float)Math.Sin(b)) * r, mid = (from + to) * 0.5f;
                if (Aside(from) < 0.2f || Aside(to) < 0.2f || PathDist(mid) < 2.2f || NearHearth(mid, 5.2f) || V2.Dist(mid, Oasis) < OasisRadius + 1.6f) continue;
                bool blocked = ToLine(mid) < 1 || mid.y < LineY(0, mid.x) + 1;
                foreach (var z in Vips) blocked |= z.Has(mid.x, mid.y, 0.8f);
                foreach (var c in Caches) blocked |= V2.Dist(c, mid) < 1.7f;
                foreach (var v in Vents) blocked |= V2.Dist(v, mid) < 1.5f;
                foreach (var p in Props) blocked |= p.Kind != PropKind.Palisade && Close(p, mid, p.R + (p.Kind == PropKind.Lava ? 0.35f : 0.7f));
                if (!blocked) Props.Add(new Prop { Kind = PropKind.Palisade, A = from, B = to, R = 0.28f });
            }
        }

        static bool Natural(Prop p)
        {
            switch (p.Kind)
            {
                case PropKind.Tree: case PropKind.Pine: case PropKind.SnowPine: case PropKind.Bush: case PropKind.Rock: case PropKind.SnowRock: case PropKind.Stump:
                case PropKind.Palm: case PropKind.Cactus: case PropKind.Thorn: case PropKind.SandRock: case PropKind.Pillar: case PropKind.Column: return true;
                default: return false;
            }
        }

        void Stand(PropKind kind, V2 want, float r, Den den, Random dice)
        {
            V2 at = Room(want, r, Pass, den, dice);
            V2 look = den.Def.At + den.Out * 1.5f - at;
            // Палатки и вышка смотрят входом внутрь лагеря
            Props.Add(new Prop { Kind = kind, A = at, B = at, R = r, Turn = (float)(Math.Atan2(look.x, look.y) * 180 / Math.PI) + (kind == PropKind.Tent || kind == PropKind.Nomad || kind == PropKind.Yurt || kind == PropKind.Shack ? 180 : 0) });
        }

        /// <summary>Свободное место внутри лагеря, ближайшее к желаемому. Клетке остаётся проход.</summary>
        V2 Room(V2 want, float r, float pass, Den den, Random dice)
        {
            V2 best = want;
            float score = 1e9f;
            var around = Neighbours(want, den.Def.R + r + 2);
            var living = Living(want, den.Def.R + r + 3);
            for (int i = 0; i < (den.Fiery ? 4000 : 500); i++) // между лавой и скалами свободного места мало
            {
                double a = dice.NextDouble() * Math.PI * 2;
                V2 p = want + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * (i == 0 ? 0 : (float)dice.NextDouble() * den.Def.R);
                float far = V2.Dist(p, want);
                if (far >= score || !den.Has(p, -r - (pass > 1 ? 0.5f : 0.9f)) || Math.Abs(p.x) > MaxX - r - 0.9f) continue;
                bool free = true;
                foreach (var o in around) if (Close(o, p, o.R + r + (o.Kind == PropKind.Palisade ? 0.4f : pass))) { free = false; break; }
                foreach (var s in living) if (free && (s.Def.Static || s.Def.Den > 0) && Close(s.Pos, p, r + (s.Def.Static ? 1.9f : 1.0f))) free = false;
                foreach (var v in Vents) free &= V2.Dist(v, p) > r + 1.1f;
                if (!free) continue;
                best = p;
                score = far;
            }
            if (score > 1e8f && den.Fiery && pass > 0.95f) return Room(want, r, 0.95f, den, dice); // тесно: проходы уже, но отряд пройдёт
            return best;
        }

        /// <summary>Новое место зверю за частоколом, как можно ближе к прежнему.</summary>
        V2 Outside(SpawnDef s, Den den, Random dice)
        {
            V2 best = s.Pos;
            float score = 1e9f;
            var around = Neighbours(den.Def.At, den.Def.R + 1.6f + 9 + s.Def.Radius + 1);
            var living = Living(den.Def.At, den.Def.R + 1.6f + 9 + 1.7f + 1);
            for (int i = 0; i < 900; i++)
            {
                double a = dice.NextDouble() * Math.PI * 2;
                V2 p = den.Def.At + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * (den.Def.R + 1.6f + (float)dice.NextDouble() * 9);
                float far = V2.Dist(p, s.Pos);
                if (far >= score || Math.Abs(p.x) > MaxX - 2 || p.y > MaxY - 2.6f || Strip(p) != Strip(den.Def.At) || NearHearth(p, 6.5f) || PathDist(p) < (s.Def.Gem > 0 ? 4.2f : s.Def.Aggro > 0 ? 2.6f : 1.2f) ) continue;
                bool free = !Heard(new SpawnDef { Pos = p }, den, 2.5f);
                foreach (float line in new[] { Zone2, Zone3, Zone4, Zone5, Zone6 }) free &= Math.Abs(p.y - line) > 2.2f;
                foreach (var z in Vips) free &= !z.Has(p.x, p.y, 1.5f);
                foreach (var d in Dens) free &= !d.Has(p, 1.4f);
                foreach (var c in Caches) free &= V2.Dist(c, p) > 2.6f;
                foreach (var v in Vents) free &= V2.Dist(v, p) > 2.4f;
                free &= !OnBridge(p);
                foreach (var o in around) if (Close(o, p, o.R + s.Def.Radius + 0.45f)) { free = false; break; }
                foreach (var o in living) if (o != s && Close(o.Pos, p, 1.7f)) { free = false; break; }
                if (!free) continue;
                best = p;
                score = far;
            }
            return best;
        }

        V2 NearPath(V2 p)
        {
            V2 best = Path[0];
            float far = V2.Dist(best, p), reach = Reach(p);
            for (int i = 1; i < Path.Count; i++)
            {
                if (Beyond(Path[i - 1], Path[i], p, reach)) continue;
                V2 q = OnSegment(Path[i - 1], Path[i], p);
                float d = V2.Dist(q, p);
                if (d < far) { far = d; best = q; }
            }
            return best;
        }
    }

    /// <summary>Лагеря: тревога поднимает всех сразу, за полный разгром раз в день дают кристаллы.</summary>
    public partial class World
    {
        /// <summary>Через сколько секунд после крика часового подхватываются остальные.</summary>
        public const float AlarmDelay = 0.7f;
        /// <summary>День, в который лагерь разгромлен последний раз.</summary>
        public readonly int[] DenDay = new int[Content.Dens.Length];
        readonly float[] alarm = new float[Content.Dens.Length]; // 0 — тихо, больше нуля — секунд до общей драки, меньше — уже дерутся

        /// <summary>Сколько людей было в лагере только что. Награда даётся за последнего павшего, а не за пустой лагерь на следующий день.</summary>
        readonly int[] denWas = new int[Content.Dens.Length];

        public int DenLeft(int den) { int n = 0; foreach (int i in Map.Dens[den].Men) if (Enemies[i].Alive) n++; return n; }

        /// <summary>Награда за сегодня уже взята.</summary>
        public bool DenBroken(int den) { return DenDay[den] != 0 && DenDay[den] == Today; }

        /// <summary>Лагерь поднят по тревоге.</summary>
        public bool DenRoused(int den) { return alarm[den] != 0; }

        int Today { get { return Math.Max(1, Day); } }

        void TickDens(float dt)
        {
            for (int d = 0; d < Map.Dens.Count; d++)
            {
                var den = Map.Dens[d];
                if (V2.Dist(den.Def.At, Pos) > 30) { alarm[d] = 0; continue; }
                Enemy first = null;
                int left = 0;
                foreach (int i in den.Men)
                {
                    var e = Enemies[i];
                    if (!e.Alive) continue;
                    left++;
                    if (e.Angry && first == null) first = e;
                }
                if (left == 0)
                {
                    alarm[d] = 0;
                    if (denWas[d] > 0 && !DenBroken(d)) Rout(d, den);
                    denWas[d] = 0;
                    continue;
                }
                denWas[d] = left;
                if (first == null) { alarm[d] = 0; continue; }
                if (alarm[d] == 0)
                {
                    alarm[d] = AlarmDelay;
                    if (left > 1) Emit(new GameEvent { Type = Ev.DenRoused, Unit = d, Enemy = first, From = first.Pos, Value = left });
                }
                else if (alarm[d] > 0 && (alarm[d] -= dt) <= 0)
                {
                    alarm[d] = -1;
                    foreach (int i in den.Men) if (Enemies[i].Alive && V2.Dist(Enemies[i].Pos, Pos) < 12) Enemies[i].Angry = true;
                }
            }
        }

        /// <summary>Людям лагеря частокол не даёт бежать напрямик: наружу и домой они ходят через ворота, а снаружи обегают стену.</summary>
        V2 ThroughGate(Enemy e, V2 to)
        {
            if (e.Den < 0) return to;
            var den = Map.Dens[e.Den];
            bool inside = den.Has(e.Pos, 0.2f), target = den.Has(to, 0.2f);
            if (inside && target || V2.Dist(e.Pos, den.Gate) < 1.4f) return to;
            if (inside) return den.Gate + den.Out * 0.7f;
            V2 goal = target ? den.Gate + den.Out * 0.3f : to, far = Map.OnSegment(e.Pos, goal, den.Def.At);
            if (!den.Has(far, -0.3f)) return goal;
            // Прямая дорога упирается в частокол: шаг вбок по кругу, в ту сторону, где ближе и нет края карты
            V2 from = (e.Pos - den.Def.At).Norm, aim = goal - den.Def.At;
            float turn = from.x * aim.y - from.y * aim.x >= 0 ? 0.55f : -0.55f, wide = den.Def.R + 1f;
            V2 step = den.Def.At + Turn(from, turn) * wide, edge = den.Def.At + Turn(from, turn * 2.4f) * wide;
            return Map.Aside(edge) < 0.8f ? den.Def.At + Turn(from, -turn) * wide : step;
        }

        void Rout(int index, Den den)
        {
            DenDay[index] = Today;
            int loot = Loot(den.Def.Crystals);
            Crystals += loot;
            Emit(new GameEvent { Type = Ev.DenFell, Unit = index, From = den.Banner, Value = loot });
            GainSouls(Content.DenSouls, den.Banner);
        }

        void SaveDens(System.Text.StringBuilder sb) { sb.Append(";den=").Append(string.Join(",", DenDay)); }

        void LoadDens(Dictionary<string, string> map)
        {
            string s;
            string[] days = map.TryGetValue("den", out s) ? s.Split(',') : new string[0];
            for (int i = 0; i < DenDay.Length; i++) { DenDay[i] = i < days.Length ? int.Parse(days[i], System.Globalization.CultureInfo.InvariantCulture) : 0; alarm[i] = 0; denWas[i] = 0; }
        }
    }
}
