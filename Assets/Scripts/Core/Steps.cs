using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Чем занять отряд, пока босс ему не по силам. Новые виды дописываются в конец: номер шага лежит в сохранении.</summary>
    public enum StepKind { Hunt, Rout, Shrine, Boon, Mark, Floor }

    /// <summary>Шаг подготовки к боссу: короткое дело на две-три минуты с наградой.</summary>
    public class StepDef
    {
        public StepKind Kind;
        /// <summary>Кого победить (null — любого зверя этой земли) или номер святыни.</summary>
        public string Target;
        public int Count = 1;
        string text;
        public string Text { get { return Lang.T(text); } set { text = value; } }
    }

    public static partial class Content
    {
        // ---------- Подготовка к боссу ----------
        /// <summary>Кристаллы за шаг: столько в лесу и на один больше с каждой следующей землёй.</summary>
        public const int StepCrystals = 4;
        /// <summary>
        /// Сколько силы даёт сам шаг: доля от того, что дали побеждённые в нём звери, по числу на землю. В поздних землях больше:
        /// идти за стрелкой должно быть выгоднее, чем охотиться без цели. Остальные шаги дают здоровье, как столько-то мирных зверей.
        /// </summary>
        public static readonly float[] StepGift = { 0.6f, 0.6f, 0.7f, 0.8f, 1f, 1.2f };
        public const int StepBeasts = 4;
        /// <summary>Готовность, при которой отряд снова отправляют готовиться: чуть меньше единицы, чтобы задание не мигало.</summary>
        public const float StepAgain = 0.95f;
        /// <summary>
        /// Готовый отряд проиграл врагу задания или отступил, и тот залечил раны: в расчёте готовности что-то не сошлось, чаще всего удары не удаётся обойти.
        /// С каждым разом игра просит шансов во столько раз больше и снова даёт шаги с наградой, но не больше стольких раз и не чаще, чем раз в столько секунд.
        /// </summary>
        public const float SetbackStep = 1.3f, SetbackPause = 45, SetbackHurt = 0.9f;
        public const int SetbackMost = 4;
        /// <summary>
        /// Когда отряд отошёл, босс ждёт столько секунд и залечивает такую долю здоровья в секунду. Отскочить от удара или обежать камень можно,
        /// бой продолжится с того же места, а сбегать к костру и обратно он не даст: за это время раны затянутся.
        /// </summary>
        public const float BossRest = 8, BossHeal = 0.08f;
        /// <summary>Сколько секунд ждать, пока шаг сдвинется. Не хочет игрок в Башню или в лагерь — предложим другое дело.</summary>
        public const float StepPatience = 150;
        /// <summary>С какими шансами в Башне шаг ведёт на её этаж.</summary>
        public const float StepFloor = 1.2f;

        /// <summary>Насколько дальше своего взгляда враг замечает, что бьют соседа: сосед в драке сходит с места, да и отряд шире одного героя.</summary>
        public const float PackReach = 1f;
        /// <summary>Враги задания в стольких метрах от намеченного живут одной кучкой: годится любой.</summary>
        public const float PreyNear = 8;
        /// <summary>Какая доля ударов стаи доходит до отряда: враги гибнут по одному и мешают друг другу.</summary>
        public const float PackPain = 0.62f;
        /// <summary>Какой доли обычных для стаи шансов хватает против лагеря вокруг клетки: у ворот его людей бьют по одному. Число снято с боёв, проверка — Tests packs.</summary>
        public const float CampNeed = 0.5f;
        /// <summary>И при каких за стаю можно браться по дороге: отряд победит и не потеряет больше двух третей здоровья.</summary>
        public const float PackFair = 1.5f;

        static StepDef Hunt(string who, int count, string text) { return new StepDef { Kind = StepKind.Hunt, Target = who, Count = count, Text = text }; }
        static StepDef Shrine(int i, string text) { return new StepDef { Kind = StepKind.Shrine, Target = i.ToString(), Text = text }; }
        static StepDef Rout(string text) { return new StepDef { Kind = StepKind.Rout, Text = text }; }

        /// <summary>Общие для всех земель шаги.</summary>
        static readonly StepDef
            boon = new StepDef { Kind = StepKind.Boon, Text = "Вырасти дар на Древе душ" },
            mark = new StepDef { Kind = StepKind.Mark, Text = "Победи меченого зверя" },
            floor = new StepDef { Kind = StepKind.Floor, Text = "Пройди этаж Башни боссов" };

        /// <summary>Когда по списку идти не к кому: просто охота.</summary>
        public static readonly StepDef WildHunt = Hunt(null, 8, "Победи зверей этой земли");
        /// <summary>Здешние сегодня уже не вернутся: охота в земле, что осталась позади.</summary>
        public static readonly StepDef PastHunt = Hunt(null, 10, "Победи зверей прошлой земли");

        /// <summary>
        /// Что делать перед боссом, по порядку. Дело, которое сейчас не выполнить, пропускается: зверь не вернулся, святыня сегодня молчит.
        /// Ключ — цель задания. Работает в каждом круге. Шагов у одного босса не больше тридцати: сделанные помнятся по битам.
        /// </summary>
        public static readonly Dictionary<string, StepDef[]> Paths = new Dictionary<string, StepDef[]>
        {
            { "bear", new[] { Hunt("sheep", 5, "Победи овец"), Hunt("boar", 4, "Победи кабанов"), Hunt("wolf", 4, "Победи волков"), Shrine(0, "Загляни к Тихому озеру"), Hunt("fir", 4, "Сруби молодые ели"),
                Hunt("grouse", 4, "Победи глухарей"), Rout("Разгроми логово разбойников"), Hunt("deer", 3, "Победи оленей"), mark, Hunt("sheep", 5, "Победи овец") } },
            // сначала мирные звери: к кабанам новичок приходит уже окрепшим
            { "wolf", new[] { Hunt("sheep", 4, "Победи овец"), Hunt("rabbit", 4, "Победи кроликов"), Hunt("boar", 3, "Победи кабанов"), Hunt("grouse", 4, "Победи глухарей"), Hunt("deer", 2, "Победи оленей"), Hunt("boar", 3, "Победи кабанов"), Hunt("grouse", 4, "Победи глухарей") } },
            { "beetle", new[] { Hunt("goat", 4, "Победи горных козлов"), Hunt("copper", 3, "Разбей медные жилы"), Hunt("imp", 3, "Победи пепельников"), Hunt("goat", 4, "Победи горных козлов"), Hunt("imp_archer", 3, "Победи стрелков") } },
            { "golem", new[] { Hunt("goat", 5, "Победи горных козлов"), Hunt("imp", 4, "Победи пепельников"), Shrine(1, "Загляни в Сад статуй"), Hunt("imp_archer", 4, "Победи стрелков"), Hunt("copper", 4, "Разбей медные жилы"), boon,
                Hunt("turtle", 3, "Победи каменных черепах"), mark, Rout("Разгроми лагерь разбойников"), Hunt("beetle", 3, "Победи каменных жуков"), Hunt("goat", 5, "Победи горных козлов"), Hunt("imp", 4, "Победи пепельников") } },
            { "frost", new[] { Hunt("ram", 5, "Победи снежных баранов"), Hunt("snowwolf", 4, "Победи снежных волков"), Shrine(2, "Загляни к Ледяному зеркалу"), Hunt("rime", 4, "Разбей ледяные друзы"), boon, Hunt("spirit", 4, "Победи духов метели"),
                mark, Rout("Разгроми стоянку северян"), Hunt("snowowl", 3, "Победи полярных сов"), floor, Hunt("yeti", 2, "Победи йети"), Hunt("ram", 5, "Победи снежных баранов"), Hunt("snowwolf", 4, "Победи снежных волков"), Hunt("spirit", 4, "Победи духов метели") } },
            // клетка Яры стоит посреди базара гоблинов, и это первое дело в пустыне: без подготовки отряд там гибнет
            { "cage_yara", new[] { Hunt("camel", 5, "Победи верблюдов"), Hunt("varan", 4, "Победи песчаных варанов"), Shrine(3, "Загляни в Колючий сад"), Hunt("cactusman", 4, "Победи кактусников"), Hunt("bloom", 3, "Сруби цветущие кактусы"),
                Hunt("camel", 5, "Победи верблюдов"), Hunt("djinn", 4, "Победи джиннов"), Hunt("varan", 4, "Победи песчаных варанов") } },
            { "scorpion", new[] { Hunt("camel", 5, "Победи верблюдов"), Hunt("varan", 4, "Победи песчаных варанов"), Hunt("cactusman", 4, "Победи кактусников"), Hunt("camel", 5, "Победи верблюдов") } },
            { "tomb", new[] { Hunt("camel", 5, "Победи верблюдов"), Hunt("varan", 4, "Победи песчаных варанов"), Shrine(3, "Загляни в Колючий сад"), Hunt("cactusman", 4, "Победи кактусников"), Hunt("bloom", 3, "Сруби цветущие кактусы"),
                Hunt("djinn", 4, "Победи джиннов"), Hunt("camel", 5, "Победи верблюдов"), Hunt("varan", 4, "Победи песчаных варанов") } },
            { "king", new[] { boon, mark, Hunt("camel", 5, "Победи верблюдов"), Rout("Разгроми лагерь гоблинов"), Hunt("varan", 4, "Победи песчаных варанов"), floor, Hunt("sandowl", 3, "Победи пустынных сычей"), Hunt("djinn", 4, "Победи джиннов"),
                Hunt("sandturtle", 3, "Победи панцирников"), Shrine(3, "Загляни в Колючий сад"), Hunt("cactusman", 4, "Победи кактусников"), Hunt("camel", 5, "Победи верблюдов"), Hunt("scorpion", 3, "Победи скорпионов"), Hunt("varan", 4, "Победи песчаных варанов"), Hunt("tomb", 2, "Победи стражей гробницы") } },
            { "hound", new[] { Hunt("ashgoat", 5, "Победи пепельных туров"), Hunt("salamander", 4, "Победи саламандр"), Hunt("glass", 3, "Разбей глыбы обсидиана"), Hunt("ashgoat", 5, "Победи пепельных туров") } },
            { "stoker", new[] { Hunt("ashgoat", 5, "Победи пепельных туров"), Hunt("salamander", 4, "Победи саламандр"), Shrine(4, "Загляни к Костям праотца"), Hunt("glass", 3, "Разбей глыбы обсидиана"), Hunt("cinder", 4, "Победи огневиков"),
                Hunt("ashgoat", 5, "Победи пепельных туров"), Hunt("hound", 4, "Победи угольных псов"), Hunt("salamander", 4, "Победи саламандр") } },
            { "dragon", new[] { boon, mark, Hunt("ashgoat", 5, "Победи пепельных туров"), Rout("Разгроми лагерь у лавы"), Hunt("hound", 4, "Победи угольных псов"), floor, Hunt("lavabeetle", 3, "Победи лавовых жуков"), Hunt("salamander", 4, "Победи саламандр"),
                Hunt("ashowl", 3, "Победи неясытей"), Shrine(4, "Загляни к Костям праотца"), Hunt("cinder", 4, "Победи огневиков"), Hunt("ashgoat", 5, "Победи пепельных туров"), Hunt("lavaturtle", 3, "Победи панцирников"), Hunt("hound", 4, "Победи угольных псов"), Hunt("stoker", 2, "Победи горновых") } },
            { "skeleton", new[] { Hunt("paledeer", 5, "Победи бледных оленей"), Hunt("bonearcher", 4, "Победи костяных лучников"), Hunt("shroom", 3, "Сруби грибы-светляки"), Hunt("paledeer", 5, "Победи бледных оленей") } },
            { "butcher", new[] { Hunt("paledeer", 5, "Победи бледных оленей"), Hunt("bonearcher", 4, "Победи костяных лучников"), Shrine(5, "Загляни в старую часовню"), Hunt("shroom", 3, "Сруби грибы-светляки"), Hunt("skeleton", 4, "Победи скелетов"),
                Hunt("paledeer", 5, "Победи бледных оленей"), Hunt("ghost", 4, "Победи плакальщиц"), Hunt("bonearcher", 4, "Победи костяных лучников") } },
            { "necro", new[] { boon, mark, Hunt("paledeer", 5, "Победи бледных оленей"), Rout("Разгроми двор нежити"), Hunt("skeleton", 4, "Победи скелетов"), floor, Hunt("gravebeetle", 3, "Победи могильных жуков"), Hunt("ghost", 4, "Победи плакальщиц"),
                Hunt("graveowl", 3, "Победи могильных сычей"), Shrine(5, "Загляни в старую часовню"), Hunt("bonearcher", 4, "Победи костяных лучников"), Hunt("paledeer", 5, "Победи бледных оленей"), Hunt("boneturtle", 3, "Победи костяных черепах"), Hunt("skeleton", 4, "Победи скелетов"), Hunt("butcher", 2, "Победи мясников") } },
        };

        /// <summary>
        /// При каких шансах (см. World.Odds) отряд считается готовым. Числа сняты с боёв: столько нужно, чтобы победить, уходя от ударов
        /// примерно в половине случаев. Проверка — Tests ready.
        /// </summary>
        public static float NeedFor(EnemyDef foe) { return foe.Boss ? Pace.BossNeed[foe.Land] : FoeNeed; }
        public const float FoeNeed = 3.8f;
        /// <summary>Для оценки боя: доля урона, которую не залечить на ходу, как часто достают удары по площади (в секунду) и какую часть боя рядом стоят слуги.</summary>
        public const float PainLeast = 0.2f, PainMoves = 0.08f, PainThralls = 0.6f;
    }

    /// <summary>Подготовка к боссу: насколько отряд готов и что делать прямо сейчас.</summary>
    public partial class World
    {
        /// <summary>Текущий шаг подготовки, null — готовиться не к чему или уже незачем.</summary>
        public StepDef Errand { get; private set; }
        public int ErrandCount { get; private set; }
        /// <summary>Готовность к цели задания, от 0 до 1. Единица, когда готовиться не нужно.</summary>
        public float Ready { get; private set; }
        /// <summary>У текущего задания есть противник, к которому готовятся: показывать полоску.</summary>
        public bool Preparing { get; private set; }

        const int WildStep = 99, PastStep = 98;
        static StepDef StepAt(StepDef[] path, int at) { return at == WildStep ? Content.WildHunt : at == PastStep ? Content.PastHunt : path[at]; }
        /// <summary>Враг задания, к которому вести: самый посильный, а не самый близкий.</summary>
        Enemy quarry;
        int errandQuest = -1, errandDone, errandAt = -1;
        bool readyTold, wasWeak;
        float errandIn, errandIdle, setbackIn;
        /// <summary>Сколько раз готовый отряд уже уступил врагу этого задания.</summary>
        public int Setbacks { get; private set; }
        /// <summary>Кого просит победить задание, null — никого.</summary>
        string Wants { get { var q = CurrentQuest; return q != null && q.Kind == QuestKind.KillId ? q.Target : null; } }

        /// <summary>Отряд уступил этому врагу. Правда — если он нужен заданию и отряд считался готовым: значит, готовиться придётся ещё. Возвращает, стало ли готовности мало.</summary>
        bool Setback(Enemy e)
        {
            if (e.Tower || e.Def.Id != Wants && !Keeps(e) || !Preparing || Ready < Content.StepAgain || Setbacks >= Content.SetbackMost || setbackIn > 0) return false;
            Setbacks++;
            setbackIn = Content.SetbackPause;
            Judge();
            if (Ready >= 1) return false; // запаса хватает и так
            readyTold = false;
            return true;
        }

        /// <summary>Этот враг стережёт клетку, которую просит открыть задание.</summary>
        bool Keeps(Enemy e) { return quarry != null && quarry.Def.Hero != null && e.Den >= 0 && Array.IndexOf(Mates(quarry), e.Index) >= 0; }

        /// <summary>Лагерь вокруг этой клетки, null — она стоит без охраны.</summary>
        public Den CampOf(Enemy cage)
        {
            if (cage.Def.Hero == null || cage.Def.Damage > 0) return null;
            foreach (var d in Map.Dens) if (d.Has(cage.Home)) return d;
            return null;
        }

        StepDef[] Path { get { StepDef[] p; var q = CurrentQuest; return q != null && q.Kind == QuestKind.KillId && Waiting == null && Content.Paths.TryGetValue(q.Target, out p) ? p : null; } }

        /// <summary>Сколько здоровья снимет один такой удар после брони, щита и даров.</summary>
        float Bite(float damage, DamageType type) { return Math.Max(damage * Content.MinHit, damage - Armor(type)) * (1 - GearPower(GearSlot.Shield)) * (1 - BoonPower(Boon.Bark)) * (1 - BlessPower(Bless.Guard)); }

        /// <summary>
        /// Во сколько раз дольше отряд простоит под ударами врага, чем враг под ударами отряда.
        /// Считает без уворотов и лечения, поэтому и меньше единицы — ещё не приговор. extra — урон в секунду сверх обычных ударов.
        /// </summary>
        float Odds(EnemyDef foe, float hp, float damage, float harder = 1, float extra = 0)
        {
            float hit = 0;
            foreach (var u in Party) hit += HeroDamage(u.Hero) * foe.Versus(u.Hero.Type) / Reload(u.Hero);
            float pain = Bite(damage, foe.Hits) / (foe.Cooldown + 0.5f) * harder + extra;
            // Раны, которые затягиваются на ходу, бой продлевают, но бессмертным отряд не делают
            return MaxHp / Math.Max(1, Math.Max(pain - Regen, pain * Content.PainLeast)) / (hp / Math.Max(1, hit));
        }

        /// <summary>Шансы против врага, который живёт на карте. У босса считаются и удары по площади, и веер, и слуги.</summary>
        public float Odds(Enemy e)
        {
            if (!e.Def.Boss) return Odds(e.Def, e.MaxHp, e.Damage);
            float extra = Bite(e.Damage * 2, e.Def.SlamHits) * Content.PainMoves * (FormOf(e) != null ? Content.PainForm : 1);
            if (e.Def.Thralls > 0 && thralls.Count > 0) extra += Bite(Content.CircleDamage(thralls[0].Def.Damage, thralls[0].Def.Land, Circle), DamageType.Melee) / (thralls[0].Def.Cooldown + 0.5f) * e.Def.Thralls * Content.PainThralls;
            return Odds(e.Def, e.MaxHp, e.Damage, e.Def.Volley > 1 ? 1.5f : 1, extra);
        }

        /// <summary>Готовность к бою с врагом. Шансы растут сразу и от здоровья, и от урона, поэтому берём корень: полоска идёт ровно.</summary>
        public float ReadyFor(Enemy e)
        {
            int n = 1;
            float odds = e.Def.Boss ? Odds(e) : PackOdds(e, out n);
            return Math.Min(1, (float)Math.Sqrt(odds / (n > 1 ? Pace.PackNeed[e.Def.Land] * (e.Def.Hero != null ? Content.CampNeed : 1) : Content.NeedFor(e.Def)) / (e.Def.Id == Wants && !e.Tower ? Math.Pow(Content.SetbackStep, Setbacks) : 1)));
        }

        // ---------- Чужой босс и чужой лагерь ----------
        /// <summary>На столько метров дальше их взгляда проходит дорога мимо босса или лагеря, до которых отряду пока нет дела.</summary>
        internal const float LordSpace = 1.5f;
        List<Enemy> lords;
        List<Enemy> Lords { get { if (lords == null) { lords = new List<Enemy>(); foreach (var e in Enemies) if (e.Def.Boss && !e.Tower && !e.Bare) lords.Add(e); } return lords; } }

        /// <summary>Кого дорога обходит: сначала боссы, за ними лагеря, потом сильные одиночки. Номер в списке — это номер бита в маске.</summary>
        List<Enemy[]> perils;
        List<Enemy[]> Perils
        {
            get
            {
                if (perils != null) return perils;
                perils = new List<Enemy[]>();
                foreach (var b in Lords) perils.Add(new[] { b });
                foreach (var d in Map.Dens) { var men = new Enemy[d.Men.Count]; for (int i = 0; i < men.Length; i++) men[i] = Enemies[d.Men[i]]; perils.Add(men); }
                foreach (var e in Enemies) if (Loner(e)) perils.Add(new[] { e });
                return perils;
            }
        }

        /// <summary>Меченый зверь или хранитель самоцвета, который нападает сам: он в несколько раз сильнее своей породы.</summary>
        static bool Loner(Enemy e) { return (e.Def.Kin != null || e.Def.Gem > 0) && e.Def.Damage > 0 && e.Def.Aggro > 0 && e.Den < 0 && !e.Def.Boss && !e.Bare && !e.Tower && !e.Raid; }

        long feared;
        float fearIn;

        /// <summary>
        /// Лагеря и одиночки, которые отряду не по силам, по биту на каждого. Считается пару раз в секунду: силы меняются медленно.
        /// Лагерь, с которым отряд справится, дорога не обходит: он сам по себе добыча.
        /// </summary>
        void TickFear(float dt)
        {
            if ((fearIn -= dt) > 0) return;
            fearIn = 0.5f;
            feared = 0;
            for (int d = 0; d < Map.Dens.Count; d++)
                foreach (int i in Map.Dens[d].Men)
                    if (Enemies[i].Alive && !Closed(Enemies[i]) && !Fair(Enemies[i])) { feared |= 1L << d; break; } // поднимаются все разом: хватает одного непосильного
            for (int k = Lords.Count + Map.Dens.Count; k < Perils.Count; k++) if (perils[k][0].Alive && !Closed(perils[k][0]) && !Fair(perils[k][0])) feared |= 1L << k - Lords.Count;
        }

        /// <summary>
        /// Готовит дорогу от нынешнего места к to. Мимо живых боссов она ведёт стороной: раньше стрелка к глыбам на горе проходила под носом у дракона,
        /// и отряд, который шёл готовиться к бою, попадал в сам бой. Так же обходит и лагеря, которые пока сильнее отряда:
        /// по дороге к волкам новичок задевал разбойников и на второй минуте падал впятером против одного.
        /// </summary>
        public bool Aim(Route way, V2 to, int budget = int.MaxValue)
        {
            long mask = 0;
            int bosses = Lords.Count, camps = bosses + Map.Dens.Count;
            for (int i = 0; i < Perils.Count; i++)
            {
                if (i < bosses ? !perils[i][0].Alive : (feared & 1L << i - bosses) == 0 || i < camps && Map.Dens[i - bosses].Has(to)) continue;
                bool inside = false;
                foreach (var e in perils[i]) inside |= V2.Dist(e.Home, to) <= e.Def.Aggro;
                if (!inside) mask |= 1L << i;
            }
            way.Shun(Perils, mask);
            return way.Aim(Pos, to, OpenGates, Vip, budget);
        }

        /// <summary>Этот зверь или куст стоит под носом у босса или у лагеря, который отряду не по силам: до него не добраться без чужого боя. extra — запас сверх обычного.</summary>
        bool UnderLord(Enemy e, float extra = 0)
        {
            int bosses = Lords.Count;
            for (int i = 0; i < Perils.Count; i++)
            {
                if (i >= bosses && ((feared & 1L << i - bosses) == 0 || extra > 0)) continue;
                foreach (var b in perils[i]) if (b != e && b.Alive && b.Den != (e.Den < 0 ? -2 : e.Den) && V2.Dist(b.Home, e.Home) < b.Def.Aggro + LordSpace + extra) return true;
            }
            return false;
        }

        /// <summary>
        /// Добыча у самой границы владений босса: зверь бродит, отряд гонится за ним и сам не замечает, как будит хозяина.
        /// Стрелка сначала ведёт к тем, кто живёт дальше.
        /// </summary>
        bool NearLord(Enemy e) { return !e.Def.Boss && UnderLord(e, 3.5f); }

        // ---------- Стая ----------
        int[][] mates;

        /// <summary>Кто живёт так близко, что вступится за этого врага. Дома не меняются, поэтому считаем один раз.</summary>
        int[] Mates(Enemy e)
        {
            if (mates == null) mates = new int[Enemies.Count][];
            if (mates[e.Index] != null) return mates[e.Index];
            var near = new List<int>();
            foreach (var x in Enemies)
                if (x != e && !x.Bare && !x.Def.Boss && x.Def.Damage > 0 && V2.Dist(x.Home, e.Home) < x.Def.Aggro + Content.PackReach && !near.Contains(x.Index))
                {
                    if (x.Den < 0) near.Add(x.Index);
                    else foreach (int i in Map.Dens[x.Den].Men) if (i != e.Index && !near.Contains(i)) near.Add(i); // в лагере поднимаются все разом
                }
            return mates[e.Index] = near.ToArray();
        }

        /// <summary>Сколько секунд отряд бьёт врага, пока тот не падёт.</summary>
        float TimeFor(Enemy e)
        {
            float hit = 0;
            foreach (var u in Party) hit += HeroDamage(u.Hero) * e.Def.Versus(u.Hero.Type) / Reload(u.Hero);
            return e.MaxHp / Math.Max(1, hit);
        }

        /// <summary>Шансы против врага вместе с теми, кто сейчас рядом с ним и вступится. n — сколько их всего.</summary>
        float PackOdds(Enemy e, out int n)
        {
            n = 1;
            float pain = Bite(e.Damage, e.Def.Hits) / (e.Def.Cooldown + 0.5f), time = TimeFor(e);
            foreach (int i in Mates(e))
            {
                Enemy x = Enemies[i];
                if (!x.Alive || Closed(x)) continue;
                n++;
                pain += Bite(x.Damage, x.Def.Hits) / (x.Def.Cooldown + 0.5f);
                time += TimeFor(x);
            }
            if (n > 1) pain *= Content.PackPain;
            return MaxHp / Math.Max(1, Math.Max(pain - Regen, pain * Content.PainLeast)) / time;
        }

        /// <summary>К кому из нужных заданию врагов идти: сначала стоящие и посильные. Заодно говорит, готов ли отряд.</summary>
        Enemy Mark(string id, out float ready)
        {
            Enemy best = null;
            float top = -1e9f;
            ready = 0;
            foreach (var e in Enemies)
            {
                if (e.Def.Id != id || e.Bare || Closed(e)) continue;
                float r = ReadyFor(e), score = (e.Alive ? 10 : 0) + r - V2.Dist(e.Home, Pos) * 0.001f; // из одинаково посильных ближний
                if (score > top) { top = score; best = e; ready = r; }
            }
            if (best == null && (best = Sample(id)) != null) ready = ReadyFor(best);
            return best;
        }

        Enemy Sample(string id) { foreach (var e in Enemies) if (e.Def.Id == id && !e.Bare) return e; return null; }

        void TickSteps(float dt)
        {
            if (errandQuest != Quest) { errandQuest = Quest; errandDone = 0; errandAt = -1; Errand = null; ErrandCount = 0; readyTold = wasWeak = false; errandIn = setbackIn = Setbacks = 0; }
            setbackIn -= dt;
            TickFear(dt);
            if (!InTower && Errand != null) errandIdle += dt;
            if ((errandIn -= dt) > 0 || InTower) return;
            errandIn = 0.4f;
            Judge();
        }

        /// <summary>Пересчитывает готовность и выбирает, чем заняться дальше.</summary>
        void Judge()
        {
            var path = Path;
            float ready = 1;
            Enemy foe = path == null ? null : Mark(CurrentQuest.Target, out ready);
            Preparing = foe != null;
            Ready = foe == null ? 1 : ready;
            quarry = foe == null || foe.Def.Boss ? null : foe;
            if (foe == null) { Errand = null; errandAt = -1; return; }
            if (Ready >= 1)
            {
                if ((wasWeak || errandDone != 0) && !readyTold) { readyTold = true; Emit(new GameEvent { Type = Ev.TeamReady, Enemy = foe, From = Pos }); }
                Errand = null; errandAt = -1; ErrandCount = 0;
                return;
            }
            wasWeak = true;
            if (Errand != null && ErrandCount >= Errand.Count) Reward(path);
            if (Errand != null && !Possible(Errand)) Errand = null;
            if (Errand != null && errandIdle > Content.StepPatience) { if (errandAt < path.Length) errandDone |= 1 << errandAt; Errand = null; }
            if (Errand == null && (Ready < Content.StepAgain || errandDone == 0)) Choose(path);
        }

        void Choose(StepDef[] path)
        {
            ErrandCount = 0;
            errandIdle = 0;
            errandAt = -1;
            Errand = null;
            for (int i = 0; i < path.Length && errandAt < 0; i++) if ((errandDone & 1 << i) == 0 && Handy(path[i])) errandAt = i;
            if (errandAt < 0 && Handy(Content.WildHunt)) errandAt = WildStep;
            // Почти все ещё не вернулись: берём охоту, где стоит хотя бы половина, даже если такая уже была
            float best = 0.49f;
            if (errandAt < 0)
                for (int i = 0; i < path.Length; i++)
                {
                    if (path[i].Kind != StepKind.Hunt || !Possible(path[i])) continue;
                    float share = Standing(path[i]) / (float)path[i].Count;
                    if (share > best) { best = share; errandAt = i; }
                }
            if (errandAt < 0 && QuestLand > 0 && Handy(Content.PastHunt)) errandAt = PastStep;
            if (errandAt >= 0) Errand = StepAt(path, errandAt);
            else if (Setbacks > 0) Setbacks--; // сегодня готовиться больше не на ком: пусть пробует так
        }

        void Reward(StepDef[] path)
        {
            var step = Errand;
            int land = QuestLand, gems = Loot(Content.StepCrystals + land);
            bool errandWild = errandAt >= PastStep;
            if (errandAt < path.Length) errandDone |= 1 << errandAt;
            Errand = null;
            Crystals += gems;
            Emit(new GameEvent { Type = Ev.StepDone, Id = step.Text, Value = gems, From = Pos });
            var from = step.Kind == StepKind.Hunt && step.Target != null ? Sample(step.Target) : null;
            float times = from != null ? step.Count * Content.StepGift[land] : Content.StepBeasts * Content.StepGift[land] / Content.StepGift[0];
            // Охота на кого попало прибавляет урон того вида, которым отряд бьёт сильнее всего: здоровья к этому времени уже с запасом
            Stat gift = errandWild ? Forte : Stat.Hp;
            if (from == null) foreach (var e in Enemies) if (!e.Bare && e.Def.Land == land && e.Def.Stat == gift && e.Def.Amount > 0 && !e.Def.Boss) { from = e; break; }
            if (from != null && from.Def.Amount > 0) AddStat(from.Gives, Content.Steady(from.Gives) ? from.Amount * times : Content.Neat(from.Amount * times), Pos);
        }

        /// <summary>Урон какого вида у отряда главный.</summary>
        Stat Forte
        {
            get
            {
                var sum = new float[3];
                foreach (var u in Party) sum[(int)u.Hero.Type] += HeroDamage(u.Hero) / u.Hero.Cooldown;
                return sum[0] >= sum[1] && sum[0] >= sum[2] ? Stat.Melee : sum[1] >= sum[2] ? Stat.Ranged : Stat.Magic;
            }
        }

        /// <summary>В какой земле живёт цель задания.</summary>
        int QuestLand { get { return Content.Enemy(CurrentQuest.Target).Land; } }

        /// <summary>Этот враг засчитывается шагу.</summary>
        bool Counts(StepDef s, Enemy e)
        {
            if (e.Bare) return false;
            if (s.Kind == StepKind.Mark) return e.Def.Kin != null && Map.ZoneOf(e.Home) <= OpenGates;
            if (s.Target != null) return (e.Def.Kin ?? e.Def.Id) == s.Target;
            return e.Def.Land == QuestLand - (s == Content.PastHunt ? 1 : 0) && e.Def.Amount > 0 && !e.Def.Boss && !e.Def.Static && e.Den < 0 && e.Def.Vip <= Vip;
        }

        /// <summary>За это дело можно взяться прямо сейчас.</summary>
        bool Handy(StepDef s)
        {
            switch (s.Kind)
            {
                case StepKind.Hunt: return Standing(s) >= s.Count;
                case StepKind.Mark: foreach (var e in Enemies) if (e.Alive && Counts(s, e) && !Closed(e) && Fair(e)) return true; return false;
                case StepKind.Rout: for (int d = 0; d < Map.Dens.Count; d++) if (DenHandy(d)) return true; return false;
                case StepKind.Floor: return TowerOpen && !FloorLocked && TriesLeft > 0 && Odds(NextFloor) >= Content.StepFloor;
                default: return Possible(s);
            }
        }

        /// <summary>Сколько нужных шагу врагов стоит сейчас и по силам отряду.</summary>
        int Standing(StepDef s) { int n = 0; foreach (var e in Enemies) if (e.Alive && Counts(s, e) && !Closed(e) && Mild(e)) n++; return n; }

        /// <summary>За ним можно посылать: по силам, а куст или глыбу никто не сторожит.</summary>
        bool Mild(Enemy e)
        {
            if (UnderLord(e)) return false;
            if (e.Def.Rooted)
            {
                bool guarded = false;
                foreach (int i in Mates(e)) guarded |= Enemies[i].Alive && !Closed(Enemies[i]);
                if (!guarded) return true;
            }
            return Fair(e);
        }

        bool DenHandy(int d)
        {
            if (Map.Dens[d].Land != QuestLand || DenBroken(d)) return false;
            foreach (int i in Map.Dens[d].Men) if (!Enemies[i].Alive || !Fair(Enemies[i])) return false;
            return true;
        }

        /// <summary>Начатое дело ещё можно закончить сегодня.</summary>
        bool Possible(StepDef s)
        {
            int n = 0;
            switch (s.Kind)
            {
                case StepKind.Hunt: foreach (var e in Enemies) if (Counts(s, e)) n += e.RevivesLeft + (e.Alive ? 1 : 0); return n >= s.Count - ErrandCount;
                case StepKind.Mark: foreach (var e in Enemies) if (Counts(s, e) && e.Alive) return true; return false;
                case StepKind.Rout: for (int d = 0; d < Map.Dens.Count; d++) if (Map.Dens[d].Land == QuestLand && !DenBroken(d)) return true; return false;
                case StepKind.Shrine: { int i = int.Parse(s.Target); return ShrineOpen(i) && ShrineReady(i); }
                case StepKind.Boon: return AnyBoon;
                default: return TriesLeft > 0;
            }
        }

        /// <summary>Замечает среди событий те, что двигают шаг.</summary>
        void Notice(GameEvent e)
        {
            if (Errand == null) return;
            bool hit = false;
            switch (Errand.Kind)
            {
                case StepKind.Hunt: case StepKind.Mark: hit = e.Type == Ev.EnemyDied && Counts(Errand, e.Enemy); break;
                case StepKind.Rout: hit = e.Type == Ev.DenFell && Map.Dens[e.Unit].Land == QuestLand; break;
                case StepKind.Shrine: hit = e.Type == Ev.Blessed && e.Unit == int.Parse(Errand.Target); break;
                case StepKind.Boon: hit = e.Type == Ev.BoonGrown; break;
                case StepKind.Floor: hit = e.Type == Ev.FloorCleared; break;
            }
            if (!hit) return;
            ErrandCount++;
            errandIn = errandIdle = 0;
        }

        /// <summary>Куда вести отряд ради шага.</summary>
        bool ErrandPoint(out V2 point)
        {
            point = Pos;
            float best = 1e9f;
            switch (Errand.Kind)
            {
                case StepKind.Shrine: point = Content.Shrines[int.Parse(Errand.Target)].Front; return true;
                case StepKind.Boon: point = Map.SoulTree; return true;
                case StepKind.Floor: point = Map.TowerDoor; return true;
                case StepKind.Rout:
                    for (int d = 0; d < Map.Dens.Count; d++)
                    {
                        if (Map.Dens[d].Land != QuestLand || DenBroken(d)) continue;
                        float far = V2.Dist(Map.Dens[d].Gate, Pos) + (DenLeft(d) == 0 ? 500 : 0);
                        if (far < best) { best = far; point = V2.Dist(Map.Dens[d].Gate, Pos) < 6 ? Map.Dens[d].Def.At : Map.Dens[d].Gate; }
                    }
                    return best < 1e9f;
            }
            foreach (var e in Enemies)
            {
                if (!Counts(Errand, e) || Closed(e) && !e.Under) continue;
                float d = V2.Dist(e.Home, Pos) + (e.Alive ? Mild(e) ? 0 : 200 : e.RevivesLeft > 0 ? 500 : 1000) + (NearLord(e) ? 50 : 0);
                if (d < best) { best = d; point = e.Alive ? e.Pos : e.Home; }
            }
            return best < 1e9f;
        }

        /// <summary>Лагерь, к которому ведёт шаг, -1 — не к лагерю.</summary>
        public int ErrandDen
        {
            get
            {
                if (Errand == null || Errand.Kind != StepKind.Rout) return -1;
                int best = -1;
                for (int d = 0; d < Map.Dens.Count; d++)
                    if (Map.Dens[d].Land == QuestLand && !DenBroken(d) && DenLeft(d) > 0 && (best < 0 || V2.Dist(Map.Dens[d].Gate, Pos) < V2.Dist(Map.Dens[best].Gate, Pos))) best = d;
                return best;
            }
        }

        /// <summary>Нужен ли этот враг текущему шагу.</summary>
        public bool Wanted(Enemy e) { return Errand != null && (Errand.Kind == StepKind.Hunt || Errand.Kind == StepKind.Mark ? Counts(Errand, e) : e.Den >= 0 && e.Den == ErrandDen); }

        void SaveSteps(System.Text.StringBuilder sb) { sb.Append(";step=").Append(string.Join(",", new[] { errandQuest, errandDone, errandAt, ErrandCount, readyTold ? 1 : 0, Setbacks })); }

        /// <summary>В сохранениях до версии 38 шагов не было: подготовка начинается с первого.</summary>
        void LoadSteps(Dictionary<string, string> map)
        {
            Errand = null; ErrandCount = 0; errandQuest = Quest; errandDone = 0; errandAt = -1; readyTold = wasWeak = false; errandIn = errandIdle = setbackIn = Setbacks = 0; Preparing = false; Ready = 1;
            string s;
            if (!map.TryGetValue("step", out s)) return;
            var c = System.Globalization.CultureInfo.InvariantCulture;
            string[] n = s.Split(',');
            if (int.Parse(n[0], c) != Quest) return;
            errandDone = int.Parse(n[1], c);
            errandAt = int.Parse(n[2], c);
            ErrandCount = int.Parse(n[3], c);
            readyTold = n[4] == "1";
            Setbacks = n.Length > 5 ? int.Parse(n[5], c) : 0; // до версии 69 их не считали
            var path = Path;
            if (path == null || errandAt < PastStep && errandAt >= path.Length) errandAt = -1;
            if (errandAt >= 0) Errand = StepAt(path, errandAt);
        }
    }
}
