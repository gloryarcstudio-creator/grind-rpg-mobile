using System;
using System.Collections.Generic;

namespace Ember.Core
{
    public enum DamageType { Melee, Ranged, Magic }
    /// <summary>Характеристики отряда. Armor гасит ближние удары, Cover стрелы, Ward магию. Crit это шанс сильного удара, Edge его сила. Порядок записан в сохранениях, новые добавляются в конец.</summary>
    public enum Stat { Hp, Regen, Melee, Ranged, Magic, Armor, Speed, Cover, Ward, Crit, Edge }
    public enum Rarity { Common, Uncommon, Rare, Epic, Mythic, Cursed }
    /// <summary>Сундуки с героями: в сундуке элиты только редкие и эпические.</summary>
    public enum Chest { Recruit, Elite }
    public enum Body { Rabbit, Sheep, Bird, Boar, Deer, Wolf, Bear, Imp, ImpArcher, Beetle, Goat, Golem, Spirit, Yeti, FrostLord, Cage, Camel, Lizard, Scorpion, Cactus, Djinn, Mummy, King, Hedgehog, Turtle, Owl, Hound, Salamander, Cinder, Stoker, Dragon, Bandit, Robber, Chief, Brute, Bowman, Raider, Hunter, Goblin, Rider, Zealot, Pyro, Smith, Skeleton, BoneArcher, GraveGuard, BoneMage, Ghost, Butcher, Necro, Growth }

    public class HeroDef
    {
        public string Id;
        string name, title, special;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public string Title { get { return Lang.T(title); } set { title = value; } }
        public string Special { get { return Lang.T(special); } set { special = value; } }
        public DamageType Type;
        public Rarity Rarity;
        public float Damage, Cooldown, Range;
        /// <summary>Вес выпадения из сундука.</summary>
        public int ChestWeight;
        /// <summary>Босс, после победы над которым герой открывается: снимается замок с клетки, и герой появляется в сундуке. null — открыт с начала.</summary>
        public string Boss;
        /// <summary>Талант для всего отряда, его имя и сила.</summary>
        public Talent Talent;
        string talentName;
        public string TalentName { get { return Lang.T(talentName); } set { talentName = value; } }
        public float TalentValue;
        /// <summary>Приём копья: каждый четвёртый удар пронзает всех на линии такой длины, а не вокруг. 0 — обычный приём.</summary>
        public float Pierce;
        /// <summary>Приём взрывного заклинания: каждое четвёртое задевает всех на таком расстоянии от цели и отряд не лечит. 0 — обычный приём.</summary>
        public float Blast;
        /// <summary>Во сколько раз сильнее обычного удара приём, который бьёт всех вокруг или картечью.</summary>
        public float Sweep = 1;
        /// <summary>Приём прыгающего заклинания: на скольких ещё врагов перескакивает каждое четвёртое. 0 — обычный приём.</summary>
        public int Leaps;
        /// <summary>Приём стрелка с мушкетом: каждый четвёртый выстрел бьёт картечью всех перед ним на такую длину. 0 — обычный приём.</summary>
        public float Scatter;
        /// <summary>С какой скоростью летит выстрел. 0 — обычная для вида оружия.</summary>
        public float Flight;
        /// <summary>Коронный приём после эволюции: какой, его имя и что он делает. См. Crowns.cs.</summary>
        public Crown Crown;
        string crownName, crownText;
        public string CrownName { get { return Lang.T(crownName); } set { crownName = value; } }
        public string CrownText { get { return Lang.T(crownText); } set { crownText = value; } }
    }

    public class EnemyDef
    {
        public string Id;
        string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        /// <summary>Имя босса в родительном падеже, для подписи «После …».</summary>
        string ofWhom;
        public string Of { get { return Lang.T(ofWhom); } set { ofWhom = value; } }
        public Body Body;
        public float Hp, Damage, Cooldown = 1.3f, Range = 1.1f, Speed = 2.6f, Radius = 0.5f, Scale = 1f;
        float fore, back, half;
        /// <summary>Размах тела: до морды, до хвоста и вбок. По нему в бою раздвигаются тела, см. Ranks.cs.</summary>
        internal float Fore { get { if (half == 0) Content.Measure(this, out fore, out back, out half); return fore; } }
        internal float Back { get { if (half == 0) Content.Measure(this, out fore, out back, out half); return back; } }
        internal float Half { get { if (half == 0) Content.Measure(this, out fore, out back, out half); return half; } }
        /// <summary>Из какой он земли, от 0 до 5: по ней Pace решает, насколько он крепок.</summary>
        public int Land;
        /// <summary>Радиус, с которого враг сам нападает. 0 — мирный.</summary>
        public float Aggro;
        /// <summary>Через сколько секунд враг встаёт снова.</summary>
        public float Respawn = 30f;
        /// <summary>Сколько раз за день враг может встать снова, от 1 до 6.</summary>
        public int PerDay = 1;
        public bool Shoots, Boss;
        /// <summary>Сколько снарядов летит веером за один выстрел.</summary>
        public int Volley = 1;
        /// <summary>Сколько секунд после удара по площади на земле остаётся яд (0 — не остаётся).</summary>
        public float Venom;
        /// <summary>Бросает горшки с огнём: сколько секунд горит земля там, где горшок разбился (0 — не умеет). Дальность броска записана в Range.</summary>
        public float Pots;
        /// <summary>Каждый такой по счёту удар приходится в землю и достаёт всех в круге (0 — не умеет).</summary>
        public int Quake;
        /// <summary>Дыхание огнём: на сколько метров достаёт (0 — не умеет). Босс с дыханием чередует его с ударом по площади.</summary>
        public float Breath;
        /// <summary>Огненный дождь: сколько снарядов падает за один взлёт (0 — не умеет). Начинается, когда здоровья мало.</summary>
        public int Rain;
        /// <summary>Приём босса и доля здоровья, с которой он в ярости начинает им пользоваться.</summary>
        public BossMove Move;
        public float FuryAt = 0.5f;
        /// <summary>Сколько мертвецов некромант поднимает за раз (0 — не умеет). Пока они стоят, его ранят вполсилы.</summary>
        public int Thralls;
        /// <summary>Хранитель носит самоцвет Титана с этим номером, от 1 до 7 (0 — обычный зверь).</summary>
        public int Gem;
        /// <summary>Житель лагеря: 1 — да, 0 — нет. Лагеря расставлены в Dens ниже.</summary>
        public int Den;
        /// <summary>Номер ворот, которые открывает победа над этим боссом (0 — никаких).</summary>
        public int Gate;
        /// <summary>Сколько мест в отряде даёт первая победа (0 — не меняет).</summary>
        public int Slots;
        /// <summary>Чем бьёт враг и чем бьёт по площади: от этого зависит, какая броня отряда защитит.</summary>
        public DamageType Hits, SlamHits;
        /// <summary>Множители урона: ближний, дальний, магия.</summary>
        public float VsMelee = 1f, VsRanged = 1f, VsMagic = 1f;

        // Награда за победу
        public Stat Stat;
        public float Amount;
        /// <summary>Сколько здоровья враг даёт, когда его характеристика набрана до потолка. Нужно тем, чья награда в процентах.</summary>
        public float InHealth;
        public string Hero;
        public int Crystals;
        /// <summary>Меченый зверь: чьей он породы и чьи цвета носит, пока героя Hero нет в отряде. См. Marks.cs.</summary>
        public string Kin, Spare;

        public float Versus(DamageType t) { return t == DamageType.Melee ? VsMelee : t == DamageType.Ranged ? VsRanged : VsMagic; }
        /// <summary>Обитатель VIP-зоны: какой уровень VIP нужен, чтобы до него добраться (0 — никакой).</summary>
        public int Vip;
        /// <summary>Добыча: дерево, руда или лёд. Не дерётся и не считается врагом, см. Growths.cs.</summary>
        public bool Rooted { get { return Body == Body.Growth; } }
        /// <summary>Стоит на месте: клетка или добыча.</summary>
        public bool Static { get { return Body == Body.Cage || Rooted; } }
    }

    /// <summary>Умение питомца. Работает, пока питомец идёт с отрядом.</summary>
    public enum PetSkill
    {
        /// <summary>Больше здоровья отряда, доля.</summary>
        Health,
        /// <summary>Принимает на себя каждый N-й удар по отряду.</summary>
        Shield,
        /// <summary>Раз в Every побед приносит кристаллы.</summary>
        Finder,
        /// <summary>Раз в Every секунд лечит раненый отряд, доля здоровья.</summary>
        Healer,
        /// <summary>Больше урона у всех героев, доля.</summary>
        Power,
        /// <summary>Больше урона и раз в Every секунд спасает отряд от гибели.</summary>
        Phoenix,
        /// <summary>Раз в Every побед откапывает души.</summary>
        Digger
    }

    public class PetDef
    {
        public string Id;
        string name, title;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public string Title { get { return Lang.T(title); } set { title = value; } }
        /// <summary>Босс, который открывает питомца, и круг, в котором это происходит (с нуля).</summary>
        public string Boss;
        public int Circle;
        /// <summary>Питомец за уровень VIP (0 — за босса).</summary>
        public int Vip;
        public DamageType Type;
        /// <summary>Урон питомца в долях от урона сильнейшего героя в отряде.</summary>
        public float Share;
        public float Cooldown = 1.2f, Range = 1f;
        public bool Shoots, Flies;
        public PetSkill Skill;
        /// <summary>Сила умения на первом уровне и прибавка за каждый следующий.</summary>
        public float Value, Step, Every;
        public float Power(int level) { return Value + Step * (level - 1); }
    }

    /// <summary>Куда надевается вещь. Оружие усиливает удар, шлем здоровье, щит гасит урон.</summary>
    public enum GearSlot { Weapon, Helmet, Shield }

    /// <summary>Особое свойство вещи. У простых вещей его нет.</summary>
    public enum GearTrait
    {
        None,
        /// <summary>Чаще сильный удар, прибавка к шансу.</summary>
        Keen,
        /// <summary>Удар замедляет врага, доля. На боссов действует вполовину.</summary>
        Frost,
        /// <summary>Каждая победа лечит отряд, доля здоровья.</summary>
        Thirst,
        /// <summary>Раны затягиваются быстрее, доля.</summary>
        Regen,
        /// <summary>Шанс, что победа даст двойную прибавку.</summary>
        Luck,
        /// <summary>Больше урона, пока здоровья меньше половины, доля.</summary>
        Fury,
        /// <summary>Принимает каждый N-й удар целиком.</summary>
        Block,
        /// <summary>Ранит того, кто ударил вплотную, в долях от удара сильнейшего героя.</summary>
        Thorns,
        /// <summary>Шанс отбить стрелу или заклинание обратно.</summary>
        Mirror,
        /// <summary>Удар поджигает врага: за BurnTime секунд он теряет ещё такую долю удара.</summary>
        Blaze,
        /// <summary>Когда здоровья меньше половины, рёв оглушает всех вокруг, секунды.</summary>
        Roar,
        /// <summary>Меньше урона от приёмов боссов, огня и яда, доля.</summary>
        Ward,
        /// <summary>Из павшего врага вылетает череп и бьёт соседа, в долях от удара сильнейшего героя.</summary>
        Avenge,
        /// <summary>Проклинает самого крепкого врага рядом: он получает больше урона, доля.</summary>
        Hex,
        /// <summary>После каждого N-го удара по отряду руки из-под земли хватают врагов вокруг.</summary>
        Grasp
    }

    /// <summary>Награда за набор: три надетые вещи одной редкости.</summary>
    public class GearSet
    {
        string name, help;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public string Help { get { return Lang.T(help); } set { help = value; } }
    }

    public class GearDef
    {
        public string Id;
        string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        /// <summary>Босс, первая победа над которым открывает вещь. null — открыта сразу.</summary>
        public string Boss;
        public GearSlot Slot;
        public Rarity Rarity;
        public GearTrait Trait;
        /// <summary>Есть с самого начала игры.</summary>
        public bool Start;
        /// <summary>Трофей: эту вещь босс отдаёт при первой победе.</summary>
        public bool Trophy;
        /// <summary>Главная прибавка на первом уровне и за каждый следующий, то же для особого свойства.</summary>
        public float Value, Step, TraitValue, TraitStep;
        public float Power(int level) { return level == 0 ? 0 : Value + Step * (level - 1); }
        public float TraitPower(int level) { return level == 0 ? 0 : TraitValue + TraitStep * (level - 1); }
    }

    /// <summary>Что даёт уровень VIP. Награды не складываются: действует строка текущего уровня.</summary>
    public class VipDef
    {
        /// <summary>Сколько очков VIP нужно набрать за всё время.</summary>
        public int Points;
        /// <summary>Удача: шанс, что награда за победу умножится, и во сколько раз.</summary>
        public float Luck;
        public int Times = 2;
        /// <summary>На сколько больше кристаллов в ежедневном сундуке (1 = +100%).</summary>
        public float DailyBoost;
        /// <summary>Сколько героев в ежедневном сундуке.</summary>
        public int DailyHeroes = 1;
        /// <summary>Прибавка к уровню сундука отряда.</summary>
        public int ChestLevel;
        /// <summary>Дополнительные места в отряде.</summary>
        public int Slots;
    }

    /// <summary>Набор кристаллов за деньги. Id должен совпадать с товаром в App Store и Google Play.</summary>
    /// <summary>Набор кристаллов. Cost — цена числом, по ней считается выгода, Price — как написать на кнопке.</summary>
    public class PackDef { public string Id, Price; public float Cost; public int Crystals, Vip; }

