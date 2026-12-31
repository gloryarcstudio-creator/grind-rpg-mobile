using System;
using System.Collections.Generic;

namespace Ember.Core
{
    public enum Ev { HeroAttack, EnemyAttack, EnemyHit, PlayerHit, EnemyDied, Reward, HeroGained, HearthLit, GateOpened, QuestDone, PlayerDied, PlayerRevived, SlamWarn, Slam, Healed, OfferTaken, Victory, Special, HeroOpened, NewDay, Lucky, Crystals, VipUp, DailyTaken, CircleStarted, PetGained, PetAttack, PetLevelUp, PetBlocked, PetSaved, Venom, Pierce, GearGained, CacheOpened, GearBlocked, GearMirrored, GemFound, GemPlaced, TitanWoke, TitanCharged, TitanOn, TitanHit, TitanOff, StarUp, LandEntered, PlaceEntered, QuestTaken, Thanked, Traveled, BreathWarn, Breath, RainStart, HazardWarn, HazardHit, Burned, Blast, BossMet, BossFury, BossMove, Rush, BossStunned, Emerged, Frozen, GearRoared, SetFlared, DenRoused, DenFell, SoulGained, SoulBurst, VeilReady, VeilBlocked, BoonGrown, TreeWoke, TreeGrown, TowerEntered, TowerLeft, FloorCleared, Tribute, FoeHealed, Blessed, BlessFaded, Raised, Faded, Leapt, Reaped, Avenged, Hexed, Grasped, ServantRose, ServantHit, ServantFell, StatFilled, CrownOn, CrownHit, Ascended, StepDone, TeamReady, OrderDone, BoardDone, LeaderSet, RaidCame, RaidBlow, RaidBeaten, RaidLost, TeamShaken, BeamsLit, ShellHit, Scatter, Wheel, Dodged, Startled }

    /// <summary>Событие для графики и звука. Логика о графике ничего не знает.</summary>
    public struct GameEvent
    {
        public Ev Type;
        public V2 From, To;
        public Enemy Enemy;
        public int Unit;
        public float Value;
        /// <summary>Мощный удар. У PlayerHit — приём, огонь или яд, а не обычный удар.</summary>
        public bool Crit;
        public DamageType Damage;
        public Stat Stat;
        public string Id;
    }

    public partial class Enemy
    {
        public EnemyDef Def;
        /// <summary>Числа с учётом круга. В первом круге они такие же, как в таблице врагов.</summary>
        public float MaxHp, Damage, Amount;
        /// <summary>Какую характеристику враг даст за победу. Обычно свою, а если она набрана до потолка, здоровье.</summary>
        public Stat Gives;
        public V2 Home, Pos, Dir = new V2(0, -1);
        public float Hp, Cooldown, Windup, SinceHurt = 99, RespawnLeft, WanderIn, Slam = 6f;
        public bool Alive = true, Angry, Moving;
        public V2 WanderTo, SlamAt;
        /// <summary>Сколько секунд враг ещё скован холодом и насколько он медленнее.</summary>
        public float Chill, ChillBy;
        /// <summary>Сколько ещё секунд враг стоит во льду или оглушён рёвом. На боссов не действует.</summary>
        public float Frozen;
        /// <summary>Проклят шлемом некроманта: сколько секунд ещё и насколько больше урона получает.</summary>
        public float Hex, HexBy;
        public float Pace { get { return (Chill > 0 ? 1 - ChillBy : 1) * Quick; } }
        /// <summary>Сколько секунд осталось до удара по площади (0 — не готовится).</summary>
        public float SlamWarn;
        /// <summary>Сколько секунд ещё длится дыхание огнём вместе с замахом и огненный дождь (0 — не идут). Aim — куда направлен огонь.</summary>
        public float Breath, Rain;
        public V2 Aim = new V2(0, -1);
        /// <summary>Какой по счёту особый удар босса следующий.</summary>
        public int Moves;
        /// <summary>Сколько больших ударов босс нанёс с начала боя: по ним идёт очередь приёма облика. Spin — куда кружат лучи.</summary>
        internal int Tricks;
        public float Spin;
        /// <summary>Сколько секунд враг ещё горит и сколько теряет за раз.</summary>
        public float Burn, BurnHit;
        internal float BurnIn, FireIn;
        /// <summary>Номер лагеря, в котором живёт этот человек, -1 — нигде.</summary>
        public int Den = -1;
        /// <summary>Внутри сидит душа: враг крепче и злее, но щедрее. См. Souls.cs.</summary>
        public bool Haunted;
        /// <summary>Чему зверь научился в новом круге. Shell — сколько ударов ещё держит щит, Air — сколько секунд ещё в прыжке. См. Habits.cs.</summary>
        public Habit Habit;
        public int Shell;
        public float Air;
        internal float LeapIn;
        internal V2 LeapFrom, LeapTo;
        /// <summary>За ним охотится посёлок: этот зверь крепче, злее и с кличкой. См. Orders.cs.</summary>
        public bool Wanted;
        /// <summary>
        /// Погоня упёрлась в стену: сколько секунд враг топчется на месте, сколько не может достать стоящий отряд
        /// и сколько ещё не замечает его после того, как махнул рукой.
        /// </summary>
        internal float Lost, Hunt, Deaf;
        /// <summary>Кого из отряда бьёт и дотягивается ли до него.</summary>
        public int Prey;
        internal bool Close;
        // Куда босс отходит от отряда, когда сзади стена, см. StepOff
        internal V2 Aside;
        internal float AsideTime;
        internal float Wait, Slip, Far;
        internal V2 Was;
        internal int Drops;
        /// <summary>Круг, по которому враг скачет, место на нём и откуда он сорвался в погоню. См. Roamers.cs.</summary>
        public V2[] Round;
        internal float Lap;
        internal V2 Post;
        /// <summary>Сколько ещё секунд скачет вокруг отряда после удара и в какую сторону.</summary>
        public float Wheel;
        internal float Side = 1;
        /// <summary>Заносит молот, чтобы ударить в землю.</summary>
        internal bool Quaking;
        /// <summary>Бросает всё, что готовил: удар, дыхание, дождь.</summary>
        internal void Drop() { Windup = 0; SlamWarn = 0; Breath = 0; Rain = 0; Quaking = false; Act = BossMove.None; Roar = 0; Stun = 0; Under = false; Tricks = 0; Air = 0; Wheel = 0; Calm(); }

        // --- Только у боссов, см. Bosses.cs ---
        /// <summary>Уже заметил отряд. Когда бой кончается, забывает.</summary>
        public bool Met;
        /// <summary>В ярости: здоровья мало, в ход пошёл особый приём. Проходит, когда раны затянутся.</summary>
        public bool Enraged;
        /// <summary>До какой доли здоровья его успели довести, пока он не залечил раны.</summary>
        public float Low = 1;
        /// <summary>Сколько секунд ещё рычит и сколько оглушён.</summary>
        public float Roar, Stun;
        /// <summary>Какой приём идёт, сколько секунд он длится и на каком он шаге.</summary>
        public BossMove Act;
        public float ActTime;
        public int Step;
        /// <summary>Куда добежит в разбеге.</summary>
        public V2 AimTo;
        /// <summary>Под песком: его не видно и не достать.</summary>
        public bool Under;
        internal bool Crash;
        public int Index;
        /// <summary>Живёт в башне боссов: на карте его нет, в сохранение он не попадает. Floor — на каком этаже ждёт, Quick — во сколько раз быстрее обычного.</summary>
        public bool Tower;
        /// <summary>Поднят некромантом: появляется только в бою с ним, ничего не даёт и рассыпается вместе с ним. См. Necro.cs.</summary>
        public bool Thrall;
        /// <summary>На карте такого врага нет: он не возрождается, ничего не даёт и не попадает в сохранение.</summary>
        public bool Bare { get { return Tower || Thrall || Raid; } }
        /// <summary>Из ватаги, что напала на посёлок: приходит с набегом и больше не возрождается. См. Raids.cs.</summary>
        public bool Raid;
        /// <summary>Стоит у стены и бьёт в неё.</summary>
        public bool Sacks;
        internal bool Roused;
        internal float Lane;
        internal List<V2> March;
        public FloorDef Floor;
        internal float Quick = 1;
        /// <summary>Сколько раз враг уже встал снова сегодня.</summary>
        public int Revived;
        /// <summary>Сколько возрождений осталось до конца дня. Ноль — убитый враг вернётся только завтра.</summary>
        public int RevivesLeft { get { return Math.Max(0, Def.PerDay - Revived); } }
    }

    /// <summary>Член отряда на поле.</summary>
    public class Unit
    {
        public HeroDef Hero;
        public V2 Pos, Dir = new V2(0, 1);
        public float Cooldown;
        public int Attacks;
        public bool Moving;
        /// <summary>Кого боец сейчас взял на себя.</summary>
        internal Enemy Foe;
        /// <summary>Место в бою: угол на круге, сколько ещё его держаться и сколько секунд боец не может до него дойти.</summary>
        internal float Spot, SpotIn, Jam, Balk;
        internal readonly Trek Trek = new Trek();
        /// <summary>Насколько накоплен коронный приём, от 0 до 1. См. Crowns.cs.</summary>
        public float Charge;
    }

    public class Shot
    {
        public V2 Pos, Dir;
        public float Speed, Life, Damage;
        public bool Hostile, Crit, Pet;
        public DamageType Type;
        public Enemy Target, Owner;
        public string Look;
        /// <summary>Радиус взрыва при попадании, 0 — бьёт только цель.</summary>
        public float Blast;
        /// <summary>Сколько раз ещё перескочит на соседа и кого уже задело.</summary>
        public int Leaps;
        public List<Enemy> Passed;
    }

    /// <summary>Опасная земля: ядовитая лужа после удара Царя-скорпиона или пламя из разбитого горшка.</summary>
    public class Venom
    {
        public V2 Pos;
        public float Left, Life, Bite;
        public float Radius = Content.VenomRadius;
        /// <summary>Это огонь, а не яд.</summary>
        public bool Burns;
        public Enemy Owner;
    }

