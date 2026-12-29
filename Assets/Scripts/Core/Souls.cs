using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Двенадцать даров Древа душ. Порядок записан в сохранениях, новые добавляются только в конец.</summary>
    public enum Boon { Might, Sight, Edge, Burst, Vigor, Harvest, Bark, Veil, Thirst, Wisdom, Plenty, Call }

    public class BoonDef
    {
        public Boon Id;
        string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        /// <summary>Сколько даёт уровень: доля, либо число, если дар считает удары или секунды.</summary>
        public float Per;
        public int Max;
        /// <summary>Цена первого уровня и насколько дороже каждый следующий.</summary>
        public int Cost, Step;
        /// <summary>Какого уровня должен быть предыдущий дар ветви. У первого в ветви 0.</summary>
        public int Need;
        /// <summary>Место на ветви: 0 у самого ствола, 3 на верхушке.</summary>
        public int Place { get { return (int)Id % Content.BoonsInBranch; } }
        public int Price(int level) { return Cost + Step * level; }
    }

    public class SoulPack { public int Souls, Price; }

    public static partial class Content
    {
        // ---------- Души ----------
        /// <summary>Победа над этим боссом будит Древо. До неё душ в игре нет.</summary>
        public const string TreeBoss = "bear";
        /// <summary>Сколько обычных врагов одержимы, насколько они крепче и злее и во сколько раз щедрее.</summary>
        public const float HauntChance = 0.05f, HauntHp = 1.6f, HauntDamage = 1.2f, HauntReward = 2f;
        /// <summary>Сколько душ в боссе первой локации (в каждом следующем на одну больше), в лагере, в страже самоцвета и в одержимом.</summary>
        public const int BossSouls = 3, DenSouls = 2, GuardSouls = 2, HauntSouls = 1;
        /// <summary>«Взрыв души»: каждый какой враг взрывается на первом уровне, на сколько достаёт взрыв и во сколько раз он сильнее удара.</summary>
        public const int BurstEvery = 12;
        public const float BurstRadius = 2.8f, BurstPower = 2f;
        /// <summary>«Щит душ»: сколько секунд он собирается на первом уровне.</summary>
        public const float VeilEvery = 20;
        public const int BoonsInBranch = 4;

        static readonly string[] branches = { "Ярость", "Жизнь", "Удача" };
        public static string[] Branches { get { return Lang.T(branches); } }

        public static readonly BoonDef[] Boons =
        {
            new BoonDef { Id = Boon.Might, Name = "Сила", Per = 0.04f, Max = 10, Cost = 1, Step = 1 },
            new BoonDef { Id = Boon.Sight, Name = "Меткость", Per = 0.02f, Max = 5, Cost = 3, Step = 1, Need = 2 },
            new BoonDef { Id = Boon.Edge, Name = "Ярый удар", Per = 0.15f, Max = 5, Cost = 4, Step = 2, Need = 2 },
            new BoonDef { Id = Boon.Burst, Name = "Взрыв души", Per = 2, Max = 3, Cost = 8, Step = 6, Need = 2 },
            new BoonDef { Id = Boon.Vigor, Name = "Стойкость", Per = 0.04f, Max = 10, Cost = 1, Step = 1 },
            new BoonDef { Id = Boon.Harvest, Name = "Жатва", Per = 0.01f, Max = 5, Cost = 3, Step = 1, Need = 2 },
            new BoonDef { Id = Boon.Bark, Name = "Кора", Per = 0.02f, Max = 5, Cost = 4, Step = 2, Need = 2 },
            new BoonDef { Id = Boon.Veil, Name = "Щит душ", Per = 4, Max = 3, Cost = 8, Step = 6, Need = 2 },
            new BoonDef { Id = Boon.Thirst, Name = "Жажда душ", Per = 0.01f, Max = 5, Cost = 2, Step = 1 },
            new BoonDef { Id = Boon.Wisdom, Name = "Мудрость", Per = 0.03f, Max = 5, Cost = 3, Step = 1, Need = 2 },
            new BoonDef { Id = Boon.Plenty, Name = "Добыча", Per = 0.1f, Max = 5, Cost = 4, Step = 2, Need = 2 },
            new BoonDef { Id = Boon.Call, Name = "Зов", Per = 0.08f, Max = 5, Cost = 5, Step = 2, Need = 2 },
        };

        /// <summary>Сколько всего уровней нужно Древу, чтобы вырасти, и сколько кристаллов падает с него за каждый рост.</summary>
        public static readonly int[] TreeStages = { 0, 3, 14, 32 };
        public static readonly int[] TreeGift = { 0, 20, 60, 150 };

        public static readonly SoulPack[] SoulPacks =
        {
            new SoulPack { Souls = 1, Price = 0 }, // раз в день бесплатно
            new SoulPack { Souls = 3, Price = 60 },
            new SoulPack { Souls = 10, Price = 180 },
            new SoulPack { Souls = 30, Price = 480 },
        };
    }

    /// <summary>
    /// Души. Они прячутся в одержимых врагах, боссах, стражах самоцветов и лагерях, а тратятся на дары Древа.
    /// Древо общее для всех кругов: выросло один раз и растёт дальше.
    /// </summary>
    public partial class World
    {
        public int Souls;
        /// <summary>Уровни даров по порядку Boon.</summary>
        public readonly int[] Boons = new int[Content.Boons.Length];
        /// <summary>День, когда бесплатную душу уже взяли.</summary>
        public int SoulDay;
        /// <summary>«Щит душ» собран и ждёт удара.</summary>
        public bool VeilUp { get; private set; }
        /// <summary>Сколько секунд до нового щита.</summary>
        public float VeilIn { get; private set; }
        int burstKills;
        readonly List<V2> bursts = new List<V2>();

        /// <summary>Древо проснулось: первый босс побеждён.</summary>
        public bool TreeAwake { get { return TimesBeaten(Content.TreeBoss) > 0; } }

        public int BoonLevel(Boon b) { return Boons[(int)b]; }

        /// <summary>Сколько сейчас даёт дар.</summary>
        public float BoonPower(Boon b) { return Boons[(int)b] * Content.Boons[(int)b].Per; }

        /// <summary>Каждый какой враг взрывается, 0 — дара ещё нет.</summary>
        public int BurstEvery { get { return BurstAt(BoonLevel(Boon.Burst)); } }
        public static int BurstAt(int level) { return level == 0 ? 0 : Content.BurstEvery - (level - 1) * (int)Content.Boons[(int)Boon.Burst].Per; }

        /// <summary>Сколько секунд собирается щит, 0 — дара ещё нет.</summary>
        public float VeilEvery { get { return VeilAt(BoonLevel(Boon.Veil)); } }
        public static float VeilAt(int level) { return level == 0 ? 0 : Content.VeilEvery - (level - 1) * Content.Boons[(int)Boon.Veil].Per; }

        /// <summary>Сколько уровней даров куплено всего.</summary>
        public int TreeLevel { get { int n = 0; foreach (int b in Boons) n += b; return n; } }

        /// <summary>Рост Древа: 0 — росток, 3 — в полном цвету.</summary>
        public int TreeStage { get { int n = 0; while (n + 1 < Content.TreeStages.Length && TreeLevel >= Content.TreeStages[n + 1]) n++; return n; } }

        // ---------- Дары ----------
        /// <summary>Предыдущий дар ветви вырос достаточно.</summary>
        public bool BoonOpen(BoonDef b) { return TreeAwake && (b.Place == 0 || Boons[(int)b.Id - 1] >= b.Need); }
        public int BoonPrice(BoonDef b) { return b.Price(BoonLevel(b.Id)); }
        public bool CanGrow(BoonDef b) { return BoonOpen(b) && BoonLevel(b.Id) < b.Max && Souls >= BoonPrice(b); }

        /// <summary>Есть дар, на который уже хватает душ.</summary>
        public bool AnyBoon { get { foreach (var b in Content.Boons) if (CanGrow(b)) return true; return false; } }

        public bool GrowBoon(Boon id)
        {
            BoonDef b = Content.Boons[(int)id];
            if (!CanGrow(b)) return false;
            int stage = TreeStage;
            float part = Hp / MaxHp;
            Souls -= BoonPrice(b);
            Boons[(int)id]++;
            Hp = MaxHp * part;
            if (id == Boon.Veil && !VeilUp) VeilIn = Math.Min(VeilIn, 1);
            Emit(new GameEvent { Type = Ev.BoonGrown, Unit = (int)id, Value = BoonLevel(id), From = Map.SoulTree });
            if (TreeStage == stage) return true;
            int gift = Content.TreeGift[TreeStage];
            Crystals += gift;
            Emit(new GameEvent { Type = Ev.TreeGrown, Unit = TreeStage, Value = gift, From = Map.SoulTree });
            return true;
        }

        // ---------- Откуда берутся ----------
        void GainSouls(int count, V2 from)
        {
            if (!TreeAwake || count <= 0) return;
            Souls += count;
            Emit(new GameEvent { Type = Ev.SoulGained, Value = count, From = from });
        }

        /// <summary>Сколько душ отдаёт этот враг прямо сейчас.</summary>
        public int SoulsIn(Enemy e) { return e.Bare || !TreeAwake && e.Def.Id != Content.TreeBoss ? 0 : e.Def.Boss ? Content.BossSouls + Map.ZoneOf(e.Home) + Circle : e.Def.Gem > 0 ? Content.GuardSouls : e.Haunted ? Content.HauntSouls : 0; }

        /// <summary>
        /// Вселилась ли душа в этого врага. Выбор зависит только от дня, круга и числа возрождений,
        /// поэтому его не нужно хранить: после загрузки одержимы те же самые.
        /// </summary>
        bool Haunts(Enemy e)
        {
            EnemyDef d = e.Def;
            if (!TreeAwake || e.Bare || d.Boss || d.Static || d.Hero != null || d.Gem > 0 || d.Vip > 0 || e.Den >= 0) return false;
            uint h = 2166136261;
            foreach (int k in new[] { e.Index, Day, e.Revived, Circle }) { h = (h ^ (uint)k) * 16777619; h ^= h >> 13; }
            h *= 2654435761; h ^= h >> 16;
            return h % 10000 < (Content.HauntChance + BoonPower(Boon.Thirst)) * 10000;
        }

        /// <summary>Числа врага с учётом круга и вселившейся души.</summary>
        void Size(Enemy e)
        {
            e.Wanted = Sought(e);
            e.Haunted = !e.Wanted && Haunts(e);
            e.Habit = HabitFor(e);
            e.Shell = e.Habit == Habit.Shell ? Content.ShellHits : 0;
            if (e.Tower)
            {
                if (e.Floor == null) return;
                e.MaxHp = e.Floor.Hp * (e.Def.Boss ? 1 : Content.PackHp);
                e.Damage = e.Floor.Damage * (e.Def.Boss ? 1 : Content.PackDamage);
                e.Amount = 0;
                return;
            }
            float deep = Pace.Depth(e);
            e.MaxHp = Content.Neat(Content.CircleHp(e.Def, Circle) * deep) * (e.Haunted ? Content.HauntHp : e.Wanted ? Content.BeastHp : 1);
            e.Damage = Content.CircleDamage(e.Def.Damage, e.Def.Land, Circle) * deep * (e.Haunted ? Content.HauntDamage : e.Wanted ? Content.BeastDamage : 1);
            Promise(e);
        }

        /// <summary>Древо проснулось: души вселяются в тех, кто не ранен и не дерётся.</summary>
        void WakeTree()
        {
            foreach (var e in Enemies) if (e.Alive && !e.Angry && !e.Bare && e.Hp >= e.MaxHp) { Size(e); e.Hp = e.MaxHp; }
            Emit(new GameEvent { Type = Ev.TreeWoke, From = Map.SoulTree });
        }

        /// <summary>Кристаллы, найденные в бою и сундуках, с прибавкой «Добычи».</summary>
        int Loot(int crystals) { return (int)Math.Round(crystals * (1 + BoonPower(Boon.Plenty)), MidpointRounding.AwayFromZero); }

        void SoulWins(Enemy e)
        {
            if (e.Def.Id == Content.TreeBoss && TimesBeaten(e.Def.Id) == 1) WakeTree();
            GainSouls(SoulsIn(e), e.Pos);
            if (e.Def.Static) return;
            Reap();
            if (BurstEvery == 0 || ++burstKills < BurstEvery) return;
            burstKills = 0;
            bursts.Add(e.Pos);
        }

        /// <summary>«Жатва»: победа затягивает раны.</summary>
        void Reap()
        {
            float heal = MaxHp * BoonPower(Boon.Harvest);
            if (heal > 0 && !Dead && Hp < MaxHp) Hp = Math.Min(MaxHp, Hp + heal);
        }

        // ---------- Лавка ----------
        public bool SoulFree { get { return TreeAwake && Day > SoulDay; } }

        public bool BuySouls(int pack)
        {
            SoulPack p = Content.SoulPacks[pack];
            if (!TreeAwake || (p.Price == 0 ? !SoulFree : Crystals < p.Price)) return false;
            if (p.Price == 0) SoulDay = Day;
            Crystals -= p.Price;
            GainSouls(p.Souls, Pos);
            return true;
        }

        // ---------- В бою ----------
        void TickSouls(float dt)
        {
            if (VeilEvery > 0 && !VeilUp && !Dead)
            {
                VeilIn -= dt;
                if (VeilIn <= 0) { VeilUp = true; Emit(new GameEvent { Type = Ev.VeilReady, From = Pos }); }
            }
            // Взрыв ждёт конца прохода по врагам: он сам может кого-то добить
            for (int n = bursts.Count; n > 0; n--)
            {
                V2 at = bursts[0];
                bursts.RemoveAt(0);
                Emit(new GameEvent { Type = Ev.SoulBurst, From = at });
                foreach (var e in Enemies)
                    if (e.Alive && !e.Under && !e.Def.Static && V2.Dist(e.Pos, at) < Content.BurstRadius + e.Def.Radius) Hurt(e, BestHit * Content.BurstPower, DamageType.Magic);
            }
        }

        /// <summary>«Щит душ» целиком принимает удар и начинает собираться заново.</summary>
        bool VeilBlocks()
        {
            if (!VeilUp) return false;
            VeilUp = false;
            VeilIn = VeilEvery;
            SinceFight = 0;
            Emit(new GameEvent { Type = Ev.VeilBlocked, From = Pos });
            return true;
        }

        // ---------- Сохранение ----------
        void SaveSouls(System.Text.StringBuilder sb) { sb.Append(";soul=").Append(Souls).Append(',').Append(SoulDay).Append(',').Append(string.Join(",", Boons)); }

        void LoadSouls(Dictionary<string, string> map)
        {
            var c = System.Globalization.CultureInfo.InvariantCulture;
            Souls = SoulDay = 0;
            Array.Clear(Boons, 0, Boons.Length);
            VeilUp = false;
            VeilIn = burstKills = 0;
            bursts.Clear();
            string s;
            if (map.TryGetValue("soul", out s))
            {
                string[] n = s.Split(',');
                Souls = int.Parse(n[0], c);
                SoulDay = int.Parse(n[1], c);
                for (int i = 0; i < Boons.Length && i + 2 < n.Length; i++) Boons[i] = Math.Min(Content.Boons[i].Max, int.Parse(n[i + 2], c));
                return;
            }
            // Сохранение из версии без душ: отдаём души уже побеждённых боссов
            foreach (var e in Enemies) if (e.Def.Boss && !e.Tower && TimesBeaten(e.Def.Id) > 0) Souls += Content.BossSouls + Map.ZoneOf(e.Home);
        }
    }
}