    public enum QuestKind { KillAny, KillId, LightHearth, EnterPortal, PetLevel }

    public class QuestDef
    {
        public string Target;
        string title, text;
        public string Title { get { return Lang.T(title); } set { title = value; } }
        public string Text { get { return Lang.T(text); } set { text = value; } }
        public QuestKind Kind;
        public int Count = 1, Crystals, Slots;
    }

    /// <summary>Все числа игры в одном месте. Баланс правится здесь.</summary>
    public static partial class Content
    {
        // ---------- Общие правила ----------
        public const float StartHp = 60, StartRegen = 1f, StartSpeed = 4.6f;
        public const float CritChance = 0.15f, CritMul = 1.5f;
        /// <summary>Какая доля удара проходит сквозь любую броню.</summary>
        public const float MinHit = 0.2f;
        public const float HearthRadius = 3.4f, HearthHealPerSec = 0.35f, HearthLightTime = 2.5f;
        /// <summary>Бой считается законченным, когда столько секунд никто никого не бил и никто не гонится за отрядом. До этого костёр не лечит.</summary>
        public const float CombatCooldown = 3f;
        /// <summary>Сколько копий героя нужно для каждой звезды и что открывает какая: скорость, приём, талант, частый приём, легенду.</summary>
        public static readonly int[] StarCopies = { 2, 5, 10, 20, 40 };
        /// <summary>При скольких копиях зажжётся следующая звезда, 0 — все уже горят.</summary>
        public static int StarsAt(int copies) { int n = 0; while (n < StarCopies.Length && copies >= StarCopies[n]) n++; return n; }
        public static int NextStar(int copies) { foreach (int n in StarCopies) if (n > copies) return n; return 0; }
        public const int StarSwift = 1, StarSpecial = 2, StarTalent = 3, StarMastery = 4, StarLegend = 5;
        public const float SwiftBoost = 0.1f, LegendBoost = 0.5f;
        /// <summary>Приёмом становится каждый такой удар, с четвёртой звездой на один чаще.</summary>
        public const int SpecialEvery = 4;
        /// <summary>Насколько широк веер картечи: косинус половины угла, это 35 градусов в каждую сторону.</summary>
        public const float ScatterCos = 0.819f;
        /// <summary>Четыре места открывают боссы и задания, пятое даёт VIP.</summary>
        public const int MaxSlots = 5;
        /// <summary>Сундуки с героями: один герой или сразу пять, вместе дешевле.</summary>
        public const int ChestPrice = 30, ChestMany = 5, ChestManyPrice = 125, ElitePrice = 90, EliteManyPrice = 390;
        /// <summary>После этого босса лавка продаёт сундуки элиты.</summary>
        public const string EliteBoss = "frost";
        public static int ChestCost(Chest kind, bool many) { return kind == Chest.Elite ? (many ? EliteManyPrice : ElitePrice) : many ? ChestManyPrice : ChestPrice; }

        /// <summary>Последний босс карты: победа над ним зажигает портал в следующий круг.</summary>
        public const string LastBoss = "necro";
        /// <summary>Ядовитая лужа Царя-скорпиона: радиус и урон за каждые полсекунды в долях от удара босса.</summary>
        public const float VenomRadius = 2.6f, VenomShare = 0.22f;

        // ---------- Люди горы ----------
        /// <summary>Горшок с огнём: сколько летит, радиус круга, радиус пламени на земле и урон за каждые полсекунды в долях от удара.</summary>
        public const float PotFlight = 0.95f, PotRadius = 1.5f, FlameRadius = 1.25f, FlameShare = 0.3f;
        /// <summary>Удар молотом в землю: предупреждение, радиус и сила в долях от обычного удара.</summary>
        public const float QuakeWarn = 1.05f, QuakeRadius = 2.7f, QuakeShare = 1.8f;

        // ---------- Огненная гора ----------
        /// <summary>Дыхание дракона: сколько секунд виден конус до огня, сколько длится огонь, половина угла в градусах, как часто жжёт и какую долю удара снимает.</summary>
        public const float BreathWarn = 1.15f, BreathTime = 1.2f, BreathHalf = 27, BreathEvery = 0.3f, BreathShare = 0.5f;
        /// <summary>Огненный дождь: за сколько секунд виден круг, его радиус, пауза между снарядами и сила в долях от удара.</summary>
        public const float RainWarn = 1.3f, RainRadius = 1.9f, RainStep = 0.42f, RainShare = 1.1f;
        /// <summary>Гейзер: период, предупреждение, радиус, урон отряду и доля здоровья, которую теряют рассерженные враги (боссов не трогает).</summary>
        public const float VentEvery = 7.5f, VentWarn = 1.4f, VentRadius = 1.8f, VentDamage = 420, VentShare = 0.3f;
        /// <summary>Горение от таланта: сколько секунд длится и как часто жжёт.</summary>
        public const float BurnTime = 3, BurnEvery = 0.5f;

        // ---------- Ярость боссов ----------
        // Доля здоровья, с которой босс приходит в ярость, записана у него самого в таблице врагов (FuryAt), сам приём там же (Move).
        /// <summary>Сколько босс рычит и пауза между его большими ударами в ярости. До ярости пауза 6,5 секунды.</summary>
        public const float RoarTime = 1.5f, FurySlam = 5.2f;
        /// <summary>Разбег Шатуна: предупреждение, длина, половина ширины, скорость и сила в долях от удара.</summary>
        public const float RushWarn = 1.05f, RushLength = 9.5f, RushHalf = 1.35f, RushSpeed = 14f, RushShare = 2f;
        /// <summary>Сколько босс оглушён, если врезался, и во сколько раз сильнее его тогда ранят.</summary>
        public const float StunTime = 3f, StunHurt = 1.5f;
        /// <summary>Трещины Голема: предупреждение, длина, половина ширины и сила в долях от удара.</summary>
        public const float CrackWarn = 1.3f, CrackLength = 9f, CrackHalf = 0.75f, CrackShare = 1.7f;
        /// <summary>Ледяное кольцо Хозяина Стужи: предупреждение, радиус безопасной середины и внешний, сила, сколько секунд отряд потом скован и какая скорость ему остаётся.</summary>
        public const float RingWarn = 1.5f, RingInner = 3.3f, RingOuter = 7.6f, RingShare = 1.8f, ChillTime = 2.5f, ChillPace = 0.6f;
        /// <summary>Царь-скорпион под песком: сколько зарывается, сколько и с какой скоростью ползёт, предупреждение, радиус и сила удара снизу.</summary>
        public const float DiveTime = 0.8f, DigTime = 1.3f, DigSpeed = 7f, EmergeWarn = 0.95f, EmergeRadius = 2.7f, EmergeShare = 2.2f;

        // ---------- Старый погост ----------
        /// <summary>Кого поднимает некромант, сколько их бывает сразу и какую долю ран они принимают за него.</summary>
        public const string ThrallId = "thrall";
        public const int ThrallMost = 6;
        public const float ThrallGuard = 0.5f;
        /// <summary>Подъём: за сколько некромант тает, сколько его нет и как далеко от середины арены он выходит.</summary>
        public const float FadeTime = 0.7f, LurkTime = 0.8f, LurkFar = 6f;
        /// <summary>Могила, из которой встаёт мертвец: предупреждение, радиус, сила в долях от удара и расстояние от отряда.</summary>
        public const float GraveWarn = 1.4f, GraveRadius = 1.25f, GraveShare = 0.8f, GraveFar = 2.8f;
        /// <summary>Руки из-под земли: предупреждение, сколько кругов в дорожке, шаг и радиус, сила в долях от удара, сколько секунд отряд потом скован, угол между дорожками в ярости и длина приёма.</summary>
        public const float GraspWarn = 1f, GraspStep = 1.6f, GraspRadius = 1.15f, GraspShare = 1.1f, GraspHold = 1.6f, GraspFan = 34, GraspTime = 2.1f;
        public const int GraspCount = 6;
        /// <summary>Заклинание Мары: как далеко перескакивает душа, сколько силы остаётся после прыжка и какую долю здоровья отряда она возвращает.</summary>
        public const float LeapReach = 4.5f, LeapFade = 0.85f, LeapHeal = 0.025f;

        // ---------- Круги ----------
        // После победы над последним боссом загорается портал. За ним тот же путь, но враги сильнее, а награды больше.
        // Круг 0 — первое прохождение, его числа записаны в таблице врагов как есть, поправленные на темп (см. Pace).

        public static float CircleHp(EnemyDef e, int circle) { return circle == 0 ? e.Hp : Round(Pace.CircleHp(e, circle)); }
        /// <summary>Урон меряется по земле: гейзер на Огненной горе жжёт так же, как бьют её звери.</summary>
        public static float CircleDamage(float damage, int land, int circle) { return circle == 0 || damage <= 0 ? damage : Round(Pace.CircleDamage(damage, land, circle)); }
        /// <summary>Во сколько раз больше награда за победу и урон самих героев.</summary>
        public static float CircleReward(int circle) { return circle == 0 ? 1 : 34 * (float)Math.Pow(15, circle - 1); }
        /// <summary>Прибавка за победу. Во втором круге отряд приходит в лес уже сильным, поэтому первые земли дают больше, чем просто в столько раз.</summary>
        public static float CircleAmount(EnemyDef e, int circle) { return CircleAmount(e, false, circle); }
        /// <summary>spare: враг даёт здоровье вместо своей характеристики, потому что она набрана до потолка.</summary>
        public static float CircleAmount(EnemyDef e, bool spare, int circle) { return !spare && Steady(e.Stat) ? e.Amount : (spare ? e.InHealth : e.Amount) * CircleReward(circle) * (circle == 0 ? 1 : Pace.CircleLift[e.Land]); }

        /// <summary>Оставляет две значащие цифры, чтобы числа над врагами читались легко.</summary>
        internal static float Neat(float v)
        {
            if (v < 100) return (float)Math.Round(v);
            return Round(v);
        }

        static float Round(float v)
        {
            float step = (float)Math.Pow(10, Math.Max(0, Math.Floor(Math.Log10(Math.Max(1, v))) - 1));
            return (float)Math.Round(v / step) * step;
        }

        // ---------- Наборы силы в лавке ----------
        /// <summary>Малый, средний и большой набор: цена и во сколько раз больше малого. Малый раз в день бесплатный.</summary>
        public static readonly int[] KitPrice = { 20, 80, 220 };
        public static readonly float[] KitTimes = { 1, 4.5f, 13 };
        /// <summary>Что продаётся наборами и в каком порядке стоит на полке.</summary>
        public static readonly Stat[] KitStats = { Stat.Melee, Stat.Ranged, Stat.Magic, Stat.Hp, Stat.Regen };
        // Малый набор по числу открытых ворот: чем дальше отряд, тем больше прибавка. Сила не зависит от уже купленного, поэтому наборы не разгоняют друг друга
        static readonly float[] kitHp = { 15, 45, 250, 700, 1700, 4000 }, kitAttack = { 4, 9, 25, 60, 140, 330 }, kitRegen = { 1, 1.5f, 3, 5, 9, 16 };

        public static float Kit(Stat s, int size, int gates, int circle)
        {
            float[] row = s == Stat.Hp ? kitHp : s == Stat.Regen ? kitRegen : kitAttack;
            float k = row[Math.Min(gates, row.Length - 1)];
            // Во втором и следующих кругах отряд заходит в лес уже окрепшим
            if (circle > 0) k = Math.Max(k, row[row.Length - 1] * 0.045f);
            k *= KitTimes[size] * CircleReward(circle);
            return k < 10 ? (float)Math.Ceiling(k * 2) / 2 : Round(k);
        }

        // ---------- Питомцы ----------
        public const int PetMaxLevel = 20, PetFeedPrice = 10, PetFeedXp = 15, PetBossXp = 10;
        /// <summary>Сколько опыта нужно, чтобы с уровня level перейти на следующий. Победа над врагом даёт 1, над боссом PetBossXp.</summary>
        public static int PetNeed(int level) { return 4 + 4 * level; }
        /// <summary>На сколько растёт урон питомца за уровень.</summary>
        public const float PetDamageStep = 0.03f;
        /// <summary>Сколько здоровья возвращает жар-птица, когда спасает отряд.</summary>
        public const float PhoenixHp = 0.5f;