    public partial class World
    {
        public const float SlamRadius = 3.2f, SlamTime = 1.3f, PlayerRadius = 0.4f;

        public readonly Map Map = Map.Whole;
        public readonly List<Enemy> Enemies = new List<Enemy>();
        public readonly List<Unit> Party = new List<Unit>();
        public readonly List<Shot> Shots = new List<Shot>();
        public readonly List<Venom> Venoms = new List<Venom>();
        public readonly List<GameEvent> Events = new List<GameEvent>();

        // --- Постоянный прогресс ---
        public readonly float[] Bonus = new float[Enum.GetValues(typeof(Stat)).Length];
        public readonly Dictionary<string, int> Copies = new Dictionary<string, int>();
        public readonly List<string> Team = new List<string>();
        public readonly bool[] Lit = new bool[7];
        /// <summary>Сколько раз побеждён каждый вид врагов за всю игру.</summary>
        public readonly Dictionary<string, int> Beaten = new Dictionary<string, int>();
        /// <summary>То же самое, но только за текущий круг: по этим числам считаются задания и ворота.</summary>
        public readonly Dictionary<string, int> Since = new Dictionary<string, int>();
        /// <summary>Номер круга с нуля. Новый круг начинается в портале за последним боссом.</summary>
        public int Circle;
        public int Crystals, Slots = 1, OpenGates, Quest, Kills;
        /// <summary>Номер дня, за который считаются возрождения. Его сообщает SetDay.</summary>
        public int Day;
        /// <summary>Очки VIP за всё время. Их дают наборы кристаллов.</summary>
        public int VipPoints;
        /// <summary>День, когда последний раз открыт ежедневный сундук.</summary>
        public int DailyDay;
        /// <summary>Последний босс этого круга побеждён, портал горит.</summary>
        public bool Won;

        // --- Текущее состояние ---
        public float Hp;
        public float DeadFor = -1f;
        public int AtHearth = -1;
        public float LightProgress;
        public int LastHearth;
        /// <summary>Сколько секунд назад отряд последний раз ударил или получил удар.</summary>
        public float SinceFight = 99;
        bool chased;

        readonly Random rng;
        readonly List<V2> trail = new List<V2>();

        public World(int seed)
        {
            rng = new Random(seed);
            foreach (var s in Map.Spawns)
            {
                var e = new Enemy { Def = s.Def, Home = s.Pos, Pos = s.Pos, Post = s.Pos, Round = s.Round, Index = Enemies.Count };
                e.WanderIn = (float)rng.NextDouble() * 4;
                float a = (float)(rng.NextDouble() * Math.PI * 2);
                if (!s.Def.Static) e.Dir = new V2((float)Math.Cos(a), (float)Math.Sin(a));
                Enemies.Add(e);
                if (s.Def.Rooted) Growths.Add(e);
            }
            for (int d = 0; d < Map.Dens.Count; d++) foreach (int i in Map.Dens[d].Men) Enemies[i].Den = d;
            BuildTower();
            BuildThralls();
            BuildBands();
            Grow();
            PlaceCaches();
            Copies["iskra"] = 1;
            foreach (var g in Content.Gear) if (g.Start) { Gear[g.Id] = 1; Worn[(int)g.Slot] = g; }
            Team.Add("iskra");
            Lit[0] = true;
            RebuildParty(new V2(0, -7));
            Hp = MaxHp;
        }

        // ---------- Круги ----------
        /// <summary>Пересчитывает врагов под текущий круг. Все они встают целыми.</summary>
        void Grow()
        {
            foreach (var e in Enemies)
            {
                Size(e);
                e.Hp = e.MaxHp;
            }
        }

        /// <summary>Отряд стоит у горящего портала.</summary>
        public bool AtPortal { get { return Won && !Dead && V2.Dist(Pos, Map.Portal) < 1.7f; } }

        /// <summary>
        /// Начинает следующий круг. Герои, характеристики, кристаллы и VIP остаются,
        /// а ворота, очаги, враги и задания возвращаются к началу. Новых героев и локацию снова открывают боссы.
        /// </summary>
        public bool EnterCircle()
        {
            if (!Won) return false;
            Circle++;
            Won = false;
            OpenGates = 0;
            Quest = 0;
            LastHearth = 0;
            for (int i = 0; i < Lit.Length; i++) Lit[i] = i == 0;
            Since.Clear();
            Shots.Clear();
            Feats.Clear();
            Venoms.Clear();
            Hazards.Clear();
            foreach (var c in Caches) c.Open = false;
            NewAltar();
            NewFolk();
            Crumble(false);
            DropRaid();
            foreach (var e in Enemies) e.Revived = 0;
            NewOrders();
            Grow();
            foreach (var e in Enemies)
            {
                if (e.Bare) continue;
                e.Alive = true; e.Angry = false; e.Pos = e.Home; e.RespawnLeft = 0;
                e.SinceHurt = 99; e.Slam = 6; e.Moves = 0; e.Frozen = 0; e.Burn = 0; e.Drop(); e.Cooldown = 0; e.Met = e.Enraged = false;
            }
            chased = false;
            SinceFight = 99;
            Gather(Map.Hearths[0].Pos + new V2(0, -3));
            Hp = MaxHp;
            Emit(new GameEvent { Type = Ev.CircleStarted, Value = Circle, From = Pos });
            return true;
        }

        // ---------- Характеристики ----------
        public float MaxHp { get { return (Content.StartHp + Bonus[(int)Stat.Hp]) * (1 + PetPower(PetSkill.Health) + GearPower(GearSlot.Helmet) + TalentPower(Talent.Heart) + BoonPower(Boon.Vigor)); } }
        public float Regen { get { return (Content.StartRegen + Bonus[(int)Stat.Regen]) * (1 + BlessPower(Bless.Rest)) * (1 + GearTraitPower(GearTrait.Regen) + TalentPower(Talent.Grove)); } }
        /// <summary>Сколько урона гасит отряд от ударов этого вида.</summary>
        public float Armor(DamageType t) { return Bonus[(int)(t == DamageType.Melee ? Stat.Armor : t == DamageType.Ranged ? Stat.Cover : Stat.Ward)]; }
        public float Speed { get { return Math.Min(Content.TopSpeed, Content.StartSpeed + Bonus[(int)Stat.Speed]) * (1 + TalentPower(Talent.Wind) + BlessPower(Bless.Swift) + (Has(Rarity.Common) ? Content.SetRun : 0)) * (Slowed > 0 ? Content.ChillPace : 1); } }
        public V2 Pos { get { return Party[0].Pos; } }
        public bool Dead { get { return DeadFor >= 0; } }
        /// <summary>Отряд в бою: недавно был удар или кто-то ещё гонится. Костёр в это время не лечит.</summary>
        public bool InCombat { get { return !Dead && (chased || SinceFight < Content.CombatCooldown); } }
        public bool AtFire { get { return AtHearth >= 0 && Lit[AtHearth]; } }
        /// <summary>Отряд ранен и пришёл к огню: сам ни на кого не нападает, только отбивается.</summary>
        public bool Recovering { get { return AtFire && Hp < MaxHp; } }
        public int TimesBeaten(string id) { int n; return Beaten.TryGetValue(id, out n) ? n : 0; }
        /// <summary>Сколько раз враг побеждён в этом круге.</summary>
        public int BeatenNow(string id) { int n; return Since.TryGetValue(id, out n) ? n : 0; }
        int KillsNow { get { int n = 0; foreach (var kv in Since) n += kv.Value; return n; } }
        /// <summary>Герой открыт, если его босс побеждён хотя бы раз.</summary>
        public bool HeroOpen(HeroDef h) { return h.Boss == null || TimesBeaten(h.Boss) > 0; }
        /// <summary>Клетка под замком: в ней ещё не открытый герой, бить её нельзя.</summary>
        public bool Locked(Enemy e) { return e.Def.Static && e.Def.Hero != null && !HeroOpen(Content.Hero(e.Def.Hero)); }
        public int QuestCount { get { var q = CurrentQuest; return q == null ? 0 : q.Kind == QuestKind.KillAny ? Math.Min(q.Count, KillsNow) : q.Kind == QuestKind.KillId ? Math.Min(q.Count, BeatenNow(q.Target)) : q.Kind == QuestKind.PetLevel ? Math.Min(q.Count, BestPet) : 0; } }
        public int Vip { get { int n = 0; while (n + 1 < Content.Vips.Length && VipPoints >= Content.Vips[n + 1].Points) n++; return n; } }
        public VipDef Perks { get { return Content.Vips[Vip]; } }
        /// <summary>Сколько героев помещается в отряд.</summary>
        public int TeamSize { get { return Slots + Perks.Slots; } }
        /// <summary>Ежедневный сундук можно открыть прямо сейчас.</summary>
        public bool DailyReady { get { return Vip >= Content.DailyVip && Day > DailyDay; } }
        public int DailyCrystals { get { return (int)Math.Round(Content.DailyCrystals * (1 + Perks.DailyBoost)); } }
        /// <summary>Эту цель бить нельзя: клетка под замком или зверь за калиткой VIP-зоны.</summary>
        public bool Closed(Enemy e) { return Locked(e) || e.Def.Vip > Vip || e.Under; }
        QuestDef[] Quests { get { return Circle == 0 ? Content.Quests : Content.CircleQuests; } }
        public QuestDef CurrentQuest { get { return Quest < Quests.Length ? Quests[Quest] : null; } }

