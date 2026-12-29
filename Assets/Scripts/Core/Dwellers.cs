using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Чем житель занят по жизни. От этого зависят модель, инструмент и любимые места.</summary>
    public enum Trade { Hewer, Wife, Kid }

    /// <summary>Что делают на месте: метут, колют, читают доску, греются, смотрят за хозяйством, играют.</summary>
    public enum Errand { Sweep, Chop, Read, Warm, Tend, Play }

    /// <summary>Место в посёлке, где есть чем заняться: где встать и куда смотреть.</summary>
    public class Stop
    {
        public Errand Errand;
        public V2 At, Look;
        /// <summary>Кто сейчас там стоит или туда идёт.</summary>
        public Dweller By;
    }

    public class Dweller
    {
        public Trade Trade;
        public V2 Pos, Dir = new V2(0, -1);
        /// <summary>С какой скоростью идёт, 0 — стоит.</summary>
        public float Pace;
        /// <summary>В доме: не виден. Works — дошёл и занят делом. Greets — остановился и смотрит на отряд. Flees — бежит домой.</summary>
        public bool Inside = true, Works, Greets, Flees;
        public Stop Stop;
        /// <summary>С кем остановился поболтать, null — ни с кем.</summary>
        public Dweller With { get; internal set; }
        internal readonly List<V2> Way = new List<V2>();
        internal int Step;
        internal float Left, Shy, Wait;
        /// <summary>Сколько ещё болтает, когда снова захочет поболтать, сколько стоит перед занятой дорожкой.</summary>
        internal float Chat, Social, Stall;
        internal int Tries;
        /// <summary>Кого сейчас обходит и где тот стоял, когда начал.</summary>
        internal Dweller Past;
        internal V2 PastAt;
        /// <summary>Сколько ещё секунд радуется спасению.</summary>
        public float Thanks { get; internal set; }
    }

    /// <summary>Курица у дома: бродит, клюёт, от чужих ног разбегается.</summary>
    public class Hen
    {
        public V2 Pos, Dir = new V2(0, -1);
        public float Pace;
        public bool Pecks;
        internal V2 To;
        internal float Left;
    }

    /// <summary>
    /// Жизнь посёлка: жители выходят из дома, когда зажжён очаг этой земли, ходят по делам, здороваются с отрядом
    /// и прячутся, когда рядом охотится хищник. Дети выходят гулять, только когда побеждён хозяин земли.
    /// На бой и награды не влияет и не сохраняется: каждый раз посёлок начинает день заново.
    /// </summary>
    public partial class Hamlet
    {
        /// <summary>Сторона клетки, половина посёлка в клетках и сколько места нужно человеку.</summary>
        const float Cell = 0.4f, Girth = 0.42f;
        const int Half = 23, Side = Half * 2 + 1;
        /// <summary>На каком расстоянии жители боятся хищника, замечают отряд и уступают ему дорогу.</summary>
        public const float Fear = 7.5f, Sees = 2.7f, Yields = 1.05f;
        /// <summary>Ближе Elbow жители друг к другу не подходят, с Berth начинают обходить, с Hail могут остановиться поболтать.</summary>
        const float Elbow = 0.62f, Berth = 1.35f, Hail = 1.45f;
        /// <summary>Дальше этого от порога куры не убегают.</summary>
        const float Leash = 5.5f;
        const float Walk = 1.35f, Run = 3.3f, Skip = 2.7f, Flap = 3.4f;

        public readonly int Land, Hearth;
        /// <summary>Середина посёлка, место перед дверью и сама дверь: за ней жителя не видно.</summary>
        public readonly V2 Middle, Porch, Door;
        /// <summary>Устье трубы над крышей: x, z от дома и высота. Нулевая высота — трубы нет.</summary>
        public readonly V2 Flue;
        public readonly float FlueUp;
        public readonly List<Stop> Stops = new List<Stop>();
        public readonly List<Dweller> Folk = new List<Dweller>();
        public readonly List<Hen> Hens = new List<Hen>();
        /// <summary>Хозяин этой земли.</summary>
        public readonly EnemyDef Master;
        /// <summary>Посёлок спрятался по домам.</summary>
        public bool Scared { get { return fear > 0 || Raided; } }
        /// <summary>Дом, сарай и доска: в них бьёт ватага.</summary>
        readonly List<Prop> walls = new List<Prop>();

        readonly Map map;
        readonly bool[] free = new bool[Side * Side], open = new bool[Side * Side];
        readonly int[] from = new int[Side * Side];
        readonly Queue<int> queue = new Queue<int>();
        readonly Random dice;
        float fear, look;

        /// <summary>Дверь и труба каждого дома в осях модели.</summary>
        static readonly float[] Doors = { 0.42f, 0.5f, 0.36f, 0.42f, 0.7f, 0.34f };
        static readonly float[,] Flues = { { -0.72f, 0.42f, 3.1f }, { 0.86f, 0.3f, 2.95f }, { -0.56f, 0.44f, 3.15f }, { 0, 0, 0 }, { -0.42f, 0.1f, 3.2f }, { -0.52f, 0.4f, 3.25f } };

        /// <summary>Точка в осях предмета, который стоит на карте с поворотом.</summary>
        static V2 Turned(Prop p, float x, float z)
        {
            double a = p.Turn * Math.PI / 180;
            float c = (float)Math.Cos(a), s = (float)Math.Sin(a);
            return (p.A + p.B) * 0.5f + new V2(x * c + z * s, -x * s + z * c);
        }

        public Hamlet(Map map, int land, int seed)
        {
            this.map = map;
            Land = land;
            dice = new Random(seed * 31 + land);
            foreach (var s in map.Spawns) if (s.Def.Boss && Map.ZoneOf(s.Pos) == land) Master = s.Def;
            Board board = map.Boards[land];
            Prop house = null, shed = null, block = null;
            var goods = new List<Prop>();
            foreach (var p in map.Props)
            {
                if (p.Kind != PropKind.Wayside || p.Model == null || Map.ZoneOf(p.A) != land || V2.Dist(p.A, board.At) > 12) continue;
                if (p.Model.StartsWith("house")) house = p;
                else if (p.Model.StartsWith("shed")) shed = p;
                else if (p.Model == "block0" || p.Model == "block1") block = p;
                else if (p.Model.StartsWith("barrels") || p.Model.StartsWith("jars") || p.Model.StartsWith("garden")) goods.Add(p);
            }
            V2 home = (house.A + house.B) * 0.5f;
            walls.Add(house);
            if (shed != null) walls.Add(shed);
            foreach (var p in map.Props) if (p.Kind == PropKind.Wayside && p.Model != null && p.Model.StartsWith("board") && V2.Dist((p.A + p.B) * 0.5f, board.At) < 0.1f) walls.Add(p);
            Middle = (home + board.At + (shed == null ? home : (shed.A + shed.B) * 0.5f)) * (1f / 3);
            Porch = Turned(house, Doors[land], -1.55f);
            Door = Turned(house, Doors[land], -0.8f);
            Flue = Turned(house, Flues[land, 0], Flues[land, 1]);
            FlueUp = Flues[land, 2];
            for (int i = 1; i < map.Hearths.Count; i++) if (Map.ZoneOf(map.Hearths[i].Pos) == land && (Hearth == 0 || V2.Dist(map.Hearths[i].Pos, Middle) < V2.Dist(map.Hearths[Hearth].Pos, Middle))) Hearth = i;

            Survey();
            Porch = Nearest(Porch);
            Flood(Porch, open);

            Place(Errand.Sweep, Turned(house, Doors[land] - 0.9f, -1.6f), Turned(house, Doors[land] - 0.9f, -3));
            Place(Errand.Sweep, Turned(house, Doors[land] + 0.7f, -1.9f), Turned(house, 0, -3));
            if (block != null) foreach (V2 side in Map.Beside) if (Place(Errand.Chop, block.A + side, block.A, 0.3f)) break;
            V2 way = board.Front - board.At, across = new V2(-way.y, way.x).Norm;
            Place(Errand.Read, board.At + way.Norm * 1.05f + across * 0.75f, board.At);
            Place(Errand.Read, board.At + way.Norm * 1.05f - across * 0.75f, board.At);
            foreach (var g in goods)
            {
                V2 at = (g.A + g.B) * 0.5f;
                Place(Errand.Tend, at + new V2(0, -g.R - 0.75f), at);
            }
            if (shed != null) Place(Errand.Tend, Turned(shed, 0.5f, -1.2f), Turned(shed, 0.3f, 0));
            V2 fire = map.Hearths[Hearth].Pos;
            for (int i = 0; i < 12; i++)
            {
                // К огню встают со стороны посёлка, но не вплотную к хозяину очага
                float a = (i + 1) / 2 * (i % 2 == 0 ? -0.5f : 0.5f);
                V2 d = (Middle - fire).Norm, at = fire + new V2(d.x * (float)Math.Cos(a) - d.y * (float)Math.Sin(a), d.x * (float)Math.Sin(a) + d.y * (float)Math.Cos(a)) * 2.1f;
                bool taken = false;
                for (int k = 0; k < Story.Folk.Length; k++) if (V2.Dist(map.FolkAt(k), at) < 1.5f) taken = true;
                foreach (var s in Stops) if (s.Errand == Errand.Warm && V2.Dist(s.At, at) < 1.1f) taken = true;
                if (taken || map.PathDist(at) < 0.4f) continue;
                Place(Errand.Warm, at, fire, 0.3f);
                if (Count(Errand.Warm) == 2) break;
            }

            foreach (Trade t in new[] { Trade.Wife, Trade.Hewer, Trade.Kid }) Folk.Add(new Dweller { Trade = t, Pos = Door, Left = 0.4f + Folk.Count * 1.6f });
            for (int i = 0; i < 3; i++)
            {
                V2 at = Scatter(Turned(house, -0.6f, -2.2f), 1.8f);
                Hens.Add(new Hen { Pos = at, To = at, Left = (float)dice.NextDouble() * 2, Dir = new V2((float)dice.NextDouble() - 0.5f, -0.5f).Norm });
            }
        }

        int Count(Errand e) { int n = 0; foreach (var s in Stops) if (s.Errand == e) n++; return n; }

        // ---------- Где можно ходить ----------

        /// <summary>Отмечает проходимые клетки: не в стене, не в костре и не у логова того, кто нападает первым.</summary>
        void Survey()
        {
            for (int i = 0; i < free.Length; i++)
            {
                V2 p = At(i);
                bool ok = Map.ZoneOf(p) == Land && V2.Dist(map.Resolve(p, Girth, map.Gates.Count, Content.Vips.Length), p) < 0.02f;
                foreach (var h in map.Hearths) if (V2.Dist(h.Pos, p) < 1.5f) ok = false;
                foreach (var s in map.Spawns) if (Math.Abs(s.Pos.y - p.y) < 3 && V2.Dist(s.Pos, p) < (s.Def.Static || s.Def.Rooted ? s.Def.Radius + 0.35f : s.Def.Aggro > 0 ? 2.2f : 0)) ok = false;
                free[i] = ok;
            }
        }

        V2 At(int i) { return Middle + new V2(i % Side - Half, i / Side - Half) * Cell; }

        int Of(V2 p)
        {
            int x = (int)Math.Round((p.x - Middle.x) / Cell) + Half, y = (int)Math.Round((p.y - Middle.y) / Cell) + Half;
            return x < 0 || y < 0 || x >= Side || y >= Side ? -1 : y * Side + x;
        }

        public bool Free(V2 p) { int i = Of(p); return i >= 0 && free[i]; }

        /// <summary>Сюда можно дойти от двери дома.</summary>
        public bool Open(V2 p) { int i = Of(p); return i >= 0 && open[i]; }

        V2 Nearest(V2 p, bool[] among = null, float most = 99)
        {
            among = among ?? free;
            int best = -1;
            for (int i = 0; i < among.Length; i++) if (among[i] && (best < 0 || (At(i) - p).SqrLen < (At(best) - p).SqrLen)) best = i;
            return best < 0 || V2.Dist(At(best), p) > most ? p : At(best);
        }

        static readonly int[] Dx = { 1, -1, 0, 0, 1, 1, -1, -1 }, Dy = { 0, 0, 1, -1, 1, -1, 1, -1 };

        /// <summary>Обходит всё, куда можно дойти от точки. from хранит, из какой клетки пришли.</summary>
        void Flood(V2 start, bool[] reached)
        {
            for (int i = 0; i < from.Length; i++) from[i] = -1;
            int first = Of(start);
            if (first < 0) return;
            queue.Clear();
            queue.Enqueue(first);
            from[first] = first;
            while (queue.Count > 0)
            {
                int c = queue.Dequeue(), x = c % Side, y = c / Side;
                if (reached != null) reached[c] = true;
                for (int k = 0; k < 8; k++)
                {
                    int a = x + Dx[k], b = y + Dy[k];
                    if (a < 0 || b < 0 || a >= Side || b >= Side) continue;
                    int n = b * Side + a;
                    if (!free[n] || from[n] >= 0 || k > 3 && (!free[y * Side + a] || !free[b * Side + x])) continue;
                    from[n] = c;
                    queue.Enqueue(n);
                }
            }
        }

        bool Clear(V2 a, V2 b)
        {
            int n = (int)(V2.Dist(a, b) / 0.2f) + 1;
            for (int i = 0; i <= n; i++) if (!Free(a + (b - a) * (i / (float)n))) return false;
            return true;
        }

        /// <summary>Прокладывает путь по клеткам и спрямляет его там, где видно дальше.</summary>
        bool Route(V2 a, V2 b, List<V2> way)
        {
            way.Clear();
            if (Clear(a, b)) { way.Add(b); return true; }
            Flood(Nearest(b), null); // от цели, чтобы читать путь сразу от начала
            int c = Of(Nearest(a));
            if (c < 0 || from[c] < 0) return false;
            var cells = new List<V2>();
            for (int guard = 0; guard < free.Length; guard++) { cells.Add(At(c)); if (from[c] == c) break; c = from[c]; }
            V2 now = a;
            for (int i = 0; i < cells.Count;)
            {
                int far = i;
                for (int k = cells.Count - 1; k > i; k--) if (Clear(now, cells[k])) { far = k; break; }
                now = cells[far];
                way.Add(now);
                i = far + 1;
            }
            if (Clear(now, b)) way.Add(b);
            return true;
        }

        /// <summary>Добавляет место, если до него можно дойти: ищет ближайшую подходящую клетку не дальше most.</summary>
        bool Place(Errand e, V2 at, V2 look, float most = 0.9f)
        {
            V2 p = Open(at) ? at : Nearest(at, open, most);
            if (!Open(p)) return false;
            foreach (var s in Stops) if (V2.Dist(s.At, p) < 0.7f) return false;
            Stops.Add(new Stop { Errand = e, At = p, Look = look });
            return true;
        }

        V2 Scatter(V2 near, float r)
        {
            for (int i = 0; i < 24; i++)
            {
                double a = dice.NextDouble() * Math.PI * 2;
                V2 p = near + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * (r * (float)Math.Sqrt(dice.NextDouble()));
                if (Open(p)) return p;
            }
            return Nearest(near, open);
        }

        // ---------- День посёлка ----------

        float Roll(float a, float b) { return a + (b - a) * (float)dice.NextDouble(); }

        public void Tick(float dt, World w)
        {
            bool lit = w.Lit[Hearth];
            look -= dt;
            fear -= dt;
            if (look <= 0)
            {
                look = 0.25f;
                foreach (var e in w.Enemies)
                    if (e.Alive && e.Angry && !e.Tower && (e.Def.Aggro > 0 || e.Def.Boss) && Math.Abs(e.Pos.y - Middle.y) < Fear && V2.Dist(e.Pos, Middle) < Fear) { fear = 2.5f; break; }
            }
            foreach (var d in Folk) Live(d, dt, w, lit);
            Mingle(dt, w);
            foreach (var h in Hens) Wander(h, dt, w);
        }

        void Live(Dweller d, float dt, World w, bool lit)
        {
            d.Shy -= dt;
            d.Social -= dt;
            d.Thanks -= dt;
            if (d.Inside)
            {
                d.Pace = 0;
                if (!lit || Scared || d.Trade == Trade.Kid && Master != null && w.TimesBeaten(Master.Id) == 0) return;
                d.Left -= dt;
                if (d.Left > 0) return;
                if (d.Thanks <= 0) foreach (var o in Folk) if (!o.Inside && V2.Dist(o.Pos, Porch) < Elbow) { d.Left = 0.4f; return; } // на крыльце стоят
                d.Inside = d.Flees = d.Works = d.Greets = false;
                d.Pos = Door;
                d.Way.Clear();
                d.Way.Add(Porch);
                d.Step = 0;
                Leave(d);
                // После набега первым делом выбегает во двор, поближе к спасителям
                if (d.Thanks > 0) d.Way.Add(Yard(d));
            }
            if ((Scared || !lit) && !d.Flees)
            {
                d.Flees = true;
                d.Works = d.Greets = false;
                Part(d);
                Leave(d);
                if (!Route(d.Pos, Porch, d.Way)) d.Way.Add(Porch);
                d.Way.Add(Door);
                d.Step = 0;
            }

            float far = 99;
            V2 friend = w.Pos;
            foreach (var u in w.Party) { float r = V2.Dist(u.Pos, d.Pos); if (r < far) { far = r; friend = u.Pos; } }

            // Отряд подошёл: остановиться, посмотреть, поздороваться
            bool saved = d.Thanks > 0;
            if (!d.Flees && !d.Greets && d.Shy <= 0 && far < Sees && !w.Dead && !saved && d.Step >= (d.Way.Count > 1 && d.Pos.y > Porch.y ? 1 : 0)) { d.Greets = true; d.Wait = 4.4f; Part(d); }
            if (d.Greets)
            {
                d.Wait -= dt;
                d.Pace = 0;
                d.Dir = (friend - d.Pos).Norm;
                if (d.Wait > 0 && far < (saved ? 10 : Sees + 1.2f)) return;
                d.Greets = false;
                d.Shy = Roll(9, 14);
            }

            if (d.With != null)
            {
                d.Pace = 0;
                d.Dir = (d.With.Pos - d.Pos).Norm;
                if ((d.Chat -= dt) <= 0) Part(d);
                return;
            }

            if (d.Works)
            {
                d.Pace = 0;
                V2 to = d.Stop.Look - d.Pos;
                if (to.SqrLen > 0.01f) d.Dir = to.Norm;
                d.Left -= dt;
                if (d.Left > 0 && far > 0.55f) return;
                d.Works = false;
                Leave(d);
            }

            if (d.Step < d.Way.Count)
            {
                V2 to = d.Way[d.Step] - d.Pos;
                float l = to.Len, pace = d.Flees || saved ? Run : d.Trade == Trade.Kid ? Skip : Walk;
                // Уступает дорогу, но не дольше пары секунд: отряд мог остановиться прямо на пути
                if (!d.Flees && far < Yields && V2.Dot(friend - d.Pos, to) > 0 && d.Wait < 2) { d.Wait += dt; d.Pace = 0; return; }
                if (far > Yields + 0.3f) d.Wait = 0;
                d.Pace = pace;
                V2 dir = l > 1e-3f ? to * (1 / l) : d.Dir;
                if (l > pace * dt)
                {
                    if (!Around(d, ref dir, pace * dt)) { Hold(d, dt); return; }
                    d.Stall = 0;
                    d.Dir = dir;
                    d.Pos = d.Pos + dir * (pace * dt);
                    return;
                }
                d.Dir = dir;
                d.Pos = d.Way[d.Step];
                d.Step++;
                d.Past = null;
                if (d.Step < d.Way.Count) return;
                if (saved && d.Stop == null) { d.Greets = true; d.Wait = Math.Max(4.4f, d.Thanks); d.Pace = 0; return; }
                if (d.Flees) { d.Inside = true; d.Left = Roll(0.8f, 3.5f); d.Pace = 0; return; }
                if (d.Stop != null) { d.Works = true; d.Tries = 0; d.Left = Lasts(d.Stop.Errand); d.Pace = 0; return; }
            }
            Next(d, w);
        }

        // ---------- Встречи на дорожке ----------

        /// <summary>
        /// Обходит других жителей. Заметив кого-то на своей линии, один раз добавляет в дорогу точку сбоку от него и идёт через неё:
        /// встречные берут правее каждый от себя, стоящего обходят с той стороны, где ближе. false — обойти негде, надо подождать.
        /// </summary>
        bool Around(Dweller d, ref V2 dir, float step)
        {
            if (d.Thanks > 0 || V2.Dist(d.Pos, Door) < 0.9f) return true; // к спасителям каждый бежит на своё место, а в дверях проходят по одному
            Dweller by = null;
            float near = Berth;
            foreach (var o in Folk)
            {
                if (o == d || o.Inside) continue;
                V2 to = o.Pos - d.Pos;
                float r = to.Len, ahead = V2.Dot(to, dir);
                if (r >= near || ahead < 0.2f * r || Math.Abs(to.x * dir.y - to.y * dir.x) >= Elbow || ahead > V2.Dist(d.Pos, d.Way[d.Step]) + 0.3f && d.Step < d.Way.Count - 1) continue;
                near = r;
                by = o;
            }
            if (by != null && (by != d.Past || V2.Dist(by.Pos, d.PastAt) > 0.5f))
            {
                // Пока шёл, на его месте кто-то встал: передумает
                if (d.Stop != null && !d.Flees && V2.Dist(d.Pos, d.Stop.At) < 1.6f && Taken(d, d.Stop.At)) { d.Stall = 9; return false; }
                V2 best = d.Pos;
                float most = -99;
                for (int i = 0; i < (d.Tries > 0 ? 10 : 6); i++)
                {
                    float side = i % 2 == 0 ? 1 : -1, wide = 0.78f + i / 2 * 0.16f;
                    var right = new V2(dir.y * side, -dir.x * side);
                    V2 at = by.Pace > 0 ? d.Pos + dir * 0.7f + right * (wide - 0.22f) : by.Pos + right * wide;
                    if (i > 5) at = d.Pos + right * 0.6f - dir * (i > 7 ? 0.7f : 0.2f); // тесно: отступает вбок или назад
                    if (!Clear(d.Pos, at) || Shut(d, at, 0.55f)) continue;
                    float good = -V2.Dist(d.Pos, at) - V2.Dist(at, d.Way[d.Step]) + (side > 0 ? by.Pace > 0 ? 0.6f : 0.1f : 0) - (i > 5 ? 2 : i / 2 * 0.2f) + (Clear(at, d.Way[d.Step]) ? 0 : -1);
                    if (good > most) { most = good; best = at; }
                }
                if (most > -99)
                {
                    d.Past = by;
                    d.PastAt = by.Pos;
                    if (!Clear(best, d.Way[d.Step]))
                    {
                        // За углом прежняя дорога уже не видна: проложить от новой точки
                        V2 end = d.Flees ? Porch : d.Way[d.Way.Count - 1];
                        if (!Route(best, end, d.Way)) { d.Way.Clear(); d.Way.Add(end); }
                        if (d.Flees) d.Way.Add(Door);
                        d.Step = 0;
                    }
                    d.Way.Insert(d.Step, best);
                    dir = (best - d.Pos).Norm;
                }
            }
            return !Shut(d, d.Pos + dir * step, d.Tries > 2 ? 0.3f : Elbow - 0.06f - 0.1f * d.Tries);
        }

        /// <summary>В этой точке он окажется к кому-то ближе reach и ближе, чем сейчас.</summary>
        bool Shut(Dweller d, V2 at, float reach)
        {
            foreach (var o in Folk) if (o != d && !o.Inside) { float r = V2.Dist(o.Pos, at); if (r < reach && r < V2.Dist(o.Pos, d.Pos)) return true; }
            return false;
        }

        /// <summary>Дорожка занята: ждёт, а потом передумывает и идёт в другое место.</summary>
        void Hold(Dweller d, float dt)
        {
            d.Pace = 0;
            d.Stall += dt;
            if (d.Stall < 1.1f || d.Flees || d.Thanks > 0) return;
            if (d.Stall < 9) d.Tries++; // в другой раз протиснется боком
            d.Stall = 0;
            d.Past = null;
            Leave(d);
            d.Way.Clear();
            d.Step = 0;
        }

        /// <summary>Двое встретились, никто никуда не бежит, отряда рядом нет: иногда останавливаются поболтать.</summary>
        void Mingle(float dt, World w)
        {
            for (int i = 0; i < Folk.Count; i++)
                for (int k = i + 1; k < Folk.Count; k++)
                {
                    Dweller a = Folk[i], b = Folk[k];
                    if (!Strolls(a, w) || !Strolls(b, w)) continue;
                    float r = V2.Dist(a.Pos, b.Pos);
                    if (r > Hail || r < 0.8f || !Clear(a.Pos, b.Pos)) continue;
                    if (dice.NextDouble() < 0.3) { a.Social = Math.Max(a.Social, 7); b.Social = Math.Max(b.Social, 7); continue; } // сегодня только кивнули
                    a.With = b;
                    b.With = a;
                    a.Chat = b.Chat = Roll(4.5f, 8);
                }
        }

        bool Strolls(Dweller d, World w)
        {
            if (d.Inside || d.Works || d.Greets || d.Flees || d.With != null || d.Social > 0 || d.Thanks > 0 || V2.Dist(d.Pos, Door) < 1.7f) return false;
            foreach (var u in w.Party) if (V2.Dist(u.Pos, d.Pos) < Sees + 1) return false;
            return true;
        }

        /// <summary>Поговорили и разошлись.</summary>
        void Part(Dweller d)
        {
            Dweller o = d.With;
            if (o == null) return;
            d.With = o.With = null;
            d.Chat = o.Chat = 0;
            d.Social = Roll(18, 34);
            o.Social = Roll(18, 34);
        }

        static void Leave(Dweller d) { if (d.Stop != null) { if (d.Stop.By == d) d.Stop.By = null; d.Stop = null; } }

        float Lasts(Errand e) { return e == Errand.Play ? Roll(1.5f, 3.5f) : e == Errand.Read ? Roll(4, 7) : e == Errand.Tend ? Roll(4, 8) : Roll(9, 15); }

        /// <summary>Что интересно каждому и насколько.</summary>
        static float Likes(Trade t, Errand e)
        {
            if (t == Trade.Wife) return e == Errand.Sweep ? 3 : e == Errand.Tend ? 2 : e == Errand.Chop ? 0 : 1;
            return e == Errand.Chop ? 5 : e == Errand.Sweep ? 0 : 1;
        }

        void Next(Dweller d, World w)
        {
            d.Pace = 0;
            if (d.Trade == Trade.Kid)
            {
                // Ребёнок носится где вздумается, чаще всего за курицей
                V2 to = dice.NextDouble() < 0.45 && Hens.Count > 0 ? Hens[dice.Next(Hens.Count)].Pos : Scatter(Middle, 4.6f);
                for (int i = 0; i < 6 && (!Open(to) || Taken(d, to)); i++) to = Scatter(Middle, 4.6f);
                d.Stop = new Stop { Errand = Errand.Play, At = to, Look = to + new V2(Roll(-1, 1), -1) };
            }
            else
            {
                float all = 0;
                foreach (var s in Stops) all += Want(d, s, w);
                if (all <= 0) return;
                float pick = (float)dice.NextDouble() * all;
                foreach (var s in Stops) { pick -= Want(d, s, w); if (pick <= 0 && Want(d, s, w) > 0) { d.Stop = s; break; } }
                if (d.Stop == null) return;
                d.Stop.By = d;
            }
            d.Step = 0;
            if (!Route(d.Pos, d.Stop.At, d.Way)) { Leave(d); d.Way.Clear(); }
        }

        /// <summary>Место занято, отряд стоит прямо на нём или житель только что оттуда: не хочет.</summary>
        float Want(Dweller d, Stop s, World w)
        {
            if (s.By != null || V2.Dist(s.At, d.Pos) < 0.5f) return 0;
            foreach (var u in w.Party) if (V2.Dist(u.Pos, s.At) < 0.9f) return 0;
            return Taken(d, s.At) ? 0 : Likes(d.Trade, s.Errand);
        }

        /// <summary>Там уже кто-то стоит.</summary>
        bool Taken(Dweller d, V2 at)
        {
            foreach (var o in Folk) if (o != d && !o.Inside && (o.Pace <= 0 && V2.Dist(o.Pos, at) < 0.8f || o.Stop != null && V2.Dist(o.Stop.At, at) < 0.7f)) return true;
            return false;
        }

        void Wander(Hen h, float dt, World w)
        {
            // От чужих ног врассыпную
            V2 scare = new V2(0, 0);
            float near = 1.25f;
            foreach (var u in w.Party) { float r = V2.Dist(u.Pos, h.Pos); if (r < near) { near = r; scare = h.Pos - u.Pos; } }
            foreach (var d in Folk) if (!d.Inside && d.Pace > Walk + 0.1f) { float r = V2.Dist(d.Pos, h.Pos); if (r < near) { near = r; scare = h.Pos - d.Pos; } }
            if (scare.SqrLen > 0 && h.Pace < Flap)
            {
                V2 away = scare.Norm, best = h.Pos;
                float most = -9;
                for (int i = 0; i < 9; i++)
                {
                    double a = (i - 4) * 0.4;
                    V2 at = h.Pos + new V2(away.x * (float)Math.Cos(a) - away.y * (float)Math.Sin(a), away.x * (float)Math.Sin(a) + away.y * (float)Math.Cos(a)) * 1.9f;
                    float good = V2.Dot((at - h.Pos).Norm, away) - V2.Dist(at, Porch) * 0.12f + (float)dice.NextDouble() * 0.3f;
                    if (Open(at) && V2.Dist(at, Porch) < Leash && Clear(h.Pos, at) && good > most) { most = good; best = at; }
                }
                if (most > -9) { h.To = best; h.Pace = Flap; h.Pecks = false; }
            }
            if (h.Pace > 0)
            {
                V2 to = h.To - h.Pos;
                float l = to.Len;
                if (l > 1e-3f) h.Dir = to * (1 / l);
                if (l > h.Pace * dt) { h.Pos = h.Pos + h.Dir * (h.Pace * dt); return; }
                h.Pos = h.To;
                h.Pace = 0;
                h.Left = Roll(0.6f, 1.6f);
                return;
            }
            h.Left -= dt;
            if (h.Left > 0) return;
            if (!h.Pecks && dice.NextDouble() < 0.65) { h.Pecks = true; h.Left = Roll(1.2f, 3.4f); return; }
            h.Pecks = false;
            V2 next = Scatter(V2.Dist(h.Pos, Porch) > 3 ? h.Pos + (Porch - h.Pos) * 0.4f : h.Pos, 1.2f);
            if (!Clear(h.Pos, next)) { h.Left = 0.4f; return; }
            h.To = next;
            h.Pace = Roll(0.5f, 0.8f);
        }
    }

    /// <summary>О чём говорят жители: новости посёлка вперемежку с житейским.</summary>
    public static class Gossip
    {
        static readonly string[] Hewers = { "Топор наточен, дров хватит до самой зимы.", "Раньше я и сам ходил на зверя. Теперь вся надежда на вас.", "Устали? У очага всегда найдётся место." };
        static readonly string[] Masons = { "Хороший камень под молотом поёт.", "Раньше я и сам ходил на зверя. Теперь вся надежда на вас.", "Устали? У очага всегда найдётся место." };
        static readonly string[] Wives = { "Только подмела, а куры опять всё разрыли!", "Вытирайте ноги, герои! Шучу, заходите так.", "Как завижу хищника, сразу зову всех в дом." };
        static readonly string[] Kids = { "Когда вырасту, тоже пойду в отряд!", "Смотрите, как я умею! Р-раз!", "А правда, что вы никого не боитесь?" };
        static readonly string[] Lands =
        {
            "У нас на Опушке тихо, пока волки сыты.", "Камень здесь крепкий, и люди такие же.", "Снег метём каждый день, а его только больше.",
            "Тень в этих краях дороже золота.", "От горы так жарко, что печь можно не топить.", "По ночам закрываем ставни на два засова.",
        };

        static readonly string[] Praise =
        {
            "Отбились! Без вас от дома остались бы одни угли.", "Спасибо, герои! Возьмите, это от всего посёлка.", "Вот это битва! Я всё видел в щёлку!",
        };

        /// <summary>Что крикнет первый, кто заметил беду.</summary>
        public static string Alarm(Hamlet h) { return h.Raided ? Lang.T("Набег! Все в дом!") : Lang.T("Хищник рядом! Все в дом!"); }

        /// <summary>Что говорят спасителям после набега.</summary>
        public static string Thanks(Trade who) { return Lang.T(Praise[who == Trade.Kid ? 2 : who == Trade.Wife ? 1 : 0]); }

        /// <summary>Реплика номер n: чётные про новости, нечётные о себе.</summary>
        public static string Line(Hamlet h, Trade who, World w, int n)
        {
            if (n % 2 == 0) { string news = News(h, w, n / 2); if (news != null) return news; }
            string[] own = who == Trade.Kid ? Kids : who == Trade.Wife ? Wives : h.Land == 1 || h.Land == 4 ? Masons : Hewers;
            int k = n / 2 % (own.Length + (who == Trade.Kid ? 0 : 1));
            return Lang.T(k < own.Length ? own[k] : Lands[h.Land]);
        }

        static string News(Hamlet h, World w, int n)
        {
            var all = new List<string>();
            if (!w.BoardRead(h.Land)) all.Add(Lang.T("Загляните на доску: сегодня там новые заказы."));
            else if (w.OrdersLeft(h.Land) == 0) all.Add(Lang.T("Все листки с доски сняты. Вот это отряд!"));
            if (w.BoardRead(h.Land))
            {
                string name = w.OrderAt(h.Land, Content.BeastSlot).Name;
                all.Add(w.OrderPaid(h.Land, Content.BeastSlot) ? name + Lang.T(" сюда больше не придёт. Спасибо вам!") : Lang.T("Осторожнее на дороге: где-то рядом бродит ") + name + ".");
            }
            if (h.Master != null) all.Add(w.TimesBeaten(h.Master.Id) > 0 ? Lang.T("Нет больше ") + h.Master.Of + Lang.T(", и дети снова гуляют!") : Lang.T("Берегитесь ") + h.Master.Of + Lang.T(". Сначала наберитесь сил."));
            return all.Count == 0 ? null : all[n % all.Count];
        }
    }

    public partial class Map
    {
        /// <summary>Откуда удобно бить по колоде: лучше сбоку, тогда и топор, и чурбак видны.</summary>
        internal static readonly V2[] Beside = { new V2(0.95f, 0), new V2(-0.95f, 0), new V2(0.8f, 0.5f), new V2(-0.8f, 0.5f), new V2(0.8f, -0.5f), new V2(-0.8f, -0.5f), new V2(0, 0.95f), new V2(0, -0.95f) };

        /// <summary>
        /// Колода для дров или плита для камня перед каждым сараем. Ставится самой последней: на неё ничего не опирается,
        /// и ни дома, ни враги из-за неё не сдвинулись.
        /// </summary>
        void Blocks()
        {
            for (int land = 0; land < Boards.Count; land++)
            {
                Prop shed = Props.Find(p => p.Model == "shed" + land);
                if (shed == null) continue;
                V2 mid = (shed.A + shed.B) * 0.5f;
                double a = shed.Turn * Math.PI / 180;
                V2 front = mid + new V2(-(float)Math.Sin(a), -(float)Math.Cos(a)) * 1.9f;
                Prop house = Props.Find(p => p.Model == "house" + land), best = null;
                V2 yard = (house.A + house.B) * 0.5f + new V2(0, -2.4f);
                float score = 1e9f;
                for (int x = -20; x <= 20; x++)
                    for (int y = -16; y <= 20; y++)
                    {
                        V2 at = front + new V2(x, y) * 0.3f;
                        var p = new Prop { Kind = PropKind.Wayside, Model = land == 1 || land == 4 ? "block1" : "block0", A = at, B = at, R = 0.3f, Turn = shed.Turn + 10 };
                        float bad = Math.Min(V2.Dist(at, front), V2.Dist(at, yard) + 0.8f); // у сарая, а если там тесно, то у дома
                        if (bad >= score || Strip(at) != land || PathDist(at) < Pavement + 0.9f || V2.Dist(at, Boards[land].Front) < 2.2f || !Vacant(p, true)) continue;
                        // Рядом должно хватить места тому, кто работает
                        bool room = false;
                        foreach (V2 side in Beside) { V2 man = at + side; if (V2.Dist(Resolve(man, 0.5f, Gates.Count, Content.Vips.Length), man) < 0.01f && !NearSpawn(man, 1.5f)) room = true; }
                        if (!room) continue;
                        best = p;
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