        /// <summary>Как и герои, питомцы открываются победой над боссом. Жар-птицу даёт VIP, как мифического питомца в игре-образце.</summary>
        public static readonly PetDef[] Pets =
        {
            new PetDef { Id = "cub", Name = "Топтыжка", Title = "Медвежонок", Boss = "bear", Type = DamageType.Melee, Share = 0.45f, Cooldown = 1.3f, Skill = PetSkill.Health, Value = 0.12f, Step = 0.01f },
            new PetDef { Id = "stone", Name = "Камушек", Title = "Каменный малыш", Boss = "golem", Type = DamageType.Melee, Share = 0.4f, Cooldown = 1.4f, Skill = PetSkill.Shield, Value = 6, Step = -0.15f },
            new PetDef { Id = "pup", Name = "Снежок", Title = "Снежный волчонок", Boss = "frost", Type = DamageType.Melee, Share = 0.35f, Cooldown = 0.9f, Skill = PetSkill.Finder, Value = 1, Step = 0.2f, Every = 12 },
            new PetDef { Id = "fawn", Name = "Лунник", Title = "Лунный оленёнок", Boss = "bear", Circle = 1, Type = DamageType.Magic, Share = 0.45f, Cooldown = 1.4f, Range = 5.5f, Shoots = true, Skill = PetSkill.Healer, Value = 0.06f, Step = 0.003f, Every = 10 },
            new PetDef { Id = "owl", Name = "Угу", Title = "Совёнок", Boss = "frost", Circle = 1, Type = DamageType.Ranged, Share = 0.5f, Cooldown = 1.1f, Flies = true, Skill = PetSkill.Power, Value = 0.1f, Step = 0.01f },
            new PetDef { Id = "drake", Name = "Уголёк", Title = "Дракончик", Boss = "dragon", Type = DamageType.Magic, Share = 0.6f, Cooldown = 1.3f, Range = 5.5f, Shoots = true, Flies = true, Skill = PetSkill.Power, Value = 0.14f, Step = 0.012f },
            new PetDef { Id = "mosol", Name = "Мосол", Title = "Костяной щенок", Boss = "necro", Type = DamageType.Melee, Share = 0.6f, Cooldown = 0.9f, Skill = PetSkill.Digger, Value = 2, Step = 0.25f, Every = 10 },
            new PetDef { Id = "fire", Name = "Жар-птица", Title = "Мифический питомец", Vip = 7, Type = DamageType.Magic, Share = 0.8f, Cooldown = 1.3f, Range = 6f, Shoots = true, Flies = true, Skill = PetSkill.Phoenix, Value = 0.12f, Step = 0.01f, Every = 180 },
        };

        // ---------- Мощь Титана ----------
        /// <summary>Сколько самоцветов нужно алтарю, как в игре-образце.</summary>
        public const int GemCount = 7;
        /// <summary>Самоцветы по порядку номеров.</summary>
        static readonly string[] gemNames = { "Алый", "Рыжий", "Солнечный", "Зелёный", "Небесный", "Синий", "Лиловый" };
        public static string[] GemNames { get { return Lang.T(gemNames); } }
        /// <summary>Круг алтаря: радиус и сколько секунд встаёт на место каждый самоцвет, а в конце просыпается Титан.</summary>
        public const float AltarRadius = 2.5f, AltarStep = 0.4f, AltarWake = 1.3f;
        /// <summary>Сколько побед заряжают превращение и какую долю даёт босс.</summary>
        public const int RageWins = 25, TitanMaxLevel = 10;
        public const float RageBoss = 0.4f;
        /// <summary>Сколько длится превращение и насколько дольше с каждым уровнем.</summary>
        public const float TitanTime = 10, TitanTimeStep = 1;
        /// <summary>Удар Титана в долях от удара лучшего героя и прибавка за уровень.</summary>
        public const float TitanBlow = 2.5f, TitanBlowStep = 0.4f;
        /// <summary>Какую долю урона держит каменная кожа и сколько здоровья возвращает превращение.</summary>
        public const float TitanGuard = 0.6f, TitanHeal = 0.3f;
        public const float TitanCooldown = 0.8f, TitanRange = 2.4f, TitanHitRadius = 2f, TitanSlamRadius = 3.4f, TitanBirth = 4.5f;
        /// <summary>Каждый такой по счёту удар Титан наносит обеими руками.</summary>
        public const int TitanSlamEvery = 3;

        /// <summary>Хранитель самоцвета по номеру от 0.</summary>
        public static EnemyDef Guard(int gem) { foreach (var e in Enemies) if (e.Gem == gem + 1) return e; return null; }

        // ---------- Снаряжение ----------
        public const int GearMaxLevel = 10;
        /// <summary>Цена сундука мастера и сколько кристаллов возвращает лишняя копия вещи, которая уже выросла до конца.</summary>
        public const int GearPrice = 40, GearSpare = 15;
        /// <summary>Вес вещи в сундуке по редкости.</summary>
        public static readonly float[] GearWeight = { 40, 26, 12, 5, 3, 2 };
        /// <summary>Сундуки на карте: с какого расстояния и за сколько секунд открываются, сколько в них кристаллов.</summary>
        public const float CacheRadius = 1.9f, CacheTime = 1.2f;
        public const int CacheCrystals = 10;
        /// <summary>Вещи из первых двух сундуков леса.</summary>
        public static readonly string[] CacheFirst = { "cap", "boards" };

        public static readonly GearDef[] Gear =
        {
            new GearDef { Id = "sword", Name = "Походный клинок", Slot = GearSlot.Weapon, Rarity = Rarity.Common, Start = true, Value = 0.08f, Step = 0.012f },
            new GearDef { Id = "cleaver", Name = "Медвежий тесак", Boss = "bear", Trophy = true, Slot = GearSlot.Weapon, Rarity = Rarity.Uncommon, Value = 0.12f, Step = 0.015f, Trait = GearTrait.Keen, TraitValue = 0.05f, TraitStep = 0.005f },
            new GearDef { Id = "icicle", Name = "Ледяной клинок", Boss = "frost", Slot = GearSlot.Weapon, Rarity = Rarity.Rare, Value = 0.18f, Step = 0.02f, Trait = GearTrait.Frost, TraitValue = 0.2f, TraitStep = 0.015f },
            new GearDef { Id = "sun", Name = "Солнечный ятаган", Boss = "king", Trophy = true, Slot = GearSlot.Weapon, Rarity = Rarity.Epic, Value = 0.25f, Step = 0.025f, Trait = GearTrait.Thirst, TraitValue = 0.03f, TraitStep = 0.003f },
            new GearDef { Id = "fang", Name = "Клык Огнекрыла", Boss = "dragon", Trophy = true, Slot = GearSlot.Weapon, Rarity = Rarity.Mythic, Value = 0.35f, Step = 0.03f, Trait = GearTrait.Blaze, TraitValue = 0.3f, TraitStep = 0.03f },
            new GearDef { Id = "sickle", Name = "Серп Морока", Boss = "necro", Slot = GearSlot.Weapon, Rarity = Rarity.Cursed, Value = 0.45f, Step = 0.035f, Trait = GearTrait.Avenge, TraitValue = 0.6f, TraitStep = 0.05f },

            new GearDef { Id = "cap", Name = "Кожаный шлем", Slot = GearSlot.Helmet, Rarity = Rarity.Common, Value = 0.08f, Step = 0.012f },
            new GearDef { Id = "bearhood", Name = "Медвежья шапка", Boss = "bear", Slot = GearSlot.Helmet, Rarity = Rarity.Uncommon, Value = 0.12f, Step = 0.015f, Trait = GearTrait.Regen, TraitValue = 0.2f, TraitStep = 0.03f },
            new GearDef { Id = "icecrown", Name = "Венец Стужи", Boss = "frost", Trophy = true, Slot = GearSlot.Helmet, Rarity = Rarity.Rare, Value = 0.18f, Step = 0.02f, Trait = GearTrait.Luck, TraitValue = 0.08f, TraitStep = 0.008f },
            new GearDef { Id = "sandcrown", Name = "Корона песков", Boss = "king", Slot = GearSlot.Helmet, Rarity = Rarity.Epic, Value = 0.25f, Step = 0.025f, Trait = GearTrait.Fury, TraitValue = 0.2f, TraitStep = 0.02f },
            new GearDef { Id = "wyrmhelm", Name = "Шлем Огнекрыла", Boss = "dragon", Slot = GearSlot.Helmet, Rarity = Rarity.Mythic, Value = 0.35f, Step = 0.03f, Trait = GearTrait.Roar, TraitValue = 2, TraitStep = 0.15f },
            new GearDef { Id = "hornskull", Name = "Череп Морока", Boss = "necro", Trophy = true, Slot = GearSlot.Helmet, Rarity = Rarity.Cursed, Value = 0.45f, Step = 0.035f, Trait = GearTrait.Hex, TraitValue = 0.25f, TraitStep = 0.02f },

            new GearDef { Id = "boards", Name = "Дощатый щит", Slot = GearSlot.Shield, Rarity = Rarity.Common, Value = 0.05f, Step = 0.006f },
            new GearDef { Id = "slab", Name = "Каменный щит", Boss = "golem", Trophy = true, Slot = GearSlot.Shield, Rarity = Rarity.Uncommon, Value = 0.08f, Step = 0.008f, Trait = GearTrait.Block, TraitValue = 12, TraitStep = -0.5f },
            new GearDef { Id = "shell", Name = "Шипастый панцирь", Boss = "frost", Slot = GearSlot.Shield, Rarity = Rarity.Rare, Value = 0.11f, Step = 0.01f, Trait = GearTrait.Thorns, TraitValue = 0.3f, TraitStep = 0.04f },
            new GearDef { Id = "mirror", Name = "Зеркало песков", Boss = "king", Slot = GearSlot.Shield, Rarity = Rarity.Epic, Value = 0.15f, Step = 0.012f, Trait = GearTrait.Mirror, TraitValue = 0.2f, TraitStep = 0.02f },
            new GearDef { Id = "scales", Name = "Чешуя Огнекрыла", Boss = "dragon", Slot = GearSlot.Shield, Rarity = Rarity.Mythic, Value = 0.19f, Step = 0.014f, Trait = GearTrait.Ward, TraitValue = 0.35f, TraitStep = 0.025f },
            new GearDef { Id = "tomb", Name = "Надгробный щит", Boss = "necro", Slot = GearSlot.Shield, Rarity = Rarity.Cursed, Value = 0.23f, Step = 0.016f, Trait = GearTrait.Grasp, TraitValue = 9, TraitStep = -0.4f },
        };

        /// <summary>Наборы по порядку редкости.</summary>
        public static readonly GearSet[] Sets =
        {
            new GearSet { Name = "Набор путника", Help = "Отряд бегает на 6% быстрее" },
            new GearSet { Name = "Набор охотника", Help = "Раненых врагов отряд бьёт на 25% сильнее" },
            new GearSet { Name = "Набор стужи", Help = "Сильный удар замораживает врага на секунду" },
            new GearSet { Name = "Набор песков", Help = "После победы отряд 4 секунды бьёт на 20% чаще" },
            new GearSet { Name = "Набор дракона", Help = "В бою каждые 7 секунд вокруг отряда вспыхивает огонь" },
            new GearSet { Name = "Набор погоста", Help = "Каждый третий павший враг встаёт и бьётся за отряд" },
        };
        /// <summary>Путник: прибавка к бегу. Охотник: прибавка к урону и с какой доли здоровья враг считается раненым.</summary>
        public const float SetRun = 0.06f, SetFinish = 0.25f, SetFinishAt = 0.4f;
        /// <summary>Стужа: сколько секунд враг стоит во льду. Пески: насколько чаще удары и сколько это длится.</summary>
        public const float SetFreeze = 1, SetHaste = 0.2f, SetHasteTime = 4;
        /// <summary>Дракон: как часто и как далеко бьёт огонь, доля от лучшего удара отряда.</summary>
        public const float SetWaveEvery = 7, SetWaveRadius = 4.4f, SetWaveHit = 1.2f;
        /// <summary>Рёв шлема: с какой доли здоровья, как часто и как далеко. Босса он только замедляет.</summary>
        public const float RoarBelow = 0.5f, RoarEvery = 30, RoarRadius = 6, RoarSlow = 0.5f;
        /// <summary>Череп из павшего врага: как далеко ищет соседа.</summary>
        public const float AvengeReach = 6;
        /// <summary>Проклятие шлема: как часто, как далеко и сколько секунд держится.</summary>
        public const float HexEvery = 7, HexReach = 7.5f, HexTime = 5;
        /// <summary>Руки надгробного щита: как далеко хватают, сколько секунд держат и доля от лучшего удара отряда. Босса они только замедляют.</summary>
        public const float GraspReach = 3.4f, GraspStun = 1.4f, GraspHit = 0.6f, GraspSlow = 0.4f;
        /// <summary>Погост: каждый какой павший встаёт за отряд, сколько их бывает сразу, сколько секунд они служат, как часто и как сильно бьют в долях от лучшего удара.</summary>
        public const int ServantEvery = 3, ServantMost = 4;
        public const float ServantTime = 16, ServantCooldown = 1.1f, ServantHit = 0.45f;

        public static GearDef GearItem(string id) { foreach (var g in Gear) if (g.Id == id) return g; throw new KeyNotFoundException(id); }

        // ---------- VIP ----------
        /// <summary>Кристаллов в ежедневном сундуке без прибавки.</summary>
        public const int DailyCrystals = 20;

        /// <summary>Уровни VIP от 0 до 10.</summary>
        public static readonly VipDef[] Vips =
        {
            new VipDef(),
            new VipDef { Points = 20, Luck = 0.05f, ChestLevel = 1 },
            new VipDef { Points = 80, Luck = 0.10f, ChestLevel = 2, DailyBoost = 0.25f },
            new VipDef { Points = 200, Luck = 0.15f, ChestLevel = 3, DailyBoost = 0.5f },
            new VipDef { Points = 350, Luck = 0.20f, ChestLevel = 4, DailyBoost = 0.75f, Slots = 1 },
            new VipDef { Points = 600, Luck = 0.125f, Times = 3, ChestLevel = 5, DailyBoost = 1f, Slots = 1 },
            new VipDef { Points = 1000, Luck = 0.15f, Times = 3, ChestLevel = 6, DailyBoost = 1f, Slots = 1 },
            new VipDef { Points = 1500, Luck = 0.175f, Times = 3, ChestLevel = 7, DailyBoost = 1f, Slots = 1, DailyHeroes = 2 },
            new VipDef { Points = 2500, Luck = 0.13f, Times = 4, ChestLevel = 8, DailyBoost = 1.5f, Slots = 1, DailyHeroes = 2 },
            new VipDef { Points = 5000, Luck = 0.15f, Times = 4, ChestLevel = 9, DailyBoost = 2f, Slots = 1, DailyHeroes = 2 },
            new VipDef { Points = 8000, Luck = 0.17f, Times = 4, ChestLevel = 10, DailyBoost = 2.5f, Slots = 1, DailyHeroes = 2 },
        };