        public float Attack(DamageType t) { return Bonus[(int)Stat.Melee + (int)t]; }
        public int CopiesOf(string id) { int n; return Copies.TryGetValue(id, out n) ? n : 0; }
        public float HeroPower(HeroDef h) { return HeroPower(h, CopiesOf(h.Id)); }
        float HeroPower(HeroDef h, int copies) { return h.Damage * Math.Max(1, copies) * Content.CircleReward(Circle); }
        /// <summary>Урон героя = накопленная сила этого типа × вес удара + урон героя × число копий, и всё это больше на долю за каждую копию. Вес и доли в Stars.cs.</summary>
        public float HeroDamage(HeroDef h) { return HeroDamage(h, CopiesOf(h.Id)); }
        /// <summary>Каким был бы урон с другим числом копий: для надписи «было и стало».</summary>
        public float HeroDamage(HeroDef h, int copies) { return (Attack(h.Type) * Content.Force(h) + HeroPower(h, copies)) * (1 + Content.CopyPower(h, copies)) * (1 + PetPower(PetSkill.Power) + PetPower(PetSkill.Phoenix) + GearPower(GearSlot.Weapon) + BoonPower(Boon.Might) + BlessPower(Bless.Might)) * (Content.StarsAt(copies) >= Content.StarLegend ? 1 + Content.LegendBoost : 1) * (copies >= Content.EvolveAt(h) ? 1 + Content.CrownBoost : 1); }

        /// <summary>Сколько урона герою прибавит ещё одна копия. Если она зажжёт последнюю звезду или корону, их сила уже здесь.</summary>
        public float CopyGain(HeroDef h) { int n = Math.Max(1, CopiesOf(h.Id)); return HeroDamage(h, n + 1) - HeroDamage(h, n); }

        /// <summary>Тот же урон, пересчитанный на обычный темп ударов: по нему бьют питомец, Титан и вещи. Иначе медленный молот удвоил бы и их.</summary>
        public float Punch(HeroDef h) { return HeroDamage(h) * Content.UsualBlow / h.Cooldown; }

        public float TeamPower
        {
            get
            {
                float p = MaxHp * 0.2f + Regen * 4 + (Armor(DamageType.Melee) + Armor(DamageType.Ranged) + Armor(DamageType.Magic)) * 2;
                foreach (var u in Party) p += HeroDamage(u.Hero) / Reload(u.Hero);
                if (Buddy != null) p += PetDamage(Buddy.Def) / Buddy.Def.Cooldown;
                return (float)Math.Floor(p);
            }
        }

        // ---------- Отряд ----------
        void RebuildParty(V2 at)
        {
            var old = new List<Unit>(Party);
            Party.Clear();
            foreach (string id in Team)
            {
                Unit u = old.Find(x => x.Hero.Id == id);
                if (u == null) u = new Unit { Hero = Content.Hero(id), Pos = at };
                Party.Add(u);
            }
            // Ведущий всегда остаётся там, где стоял отряд, а прежний, если он ещё здесь, отходит на его место
            if (old.Count > 0 && Party[0] != old[0])
            {
                V2 from = Party[0].Pos;
                Party[0].Pos = old[0].Pos;
                if (Party.Contains(old[0])) old[0].Pos = from;
            }
            if (trail.Count == 0) trail.Add(at);
        }

        /// <summary>Ставит героя в отряд или убирает его. Последнего убрать нельзя.</summary>
        public bool ToggleHero(string id)
        {
            float part = Hp / MaxHp; // талант героя мог добавлять здоровье, доля ран остаётся прежней
            if (Team.Contains(id))
            {
                if (Team.Count == 1) return false;
                Team.Remove(id);
            }
            else
            {
                if (CopiesOf(id) == 0 || Team.Count >= TeamSize) return false;
                Team.Add(id);
            }
            RebuildParty(Pos);
            Hp = MaxHp * part;
            return true;
        }

        /// <summary>Возвращает VIP к нулю. Нужно только для проверки игры.</summary>
        public void ResetVip()
        {
            VipPoints = 0;
            DailyDay = 0;
            foreach (var p in Content.Pets) if (p.Vip > 0) { Pets.Remove(p.Id); if (Buddy != null && Buddy.Def == p) SetPet(null); }
            while (Team.Count > TeamSize) Team.RemoveAt(Team.Count - 1);
            foreach (var z in Map.Vips) if (z.Has(Pos.x, Pos.y, 1)) Gather(z.Gate.Mid + new V2(0, -3));
            RebuildParty(Pos);
        }

        /// <summary>Собирает отряд в одной точке.</summary>
        void Gather(V2 at)
        {
            Servants.Clear();
            trail.Clear();
            trail.Add(at);
            for (int i = 0; i < Party.Count; i++) { Party[i].Pos = at + new V2(i * 0.8f - 0.8f * (i > 0 ? 1 : 0), i > 0 ? -0.8f : 0); Party[i].Dir = new V2(0, 1); }
            if (Buddy != null) { Buddy.Pos = at + new V2(-1.4f, -0.6f); Buddy.Dir = new V2(0, 1); Buddy.Foe = null; Buddy.Windup = 0; }
        }

        /// <summary>
        /// Рассаживает отряд полукругом за очагом, у которого он проснулся: так его видно на заставке.
        /// Житель стоит с одной стороны огня, вожак встаёт с другой, поэтому разговор сам собой не начнётся.
        /// </summary>
        public void Muster()
        {
            V2 fire = Map.Hearths[LastHearth].Pos;
            float side = FolkSide;
            for (int i = 0; i < Party.Count; i++)
            {
                double a = seats[i % seats.Length] * Math.PI / 180;
                V2 to = new V2((float)Math.Cos(a) * side, (float)Math.Sin(a));
                Party[i].Pos = Map.Resolve(fire + to * SeatFar, 0.25f, OpenGates, Vip);
                Party[i].Dir = i == 0 ? new V2(0, -1) : to * -1;
            }
            settled = true;
            trail.Clear();
            trail.Add(Pos);
            if (Buddy != null) Buddy.Pos = Map.Resolve(fire + new V2(1.2f * side, -1.5f), 0.25f, OpenGates, Vip);
        }
        /// <summary>С какой стороны от очага, где проснулся отряд, стоит житель: 1 справа, -1 слева.</summary>
        public float FolkSide { get { foreach (var f in Story.Folk) if (f.Hearth == LastHearth) return f.Off.x < 0 ? -1 : 1; return 1; } }
        /// <summary>Отряд ещё сидит как на заставке: пока игрок не шевельнётся, он только защищается.</summary>
        bool settled;
        const float SeatFar = 1.8f;
        /// <summary>Места вокруг огня в градусах: ноль справа, 90 за огнём. Первым стоит вожак.</summary>
        static readonly float[] seats = { 142, 92, 186, -4, 222 };

        // ---------- Лавка ----------
        /// <summary>День, когда взят бесплатный малый набор каждой характеристики.</summary>
        readonly int[] kitDay = new int[Enum.GetValues(typeof(Stat)).Length];

        /// <summary>Наборы атаки продаются только для тех видов урона, для которых уже есть герой.</summary>
        public bool KitOpen(Stat s)
        {
            if (s < Stat.Melee || s > Stat.Magic) return true;
            foreach (var h in Content.Heroes) if (Stat.Melee + (int)h.Type == s && CopiesOf(h.Id) > 0) return true;
            return false;
        }
        public bool KitFree(Stat s, int size) { return size == 0 && Day > kitDay[(int)s]; }
        public float KitAmount(Stat s, int size) { return Content.Kit(s, size, OpenGates, Circle); }
        /// <summary>В лавке есть что взять бесплатно.</summary>
        public bool AnyKitFree { get { foreach (var s in Content.KitStats) if (KitOpen(s) && KitFree(s, 0)) return true; return false; } }

        public bool BuyKit(Stat s, int size)
        {
            if (!KitOpen(s)) return false;
            if (KitFree(s, size)) kitDay[(int)s] = Day;
            else if (Crystals < Content.KitPrice[size]) return false;
            else Crystals -= Content.KitPrice[size];
            AddStat(s, KitAmount(s, size), Pos);
            return true;
        }

        /// <summary>Уровень сундука растёт с VIP и с каждым кругом.</summary>
        public int ChestLevel { get { return 1 + Perks.ChestLevel + Circle; } }

        /// <summary>Сундук элиты продаётся после своего босса: к этому времени открыты и редкие герои.</summary>
        public bool ChestOpen(Chest kind) { return kind == Chest.Recruit || TimesBeaten(Content.EliteBoss) > 0; }

        /// <summary>В сундуке лежат только открытые герои, в сундуке элиты из них только редкие и эпические. С уровнем сундука редкие выпадают чаще.</summary>
        float ChestWeight(HeroDef h, Chest kind)
        {
            if (!HeroOpen(h) || kind == Chest.Elite && h.Rarity < Rarity.Rare) return 0;
            return h.ChestWeight * (1 + (ChestLevel - 1) * (h.Rarity == Rarity.Epic ? 0.5f : h.Rarity == Rarity.Rare ? 0.35f : h.Rarity == Rarity.Uncommon ? 0.12f : 0));
        }

        /// <summary>Шанс героя в сундуке, от 0 до 1. Магазины приложений требуют показывать эти шансы игроку.</summary>
        public float ChestChance(HeroDef h, Chest kind = Chest.Recruit)
        {
            float total = 0;
            foreach (var o in Content.Heroes) total += ChestWeight(o, kind);
            return total > 0 ? ChestWeight(h, kind) / total : 0;
        }

        HeroDef RollHero(Chest kind = Chest.Recruit)
        {
            double roll = rng.NextDouble();
            HeroDef last = Content.Heroes[0];
            foreach (var h in Content.Heroes)
            {
                float chance = ChestChance(h, kind);
                if (chance <= 0) continue;
                last = h;
                roll -= chance;
                if (roll < 0) break;
            }
            return last;
        }

        /// <summary>Открывает сундук с героем или сразу пять.</summary>
        public bool BuyChest(bool many = false, Chest kind = Chest.Recruit)
        {
            int price = Content.ChestCost(kind, many);
            if (!ChestOpen(kind) || Crystals < price) return false;
            Crystals -= price;
            for (int i = many ? Content.ChestMany : 1; i > 0; i--) GainHero(RollHero(kind).Id, Pos);
            return true;
        }

