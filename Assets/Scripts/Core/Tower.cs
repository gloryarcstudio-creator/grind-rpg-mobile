using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Чем босс в башне отличается от себя самого на воле.</summary>
    public enum Twist
    {
        None,
        /// <summary>В ярости с первой секунды.</summary>
        Fury,
        /// <summary>С ним трое его зверей.</summary>
        Pack,
        /// <summary>Ходит и бьёт быстрее.</summary>
        Swift,
        /// <summary>Каждый его удар лечит его самого.</summary>
        Thirst
    }

    /// <summary>Этаж башни: кто на нём ждёт и что за него дают.</summary>
    public class FloorDef
    {
        public int N, Crystals, Souls;
        public EnemyDef Boss, Helper;
        public Twist Twist;
        public float Hp, Damage, Amount;
        /// <summary>Каждый третий этаж даёт ещё вещь или героя.</summary>
        public bool Gear, Hero;
    }

    public static partial class Content
    {
        // ---------- Башня боссов ----------
        /// <summary>Победа над этим боссом открывает двери башни.</summary>
        public const string TowerKey = "bear";
        /// <summary>Попыток в день, сколько ещё можно купить и почём. Вместе их не больше шести, как возрождений у врагов.</summary>
        public const int TowerTries = 3, TowerExtra = 3, TowerTryPrice = 20;
        /// <summary>Сколько этажей подряд у одного босса, пока башня знакомит со всеми, и через сколько этажей крупная награда.</summary>
        public const int TowerTier = 3;
        /// <summary>Сколько здоровья и урона у зверя из стаи от босса, и какую долю здоровья «Жажда» возвращает за удар.</summary>
        public const float PackHp = 0.08f, PackDamage = 0.3f, ThirstHeal = 0.012f;
        public const float SwiftPace = 1.25f;
        public const int PackSize = 3;

        public static readonly string[] TowerBosses = { "bear", "golem", "frost", "king", "dragon", "necro" };
        static readonly string[] towerPacks = { "wolf", "imp", "spirit", "scorpion", "hound", "skeleton" };
        static readonly float[] towerHp = { 1f, 1.4f, 1.9f }, towerDamage = { 1.25f, 1.55f, 1.9f };
        static readonly Twist[] towerFirst = { Twist.None, Twist.Fury, Twist.Pack }, towerNext = { Twist.Swift, Twist.Fury, Twist.Pack, Twist.Thirst };

        /// <summary>
        /// Первые восемнадцать этажей идут по боссам карты, по три на каждого. Дальше боссы чередуются без конца,
        /// и каждый этаж крепче прежнего: за восемнадцать этажей врагам прибавляется примерно столько же, сколько отряду за круг.
        /// </summary>
        public static FloorDef Floor(int n)
        {
            int tier = (n - 1) / TowerTier, step = (n - 1) % TowerTier, known = TowerBosses.Length * TowerTier;
            bool first = n <= known;
            int who = first ? tier : (n - 1) % TowerBosses.Length;
            EnemyDef boss = Enemy(TowerBosses[who]);
            var f = new FloorDef { N = n, Boss = boss, Helper = Enemy(towerPacks[who]) };
            if (first)
            {
                f.Twist = towerFirst[step];
                f.Hp = Round(boss.Hp * towerHp[step]);
                f.Damage = Round(boss.Damage * towerDamage[step]);
                f.Amount = Round(boss.Amount * 0.5f);
            }
            else
            {
                EnemyDef last = Enemy(TowerBosses[TowerBosses.Length - 1]);
                double k = (n - known) / (double)known;
                f.Twist = towerNext[(n - 1) % towerNext.Length];
                f.Hp = Round(last.Hp * towerHp[2] * TowerGrowth(k));
                f.Damage = Round(last.Damage * towerDamage[2] * TowerGrowth(k));
                f.Amount = Round(last.Amount * 0.5f * (float)Math.Pow(15, k));
            }
            bool big = n % TowerTier == 0;
            f.Crystals = Math.Min(40, 10 + n) + (big ? 20 : 0);
            f.Souls = big ? 3 : 1;
            f.Gear = big && tier % 2 == 0;
            f.Hero = big && tier % 2 == 1;
            return f;
        }

        /// <summary>Второй круг делает отряд сильнее раз в сорок, каждый следующий раз в пятнадцать. Башня растёт следом.</summary>
        static float TowerGrowth(double circles) { return (float)(circles <= 1 ? Math.Pow(40, circles) : 40 * Math.Pow(15, circles - 1)); }

        /// <summary>Дань башни раз в день: чем выше поднялся отряд, тем больше.</summary>
        public static int TributeCrystals(int floor) { return Math.Min(60, 4 + 2 * floor); }
        public static int TributeSouls(int floor) { return Math.Min(6, 1 + floor / 5); }
    }

    public partial class Map
    {
        /// <summary>Башня стоит к западу от первого лагеря, дверью на юг.</summary>
        public static readonly V2 Tower = new V2(-12.5f, -5.6f), TowerDoor = Tower + new V2(0, -3.3f);
        public const float TowerRadius = 2.35f;
        /// <summary>Тропа от лагеря к двери.</summary>
        public static readonly V2[] TowerRoad = { new V2(-1.5f, -6.5f), new V2(-6.2f, -8.9f), TowerDoor };

        /// <summary>Площадка на вершине лежит далеко за краем карты: дойти до неё нельзя, только подняться.</summary>
        public const float ArenaX = 100, ArenaRadius = 8.6f;
        static readonly float[] arenaY = { 12, 58, 101, 146, 192, 236 };

        /// <summary>Площадка на той же широте, что и дом босса: свет, погода и шаги там свои.</summary>
        public static V2 Arena(int zone) { return new V2(ArenaX, arenaY[zone]); }
        public static bool OnArena(V2 p) { return p.x > ArenaX * 0.6f; }

        static V2 KeepOnArena(V2 p, float r)
        {
            V2 mid = Arena(ZoneOf(p)), d = p - mid;
            float l = d.Len, far = ArenaRadius - r;
            return l <= far ? p : mid + d * (far / l);
        }

        /// <summary>До тропы к башне.</summary>
        public static float RoadDist(V2 p)
        {
            float best = 1e9f;
            for (int i = 1; i < TowerRoad.Length; i++) best = Math.Min(best, V2.Dist(OnSegment(TowerRoad[i - 1], TowerRoad[i], p), p));
            return best;
        }

        /// <summary>Расчищает место под башню и тропу. Врагов здесь нет, поэтому номера в сохранениях не меняются.</summary>
        void Spire()
        {
            Props.RemoveAll(p => Natural(p) && (V2.Dist(p.A, Tower) < TowerRadius + p.R + 1.5f || V2.Dist(p.A, TowerDoor) < p.R + 2.6f || RoadDist(p.A) < p.R + 0.9f));
            Props.Add(new Prop { Kind = PropKind.Spire, A = Tower, B = Tower, R = TowerRadius });
        }
    }

    /// <summary>
    /// Башня боссов. Каждый этаж — бой один на один с окрепшим боссом на площадке без костра.
    /// Наверху ждут только те, кого уже победили на карте: башня не открывает новых врагов раньше времени.
    /// </summary>
    public partial class World
    {
        /// <summary>Сколько этажей пройдено.</summary>
        public int Floor;
        /// <summary>Этаж, на котором отряд сейчас, или null.</summary>
        public FloorDef Climbing { get; private set; }
        public bool InTower { get { return Climbing != null; } }
        /// <summary>Босс этажа повержен, можно идти выше или выйти.</summary>
        public bool FloorWon { get; private set; }
        /// <summary>День, когда последний раз взята дань.</summary>
        public int TributeDay;
        int towerDay, towerUsed, towerBought;
        /// <summary>Боссы и звери башни: они стоят в общем списке врагов после всех врагов карты.</summary>
        readonly List<Enemy> towerFoes = new List<Enemy>();
        FloorDef next;

        void BuildTower()
        {
            for (int zone = 0; zone < Content.TowerBosses.Length; zone++)
                for (int i = 0; i <= Content.PackSize; i++)
                {
                    EnemyDef def = i == 0 ? Content.Enemy(Content.TowerBosses[zone]) : Content.Floor(zone * Content.TowerTier + 1).Helper;
                    var e = new Enemy { Def = def, Home = Map.Arena(zone), Pos = Map.Arena(zone), Index = Enemies.Count, Tower = true, Alive = false };
                    Enemies.Add(e);
                    towerFoes.Add(e);
                }
        }

        public bool TowerOpen { get { return TimesBeaten(Content.TowerKey) > 0; } }
        public FloorDef NextFloor { get { return next != null && next.N == Floor + 1 ? next : next = Content.Floor(Floor + 1); } }
        /// <summary>Босса следующего этажа ещё не победили на карте.</summary>
        public bool FloorLocked { get { return TimesBeaten(NextFloor.Boss.Id) == 0; } }
        public int TriesLeft { get { return Day > towerDay ? Content.TowerTries : Content.TowerTries + towerBought - towerUsed; } }
        /// <summary>Сколько попыток ещё можно купить сегодня.</summary>
        public int TriesForSale { get { return Day > towerDay ? Content.TowerExtra : Content.TowerExtra - towerBought; } }
        public bool AtTower { get { return !Dead && !InTower && !InCombat && !IsTitan && V2.Dist(Pos, Map.TowerDoor) < 1.5f; } }
        /// <summary>Подняться можно прямо сейчас: от двери или с уже пройденного этажа.</summary>
        public bool CanClimb { get { return TowerOpen && !FloorLocked && TriesLeft > 0 && !Dead && (InTower ? FloorWon : !InCombat); } }
        public bool TributeReady { get { return Floor > 0 && Day > TributeDay; } }

        void CountTries()
        {
            if (Day <= towerDay) return;
            towerDay = Day;
            towerUsed = towerBought = 0;
        }

        public bool BuyTry()
        {
            if (!TowerOpen || TriesForSale <= 0 || Crystals < Content.TowerTryPrice) return false;
            CountTries();
            Crystals -= Content.TowerTryPrice;
            towerBought++;
            return true;
        }

        public bool TakeTribute()
        {
            if (!TributeReady) return false;
            TributeDay = Day;
            int gems = Content.TributeCrystals(Floor);
            Crystals += gems;
            Emit(new GameEvent { Type = Ev.Tribute, Value = gems, Unit = Content.TributeSouls(Floor), From = Pos });
            GainSouls(Content.TributeSouls(Floor), Pos);
            return true;
        }

        /// <summary>Отряд поднимается на следующий этаж. Попытка тратится сразу и возвращается с победой.</summary>
        public bool Climb()
        {
            if (!CanClimb) return false;
            CountTries();
            towerUsed++;
            FloorDef f = NextFloor;
            Climbing = f;
            FloorWon = false;
            Quiet();
            int zone = Array.IndexOf(Content.TowerBosses, f.Boss.Id);
            V2 mid = Map.Arena(zone);
            Gather(mid + new V2(0, -5.4f));
            Hp = MaxHp;
            for (int i = 0; i <= (f.Twist == Twist.Pack ? Content.PackSize : 0); i++)
            {
                Enemy e = towerFoes[zone * (Content.PackSize + 1) + i];
                e.Floor = f;
                Size(e);
                e.Hp = e.MaxHp;
                e.Pos = e.Home = mid + (i == 0 ? new V2(0, 3.6f) : new V2((i - 2) * 3.1f, i == 2 ? 6.2f : 4.4f));
                e.Dir = new V2(0, -1);
                e.Alive = e.Angry = true;
                e.Met = false;
                e.Enraged = f.Twist == Twist.Fury && i == 0;
                e.Quick = f.Twist == Twist.Swift && i == 0 ? Content.SwiftPace : 1;
                e.Cooldown = 1.4f + i * 0.3f;
                e.Slam = e.Enraged ? 2.4f : 4.5f;
                e.Moves = 0;
                e.SinceHurt = 99;
                e.Lost = e.Hunt = e.Frozen = e.Chill = e.Burn = 0;
                e.Drop();
            }
            Emit(new GameEvent { Type = Ev.TowerEntered, Value = f.N, From = Pos });
            return true;
        }

        /// <summary>Отряд выходит к двери. Недобитый босс остаётся наверху, попытка пропала.</summary>
        public void LeaveTower()
        {
            if (!InTower || Dead) return;
            bool won = FloorWon;
            EndClimb();
            Gather(Map.TowerDoor + new V2(0, -1.2f));
            Emit(new GameEvent { Type = Ev.TowerLeft, From = Pos, Crit = won });
        }

        void EndClimb()
        {
            Climbing = null;
            FloorWon = false;
            foreach (var e in towerFoes) { e.Alive = e.Angry = e.Enraged = false; e.Drop(); }
            Crumble(false);
            Quiet();
        }

        void Quiet()
        {
            Shots.Clear();
            Feats.Clear();
            Venoms.Clear();
            Hazards.Clear();
            Slowed = 0;
            chased = false;
            SinceFight = 99;
        }

        /// <summary>Кто-то на этаже пал. С боссом разбегается и его стая.</summary>
        void TowerWin(Enemy e)
        {
            PetWin(e);
            TitanWins(e);
            GearWins(e);
            Reap();
            if (!e.Def.Boss) return;
            Crumble(true);
            foreach (var o in towerFoes)
                if (o.Alive) { o.Alive = o.Angry = false; o.Drop(); Emit(new GameEvent { Type = Ev.EnemyDied, Enemy = o, From = o.Pos }); }
            FloorDef f = Climbing;
            Floor = f.N;
            FloorWon = true;
            towerUsed--;
            int gems = Loot(f.Crystals);
            Crystals += gems;
            Emit(new GameEvent { Type = Ev.FloorCleared, Value = f.N, Unit = gems, From = e.Pos });
            AddStat(Stat.Hp, f.Amount, e.Pos);
            if (f.Gear) GainGear(RollGear().Id, e.Pos);
            if (f.Hero) GainHero(RollHero().Id, e.Pos);
            GainSouls(f.Souls, e.Pos);
        }

        /// <summary>«Жажда»: удар по отряду лечит босса.</summary>
        void TowerThirst(Enemy by)
        {
            if (by == null || !by.Tower || by.Floor.Twist != Twist.Thirst || !by.Def.Boss || by.Hp >= by.MaxHp) return;
            float heal = by.MaxHp * Content.ThirstHeal;
            by.Hp = Math.Min(by.MaxHp, by.Hp + heal);
            Emit(new GameEvent { Type = Ev.FoeHealed, Enemy = by, Value = heal, From = by.Pos });
        }

        /// <summary>Насколько этаж по силам: те же шансы, что и на карте, с поправкой на причуду этажа.</summary>
        public float Odds(FloorDef f)
        {
            return Odds(f.Boss, f.Hp * (f.Twist == Twist.Pack ? 1.15f : f.Twist == Twist.Thirst ? 1.3f : 1), f.Damage, f.Twist == Twist.None ? 1 : f.Twist == Twist.Pack ? 1.6f : 1.25f);
        }

        void SaveTower(System.Text.StringBuilder sb) { sb.Append(";tower=").Append(string.Join(",", new[] { Floor, TributeDay, towerDay, towerUsed, towerBought })); }

        void LoadTower(Dictionary<string, string> map)
        {
            Floor = TributeDay = towerDay = towerUsed = towerBought = 0;
            Climbing = null;
            string s;
            if (!map.TryGetValue("tower", out s)) return;
            var c = System.Globalization.CultureInfo.InvariantCulture;
            string[] n = s.Split(',');
            Floor = int.Parse(n[0], c);
            TributeDay = int.Parse(n[1], c);
            towerDay = int.Parse(n[2], c);
            towerUsed = int.Parse(n[3], c);
            towerBought = int.Parse(n[4], c);
        }
    }
}