        /// <summary>С какого уровня VIP открыт ежедневный сундук.</summary>
        public const int DailyVip = 1;

        /// <summary>Цены здесь примерные: после подключения магазина игрок видит цену из него, в своей валюте.</summary>
        public static readonly PackDef[] Packs =
        {
            new PackDef { Id = "crystals_1", Crystals = 100, Vip = 20, Price = "$1.99", Cost = 1.99f },
            new PackDef { Id = "crystals_2", Crystals = 250, Vip = 50, Price = "$4.99", Cost = 4.99f },
            new PackDef { Id = "crystals_3", Crystals = 600, Vip = 100, Price = "$9.99", Cost = 9.99f },
            new PackDef { Id = "crystals_4", Crystals = 1250, Vip = 200, Price = "$19.99", Cost = 19.99f },
            new PackDef { Id = "crystals_5", Crystals = 3300, Vip = 500, Price = "$49.99", Cost = 49.99f },
            new PackDef { Id = "crystals_6", Crystals = 7000, Vip = 1000, Price = "$99.99", Cost = 99.99f },
        };

        public static readonly HeroDef[] Heroes =
        {
            new HeroDef { Id = "iskra", Name = "Искра", Title = "Клинки", Type = DamageType.Melee, Rarity = Rarity.Common, Damage = 9, Cooldown = 0.8f, Range = 1.7f, ChestWeight = 40, Talent = Talent.Heart, TalentName = "Сердце отряда", TalentValue = 0.12f, Special = "Каждый 4-й удар бьёт всех вокруг", Crown = Crown.Whirl, CrownName = "Огненный вихрь", CrownText = "Кружится с горящими клинками и бьёт всех вокруг" },
            // Открывает Шатун
            new HeroDef { Id = "lisa", Name = "Лиса", Title = "Лук", Boss = "bear", Type = DamageType.Ranged, Rarity = Rarity.Common, Damage = 16, Cooldown = 0.95f, Range = 6f, ChestWeight = 34, Talent = Talent.Eye, TalentName = "Меткий глаз", TalentValue = 0.06f, Special = "Каждый 4-й выстрел — веер из трёх стрел", Crown = Crown.Arrows, CrownName = "Ливень стрел", CrownText = "Стрелы сыплются с неба на цель и всех рядом" },
            new HeroDef { Id = "veresk", Name = "Вереск", Title = "Посох", Boss = "bear", Type = DamageType.Magic, Rarity = Rarity.Uncommon, Damage = 28, Cooldown = 1.4f, Range = 5.5f, ChestWeight = 22, Talent = Talent.Grove, TalentName = "Живой лес", TalentValue = 0.35f, Special = "Каждое 4-е заклинание лечит отряд", Crown = Crown.Roots, CrownName = "Хватка леса", CrownText = "Корни держат врагов, отряд лечится на 20%" },
            // Открывает Голем карьера
            new HeroDef { Id = "grom", Name = "Гром", Title = "Молот", Boss = "golem", Type = DamageType.Melee, Rarity = Rarity.Uncommon, Damage = 75, Cooldown = 1.35f, Range = 1.9f, ChestWeight = 20, Talent = Talent.Rock, TalentName = "Каменная кожа", TalentValue = 0.1f, Special = "Каждый 4-й удар бьёт всех вокруг", Crown = Crown.Quake, CrownName = "Раскат грома", CrownText = "Прыжок и удар молотом, все вокруг оглушены" },
            new HeroDef { Id = "klyk", Name = "Клык", Title = "Арбалет", Boss = "golem", Type = DamageType.Ranged, Rarity = Rarity.Rare, Damage = 95, Cooldown = 1.7f, Range = 7f, ChestWeight = 8, Talent = Talent.Hunter, TalentName = "Охотник на великанов", TalentValue = 0.2f, Special = "Каждый 4-й выстрел — веер из трёх болтов", Crown = Crown.Bolt, CrownName = "Сквозной болт", CrownText = "Тяжёлый болт пробивает всех на своём пути" },
            // Открывает Хозяин Стужи
            new HeroDef { Id = "sever", Name = "Север", Title = "Лёд", Boss = "frost", Type = DamageType.Magic, Rarity = Rarity.Rare, Damage = 160, Cooldown = 1.5f, Range = 5.5f, ChestWeight = 8, Talent = Talent.Cold, TalentName = "Дыхание Стужи", TalentValue = 0.2f, Special = "Каждое 4-е заклинание лечит отряд", Crown = Crown.Blizzard, CrownName = "Снежная буря", CrownText = "Буря бьёт врагов, а под конец они замерзают" },
            new HeroDef { Id = "yara", Name = "Яра", Title = "Копьё", Boss = "frost", Type = DamageType.Melee, Rarity = Rarity.Rare, Damage = 230, Cooldown = 1.15f, Range = 2.6f, ChestWeight = 8, Pierce = 5.5f, Talent = Talent.Wind, TalentName = "Степной ветер", TalentValue = 0.08f, Special = "Каждый 4-й выпад пронзает всех на линии", Crown = Crown.Spears, CrownName = "Веер копий", CrownText = "Копья бьют во все стороны двумя волнами" },
            // Открывает Царь-скорпион
            new HeroDef { Id = "vikhr", Name = "Вихрь", Title = "Чакрамы", Boss = "king", Type = DamageType.Ranged, Rarity = Rarity.Epic, Damage = 420, Cooldown = 1.25f, Range = 6.5f, ChestWeight = 4, Talent = Talent.Fortune, TalentName = "Удача странника", TalentValue = 0.12f, Special = "Каждый 4-й бросок: три чакрама сразу", Crown = Crown.Orbit, CrownName = "Кольцо чакрамов", CrownText = "Чакрамы кружат вокруг него и режут всех рядом" },
            new HeroDef { Id = "zola", Name = "Зола", Title = "Огонь", Boss = "king", Type = DamageType.Magic, Rarity = Rarity.Epic, Damage = 560, Cooldown = 1.45f, Range = 5.8f, ChestWeight = 4, Blast = 2.6f, Talent = Talent.Burn, TalentName = "Жар углей", TalentValue = 0.9f, Special = "Каждое 4-е заклинание взрывается и бьёт всех рядом с целью", Crown = Crown.Meteor, CrownName = "Падающая звезда", CrownText = "С неба падает горящая глыба, враги горят" },
            // Открывает дракон
            new HeroDef { Id = "bulat", Name = "Булат", Title = "Двуручный меч", Boss = "dragon", Type = DamageType.Melee, Rarity = Rarity.Epic, Damage = 1300, Cooldown = 1.3f, Range = 2.1f, ChestWeight = 3, Sweep = 1.8f, Talent = Talent.Breaker, TalentName = "Драконоборец", TalentValue = 0.25f, Special = "Каждый 4-й удар бьёт всех вокруг почти вдвое сильнее", Crown = Crown.Cleave, CrownName = "Огненный след", CrownText = "Волна огня с меча проходит врагов насквозь" },
            // Открывает некромант
            new HeroDef { Id = "mara", Name = "Мара", Title = "Коса душ", Boss = "necro", Type = DamageType.Magic, Rarity = Rarity.Epic, Damage = 2300, Cooldown = 1.5f, Range = 5.8f, ChestWeight = 3, Leaps = 3, Talent = Talent.Reaper, TalentName = "Последний вздох", TalentValue = 0.12f, Special = "Каждое 4-е заклинание скачет по трём врагам и лечит отряд", Crown = Crown.Harvest, CrownName = "Большая жатва", CrownText = "Рвёт души вокруг: слабые гибнут, отряд лечится" },
            // Открывает дракон. Последний в списке: порядок героев хранят сохранения и листки заказов
            new HeroDef { Id = "voron", Name = "Ворон", Title = "Мушкет", Boss = "dragon", Type = DamageType.Ranged, Rarity = Rarity.Epic, Damage = 1800, Cooldown = 1.9f, Range = 7.5f, ChestWeight = 3, Sweep = 1.8f, Scatter = 6.5f, Flight = 25, Talent = Talent.Ambush, TalentName = "Засада", TalentValue = 0.3f, Special = "Каждый 4-й выстрел: картечь бьёт всех перед ним", Crown = Crown.Flock, CrownName = "Воронья стая", CrownText = "Вороны падают с неба и клюют самых крепких" },
        };