        // ---------- VIP ----------
        /// <summary>Выдаёт купленный набор: кристаллы и очки VIP. Вызывать только после успешной оплаты.</summary>
        public void GrantPack(PackDef pack)
        {
            int before = Vip;
            Crystals += pack.Crystals;
            VipPoints += pack.Vip;
            Emit(new GameEvent { Type = Ev.Crystals, Value = pack.Crystals, From = Pos, Id = pack.Id });
            if (Vip == before) return;
            FillTeam();
            OpenPets(Pos, true);
            Emit(new GameEvent { Type = Ev.VipUp, Value = Vip, Unit = before, From = Pos }); // Unit — с какого уровня поднялись
        }

        /// <summary>Открывает ежедневный сундук: кристаллы и один или два героя.</summary>
        public bool TakeDaily()
        {
            if (!DailyReady) return false;
            DailyDay = Day;
            Crystals += DailyCrystals;
            Emit(new GameEvent { Type = Ev.DailyTaken, Value = DailyCrystals, From = Pos });
            for (int i = 0; i < Perks.DailyHeroes; i++) GainHero(RollHero().Id, Pos);
            return true;
        }

        void Emit(GameEvent e) { Events.Add(e); Notice(e); }

        // ---------- Такт ----------
        /// <summary>input — направление джойстика, длина до 1.</summary>
        public void Tick(float dt, V2 input)
        {
            if (DeadFor >= 0)
            {
                DeadFor += dt;
                input = new V2(0, 0);
                if (DeadFor > FallTime) Revive();
            }
            SinceFight += dt;
            Slowed = Math.Max(0, Slowed - dt);
            if (input.SqrLen > 0.01f) settled = false;
            FormRanks(dt);
            MoveParty(dt, input);
            if (V2.Dist(Pos, stood) < 0.6f) stands += dt; else { stands = 0; stood = Pos; }
            TickPet(dt);
            TickServants(dt);
            Hearths(dt);
            TickCaches(dt);
            TickGear(dt);
            CastHex(dt);
            TickTitan(dt);
            TickFolk();
            TickPlaces(dt);
            TickShrines(dt);
            if (!Dead)
            {
                Hp = Math.Min(MaxHp, Hp + Regen * dt);
                HeroesAttack(dt);
                TickCrowns(dt);
            }
            chased = false;
            foreach (var e in Enemies) TickEnemy(e, dt);
            TickDens(dt);
            TickThralls();
            TickRaid(dt);
            FindDuel();
            TickShots(dt);
            TickVenoms(dt);
            TickVents(dt);
            TickHazards(dt);
            leapPause -= dt;
            slipIn -= dt;
            if (SinceFight > 6) blows = 0;
            TickSouls(dt);
            TickOffer(dt);
            TickSteps(dt);
        }

        void MoveParty(float dt, V2 input)
        {
            var lead = Party[0];
            float power = Math.Min(1, input.Len);
            lead.Moving = power > 0.08f;
            V2 from = lead.Pos;
            if (lead.Moving)
            {
                lead.Dir = input.Norm;
                Steer(dt);
                lead.Pos = Around(Map.Resolve(lead.Pos + lead.Dir * (Speed * power * dt), PlayerRadius, OpenGates, Vip), PlayerRadius, IsTitan);
                // Точки следа всегда через четверть метра, сколько бы ни было кадров в секунду: иначе на слабом телефоне отряд растягивался бы
                for (int k = 0; k < 40 && V2.Dist(trail[0], lead.Pos) > 0.25f; k++) { trail.Insert(0, trail[0] + (lead.Pos - trail[0]).Norm * 0.25f); if (trail.Count > 60) trail.RemoveAt(60); }
            }

            idle = V2.Dist(from, lead.Pos) < Speed * power * dt * 0.3f || !lead.Moving ? idle + dt : 0;
            Camp(dt);
            // Остальные идут по следу ведущего, чтобы не застревать за деревьями
            for (int i = 1; i < Party.Count; i++)
            {
                var u = Party[i];
                V2 goal;
                // Пока отряд стоит и дерётся, у каждого своё место, см. Ranks.cs
                bool ranks = RankPoint(i, dt, out goal);
                bool camp = !ranks && CampPoint(i, out goal);
                if (!ranks && !camp) goal = Await(i, FollowPoint(i)); else posts[i] = goal;
                float d = V2.Dist(goal, u.Pos);
                if (Astrayed(u.Trek, u.Pos)) { u.Pos = Map.Resolve(FollowPoint(i), 0.25f, OpenGates, Vip); continue; }
                float haste;
                V2 way = Toward(u.Trek, u.Pos, goal, i * 3, dt, out haste);
                u.Moving = d > (u.Moving ? camp ? 0.05f : 0.15f : camp ? 0.2f : 0.45f) && !(ranks && u.Jam > 0.35f && d < Astray);
                V2 was = u.Pos;
                if (u.Moving)
                {
                    V2 to = (way - u.Pos).Norm;
                    // Чем дальше от своего места, тем быстрее, без рывков: на ходу боец подстраивается под шаг ведущего
                    float v = Speed * (camp ? Stroll : d > 1.5f ? haste : ranks ? 0.85f : 0.8f + d * 0.3f);
                    u.Pos = u.Pos + to * Math.Min(V2.Dist(way, u.Pos), v * dt);
                    // В бою короткий шаг в сторону делает лицом к врагу
                    Enemy foe = ranks && d < 1.8f ? u.Foe ?? Target(u.Pos, RangeOf(u)) : null;
                    u.Dir = foe != null ? (foe.Pos - u.Pos).Norm : to;
                }
                if (!ranks) GiveWay(i, dt);
                if (!camp) MakeRoom(i, dt); // у огня места уже разведены
                u.Pos = Around(Map.Resolve(u.Pos, 0.25f, OpenGates, Vip), 0.25f);
                // Упёрся в своего или в камень: дальше не бежит на месте, а стоит, пока не выберет другое место
                if (!ranks || V2.Dist(goal, was) - V2.Dist(goal, u.Pos) > dt) u.Jam = 0; else if (u.Moving) u.Jam += dt;
            }
        }

        /// <summary>Место i-го героя: на следе ведущего, со сдвигом вбок, чтобы отряд шёл клином.</summary>
        V2 FollowPoint(int i)
        {
            V2 dir = Party[0].Dir;
            int k = (int)(i * 3.5f + 0.5f); // точки следа через четверть метра
            V2 at = k < trail.Count ? trail[k] : trail[trail.Count - 1] - dir * ((k - trail.Count + 1) * 0.25f);
            float side = i == 1 ? 1.05f : i == 2 ? -1.05f : i == 3 ? 0.1f : 1.05f; // герои широкие: ближе они закрывают друг друга
            at = Nook(at, at + new V2(dir.y, -dir.x) * (crossed ? -side : side));
            // Ведущий встал или упёрся в стену, и места сошлись: расходятся в сторону, как их видит камера. На ходу места не трогаем, иначе бойцы мечутся
            for (int j = 0; j < i && idle > 0.15f; j++)
            {
                V2 other = j == 0 ? Party[0].Pos : posts[j];
                float x = at.x - other.x, y = (at.y - other.y) * Deep;
                if (x * x + y * y >= Apart * Apart) { lean[i, j] = 0; continue; }
                // Сторона выбирается один раз и держится, пока места снова не разойдутся сами: иначе боец мечется
                if (lean[i, j] == 0) lean[i, j] = x < -0.02f || x < 0.02f && i % 2 == 1 ? -1 : 1;
                float room = (float)Math.Sqrt(Apart * Apart - y * y) * lean[i, j];
                V2 to = new V2(other.x + room, at.y), back = new V2(other.x - room, at.y);
                if (Stands(to) && Passable(at, to)) at = to;
                else if (Stands(back) && Passable(at, back)) at = back;
            }
            return posts[i] = at;
        }

        /// <summary>Места бойцов на ходу, посчитанные в этом шаге.</summary>
        readonly V2[] posts = new V2[8];
        readonly int[,] lean = new int[8, 8];
        /// <summary>Сколько секунд ведущий не двигается с места: стоит или упёрся.</summary>
        float idle;

        void Hearths(float dt)
        {
            int near = -1;
            for (int i = 0; i < Map.Hearths.Count; i++)
                if (V2.Dist(Map.Hearths[i].Pos, Pos) < Content.HearthRadius) near = i;
            AtHearth = Dead ? -1 : near;
            if (AtHearth < 0) { LightProgress = 0; return; }
            if (Lit[near])
            {
                LastHearth = near;
                if (Hp < MaxHp && !InCombat) Hp = Math.Min(MaxHp, Hp + MaxHp * Content.HearthHealPerSec * dt);
                return;
            }
            LightProgress += dt / Content.HearthLightTime;
            if (LightProgress < 1) return;
            LightProgress = 0;
            Lit[near] = true;
            LastHearth = near;
            Emit(new GameEvent { Type = Ev.HearthLit, From = Map.Hearths[near].Pos, Value = near });
            CheckQuest();
        }

        /// <summary>Кого сейчас бьёт ведущий: его полоска в свалке подробная.</summary>
        public Enemy Focus { get; private set; }

