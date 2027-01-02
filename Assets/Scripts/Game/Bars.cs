using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Всё, что висит над полем: полоски здоровья с наградой и таймеры возрождения. Цифры урона и прибавки в Numbers.cs.</summary>
    public class Bars
    {
        class Bar
        {
            public RectTransform Root, Fill, Trail;
            public Text Hp, Amount;
            public Image Back, Reward, RewardBack, Face, Soul;
            public Sign Lock;
            /// <summary>Оружие, к которому враг слаб или стоек, и стрелка на нём. Good — действенное ли оно: такое стоит первым и крупнее.</summary>
            public Image[] Versus = new Image[3], Mark = new Image[3];
            public bool[] Good = new bool[3];
            public Enemy For;
            public float Shown = -1;
            public readonly Loss Loss = new Loss();
            public bool Locked, Haunted, Wanted;
            /// <summary>Повадка, чей знак стоит слева, и сколько ударов щита сейчас показано.</summary>
            public Habit Habit;
            public int Shell;
            /// <summary>Кличка разыскиваемого зверя. Подпись заводится, только когда он встретился.</summary>
            public Text Alias;
            public string Hero;
            /// <summary>Место над врагом, сдвиг, чтобы не лечь на соседа, и сколько занимают значки справа.</summary>
            public Vector2 At;
            public float Lift, Goal, Signs, Show;
            /// <summary>Отошла вбок из-под кнопки. Тем, с кем не дерутся, проще погаснуть.</summary>
            public float Side;
            /// <summary>На сколько из этого она отступает от ведущего, чтобы его не закрывать.</summary>
            public float Push;
            /// <summary>Знаки слабостей стоят слева: враг слева от ведущего, и справа они легли бы прямо на него. Turn — насколько уже перешли.</summary>
            public bool Flipped;
            public float Turn;
            /// <summary>Сколько слева занимает огонёк души, знак повадки или портрет пленника.</summary>
            public float Odd;
            public bool Fights;
            public CanvasGroup Look;
            /// <summary>Награда над полоской и знаки справа. Full: 1 — видно всё, 0 — одна тонкая полоска без подробностей. Kept — сколько ещё не сворачиваться.</summary>
            public CanvasGroup More;
            public float Full = 1, Kept;
            /// <summary>Во сколько раз полоска больше обычной: у тех, с кем идёт бой, она крупная.</summary>
            public float Size = 1;
            public int Seen;
        }
        class Timer
        {
            public RectTransform Root, Rack; public CanvasGroup Look; public Image Back, Ring, Face, Moon, Plate; public Image[] Pips; public Text Text; public int Shown = -1, Second = -1; public EnemyDef Whose;
        }
        /// <summary>Табличка с замком: после какого босса откроется клетка или ворота.</summary>
        class Sign
        {
            public readonly RectTransform Root;
            public readonly CanvasGroup Look;
            readonly Text text;
            readonly Image icon;
            public Sign(Transform parent, Vector2 anchor, Vector2 pos)
            {
                Root = Ui.Pic("hud_pill", parent, anchor, pos, new Vector2(196, 36), Color.white, 96f / 36).rectTransform;
                Look = Root.gameObject.AddComponent<CanvasGroup>();
                icon = Ui.Icn("lock", Root, new Vector2(0, 0.5f), new Vector2(17, 5), 42);
                text = Ui.Label("", Root, C, new Vector2(18, 0), new Vector2(240, 30), 18, Ui.Cream);
                Root.gameObject.SetActive(false);
            }
            public void Need(int vip) { icon.sprite = Ui.Icon("vip"); text.text = Lang.T("Нужен VIP ") + vip; }
            public void After(EnemyDef boss)
            {
                text.text = Lang.T("После ") + boss.Of;
                float wide = text.text.Length * 12.6f + 8;
                text.rectTransform.sizeDelta = new Vector2(wide, 30);
                Root.sizeDelta = new Vector2(wide + 54, 36);
            }
        }
        /// <summary>
        /// Потерянный кусок полоски, как в роликах: сначала он стоит белым, чтобы было видно, сколько снял удар, потом быстро схлопывается.
        /// </summary>
        class Loss
        {
            const float Wait = 0.28f, WaitMore = 0.12f;
            float last = 1, hold;
            /// <summary>Докуда сейчас тянется белое.</summary>
            public float Edge = 1;
            public void Set(float k) { Edge = last = k; hold = 0; }
            public void Tick(float k, float dt)
            {
                if (k < last - 0.0001f) hold = Mathf.Max(hold, Edge - last < 0.01f ? Wait : WaitMore); // частые удары не держат белое вечно
                last = k;
                if (k >= Edge) { Edge = k; hold = 0; }
                else if (hold > 0) hold -= dt;
                else Edge = Mathf.MoveTowards(Edge, k, dt * (0.4f + 6 * (Edge - k)));
            }
        }
        class Fly { public Image Icon; public RectTransform Root; public Vector3 From; public float Life; }

        const float Width = 104, Inner = 98;
        /// <summary>Сторона значка оружия: действенного и того, что врага почти не берёт. Плитки под ними нет, чтобы не закрывать бойцов.</summary>
        const float GoodSign = 37, BadSign = 30;
        static float SignOf(Bar b, int i) { return b.Good[i] ? GoodSign : BadSign; }
        readonly Canvas canvas;
        readonly Camera cam;
        readonly Transform root;
        /// <summary>Слои снизу вверх: таймеры, числа, полоски врагов, полоска отряда со строками, летящие награды.</summary>
        readonly RectTransform low, high, mid, near, top;
        readonly CanvasGroup lowLook;
        readonly Dictionary<Enemy, Bar> held = new Dictionary<Enemy, Bar>();
        readonly List<Bar> bars = new List<Bar>(), rank = new List<Bar>();
        readonly Stack<Bar> spare = new Stack<Bar>();
        readonly List<Timer> timers = new List<Timer>();
        /// <summary>Где на экране стоят бойцы отряда.</summary>
        readonly List<Vector2> bodies = new List<Vector2>();
        readonly List<Fly> flies = new List<Fly>();
        readonly RectTransform own, ownFill, ownTrail;
        readonly CanvasGroup ownLook;
        readonly Text ownText;
        readonly Image ownFillLook;
        readonly RectTransform fight;
        readonly Sign[] signs = new Sign[3], vipSigns;
        readonly Loss ownLoss = new Loss();
        float fightShown, ownShown = -1;
        int kids, frame;

        /// <summary>Всё разом можно спрятать, пока показан помост с героем.</summary>
        public GameObject Root { get { return canvas.gameObject; } }
        public System.Action OnRewardLanded;
        /// <summary>Где сейчас кнопки и таблички: под ними надписи над полем не показываются.</summary>
        public readonly Taken Taken = new Taken();
        /// <summary>Слова вокруг своей полоски: карточка усиления и строки прибавок. Стрелка к цели их обходит.</summary>
        public readonly Taken Around = new Taken();
        /// <summary>Слой для слов жителей, он выше всех полосок.</summary>
        public readonly RectTransform Words;
        /// <summary>Карточка «было и стало» над отрядом.</summary>
        public readonly Boost Boost;
        /// <summary>Числа урона, надписи и строки прибавок.</summary>
        public readonly Numbers Numbers;

        public Bars(Canvas canvas, Camera cam, Transform root)
        {
            this.canvas = canvas; this.cam = cam; this.root = root;
            low = Layer("timers"); high = Layer("numbers"); mid = Layer("bars"); near = Layer("own"); top = Layer("rewards"); Words = Layer("words");
            lowLook = low.gameObject.AddComponent<CanvasGroup>();
            own = Ui.Node("own bar", near, Vector2.zero, Vector2.zero, new Vector2(136, 24));
            own.localScale = Vector3.one * OwnSize;
            ownLook = own.gameObject.AddComponent<CanvasGroup>();
            Ui.Pic("hud_pill", own, C, Vector2.zero, new Vector2(138, 22), Color.white, 96f / 22);
            ownTrail = Strip(own, Color.white, 130, OwnThick);
            ownFill = Strip(own, Ui.Green, 130, OwnThick);
            ownFillLook = ownFill.GetComponent<Image>();
            ownText = Ui.Label("", own, C, new Vector2(0, 0), new Vector2(150, 26), 16, Color.white);
            // Над отрядом у костра: почему огонь сейчас не лечит
            fight = Ui.Pic("hud_pill", near, Vector2.zero, Vector2.zero, new Vector2(268, 44), Color.white, 96f / 44).rectTransform;
            Ui.Icn("nofire", fight, new Vector2(0, 0.5f), new Vector2(24, 2), 40);
            Ui.Label(Lang.T("Бой: огонь не лечит"), fight, C, new Vector2(18, 0), new Vector2(230, 34), 20, Ui.Cream);
            fight.gameObject.SetActive(false);
            // Над закрытыми воротами: кто их открывает
            for (int i = 0; i < signs.Length; i++)
            {
                signs[i] = new Sign(root, Vector2.zero, Vector2.zero);
                signs[i].After(Content.GateBoss(i + 1));
            }
            vipSigns = new Sign[2];
            for (int i = 0; i < vipSigns.Length; i++) vipSigns[i] = new Sign(root, Vector2.zero, Vector2.zero);
            Numbers = new Numbers(this, high, near);
            Boost = new Boost(root);
        }

        /// <summary>Место полоски врага с наградой над ней и знаками справа: числа урона его обходят.</summary>
        public void Room(int i, out float x, out float y, out float half, out float tall)
        {
            Bar b = rank[i];
            half = (Width * b.Size + Signs(b) + b.Odd * b.Full * b.Size) * 0.5f; tall = Mathf.Lerp(9, 25, b.Full) * b.Size;
            x = b.At.x + b.Side - West(b) + 2 * b.Size + half; y = b.At.y + b.Lift + 14 * b.Full * b.Size;
            if (b.Look.alpha < 0.3f) half = tall = -1000; // погасшая полоска места не занимает
        }

        /// <summary>Точка над полоской этого врага и его наградой: отсюда взлетает число урона.</summary>
        public bool Roof(Enemy e, out Vector2 at)
        {
            Bar b;
            at = Vector2.zero;
            if (!held.TryGetValue(e, out b) || b.Look.alpha < 0.3f) return false;
            at = b.At + new Vector2(b.Side, b.Lift + (b.Reward.gameObject.activeSelf || b.RewardBack.gameObject.activeSelf ? Tall(b) : Low(b)));
            return true;
        }

        /// <summary>С какого расстояния видна полоска над деревом или камнем.</summary>
        const float GrowthNear = 3.6f, MobNear = 3.6f, MobSize = 0.78f;
        /// <summary>Где сейчас полоска здоровья отряда: слова над говорящим и стрелка к цели её обходят.</summary>
        public Vector2 OwnAt { get { return own.anchoredPosition; } }
        /// <summary>Место над макушкой ведущего, где его полоска висит вне драки.</summary>
        public Vector2 Crown { get; private set; }
        /// <summary>
        /// Враг, с которым дерутся, стоит на экране прямо над ведущим, и полоска отряда легла бы на него. Поэтому на время драки
        /// она переходит к ногам, под круг ведущего, и возвращается наверх, когда бой кончился. 0 — наверху, 1 — у ног.
        /// </summary>
        float sink, settled;
        bool sunk;
        /// <summary>Насколько ниже ног висит полоска в драке: сразу под кругом ведущего.</summary>
        const float FeetGap = 58, SinkPace = 5;
        /// <summary>Верх таблички «Бой: огонь не лечит», 0 — её сейчас нет.</summary>
        public float Lid { get { return fightShown > 0 && sink < 0.5f ? fight.anchoredPosition.y + 20 : 0; } }
        /// <summary>У ног эта табличка висит под полоской, и строки прибавок начинаются ниже неё.</summary>
        float Skirt { get { return sink < 0.5f ? 0 : 44 * fightShown; } }
        /// <summary>Полоска отряда и сами герои на экране: слова над говорящим их не закрывают. Левый нижний угол и правый верхний.</summary>
        public readonly List<Vector4> Crew = new List<Vector4>();

        /// <summary>Во сколько раз крупнее полоска отряда и полоски тех, кто дерётся с ним или стоит рядом. В толпе они сжимаются.</summary>
        public const float OwnSize = 1.36f;
        const float FoeSize = 1.5f, CrowdSize = 1.08f, CloseBy = 4.5f;
        /// <summary>Сколько метров от макушки ведущего до его полоски: в замахе он подпрыгивает и тянется вверх.</summary>
        const float OwnGap = 0.62f;
        /// <summary>Полоска отряда тоньше, чем была: за ней стоят те, с кем он дерётся.</summary>
        const float OwnThick = 14.5f;
        /// <summary>Где на экране сам ведущий, от ног до своей полоски.</summary>
        Vector4 body;
        /// <summary>
        /// Со скольких врагов драка считается свалкой. В ней подробности видны только у того, кого бьёт ведущий, и у тех,
        /// за кого дают бойца или камень, а у остальных остаётся тонкая полоска: иначе за надписями не видно самих бойцов.
        /// </summary>
        const int Crowd = 4;
        const float SlimSize = 0.86f, Hold = 0.7f;
        /// <summary>Сколько врагов дерётся вместе с рядовыми ватаги: foes их не считает.</summary>
        int fray;
        bool crowded;
        /// <summary>В этой свалке у врага только тонкая полоска, числа обычных ударов над ним тоже ни к чему.</summary>
        public bool Slim(Enemy e) { Bar b; return crowded && held.TryGetValue(e, out b) && b.Full < 0.5f; }
        int foes;
        float foeSize = FoeSize;

        /// <summary>Кто-то из дерущихся стоит там, где легла бы полоска отряда.</summary>
        bool Blocks(World w, Vector2 at)
        {
            foreach (var e in w.Enemies)
            {
                if (!e.Alive || !e.Angry || e.Def.Static || V2.Dist(e.Pos, w.Pos) > 9) continue;
                Vector2 low = ToUi(Gfx.W(e.Pos)), high = ToUi(Gfx.W(e.Pos, 1.5f * e.Def.Scale));
                if (Mathf.Abs(low.x - at.x) < 68 * OwnSize + 20 + 40 * e.Def.Radius && low.y < at.y + 17 * OwnSize && high.y > at.y - 17 * OwnSize) return true;
            }
            return false;
        }

        /// <summary>С ним дерутся или вот-вот начнут.</summary>
        static bool Engaged(Enemy e, World w) { return e.Angry || e.Hp < e.MaxHp || V2.Dist(e.Pos, w.Pos) < CloseBy; }

        RectTransform Layer(string name) { return Ui.Node(name, root, Vector2.zero, Vector2.zero, Vector2.zero); }

        static readonly Vector2 C = new Vector2(0.5f, 0.5f);
        /// <summary>Полоска врага и полоска добычи.</summary>
        static readonly Color Blood = MeshKit.Hex(0xE8424F), Wood = MeshKit.Hex(0xC98A3C);
        /// <summary>Цвет оружия, которое берёт врага хорошо, и того, которое почти не берёт.</summary>
        static readonly Color Soft = MeshKit.Hex(0x9DFF78), Hard = MeshKit.Hex(0xFF8E86);

        static RectTransform Strip(Transform parent, Color color, float w, float h)
        {
            var img = Ui.Pic("panel", parent, new Vector2(0, 0.5f), new Vector2(3, 0), new Vector2(w, h), color, 60 / h); // скругление под капсулу, в которой полоска лежит
            img.rectTransform.pivot = new Vector2(0, 0.5f);
            return img.rectTransform;
        }

        /// <summary>Ширина экрана в единицах интерфейса.</summary>
        public float Wide { get { return Screen.width / canvas.scaleFactor; } }
        /// <summary>Ниже этой высоты висит новость, облачка со словами под неё не лезут. Ноль — новости нет.</summary>
        public float NewsEdge;
        public float High { get { return Screen.height / canvas.scaleFactor; } }
        public Vector2 ToUi(Vector3 world) { Vector3 s = cam.WorldToScreenPoint(world); return new Vector2(s.x, s.y) / canvas.scaleFactor; }

        Bar NewBar()
        {
            var b = new Bar { Root = Ui.Node("bar", mid, Vector2.zero, Vector2.zero, new Vector2(Width, 20)) };
            b.Look = b.Root.gameObject.AddComponent<CanvasGroup>();
            RectTransform more = Ui.Node("more", b.Root, C, Vector2.zero, new Vector2(Width, 20));
            b.More = more.gameObject.AddComponent<CanvasGroup>();
            b.Back = Ui.Pic("hud_pill", b.Root, C, Vector2.zero, new Vector2(Width + 2, 23), Color.white, 96f / 23);
            b.Trail = Strip(b.Root, Color.white, Inner, 15);
            b.Fill = Strip(b.Root, Blood, Inner, 15);
            b.Hp = Ui.Label("", b.Root, C, Vector2.zero, new Vector2(120, 22), 16, Color.white);
            b.RewardBack = Ui.Pic("panel", more, C, new Vector2(-44, 36), new Vector2(46, 46), Ui.Ink, 3.2f);
            b.Face = Ui.Icn("hero_iskra", b.RewardBack.transform, C, Vector2.zero, 40);
            b.Reward = Ui.Icn("heart", more, C, new Vector2(-34, 29), 32);
            b.Amount = Ui.Label("", more, C, new Vector2(34, 28), new Vector2(110, 26), 20, Ui.Cream, TextAnchor.MiddleLeft);
            b.Soul = Ui.Icn("soul", b.Root, new Vector2(0, 0.5f), new Vector2(-14, 2), 38);
            b.Lock = new Sign(b.Root, C, new Vector2(0, -6));
            for (int i = 0; i < 3; i++)
            {
                b.Versus[i] = Ui.Icn("blow_melee", more, new Vector2(1, 0.5f), new Vector2(19, 3), GoodSign);
                b.Mark[i] = Ui.Icn("strong", b.Versus[i].transform, new Vector2(1, 0), new Vector2(-5, 5), 18);
            }
            return b;
        }

        /// <summary>Делает впрок одну полоску врага, а к каждой второй и таймер возвращения.</summary>
        public void Spare()
        {
            Bar b = NewBar();
            b.Root.gameObject.SetActive(false);
            bars.Add(b);
            spare.Push(b);
            if (bars.Count % 2 != 0) return;
            Timer t = NewTimer();
            t.Root.gameObject.SetActive(false);
            timers.Add(t);
        }

        void Assign(Bar b, Enemy e, World w)
        {
            b.For = e;
            b.Haunted = e.Haunted;
            b.Wanted = e.Wanted;
            b.Habit = e.Habit;
            b.Shell = -1;
            bool odd = e.Haunted || e.Wanted || e.Habit != Habit.None;
            b.Soul.gameObject.SetActive(odd);
            if (odd) b.Soul.sprite = Ui.Icon(e.Wanted ? "wanted" : e.Haunted ? "soul" : Content.HabitOf(e.Habit).Icon);
            if (e.Wanted && b.Alias == null) b.Alias = Ui.Label("", b.Root, C, new Vector2(0, 58), new Vector2(260, 30), 21, MeshKit.Hex(0xFF9C7A));
            if (b.Alias != null) { b.Alias.gameObject.SetActive(e.Wanted); if (e.Wanted) b.Alias.text = w.OrderAt(Map.ZoneOf(e.Home), Content.BeastSlot).Name; }
            b.Loss.Set(e.Hp / e.MaxHp);
            string who = w.HeroOf(e);
            bool hero = who != null, gem = w.HoldsGem(e);
            b.Hero = who;
            b.RewardBack.gameObject.SetActive(hero || gem);
            b.Amount.rectTransform.anchoredPosition = new Vector2(hero || gem ? 40 : 34, hero || gem ? 32 : 28);
            bool gives = !e.Bare || e == w.RaidLead; // за стаю в башне и за слуг некроманта ничего не дают, а у толпы прибавка видна, когда враг пал
            b.Reward.gameObject.SetActive(!hero && !gem && gives);
            if (hero) { HeroDef h = Content.Hero(who); b.Face.sprite = Ui.Icon("hero_" + who); b.Face.rectTransform.sizeDelta = Vector2.one * 50; b.RewardBack.color = Ui.Ink; b.Amount.text = e.Def.Static ? h.Name : "+1"; if (b.Locked) SetLock(b, w.Locked(e)); }
            else if (gem) { b.Face.sprite = Ui.Icon("gem_" + (e.Def.Gem - 1)); b.Face.color = Color.white; b.Face.rectTransform.sizeDelta = Vector2.one * 40; b.RewardBack.color = Ui.Ink; b.Amount.text = Content.GemNames[e.Def.Gem - 1]; }
            else if (!gives) b.Amount.text = "";
            else { b.Reward.sprite = Ui.Icon(Ui.StatIcon(e.Gives)); b.Amount.text = Ui.Amount(e.Gives, e.Amount); }
            int n = 0;
            b.Fill.GetComponent<Image>().color = e.Def.Rooted ? Wood : Blood;
            float signs = 4;
            for (int t = 0; t < 6 && !e.Def.Rooted && (!e.Raid || e == w.RaidLead); t++) // деревья не дерутся, а в толпе знаки слились бы; сперва то, что врага берёт
            {
                float k = e.Def.Versus((DamageType)(t % 3));
                if (Mathf.Approximately(k, 1f) || k > 1 != t < 3) continue;
                b.Good[n] = k > 1;
                b.Versus[n].gameObject.SetActive(true);
                b.Versus[n].sprite = Ui.Icon(Ui.BlowIcon((DamageType)(t % 3)));
                b.Versus[n].color = k > 1 ? Soft : Hard;
                b.Versus[n].rectTransform.sizeDelta = Vector2.one * SignOf(b, n);
                b.Mark[n].sprite = Ui.Icon(Ui.EdgeIcon(k));
                b.Mark[n].rectTransform.sizeDelta = Vector2.one * (k > 1 ? 20 : 16);
                signs += SignOf(b, n++) + 1;
            }
            b.Signs = n > 0 ? signs : 0;
            for (; n < 3; n++) b.Versus[n].gameObject.SetActive(false);
            b.Odd = odd ? 30 : hero || gem ? 16 : 0;
            b.Flipped = false;
            b.Turn = 0;
            Seat(b);
        }

        /// <summary>Ставит знаки слабостей справа или слева от полоски. На переходе они сжимаются и вырастают уже с другой стороны.</summary>
        static void Seat(Bar b)
        {
            bool left = b.Turn > 0.5f;
            float size = Mathf.Abs(1 - 2 * b.Turn);
            float edge = 3;
            for (int i = 0; i < b.Versus.Length; i++)
            {
                float side = SignOf(b, i), x = edge + side * 0.5f;
                edge += side + 1;
                b.Versus[i].rectTransform.anchoredPosition = new Vector2(left ? -Width - x - b.Odd : x, 2);
                b.Versus[i].rectTransform.localScale = Vector3.one * Mathf.Max(0.01f, size);
            }
        }

        /// <summary>Клетка под замком: вместо здоровья написано, после какого босса она откроется.</summary>
        static void SetLock(Bar b, bool locked)
        {
            b.Locked = locked;
            b.Back.gameObject.SetActive(!locked);
            b.Trail.gameObject.SetActive(!locked);
            b.Fill.gameObject.SetActive(!locked);
            b.Hp.gameObject.SetActive(!locked);
            b.Lock.Root.gameObject.SetActive(locked);
            b.Face.color = locked ? new Color(0.5f, 0.55f, 0.65f, 1) : Color.white;
            if (locked) b.Lock.After(Content.Enemy(Content.Hero(b.For.Def.Hero).Boss));
        }

        public void Say(Vector3 at, string text, Color color, string icon, float size = 1.15f, float life = 1.1f) { Numbers.Say(at, text, color, icon, size, life); }

        /// <summary>Портрет нового бойца летит от клетки к отряду. Прибавки летят вещами, см. Gains.cs.</summary>
        public void Reward(Vector3 from, string hero)
        {
            Fly f = flies.Find(x => x.Life <= 0);
            if (f == null)
            {
                f = new Fly { Icon = Ui.Icn("heart", top, Vector2.zero, Vector2.zero, 46) };
                f.Root = f.Icon.rectTransform;
                flies.Add(f);
            }
            f.From = from; f.Life = 1;
            f.Icon.sprite = Ui.Icon("face_" + hero);
            f.Root.gameObject.SetActive(true);
        }

        /// <summary>eye — куда смотрит камера: полоски нужны тем, кто на экране.</summary>
        public void Tick(World w, float dt, float ownHeight, V2 eye)
        {
            Taken.Turn();
            Around.Turn();
            step = dt;
            // Таблички поселений и жителей появляются позже: своя полоска должна остаться над ними
            if (kids != root.childCount) { kids = root.childCount; near.SetAsLastSibling(); top.SetAsLastSibling(); Words.SetAsLastSibling(); }
            // Пока идёт бой, таймеры под ногами бледнеют
            lowLook.alpha = Mathf.MoveTowards(lowLook.alpha, w.InCombat ? 0.8f : 1, dt * 2.5f);
            Vector3 me = Gfx.W(w.Pos, ownHeight + OwnGap);
            own.gameObject.SetActive(!w.Dead);
            Crown = ToUi(me);
            Vector2 soles = ToUi(Gfx.W(w.Pos));
            Vector2 floor = soles - new Vector2(0, FeetGap);
            settled -= dt;
            if (!w.InCombat || w.Dead) sunk = false;
            else if (settled <= 0)
            {
                // Враг наверху важнее. Если же все, кто рядом, стоят ниже ведущего, полоска снова над головой. Скачет не чаще раза в секунду
                bool to = Blocks(w, Crown) || sunk && !Blocks(w, floor);
                if (to != sunk) { sunk = to; settled = 1; }
            }
            sink = Mathf.MoveTowards(sink, sunk ? 1 : 0, dt * SinkPace);
            own.anchoredPosition = sink < 0.5f ? Crown : floor; // по самому герою полоска не едет: гаснет там и загорается тут
            ownLook.alpha = Mathf.Abs(sink * 2 - 1);
            Crew.Clear();
            Crew.Add(new Vector4(OwnAt.x - 76 * OwnSize, OwnAt.y - 17 * OwnSize, OwnAt.x + 76 * OwnSize, OwnAt.y + (sink < 0.5f ? 58 : 17 * OwnSize))); // над полоской ещё стрелка к цели
            body = new Vector4(soles.x - 42, soles.y - 10, soles.x + 42, Crown.y - 17 * OwnSize);
            foreach (var u in w.Party)
            {
                Vector2 feet = ToUi(Gfx.W(u.Pos)), top = ToUi(Gfx.W(u.Pos, 1.7f));
                Crew.Add(new Vector4(feet.x - 36, feet.y - 6, feet.x + 36, top.y));
            }
            float hp = Mathf.Clamp01(w.Hp / w.MaxHp);
            ownLoss.Tick(hp, dt);
            ownFill.sizeDelta = new Vector2(130 * hp, OwnThick);
            ownTrail.sizeDelta = new Vector2(130 * ownLoss.Edge, OwnThick);
            ownFillLook.color = hp < 0.3f ? Ui.Red : hp < 0.55f ? Ui.Gold : Ui.Green;
            float ownNow = Mathf.Ceil(w.Hp); // не int: в дальних кругах здоровья больше двух миллиардов
            if (ownShown != ownNow) { ownShown = ownNow; ownText.text = Ui.Num(ownNow); }

            bool blocked = w.Recovering && w.InCombat;
            Vector2 say = own.anchoredPosition + new Vector2(0, sink < 0.5f ? 46 : -44);
            if (Taken.Covers(say.x - 131, say.y - 20, say.x + 131, say.y + 20)) blocked = false; // на этом месте сейчас карточка усиления или слова жителя
            fightShown = Mathf.MoveTowards(fightShown, blocked ? 1 : 0, dt * 6);
            fight.gameObject.SetActive(fightShown > 0);
            if (fightShown > 0)
            {
                fight.anchoredPosition = say;
                fight.localScale = Vector3.one * (fightShown * (1 + Mathf.Sin(Time.unscaledTime * 7) * 0.03f));
            }
            for (int i = 0; i < signs.Length; i++)
            {
                V2 gate = w.Map.Gates[i].Mid;
                bool near = i >= w.OpenGates && w.Duel == null && Mathf.Abs(gate.x - eye.x) < 9 && Mathf.Abs(gate.y - eye.y) < 13;
                signs[i].Root.gameObject.SetActive(near);
                if (near) Stand(signs[i], ToUi(Gfx.W(gate, 2.2f)), dt);
            }

            for (int i = 0; i < vipSigns.Length && i < w.Map.Vips.Count; i++)
            {
                VipZone z = w.Map.Vips[i];
                V2 gate = z.Gate.Mid;
                bool near = z.Vip > w.Vip && Mathf.Abs(gate.x - eye.x) < 9 && Mathf.Abs(gate.y - eye.y) < 13;
                vipSigns[i].Root.gameObject.SetActive(near);
                if (!near) continue;
                vipSigns[i].Need(z.Vip);
                Stand(vipSigns[i], ToUi(Gfx.W(gate, 2.2f)), dt);
            }

            int nt = 0;
            frame++;
            // Чем больше врагов в драке, тем скромнее их полоски
            foeSize = Mathf.MoveTowards(foeSize, Mathf.Lerp(FoeSize, CrowdSize, (foes - 2) / 6f), dt);
            crowded = fray >= (crowded ? Crowd - 1 : Crowd);
            foes = fray = 0;
            rank.Clear();
            foreach (var e in w.Enemies)
            {
                float dy = e.Pos.y - eye.y;
                if (Mathf.Abs(e.Pos.x - eye.x) > 7.5f || dy < -10 || dy > 12) continue;
                if (e == w.Duel) continue; // его полоса наверху, см. Duel.cs
                if (e.Alive)
                {
                    Bar b;
                    bool fresh = !held.TryGetValue(e, out b);
                    // Над деревьями и камнями полоска появляется, когда до них дошли, начали рубить или их просит задание:
                    // иначе весь экран в полосках, и зверей среди них не видно
                    bool want = !e.Def.Rooted || e.Hp < e.MaxHp || V2.Dist(e.Pos, w.Pos) < (fresh ? GrowthNear : GrowthNear + 0.8f) || w.Wanted(e);
                    // Ватага идёт толпой: у рядовых полоска маленькая и видна только в драке, иначе за полосками не видно их самих
                    bool mob = e.Raid && e != w.RaidLead;
                    if (mob) want = e.Hp < e.MaxHp || e.Angry && V2.Dist(e.Pos, w.Pos) < (fresh ? MobNear : MobNear + 0.8f);
                    if (fresh && !want) continue;
                    if (fresh)
                    {
                        if (spare.Count > 0) b = spare.Pop(); else bars.Add(b = NewBar());
                        held[e] = b;
                    }
                    if (fresh) b.Show = e.Def.Rooted || mob ? 0 : 1;
                    b.Show = Mathf.MoveTowards(b.Show, want ? 1 : 0, dt * 6);
                    if (!want && b.Show <= 0) continue;
                    b.Seen = frame;
                    bool engaged = Engaged(e, w);
                    b.Fights = engaged;
                    if (engaged && !mob) foes++;
                    if (engaged) fray++;
                    bool main = !crowded || !engaged || e == w.Focus || e == w.RaidLead || !mob && (b.RewardBack.gameObject.activeSelf || e.Wanted);
                    b.Kept = main ? Hold : b.Kept - dt;
                    float full = b.Kept > 0 ? 1 : 0;
                    b.Full = fresh ? full : Mathf.MoveTowards(b.Full, full, dt * 6);
                    Plump(b);
                    float size = mob ? MobSize : engaged ? Mathf.Lerp(SlimSize, foeSize, b.Full) : 1;
                    b.Size = fresh ? size : Mathf.MoveTowards(b.Size, size, dt * 2.5f);
                    b.Root.localScale = Vector3.one * Mathf.Max(0.01f, b.Show * b.Size);
                    if (b.For != e || b.Haunted != e.Haunted || b.Wanted != e.Wanted || b.Habit != e.Habit || e.Def.Kin != null && b.Hero != w.HeroOf(e)) Assign(b, e, w);
                    if (b.Locked != w.Locked(e)) SetLock(b, !b.Locked);
                    b.Root.gameObject.SetActive(true);
                    b.At = ToUi(Gfx.W(Gfx.Stands(e), Models.Enemy(e.Def).Height * e.Def.Scale + 0.3f));
                    if (fresh) { b.Lift = b.Side = b.Push = 0; b.Look.alpha = 0; }
                    int place = rank.Count; // снизу вверх по экрану
                    rank.Add(b);
                    for (; place > 0 && rank[place - 1].At.y > b.At.y; place--) rank[place] = rank[place - 1];
                    rank[place] = b;
                    float k = Mathf.Clamp01(e.Hp / e.MaxHp);
                    b.Loss.Tick(k, dt);
                    float thick = Mathf.Lerp(9, 15, b.Full);
                    b.Fill.sizeDelta = new Vector2(Inner * k, thick);
                    b.Trail.sizeDelta = new Vector2(Inner * b.Loss.Edge, thick);
                    float hpNow = Mathf.Ceil(e.Hp);
                    if (b.Shell != e.Shell)
                    {
                        // Пока щит цел, полоска считает удары, а не здоровье
                        if (b.Shell <= 0 || e.Shell == 0) b.Fill.GetComponent<Image>().color = e.Shell > 0 ? Fx.HabitColor(Habit.Shell) : e.Def.Rooted ? Wood : Blood;
                        b.Shell = e.Shell;
                        b.Shown = -1;
                        if (e.Shell > 0) b.Hp.text = Lang.T("Щит ") + e.Shell;
                    }
                    if (e.Shell > 0) b.Fill.sizeDelta = new Vector2(Inner * e.Shell / Content.ShellHits, thick);
                    else if (b.Shown != hpNow) { b.Shown = hpNow; b.Hp.text = Ui.Num(hpNow); }
                }
                else if (e.Def.Rooted && V2.Dist(e.Home, w.Pos) > GrowthNear + 2 && !w.Wanted(e)) continue; // дальние пни тоже молчат
                else if (!e.Bare) // в башне никто не возвращается, а поднятых зовёт хозяин
                {
                    if (nt == timers.Count) timers.Add(NewTimer());
                    Timer t = timers[nt++];
                    t.Root.gameObject.SetActive(true);
                    t.Root.anchoredPosition = ToUi(Gfx.W(e.Home, 0.2f));
                    // Счётчик проступает, когда тело уже рассыпалось
                    float grown = Mathf.Clamp01((w.RespawnTime(e) - e.RespawnLeft - (e.Def.Rooted ? 1.4f : e.Def.Static ? 0 : 0.6f)) * 5);
                    // Последние секунды кольцо золотое и бьётся: зверь вот-вот вернётся
                    bool soon = e.RevivesLeft > 0 && e.RespawnLeft < 5;
                    t.Root.localScale = Vector3.one * (e.RevivesLeft == 0 ? 1 : grown * (soon ? 1.06f + 0.06f * Mathf.Sin(e.RespawnLeft * 9) : 1));
                    if (t.Shown != e.RevivesLeft || t.Whose != e.Def)
                    {
                        // В кольце тот, кто вернётся, справа столбик: сколько возрождений осталось сегодня. Луна — вернётся завтра
                        t.Shown = e.RevivesLeft;
                        t.Whose = e.Def;
                        bool today = t.Shown > 0;
                        t.Back.gameObject.SetActive(today);
                        t.Ring.gameObject.SetActive(today);
                        t.Rack.gameObject.SetActive(today);
                        t.Moon.gameObject.SetActive(!today);
                        t.Face.sprite = Ui.Icon(e.Def.Rooted ? "chop" : e.Def.Static ? "cage" : Hud.FoeMug(e.Def));
                        t.Face.color = today ? Color.white : new Color(0.62f, 0.68f, 0.82f, 1);
                        int all = Mathf.Clamp(e.Def.PerDay, 1, t.Pips.Length);
                        t.Plate.rectTransform.sizeDelta = new Vector2(19, all * 9 + 5);
                        for (int p = 0; p < t.Pips.Length; p++)
                        {
                            t.Pips[p].gameObject.SetActive(p < all);
                            t.Pips[p].rectTransform.anchoredPosition = new Vector2(0, (p - (all - 1) * 0.5f) * 9);
                            t.Pips[p].color = p < t.Shown ? Alive : Spent;
                        }
                        t.Second = -1;
                        if (!today) { t.Text.text = Lang.T("завтра"); t.Text.color = Ui.Cream; }
                    }
                    if (t.Shown == 0) continue;
                    t.Ring.fillAmount = Mathf.Clamp01(e.RespawnLeft / w.RespawnTime(e));
                    t.Ring.color = soon ? Ui.Gold : Alive;
                    t.Text.color = soon ? Ui.Gold : Color.white;
                    int second = Mathf.CeilToInt(Mathf.Max(0, e.RespawnLeft));
                    if (t.Second != second) { t.Second = second; t.Text.text = Ui.Clock(second); }
                }
            }
            foreach (var b in bars)
            {
                if (b.For == null || b.Seen == frame) continue;
                b.Root.gameObject.SetActive(false);
                held.Remove(b.For);
                b.For = null;
                spare.Push(b);
            }
            Spread(own.anchoredPosition, dt);
            bodies.Clear();
            foreach (var u in w.Party) bodies.Add(ToUi(Gfx.W(u.Pos, 0.7f)));
            for (int i = 0; i < timers.Count; i++)
            {
                Timer t = timers[i];
                if (i >= nt) { if (t.Root.gameObject.activeSelf) { t.Root.gameObject.SetActive(false); t.Look.alpha = 0; } continue; }
                Vector2 at = t.Root.anchoredPosition;
                bool hidden = Hidden(at.x + 10, at.y + 3, 106, 110); // кольцо, столбик справа и время под ними, с запасом: на бегу кнопка наезжает быстро
                for (int j = 0; j < rank.Count && !hidden; j++) hidden = Meets(rank[j], at.x - 30, at.y - 34, at.x + 30, at.y + 44);
                hidden |= Numbers.Over(at.x - 30, at.y - 40, at.x + 52, at.y + 44); // число удара важнее счётчика
                // Герой стоит прямо на счётчике: боец важнее, счётчик бледнеет
                bool under = false;
                for (int j = 0; j < bodies.Count && !under; j++) under = Mathf.Abs(bodies[j].x - at.x - 6) < 58 && Mathf.Abs(bodies[j].y - at.y - 8) < 74;
                float to = hidden ? 0 : under ? 0.22f : 1;
                if (t.Look.alpha != to) t.Look.alpha = Mathf.MoveTowards(t.Look.alpha, to, dt * (hidden ? 9 : 5));
            }

            Numbers.Tick(dt, own.anchoredPosition - new Vector2(0, Skirt), Crown, rank.Count, foes);
            if (own.gameObject.activeSelf) Around.Add(OwnAt.x, OwnAt.y, 136 * OwnSize, 30 * OwnSize);
            Rows(Numbers.Right, Numbers.Reach(false), 1, Numbers.SlideRight);
            Rows(Numbers.Left, Numbers.Reach(true), -1, Numbers.SlideLeft);

            foreach (var f in flies)
            {
                if (f.Life <= 0) continue;
                f.Life -= dt * 2.1f;
                float k = Mathf.Clamp01(1 - f.Life);
                Vector2 a = ToUi(f.From + Vector3.up * 0.7f), z = ToUi(me) + new Vector2(62, -31); // туда, где появится строка прибавки
                f.Root.anchoredPosition = Vector2.Lerp(a, z, k * k) + new Vector2(0, Mathf.Sin(k * Mathf.PI) * 90);
                f.Root.localScale = Vector3.one * Mathf.Lerp(1.3f, 0.75f, k);
                if (f.Life > 0) continue;
                f.Root.gameObject.SetActive(false);
                if (OnRewardLanded != null) OnRewardLanded();
            }
        }

        /// <summary>
        /// Раздвигает полоски: свою не закрывает никто, соседняя встаёт этажом выше.
        /// Если врагов целая толпа, верхние всё же лягут вместе: столб полосок хуже, чем куча.
        /// </summary>
        void Spread(Vector2 me, float dt)
        {
            const float Step = 130;
            float toRight = Numbers.Reach(false) + Numbers.SlideRight, toLeft = Numbers.Reach(true) - Numbers.SlideLeft;
            for (int i = 0; i < rank.Count; i++)
            {
                Bar b = rank[i];
                float under = Low(b), over = Tall(b), wide = 70 * OwnSize, x = b.At.x + b.Push;
                float go = 0, from = x - West(b) - me.x, to = x + East(b) - me.x;
                bool bar = from < wide && to > -wide, onRight = Numbers.Right > 0 && from < toRight && to > Numbers.Near - 2, onLeft = Numbers.Left > 0 && from < 2 - Numbers.Near && to > -toLeft;
                if (own.gameObject.activeSelf && (bar || onRight || onLeft))
                {
                    // Своя полоска и строки под ней: обходим сверху или снизу, где ближе
                    int rows = Mathf.Max(onRight ? Numbers.Right : 0, onLeft ? Numbers.Left : 0);
                    float roof = me.y + (bar ? 14 * OwnSize : -17), floor = me.y - 14 * OwnSize - rows * 30;
                    if (b.At.y - under < roof && b.At.y + over > floor)
                    {
                        float up = roof + 2 + under - b.At.y, down = b.At.y + over + 2 - floor;
                        go = up < down + (b.Goal > 0 ? 18 : b.Goal < 0 ? -18 : 0) ? up : -down;
                    }
                }
                StepOff(b, go - under, go + over);
                x = b.At.x + b.Push;
                float west = West(b), east = East(b);
                // Поднявшись над одним соседом, полоска может задеть другого, поэтому проверяем до трёх раз
                bool moved = true;
                for (int pass = 0; pass < 3 && moved; pass++)
                {
                    moved = false;
                    for (int j = 0; j < i; j++)
                    {
                        Bar o = rank[j];
                        float y = o.At.y + o.Goal, low = Low(o), tall = Tall(o), ox = o.At.x + o.Push;
                        if (x - west >= ox + East(o) || x + east <= ox - West(o) || b.At.y + go - under >= y + tall - 0.1f || b.At.y + go + over <= y - low + 0.1f) continue;
                        go = (go < 0 ? y - low - over : y + tall + under) - b.At.y; // ушедшие вниз и дальше расходятся вниз
                        moved = true;
                    }
                }
                b.Goal = Mathf.Clamp(go, -Step, Step);
                b.Lift = Mathf.MoveTowards(b.Lift, b.Goal, dt * 260);
                // Под кнопкой или табличкой полоску не видно: в бою она отходит вбок, а чужая гаснет
                float x0 = x - west, x1 = x + east, y0 = b.At.y + b.Lift - under, y1 = b.At.y + b.Lift + over, side = 0;
                bool seen;
                if (b.Fights) seen = Taken.Aside(x0, y0, x1, y1, Wide, MostAside, out side);
                else
                {
                    // У края экрана полоска отступает внутрь, чтобы знаки слабостей было видно целиком. Хозяин за краем — полоска ни к чему
                    side = x0 < 0 ? -x0 : x1 > Wide ? Wide - x1 : 0;
                    seen = b.At.x > 0 && b.At.x < Wide && !Taken.Covers(x0 + side, y0, x1 + side, y1);
                }
                b.Side = Mathf.MoveTowards(b.Side, b.Push + side, dt * 420);
                float turn = b.Flipped ? 1 : 0;
                if (b.Turn != turn) { b.Turn = Mathf.MoveTowards(b.Turn, turn, dt * 7); Seat(b); }
                Fade(b.Look, !seen, dt);
                b.Root.anchoredPosition = b.At + new Vector2(b.Side, b.Lift);
            }
        }

        /// <summary>
        /// Враг стоит рядом с ведущим или прямо перед ним, и его полоска со знаками легла бы на героя. Знаки уходят на ту же сторону,
        /// где враг, а если и полоска задевает тело, она отступает вбок целиком. low и top — где полоска по высоте от своего места.
        /// </summary>
        void StepOff(Bar b, float low, float top)
        {
            float room = b.Push != 0 ? 10 : 0; // раз отступив, не дрожит на границе
            bool level = b.Fights && own.gameObject.activeSelf && b.At.y + low < body.w + room && b.At.y + top > body.y - room;
            float was = b.Push, half = Half(b), signs = Signs(b), odd = b.Odd * b.Full * b.Size, mid = (body.x + body.z) * 0.5f;
            b.Push = 0;
            if (!b.Fights) b.Flipped = false;
            if (!level) return;
            float left = body.x - half - b.At.x, right = body.z + half + odd - b.At.x; // куда сдвинуться, чтобы тело осталось открытым
            bool fitsLeft = b.At.x + Mathf.Min(0, left) - half - signs - odd > 0, fitsRight = b.At.x + Mathf.Max(0, right) + half + signs < Wide;
            // Сторону меняет, только если другая заметно ближе: иначе прыгала бы, пока враг кружит
            bool west = b.At.x - mid < odd * 0.5f + (b.Flipped || was < 0 ? 26 : -4);
            if (west ? !fitsLeft && fitsRight : !fitsRight && fitsLeft) west = !west;
            b.Flipped = west && fitsLeft;
            float push = west ? Mathf.Min(0, left) : Mathf.Max(0, right);
            if (Mathf.Abs(push) <= (b.Full > 0.5f ? MostAside : SlimAside)) b.Push = push;
        }

        void Stand(Sign s, Vector2 at, float dt)
        {
            Vector2 size = s.Root.sizeDelta;
            Fade(s.Look, Hidden(at.x, at.y, size.x, size.y), dt);
            s.Root.anchoredPosition = at;
        }

        /// <summary>Записывает строки прибавок под полоской: сколько их, как далеко тянутся и с какой стороны.</summary>
        void Rows(int rows, float reach, int side, float slide)
        {
            if (rows > 0) Around.Add(OwnAt.x + slide + side * (reach + Numbers.Near) * 0.5f, OwnAt.y - Skirt - 17 - rows * 15, reach - Numbers.Near, rows * 30);
        }

        float step;

        /// <summary>Ставит табличку над её местом, а если оно под кнопками, то рядом, где её видно целиком. Отряд она тоже не закрывает.</summary>
        public void Place(RectTransform plate, Vector2 at)
        {
            Vector2 half = plate.sizeDelta * 0.5f * plate.localScale.x;
            at.y += Lift(plate, at, plate.sizeDelta * 0.5f);
            float shift;
            Taken.Aside(at.x - half.x, at.y - half.y, at.x + half.x, at.y + half.y, Wide, MostShift, out shift, plate);
            // У края экрана табличка ещё держится целиком, пока до неё рукой подать
            float x = at.x + shift, edge = Mathf.Clamp(x, half.x + 6, Wide - half.x - 6);
            x += Mathf.Clamp(edge - x, -half.x * 0.8f, half.x * 0.8f);
            plate.anchoredPosition = new Vector2(x, at.y);
            // Рядом места нет: пока на экране название земли или карточка, табличка под ними не просвечивает, а гаснет
            var look = plate.GetComponent<CanvasGroup>();
            if (look == null) look = plate.gameObject.AddComponent<CanvasGroup>();
            float x0 = x - half.x, x1 = x + half.x, y0 = at.y - half.y, y1 = at.y + half.y;
            bool cut = x0 < -4 || x1 > Wide + 4; // место почти за краем экрана: обрезанные слова хуже, чем никаких
            Fade(look, cut || Taken.Covers(x0, y0, x1, y1, plate) || Around.Covers(x0, y0, x1, y1), step); // и под строками прибавок
            if (look.alpha > 0.3f) Taken.Add(x, at.y, half.x * 2, half.y * 2, plate); // таймеры, полоски и числа её обходят
        }

        /// <summary>Дальше этого табличка от своего места не отходит: вбок и вверх или вниз.</summary>
        const float MostShift = 260, MostLift = 230;

        /// <summary>На сколько табличка приподнята или опущена, чтобы не закрывать отряд.</summary>
        readonly Dictionary<RectTransform, float> lifts = new Dictionary<RectTransform, float>();

        float Lift(RectTransform plate, Vector2 at, Vector2 half)
        {
            float now, shift;
            lifts.TryGetValue(plate, out now);
            Taken.Aside(at.x - half.x, at.y - half.y, at.x + half.x, at.y + half.y, Wide, MostShift, out shift, plate);
            float x0 = Mathf.Clamp(at.x + shift, half.x + 6, Wide - half.x - 6) - half.x, x1 = x0 + half.x * 2, to = 0;
            float up = Climb(x0, x1, at.y, half.y, 1) - at.y, down = Climb(x0, x1, at.y, half.y, -1) - at.y;
            if (up > 0 || down < 0)
            {
                bool above = up < MostLift && Taken.Aside(x0, at.y + up - half.y, x1, at.y + up + half.y, Wide, 90, out shift, plate);
                bool below = -down < MostLift && Taken.Aside(x0, at.y + down - half.y, x1, at.y + down + half.y, Wide, 90, out shift, plate);
                // Пока отряд ходит вокруг, табличка не прыгает сверху вниз: сторону меняет, только если это заметно ближе
                if (above && below) above = up + (now < 0 ? 60 : 0) < -down + (now > 0 ? 60 : 0);
                to = above ? up : below ? down : 0;
            }
            // Только что открытая сразу встаёт на место
            now = plate.localScale.x < 0.3f ? to : Mathf.Lerp(now, to, 1 - Mathf.Exp(-step * 9));
            lifts[plate] = now;
            return now;
        }

        /// <summary>Высота, на которой прямоугольник уже не задевает никого из отряда, если идти вверх (way = 1) или вниз.</summary>
        float Climb(float x0, float x1, float y, float half, int way)
        {
            for (int k = 0; k <= Crew.Count; k++)
            {
                bool clear = true;
                foreach (Vector4 c in Crew)
                {
                    if (x0 >= c.z || x1 <= c.x || y - half >= c.w || y + half <= c.y) continue;
                    y = way > 0 ? c.w + half + 6 : c.y - half - 6;
                    clear = false;
                }
                if (clear) break;
            }
            return y;
        }

        /// <summary>Дальше этого полоска от своего хозяина не отходит: станет непонятно, чья она.</summary>
        const float MostAside = 130, SlimAside = 64;

        /// <summary>Гасит надпись, которая оказалась под чем-то, и возвращает, когда место освободилось.</summary>
        public static void Fade(CanvasGroup look, bool hidden, float dt)
        {
            float to = hidden ? 0 : 1;
            if (look.alpha != to) look.alpha = Mathf.MoveTowards(look.alpha, to, dt * 7);
        }

        /// <summary>Место под кнопкой, табличкой, полоской отряда или словами над ней.</summary>
        public bool Hidden(float x, float y, float wide, float tall)
        {
            float x0 = x - wide * 0.5f, x1 = x + wide * 0.5f, y0 = y - tall * 0.5f, y1 = y + tall * 0.5f;
            if (Taken.Covers(x0, y0, x1, y1) || Around.Covers(x0, y0, x1, y1)) return true;
            if (!own.gameObject.activeSelf) return false;
            Vector2 me = own.anchoredPosition;
            float half = 68 * OwnSize - 4;
            if (x0 < me.x + half && x1 > me.x - half && y0 < me.y + 10 && y1 > me.y - 10) return true;
            me = fight.anchoredPosition;
            return fightShown > 0 && x0 < me.x + 127 && x1 > me.x - 127 && y0 < me.y + 18 && y1 > me.y - 18;
        }

        static bool Meets(Bar b, float x0, float y0, float x1, float y1)
        {
            float x = b.At.x + b.Side, y = b.At.y + b.Lift;
            return b.Look.alpha > 0.5f && x0 < x + East(b) && x1 > x - West(b) && y0 < y + Tall(b) - 6 * b.Full * b.Size && y1 > y - Low(b);
        }

        /// <summary>Сколько полоска занимает под своей серединой, над ней вместе с наградой и в стороны.</summary>
        const float Under = 11, Over = 44;
        static float Half(Bar b) { return (Width * 0.5f + 2) * b.Size; }
        static float Low(Bar b) { return Mathf.Lerp(7, Under, b.Full) * b.Size; }
        static float Tall(Bar b) { return Mathf.Lerp(8, Over, b.Full) * b.Size; }
        static float Signs(Bar b) { return b.Signs * b.Full * b.Size; }
        /// <summary>Докуда полоска тянется влево и вправо от своей середины вместе со знаками.</summary>
        static float West(Bar b) { return Half(b) + b.Odd * b.Full * b.Size + (b.Flipped ? Signs(b) : 0); }
        static float East(Bar b) { return Half(b) + (b.Flipped ? 0 : Signs(b)); }

        /// <summary>Сворачивает и разворачивает полоску: награда и знаки гаснут, сама она становится тоньше, число здоровья пропадает.</summary>
        static void Plump(Bar b)
        {
            b.More.alpha = b.Full;
            b.Back.rectTransform.sizeDelta = new Vector2(Width + 2, Mathf.Lerp(17, 23, b.Full));
            Color c = b.Hp.color; c.a = Mathf.Clamp01(b.Full * 2 - 1); b.Hp.color = c;
        }

        /// <summary>Цвет кольца и ещё не потраченных возрождений, как в роликах, и цвет потраченных.</summary>
        static readonly Color Alive = new Color(0.36f, 0.86f, 0.20f, 1), Spent = new Color(0.30f, 0.36f, 0.42f, 1);

        Timer NewTimer()
        {
            var t = new Timer { Root = Ui.Node("timer", low, Vector2.zero, Vector2.zero, new Vector2(80, 60)) };
            t.Look = t.Root.gameObject.AddComponent<CanvasGroup>();
            t.Back = Ui.Pic("circle", t.Root, C, new Vector2(0, 16), new Vector2(70, 70), new Color(0.07f, 0.1f, 0.14f, 0.78f));
            t.Ring = Ui.Pic("ring", t.Root, C, new Vector2(0, 16), new Vector2(64, 64), Alive);
            t.Ring.type = Image.Type.Filled;
            t.Ring.fillMethod = Image.FillMethod.Radial360;
            t.Ring.fillOrigin = 2;
            t.Moon = Ui.Pic("circle", t.Root, C, new Vector2(0, 16), new Vector2(54, 54), new Color(0.1f, 0.14f, 0.19f, 0.72f));
            t.Face = Ui.Pic("clock", t.Root, C, new Vector2(0, 17), new Vector2(47, 47), Color.white);
            Ui.Icn("moon", t.Moon.transform, C, new Vector2(20, 18), 26);
            t.Rack = Ui.Node("pips", t.Root, C, new Vector2(47, 16), new Vector2(19, 60));
            t.Plate = Ui.Pic("panel", t.Rack, C, Vector2.zero, new Vector2(19, 59), new Color(0.07f, 0.1f, 0.14f, 0.78f), 6f);
            t.Pips = new Image[6];
            for (int i = 0; i < t.Pips.Length; i++) t.Pips[i] = Ui.Pic("panel", t.Rack, C, Vector2.zero, new Vector2(13, 6), Alive, 12f);
            t.Text = Ui.Label("", t.Root, C, new Vector2(0, -31), new Vector2(120, 28), 23, Color.white);
            return t;
        }
    }
}