        public static readonly EnemyDef[] Enemies = Pace.Apply(new[]
        {
            // Рыжий лес
            new EnemyDef { Id = "rabbit", Name = "Кролик", Body = Body.Rabbit, Hp = 20, Speed = 2.2f, Radius = 0.35f, Respawn = 20, PerDay = 6, Stat = Stat.Hp, Amount = 2 },
            new EnemyDef { Id = "sheep", Name = "Овца", Body = Body.Sheep, Hp = 48, Speed = 1.4f, Respawn = 25, PerDay = 5, Stat = Stat.Hp, Amount = 5 },
            new EnemyDef { Id = "grouse", Name = "Глухарь", Body = Body.Bird, Hp = 56, Speed = 1.8f, Radius = 0.35f, Respawn = 30, PerDay = 5, Stat = Stat.Melee, Amount = 1 },
            new EnemyDef { Id = "hedgehog", Name = "Ёж", Body = Body.Hedgehog, Hp = 90, Damage = 4, Cooldown = 1.5f, Range = 0.9f, Speed = 1.7f, Radius = 0.4f, Respawn = 40, PerDay = 2, Stat = Stat.Armor, Amount = 0.5f },
            new EnemyDef { Id = "boar", Name = "Кабан", Body = Body.Boar, Hp = 80, Damage = 5, Aggro = 3.2f, Speed = 3f, Respawn = 35, PerDay = 4, Stat = Stat.Regen, Amount = 0.5f },
            new EnemyDef { Id = "deer", Name = "Олень", Body = Body.Deer, Hp = 130, Speed = 2.4f, Respawn = 60, PerDay = 3, Stat = Stat.Speed, Amount = 0.069f, InHealth = 6 },
            new EnemyDef { Id = "wolf", Name = "Волк", Body = Body.Wolf, Hp = 150, Damage = 9, Cooldown = 1.1f, Aggro = 4.5f, Speed = 3.6f, Respawn = 40, PerDay = 4, Stat = Stat.Melee, Amount = 2 },
            new EnemyDef { Id = "cage_iskra", Name = "Клетка", Body = Body.Cage, Hp = 170, Radius = 0.8f, Respawn = 90, PerDay = 2, Hero = "iskra" },
            new EnemyDef { Id = "cage_lisa", Name = "Клетка", Body = Body.Cage, Hp = 450, Radius = 0.8f, Respawn = 120, PerDay = 1, Hero = "lisa" },
            new EnemyDef { Id = "cage_veresk", Name = "Клетка", Body = Body.Cage, Hp = 380, Radius = 0.8f, Respawn = 120, PerDay = 1, Hero = "veresk" },
            new EnemyDef { Id = "bear", Name = "Шатун", Of = "Шатуна", Body = Body.Bear, Boss = true, Scale = 1.15f, Gate = 1, Slots = 2, Hp = 1500, Damage = 22, Cooldown = 1.9f, Range = 2f, Radius = 1.1f, Aggro = 5.5f, Speed = 2.7f, Move = BossMove.Rush, Respawn = 240, PerDay = 1, Stat = Stat.Hp, Amount = 60, Crystals = 30 },

            // Старая каменоломня
            new EnemyDef { Id = "goat", Land = 1, Name = "Горный козёл", Body = Body.Goat, Hp = 420, Speed = 2.2f, Respawn = 35, PerDay = 5, Stat = Stat.Hp, Amount = 18 },
            new EnemyDef { Id = "imp", Land = 1, Name = "Пепельник", Body = Body.Imp, Hp = 520, Damage = 19, Cooldown = 1.2f, Aggro = 4.5f, Speed = 3.3f, Respawn = 40, PerDay = 4, VsRanged = 1.5f, Stat = Stat.Melee, Amount = 4 },
            new EnemyDef { Id = "imp_archer", Land = 1, Name = "Пепельный стрелок", Body = Body.ImpArcher, Hp = 400, Damage = 16, Cooldown = 1.8f, Range = 5f, Aggro = 6f, Speed = 2.8f, Shoots = true, Respawn = 45, PerDay = 4, VsMelee = 1.5f, Hits = DamageType.Ranged, Stat = Stat.Ranged, Amount = 4 },
            new EnemyDef { Id = "beetle", Land = 1, Name = "Каменный жук", Body = Body.Beetle, Hp = 700, Damage = 24, Cooldown = 1.6f, Aggro = 3.2f, Speed = 2.2f, Radius = 0.6f, Respawn = 50, PerDay = 3, VsMelee = 0.5f, VsRanged = 0.5f, VsMagic = 2f, Stat = Stat.Armor, Amount = 1 },
            new EnemyDef { Id = "turtle", Land = 1, Name = "Каменная черепаха", Body = Body.Turtle, Hp = 900, Damage = 15, Cooldown = 1.8f, Speed = 1.2f, Radius = 0.65f, Respawn = 50, PerDay = 3, VsRanged = 0.5f, VsMelee = 1.5f, Stat = Stat.Cover, Amount = 1 },
            new EnemyDef { Id = "cage_lisa2", Land = 1, Name = "Клетка", Body = Body.Cage, Hp = 1100, Radius = 0.8f, Respawn = 150, PerDay = 2, Hero = "lisa" },
            new EnemyDef { Id = "cage_grom", Land = 1, Name = "Клетка", Body = Body.Cage, Hp = 1800, Radius = 0.8f, Respawn = 180, PerDay = 1, Hero = "grom" },
            new EnemyDef { Id = "cage_klyk", Land = 1, Name = "Клетка", Body = Body.Cage, Hp = 2200, Radius = 0.8f, Respawn = 180, PerDay = 1, Hero = "klyk" },
            new EnemyDef { Id = "golem", Land = 1, Name = "Голем карьера", Of = "Голема", Body = Body.Golem, Boss = true, Scale = 1.3f, Gate = 2, Slots = 4, Hp = 11000, Damage = 48, Cooldown = 2.1f, Range = 2.3f, Radius = 1.3f, Aggro = 6f, Speed = 2.4f, Move = BossMove.Cracks, Respawn = 300, PerDay = 1, VsMelee = 0.5f, VsMagic = 1.5f, Stat = Stat.Hp, Amount = 200, Crystals = 45 },

            // Снежный перевал
            new EnemyDef { Id = "ram", Land = 2, Name = "Снежный баран", Body = Body.Goat, Hp = 1500, Speed = 2.2f, Scale = 1.15f, Respawn = 40, PerDay = 5, Stat = Stat.Hp, Amount = 40 },
            new EnemyDef { Id = "snowwolf", Land = 2, Name = "Снежный волк", Body = Body.Wolf, Hp = 1700, Damage = 42, Cooldown = 1f, Aggro = 5f, Speed = 4f, Scale = 1.15f, Respawn = 45, PerDay = 4, VsMagic = 0.5f, VsMelee = 1.5f, Stat = Stat.Melee, Amount = 9 },
            new EnemyDef { Id = "spirit", Land = 2, Name = "Дух метели", Body = Body.Spirit, Hp = 1400, Damage = 38, Cooldown = 1.7f, Range = 5.5f, Aggro = 6.5f, Speed = 2.8f, Shoots = true, Respawn = 50, PerDay = 4, VsMagic = 0.5f, VsRanged = 1.5f, Hits = DamageType.Magic, Stat = Stat.Magic, Amount = 9 },
            new EnemyDef { Id = "snowowl", Land = 2, Name = "Полярная сова", Body = Body.Owl, Hp = 1300, Damage = 36, Cooldown = 1.2f, Range = 1.2f, Aggro = 4.5f, Speed = 3.8f, Radius = 0.45f, Respawn = 50, PerDay = 3, VsMelee = 0.5f, VsRanged = 1.5f, Stat = Stat.Ward, Amount = 2 },
            new EnemyDef { Id = "yeti", Land = 2, Name = "Йети", Body = Body.Yeti, Hp = 3600, Damage = 70, Cooldown = 1.7f, Range = 1.6f, Radius = 0.8f, Aggro = 4.5f, Speed = 2.8f, Respawn = 60, PerDay = 2, VsRanged = 0.5f, VsMagic = 1.5f, Stat = Stat.Hp, Amount = 70 },
            new EnemyDef { Id = "cage_veresk2", Land = 2, Name = "Клетка", Body = Body.Cage, Hp = 3800, Radius = 0.8f, Respawn = 180, PerDay = 2, Hero = "veresk" },
            new EnemyDef { Id = "cage_sever", Land = 2, Name = "Клетка", Body = Body.Cage, Hp = 6000, Radius = 0.8f, Respawn = 240, PerDay = 1, Hero = "sever" },
            new EnemyDef { Id = "frost", Land = 2, Name = "Хозяин Стужи", Of = "Хозяина Стужи", Body = Body.FrostLord, Boss = true, Scale = 1.45f, Gate = 3, Hp = 60000, Damage = 120, Cooldown = 2f, Range = 2.6f, Radius = 1.4f, Aggro = 7f, Speed = 2.8f, Move = BossMove.Ring, Respawn = 600, PerDay = 1, VsMagic = 0.5f, SlamHits = DamageType.Magic, Stat = Stat.Hp, Amount = 1000, Crystals = 100 },

            // Знойные пески
            new EnemyDef { Id = "camel", Land = 3, Name = "Верблюд", Body = Body.Camel, Hp = 4200, Speed = 2f, Radius = 0.7f, Respawn = 45, PerDay = 5, Stat = Stat.Hp, Amount = 110 },
            new EnemyDef { Id = "varan", Land = 3, Name = "Песчаный варан", Body = Body.Lizard, Hp = 5200, Damage = 130, Cooldown = 1.1f, Range = 1.3f, Radius = 0.65f, Aggro = 5f, Speed = 3.8f, Respawn = 50, PerDay = 4, VsMelee = 1.5f, VsMagic = 0.5f, Stat = Stat.Melee, Amount = 24 },
            new EnemyDef { Id = "scorpion", Land = 3, Name = "Скорпион", Body = Body.Scorpion, Hp = 4600, Damage = 150, Cooldown = 1.5f, Range = 1.4f, Radius = 0.7f, Aggro = 3.8f, Speed = 2.8f, Respawn = 60, PerDay = 3, VsMelee = 0.5f, VsRanged = 0.5f, VsMagic = 2f, Stat = Stat.Armor, Amount = 3 },
            new EnemyDef { Id = "sandturtle", Land = 3, Name = "Песчаный панцирник", Body = Body.Turtle, Hp = 6000, Damage = 120, Cooldown = 1.8f, Range = 1.3f, Speed = 1.4f, Radius = 0.75f, Respawn = 60, PerDay = 3, VsRanged = 0.5f, VsMelee = 1.5f, Stat = Stat.Cover, Amount = 3 },
            new EnemyDef { Id = "cactusman", Land = 3, Name = "Кактусник", Body = Body.Cactus, Hp = 4000, Damage = 60, Cooldown = 1.9f, Range = 5f, Aggro = 6f, Speed = 2.4f, Shoots = true, Volley = 3, Respawn = 55, PerDay = 4, VsMelee = 1.5f, VsRanged = 0.5f, Hits = DamageType.Ranged, Stat = Stat.Ranged, Amount = 24 },
            new EnemyDef { Id = "djinn", Land = 3, Name = "Джинн", Body = Body.Djinn, Hp = 4800, Damage = 125, Cooldown = 1.7f, Range = 5.5f, Aggro = 6.5f, Speed = 3f, Shoots = true, Respawn = 60, PerDay = 4, VsMagic = 0.5f, VsRanged = 1.5f, Hits = DamageType.Magic, Stat = Stat.Magic, Amount = 24 },
            new EnemyDef { Id = "sandowl", Land = 3, Name = "Пустынный сыч", Body = Body.Owl, Hp = 4200, Damage = 120, Cooldown = 1.2f, Range = 1.2f, Aggro = 4.5f, Speed = 3.9f, Radius = 0.45f, Respawn = 60, PerDay = 3, VsMelee = 0.5f, VsRanged = 1.5f, Stat = Stat.Ward, Amount = 3 },
            new EnemyDef { Id = "tomb", Land = 3, Name = "Страж гробницы", Body = Body.Mummy, Hp = 12000, Damage = 220, Cooldown = 1.6f, Range = 1.7f, Radius = 0.7f, Aggro = 4.5f, Speed = 2.6f, Respawn = 75, PerDay = 2, VsRanged = 0.5f, VsMagic = 1.5f, Stat = Stat.Edge, Amount = 0.01f, InHealth = 190 },
            new EnemyDef { Id = "cage_yara", Land = 3, Name = "Клетка", Body = Body.Cage, Hp = 14000, Radius = 0.8f, Respawn = 240, PerDay = 2, Hero = "yara" },
            new EnemyDef { Id = "cage_klyk2", Land = 3, Name = "Клетка", Body = Body.Cage, Hp = 12000, Radius = 0.8f, Respawn = 240, PerDay = 2, Hero = "klyk" },
            new EnemyDef { Id = "cage_sever2", Land = 3, Name = "Клетка", Body = Body.Cage, Hp = 16000, Radius = 0.8f, Respawn = 240, PerDay = 1, Hero = "sever" },
            new EnemyDef { Id = "cage_vikhr", Land = 3, Name = "Клетка", Body = Body.Cage, Hp = 22000, Radius = 0.8f, Respawn = 300, PerDay = 1, Hero = "vikhr" },
            new EnemyDef { Id = "king", Land = 3, Name = "Царь-скорпион", Of = "Царя-скорпиона", Body = Body.King, Boss = true, Gate = 4, Hp = 170000, Damage = 330, Cooldown = 1.9f, Range = 2.8f, Radius = 1.6f, Aggro = 7.5f, Speed = 2.9f, Venom = 7f, Move = BossMove.Burrow, Respawn = 600, PerDay = 1, VsRanged = 0.5f, VsMagic = 1.5f, SlamHits = DamageType.Magic, Stat = Stat.Hp, Amount = 2500, Crystals = 150 },

            // Огненная гора
            new EnemyDef { Id = "ashgoat", Land = 4, Name = "Пепельный тур", Body = Body.Goat, Hp = 12500, Speed = 2.3f, Radius = 0.6f, Scale = 1.1f, Respawn = 50, PerDay = 5, Stat = Stat.Hp, Amount = 270 },
            new EnemyDef { Id = "hound", Land = 4, Name = "Угольный пёс", Body = Body.Hound, Hp = 15000, Damage = 330, Cooldown = 1f, Range = 1.3f, Radius = 0.6f, Aggro = 5.2f, Speed = 4.2f, Respawn = 55, PerDay = 4, VsMelee = 1.5f, VsRanged = 0.5f, Stat = Stat.Melee, Amount = 58 },
            new EnemyDef { Id = "salamander", Land = 4, Name = "Саламандра", Body = Body.Salamander, Hp = 12500, Damage = 290, Cooldown = 1.7f, Range = 5f, Radius = 0.65f, Aggro = 6f, Speed = 2.8f, Shoots = true, Respawn = 60, PerDay = 4, VsMagic = 1.5f, VsRanged = 0.5f, Hits = DamageType.Ranged, Stat = Stat.Ranged, Amount = 58 },
            new EnemyDef { Id = "cinder", Land = 4, Name = "Огневик", Body = Body.Cinder, Hp = 13500, Damage = 300, Cooldown = 1.6f, Range = 5.5f, Aggro = 6.5f, Speed = 3f, Shoots = true, Respawn = 60, PerDay = 4, VsMagic = 0.5f, VsRanged = 1.5f, Hits = DamageType.Magic, Stat = Stat.Magic, Amount = 58 },
            new EnemyDef { Id = "lavabeetle", Land = 4, Name = "Лавовый жук", Body = Body.Beetle, Hp = 14000, Damage = 380, Cooldown = 1.5f, Range = 1.3f, Radius = 0.7f, Scale = 1.1f, Aggro = 3.8f, Speed = 2.6f, Respawn = 65, PerDay = 3, VsMelee = 0.5f, VsRanged = 0.5f, VsMagic = 2f, Stat = Stat.Armor, Amount = 7 },
            new EnemyDef { Id = "lavaturtle", Land = 4, Name = "Лавовый панцирник", Body = Body.Turtle, Hp = 18000, Damage = 310, Cooldown = 1.8f, Range = 1.3f, Speed = 1.4f, Radius = 0.8f, Respawn = 65, PerDay = 3, VsRanged = 0.5f, VsMelee = 1.5f, Stat = Stat.Cover, Amount = 7 },
            new EnemyDef { Id = "ashowl", Land = 4, Name = "Пепельная неясыть", Body = Body.Owl, Hp = 12000, Damage = 300, Cooldown = 1.2f, Range = 1.2f, Aggro = 4.5f, Speed = 4f, Radius = 0.45f, Respawn = 65, PerDay = 3, VsMelee = 0.5f, VsRanged = 1.5f, Stat = Stat.Ward, Amount = 7 },
            new EnemyDef { Id = "stoker", Land = 4, Name = "Горновой", Body = Body.Stoker, Hp = 30000, Damage = 500, Cooldown = 1.7f, Range = 1.8f, Radius = 0.9f, Scale = 1.28f, Aggro = 4.5f, Speed = 2.6f, Respawn = 80, PerDay = 2, VsRanged = 0.5f, VsMagic = 1.5f, Stat = Stat.Hp, Amount = 480 },
            new EnemyDef { Id = "cage_yara2", Land = 4, Name = "Клетка", Body = Body.Cage, Hp = 36000, Radius = 0.8f, Respawn = 240, PerDay = 2, Hero = "yara" },
            new EnemyDef { Id = "cage_vikhr2", Land = 4, Name = "Клетка", Body = Body.Cage, Hp = 48000, Radius = 0.8f, Respawn = 300, PerDay = 1, Hero = "vikhr" },
            new EnemyDef { Id = "cage_zola", Land = 4, Name = "Клетка", Body = Body.Cage, Hp = 42000, Radius = 0.8f, Respawn = 300, PerDay = 2, Hero = "zola" },
            new EnemyDef { Id = "cage_bulat", Land = 4, Name = "Клетка", Body = Body.Cage, Hp = 70000, Radius = 0.8f, Respawn = 300, PerDay = 1, Hero = "bulat" },
            new EnemyDef { Id = "dragon", Land = 4, Name = "Огнекрыл", Of = "Огнекрыла", Body = Body.Dragon, Boss = true, Gate = 5, Hp = 480000, Damage = 780, Cooldown = 2f, Range = 3.2f, Radius = 1.9f, Aggro = 8f, Speed = 3f, Breath = 7.5f, Rain = 8, FuryAt = 0.65f, Respawn = 600, PerDay = 1, VsMagic = 0.5f, VsRanged = 1.5f, SlamHits = DamageType.Magic, Stat = Stat.Hp, Amount = 6500, Crystals = 200 },

            // Старый погост
            new EnemyDef { Id = "paledeer", Land = 5, Name = "Бледный олень", Body = Body.Deer, Hp = 42000, Speed = 2.6f, Radius = 0.6f, Scale = 1.1f, Respawn = 55, PerDay = 5, Stat = Stat.Hp, Amount = 650 },
            new EnemyDef { Id = "skeleton", Land = 5, Name = "Скелет", Body = Body.Skeleton, Hp = 50000, Damage = 880, Cooldown = 1.15f, Range = 1.3f, Radius = 0.5f, Aggro = 5f, Speed = 3.6f, Respawn = 60, PerDay = 4, VsMelee = 1.5f, VsRanged = 0.5f, Stat = Stat.Melee, Amount = 140 },
            new EnemyDef { Id = "bonearcher", Land = 5, Name = "Костяной лучник", Body = Body.BoneArcher, Hp = 40000, Damage = 760, Cooldown = 1.8f, Range = 5.6f, Aggro = 6.2f, Speed = 2.8f, Shoots = true, Respawn = 65, PerDay = 4, VsMagic = 1.5f, VsRanged = 0.5f, Hits = DamageType.Ranged, Stat = Stat.Ranged, Amount = 140 },
            new EnemyDef { Id = "ghost", Land = 5, Name = "Плакальщица", Body = Body.Ghost, Hp = 43000, Damage = 790, Cooldown = 1.7f, Range = 5.4f, Aggro = 6f, Speed = 3f, Shoots = true, Respawn = 65, PerDay = 4, VsRanged = 1.5f, VsMelee = 0.5f, Hits = DamageType.Magic, Stat = Stat.Magic, Amount = 140 },
            new EnemyDef { Id = "gravebeetle", Land = 5, Name = "Жук-могильщик", Body = Body.Beetle, Hp = 45000, Damage = 1000, Cooldown = 1.5f, Range = 1.3f, Radius = 0.7f, Scale = 1.1f, Aggro = 3.8f, Speed = 2.7f, Respawn = 70, PerDay = 3, VsMelee = 0.5f, VsRanged = 0.5f, VsMagic = 2f, Stat = Stat.Armor, Amount = 16 },
            new EnemyDef { Id = "boneturtle", Land = 5, Name = "Костяная черепаха", Body = Body.Turtle, Hp = 58000, Damage = 820, Cooldown = 1.8f, Range = 1.3f, Speed = 1.4f, Radius = 0.8f, Respawn = 70, PerDay = 3, VsRanged = 0.5f, VsMelee = 1.5f, Stat = Stat.Cover, Amount = 16 },
            new EnemyDef { Id = "graveowl", Land = 5, Name = "Могильный сыч", Body = Body.Owl, Hp = 39000, Damage = 790, Cooldown = 1.2f, Range = 1.2f, Aggro = 4.5f, Speed = 4f, Radius = 0.45f, Respawn = 70, PerDay = 3, VsMelee = 0.5f, VsRanged = 1.5f, Stat = Stat.Ward, Amount = 16 },
            new EnemyDef { Id = "butcher", Land = 5, Name = "Мясник", Body = Body.Butcher, Hp = 160000, Damage = 1800, Cooldown = 1.8f, Range = 1.8f, Radius = 0.9f, Scale = 1.3f, Aggro = 4.8f, Speed = 2.7f, Quake = 3, Respawn = 90, PerDay = 2, VsMelee = 0.5f, VsRanged = 1.5f, Stat = Stat.Edge, Amount = 0.02f, InHealth = 1150 },
            new EnemyDef { Id = "cage_zola2", Land = 5, Name = "Клетка", Body = Body.Cage, Hp = 110000, Radius = 0.8f, Respawn = 240, PerDay = 2, Hero = "zola" },
            new EnemyDef { Id = "cage_bulat2", Land = 5, Name = "Клетка", Body = Body.Cage, Hp = 150000, Radius = 0.8f, Respawn = 300, PerDay = 1, Hero = "bulat" },
            new EnemyDef { Id = "cage_voron", Land = 5, Name = "Клетка", Body = Body.Cage, Hp = 180000, Radius = 0.8f, Respawn = 300, PerDay = 1, Hero = "voron" },
            new EnemyDef { Id = "cage_mara", Land = 5, Name = "Клетка", Body = Body.Cage, Hp = 220000, Radius = 0.8f, Respawn = 300, PerDay = 1, Hero = "mara" },
            new EnemyDef { Id = "necro", Land = 5, Name = "Морок", Of = "Морока", Body = Body.Necro, Boss = true, Scale = 1.9f, Hp = 1400000, Damage = 1600, Cooldown = 1.9f, Range = 6.2f, Radius = 0.9f, Aggro = 8f, Speed = 2.6f, Shoots = true, Volley = 3, Move = BossMove.Raise, Thralls = 3, FuryAt = 0.6f, Respawn = 600, PerDay = 1, VsMelee = 1.5f, VsMagic = 0.5f, Hits = DamageType.Magic, SlamHits = DamageType.Magic, Stat = Stat.Hp, Amount = 16000, Crystals = 250 },
            // Поднятые мертвецы: их нет на карте, они встают из могил только в бою с некромантом
            new EnemyDef { Id = "thrall", Land = 5, Name = "Поднятый мертвец", Body = Body.Skeleton, Hp = 32000, Damage = 500, Cooldown = 1.3f, Range = 1.3f, Radius = 0.45f, Aggro = 12f, Speed = 3.2f, PerDay = 1, VsMelee = 1.5f },

            // VIP-зоны: золотая роща в каменоломне и сокровищница на перевале
            new EnemyDef { Id = "gold_goat", Land = 1, Name = "Золотой козёл", Body = Body.Goat, Vip = 2, Hp = 900, Speed = 2.2f, Respawn = 60, PerDay = 3, Stat = Stat.Hp, Amount = 45, Crystals = 2 },
            new EnemyDef { Id = "gold_boar", Land = 1, Name = "Золотой кабан", Body = Body.Boar, Vip = 2, Hp = 1100, Damage = 22, Aggro = 3.2f, Speed = 3f, Scale = 1.15f, Respawn = 75, PerDay = 3, Stat = Stat.Melee, Amount = 8, Crystals = 3 },
            new EnemyDef { Id = "gold_grouse", Land = 1, Name = "Золотой глухарь", Body = Body.Bird, Vip = 2, Hp = 800, Speed = 1.8f, Radius = 0.35f, Scale = 1.15f, Respawn = 75, PerDay = 3, Stat = Stat.Ranged, Amount = 8, Crystals = 3 },
            new EnemyDef { Id = "gold_deer", Land = 1, Name = "Золотой олень", Body = Body.Deer, Vip = 2, Hp = 1000, Speed = 2.4f, Respawn = 75, PerDay = 3, Stat = Stat.Magic, Amount = 8, Crystals = 3 },
            new EnemyDef { Id = "gold_ram", Land = 2, Name = "Золотой баран", Body = Body.Goat, Vip = 6, Hp = 4000, Speed = 2.2f, Scale = 1.15f, Respawn = 75, PerDay = 3, Stat = Stat.Hp, Amount = 120, Crystals = 5 },
            new EnemyDef { Id = "gold_yeti", Land = 2, Name = "Золотой йети", Body = Body.Yeti, Vip = 6, Hp = 9000, Damage = 85, Cooldown = 1.7f, Range = 1.6f, Radius = 0.8f, Aggro = 3.5f, Speed = 2.8f, Respawn = 120, PerDay = 2, VsRanged = 0.5f, VsMagic = 1.5f, Stat = Stat.Melee, Amount = 25, Crystals = 8 },
            new EnemyDef { Id = "gold_spirit", Land = 2, Name = "Золотой дух", Body = Body.Spirit, Vip = 6, Hp = 5000, Damage = 45, Cooldown = 1.7f, Range = 5.5f, Aggro = 5f, Speed = 2.8f, Shoots = true, Respawn = 120, PerDay = 2, VsMagic = 0.5f, VsRanged = 1.5f, Hits = DamageType.Magic, Stat = Stat.Magic, Amount = 25, Crystals = 8 },

            // Хранители самоцветов Титана: вожаки обычных зверей. Самоцвет отдают один раз за круг
            new EnemyDef { Id = "guard_deer", Name = "Благородный олень", Body = Body.Deer, Gem = 1, Hp = 420, Speed = 2.4f, Radius = 0.65f, Scale = 1.3f, Respawn = 240, PerDay = 1, Stat = Stat.Speed, Amount = 0.184f, InHealth = 15 },
            new EnemyDef { Id = "guard_boar", Name = "Старый секач", Body = Body.Boar, Gem = 2, Hp = 480, Damage = 10, Aggro = 3.2f, Speed = 3.1f, Radius = 0.7f, Scale = 1.5f, Respawn = 240, PerDay = 1, Stat = Stat.Regen, Amount = 2 },
            new EnemyDef { Id = "guard_hedgehog", Name = "Ёж-ворчун", Body = Body.Hedgehog, Gem = 3, Hp = 540, Damage = 9, Cooldown = 1.4f, Range = 1f, Speed = 1.9f, Radius = 0.65f, Scale = 1.6f, Respawn = 240, PerDay = 1, Stat = Stat.Armor, Amount = 1.5f },
            new EnemyDef { Id = "guard_wolf", Name = "Вожак стаи", Body = Body.Wolf, Gem = 4, Hp = 780, Damage = 15, Cooldown = 1.1f, Aggro = 4.5f, Speed = 3.8f, Radius = 0.7f, Scale = 1.4f, Respawn = 240, PerDay = 1, Stat = Stat.Melee, Amount = 8 },
            new EnemyDef { Id = "guard_imp", Land = 1, Name = "Атаман пепельников", Body = Body.Imp, Gem = 5, Hp = 2400, Damage = 30, Cooldown = 1.2f, Range = 1.3f, Aggro = 4.5f, Speed = 3.4f, Radius = 0.7f, Scale = 1.35f, Respawn = 240, PerDay = 1, VsRanged = 1.5f, Stat = Stat.Melee, Amount = 14 },
            new EnemyDef { Id = "guard_imp_archer", Land = 1, Name = "Зоркий стрелок", Body = Body.ImpArcher, Gem = 6, Hp = 2000, Damage = 24, Cooldown = 1.7f, Range = 5.5f, Aggro = 6f, Speed = 2.9f, Radius = 0.65f, Scale = 1.3f, Shoots = true, Volley = 2, Respawn = 240, PerDay = 1, VsMelee = 1.5f, Hits = DamageType.Ranged, Stat = Stat.Ranged, Amount = 14 },
            new EnemyDef { Id = "guard_beetle", Land = 1, Name = "Жук-броненосец", Body = Body.Beetle, Gem = 7, Hp = 2800, Damage = 36, Cooldown = 1.6f, Range = 1.3f, Aggro = 3.4f, Speed = 2.3f, Radius = 0.85f, Scale = 1.45f, Respawn = 240, PerDay = 1, VsMelee = 0.5f, VsRanged = 0.5f, VsMagic = 2f, Stat = Stat.Armor, Amount = 3 },

            // Добыча. Рубить её не опасно, снова вырастает через 4–6 минут. Расставлена в Growths.cs, модели ищутся по Id
            new EnemyDef { Id = "fir", Name = "Молодая ель", Body = Body.Growth, Hp = 60, Radius = 0.45f, Respawn = 90, PerDay = 4, VsMelee = 1.5f, VsRanged = 0.5f, Stat = Stat.Hp, Amount = 6 },
            new EnemyDef { Id = "copper", Land = 1, Name = "Медная жила", Body = Body.Growth, Hp = 420, Radius = 0.6f, Respawn = 90, PerDay = 4, VsMelee = 1.5f, VsRanged = 0.5f, Stat = Stat.Armor, Amount = 0.5f },
            new EnemyDef { Id = "rime", Land = 2, Name = "Ледяная друза", Body = Body.Growth, Hp = 1700, Radius = 0.55f, Respawn = 90, PerDay = 4, VsMagic = 1.5f, VsRanged = 0.5f, Stat = Stat.Magic, Amount = 6 },
            new EnemyDef { Id = "bloom", Land = 3, Name = "Цветущий кактус", Body = Body.Growth, Hp = 4600, Radius = 0.5f, Respawn = 90, PerDay = 3, VsMelee = 1.5f, VsRanged = 0.5f, Stat = Stat.Regen, Amount = 3 },
            new EnemyDef { Id = "glass", Land = 4, Name = "Глыба обсидиана", Body = Body.Growth, Hp = 13500, Radius = 0.6f, Respawn = 90, PerDay = 3, VsMelee = 1.5f, VsMagic = 0.5f, Stat = Stat.Ranged, Amount = 40 },
            new EnemyDef { Id = "shroom", Land = 5, Name = "Гриб-светляк", Body = Body.Growth, Hp = 44000, Radius = 0.55f, Respawn = 90, PerDay = 3, VsMelee = 1.5f, VsRanged = 0.5f, Stat = Stat.Regen, Amount = 20 },

            // Лагеря лихих людей. Кто где живёт, записано в Dens. Дерутся все сразу, поэтому поодиночке они не сильнее местных зверей
            new EnemyDef { Id = "bandit", Name = "Разбойник", Body = Body.Bandit, Den = 1, Hp = 210, Damage = 10, Cooldown = 1.2f, Aggro = 4.5f, Speed = 3.3f, Respawn = 75, PerDay = 3, VsRanged = 1.5f, Stat = Stat.Melee, Amount = 3 },
            new EnemyDef { Id = "robber", Name = "Лесной стрелок", Body = Body.Robber, Den = 1, Hp = 150, Damage = 8, Cooldown = 1.9f, Range = 5f, Aggro = 5f, Speed = 2.8f, Shoots = true, Respawn = 75, PerDay = 3, VsMelee = 1.5f, Hits = DamageType.Ranged, Stat = Stat.Cover, Amount = 0.5f },
            new EnemyDef { Id = "chief", Name = "Атаман Кривой Глаз", Body = Body.Chief, Den = 1, Hp = 900, Damage = 18, Cooldown = 1.6f, Range = 1.5f, Radius = 0.65f, Scale = 1.15f, Aggro = 4.5f, Speed = 2.9f, Respawn = 240, PerDay = 1, VsMagic = 1.5f, Stat = Stat.Crit, Amount = 0.02f, InHealth = 45, Crystals = 3 },
            new EnemyDef { Id = "cutthroat", Land = 1, Name = "Головорез", Body = Body.Bandit, Den = 1, Hp = 680, Damage = 22, Cooldown = 1.1f, Aggro = 4.5f, Speed = 3.5f, Scale = 1.08f, Respawn = 80, PerDay = 3, VsRanged = 1.5f, Stat = Stat.Melee, Amount = 5 },
            new EnemyDef { Id = "bowman", Land = 1, Name = "Арбалетчик", Body = Body.Bowman, Den = 1, Hp = 520, Damage = 24, Cooldown = 2.2f, Range = 5.8f, Aggro = 6f, Speed = 2.6f, Shoots = true, Respawn = 80, PerDay = 3, VsMelee = 1.5f, Hits = DamageType.Ranged, Stat = Stat.Ranged, Amount = 5 },
            new EnemyDef { Id = "brute", Land = 1, Name = "Громила", Body = Body.Brute, Den = 1, Hp = 1700, Damage = 42, Cooldown = 1.9f, Range = 1.6f, Radius = 0.8f, Scale = 1.28f, Aggro = 4.5f, Speed = 2.6f, Respawn = 100, PerDay = 2, VsMelee = 0.5f, VsMagic = 1.5f, Stat = Stat.Edge, Amount = 0.02f, InHealth = 50 },
            new EnemyDef { Id = "raider", Land = 2, Name = "Северный налётчик", Body = Body.Raider, Den = 1, Hp = 2500, Damage = 52, Cooldown = 1.3f, Range = 1.3f, Radius = 0.6f, Aggro = 5f, Speed = 3.3f, Respawn = 90, PerDay = 3, VsRanged = 0.5f, VsMagic = 1.5f, Stat = Stat.Cover, Amount = 2 },
            new EnemyDef { Id = "hunter", Land = 2, Name = "Ледяной стрелок", Body = Body.Hunter, Den = 1, Hp = 1400, Damage = 40, Cooldown = 1.9f, Range = 5.8f, Aggro = 6f, Speed = 2.9f, Shoots = true, Respawn = 90, PerDay = 3, VsMelee = 1.5f, Hits = DamageType.Ranged, Stat = Stat.Crit, Amount = 0.003f, InHealth = 45 },
            new EnemyDef { Id = "goblin", Land = 3, Name = "Гоблин", Body = Body.Goblin, Den = 1, Hp = 3800, Damage = 95, Cooldown = 0.9f, Radius = 0.42f, Aggro = 5f, Speed = 4.3f, Respawn = 90, PerDay = 4, VsMagic = 1.5f, Stat = Stat.Regen, Amount = 4 },
            new EnemyDef { Id = "rider", Land = 3, Name = "Наездник на варане", Body = Body.Rider, Den = 1, Hp = 10500, Damage = 190, Cooldown = 1.4f, Range = 1.8f, Radius = 0.85f, Aggro = 5.5f, Speed = 4.2f, Respawn = 120, PerDay = 2, VsRanged = 1.5f, VsMelee = 0.5f, Stat = Stat.Crit, Amount = 0.01f, InHealth = 200 },
            // Скачет по открытым пескам, в лагере не живёт. Круги проложены в Roamers.cs
            new EnemyDef { Id = "courser", Land = 3, Name = "Наездник на гиене", Body = Body.Rider, Hp = 8800, Damage = 165, Cooldown = 1.1f, Range = 1.7f, Radius = 0.8f, Aggro = 6.5f, Speed = 4.8f, Respawn = 100, PerDay = 3, VsRanged = 1.5f, VsMagic = 0.5f, Stat = Stat.Speed, Amount = 0.07f, InHealth = 190 },
            // Люди Огненной горы. Метатель бьёт по земле с предупреждением, кузнец каждым третьим ударом тоже
            new EnemyDef { Id = "zealot", Land = 4, Name = "Огнепоклонник", Body = Body.Zealot, Den = 1, Hp = 9500, Damage = 230, Cooldown = 1.1f, Range = 1.2f, Aggro = 5f, Speed = 3.7f, Respawn = 100, PerDay = 3, VsRanged = 1.5f, VsMagic = 0.5f, Stat = Stat.Magic, Amount = 52 },
            new EnemyDef { Id = "pyro", Land = 4, Name = "Метатель огня", Body = Body.Pyro, Den = 1, Hp = 7500, Damage = 270, Cooldown = 2.4f, Range = 6f, Aggro = 6.5f, Speed = 2.8f, Pots = 3.2f, Respawn = 100, PerDay = 3, VsMelee = 1.5f, VsMagic = 0.5f, Hits = DamageType.Magic, Stat = Stat.Ranged, Amount = 52 },
            new EnemyDef { Id = "smith", Land = 4, Name = "Кузнец пекла", Body = Body.Smith, Den = 1, Hp = 27000, Damage = 420, Cooldown = 1.7f, Range = 1.7f, Radius = 0.85f, Scale = 1.25f, Aggro = 5f, Speed = 2.7f, Quake = 3, Respawn = 150, PerDay = 2, VsMelee = 0.5f, VsMagic = 1.5f, Stat = Stat.Edge, Amount = 0.02f, InHealth = 450 },
            // Стража погоста
            new EnemyDef { Id = "graveguard", Land = 5, Name = "Страж склепа", Body = Body.GraveGuard, Den = 1, Hp = 36000, Damage = 650, Cooldown = 1.35f, Range = 1.5f, Radius = 0.6f, Scale = 1.14f, Aggro = 5f, Speed = 3f, Respawn = 110, PerDay = 3, VsRanged = 0.5f, VsMagic = 1.5f, Stat = Stat.Cover, Amount = 14 },
            new EnemyDef { Id = "bonemage", Land = 5, Name = "Костяной чародей", Body = Body.BoneMage, Den = 1, Hp = 25000, Damage = 680, Cooldown = 1.8f, Range = 5.8f, Aggro = 6.2f, Speed = 2.7f, Shoots = true, Respawn = 110, PerDay = 3, VsMelee = 1.5f, VsMagic = 0.5f, Hits = DamageType.Magic, Stat = Stat.Crit, Amount = 0.005f, InHealth = 900 },
            // Ватаги, которые нападают на посёлки, см. Raids.cs. Поодиночке слабы, опасны толпой. На карте не живут, поэтому без возрождений
            new EnemyDef { Id = "scamp", Land = 0, Name = "Оборванец", Body = Body.Bandit, Hp = 45, Damage = 2.5f, Cooldown = 1.5f, Aggro = 5.5f, Speed = 3.2f, Radius = 0.4f, Scale = 0.84f, VsRanged = 1.5f, Stat = Stat.Hp, Amount = 2 },
            new EnemyDef { Id = "scamplord", Land = 0, Name = "Вожак оборванцев", Body = Body.Bandit, Hp = 420, Damage = 9, Cooldown = 1.6f, Range = 1.5f, Radius = 0.6f, Aggro = 5.5f, Speed = 3.0f, Scale = 1.24f, VsMagic = 1.5f, Stat = Stat.Edge, Amount = 0.01f, InHealth = 30 },
            new EnemyDef { Id = "ashling", Land = 1, Name = "Пепельный бесёнок", Body = Body.Imp, Hp = 150, Damage = 6, Cooldown = 1.5f, Aggro = 5.5f, Speed = 3.2f, Radius = 0.4f, Scale = 0.84f, VsRanged = 1.5f, Stat = Stat.Hp, Amount = 8 },
            new EnemyDef { Id = "ashlord", Land = 1, Name = "Главарь бесенят", Body = Body.Imp, Hp = 1700, Damage = 26, Cooldown = 1.6f, Range = 1.5f, Radius = 0.6f, Aggro = 5.5f, Speed = 3.0f, Scale = 1.32f, VsRanged = 1.5f, Stat = Stat.Edge, Amount = 0.01f, InHealth = 70 },
            new EnemyDef { Id = "whelp", Land = 2, Name = "Юный налётчик", Body = Body.Raider, Hp = 550, Damage = 13, Cooldown = 1.5f, Aggro = 5.5f, Speed = 3.2f, Radius = 0.4f, Scale = 0.84f, VsMagic = 1.5f, Stat = Stat.Hp, Amount = 18 },
            new EnemyDef { Id = "whelplord", Land = 2, Name = "Вожак налётчиков", Body = Body.Raider, Hp = 4200, Damage = 60, Cooldown = 1.6f, Range = 1.5f, Radius = 0.6f, Aggro = 5.5f, Speed = 3.0f, Scale = 1.2f, VsMagic = 1.5f, Stat = Stat.Edge, Amount = 0.01f, InHealth = 150 },
            new EnemyDef { Id = "gremlin", Land = 3, Name = "Мелкий гоблин", Body = Body.Goblin, Hp = 1200, Damage = 28, Cooldown = 1.5f, Aggro = 5.5f, Speed = 3.8f, Radius = 0.4f, Scale = 0.84f, VsMagic = 1.5f, Stat = Stat.Hp, Amount = 45 },
            new EnemyDef { Id = "gremlord", Land = 3, Name = "Гоблинский хан", Body = Body.Rider, Hp = 10500, Damage = 150, Cooldown = 1.6f, Range = 1.9f, Radius = 0.85f, Aggro = 5.5f, Speed = 3.4f, Scale = 1.12f, VsRanged = 1.5f, Stat = Stat.Edge, Amount = 0.01f, InHealth = 330 },
            new EnemyDef { Id = "novice", Land = 4, Name = "Послушник огня", Body = Body.Zealot, Hp = 3800, Damage = 95, Cooldown = 1.5f, Aggro = 5.5f, Speed = 3.2f, Radius = 0.4f, Scale = 0.84f, VsRanged = 1.5f, Stat = Stat.Hp, Amount = 110 },
            new EnemyDef { Id = "novicelord", Land = 4, Name = "Старший жрец огня", Body = Body.Zealot, Hp = 25000, Damage = 350, Cooldown = 1.6f, Range = 1.5f, Radius = 0.6f, Aggro = 5.5f, Speed = 3.0f, Scale = 1.24f, VsRanged = 1.5f, Stat = Stat.Edge, Amount = 0.01f, InHealth = 800 },
            new EnemyDef { Id = "rattler", Land = 5, Name = "Гремучий скелет", Body = Body.Skeleton, Hp = 17000, Damage = 330, Cooldown = 1.5f, Aggro = 5.5f, Speed = 3.2f, Radius = 0.4f, Scale = 0.84f, VsMelee = 1.5f, Stat = Stat.Hp, Amount = 260 },
            new EnemyDef { Id = "rattlelord", Land = 5, Name = "Костяной воевода", Body = Body.GraveGuard, Hp = 80000, Damage = 950, Cooldown = 1.6f, Range = 1.5f, Radius = 0.6f, Aggro = 5.5f, Speed = 3.0f, Scale = 1.2f, VsMagic = 1.5f, Stat = Stat.Edge, Amount = 0.01f, InHealth = 1800 },
        });