        void HeroesAttack(float dt)
        {
            for (int i = 0; i < Party.Count; i++)
            {
                var u = Party[i];
                u.Cooldown -= dt;
                if (u.Cooldown > 0) continue;
                Enemy target = Target(u.Pos, RangeOf(u));
                if (i == 0) Focus = target;
                if (target == null) continue;
                if (i == 0 && IsTitan) { TitanStrikes(u, target); continue; }
                if (Unleash(i, u, target)) continue;
                Charge(u, target);

                u.Cooldown = Reload(u.Hero) / (Haste > 0 ? 1 + Content.SetHaste : 1);
                u.Attacks++;
                u.Dir = (target.Pos - u.Pos).Norm;
                bool special = Evolved(u.Hero) && u.Attacks % SpecialEvery(u.Hero) == 0;
                Emit(new GameEvent { Type = Ev.HeroAttack, Unit = i, From = u.Pos, To = target.Pos, Damage = u.Hero.Type, Crit = special, Id = u.Hero.Id });
                if (special) Emit(new GameEvent { Type = Ev.Special, Unit = i, From = u.Pos, Damage = u.Hero.Type });

                if (u.Hero.Type == DamageType.Melee)
                {
                    if (!special) { Strike(target, u.Hero); continue; }
                    if (u.Hero.Pierce > 0) { PierceLine(u, target); continue; }
                    foreach (var e in Enemies) if (e.Alive && V2.Dist(e.Pos, u.Pos) < 2.9f + e.Def.Radius) Strike(e, u.Hero, u.Hero.Sweep);
                    continue;
                }

                if (special && u.Hero.Scatter > 0) { Buckshot(u, target); continue; }
                Fire(u, target, u.Dir, special ? u.Hero.Blast : 0, special ? u.Hero.Leaps : 0);
                if (!special || u.Hero.Blast > 0 || u.Hero.Leaps > 0) continue;
                if (u.Hero.Type == DamageType.Ranged)
                {
                    int extra = 0;
                    foreach (var e in Enemies)
                        if (extra < 2 && e != target && e.Alive && !e.Def.Rooted && V2.Dist(e.Pos, u.Pos) < u.Hero.Range) { Fire(u, e, (e.Pos - u.Pos).Norm); extra++; }
                    for (; extra < 2; extra++) Fire(u, target, u.Dir);
                }
                else
                {
                    float heal = MaxHp * 0.08f;
                    Hp = Math.Min(MaxHp, Hp + heal);
                    Emit(new GameEvent { Type = Ev.Healed, Value = heal, From = Pos });
                }
            }
        }

        /// <summary>Выпад копьём: достаёт всех, кто стоит на линии за целью.</summary>
        void PierceLine(Unit u, Enemy target)
        {
            V2 from = u.Pos, to = u.Pos + u.Dir * u.Hero.Pierce;
            Emit(new GameEvent { Type = Ev.Pierce, From = from, To = to, Id = u.Hero.Id });
            foreach (var e in Enemies)
                if (e.Alive && (e == target || V2.Dist(Map.OnSegment(from, to, e.Pos), e.Pos) < e.Def.Radius + 0.6f)) Strike(e, u.Hero);
        }

        /// <summary>Картечь: бьёт сразу всех, кто стоит перед стрелком. Мирных крепышей и деревья не задевает.</summary>
        void Buckshot(Unit u, Enemy target)
        {
            Emit(new GameEvent { Type = Ev.Scatter, From = u.Pos, To = u.Pos + u.Dir * u.Hero.Scatter, Id = u.Hero.Id });
            foreach (var e in Enemies)
            {
                if (e != target && (!Fair(e, target) || V2.Dist(e.Pos, u.Pos) > u.Hero.Scatter + e.Def.Radius || V2.Dot((e.Pos - u.Pos).Norm, u.Dir) < Content.ScatterCos)) continue;
                if (e.Alive) Strike(e, u.Hero, u.Hero.Sweep);
            }
        }

        void Fire(Unit u, Enemy target, V2 dir, float blast = 0, int leaps = 0)
        {
            Shots.Add(new Shot { Pos = u.Pos + dir * 0.5f, Dir = dir, Speed = u.Hero.Flight > 0 ? u.Hero.Flight : u.Hero.Type == DamageType.Magic ? 9 : 14, Life = 1.6f, Damage = HeroDamage(u.Hero) * Fury, Type = u.Hero.Type, Target = target, Look = u.Hero.Id, Blast = blast, Leaps = leaps });
        }

        /// <summary>Кого отряд бьёт из этой точки.</summary>
        public Enemy Target(V2 p, float range) { return Nearest(p, range, Recovering || settled || Camping); }

        public Enemy Nearest(V2 p, float range, bool onlyAngry = false)
        {
            Enemy best = null;
            float bestScore = 1e9f;
            foreach (var e in Enemies)
            {
                if (!e.Alive || onlyAngry && !e.Angry || Closed(e)) continue;
                float d = V2.Dist(e.Pos, p) - e.Def.Radius;
                if (d > range || e.Def.Rooted && !Choppable(e)) continue;
                // Сначала те, кто нападает, потом остальные, а деревья и руда в последнюю очередь
                float score = d - (e.Angry ? 100 : e.Def.Rooted ? -100 : 0);
                if (score < bestScore) { bestScore = score; best = e; }
            }
            return best;
        }

        void Strike(Enemy e, HeroDef h, float times = 1) { struck = e; struckAgo = 0; Hurt(e, HeroDamage(h) * Fury * times, h.Type, h.Id); }

        /// <summary>Во сколько раз этот вид урона сильнее или слабее против врага.</summary>
        float Versus(Enemy e, DamageType type)
        {
            float v = e.Def.Versus(type);
            return v > 1 ? v * (1 + TalentPower(Talent.Breaker)) : v;
        }

        /// <param name="by">Кто ударил: герой или вид снаряда. Пусто, если удар ничей: взрыв, вещь, слуга.</param>
        /// <param name="way">Откуда прилетел снаряд, нужно только для вида.</param>
        void Hurt(Enemy e, float damage, DamageType type, string by = null, V2 way = default(V2))
        {
            if (!e.Alive || Closed(e)) return;
            if (e.Def.Rooted) { Chop(e, damage, type, by, way); return; }
            SinceFight = 0;
            if (Shelled(e, damage, type)) return;
            bool crit = Crits();
            float d = Math.Max(1, (float)Math.Round(damage * Versus(e, type) * (e.Def.Boss ? 1 + TalentPower(Talent.Hunter) : 1) * (e.Stun > 0 ? Content.StunHurt : 1) * (Shielded(e) ? 1 - Content.ThrallGuard : 1) * (e.Hex > 0 ? 1 + e.HexBy : 1) * (Has(Rarity.Uncommon) && e.Hp < e.MaxHp * Content.SetFinishAt ? 1 + Content.SetFinish : 1) * (e.Hp > e.MaxHp * Content.AmbushAbove ? 1 + TalentPower(Talent.Ambush) : 1) * (crit ? CritTimes : 1)));
            e.Hp -= d;
            Reaper(e);
            bool first = e.SinceHurt > 3;
            e.SinceHurt = 0;
            GearStrikes(e, crit);
            Ignite(e, d);
            if (e.Def.Damage > 0 && !Abroad(e)) { e.Angry = true; e.Lost = e.Hunt = 0; }
            Emit(new GameEvent { Type = Ev.EnemyHit, Enemy = e, Value = d, Crit = crit, Damage = type, To = e.Pos, From = e.Pos - way, Id = by });
            if (e.Hp <= 0) Kill(e);
            Frighten(e, first || !e.Alive);
        }

        void Kill(Enemy e)
        {
            e.Alive = false;
            e.Hp = 0;
            e.Angry = false;
            e.Burn = e.Hex = 0;
            e.Drop();
            e.RespawnLeft = RespawnTime(e);
            if (e.Round != null) { e.Lap = Nearest(e.Round, e.Pos); e.Home = e.Round[(int)e.Lap]; } // вернётся на свой круг рядом с тем местом, где пал
            Kills++;
            Emit(new GameEvent { Type = Ev.EnemyDied, Enemy = e, From = e.Pos });
            Kindle(e);
            if (e.Thrall) { Reap(); return; } // поднятые мертвецы ничего не дают, кроме передышки
            if (e.Tower) { TowerWin(e); return; }
            if (e.Raid) { Pay(e); PetWin(e); return; } // кристаллы дают за всю ватагу сразу, см. Raids.cs
            Pay(e);
            if (e.Def.Hero != null) GainHero(HeroOf(e), e.Pos);
            int loot = Loot(e.Def.Crystals);
            Crystals += loot;
            if (loot > 0 && !e.Def.Boss) Emit(new GameEvent { Type = Ev.Crystals, Value = loot, From = e.Pos });
            string kin = e.Def.Kin ?? e.Def.Id; // меченый волк тоже волк
            Beaten[kin] = TimesBeaten(kin) + 1;
            Since[kin] = BeatenNow(kin) + 1;
            if (e.Def.Boss) Crumble(true);
            if (e.Def.Boss && BeatenNow(e.Def.Id) == 1) BossFell(e.Def);
            PetWin(e);
            TitanWins(e);
            if (e.Def.Boss) { OpenPets(e.Pos, true); GearFromBoss(e); }
            GearWins(e);
            SoulWins(e);
            OrderWins(e);
            CheckQuest();
            if (e.Def.Id == Content.LastBoss && !Won) { Won = true; Emit(new GameEvent { Type = Ev.Victory }); }
        }

        /// <summary>Прибавка, которую враг или добыча дают навсегда.</summary>
        void Pay(Enemy e)
        {
            if (e.Def.Amount <= 0) return;
            // Удача VIP сильнее, поэтому сначала пробуем её, потом венец
            int times = Perks.Luck > 0 && rng.NextDouble() < Perks.Luck ? Perks.Times : 1;
            float luck = GearTraitPower(GearTrait.Luck) + TalentPower(Talent.Fortune);
            if (times == 1 && luck > 0 && rng.NextDouble() < luck) times = 2;
            if (times > 1) Emit(new GameEvent { Type = Ev.Lucky, Value = times, From = e.Pos });
            times *= Refreshed(e);
            AddStat(e.Gives, e.Amount * times * (Content.Steady(e.Gives) ? 1 : 1 + BoonPower(Boon.Wisdom) + BlessPower(Bless.Bounty)), e.Pos);
        }

        /// <summary>Первая победа над боссом в круге открывает следующую локацию, а самая первая за игру ещё и новых героев.</summary>
        void BossFell(EnemyDef boss)
        {
            if (boss.Gate > OpenGates)
            {
                OpenGates = boss.Gate;
                Emit(new GameEvent { Type = Ev.GateOpened, Value = boss.Gate, From = new V2(0, Map.Gates[boss.Gate - 1].A.y) });
            }
            OpenSlots(boss.Slots);
            if (TimesBeaten(boss.Id) == 1) Emit(new GameEvent { Type = Ev.HeroOpened, Id = boss.Id });
        }

        void OpenSlots(int count)
        {
            if (count <= Slots) return;
            Slots = count;
            FillTeam();
        }

