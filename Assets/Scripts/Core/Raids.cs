using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Ватага одной земли: кто идёт толпой, кто ведёт и что посёлок даёт за спасение.</summary>
    public class RaidDef
    {
        public string Foot, Lead;
        public int Count, Crystals;
    }

    public static partial class Content
    {
        /// <summary>По одной ватаге на землю. Сами враги описаны в общей таблице, в самом её конце.</summary>
        public static readonly RaidDef[] Raids =
        {
            new RaidDef { Foot = "scamp", Lead = "scamplord", Count = 7, Crystals = 8 },
            new RaidDef { Foot = "ashling", Lead = "ashlord", Count = 9, Crystals = 10 },
            new RaidDef { Foot = "whelp", Lead = "whelplord", Count = 10, Crystals = 12 },
            new RaidDef { Foot = "gremlin", Lead = "gremlord", Count = 12, Crystals = 14 },
            new RaidDef { Foot = "novice", Lead = "novicelord", Count = 12, Crystals = 16 },
            new RaidDef { Foot = "rattler", Lead = "rattlelord", Count = 13, Crystals = 18 },
        };

        /// <summary>С какого задания приходят набеги: к этому времени побеждён первый босс и в отряде есть второй герой.</summary>
        public const int RaidQuest = 8;
        /// <summary>Сколько секунд отряд проводит в земле с зажжённым очагом, прежде чем придёт ватага. В лесу меньше: там он недолго.</summary>
        public static readonly float[] RaidCalm = { 35, 60, 60, 75, 75, 75 };
        /// <summary>Сколько секунд перед набегом никто не дерётся.</summary>
        public const float RaidHush = 1.2f;
        /// <summary>За сколько секунд целая ватага разоряет посёлок и сколько она вообще готова ждать.</summary>
        public const float RaidTakes = 75, RaidMost = 170;
        /// <summary>С какого расстояния ватага бросается на отряд и как далеко слышен клич.</summary>
        public const float RaidSees = 5.5f, RaidCalls = 7;
        /// <summary>Сколько двойных побед дарит спасённый посёлок.</summary>
        public const int RaidRest = 3;
        /// <summary>При каких шансах против вожака ватага вообще приходит и сколько здоровья должно остаться в запасе.</summary>
        public const float RaidOdds = 2.2f, RaidSpare = 1.25f;
        /// <summary>Какая доля здоровья должна быть у отряда, чтобы ватага вышла.</summary>
        public const float RaidHealth = 0.75f;
    }

    public enum RaidStage { None, March, Siege, Leave }

    public partial class Hamlet
    {
        /// <summary>Места у стен, где встаёт ватага: вокруг дома, сарая и доски. Look — во что бьют.</summary>
        public List<Stop> Siege(int count)
        {
            var all = new List<Stop>();
            foreach (var p in walls)
            {
                V2 mid = (p.A + p.B) * 0.5f;
                for (int i = 0; i < 28; i++)
                {
                    double a = Math.PI * 2 * i / 28;
                    var d = new V2((float)Math.Cos(a), (float)Math.Sin(a));
                    for (float r = 0.6f; r < 4.4f; r += 0.2f)
                    {
                        V2 at = mid + d * r;
                        if (!Open(at)) continue;
                        // Стоят вплотную к стене, а не через дорогу от неё
                        V2 wall = Map.OnSegment(p.A, p.B, at);
                        if (V2.Dist(wall, at) < p.R + 1.1f) all.Add(new Stop { Errand = Errand.Tend, At = at, Look = wall });
                        break;
                    }
                }
            }
            // Сначала места подальше друг от друга, чтобы обступили со всех сторон
            var best = new List<Stop>();
            while (best.Count < count && all.Count > 0)
            {
                Stop next = null;
                float most = -1;
                foreach (var s in all)
                {
                    float near = best.Count == 0 ? 10 - V2.Dist(s.At, Porch) : 99;
                    foreach (var b in best) near = Math.Min(near, V2.Dist(b.At, s.At));
                    if (near > most) { most = near; next = s; }
                }
                if (most < 0.75f && best.Count > 0) break;
                best.Add(next);
                all.Remove(next);
            }
            // Кому не хватило стены, тот шумит во дворе
            for (int guard = 0; best.Count < count && guard < 200; guard++)
            {
                V2 at = Scatter(Porch, 2 + guard * 0.02f);
                bool taken = false;
                foreach (var b in best) taken |= V2.Dist(b.At, at) < 0.7f;
                if (!taken || guard > 150) best.Add(new Stop { Errand = Errand.Tend, At = at, Look = Door });
            }
            return best;
        }

        /// <summary>Дорога внутри посёлка. false — отсюда не дойти.</summary>
        public bool Way(V2 a, V2 b, List<V2> way) { return Open(a) && Route(a, b, way); }

        /// <summary>Идёт набег: все сидят по домам.</summary>
        public bool Raided;

        /// <summary>Набег отбит: жители сразу выходят к отряду.</summary>
        public void Thank(V2 party)
        {
            Raided = false;
            fear = 0;
            int n = 0;
            yards.Clear();
            foreach (var d in Folk)
            {
                d.Left = 0.3f + n * 0.5f;
                d.Shy = 0;
                d.Thanks = 9;
                n++;
            }
            thankTo = party;
        }

        V2 thankTo;
        readonly List<V2> yards = new List<V2>();

        /// <summary>Своё место во дворе для каждого, на полпути к отряду.</summary>
        V2 Yard(Dweller d)
        {
            V2 to = (thankTo - Porch).Norm, best = Porch;
            float most = -99;
            for (int i = 0; i < 48; i++)
            {
                double a = Math.PI * i / 8;
                var dir = new V2((float)Math.Cos(a), (float)Math.Sin(a));
                V2 at = Porch + dir * (i < 16 ? 1.2f : i < 32 ? 1.9f : 2.7f);
                float good = V2.Dot(dir, to);
                foreach (V2 o in yards) if (V2.Dist(o, at) < 0.95f) good -= 9;
                if (good > most && Open(at) && Clear(Porch, at)) { most = good; best = at; }
            }
            yards.Add(best);
            return best;
        }
    }

    /// <summary>
    /// Набег на посёлок. Раз в день в каждой земле ватага мелких врагов с вожаком выходит из глуши и бьёт в двери.
    /// Отряд отбивает её и получает кристаллы: чем целее посёлок, тем больше. Ватаги стоят в общем списке врагов последними,
    /// в сохранение не попадают, записан только день.
    /// </summary>
    public partial class World
    {
        /// <summary>День, в который эта земля уже видела набег.</summary>
        public readonly int[] RaidDay = new int[Content.Raids.Length];
        /// <summary>Какую землю сейчас разоряют, -1 — никакую.</summary>
        public int RaidLand { get; private set; }
        public RaidStage RaidStage { get; private set; }
        /// <summary>Насколько цел посёлок, от 1 до 0.</summary>
        public float RaidHouse { get; private set; }
        public int RaidLeft { get { int n = 0; if (RaidLand >= 0) foreach (var e in bands[RaidLand]) if (e.Alive) n++; return n; } }
        /// <summary>Вожак этой ватаги.</summary>
        public Enemy RaidLead { get { return RaidLand < 0 ? null : bands[RaidLand][0]; } }

        /// <summary>Один из идущих набегом, по кругу. null — набега нет.</summary>
        public Enemy Raider(int i) { return RaidLand < 0 ? null : bands[RaidLand][i % bands[RaidLand].Count]; }

        readonly List<Enemy>[] bands = new List<Enemy>[Content.Raids.Length];
        readonly Hamlet[] villages = new Hamlet[Content.Raids.Length];
        readonly V2[] raidRoad = new V2[160];
        List<Stop> raidStops;
        Route raidRoute;
        float raidCalm, raidAge, raidAsk;
        int raidZone = -1;
        /// <summary>Очаг каждого посёлка.</summary>
        readonly int[] raidHome = new int[Content.Raids.Length];

        /// <summary>Посёлок этой земли с его жителями. Считается один раз, при первом обращении.</summary>
        public Hamlet Village(int land) { return villages[land] ?? (villages[land] = new Hamlet(Map, land, Day)); }

        void BuildBands()
        {
            RaidLand = -1;
            RaidHouse = 1;
            for (int land = 0; land < bands.Length; land++)
            {
                RaidDef r = Content.Raids[land];
                for (int i = 1; i < Map.Hearths.Count; i++)
                    if (Map.ZoneOf(Map.Hearths[i].Pos) == land && (raidHome[land] == 0 || V2.Dist(Map.Hearths[i].Pos, Map.Boards[land].At) < V2.Dist(Map.Hearths[raidHome[land]].Pos, Map.Boards[land].At))) raidHome[land] = i;
                bands[land] = new List<Enemy>();
                for (int i = 0; i <= r.Count; i++)
                {
                    var e = new Enemy { Def = Content.Enemy(i == 0 ? r.Lead : r.Foot), Index = Enemies.Count, Raid = true, Alive = false, Home = Map.Boards[land].At };
                    Enemies.Add(e);
                    bands[land].Add(e);
                }
            }
        }

        public bool RaidDone(int land) { return RaidDay[land] != 0 && RaidDay[land] == Today; }

        void TickRaid(float dt)
        {
            if (InTower) return;
            if (RaidLand < 0) { Brew(dt); return; }
            raidAge += dt;
            if (RaidLeft == 0) { if (RaidStage == RaidStage.Leave) EndRaid(); else Repel(); return; }
            if (RaidStage == RaidStage.Leave)
            {
                foreach (var e in bands[RaidLand]) if (e.Alive && (V2.Dist(e.Pos, Pos) > 15 || raidAge > 25)) { e.Alive = e.Angry = false; e.Drop(); }
                return;
            }
            int busy = 0;
            foreach (var e in bands[RaidLand]) if (e.Alive && e.Sacks) busy++;
            if (busy > 0) RaidStage = RaidStage.Siege;
            RaidHouse = Math.Max(0, RaidHouse - dt * busy / (bands[RaidLand].Count * Content.RaidTakes));
            if (RaidHouse <= 0 || raidAge > Content.RaidMost) Sacked();
        }

        /// <summary>Ждёт подходящей минуты: очаг горит, отряд между боями, рядом нет босса и ватага ему по силам.</summary>
        void Brew(float dt)
        {
            int land = Map.ZoneOf(Pos);
            if (land != raidZone) { raidZone = land; raidCalm = 0; }
            if (Circle == 0 && Quest < Content.RaidQuest) return; // пока отряд учится, посёлок никто не трогает
            if (Dead || Duel != null || RaidDone(land) || !Lit[raidHome[land]]) return;
            raidCalm += dt;
            if (raidCalm < Content.RaidCalm[land] || chased || SinceFight < Content.RaidHush || IsTitan || Waiting != null) return;
            raidAsk -= dt;
            if (raidAsk > 0 || Hp < MaxHp * Content.RaidHealth) return; // раненых не добивают: ватага дождётся, пока отряд отдышится
            raidAsk = 4;
            if (RaidFair(land)) StartRaid(land);
        }

        /// <summary>По силам ли отряду эта ватага: вожак один на один и вся толпа разом.</summary>
        public bool RaidFair(int land)
        {
            Enemy lead = bands[land][0], foot = bands[land][1];
            Size(lead);
            Size(foot);
            if (Odds(lead) < Content.RaidOdds) return false;
            float blow = 0, rate = 0;
            foreach (var u in Party) { blow += HeroDamage(u.Hero) * foot.Def.Versus(u.Hero.Type); rate += 1 / Reload(u.Hero); }
            blow /= Party.Count;
            float each = (float)Math.Ceiling(foot.MaxHp / Math.Max(1, blow)) / rate, time = each * Content.Raids[land].Count;
            // Дотягиваются не все сразу, и толпа тает: в среднем бьёт половина, но не больше четверых
            float pain = Bite(foot.Damage, foot.Def.Hits) / (foot.Def.Cooldown + 0.5f) * Math.Min(4, Content.Raids[land].Count * 0.5f) * time;
            // Вожак приходит вместе с толпой, поэтому его удары складываются с её ударами
            float alone = TimeFor(lead);
            pain += Bite(lead.Damage, lead.Def.Hits) / (lead.Def.Cooldown + 0.5f) * alone;
            return MaxHp * Content.RaidHealth + Regen * (time + alone) > pain * Content.RaidSpare;
        }

        /// <summary>Поднимает ватагу в глуши и ведёт к посёлку. false — вывести её неоткуда.</summary>
        public bool StartRaid(int land)
        {
            if (RaidLand >= 0 || land > OpenGates) return false;
            Hamlet home = Village(land);
            int rows = (Content.Raids[land].Count + 1) / 2 + 1, points = 0;
            // Выходит из глуши этой же земли: подальше от отряда, поближе к дороге, не из лагеря и не из логова
            var from = new List<V2>();
            var worth = new Dictionary<V2, float>();
            for (float x = Map.MinX; x < Map.MaxX + 1; x += 2)
                for (float y = home.Middle.y - 26; y < home.Middle.y + 26; y += 2)
                {
                    var p = new V2(x, y);
                    float far = V2.Dist(p, home.Middle), party = V2.Dist(p, Pos);
                    if (far < 13 || far > 27 || party < 14 || Map.ZoneOf(p) != land || V2.Dist(Map.Resolve(p, 0.8f, OpenGates, 0), p) > 0.02f || NearDen(p)) continue;
                    from.Add(p);
                    worth[p] = Math.Min(20, far) + Math.Min(24, party) * 0.5f - Math.Min(8, Map.PathDist(p));
                }
            from.Sort((a, b) => worth[b].CompareTo(worth[a]));
            if (raidRoute == null) raidRoute = new Route(Map);
            for (int i = 0; i < from.Count && i < 5 && points < rows + 8; i++)
            {
                raidRoute.Aim(from[i], home.Porch, OpenGates, 0);
                points = raidRoute.Trace(from[i], raidRoad, 0.95f, 110);
                if (points > rows && V2.Dist(raidRoad[rows - 1], Pos) < 12) points = 0; // голова ватаги вышла бы прямо на глазах
            }
            if (points < rows + 8) return false;

            RaidLand = land;
            RaidStage = RaidStage.March;
            RaidHouse = 1;
            raidAge = raidCalm = 0;
            home.Raided = true;
            raidStops = home.Siege(bands[land].Count);
            for (int i = 0; i < bands[land].Count; i++)
            {
                var e = bands[land][i];
                // Вожак впереди, остальные за ним по двое
                int row = i == 0 ? rows - 1 : rows - 2 - (i - 1) / 2;
                V2 at = raidRoad[row], ahead = (raidRoad[row + 1] - at).Norm;
                e.Lane = i == 0 ? 0 : i % 2 == 0 ? 0.55f : -0.55f;
                Size(e);
                e.Hp = e.MaxHp;
                e.Pos = Map.Resolve(at + new V2(ahead.y, -ahead.x) * e.Lane, RaidGirth, OpenGates, 0);
                e.Was = e.Pos;
                e.Dir = ahead;
                e.Alive = true;
                e.Angry = e.Roused = e.Met = e.Enraged = e.Sacks = false;
                e.SinceHurt = 99; e.Cooldown = 0; e.Frozen = e.Chill = e.Burn = e.Hex = 0; e.Lost = e.Hunt = e.Deaf = 0;
                e.Drop();
                if (e.March == null) e.March = new List<V2>();
                e.March.Clear();
                e.Step = 0;
            }
            Emit(new GameEvent { Type = Ev.RaidCame, Unit = land, From = bands[land][0].Pos, To = home.Porch, Value = bands[land].Count });
            return true;
        }

        bool NearDen(V2 p)
        {
            foreach (var h in Map.Hearths) if (V2.Dist(h.Pos, p) < 4) return true;
            foreach (var d in Map.Dens) if (V2.Dist(d.Def.At, p) < d.Def.R + 2) return true;
            foreach (var e in Enemies) if (e.Def.Boss && !e.Bare && V2.Dist(e.Home, p) < 8) return true;
            return false;
        }

        const float RaidGirth = 0.4f;

        /// <summary>Замечает отряд и поднимает своих, а потеряв его, возвращается к посёлку.</summary>
        void RaidEyes(Enemy e, float dist, float dt)
        {
            e.Deaf -= dt;
            if (RaidStage == RaidStage.Leave) { e.Angry = false; return; }
            if (!e.Angry && !Dead && !AtFire && dist < Content.RaidSees && e.Deaf <= 0) e.Angry = true;
            if (!e.Angry) return;
            if (!e.Roused)
            {
                // Только что заметил: кличет соседей, работу у стены бросает
                e.Roused = true;
                e.Sacks = false;
                e.March.Clear();
                foreach (var o in bands[RaidLand]) if (o.Alive && !o.Angry && V2.Dist(o.Pos, e.Pos) < Content.RaidCalls && V2.Dist(o.Pos, Pos) < 11) o.Angry = true;
            }
            e.Hunt = stands > 0.5f ? e.Hunt + dt : 0;
            bool lost = e.Lost > LoseTime || e.Hunt > HuntTime;
            if (!Dead && dist < 12 && !lost) return;
            e.Angry = e.Roused = false;
            e.Deaf = lost ? 6 : 2;
            e.Lost = e.Hunt = 0;
            e.Drop();
        }

        /// <summary>Идёт к своему месту у стены и бьёт в неё. Уходя, бежит туда, откуда пришёл.</summary>
        void Raiding(Enemy e, float dt)
        {
            int me = bands[RaidLand].IndexOf(e);
            Hamlet home = villages[RaidLand];
            Stop stop = raidStops[me];
            if (RaidStage == RaidStage.Leave)
            {
                V2 away = (e.Pos - home.Middle).Norm;
                if (V2.Dist(e.Pos, Pos) < 9) away = (away + (e.Pos - Pos).Norm).Norm;
                e.Sacks = false;
                Walk(e, e.Pos + away * 3, e.Def.Speed * 1.15f, dt);
                return;
            }
            if (e.Sacks)
            {
                V2 to = stop.Look - e.Pos;
                if (to.SqrLen > 0.01f) e.Dir = to.Norm;
                e.Cooldown -= dt;
                if (e.Cooldown > 0) return;
                e.Cooldown = 1.5f + (float)rng.NextDouble() * 0.9f;
                Emit(new GameEvent { Type = Ev.RaidBlow, Enemy = e, From = e.Pos, To = stop.Look });
                return;
            }
            if (e.March.Count == 0)
            {
                e.Step = 0;
                if (!home.Way(e.Pos, stop.At, e.March))
                {
                    // Ещё за околицей: по общей дороге до первых открытых клеток
                    int n = raidRoute.Trace(e.Pos, raidRoad, 1.2f, 110);
                    for (int i = 0; i < n; i++)
                    {
                        V2 p = raidRoad[i];
                        if (i > 0 && i < n - 1)
                        {
                            V2 d = (raidRoad[i + 1] - raidRoad[i - 1]).Norm, side = p + new V2(d.y, -d.x) * e.Lane;
                            if (V2.Dist(Map.Resolve(side, RaidGirth, OpenGates, 0), side) < 0.05f) p = side;
                        }
                        e.March.Add(p);
                        if (home.Open(p) && V2.Dist(p, home.Porch) < 6) break;
                    }
                    if (e.March.Count == 0) e.March.Add(home.Porch);
                }
            }
            V2 next = e.March[e.Step];
            float pace = Math.Min(2.3f, e.Def.Speed) * (me == 0 ? 0.95f : 1);
            if (V2.Dist(e.Pos, next) > 0.25f) Walk(e, next, pace, dt, RaidGirth);
            // Упёрся: рядом с отрядом ищет путь заново, а вне экрана просто переступает помеху
            if (e.Lost > 1.2f) { e.Lost = 0; if (V2.Dist(e.Pos, Pos) > 14) e.Pos = next; else { e.March.Clear(); return; } }
            if (V2.Dist(e.Pos, next) > 0.25f) return;
            if (++e.Step < e.March.Count) return;
            e.March.Clear();
            if (V2.Dist(e.Pos, stop.At) < 0.5f) { e.Sacks = true; e.Cooldown = 0.3f + (float)rng.NextDouble(); }
        }

        /// <summary>Последний из ватаги пал: посёлок благодарит.</summary>
        void Repel()
        {
            int land = RaidLand;
            int loot = Loot((int)Math.Ceiling(Content.Raids[land].Crystals * (0.5f + 0.5f * RaidHouse)));
            Crystals += loot;
            Rested = Math.Min(Content.RestMost, Rested + Content.RaidRest);
            villages[land].Thank(Pos);
            Emit(new GameEvent { Type = Ev.RaidBeaten, Unit = land, From = villages[land].Porch, Value = loot });
            EndRaid();
        }

        /// <summary>Не успели: ватага уносит добро, до завтра посёлок отстроится.</summary>
        void Sacked()
        {
            RaidStage = RaidStage.Leave;
            raidAge = 0;
            Emit(new GameEvent { Type = Ev.RaidLost, Unit = RaidLand, From = villages[RaidLand].Porch });
        }

        void EndRaid()
        {
            RaidDay[RaidLand] = Today;
            villages[RaidLand].Raided = false;
            RaidLand = -1;
            RaidStage = RaidStage.None;
            raidCalm = 0;
        }

        /// <summary>Новый круг или загрузка: ватага исчезает без следа и без записи.</summary>
        void DropRaid()
        {
            foreach (var band in bands) foreach (var e in band) { e.Alive = e.Angry = e.Sacks = false; e.Drop(); }
            foreach (var v in villages) if (v != null) v.Raided = false;
            RaidLand = -1;
            RaidStage = RaidStage.None;
            raidCalm = 0;
        }

        void SaveRaids(System.Text.StringBuilder sb) { sb.Append(";raid=").Append(string.Join(",", RaidDay)); }

        void LoadRaids(Dictionary<string, string> map)
        {
            string s;
            string[] days = map.TryGetValue("raid", out s) ? s.Split(',') : new string[0];
            for (int i = 0; i < RaidDay.Length; i++) RaidDay[i] = i < days.Length ? int.Parse(days[i], System.Globalization.CultureInfo.InvariantCulture) : 0;
            DropRaid();
        }
    }
}