        /// <summary>Лагеря стоят вокруг клеток с пленниками. Порядок записан в сохранениях, новые добавляются в конец.</summary>
        public static readonly DenDef[] Dens =
        {
            new DenDef { Name = "Логово Кривого Глаза", At = new V2(-19, 27), R = 6.4f, Crystals = 6, Home = PropKind.Tent, Men = new[] { "bandit", "bandit", "chief", "robber", "robber" } },
            new DenDef { Name = "Разбойничья застава", At = new V2(20.8f, 60.5f), R = 6.2f, Crystals = 6, Home = PropKind.Shack, Men = new[] { "cutthroat", "cutthroat", "brute", "bowman" } },
            new DenDef { Name = "Двор громил", At = new V2(-20.6f, 64), R = 6.4f, Crystals = 8, Home = PropKind.Shack, Men = new[] { "brute", "brute", "bowman", "bowman", "cutthroat" } },
            new DenDef { Name = "Северное стойбище", At = new V2(21.4f, 104), R = 6.4f, Crystals = 10, Home = PropKind.Yurt, Men = new[] { "raider", "raider", "hunter", "raider", "hunter" } },
            new DenDef { Name = "Юрты налётчиков", At = new V2(-20.6f, 111), R = 6f, Crystals = 10, Home = PropKind.Yurt, Men = new[] { "raider", "raider", "hunter", "hunter" } },
            new DenDef { Name = "Гоблинский базар", At = new V2(-21, 129.5f), R = 6.2f, Crystals = 12, Home = PropKind.Nomad, Men = new[] { "goblin", "goblin", "rider", "goblin", "goblin" } },
            new DenDef { Name = "Стоянка наездников", At = new V2(20.9f, 143.5f), R = 6.6f, Crystals = 12, Home = PropKind.Nomad, Men = new[] { "rider", "rider", "goblin", "goblin", "goblin" } },
            new DenDef { Name = "Круг огнепоклонников", At = new V2(22.5f, 173), R = 6.2f, Crystals = 14, Home = PropKind.Kiln, Men = new[] { "zealot", "zealot", "pyro", "zealot", "pyro" } },
            new DenDef { Name = "Литейный двор", At = new V2(-22, 194.5f), R = 6.2f, Crystals = 14, Home = PropKind.Kiln, Men = new[] { "zealot", "zealot", "smith", "pyro", "pyro" } },
            new DenDef { Name = "Кузня пекла", At = new V2(22.5f, 200.5f), R = 6.4f, Crystals = 16, Home = PropKind.Kiln, Men = new[] { "smith", "smith", "pyro", "zealot", "pyro", "zealot" } },
            new DenDef { Name = "Костяной двор", At = new V2(21.2f, 233.5f), R = 6.2f, Crystals = 18, Home = PropKind.Crypt, Men = new[] { "graveguard", "graveguard", "bonemage", "graveguard", "bonemage" } },
            new DenDef { Name = "Чёрный склеп", At = new V2(-21, 243.5f), R = 6.4f, Crystals = 20, Home = PropKind.Crypt, Men = new[] { "graveguard", "graveguard", "bonemage", "graveguard", "bonemage", "graveguard" } },
        };