        /// <summary>Сажает свободных героев на пустые места.</summary>
        void FillTeam()
        {
            foreach (var h in Content.Heroes)
                if (Team.Count < TeamSize && CopiesOf(h.Id) > 0 && !Team.Contains(h.Id)) Team.Add(h.Id);
            RebuildParty(Pos);
        }

        void CheckQuest()
        {
            for (var q = CurrentQuest; q != null; q = CurrentQuest)
            {
                if (Waiting != null) return; // сначала разговор
                if (q.Kind == QuestKind.EnterPortal) return; // выполняется входом в портал, см. EnterCircle
                bool done = q.Kind == QuestKind.LightHearth ? Lit[int.Parse(q.Target)]
                    : QuestCount >= q.Count;
                if (!done) return;

                Quest++;
                Crystals += q.Crystals;
                Emit(new GameEvent { Type = Ev.QuestDone, Id = q.Title, Value = q.Crystals });
                OpenSlots(q.Slots);
            }
        }

        /// <summary>Куда показывает стрелка задания.</summary>
        public bool QuestPoint(out V2 point)
        {
            point = Pos;
            if (GemsReady) { point = Map.Altar; return true; } // все самоцветы собраны, сначала к алтарю
            var q = CurrentQuest;
            if (q == null) return false;
            var talk = Waiting;
            if (talk != null) { point = Map.FolkAt(talk.Folk); return true; }
            return QuestGoal(out point);
        }

        /// <summary>Где само задание, даже если о нём ещё не рассказали.</summary>
        public bool QuestGoal(out V2 point)
        {
            point = Pos;
            var q = CurrentQuest;
            if (q == null) return false;
            if (Errand != null) return ErrandPoint(out point);
            if (q.Kind == QuestKind.EnterPortal) { point = Map.Portal; return true; }
            if (q.Kind == QuestKind.LightHearth) { point = Map.Hearths[int.Parse(q.Target)].Pos; return true; }
            float best = 1e9f;
            bool found = false;
            foreach (var e in Enemies)
            {
                if (e.Bare) continue;
                if (q.Kind == QuestKind.KillId ? e.Def.Id != q.Target : !e.Alive || e.Def.Damage > 0 || e.Def.Hero != null || e.Def.Rooted || Closed(e)) continue;
                float d = V2.Dist(e.Home, Pos) + (e.Alive ? 0 : e.RevivesLeft > 0 ? 500 : 1000);
                if (quarry != null && quarry.Def == e.Def && V2.Dist(quarry.Home, e.Home) > Content.PreyNear) d += 100; // стая рядом с этим пока не по силам
                if (NearLord(e) || UnderLord(e)) d += 100; // у другого такого же спокойнее
                if (d < best) { best = d; point = e.Alive ? e.Pos : e.Home; found = true; }
            }
            return found;
        }

        // ---------- Дни ----------
        /// <summary>Через сколько секунд враг вернётся, если победить его сейчас.</summary>
        public float RespawnTime(Enemy e) { return e.Def.Respawn * (1 - BoonPower(Boon.Call)) * (Fast ? Pace.FastRest : 1); }

        bool fast;
        /// <summary>Быстрый темп для проверки: победы дают больше, враги возвращаются скорее. В сохранение не пишется.</summary>
        public bool Fast
        {
            get { return fast; }
            set
            {
                if (fast == value) return;
                fast = value;
                foreach (var e in Enemies) { if (!e.Tower) Promise(e); e.RespawnLeft = Math.Min(e.RespawnLeft, RespawnTime(e)); }
            }
        }

        /// <summary>Сообщает номер сегодняшнего дня. С новым днём у всех врагов снова полный запас возрождений.</summary>
        public void SetDay(int day)
        {
            if (day == Day) return;
            bool next = Day != 0 && day > Day; // часы, переведённые назад, запас не пополняют
            Day = day;
            NewOrders();
            if (!next) return;
            DayTurned = true;
            foreach (var e in Enemies)
            {
                if (!e.Alive && e.RevivesLeft == 0 && !e.Bare) { e.RespawnLeft = 0; Returned++; }
                e.Revived = 0;
            }
            Emit(new GameEvent { Type = Ev.NewDay });
        }

        // ---------- Враги ----------
        void TickEnemy(Enemy e, float dt)
        {
            if (!e.Alive)
            {
                if (e.Bare || e.RevivesLeft == 0) return; // запас на сегодня кончился
                e.RespawnLeft -= dt;
                if (e.RespawnLeft <= 0 && V2.Dist(e.Home, Pos) > 2.5f)
                {
                    e.Revived++;
                    Size(e);
                    e.Alive = true; e.Hp = e.MaxHp; e.Low = 1; e.Pos = e.Home; e.SinceHurt = 99; e.Slam = 6; e.Moves = 0; e.Frozen = 0; e.Met = e.Enraged = false;
                }
                return;
            }

            e.Moving = false;
            e.SinceHurt += dt;
            e.Chill -= dt;
            e.Hex -= dt;
            if (!e.Angry && e.SinceHurt > (e.Def.Boss ? Content.BossRest : 5) && e.Hp < e.MaxHp)
            {
                e.Hp = Math.Min(e.MaxHp, e.Hp + e.MaxHp * (e.Def.Boss ? Content.BossHeal : 0.15f) * dt);
                if (e.Hp >= e.MaxHp)
                {
                    if (!Dead && e.Low < Content.SetbackHurt && Setback(e)) Emit(new GameEvent { Type = Ev.TeamShaken, Enemy = e, From = Pos });
                    e.Low = 1;
                }
            }
            else e.Low = Math.Min(e.Low, e.Hp / e.MaxHp);
            if (e.Habit == Habit.Shell && !e.Angry && e.SinceHurt > 5) e.Shell = Content.ShellHits; // отдохнул, и щит снова цел
            if (e.Burn > 0 && !Smoulder(e, dt)) return;
            if (e.Def.Static) return;

            float dist = V2.Dist(e.Pos, Pos);
            if (dist > 26 && !e.Raid) // далеко от экрана — не считаем
            {
                e.Calm();
                if (e.Angry) { e.Angry = e.Met = false; e.Lost = e.Hunt = 0; e.Drop(); e.WanderTo = e.Home; e.WanderIn = 3; } // отряд перенёсся: злиться не на кого
                return;
            }

            if (e.Raid) RaidEyes(e, dist, dt);
            else if (e.Def.Damage > 0)
            {
                // У огня новый враг не нападёт, но тот, кто уже гонится, так просто не отстанет
                e.Deaf -= dt;
                bool fled = Abroad(e);
                if (!e.Angry && !Dead && !AtFire && !fled && !Closed(e) && e.Def.Aggro > 0 && dist < e.Def.Aggro && e.Deaf <= 0) e.Angry = true;
                float leash = e.Def.Boss ? 13 : 11;
                e.Hunt = e.Angry && stands > 0.5f && !e.Def.Boss ? e.Hunt + dt : 0;
                bool lost = !e.Def.Boss && (e.Lost > LoseTime || e.Hunt > HuntTime);
                if (e.Bare) e.Angry |= !Dead; // на площадке отступать некуда, а поднятый мертвец не отстанет, пока цел некромант
                else if (e.Angry && (Dead || V2.Dist(e.Pos, Post(e)) > leash || dist > 12 || lost || fled))
                {
                    if (lost) e.Deaf = 12; // не достал и махнул рукой
                    e.Angry = e.Met = false; e.Lost = e.Hunt = 0; e.Drop(); e.WanderTo = e.Home; e.WanderIn = 3;
                }
            }

            if (e.Enraged && !e.Angry && e.Hp >= e.MaxHp) { e.Enraged = false; e.Moves = 0; }

            chased |= e.Angry;
            if (e.Frozen > 0) { e.Frozen -= dt; e.Air = 0; return; }
            if (!e.Angry) { if (e.Raid) Raiding(e, dt); else if (e.Round != null) Roam(e, dt); else if (!Shy(e.Def) || !Startled(e, dt, dist)) Wander(e, dt); return; }
            Fight(e, dt, dist);
            if (e.Def.Boss) StepOff(e, dt);
            else if (!e.Under && e.Air <= 0) Jostle(e, dt);
        }

        /// <summary>На сколько метров за границу своей земли босс ещё идёт за отрядом.</summary>
        const float Border = 2.5f;

        /// <summary>
        /// Отряд ушёл из земли этого босса. Дальше босс не идёт: иначе вернувшийся Царь-скорпион догонял бы отряд
        /// у костра следующей земли и не давал там лечиться.
        /// </summary>
        bool Abroad(Enemy e)
        {
            if (!e.Def.Boss || e.Bare) return false;
            int land = Map.ZoneOf(e.Home);
            return Pos.y > Map.LineY(land + 1, Pos.x) + Border || Pos.y < Map.LineY(land, Pos.x) - Border;
        }

        void Wander(Enemy e, float dt)
        {
            e.WanderIn -= dt;
            if (e.WanderIn <= 0)
            {
                e.WanderIn = 5.5f + (float)rng.NextDouble() * 7; // между прогулками успевает заняться своим делом
                double a = rng.NextDouble() * Math.PI * 2;
                e.WanderTo = e.Home + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * (0.5f + (float)rng.NextDouble() * 1.8f);
            }
            if (e.SinceHurt < 1.2f && !Abroad(e) || (e.WanderTo.x == 0 && e.WanderTo.y == 0)) return;
            bool far = V2.Dist(e.Pos, e.Home) > 3;
            if (V2.Dist(e.Pos, e.WanderTo) <= 0.3f) return;
            Walk(e, e.WanderTo, e.Def.Speed * (far ? 1f : 0.45f), dt);
            if (far && e.Lost > 4 && V2.Dist(e.Pos, Pos) > 14) { e.Pos = e.Home; e.Lost = 0; } // дорогу домой загородили, а отряд уже не видит
        }

        /// <summary>Сколько секунд враг топчется у стены, прежде чем бросит погоню.</summary>
        const float LoseTime = 2.5f;
        /// <summary>Сколько секунд он гоняется за отрядом, который стоит на месте, не нанеся и не получив ни одного удара.</summary>
        const float HuntTime = 8f;
        /// <summary>Сколько секунд отряд стоит.</summary>
        float stands;
        V2 stood;

