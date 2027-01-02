using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Как выглядит и двигается боец: файл модели и его клипы.</summary>
    /// <summary>Глазница, из которой рвётся огонь: кость, место в её осях, куда тянет языки и насколько они велики.</summary>
    public class Flare
    {
        public readonly string Bone;
        public readonly Vector3 At, Way;
        public readonly float Size;
        public Flare(string bone, Vector3 at, Vector3 way, float size) { Bone = bone; At = at; Way = way; Size = size; }
    }

    public class Look
    {
        /// <summary>Живой огонь в глазницах, см. Fx.Gaze. Места меряет art/sockets.py.</summary>
        public Flare[] Flares;
        public string File, Idle = "Idle", Special, Slam;
        /// <summary>На сколько градусов опускается верхнее веко, когда глаз закрыт. У героев разрез глаз свой, числа считает wink в art/skins.py.</summary>
        public const float Winked = 47;
        static readonly Dictionary<string, float> Winks = new Dictionary<string, float>
        {
            { "hero_iskra", 43 }, { "hero_lisa", 40 }, { "hero_grom", 33 }, { "hero_klyk", 37 }, { "hero_sever", 36 },
            { "hero_yara", 39 }, { "hero_vikhr", 40 }, { "hero_zola", 40 }, { "hero_mara", 36 },
        };
        public static float Wink(string file) { float w; return file != null && Winks.TryGetValue(file, out w) ? w : Winked; }
        /// <summary>То же у зверей, где у каждого глаза своё веко. Питомцы смотрят шире диких зверей, поэтому и веку ниже опускаться.</summary>
        public static float Side(string file) { return file == null ? 70 : file == "pet_owl" ? 94 : file.EndsWith("owl") ? 86 : file.StartsWith("pet_") || file == "rabbit" ? 82 : file == "hedgehog" ? 78 : 72; }
        /// <summary>Как герой стоит на помосте в своём окне.</summary>
        public string Stand = "IdleSword";
        /// <summary>Как герой радуется победе.</summary>
        public string Cheer = "Cheer";
        /// <summary>Своя стойка, свой победный жест и своя скука. Клипы делает art/stances.py.</summary>
        public string Manner { set { Stand = "Stand" + value; Cheer = "Cheer" + value; Bored = new[] { "Look" + value }; Lounge = "Rest" + value; } }
        /// <summary>Как герой сидит на привале у огня. Клипы делает art/lounge.py.</summary>
        public string Lounge;
        /// <summary>Как враг на двух ногах стоит, пока его не тревожат. Клипы делает art/idlers.py.</summary>
        public string Ease { set { Stand = "Stand" + value; Eases = true; } }
        /// <summary>
        /// Повадка мирного человека: своя стойка, приветствие, радость, занятие от скуки и два жеста для разговора.
        /// Клипы делает art/manners.py.
        /// </summary>
        public string Habits { set { Idle = Stand = "Stand" + value; Wave = "Wave" + value; Cheer = "Cheer" + value; Bored = new[] { "Own" + value }; Tells = new[] { "Talk" + value, "Tell" + value }; Hears = "Hear" + value; Eases = true; } }
        /// <summary>Как здоровается и чем помогает себе в разговоре.</summary>
        public string Wave;
        public string[] Tells;
        /// <summary>Как слушает собеседника: кивает, посмеивается.</summary>
        public string Hears;
        public bool Eases;
        /// <summary>
        /// Чем бьёт зверь. Вместе с ударами у него своя боевая стойка и своё вздрагивание, а пока не тревожат, он стоит как раньше.
        /// Мирному ударов не дают: он только настораживается. Клипы делает art/brawls.py.
        /// </summary>
        public string[] Blows { set { Attacks = value; Idle = "Guard"; Hurt = "HitGuard"; Stand = "Idle"; Eases = true; } }
        /// <summary>Свой шаг и бег: у кого молот на плече, у кого клинки отведены назад. Клипы делает art/gaits.py.</summary>
        public string Walk = "Walk", Run = "Run";
        /// <summary>Как он ходит и бегает: Swift, Wind, Heavy, Spear, Bow, Bolt, Staff, Trail, Glide, Gun, Grab, Brawl. У великанов свои: Titan, Golem, Yeti, Frost, Necro.</summary>
        public string Gait { set { Walk = "Walk" + value; Run = "Run" + value; } }
        /// <summary>Плывёт над землёй: ни следов, ни шагов.</summary>
        public bool Glides { get { return Run == "RunGlide" || Run == "RunNecro"; } }
        /// <summary>Топает: пыли больше, шаг звучит ниже.</summary>
        public bool Heavy { get { return heavies.Contains(Run); } }
        static readonly HashSet<string> heavies = new HashSet<string> { "RunHeavy", "RunMaul", "RunClaymore", "RunGolem", "RunFrost", "RunChief", "RunBrute", "RunSmith", "RunStoker", "RunButcher", "RunWarden" };
        public string[] Attacks = { "Attack", "Attack2" };
        /// <summary>Чем занимается герой, когда отряд долго стоит без дела, и зверь, которого не тревожат.</summary>
        public string[] Bored;
        /// <summary>Чем сопровождается своё дело зверя: вой, комья земли, пыль. Lands — в какой доле клипа он опускается на передние лапы.</summary>
        public Antic Own;
        public float Lands = 0.74f;
        /// <summary>За сколько секунд до удара начинать замах.</summary>
        public float Lead = 0.35f;
        /// <summary>Навершие посоха так широко, что на помосте закрывает тенью лицо: там посох тени не бросает.</summary>
        public bool Lofty;
        /// <summary>Бьёт голыми кулаками такой длины: след тянется прямо за ними.</summary>
        public float Fists;
        /// <summary>Как вздрагивает от удара. У великанов из своей стойки, а не из человеческой.</summary>
        public string Hurt = "Hit";
        /// <summary>Какой клип играть вместо общего в приёмах босса: у великанов они свои.</summary>
        public Dictionary<string, string> Instead;
        /// <summary>На что рассыпается, когда гибнет. См. Remains.cs.</summary>
        public Ending Ends;
        public bool Floats;
        /// <summary>Висит над землёй на столько (в мерке модели), движения построены от этой высоты.</summary>
        public float Hover;
        /// <summary>Из чего соткан вместо ног. Сетку soul_ИМЯ собирает art/souls.py, см. Souls.cs.</summary>
        public Essence Soul;
        Mesh soul;
        public Mesh SoulMesh { get { return soul != null ? soul : soul = ModelFiles.Read("soul_" + File).Bare.Get(Part.Full); } }
        /// <summary>Рядовой: их на экране бывает много, поэтому на поле сетка у них лёгкая и на красивой ступени.</summary>
        public bool Plain;
        public Part Fit { get { return Quality.Level == Quality.Full && !Plain ? Part.Full : Part.Light; } }
        /// <summary>На сколько градусов открывает пасть. Нужна модель с костью Maw.</summary>
        public float Maw = 26;
        /// <summary>Каким ударом рубят дерево и руду. null — тем же, каким дерутся.</summary>
        public string Hew;
        /// <summary>Высота полёта и размер на сцене.</summary>
        public float Lift, Scale = 1f;
        /// <summary>Чем красить помеченную ткань: главный цвет и отделка.</summary>
        public Color[] Dyes;
        /// <summary>Что на нём надето всегда.</summary>
        public List<Worn> Kit;
        /// <summary>Чьё тело взять, если оно то же самое, а вещи другие.</summary>
        public Look Of;
        Model model;

        public Model Model { get { return model ?? (model = Of != null ? Of.Model : ModelFiles.Read(File, Dyes)); } }
        public float Height { get { return Model.Height + Growth + Lift; } }

        float skull, growth = -1;
        /// <summary>Во сколько раз голова крупнее вылепленной: камера висит высоко, и лица иначе не разобрать. Размеры в таблице Models.skulls.</summary>
        public float Skull { get { return skull > 0 ? skull : skull = Models.SkullOf(Of != null ? Of.File : File); } }
        /// <summary>Насколько от этого выросло всё тело.</summary>
        public float Growth
        {
            get
            {
                if (growth >= 0) return growth;
                int head = Skull == 1 && Bulk == 1 ? -1 : Model.Find("Head");
                return growth = head < 0 ? 0 : Rise + Mathf.Max(0, Model.Height - Model.At[head].y) * (Skull - 1);
            }
        }

        /// <summary>
        /// Осанка героя на помосте: во сколько раз меньше голова, насколько подняты плечи, длина шеи и насколько голова подана вперёд.
        /// На поле голова нарочно крупная, иначе сверху не разобрать лица, а в окне героя рядом висит портрет, и пропорции там с портрета.
        /// Размеры в таблице Models.bearings.
        /// </summary>
        public Vector4 Bearing { get { return Models.BearingOf(Of != null ? Of.File : File, Nape); } }
        /// <summary>Насколько от такой осанки макушка ниже, чем на поле.</summary>
        public float Stoop
        {
            get
            {
                float small = Bearing.x;
                return small == 1 ? 0 : Mathf.Max(0, Model.Height - Model.At[Model.Find("Head")].y) * Skull * (1 - small) + Bow;
            }
        }
        /// <summary>Сколько из этого пришлось на шею.</summary>
        public float Bow
        {
            get
            {
                float neck = Bearing.z;
                return neck == Nape ? 0 : (Model.At[Model.Find("Head")].y - Model.At[Model.Find("Neck")].y) * (Nape - neck) * Bulk;
            }
        }

        float bulk;
        /// <summary>Во сколько раз плечи, грудь и руки крупнее вылепленных: на портретах герои широкие, как в сказке. Размеры в таблице Models.bulks.</summary>
        public float Bulk { get { return bulk > 0 ? bulk : bulk = Models.BulkOf(Of != null ? Of.File : File); } }
        /// <summary>Корпус расширяется от пояса к плечам: часть прибавки берёт на себя поясница, чтобы на талии не было ступени.</summary>
        float Waist { get { return 1 + (Bulk - 1) * 0.42f; } }
        /// <summary>Во сколько раз крупнее эта кость сама по себе. У головы своя мера, от ширины плеч она не зависит, а плащ почти не растёт: иначе со спины видно только его.</summary>
        public float Swell(string bone) { return bone == "Head" ? Skull / Bulk : bone == "Chest" ? Bulk / Waist : bone == "Torso" ? Waist : bone == "Cape1" ? (1 + (Bulk - 1) * 0.3f) / Bulk : 1; }
        /// <summary>Какой длины шея по сравнению с вылепленной: на портретах голова сидит у самых плеч. Размеры в таблице Models.napes.</summary>
        public float Nape { get { return nape > 0 ? nape : nape = Models.NapeOf(Of != null ? Of.File : File); } }
        float nape;
        /// <summary>Насколько выше от этого сидит голова.</summary>
        public float Rise
        {
            get
            {
                if (Bulk == 1 && Nape == 1) return 0;
                Vector3 head = Model.At[Model.Find("Head")];
                float low = Model.At[Model.Find("Torso")].y, mid = Model.At[Model.Find("Chest")].y;
                return (mid - low) * (Waist - 1) + (head.y - mid) * (Bulk - 1) - (head.y - Model.At[Model.Find("Neck")].y) * (1 - Nape) * Bulk;
            }
        }

        Suit dressed;
        /// <summary>Модель вместе с тем, что на ней всегда надето. Одна сетка на всех таких.</summary>
        public Suit Dressed { get { return dressed ?? (dressed = Kit == null ? Model.Bare : new Suit(Model, Kit, null) { Shared = true }); } }

        Suit captive;
        /// <summary>Пленник: своя одежда, но в руках пусто.</summary>
        public Suit Captive { get { return captive ?? (captive = new Suit(Model, Kit, null, null, null, true) { Shared = true }); } }

        Suit[] chipped;
        /// <summary>Добыча, от которой отбили первые gone кусков из parts. Одна сетка на всех таких.</summary>
        public Suit Chipped(string[] parts, int gone)
        {
            if (gone <= 0) return Dressed;
            if (chipped == null) chipped = new Suit[parts.Length + 1];
            if (chipped[gone] != null) return chipped[gone];
            var lost = new bool[Model.Bones.Length];
            for (int i = 0; i < gone; i++) { int b = Model.Find(parts[i]); if (b >= 0) lost[b] = true; }
            return chipped[gone] = new Suit(Model, null, null, null, lost) { Shared = true };
        }

        readonly Dictionary<Color, Suit> draped = new Dictionary<Color, Suit>();
        /// <summary>Зверь под попоной. Одна сетка на всех, кто накрыт тем же цветом.</summary>
        public Suit Draped(Color cloth)
        {
            Suit s;
            if (!draped.TryGetValue(cloth, out s)) draped[cloth] = s = new Suit(Model, null, cloth) { Shared = true };
            return s;
        }
    }

    /// <summary>
    /// Таблица моделей. Чтобы заменить персонажа, положите новый файл в Assets/Resources/Models
    /// и поправьте строку здесь.
    /// </summary>
    public static class Models
    {
        public const float HeroScale = 1.02f;

        /// <summary>
        /// Чья голова крупнее вылепленной. У гоблинов и чертей она и так большая, у духов и скелетов средняя.
        /// Шлем, шляпа и волосы растут вместе с ней.
        /// </summary>
        static readonly Dictionary<string, float> skulls = new Dictionary<string, float>
        {
            { "goblin", 1.08f }, { "imp", 1.1f }, { "imp_archer", 1.1f },
            { "bandit", 1.22f }, { "hunter", 1.2f }, { "bowman", 1.2f }, { "chief", 1.2f }, { "raider", 1.2f }, { "robber", 1.2f },
            { "brute", 1.2f }, { "butcher", 1.12f }, { "smith", 1.2f }, { "stoker", 1.15f }, { "pyro", 1.15f }, { "zealot", 1.18f }, { "tomb", 1.2f },
            { "skeleton", 1.1f }, { "graveguard", 1.12f }, { "bonemage", 1.1f }, { "bonearcher", 1.1f },
            { "ghost", 1.2f }, { "spirit", 1.15f }, { "djinn", 1.18f }, { "cinder", 1.1f },
            { "dw_hewer", 1.25f }, { "dw_wife", 1.22f }, { "dw_kid", 1.18f },
        };
        const float OurSkull = 1.25f;

        public static float SkullOf(string file)
        {
            if (file.StartsWith("hero_", System.StringComparison.Ordinal) || file.StartsWith("folk_", System.StringComparison.Ordinal)) return OurSkull;
            float s;
            return skulls.TryGetValue(file, out s) ? s : 1;
        }

        /// <summary>Чьи плечи шире вылепленных. Мера снята с портретов: сколько в них голов от плеча до плеча.</summary>
        static readonly Dictionary<string, float> bulks = new Dictionary<string, float>
        {
            { "hero_iskra", 1.12f }, { "hero_lisa", 1.09f }, { "hero_veresk", 1.07f }, { "hero_yara", 1.15f }, { "hero_zola", 1.12f }, { "hero_mara", 1.09f },
            { "hero_grom", 1.32f }, { "hero_bulat", 1.32f }, { "hero_sever", 1.26f }, { "hero_klyk", 1.26f }, { "hero_voron", 1.20f }, { "hero_vikhr", 1.20f },
            { "folk_miron", 1.10f }, { "folk_savva", 1.14f }, { "folk_kuzma", 1.16f }, { "folk_toivo", 1.14f }, { "folk_rada", 1.10f }, { "folk_marta", 1.06f }, { "folk_zarina", 1.06f }, { "dw_hewer", 1.16f },
            { "bandit", 1.12f }, { "hunter", 1.12f }, { "bowman", 1.08f }, { "chief", 1.18f }, { "raider", 1.14f }, { "robber", 1.10f },
            { "brute", 1.18f }, { "butcher", 1.14f }, { "smith", 1.18f }, { "stoker", 1.14f }, { "pyro", 1.08f }, { "zealot", 1.10f }, { "tomb", 1.12f }, { "graveguard", 1.16f },
        };

        public static float BulkOf(string file)
        {
            float s;
            return bulks.TryGetValue(file, out s) ? s : 1;
        }

        /// <summary>Осанка героев на помосте, снята с портретов: размер головы, подъём плеч, длина шеи, голова вперёд.</summary>
        static readonly Dictionary<string, Vector4> bearings = new Dictionary<string, Vector4>
        {
            { "hero_iskra", new Vector4(0.86f, 0.03f, 0.4f, 0.01f) }, { "hero_lisa", new Vector4(0.84f, 0.045f, 0.2f, 0.015f) }, { "hero_grom", new Vector4(0.84f, 0.035f, 0.8f, 0.02f) },
            { "hero_klyk", new Vector4(0.84f, 0.035f, 0.35f, 0.015f) }, { "hero_veresk", new Vector4(0.86f, 0.03f, 0.35f, 0.01f) }, { "hero_sever", new Vector4(0.92f, 0.015f, 0.9f, 0.07f) },
            { "hero_yara", new Vector4(0.84f, 0.03f, 0.25f, 0.01f) }, { "hero_vikhr", new Vector4(0.84f, 0.035f, 0.7f, 0.015f) }, { "hero_zola", new Vector4(0.86f, 0.03f, 0.4f, 0.01f) },
            { "hero_bulat", new Vector4(0.85f, 0.03f, 0.35f, 0.02f) }, { "hero_mara", new Vector4(0.86f, 0.03f, 0.4f, 0.01f) }, { "hero_voron", new Vector4(0.84f, 0.035f, 0.75f, 0.015f) },
        };

        public static Vector4 BearingOf(string file, float nape)
        {
            Vector4 b;
            return file != null && bearings.TryGetValue(file, out b) ? b : new Vector4(1, 0, nape, 0);
        }

        /// <summary>У кого шея короче вылепленной.</summary>
        static readonly Dictionary<string, float> napes = new Dictionary<string, float>
        {
            { "hero_iskra", 0.5f }, { "hero_lisa", 0.5f }, { "hero_veresk", 0.5f }, { "hero_yara", 0.5f }, { "hero_zola", 0.5f }, { "hero_mara", 0.5f }, { "hero_klyk", 0.5f }, { "hero_bulat", 0.45f },
        };

        public static float NapeOf(string file)
        {
            float s;
            return napes.TryGetValue(file, out s) ? s : 1;
        }

        /// <summary>Часть моделей ещё в пути: так бывает только в браузере, где игра открывается, не дождавшись дальних земель. Пока это так, впрок ничего не готовится. На телефоне модели на месте всегда.</summary>
        public static bool Coming;

        static readonly Dictionary<string, Look> heroes = new Dictionary<string, Look>
        {
            { "iskra", new Look { File = "hero_iskra", Idle = "GuardBlades", Hurt = "HitBlades", Gait = "Blades", Manner = "Blades", Attacks = new[] { "Rend", "Reave", "Cross" }, Special = "Pinwheel", Hew = "Rend", Lead = 0.34f } },
            { "grom", new Look { File = "hero_grom", Gait = "Maul", Manner = "Hammer", Bored = new[] { "LookHammer", "RollHammer" }, Idle = "GuardMaul", Hurt = "HitMaul", Attacks = new[] { "Haul", "Rebound", "Crack" }, Special = "Thunder", Hew = "Crack", Lead = 0.5f } },
            { "lisa", new Look { File = "hero_lisa", Idle = "GuardArcher", Hurt = "HitArcher", Gait = "Archer", Manner = "Bow", Attacks = new[] { "Loose", "Snipe", "Loose", "Vault" }, Special = "Fan", Lead = 0.42f } },
            { "veresk", new Look { File = "hero_veresk", Gait = "Leaf", Manner = "Leaf", Idle = "GuardLeaf", Hurt = "HitLeaf", Attacks = new[] { "Uproot", "Strew", "Sow" }, Special = "Bless", Lead = 0.45f } },
            { "klyk", new Look { File = "hero_klyk", Gait = "Arbalest", Manner = "Bolt", Idle = "GuardArbalest", Hurt = "HitArbalest", Attacks = new[] { "Quarrel", "Hipshot" }, Special = "Burst", Lead = 0.4f } },
            { "sever", new Look { File = "hero_sever", Gait = "Boreal", Manner = "Elder", Idle = "GuardBoreal", Hurt = "HitBoreal", Attacks = new[] { "Spike", "Glaze" }, Special = "Hail", Lead = 0.46f, Lofty = true } },
            { "yara", new Look { File = "hero_yara", Gait = "Lance", Manner = "Spear", Bored = new[] { "LookSpear", "RollSpear" }, Idle = "GuardLance", Hurt = "HitLance", Attacks = new[] { "Pierce", "Lash", "Swoop" }, Special = "Impale", Lead = 0.32f } },
            { "vikhr", new Look { File = "hero_vikhr", Idle = "GuardRings", Hurt = "HitRings", Gait = "Rings", Manner = "Rings", Attacks = new[] { "Sling", "Skim", "Twirl" }, Special = "Gale", Lead = 0.41f } },
            { "zola", new Look { File = "hero_zola", Gait = "Pyre", Manner = "Fire", Idle = "GuardPyre", Hurt = "HitPyre", Attacks = new[] { "Fling", "Scorch", "Wreath" }, Special = "Eruption", Lead = 0.43f } },
            { "mara", new Look { File = "hero_mara", Gait = "Glide", Manner = "Scythe", Idle = "GuardScythe", Hurt = "HitScythe", Attacks = new[] { "Reaping", "Gleaning" }, Special = "Dirge", Hew = "Gleaning", Lead = 0.42f } },
            { "bulat", new Look { File = "hero_bulat", Gait = "Claymore", Manner = "Sword", Bored = new[] { "LookSword", "RollSword" }, Idle = "GuardClaymore", Hurt = "HitClaymore", Attacks = new[] { "Mow", "Remow", "Sunder" }, Special = "Cyclone", Hew = "Sunder", Lead = 0.48f } },
            { "voron", new Look { File = "hero_voron", Idle = "GuardMusket", Hurt = "HitMusket", Stand = "Hold", Lounge = "RestGun", Gait = "Musket", Cheer = "CheerGun", Bored = new[] { "ScoutGun", "Whisper" }, Attacks = new[] { "Level", "Kneel" }, Special = "Blast", Lead = 0.44f } },
        };

        // Чем занят зверь, пока его не тревожат: одни щиплют траву и поглядывают по сторонам, другие только озираются
        static readonly string[] Grazes = { "Own", "Eat", "Own", "Look" }, Prowls = { "Own", "Look" }, Plays = { "Look", "Own", "Yawn", "Eat" }, Alone = { "Own" };

        static readonly string[] Peaceful = { };

        /// <summary>Шесть глазниц Морока: свои две и по две в черепах на плечах. Строки печатает art/sockets.py, после пересборки модели их надо обновить.</summary>
        static readonly Flare[] Sockets =
        {
            new Flare("Head", new Vector3(-0.114f, 0.239f, 0.313f), new Vector3(-0.69f, 0.51f, 0.51f), 1.00f),
            new Flare("Head", new Vector3(0.112f, 0.238f, 0.311f), new Vector3(0.70f, 0.51f, 0.50f), 1.00f),
            new Flare("Shoulder.L", new Vector3(-0.175f, 0.266f, -0.171f), new Vector3(-0.97f, 0.07f, -0.25f), 0.62f),
            new Flare("Shoulder.L", new Vector3(-0.065f, 0.360f, -0.156f), new Vector3(-0.63f, 0.73f, -0.25f), 0.62f),
            new Flare("Shoulder.R", new Vector3(0.175f, 0.266f, -0.171f), new Vector3(0.97f, 0.07f, -0.25f), 0.62f),
            new Flare("Shoulder.R", new Vector3(0.065f, 0.360f, -0.156f), new Vector3(0.63f, 0.73f, -0.25f), 0.62f),
        };

        static readonly Dictionary<string, Look> enemies = new Dictionary<string, Look>
        {
            { "rabbit", new Look { File = "rabbit", Ends = Ending.Fur, Maw = 12, Bored = Grazes, Blows = Peaceful } },
            { "sheep", new Look { File = "sheep", Ends = Ending.Fur, Own = Antic.Shake, Maw = 14, Bored = Grazes, Blows = Peaceful } },
            { "grouse", new Look { File = "grouse", Ends = Ending.Feathers, Blows = Peaceful } },
            { "boar", new Look { File = "boar", Ends = Ending.Fur, Own = Antic.Dig, Maw = 24, Bored = Grazes, Blows = new[] { "Tusk", "Ram", "TuskL" } } },
            { "deer", new Look { File = "deer", Ends = Ending.Fur, Maw = 14, Bored = Grazes, Blows = Peaceful } },
            { "wolf", new Look { File = "wolf", Ends = Ending.Fur, Own = Antic.Howl, Maw = 27, Bored = Prowls, Blows = new[] { "Lunge", "Flank", "Leap" } } },
            { "bear", new Look { File = "bear", Ends = Ending.Fur, Slam = "Slam", Bored = Alone, Own = Antic.Drop, Lands = 0.93f, Blows = new[] { "Cuff", "CuffL", "Hug" } } },
            { "goat", new Look { File = "goat", Ends = Ending.Fur, Own = Antic.Drop, Maw = 14, Bored = Grazes, Blows = Peaceful } },
            { "imp", new Look { File = "imp", Gait = "Club", Ends = Ending.Embers, Idle = "GuardClub", Hurt = "HitClub", Maw = 22, Ease = "Sneak", Bored = new[] { "OwnCackle", "LookSneak" }, Attacks = new[] { "Thwack", "Swipe" } } },
            { "imp_archer", new Look { File = "imp_archer", Ends = Ending.Embers, Idle = "GuardPoach", Hurt = "HitPoach", Gait = "Poach", Maw = 20, Ease = "Bow", Bored = new[] { "LookBow" }, Attacks = new[] { "Nick", "Arch" } } },
            { "beetle", new Look { File = "beetle", Ends = Ending.Stone, Maw = 16, Blows = new[] { "Heave", "Buzz", "Mow" } } },
            { "golem", new Look { File = "golem", Ends = Ending.Stone, Idle = "GuardGolem", Hurt = "HitGolem", Gait = "Golem", Fists = 0.5f, Maw = 17, Ease = "Ape", Bored = new[] { "OwnDrum" }, Own = Antic.Drum, Attacks = new[] { "Crush", "Backhand" }, Slam = "Topple", Instead = new Dictionary<string, string> { { "Pound", "Topple" } } } },
            { "ram", new Look { File = "ram", Ends = Ending.Fur, Own = Antic.Scrape, Maw = 16, Bored = Grazes, Blows = Peaceful } },
            { "snowwolf", new Look { File = "snowwolf", Ends = Ending.Fur, Own = Antic.Howl, Maw = 27, Bored = Prowls, Blows = new[] { "Flank", "Leap", "Lunge" } } },
            { "spirit", new Look { File = "spirit", Soul = Essence.Snow, Ends = Ending.Ice, Idle = "GuardFlurry", Hurt = "HitFlurry", Gait = "Glide", Maw = 22, Ease = "Drift", Bored = new[] { "OwnWhirlD" }, Own = Antic.Mist, Attacks = new[] { "Sleet", "Gust" }, Floats = true } },
            { "yeti", new Look { File = "yeti", Ends = Ending.Ice, Idle = "GuardYeti", Hurt = "HitYeti", Gait = "Yeti", Fists = 0.42f, Maw = 22, Ease = "Ape", Bored = new[] { "OwnDrum" }, Own = Antic.Drum, Attacks = new[] { "Rake", "Clasp" } } },
            { "frost", new Look { File = "frost", Ends = Ending.Ice, Gait = "Frost", Maw = 20, Idle = "GuardFrost", Hurt = "HitFrost", Ease = "Hammer", Bored = new[] { "LookHammer", "RollHammer" }, Attacks = new[] { "Reap", "Cleave" }, Slam = "Bury", Instead = new Dictionary<string, string> { { "Raise", "Stave" }, { "Pound", "Bury" } } } },
            { "camel", new Look { File = "camel", Ends = Ending.Fur, Maw = 18, Bored = Grazes, Blows = Peaceful } },
            { "varan", new Look { File = "varan", Ends = Ending.Shell, Maw = 22, Bored = Prowls, Blows = new[] { "Chomp", "Lash", "ChompL" }, Stand = "Calm" } },
            { "scorpion", new Look { File = "scorpion", Ends = Ending.Shell, Maw = 18, Blows = new[] { "Sting", "Snap", "Whip" } } },
            { "cactusman", new Look { File = "cactusman", Ends = Ending.Petals, Maw = 20, Blows = new[] { "Burst", "Twirl", "Fling" } } },
            { "djinn", new Look { File = "djinn", Soul = Essence.Sand, Ends = Ending.Sand, Idle = "GuardSimoom", Hurt = "HitSimoom", Gait = "Glide", Maw = 22, Ease = "Folded", Bored = new[] { "OwnSnap" }, Own = Antic.Snap, Attacks = new[] { "Conjure", "Spindle" }, Floats = true } },
            { "tomb", new Look { File = "tomb", Ends = Ending.Wraps, Idle = "GuardWraps", Hurt = "HitWraps", Gait = "Wraps", Maw = 20, Ease = "Dead", Bored = new[] { "OwnLurch" }, Attacks = new[] { "Claim", "Drag" } } },
            { "hedgehog", new Look { File = "hedgehog", Ends = Ending.Stone, Maw = 18, Blows = new[] { "Tumble", "Nip", "Bristle" } } },
            { "turtle", new Look { File = "turtle", Ends = Ending.Stone, Maw = 22, Blows = new[] { "Peck", "Flop", "Top" } } },
            { "sandturtle", new Look { File = "sandturtle", Ends = Ending.Stone, Maw = 22, Blows = new[] { "Top", "Peck", "Flop" } } },
            { "snowowl", new Look { File = "snowowl", Ends = Ending.Feathers, Maw = 30, Lift = 0.85f, Blows = new[] { "Talons", "Stoop", "Buffet" } } },
            { "sandowl", new Look { File = "sandowl", Ends = Ending.Feathers, Maw = 30, Lift = 0.85f, Blows = new[] { "Stoop", "Talons", "Buffet" } } },
            { "king", new Look { File = "king", Ends = Ending.Shell, Maw = 22, Slam = "Slam", Blows = new[] { "Sting", "Snap", "Whip" } } },
            { "ashgoat", new Look { File = "ashgoat", Ends = Ending.Embers, Own = Antic.Drop, Maw = 16, Bored = Grazes, Blows = Peaceful } },
            { "hound", new Look { File = "hound", Ends = Ending.Embers, Own = Antic.Embers, Maw = 27, Bored = Prowls, Blows = new[] { "Claws", "Maul", "Flank" } } },
            { "salamander", new Look { File = "salamander", Ends = Ending.Embers, Maw = 22, Bored = Prowls, Blows = new[] { "Spit", "SpitSide" }, Stand = "Calm" } },
            { "cinder", new Look { File = "cinder", Soul = Essence.Flame, Ends = Ending.Embers, Idle = "GuardFlare", Hurt = "HitFlare", Gait = "Glide", Maw = 18, Ease = "Kindle", Bored = new[] { "OwnWhirlK" }, Own = Antic.Embers, Attacks = new[] { "Flareup", "Backdraft" }, Floats = true } },
            { "lavabeetle", new Look { File = "lavabeetle", Ends = Ending.Embers, Maw = 16, Blows = new[] { "Buzz", "Mow", "Heave" } } },
            { "lavaturtle", new Look { File = "lavaturtle", Ends = Ending.Embers, Maw = 22, Blows = new[] { "Flop", "Top", "Peck" } } },
            { "ashowl", new Look { File = "ashowl", Ends = Ending.Feathers, Maw = 30, Lift = 0.85f, Blows = new[] { "Buffet", "Stoop", "Talons" } } },
            { "stoker", new Look { File = "stoker", Ends = Ending.Embers, Idle = "GuardStoker", Hurt = "HitStoker", Gait = "Stoker", Maw = 18, Ease = "Stoker", Bored = new[] { "OwnMop", "LookStoker" }, Attacks = new[] { "Stoke", "Paw" } } },
            { "dragon", new Look { File = "dragon", Ends = Ending.Embers, Slam = "Slam", Blows = new[] { "Attack", "Attack2", "Jab" } } },
            { "bandit", new Look { File = "bandit", Gait = "Rogue", Ends = Ending.Rags, Idle = "GuardRogue", Hurt = "HitRogue", Ease = "Rogue", Bored = new[] { "OwnHone", "LookRogue" }, Own = Antic.Hone, Attacks = new[] { "Gash", "Gouge" } } },
            { "robber", new Look { File = "robber", Ends = Ending.Rags, Idle = "GuardPoach", Hurt = "HitPoach", Gait = "Poach", Ease = "Bow", Bored = new[] { "LookBow" }, Attacks = new[] { "Nick", "Arch" } } },
            { "hunter", new Look { File = "hunter", Ends = Ending.Rags, Idle = "GuardPoach", Hurt = "HitPoach", Gait = "Poach", Ease = "Bow", Bored = new[] { "LookBow" }, Attacks = new[] { "Nick", "Arch" } } },
            { "chief", new Look { File = "chief", Ends = Ending.Rags, Gait = "Chief", Idle = "GuardChief", Hurt = "HitChief", Ease = "Hammer", Bored = new[] { "LookHammer", "RollHammer" }, Attacks = new[] { "Hack", "Backhack" } } },
            { "brute", new Look { File = "brute", Ends = Ending.Rags, Gait = "Brute", Idle = "GuardBrute", Hurt = "HitBrute", Ease = "Sword", Bored = new[] { "LookSword", "RollSword" }, Attacks = new[] { "Clobber", "Punt" } } },
            { "bowman", new Look { File = "bowman", Ends = Ending.Rags, Idle = "GuardArbalest", Hurt = "HitArbalest", Gait = "Arbalest", Ease = "Bolt", Bored = new[] { "LookBolt" }, Attacks = new[] { "Quarrel", "Hipshot" } } },
            { "raider", new Look { File = "raider", Gait = "Buckler", Ends = Ending.Rags, Idle = "GuardBuckler", Hurt = "HitBuckler", Ease = "Shield", Bored = new[] { "OwnBang" }, Own = Antic.Bang, Attacks = new[] { "Lop", "Barge" } } },
            { "goblin", new Look { File = "goblin", Ends = Ending.Rags, Idle = "GuardShiv", Hurt = "HitShiv", Gait = "Shiv", Maw = 22, Ease = "Sneak", Bored = new[] { "OwnJig", "LookSneak" }, Attacks = new[] { "Frenzy", "Pounce" } } },
            { "rider", new Look { File = "rider", Ends = Ending.Fur, Maw = 20, Blows = new[] { "Spear", "Lash", "Smack" } } },
            { "courser", new Look { File = "courser", Ends = Ending.Fur, Maw = 26, Own = Antic.Cackle, Bored = Alone, Blows = new[] { "Sabre", "Sic", "Backcut" } } },
            { "zealot", new Look { File = "zealot", Ends = Ending.Rags, Idle = "GuardSickle", Hurt = "HitSickle", Gait = "Sickle", Ease = "Crossed", Bored = new[] { "OwnEdge" }, Own = Antic.Edge, Attacks = new[] { "Reaped", "Dervish" } } },
            { "pyro", new Look { File = "pyro", Gait = "Pot", Ends = Ending.Embers, Idle = "GuardPot", Hurt = "HitPot", Ease = "Peek", Bored = new[] { "OwnEar" }, Attacks = new[] { "Lob", "Bowl" } } },
            { "paledeer", new Look { File = "paledeer", Ends = Ending.Fur, Maw = 16, Bored = Grazes, Blows = Peaceful } },
            { "skeleton", new Look { File = "skeleton", Ends = Ending.Bones, Idle = "GuardCorpse", Hurt = "HitCorpse", Gait = "Corpse", Maw = 17, Ease = "Dead", Bored = new[] { "OwnSpin" }, Own = Antic.Rattle, Attacks = new[] { "Flail", "Jab" } } },
            { "thrall", new Look { File = "skeleton", Ends = Ending.Bones, Idle = "GuardCorpse", Hurt = "HitCorpse", Gait = "Corpse", Maw = 17, Ease = "Dead", Bored = new[] { "OwnLurch" }, Attacks = new[] { "Flail", "Jab" } } },
            { "bonearcher", new Look { File = "bonearcher", Ends = Ending.Bones, Idle = "GuardPoach", Hurt = "HitPoach", Gait = "Poach", Maw = 17, Ease = "Bow", Bored = new[] { "LookBow" }, Attacks = new[] { "Nick", "Arch" } } },
            { "ghost", new Look { File = "ghost", Soul = Essence.Veil, Ends = Ending.Wisps, Idle = "GuardKeen", Hurt = "HitKeen", Gait = "Glide", Maw = 26, Ease = "Drift", Bored = new[] { "OwnWhirlD" }, Own = Antic.Mist, Attacks = new[] { "Sob", "Clutch" }, Floats = true } },
            { "gravebeetle", new Look { File = "gravebeetle", Ends = Ending.Stone, Maw = 16, Blows = new[] { "Mow", "Heave", "Buzz" } } },
            { "boneturtle", new Look { File = "boneturtle", Ends = Ending.Bones, Maw = 22, Blows = new[] { "Peck", "Top", "Flop" } } },
            { "graveowl", new Look { File = "graveowl", Ends = Ending.Feathers, Maw = 30, Lift = 0.85f, Blows = new[] { "Talons", "Buffet", "Stoop" } } },
            { "butcher", new Look { File = "butcher", Ends = Ending.Rags, Gait = "Butcher", Maw = 15, Idle = "GuardButcher", Hurt = "HitButcher", Ease = "Butcher", Bored = new[] { "OwnWhet", "LookButcher" }, Own = Antic.Hone, Attacks = new[] { "Carve", "Yank" }, Instead = new Dictionary<string, string> { { "Pound", "Fell" } } } },
            { "graveguard", new Look { File = "graveguard", Ends = Ending.Bones, Gait = "Warden", Maw = 17, Idle = "GuardWarden", Hurt = "HitWarden", Ease = "Hammer", Bored = new[] { "LookHammer", "RollHammer" }, Attacks = new[] { "Mace", "Bash" } } },
            { "bonemage", new Look { File = "bonemage", Ends = Ending.Bones, Gait = "Hex", Maw = 17, Idle = "GuardHex", Hurt = "HitHex", Ease = "Leaf", Bored = new[] { "LookLeaf" }, Attacks = new[] { "Curse", "Bane" } } },
            { "necro", new Look { File = "necro", Ends = Ending.Bones, Hover = 0.341f, Idle = "GuardNecro", Hurt = "HitNecro", Gait = "Necro", Maw = 18, Ease = "Necro", Bored = new[] { "LookNecro" }, Attacks = new[] { "Bestow", "Beckon" }, Slam = "Toll", Flares = Sockets, Instead = new Dictionary<string, string> { { "Cast", "Exhume" }, { "Raise", "Muster" }, { "Roar", "Wail" } } } },
            // Добыча, см. Thicket.cs
            { "fir", new Look { File = "fir", Ends = Ending.Wood } },
            { "copper", new Look { File = "copper", Ends = Ending.Stone } },
            { "rime", new Look { File = "rime", Ends = Ending.Ice } },
            { "bloom", new Look { File = "bloom", Ends = Ending.Petals } },
            { "glass", new Look { File = "glass", Ends = Ending.Ice } },
            { "shroom", new Look { File = "shroom", Ends = Ending.Petals } },
            { "smith", new Look { File = "smith", Ends = Ending.Rags, Gait = "Smith", Idle = "GuardSmith", Hurt = "HitSmith", Ease = "Hammer", Bored = new[] { "LookHammer", "RollHammer" }, Attacks = new[] { "Pendulum", "Anvil" }, Instead = new Dictionary<string, string> { { "Pound", "Anvil" } } } },
        };

        static readonly Dictionary<string, Look> pets = new Dictionary<string, Look>
        {
            { "cub", new Look { File = "pet_cub", Own = Antic.Drop, Lands = 0.93f, Maw = 22, Scale = 1.05f, Bored = Plays, Blows = new[] { "Cuff", "Flop", "CuffL" } } },
            { "stone", new Look { File = "pet_stone", Gait = "Pebble", Maw = 15, Bored = new[] { "Stretch", "Glance" }, Blows = new[] { "Bonk", "Knuckle", "Pummel" }, Idle = "GuardPebble", Hurt = "HitPebble" } },
            { "pup", new Look { File = "pet_pup", Own = Antic.Howl, Maw = 25, Bored = Plays, Blows = new[] { "Lunge", "Whirl", "Flank" } } },
            { "fawn", new Look { File = "pet_fawn", Maw = 17, Bored = Plays, Blows = new[] { "Moonrise", "Toss" } } },
            { "owl", new Look { File = "pet_owl", Maw = 24, Lift = 0.95f, Scale = 1.1f, Blows = new[] { "Talons", "Stoop", "Buffet" } } },
            { "fire", new Look { File = "pet_fire", Maw = 22, Lift = 1.05f, Scale = 0.9f, Blows = new[] { "Clap", "Screw", "Cry" } } },
            { "drake", new Look { File = "pet_drake", Maw = 24, Lift = 1f, Scale = 1.05f, Blows = new[] { "Puff", "Flip", "Sneeze" } } },
            { "mosol", new Look { File = "pet_mosol", Maw = 24, Scale = 1.05f, Bored = Plays, Blows = new[] { "Bonk", "Shake", "Flank" } } },
        };

        static readonly Dictionary<string, Look> folk = new Dictionary<string, Look>();

        /// <summary>Житель у очага. Имя файла складывается из его Id в Story.cs.</summary>
        public static Look Folk(string id)
        {
            Look look;
            if (!folk.TryGetValue(id, out look)) folk[id] = look = new Look { File = "folk_" + id, Habits = char.ToUpperInvariant(id[0]) + id.Substring(1), Own = id == "savva" ? Antic.Spade : id == "kuzma" ? Antic.Iron : id == "toivo" ? Antic.Breath : Antic.None };
            return look;
        }

        static readonly Look[] dwellers = new Look[18];
        /// <summary>Во что одеты дровосек, хозяйка и ребёнок каждой земли.</summary>
        static readonly int[] dyes =
        {
            0x4E8C6A, 0xE2B04A, 0xC8553A, 0xF2C23A, 0x3E86B8, 0xE4582A,
            0x5A7A9C, 0xE8DCC0, 0x7C5AA4, 0xE8C25A, 0xB8683E, 0x5AB0C8,
            0x8E3E38, 0xF0EDE6, 0x3E6EA8, 0xF4F0E8, 0xC23B2E, 0xF0EDE6,
            0x2E9C94, 0xE4582A, 0xD8466E, 0xF2C65A, 0xE8A23A, 0x2E8A8C,
            0x6E5C74, 0xE87A2E, 0xA83A32, 0xE8A83C, 0x5A6E8A, 0xE87A2E,
            0x5A6E64, 0xB8A4D8, 0x5E4A86, 0x9CD8C0, 0x4A7A8A, 0xC8B04A,
        };

        /// <summary>Житель посёлка. Тело у всех земель одно, а ткань, шапка и инструмент свои.</summary>
        public static Look Dweller(Trade trade, int land)
        {
            int i = land * 3 + (int)trade;
            if (dwellers[i] != null) return dwellers[i];
            bool kid = trade == Trade.Kid, wife = trade == Trade.Wife;
            var look = new Look { Plain = true, File = kid ? "dw_kid" : wife ? "dw_wife" : "dw_hewer", Habits = kid ? "Kid" : wife ? "Wife" : "Hewer", Gait = kid ? "Kid" : wife ? "Wife" : "Hewer", Scale = kid ? 0.66f : 0.97f };
            if (kid) look.Wave = look.Cheer; // машут взрослые, ребёнок прыгает
            look.Dyes = new[] { MeshKit.Hex(dyes[i * 2]), MeshKit.Hex(dyes[i * 2 + 1]) };
            look.Kit = new List<Worn> { new Worn { Model = Env(kid ? "wear_sword" : wife ? "wear_broom" : land == 1 || land == 4 ? "wear_hammer" : "wear_axe"), Bone = "Wrist.R", Fitted = true } };
            look.Kit.Add(new Worn { Model = Env((kid ? "wear_lid" : wife ? "wear_veil" : "wear_cap") + land), Bone = "Head", Fitted = true });
            if (trade == Trade.Hewer) look.Kit.Add(new Worn { Model = Env("wear_pack" + land), Bone = "Chest", Fitted = true });
            return dwellers[i] = look;
        }

        /// <summary>Каменный исполин, в которого превращается ведущий.</summary>
        public static readonly Look Titan = new Look { File = "titan", Ends = Ending.Embers, Gait = "Titan", Maw = 28, Idle = "GuardTitan", Hurt = "HitTitan", Stand = "StandTitan", Cheer = "CheerTitan", Attacks = new[] { "Maul", "Swat" }, Special = "Quake", Lead = 0.46f, Fists = 0.44f };
        /// <summary>Он же, пока алтарь спит: холодный камень во мху, стоит только в своём окне.</summary>
        public static readonly Look Idol = new Look { File = "titan_idol", Ends = Ending.Embers, Gait = "Titan", Maw = 28, Idle = "GuardTitan", Hurt = "HitTitan", Stand = "StandTitan", Cheer = "CheerTitan", Attacks = new[] { "Maul", "Swat" }, Special = "Quake", Lead = 0.46f, Fists = 0.44f };

        /// <summary>Клетки: у каждой земли своя.</summary>
        static readonly Look[] cages = { new Look { File = "cage0" }, new Look { File = "cage1" }, new Look { File = "cage2" }, new Look { File = "cage3" }, new Look { File = "cage4" }, new Look { File = "cage5" } };
        static Mesh padlock;

        /// <summary>Замок с цепями для клетки, которую ещё нельзя открыть.</summary>
        public static Mesh Lock
        {
            get
            {
                if (padlock != null) return padlock;
                var k = new MeshKit();
                Color steel = MeshKit.Hex(0x8C99A8), gold = MeshKit.Hex(0xE8A33A), dark = MeshKit.Hex(0x2A2118);
                const float front = -0.98f;
                for (int side = -1; side <= 1; side += 2)
                    for (int i = -6; i <= 6; i++)
                    {
                        // Звенья через одно повёрнуты, чтобы полоса читалась цепью
                        float t = i / 6f;
                        k.Box(new Vector3(t * 0.86f, 1.12f + t * side * 0.72f, front + t * t * 0.1f), i % 2 == 0 ? new Vector3(0.17f, 0.1f, 0.05f) : new Vector3(0.15f, 0.045f, 0.1f), steel, 1f, Quaternion.Euler(0, 0, side * 40));
                    }
                k.Box(new Vector3(0, 1f, front - 0.1f), new Vector3(0.52f, 0.42f, 0.2f), gold, 1f);
                k.Box(new Vector3(0, 1.2f, front - 0.1f), new Vector3(0.56f, 0.06f, 0.23f), MeshKit.Shade(gold, 0.75f), 1f);
                k.Box(new Vector3(0, 0.98f, front - 0.21f), new Vector3(0.07f, 0.17f, 0.03f), dark, 1f);
                for (int i = 0; i < 9; i++)
                {
                    float a = Mathf.PI * i / 8f;
                    k.Box(new Vector3(Mathf.Cos(a) * 0.16f, 1.3f + Mathf.Sin(a) * 0.18f, front - 0.1f), new Vector3(0.085f, 0.09f, 0.085f), steel, 1f, Quaternion.Euler(0, 0, i * 22.5f));
                }
                return padlock = k.Build("lock");
            }
        }

        /// <summary>Кайма на попоне меченого зверя.</summary>
        public static readonly Color Trim = MeshKit.Hex(0xF0BE4E);

        /// <summary>Цвет героя: его носят меченые звери.</summary>
        public static Color Cloth(string hero)
        {
            switch (hero)
            {
                case "iskra": return MeshKit.Hex(0x2F52B8);
                case "lisa": return MeshKit.Hex(0x4C9A42);
                case "veresk": return MeshKit.Hex(0x9450C0);
                case "grom": return MeshKit.Hex(0x7F92B4);
                case "klyk": return MeshKit.Hex(0x8A5A34);
                case "sever": return MeshKit.Hex(0x5FB6EC);
                case "yara": return MeshKit.Hex(0x14A59C);
                case "vikhr": return MeshKit.Hex(0x4559D0);
                case "zola": return MeshKit.Hex(0xD8325E);
                case "mara": return MeshKit.Hex(0x7A3CA8);
                case "voron": return MeshKit.Hex(0x34446E);
                default: return MeshKit.Hex(0xA81E20);
            }
        }

        /// <summary>Кто ходит в своём уборе и у кого под ним отдельные волосы или лицо: их видно, когда вместо убора надет шлем.</summary>
        static readonly HashSet<string> hats = new HashSet<string> { "grom", "lisa", "veresk", "sever", "yara", "vikhr", "zola", "bulat", "mara", "voron" }, unders = new HashSet<string> { "vikhr", "bulat" }, brims = new HashSet<string> { "veresk", "voron", "sever" };

        public static Look Hero(string id)
        {
            Look look = heroes[id];
            if (look.Kit == null && hats.Contains(id)) look.Kit = new List<Worn> { new Worn { Model = Env("hat_" + id), Bone = "Head", Fitted = true, Own = true, Brim = brims.Contains(id) } };
            return look;
        }

        /// <summary>Что на голове у героя до шлема отряда: свой убор или то, что под ним.</summary>
        public static void Head(string id, bool helmet, List<Worn> to)
        {
            if ((helmet ? unders : hats).Contains(id)) to.Add(new Worn { Model = Env((helmet ? "under_" : "hat_") + id), Bone = "Head", Fitted = true, Own = true, Brim = !helmet && brims.Contains(id) });
        }
        /// <summary>Что прячет шлем. Те же числа в SHELLS из art/helms.py. У ледяного венца темя открыто, и прятать под него нечего.</summary>
        static readonly Dictionary<string, Shell> shells = new Dictionary<string, Shell>
        {
            { "cap", new Shell { Front = 1.75f, Back = 1.6f, Top = 1.885f } },
            { "bearhood", new Shell { Front = 1.8f, Back = 1.52f, Top = 1.9f } },
            { "sandcrown", new Shell { Front = 1.765f, Back = 1.515f, Top = 1.885f } },
            { "wyrmhelm", new Shell { Front = 1.8f, Back = 1.53f, Top = 1.9f } },
            { "hornskull", new Shell { Front = 1.8f, Back = 1.51f, Top = 1.9f } },
        };
        public static Shell Shell(string helmet) { Shell s; return shells.TryGetValue(helmet, out s) ? s : null; }

        public static Look Pet(string id) { return pets[id]; }

        static readonly Dictionary<EnemyDef, Look> found = new Dictionary<EnemyDef, Look>();

        public static Look Enemy(EnemyDef def)
        {
            Look look;
            if (found.TryGetValue(def, out look)) return look;
            found[def] = look = Search(def);
            look.Plain = def.Body != Body.Cage && System.Array.IndexOf(Content.TowerBosses, look.File) < 0;
            return look;
        }

        static Look Search(EnemyDef def)
        {
            // Меченый, золотой зверь из VIP-зоны и хранитель самоцвета берут модель обычного, цвет добавляет Actor.Gild
            Look look;
            foreach (var r in Content.Raids) if (def.Id == r.Foot || def.Id == r.Lead) return Raider(def.Land, def.Id == r.Lead);
            string id = def.Kin != null ? def.Kin : def.Id.StartsWith("gold_") ? def.Id.Substring(5) : def.Gem > 0 ? def.Id.Substring(6) : def.Id == "cutthroat" ? "bandit" : def.Id;
            return def.Body == Body.Cage || !enemies.TryGetValue(id, out look) ? cages[def.Land] : look;
        }

        /// <summary>Чьим телом ходят рядовой и вожак ватаги каждой земли.</summary>
        static readonly string[] bands = { "bandit", "bandit", "imp", "imp", "raider", "raider", "goblin", "rider", "zealot", "zealot", "skeleton", "graveguard" };

        /// <summary>Ватага, что идёт на посёлок: у рядовых за спиной вымпел, у вожака знамя, свободная левая рука держит факел.</summary>
        static Look Raider(int land, bool leads)
        {
            string body = bands[land * 2 + (leads ? 1 : 0)];
            Look of = enemies[body];
            var look = new Look { Of = of, File = of.File, Idle = of.Idle, Stand = of.Stand, Eases = of.Eases, Cheer = of.Cheer, Walk = of.Walk, Run = of.Run, Attacks = of.Attacks, Special = of.Special, Lead = of.Lead, Ends = of.Ends, Hurt = of.Hurt, Maw = of.Maw, Fists = of.Fists };
            look.Kit = new List<Worn> { new Worn { Model = Env((leads ? "wear_banner" : "wear_flag") + land), Bone = body == "rider" ? "Rider" : "Chest" } };
            if (body == "bandit" || body == "imp") look.Kit.Add(new Worn { Model = Env("wear_torch"), Bone = "Wrist.L" });
            return look;
        }

        static readonly Dictionary<string, StaticModel> env = new Dictionary<string, StaticModel>();

        /// <summary>Модель окружения или снаряда по имени файла из Models/env.</summary>
        public static StaticModel Env(string name)
        {
            StaticModel m;
            if (!env.TryGetValue(name, out m)) env[name] = m = ModelFiles.ReadStatic(name);
            return m;
        }

        /// <summary>За что держится то, что добавляет каждая звезда: наплечники, украшенное оружие, знак на плаще, венец, крылья. Правила записи — у Worn.</summary>
        static readonly string[] starBones = { "Shoulder.*", "Wrist.R", "", "Head", "Chest" };
        /// <summary>Те, у кого иначе: у Искры наручи и ворот, у Лисы лук в левой руке и хвосты, у Вихря кольца на обеих руках.</summary>
        static readonly Dictionary<string, string> starOwn = new Dictionary<string, string>
        {
            { "iskra2", "LowerArm.*" }, { "iskra4", "Chest" }, { "lisa2", "Wrist.L" }, { "lisa3", "Cape2" }, { "lisa5", "Body" }, { "vikhr2", "Hold.*" },
        };

        /// <summary>Добавляет к вещам всё, что герой получил за звёзды. Венец звезды под шлем не лезет, поэтому в шлеме его нет.</summary>
        public static void Stars(string hero, int stars, bool helmet, List<Worn> to)
        {
            for (int i = 0; i < stars && i < starBones.Length; i++)
            {
                string bone, key = hero + (i + 1);
                if (!starOwn.TryGetValue(key, out bone)) bone = starBones[i];
                if (helmet && bone == "Head") continue;
                to.Add(new Worn { Model = Env("star_" + hero + "_" + (i + 1)), Bone = bone, Fitted = true, Brim = hero == "sever" && (i == 1 || i == 3) });
            }
        }

        /// <summary>Каким светом горит герой с пятью звёздами.</summary>
        public static Color StarGlow(string hero)
        {
            switch (hero)
            {
                case "lisa": return MeshKit.Hex(0xFFD24A);
                case "veresk": return MeshKit.Hex(0x9CF07A);
                case "grom": return MeshKit.Hex(0x5AB4FF);
                case "klyk": return MeshKit.Hex(0xFF5A4A);
                case "sever": return MeshKit.Hex(0x9FE8FF);
                case "yara": return MeshKit.Hex(0xFFC23A);
                case "vikhr": return MeshKit.Hex(0x9CF0DC);
                case "mara": return MeshKit.Hex(0x5CFFD2);
                case "voron": return MeshKit.Hex(0xFFB43A);
                default: return MeshKit.Hex(0xFF8A2A);
            }
        }

        static readonly string[] shaded = { "tree", "pine", "snowpine", "bush", "stump", "palm", "cactus", "thorn", "sandrock", "pillar", "willow", "yew" };

        /// <summary>Лёгкий двойник для тени. null — модель и так простая, тень отбрасывает она сама.</summary>
        public static StaticModel Shade(string name)
        {
            foreach (string s in shaded) if (name.StartsWith(s)) return Env(name + "_s");
            return null;
        }

        public static Mesh Shot(string look)
        {
            switch (look)
            {
                case "lisa": case "klyk": case "imp_archer": case "veresk": case "sever": case "spirit": case "vikhr": case "cactusman": case "djinn": case "zola": case "cinder": case "salamander": case "dragon": case "mara": case "voron": case "bonearcher": case "bonemage": case "ghost": case "necro": return Env("shot_" + look).Mesh;
                case "fawn": case "fire": return Env("shot_spirit").Mesh; // цвет добавляет Fx
                case "drake": return Env("shot_salamander").Mesh;
                case "bowman": return Env("shot_klyk").Mesh;
                case "skull": return Env("shot_bonemage").Mesh;
                default: return Env("shot_lisa").Mesh;
            }
        }
    }
}