        public static readonly QuestDef[] Quests =
        {
            new QuestDef { Title = "Первая охота", Text = "Победи зверей в лесу", Kind = QuestKind.KillAny, Count = 3, Crystals = 10 },
            new QuestDef { Title = "Второй клинок", Text = "Разбей клетку: копия усилит Искру", Kind = QuestKind.KillId, Target = "cage_iskra", Crystals = 10 },
            new QuestDef { Title = "Запас здоровья", Text = "Победи овец: каждая даёт здоровье", Kind = QuestKind.KillId, Target = "sheep", Count = 5, Crystals = 10 },
            new QuestDef { Title = "Второй очаг", Text = "Встань у кострища и разожги его", Kind = QuestKind.LightHearth, Target = "1", Crystals = 10 },
            new QuestDef { Title = "Волчья тропа", Text = "Победи волков", Kind = QuestKind.KillId, Target = "wolf", Count = 5, Crystals = 15 },
            new QuestDef { Title = "Хозяин леса", Text = "Одолей Шатуна у ворот", Kind = QuestKind.KillId, Target = "bear", Crystals = 20 },
            new QuestDef { Title = "Лучница", Text = "Замок снят: освободи Лису", Kind = QuestKind.KillId, Target = "cage_lisa", Crystals = 10 },
            new QuestDef { Title = "Травница", Text = "Замок снят: освободи Вереск", Kind = QuestKind.KillId, Target = "cage_veresk", Crystals = 10 },
            new QuestDef { Title = "Верный друг", Text = "Побеждай вместе с питомцем: он растёт", Kind = QuestKind.PetLevel, Count = 2, Crystals = 15 },
            new QuestDef { Title = "Огонь в карьере", Text = "Разожги очаг каменоломни", Kind = QuestKind.LightHearth, Target = "2", Crystals = 15, Slots = 3 },
            new QuestDef { Title = "Крепкий панцирь", Text = "Победи жуков, магия бьёт их вдвое", Kind = QuestKind.KillId, Target = "beetle", Count = 3, Crystals = 15 },
            new QuestDef { Title = "Каменное сердце", Text = "Одолей Голема карьера", Kind = QuestKind.KillId, Target = "golem", Crystals = 30 },
            new QuestDef { Title = "Пленный молот", Text = "Замок снят: освободи Грома", Kind = QuestKind.KillId, Target = "cage_grom", Crystals = 15 },
            new QuestDef { Title = "Меткий глаз", Text = "Замок снят: освободи Клыка", Kind = QuestKind.KillId, Target = "cage_klyk", Crystals = 15 },
            new QuestDef { Title = "Огонь на перевале", Text = "Разожги очаг в снегах", Kind = QuestKind.LightHearth, Target = "3", Crystals = 20 },
            new QuestDef { Title = "Хозяин Стужи", Text = "Верни тепло на перевал", Kind = QuestKind.KillId, Target = "frost", Crystals = 100 },
            new QuestDef { Title = "Пленник льда", Text = "Замок снят: освободи Севера", Kind = QuestKind.KillId, Target = "cage_sever", Crystals = 50 },
            new QuestDef { Title = "Огонь в песках", Text = "Разожги очаг за северными воротами", Kind = QuestKind.LightHearth, Target = "4", Crystals = 25 },
            new QuestDef { Title = "Копьё песков", Text = "Замок снят: освободи Яру", Kind = QuestKind.KillId, Target = "cage_yara", Crystals = 25 },
            new QuestDef { Title = "Жала под ногами", Text = "Победи скорпионов: каждый даёт броню", Kind = QuestKind.KillId, Target = "scorpion", Count = 4, Crystals = 25 },
            new QuestDef { Title = "Древняя стража", Text = "Победи стражей гробницы", Kind = QuestKind.KillId, Target = "tomb", Count = 2, Crystals = 30 },
            new QuestDef { Title = "Царь-скорпион", Text = "Одолей его и не стой в яде", Kind = QuestKind.KillId, Target = "king", Crystals = 150 },
            new QuestDef { Title = "Пленник песков", Text = "Замок снят: освободи Вихря", Kind = QuestKind.KillId, Target = "cage_vikhr", Crystals = 60 },
            new QuestDef { Title = "Огонь у кузницы", Text = "Разожги очаг за базальтовыми воротами", Kind = QuestKind.LightHearth, Target = "5", Crystals = 30 },
            new QuestDef { Title = "Пленница огня", Text = "Замок снят: освободи Золу", Kind = QuestKind.KillId, Target = "cage_zola", Crystals = 30 },
            new QuestDef { Title = "Псы у моста", Text = "Прогони угольных псов", Kind = QuestKind.KillId, Target = "hound", Count = 4, Crystals = 30 },
            new QuestDef { Title = "Погасший горн", Text = "Победи горновых за рекой лавы", Kind = QuestKind.KillId, Target = "stoker", Count = 2, Crystals = 40 },
            new QuestDef { Title = "Дракон", Text = "Одолей Огнекрыла, не стой в огне", Kind = QuestKind.KillId, Target = "dragon", Crystals = 200 },
            new QuestDef { Title = "Последний замок", Text = "Замок снят: освободи Булата", Kind = QuestKind.KillId, Target = "cage_bulat", Crystals = 80 },
            new QuestDef { Title = "Огонь на погосте", Text = "Разожги очаг за воротами дракона", Kind = QuestKind.LightHearth, Target = "6", Crystals = 35 },
            new QuestDef { Title = "Кости в тумане", Text = "Победи скелетов, клинок бьёт их сильнее", Kind = QuestKind.KillId, Target = "skeleton", Count = 5, Crystals = 35 },
            new QuestDef { Title = "Скотобойня", Text = "Победи мясников, берут их стрелы", Kind = QuestKind.KillId, Target = "butcher", Count = 2, Crystals = 45 },
            new QuestDef { Title = "Стрелок среди могил", Text = "Замок снят: освободи Ворона", Kind = QuestKind.KillId, Target = "cage_voron", Crystals = 60 },
            new QuestDef { Title = "Некромант", Text = "Одолей Морока, сперва бей его слуг", Kind = QuestKind.KillId, Target = "necro", Crystals = 250 },
            new QuestDef { Title = "Коса в клетке", Text = "Замок снят: освободи Мару", Kind = QuestKind.KillId, Target = "cage_mara", Crystals = 100 },
            new QuestDef { Title = "Портал", Text = "Войди в портал за кругом некроманта", Kind = QuestKind.EnterPortal },
        };