        void Walk(Enemy e, V2 to, float speed, float dt, float girth = 0.7f)
        {
            e.Dir = (ThroughGate(e, to) - e.Pos).Norm;
            V2 was = e.Pos;
            girth = Math.Min(girth, e.Def.Radius);
            e.Pos = Around(Map.Resolve(e.Pos + e.Dir * (speed * e.Pace * dt), girth, OpenGates, Vip), girth);
            e.Moving = true;
            // Топчется на месте тот, кто за полсекунды почти не сдвинулся
            e.Was = e.Was + (e.Pos - e.Was) * Math.Min(1, dt * 2);
            bool stuck = V2.Dist(e.Pos, was) < speed * e.Pace * dt * 0.3f || V2.Dist(e.Pos, e.Was) < speed * e.Pace * 0.1f;
            e.Lost = stuck ? e.Lost + dt : Math.Max(0, e.Lost - dt * 2);
        }

        void Fight(Enemy e, float dt, float dist)
        {
            e.Cooldown -= dt * e.Pace;
            if (e.Air > 0) { Fly(e, dt); return; }
            if (e.Def.Boss && BossActs(e, dt)) return;
            e.Prey = PreyOf(e);
            Unit prey = Party[e.Prey];
            float near = e.Prey == 0 ? dist : V2.Dist(e.Pos, prey.Pos);
            if (e.Breath > 0) { Breathe(e, dt); return; }
            if (e.Rain > 0) { Pour(e, dt); return; }

            if (e.SlamWarn > 0)
            {
                e.SlamWarn -= dt;
                if (e.SlamWarn > 0) return;
                e.SlamWarn = 0;
                e.Cooldown = 0.8f;
                Emit(new GameEvent { Type = Ev.Slam, Enemy = e, From = e.SlamAt });
                Spill(e, e.SlamAt);
                if (V2.Dist(e.SlamAt, Pos) < SlamRadius) { blows++; HurtPlayer(e.Damage * 2.2f, e, e.Def.SlamHits, true); }
                else Slipped(e);
                return;
            }

            if (e.Windup > 0)
            {
                e.Windup -= dt;
                if (e.Windup > 0) return;
                e.Windup = 0;
                e.Cooldown = e.Def.Cooldown;
                if (e.Quaking) { e.Quaking = false; return; } // бьёт круг на земле, см. Quake
                V2 aim = (prey.Pos - e.Pos).Norm;
                e.Dir = aim;
                if (e.Def.Pots > 0) Hurl(e);
                else if (e.Def.Shoots)
                    for (int i = 0; i < e.Def.Volley; i++)
                    {
                        V2 dir = Turn(aim, (i - (e.Def.Volley - 1) * 0.5f) * 0.28f);
                        Shots.Add(new Shot { Hostile = true, Pos = e.Pos + dir * 0.5f, Dir = dir, Speed = 7f, Life = 1.3f, Damage = e.Damage, Owner = e, Look = e.Def.Id });
                    }
                else
                {
                    // Удар достаёт того, в кого метил. Увернуться можно всем отрядом: ведущий отошёл, и враг бьёт в пустоту
                    float can = e.Def.Range + e.Def.Radius + 0.7f + Bulk;
                    if (near < can && dist < can + (e.Prey > 0 ? 1.7f : 0)) { HurtPlayer(e.Damage, e, e.Def.Hits, false, e.Prey); GearPricks(e); }
                    if (e.Alive) Veer(e);
                }
                return;
            }

            if (Wheels(e, dt)) return;
            e.Dir = (prey.Pos - e.Pos).Norm;
            if (e.Def.Boss)
            {
                e.Slam -= dt;
                if (e.Slam <= 0 && dist < Math.Max(e.Def.Shoots ? 9 : 7, e.Def.Breath + 0.5f))
                {
                    if (FormMove(e)) return;
                    if (e.Def.Breath > 0 ? FireMove(e) : e.Def.Thralls > 0 ? NecroMove(e) : BeginMove(e)) return;
                    e.Slam = e.Enraged ? Content.FurySlam : 6.5f;
                    e.SlamWarn = SlamTime;
                    e.SlamAt = Pos;
                    Emit(new GameEvent { Type = Ev.SlamWarn, Enemy = e, From = e.SlamAt });
                    return;
                }
            }

            // Ближний враг подходит вплотную, чтобы и герои до него доставали
            float reach = e.Def.Radius + (e.Def.Shoots || e.Def.Pots > 0 ? e.Def.Range : Math.Min(e.Def.Range, 1.3f)) + Bulk;
            if (e.Def.Boss) near = dist;
            else if (e.Close) reach += 0.3f; // подвинули свои: ещё достаёт, топтаться незачем
            e.Close = near <= reach;
            if (Springs(e, dist, dt)) return;
            if (!e.Close)
            {
                if (e.Def.Boss) Walk(e, Pos, e.Def.Speed, dt);
                else ComeUp(e, prey, near, reach, dt);
            }
            else if (e.Cooldown <= 0)
            {
                if (e.Def.Quake > 0 && ++e.Moves % e.Def.Quake == 0) { Quake(e); return; }
                e.Windup = e.Def.Boss ? 0.5f : 0.35f;
                Emit(new GameEvent { Type = Ev.EnemyAttack, Enemy = e, From = e.Pos, To = prey.Pos });
            }
        }

        /// <summary>Титан шире человека, поэтому ближние враги встают дальше.</summary>
        float Bulk { get { return IsTitan ? 0.6f : 0; } }

        static V2 Turn(V2 d, float angle)
        {
            float c = (float)Math.Cos(angle), s = (float)Math.Sin(angle);
            return new V2(d.x * c - d.y * s, d.x * s + d.y * c);
        }

        /// <summary>Разливает яд, если враг ядовитый.</summary>
        void Spill(Enemy e, V2 at)
        {
            if (e.Def.Venom <= 0) return;
            Venoms.Add(new Venom { Pos = at, Left = e.Def.Venom, Life = e.Def.Venom, Bite = 0.8f, Owner = e });
            Emit(new GameEvent { Type = Ev.Venom, Enemy = e, From = at, Value = e.Def.Venom });
        }

        /// <summary>Яд и пламя жгут отряд, пока ведущий на них стоит. Со смертью хозяина лужи высыхают, а огонь гаснет.</summary>
        void TickVenoms(float dt)
        {
            for (int i = Venoms.Count - 1; i >= 0; i--)
            {
                var v = Venoms[i];
                v.Left -= dt;
                if (v.Left <= 0 || !v.Owner.Alive || Dead) { Venoms.RemoveAt(i); continue; }
                v.Bite -= dt;
                if (v.Bite > 0 || V2.Dist(v.Pos, Pos) > v.Radius) continue;
                v.Bite = 0.5f;
                if (v.Burns) HurtPlayer(v.Owner.Damage * Content.FlameShare, v.Owner, v.Owner.Def.Hits, true);
                else HurtPlayer(v.Owner.Damage * Content.VenomShare, v.Owner, v.Owner.Def.SlamHits, true);
            }
        }

        /// <summary>special — приём босса, огонь или яд, а не обычный удар.</summary>
        void HurtPlayer(float damage, Enemy by, DamageType type, bool special = false, int unit = 0)
        {
            if (by != null) by.Hunt = 0;
            if (Dead || PetBlocks() || GearBlocks() || VeilBlocks()) return;
            float d = Math.Max(1, (float)Math.Round(Math.Max(damage * Content.MinHit, damage - Armor(type)) * (1 - GearPower(GearSlot.Shield)) * (1 - TalentPower(Talent.Rock)) * (1 - BoonPower(Boon.Bark)) * (1 - BlessPower(Bless.Guard)) * (special ? 1 - GearTraitPower(GearTrait.Ward) : 1) * (IsTitan ? 1 - Content.TitanGuard : 1)));
            Hp -= d;
            SinceFight = 0;
            Emit(new GameEvent { Type = Ev.PlayerHit, Value = d, Enemy = by, Unit = unit, To = Party[unit].Pos, Damage = type, Crit = special });
            TowerThirst(by);
            if (Hp > 0) GearGrasps();
            if (Hp > 0 || PetSaves()) return;
            Hp = 0;
            Fell(by);
            foreach (var e in Enemies) if (e.Alive && e.Angry && e.Def.Id == Wants) { Setback(e); e.Low = 1; break; }
            DeadFor = 0;
            SinceFight = 99;
            TitanLeft = 0;
            foreach (var e in Enemies) { e.Angry = e.Met = false; e.Drop(); e.WanderTo = e.Home; e.WanderIn = 4; }
            Slowed = 0;
            Shots.Clear();
            Feats.Clear();
            Hazards.Clear();
            Emit(new GameEvent { Type = Ev.PlayerDied, From = Pos });
        }

        void Revive()
        {
            DeadFor = -1;
            V2 at = Map.Hearths[LastHearth].Pos + new V2(0, -2);
            if (InTower) { EndClimb(); at = Map.TowerDoor + new V2(0, -1.2f); }
            Gather(at);
            Hp = MaxHp;
            Emit(new GameEvent { Type = Ev.PlayerRevived, From = at });
        }

        void TickShots(float dt)
        {
            for (int i = Shots.Count - 1; i >= 0; i--)
            {
                var s = Shots[i];
                s.Life -= dt;
                if (!s.Hostile && s.Target.Alive) s.Dir = (s.Target.Pos - s.Pos).Norm;
                s.Pos = s.Pos + s.Dir * (s.Speed * dt);
                bool gone = s.Life <= 0;
                if (s.Hostile)
                {
                    if (!Dead && V2.Dist(s.Pos, Pos) < 0.6f) { if (!GearMirrors(s)) HurtPlayer(s.Damage, s.Owner, s.Owner.Def.Hits); gone = true; }
                    // Гибель героя очищает список снарядов
                    if (Shots.Count == 0) return;
                }
                else if (V2.Dist(s.Pos, s.Target.Pos) < s.Target.Def.Radius + 0.35f)
                {
                    if (s.Target.Alive && !s.Pet) { struck = s.Target; struckAgo = 0; }
                    if (s.Target.Alive) Hurt(s.Target, s.Damage, s.Type, s.Look, s.Dir);
                    if (s.Blast > 0) Explode(s);
                    if (s.Leaps > 0) Leap(s);
                    gone = true;
                }
                if (gone) Shots.RemoveAt(i);
            }
        }

