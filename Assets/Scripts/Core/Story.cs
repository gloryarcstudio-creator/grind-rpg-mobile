namespace Ember.Core
{
    /// <summary>Житель у очага: даёт задания и советы, а после победы над боссом своей локации дарит кристаллы.</summary>
    public class FolkDef
    {
        public string Id;
        string name, trade;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public string Trade { get { return Lang.T(trade); } set { trade = value; } }
        /// <summary>У какого очага он живёт и где стоит относительно огня.</summary>
        public int Hearth;
        public V2 Off;
        /// <summary>За победу над кем благодарит, что говорит и сколько кристаллов дарит.</summary>
        public string Boss;
        public int Gift;
        string[] thanks;
        public string[] Thanks { get { return Lang.T(thanks); } set { thanks = value; } }
        /// <summary>Короткие советы: появляются над головой, когда говорить не о чем.</summary>
        string[] hints;
        public string[] Hints { get { return Lang.T(hints); } set { hints = value; } }
    }

    /// <summary>Разговор, с которого начинается задание. Пока он не состоялся, задание ждёт.</summary>
    public class TalkDef
    {
        public int Quest, Folk;
        string[] lines;
        public string[] Lines { get { return Lang.T(lines); } set { lines = value; } }
    }

    /// <summary>Место внутри локации: при входе показывается название, оружие врагов и их слабость. Rim — за сколько метров до края.</summary>
    public class PlaceDef
    {
        string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public V2 At;
        public float R, Rim;
    }

    /// <summary>Все слова игры, которые говорят жители, и названия мест.</summary>
    public static class Story
    {
        /// <summary>С какого расстояния начинается разговор.</summary>
        public const float TalkRadius = 2.1f;
        /// <summary>Сколько секунд название места не повторяется после ухода из него.</summary>
        public const float PlaceAgain = 120;

        public const int Miron = 0, Rada = 1, Marta = 2, Toivo = 3, Zarina = 4, Kuzma = 5, Savva = 6;

        public static readonly FolkDef[] Folk =
        {
            new FolkDef
            {
                Id = "miron", Name = "Дед Мирон", Trade = "лесник", Hearth = 0, Off = new V2(1.9f, 1.3f),
                Hints = new[] { "В драке костёр не лечит. Сперва оторвись от погони", "Зверь встаёт снова не больше шести раз за день", "Семь самоцветов, и алтарь за лагерем проснётся" },
            },
            new FolkDef
            {
                Id = "rada", Name = "Рада", Trade = "дозорная", Hearth = 1, Off = new V2(-1.9f, 1.2f), Boss = "bear", Gift = 15,
                Thanks = new[] { "Шатун повержен! Слышишь, как тихо стало?", "Возьми кристаллы. Берегла на чёрный день, а он, похоже, прошёл." },
                Hints = new[] { "Сундуки прячут в стороне от тропы", "Зелёный знак у врага: этим его и бей", "Копишь копии героя, у него растут звёзды" },
            },
            new FolkDef
            {
                Id = "marta", Name = "Марта", Trade = "рудокоп", Hearth = 2, Off = new V2(-2f, 1.2f), Boss = "golem", Gift = 20,
                Thanks = new[] { "Голем рассыпался? То-то гул на всю каменоломню стоял!", "Держи кристаллы из старой жилы. Заслужили." },
                Hints = new[] { "Стрелки боятся ближнего боя, подходи вплотную", "Черепаху бей клинком: стрелы от панциря отскакивают", "Броня бывает трёх видов. Собирай все" },
            },
            new FolkDef
            {
                Id = "toivo", Name = "Тойво", Trade = "следопыт", Hearth = 3, Off = new V2(2f, 1.2f), Boss = "frost", Gift = 30,
                Thanks = new[] { "Слышишь? Капель. Я уж забыл, как она звучит.", "Это вам. Лежало во льду, теперь пригодится." },
                Hints = new[] { "Духа метели берут стрелы, магию он пьёт как воду", "Йети боится магии, а стрел не замечает", "Сову клинком не достать, зови лучников" },
            },
            new FolkDef
            {
                Id = "zarina", Name = "Зарина", Trade = "караванщица", Hearth = 4, Off = new V2(-2f, 1.2f), Boss = "king", Gift = 40,
                Thanks = new[] { "Царь-скорпион пал! Караваны снова пойдут на север.", "Примите дар песков. А ворота за ареной открылись, оттуда тянет дымом." },
                Hints = new[] { "Скорпиона берёт только магия", "Попал в яд, сразу выходи из лужи", "Верблюды у оазиса сытые, с них много здоровья" },
            },
            new FolkDef
            {
                Id = "kuzma", Name = "Кузьма", Trade = "кузнец", Hearth = 5, Off = new V2(2f, 1.3f), Boss = "dragon", Gift = 60,
                Thanks = new[] { "Огнекрыл пал! Горн мой снова дышит ровно, слышите?", "Кристаллы ковал для короля, да короля нет. Берите вы. А за логовом ворота открылись, оттуда тянет сыростью." },
                Hints = new[] { "Гейзер сперва гудит. Услышал, отойди и замани туда врага", "Дракон вдохнул: беги вбок, не назад", "Через лаву два моста. Восточный тише" },
            },
            new FolkDef
            {
                Id = "savva", Name = "Савва", Trade = "могильщик", Hearth = 6, Off = new V2(-2f, 1.2f), Boss = "necro", Gift = 80,
                Thanks = new[] { "Тихо стало. Впервые за три года лопата моя без дела стоит.", "Возьмите, это люди на помин оставили. Им теперь спится. А в чёрном кольце портал зажёгся." },
                Hints = new[] { "Скелета бей клинком: стрела меж рёбер пролетает", "Плакальщицу клинок не берёт, она как дым", "Земля позеленела, значит, из неё сейчас кто-то вылезет" },
            },
        };

        /// <summary>Разговоры первого круга. Quest — номер задания в Content.Quests.</summary>
        public static readonly TalkDef[] Talks =
        {
            new TalkDef { Quest = 0, Folk = Miron, Lines = new[]
            {
                "Искра! Живая! А я уж думал, Стужа и тебя забрала.",
                "Огни в долине погасли один за другим. Зверь озверел, друзья твои сидят по клеткам.",
                "Начни с малого, побей зверьё у лагеря. Каждая победа прибавит вам сил навсегда.",
            } },
            new TalkDef { Quest = 4, Folk = Rada, Lines = new[]
            {
                "Огонь! Третью ночь сижу тут в темноте. Спасибо, что дошла.",
                "Я Рада, дозорная. Волки обложили тропу, без боя к воротам не пройти.",
                "Прогоните стаю. А станет туго, возвращайтесь сюда: огонь лечит, когда рядом не дерутся.",
            } },
            new TalkDef { Quest = 5, Folk = Rada, Lines = new[]
            {
                "Вой стих. Хорошо работаете!",
                "Теперь главное. Ворота в каменоломню сторожит Шатун. Пока он жив, замки на клетках не откроются.",
                "Увидишь на земле красный круг, сразу уходи из него. Удачи!",
            } },
            new TalkDef { Quest = 10, Folk = Marta, Lines = new[]
            {
                "О, живые люди! Марта, рудокоп. Была у нас бригада, остались я да кирка.",
                "В отвалах завелись каменные жуки. Клинок о них тупится, стрелы отскакивают.",
                "А вот магию они не держат. Берите Вереск и покажите им!",
            } },
            new TalkDef { Quest = 15, Folk = Toivo, Lines = new[]
            {
                "Тише ступайте, снег тут всё слышит. Я Тойво, следопыт.",
                "Вся эта зима от одного хозяина. Сидит на севере, у самых ворот, и дышит холодом.",
                "Магия его почти не берёт. Ведите тех, кто бьёт клинком и стрелой.",
            } },
            new TalkDef { Quest = 18, Folk = Zarina, Lines = new[]
            {
                "Путники! Садитесь к огню, вода у нас ещё есть.",
                "Я Зарина, вожу караваны. Вернее, водила: тропу забрал Царь-скорпион.",
                "В клетке неподалёку сидит Яра, лучшее копьё песков. Освободите её, с ней будет легче.",
            } },
            new TalkDef { Quest = 23, Folk = Kuzma, Lines = new[]
            {
                "Стойте! А, люди. Думал, опять псы. Кузьма я, кузнец.",
                "Гору занял Огнекрыл. Дышит так, что скалы текут, а звери вокруг сами стали как угли.",
                "Разожгите очаг у кузницы, без него тут не выжить. И не стойте у трещин: из них бьёт огонь.",
            } },
            new TalkDef { Quest = 27, Folk = Kuzma, Lines = new[]
            {
                "Мосты ваши, горн ваш. Остался сам хозяин.",
                "Перед огнём он вдыхает, и земля краснеет. Уходите вбок. А раненый взлетит и станет бросать огонь сверху.",
                "Магия его только греет, а вот стрелы под чешую входят славно. Ну, с богом!",
            } },
            new TalkDef { Quest = 30, Folk = Savva, Lines = new[]
            {
                "Живые! Отойди от огня, дай погляжу... И впрямь живые. Савва я, могильщик.",
                "Хоронил я их честь по чести, а они встают. Морок поднимает, некромант. Ему солдаты нужны.",
                "Начните с рядов у ворот. Скелеты там бродят, клинок их берёт, а стрелы нет.",
            } },
            new TalkDef { Quest = 33, Folk = Savva, Lines = new[]
            {
                "Остался сам Морок. Стоит в своём круге, шепчет, и земля под ним дышит.",
                "Пока слуги его на ногах, раны он на них перекладывает. Сперва бей слуг, потом его.",
                "Увидишь руки из-под земли, сходи с дорожки. Схватят, не убежишь. Ну, свидимся.",
            } },
        };

        /// <summary>Разговоры второго и следующих кругов. Quest — номер задания в Content.CircleQuests.</summary>
        public static readonly TalkDef[] CircleTalks =
        {
            new TalkDef { Quest = 0, Folk = Miron, Lines = new[] { "Снова ты, Искра? Значит, круг замкнулся, и огни опять погасли.", "Зверь окреп, но и ты не та, что прежде. Разомнитесь на тропе." } },
            new TalkDef { Quest = 2, Folk = Rada, Lines = new[] { "Стая вернулась, и зубы у неё длиннее.", "Прогоните волков. А там и Шатун проснётся." } },
            new TalkDef { Quest = 5, Folk = Marta, Lines = new[] { "Жуки нарастили панцирь вдвое толще. А магию всё равно не держат.", "Побейте их, пока Голем не собрался заново." } },
            new TalkDef { Quest = 8, Folk = Toivo, Lines = new[] { "Стужа не умирает. Она отступает и ждёт.", "Прогоните её хозяина ещё раз. Дорогу вы знаете." } },
            new TalkDef { Quest = 10, Folk = Zarina, Lines = new[] { "Скорпионы злее, пески горячее. Но караван опять ждёт.", "Расчистите тропу, и я угощу всех чаем." } },
            new TalkDef { Quest = 13, Folk = Kuzma, Lines = new[] { "Опять гудит гора. Огнекрыл вылупился заново, злее прежнего.", "Огневиков стало как искр из-под молота. Берите лучников и гасите." } },
            new TalkDef { Quest = 16, Folk = Savva, Lines = new[] { "Опять копаю, опять встают. Морок вернулся и привёл плакальщиц.", "От их голоса у меня лопата из рук валится. Стрелой их, издалека." } },
        };

        /// <summary>Локации по номеру Map.ZoneOf.</summary>
        static readonly string[] lands = { "Рыжий лес", "Старая каменоломня", "Снежный перевал", "Знойные пески", "Огненная гора", "Старый погост" };
        public static string[] Lands { get { return Lang.T(lands); } }

        /// <summary>Прозвище босса: его видно, когда он впервые выходит к отряду.</summary>
        public static string BossTitle(string id)
        {
            switch (id)
            {
                case "bear": return Lang.T("Хозяин Рыжего леса");
                case "golem": return Lang.T("Сердце каменоломни");
                case "frost": return Lang.T("Владыка перевала");
                case "king": return Lang.T("Повелитель песков");
                case "dragon": return Lang.T("Пламя горы");
                default: return Lang.T("Некромант старого погоста");
            }
        }

        public static readonly PlaceDef[] Places =
        {
            new PlaceDef { Name = "Кабанья чаща", At = new V2(-12, 13), R = 6 },
            new PlaceDef { Name = "Волчий холм", At = new V2(9, 20), R = 6 },
            new PlaceDef { Name = "Волчья балка", At = new V2(-9.5f, 28.5f), R = 4.5f },
            new PlaceDef { Name = "Берлога Шатуна", At = new V2(1, 29.5f), R = 6 },
            new PlaceDef { Name = "Тихое озеро", At = new V2(17.2f, 28.6f), R = 5 },

            new PlaceDef { Name = "Пепельный лагерь", At = new V2(-14, 48), R = 6.5f },
            new PlaceDef { Name = "Дымные ямы", At = new V2(17, 55), R = 6 },
            new PlaceDef { Name = "Застава стрелков", At = new V2(18, 67), R = 6 },
            new PlaceDef { Name = "Жучий отвал", At = new V2(5, 58), R = 5.5f },
            new PlaceDef { Name = "Зал Голема", At = new V2(0, 73.5f), R = 5.5f },
            new PlaceDef { Name = "Сад статуй", At = new V2(-5, 58.2f), R = 4.2f },

            new PlaceDef { Name = "Волчий склон", At = new V2(-11, 91), R = 6.5f },
            new PlaceDef { Name = "Поляна метелей", At = new V2(14, 90), R = 6.5f },
            new PlaceDef { Name = "Логово йети", At = new V2(-19, 98), R = 5.5f },
            new PlaceDef { Name = "Ледяная чаща", At = new V2(15, 108), R = 5.5f },
            new PlaceDef { Name = "Трон Стужи", At = new V2(0, 117), R = 6 },
            new PlaceDef { Name = "Ледяное зеркало", At = new V2(-10.4f, 114.4f), R = 3.6f },

            new PlaceDef { Name = "Вараньи дюны", At = new V2(-14, 135), R = 6.5f },
            new PlaceDef { Name = "Скорпионья низина", At = new V2(-17, 146), R = 6 },
            new PlaceDef { Name = "Колючий сад", At = new V2(6, 151), R = 5.5f },
            new PlaceDef { Name = "Миражи джиннов", At = new V2(13, 157), R = 5.5f },
            new PlaceDef { Name = "Древние гробницы", At = new V2(-20, 159), R = 5 },
            new PlaceDef { Name = "Арена Царя", At = new V2(0, 160.5f), R = 5.5f },

            new PlaceDef { Name = "Кости праотца", At = new V2(-9.5f, 172.6f), R = 4.6f },
            new PlaceDef { Name = "Псовая балка", At = new V2(-14, 183), R = 5.5f },
            new PlaceDef { Name = "Саламандров брод", At = new V2(13, 184), R = 5.5f },
            new PlaceDef { Name = "Танец огневиков", At = new V2(-9, 196), R = 5.5f },
            new PlaceDef { Name = "Жучье пекло", At = new V2(21.5f, 186.3f), R = 5f },
            new PlaceDef { Name = "Погасший горн", At = new V2(-20, 207), R = 5 },
            new PlaceDef { Name = "Логово Огнекрыла", At = new V2(0, 203.5f), R = 6 },

            new PlaceDef { Name = "Старая часовня", At = new V2(13.5f, 222.2f), R = 5 },
            new PlaceDef { Name = "Скелетовы ряды", At = new V2(-16, 221), R = 6 },
            new PlaceDef { Name = "Застава лучников", At = new V2(-15, 231), R = 5 },
            new PlaceDef { Name = "Роща плакальщиц", At = new V2(13, 244), R = 5.5f },
            new PlaceDef { Name = "Скотобойня", At = new V2(20.5f, 218), R = 5 },
            new PlaceDef { Name = "Круг Морока", At = new V2(0, 249.5f), R = 6 },
        };
    }
}