        /// <summary>Под каким номером встало задание про Ворона: в старых сохранениях задания после него сдвигаются на одно.</summary>
        public const int RavenQuest = 32;

        /// <summary>Задания второго и всех следующих кругов.</summary>
        public static readonly QuestDef[] CircleQuests =
        {
            new QuestDef { Title = "Знакомая тропа", Text = "Победи окрепших зверей", Kind = QuestKind.KillAny, Count = 12, Crystals = 15 },
            new QuestDef { Title = "Лесной очаг погас", Text = "Разожги его снова", Kind = QuestKind.LightHearth, Target = "1", Crystals = 15 },
            new QuestDef { Title = "Стая вернулась", Text = "Победи волков", Kind = QuestKind.KillId, Target = "wolf", Count = 6, Crystals = 20 },
            new QuestDef { Title = "Шатун проснулся", Text = "Одолей его ещё раз", Kind = QuestKind.KillId, Target = "bear", Crystals = 30 },
            new QuestDef { Title = "Огонь в карьере", Text = "Разожги очаг каменоломни", Kind = QuestKind.LightHearth, Target = "2", Crystals = 20 },
            new QuestDef { Title = "Панцирь крепче", Text = "Победи жуков, магия бьёт их вдвое", Kind = QuestKind.KillId, Target = "beetle", Count = 5, Crystals = 25 },
            new QuestDef { Title = "Голем собрался", Text = "Разбей Голема карьера", Kind = QuestKind.KillId, Target = "golem", Crystals = 45 },
            new QuestDef { Title = "Огонь на перевале", Text = "Разожги очаг в снегах", Kind = QuestKind.LightHearth, Target = "3", Crystals = 25 },
            new QuestDef { Title = "Стужа вернулась", Text = "Прогони её Хозяина", Kind = QuestKind.KillId, Target = "frost", Crystals = 120 },
            new QuestDef { Title = "Огонь в песках", Text = "Разожги очаг в пустыне", Kind = QuestKind.LightHearth, Target = "4", Crystals = 30 },
            new QuestDef { Title = "Жала острее", Text = "Победи скорпионов, магия бьёт их вдвое", Kind = QuestKind.KillId, Target = "scorpion", Count = 5, Crystals = 30 },
            new QuestDef { Title = "Царь вернулся", Text = "Одолей Царя-скорпиона", Kind = QuestKind.KillId, Target = "king", Crystals = 160 },
            new QuestDef { Title = "Огонь у кузницы", Text = "Разожги очаг в горах", Kind = QuestKind.LightHearth, Target = "5", Crystals = 35 },
            new QuestDef { Title = "Искры летят дальше", Text = "Победи огневиков, им опасны стрелы", Kind = QuestKind.KillId, Target = "cinder", Count = 5, Crystals = 35 },
            new QuestDef { Title = "Дракон вернулся", Text = "Одолей Огнекрыла ещё раз", Kind = QuestKind.KillId, Target = "dragon", Crystals = 200 },
            new QuestDef { Title = "Огонь на погосте", Text = "Разожги очаг могильщика", Kind = QuestKind.LightHearth, Target = "6", Crystals = 40 },
            new QuestDef { Title = "Плач громче", Text = "Победи плакальщиц, им опасны стрелы", Kind = QuestKind.KillId, Target = "ghost", Count = 5, Crystals = 40 },
            new QuestDef { Title = "Морок вернулся", Text = "Одолей некроманта ещё раз", Kind = QuestKind.KillId, Target = "necro", Crystals = 250 },
            new QuestDef { Title = "Портал", Text = "Войди в следующий круг", Kind = QuestKind.EnterPortal },
        };

        static Dictionary<string, HeroDef> heroes;
        static Dictionary<string, EnemyDef> enemies;

        public static HeroDef Hero(string id)
        {
            if (heroes == null) { heroes = new Dictionary<string, HeroDef>(); foreach (var h in Heroes) heroes[h.Id] = h; }
            return heroes[id];
        }

        public static PetDef Pet(string id) { foreach (var p in Pets) if (p.Id == id) return p; throw new KeyNotFoundException(id); }

        /// <summary>Номер задания «Верный друг»: его не было в сохранениях до питомцев.</summary>
        public static int PetQuest { get { for (int i = 0; i < Quests.Length; i++) if (Quests[i].Kind == QuestKind.PetLevel) return i; return Quests.Length; } }

        /// <summary>Босс, который открывает эти ворота.</summary>
        public static EnemyDef GateBoss(int gate) { foreach (var e in Enemies) if (e.Gate == gate) return e; return null; }

        public static EnemyDef Enemy(string id)
        {
            if (enemies == null) { enemies = new Dictionary<string, EnemyDef>(); foreach (var e in Enemies) enemies[e.Id] = e; foreach (var e in Marked) enemies[e.Id] = e; }
            return enemies[id];
        }
    }
}