        // ---------- Сохранение ----------
        public string Save(long nowUnix)
        {
            var c = System.Globalization.CultureInfo.InvariantCulture;
            var sb = new System.Text.StringBuilder();
            sb.Append("v=2;t=").Append(nowUnix).Append(";day=").Append(Day).Append(";pace=1;book=1");
            sb.Append(";stat="); for (int i = 0; i < Bonus.Length; i++) sb.Append(i > 0 ? "," : "").Append(Bonus[i].ToString("R", c));
            sb.Append(";own="); bool first = true; foreach (var kv in Copies) { sb.Append(first ? "" : ",").Append(kv.Key).Append(':').Append(kv.Value); first = false; }
            sb.Append(";team=").Append(string.Join(",", Team.ToArray()));
            sb.Append(";lit="); foreach (bool b in Lit) sb.Append(b ? '1' : '0');
            sb.Append(";num=").Append(string.Join(",", new[] { Crystals, Slots, OpenGates, Quest, Kills, 0, 0, Won ? 1 : 0, LastHearth })); // два нуля: счётчики старой лавки
            sb.Append(";beat="); first = true; foreach (var kv in Beaten) { sb.Append(first ? "" : ",").Append(kv.Key).Append(':').Append(kv.Value); first = false; }
            sb.Append(";dead="); first = true;
            foreach (var e in Enemies) if (!e.Alive && !e.Bare) { sb.Append(first ? "" : ",").Append(e.Index).Append(':').Append((int)Math.Ceiling(e.RespawnLeft)); first = false; }
            sb.Append(";rev="); first = true;
            foreach (var e in Enemies) if (e.Revived > 0) { sb.Append(first ? "" : ",").Append(e.Index).Append(':').Append(e.Revived); first = false; }
            sb.Append(";circle=").Append(Circle);
            sb.Append(";since="); first = true; foreach (var kv in Since) { sb.Append(first ? "" : ",").Append(kv.Key).Append(':').Append(kv.Value); first = false; }
            SavePets(sb);
            SaveGear(sb);
            SaveTitan(sb);
            SaveFolk(sb);
            SaveDens(sb);
            SaveRaids(sb);
            SaveSouls(sb);
            SaveTower(sb);
            SaveShrines(sb);
            SaveRest(sb);
            SaveSteps(sb);
            SaveOrders(sb);
            sb.Append(";kit="); for (int i = 0; i < kitDay.Length; i++) sb.Append(i > 0 ? "," : "").Append(kitDay[i]);
            sb.Append(";vip=").Append(VipPoints).Append(',').Append(DailyDay);
            return sb.ToString();
        }

        /// <summary>
        /// Сохранение из версии без пустыни. Там последним боссом был Хозяин Стужи: если он побеждён, открываем ворота в пески,
        /// а портал ждёт нового босса. Награды следующих кругов выросли, поэтому накопленное подтягиваем к новым числам.
        /// </summary>
        void BeforeDesert()
        {
            Won = false;
            if (BeatenNow("frost") > 0) OpenGates = 3;
            if (Circle == 0) return;
            float k = Content.CircleReward(Circle) / (8 * (float)Math.Pow(10, Circle - 1));
            Lift(k);
        }

        /// <summary>
        /// Сохранение из версии без огненной горы. Последним боссом был Царь-скорпион: если он побеждён, открываем ворота в гору,
        /// а портал ждёт дракона. Номер задания «Портал» теперь занимает первое задание горы, поэтому его менять не нужно.
        /// </summary>
        void BeforeMountain()
        {
            Won = false;
            if (BeatenNow("king") > 0) OpenGates = 4;
        }

        /// <summary>
        /// Сохранение из версии без погоста. Последним боссом был Огнекрыл: если он побеждён, открываем ворота на погост,
        /// а портал ждёт некроманта. Номер задания «Портал» и здесь занимает первое задание новой земли.
        /// Награды следующих кругов выросли, поэтому накопленное подтягиваем к новым числам.
        /// </summary>
        void BeforeGraves(bool grown)
        {
            Won = false;
            if (BeatenNow("dragon") > 0) OpenGates = 5;
            if (Circle == 0 || grown) return;
            float k = Content.CircleReward(Circle) / (14 * (float)Math.Pow(15, Circle - 1)); // прежнее правило
            Lift(k);
        }

        /// <summary>
        /// Сохранение из версии, где враги были слабее, а игра кончалась за полчаса. Без поправки отряд проснулся бы среди врагов,
        /// которые ему не по силам, поэтому один раз поднимаем накопленное до того, с чем в эти места приходят теперь.
        /// </summary>
        void BeforePace()
        {
            float k = (Circle == 0 ? Pace.CatchUp : Pace.CatchUpCircle)[Won ? OpenGates + 1 : OpenGates];
            Lift(k);
        }

        /// <summary>Загружает прогресс. Таймеры возрождения идут и пока игра закрыта. После загрузки нужно вызвать SetDay.</summary>
        public bool Load(string data, long nowUnix)
        {
            if (string.IsNullOrEmpty(data)) return false;
            var c = System.Globalization.CultureInfo.InvariantCulture;
            var map = new Dictionary<string, string>();
            foreach (string part in data.Split(';')) { int k = part.IndexOf('='); if (k > 0) map[part.Substring(0, k)] = part.Substring(k + 1); }
            string version;
            if (!map.TryGetValue("v", out version) || version != "2") return false;
            try
            {
                float away = Math.Max(0, nowUnix - long.Parse(map["t"], c));
                string[] stats = map["stat"].Split(',');
                for (int i = 0; i < Bonus.Length; i++) Bonus[i] = i < stats.Length ? float.Parse(stats[i], c) : 0;
                // Раньше броня была одна и защищала от всего
                if (stats.Length <= (int)Stat.Cover) Bonus[(int)Stat.Cover] = Bonus[(int)Stat.Ward] = Bonus[(int)Stat.Armor];
                Copies.Clear();
                foreach (string s in map["own"].Split(',')) { string[] kv = s.Split(':'); Content.Hero(kv[0]); Copies[kv[0]] = int.Parse(kv[1], c); }
                Team.Clear();
                Team.AddRange(map["team"].Split(','));
                string lit = map["lit"];
                for (int i = 0; i < Lit.Length; i++) Lit[i] = i < lit.Length && lit[i] == '1';
                string[] n = map["num"].Split(',');
                Crystals = int.Parse(n[0], c); Slots = int.Parse(n[1], c); OpenGates = int.Parse(n[2], c); Quest = int.Parse(n[3], c); Kills = int.Parse(n[4], c);
                Won = n[7] == "1"; LastHearth = int.Parse(n[8], c);
                Day = int.Parse(map["day"], c);
                string kit;
                if (map.TryGetValue("kit", out kit)) { string[] k = kit.Split(','); for (int i = 0; i < kitDay.Length; i++) kitDay[i] = i < k.Length ? int.Parse(k[i], c) : 0; }
                string vip;
                if (map.TryGetValue("vip", out vip)) { string[] v = vip.Split(','); VipPoints = int.Parse(v[0], c); DailyDay = int.Parse(v[1], c); }
                Beaten.Clear();
                foreach (string s in map["beat"].Split(',')) if (s.Length > 0) { string[] kv = s.Split(':'); Beaten[kv[0]] = int.Parse(kv[1], c); }
                Since.Clear();
                string round;
                Circle = map.TryGetValue("circle", out round) ? int.Parse(round, c) : 0;
                if (map.TryGetValue("since", out round)) { foreach (string s in round.Split(',')) if (s.Length > 0) { string[] kv = s.Split(':'); Since[kv[0]] = int.Parse(kv[1], c); } }
                else foreach (var kv in Beaten) Since[kv.Key] = kv.Value; // сохранение из версии без кругов
                if (lit.Length < 5) BeforeDesert();
                if (lit.Length < 6) BeforeMountain();
                if (lit.Length < 7) BeforeGraves(lit.Length < 5);
                if (!map.ContainsKey("pace")) BeforePace();
                bool shifted = !map.ContainsKey("book") && Circle == 0 && Quest >= Content.RavenQuest;
                if (shifted) Quest++; // перед некромантом встало задание про Ворона
                LoadSouls(map);
                LoadTower(map);
                LoadShrines(map);
                LoadRest(map);
                LoadOrders(map);
                Leave(away);
                foreach (string s in map["rev"].Split(',')) if (s.Length > 0) { string[] kv = s.Split(':'); Enemies[int.Parse(kv[0], c)].Revived = int.Parse(kv[1], c); }
                Grow(); // после счёта возрождений: от него зависит, в кого вселились души
                foreach (string s in map["dead"].Split(','))
                {
                    if (s.Length == 0) continue;
                    string[] kv = s.Split(':');
                    var e = Enemies[int.Parse(kv[0], c)];
                    e.RespawnLeft = int.Parse(kv[1], c) - away;
                    if (e.RespawnLeft > 0 || e.RevivesLeft == 0) { e.Alive = false; e.Hp = 0; }
                    else { e.Revived++; Size(e); e.Hp = e.MaxHp; Returned++; }
                }
                V2 at = Map.Hearths[LastHearth].Pos + new V2(0, -2);
                LoadGear(map);
                LoadTitan(map);
                LoadFolk(map);
                if (shifted && Heard >= Content.RavenQuest && Heard < Quest) Heard++;
                LoadDens(map);
                LoadRaids(map);
                LoadPets(map, at);
                LoadSteps(map);
                Party.Clear();
                trail.Clear();
                RebuildParty(at);
                Hp = MaxHp;
                return true;
            }
            catch (Exception) { return false; }
        }
    }
}
