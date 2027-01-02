using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Дневные дела. Кнопка слева открывает окно «Сегодня»: сколько побед осталось в каждой земле и что ещё можно забрать.
    /// О том, что случилось за долгий перерыв, рассказывает сцена у костра в Homecoming.cs.
    /// </summary>
    public partial class Hud
    {
        /// <summary>С какой победы видна кнопка: первые минуты экран остаётся пустым.</summary>
        const int TodayFrom = 12;

        Button todayButton;
        Image todayIcon;
        GameObject todayGift;
        RectTransform restChip;
        Text restText;
        float restSize, todayTick, todayPulse, quietIn = 3;
        int restTold = -1;
        readonly bool[] quietTold = new bool[Story.Lands.Length];
        bool dayTold;

        public bool TodayShown { get { return todayButton.gameObject.activeSelf; } }

        void BuildToday()
        {
            todayButton = Ui.Bare("today", safe, new Vector2(0, 0.5f), new Vector2(SideAt, ShopAt), SideSize, OpenToday);
            todayIcon = Ui.Icn("today", todayButton.targetGraphic.transform, C, Vector2.zero, SideIcon - 6);
            todayGift = Dot(todayButton.targetGraphic.transform, new Vector2(1, 1), new Vector2(-14, -12), 30);

            restChip = Ui.Pic("hud_bare", safe, new Vector2(1, 1), Vector2.zero, new Vector2(ChipWide, 56), Color.white).rectTransform;
            Ui.Icn("tent", restChip, new Vector2(0, 0.5f), new Vector2(24, 0), 50);
            restText = Ui.Label("", restChip, C, new Vector2(20, 0), new Vector2(70, 34), 24, Ui.Gold);
            restChip.gameObject.SetActive(false);
        }

        /// <summary>Значок отдыха стоит в одном ряду с благословениями, x — первое свободное место.</summary>
        void TickRest(float dt, float x)
        {
            restSize = Mathf.MoveTowards(restSize, world.Rested > 0 ? 1 : 0, dt * 5);
            if (restChip.gameObject.activeSelf != restSize > 0) restChip.gameObject.SetActive(restSize > 0);
            if (restSize <= 0) return;
            restChip.localScale = Vector3.one * restSize;
            restChip.anchoredPosition = new Vector2(x, -198);
            if (restTold == world.Rested) return;
            restTold = world.Rested;
            restText.text = "×" + restTold;
        }

        void TickToday(float dt, float time)
        {
            todayPulse = Mathf.MoveTowards(todayPulse, 0, dt * 0.25f);
            todayButton.transform.localScale = Vector3.one * (1 + (todayPulse > 0 ? Mathf.Abs(Mathf.Sin(time * 5)) * 0.1f : 0));

            todayTick -= dt;
            if (todayTick <= 0)
            {
                todayTick = 1;
                todayGift.SetActive(world.GiftsReady > 0);
                if (Opened == "today" && refreshWindow != null) refreshWindow(); // часы до нового дня идут и при открытом окне
            }

            quietIn -= dt;
            if (quietIn > 0 || WindowOpen || world.Dead || world.InTower || !TodayShown) return;
            quietIn = 2;
            WatchQuiet();
        }

        /// <summary>Когда вокруг почти никого не осталось, один раз подсказывает, где сейчас много врагов или когда ждать остальных.</summary>
        void WatchQuiet()
        {
            int land = Core.Map.ZoneOf(world.Pos), left = 0, full = 0;
            LandDay here = world.DayOf(land);
            if (!here.Quiet)
            {
                if (here.Now > here.All * 0.35f) quietTold[land] = false;
                return;
            }
            for (int i = 0; i <= world.OpenGates && i < Story.Lands.Length; i++) { LandDay d = world.DayOf(i); left += d.Left; full += d.Full; }
            if (left <= full * 0.05f)
            {
                if (dayTold) return;
                dayTold = quietTold[land] = true;
                todayPulse = 1;
                Toast("moon", Lang.T("На сегодня почти всё"), Lang.T("До нового дня ") + Hours(DayLeft) + ". " + Lang.T("Загляни в башню и к святыням"));
                return;
            }
            if (quietTold[land]) return;
            quietTold[land] = true;
            todayPulse = 1;
            int busy = world.BusiestLand(land);
            string soon = here.Soon > 0 ? Lang.T("Ближайший враг вернётся через ") + Ui.Clock(here.Next) : Lang.T("До завтра сюда никто не вернётся");
            Toast("clock", Lang.T("Здесь почти никого"), soon + (busy >= 0 ? ". " + Lang.T("Больше всего врагов: ") + Story.Lands[busy] : ""));
        }

        /// <summary>С новым днём подсказки о пустой земле снова в силе.</summary>
        public void DayBegins() { dayTold = false; System.Array.Clear(quietTold, 0, quietTold.Length); }

        /// <summary>Сколько секунд до местной полуночи.</summary>
        static float DayLeft { get { return 86400 - (float)System.DateTime.Now.TimeOfDay.TotalSeconds; } }

        static string Hours(float seconds)
        {
            int m = Mathf.Max(1, Mathf.CeilToInt(seconds / 60)), h = m / 60;
            return h >= 48 ? h / 24 + Lang.T(" дн ") + h % 24 + Lang.T(" ч") : h > 0 ? h + Lang.T(" ч ") + m % 60 + Lang.T(" мин") : m + Lang.T(" мин");
        }

        // ---------- Окно «Сегодня» ----------
        // Сверху живой вид одной земли (Postcard.cs): сколько побед в ней осталось и кнопка в путь. Под ней все шесть земель, что ещё сделать в выбранной и подарки дня.

        /// <summary>Дела в самой земле и подарки, для которых идти никуда не надо.</summary>
        static readonly Chore[] deeds = { Chore.Bosses, Chore.Camps, Chore.Marks, Chore.Orders, Chore.Shrines, Chore.Growths }, gifts = { Chore.Kits, Chore.Soul, Chore.Chest, Chore.Tower };

        static string ChoreIcon(Chore c)
        {
            switch (c)
            {
                case Chore.Kits: return "shop";
                case Chore.Soul: return "soul";
                case Chore.Chest: return "daily";
                case Chore.Tower: return "tower";
                case Chore.Shrines: return "shrine";
                case Chore.Camps: return "den";
                case Chore.Marks: return "paw";
                case Chore.Growths: return "chop";
                case Chore.Orders: return "board";
                default: return "skull";
            }
        }

        static string ChoreName(Chore c)
        {
            switch (c)
            {
                case Chore.Kits: return Lang.T("Наборы в лавке");
                case Chore.Soul: return Lang.T("Дар Древа");
                case Chore.Chest: return Lang.T("Сундук VIP");
                case Chore.Tower: return Lang.T("Башня боссов");
                case Chore.Shrines: return Lang.T("Святыни");
                case Chore.Camps: return Lang.T("Лагеря врагов");
                case Chore.Marks: return Lang.T("Меченые звери");
                case Chore.Growths: return Lang.T("Рубка");
                default: return Lang.T("Заказы");
            }
        }

        static readonly Color Spent = MeshKit.Hex(0x263142), Plenty = MeshKit.Hex(0x45B04F), Dusk = new Color(0.34f, 0.38f, 0.48f, 1);

        /// <summary>Большой вид земли с надписями.</summary>
        class LandView { public Postcard Card; public Image Lock; public Text Name, Bar, Now, GoText; public RectTransform Fill; public GameObject Track, Here; public Button Go; }
        class LandThumb { public Button Root; public Image Look, Lock, Here; public RectTransform Fill; public GameObject Track; }
        class ChoreTile { public Button Root; public Image Icon, Done, Glow; public Text Count, Name; public GameObject Gift, Track; public RectTransform Fill; public bool Calls; }

        /// <summary>Какая земля сейчас на большой картинке.</summary>
        int todayLand;

        // Высоты окна: картина занимает всё, что осталось от экрана, поэтому на высоком телефоне земля видна вся, а на коротком её срез
        const float TodayHeight = 1128, CardTop = 78, CardLeast = 377;
        /// <summary>Подложки дел по порядку deeds и свет за их значками.</summary>
        static readonly Color[] deedLight = { MeshKit.Hex(0xFF7A6A), MeshKit.Hex(0xFFA65A), MeshKit.Hex(0xFFDF82), MeshKit.Hex(0x8CC4FF), MeshKit.Hex(0x7CF4F0), MeshKit.Hex(0xA8F07E) };
        static readonly Color Tired = new Color(0.50f, 0.56f, 0.70f, 1);

        LandView todayView;
        ChoreTile[] todayGifts;
        float todayIdle, todayAge;

        /// <summary>На сколько картина может вырасти: сколько экрана осталось над окном и под ним.</summary>
        float TodayRoom()
        {
            float screen = Screen.height / canvas.scaleFactor, free = screen * (safe.anchorMax.y - safe.anchorMin.y) - TodayHeight - 40 - 24;
            return Mathf.Clamp(free, 0, Postcard.Whole - 12 - CardLeast);
        }

        void OpenToday()
        {
            float more = TodayRoom();
            float high = Screen.height / canvas.scaleFactor;
            Transform box = Open(Lang.T("Сегодня"), TodayHeight + more, "open", more > 0 ? high * (1 - safe.anchorMax.y - safe.anchorMin.y) * 0.5f : 0);
            Opened = "today";
            todayIdle = todayAge = 0;
            var top = new Vector2(0.5f, 1);
            var left = new Vector2(0, 0.5f);
            todayLand = Mathf.Clamp(Core.Map.ZoneOf(world.Pos), 0, Story.Lands.Length - 1);

            LandView view = todayView = BigLand(box, top, left, CardLeast + more);
            // Сколько осталось до нового дня и сколько двойных наград: таблички на небе
            Transform sky = Ui.Pic("hud_pill", box, top, new Vector2(-144, -CardTop - 40), new Vector2(312, 44), Color.white, 2.2f).transform;
            Ui.Icn("moon", sky, left, new Vector2(24, 1), 40);
            Text day = Ui.Label("", sky, left, new Vector2(178, 0), new Vector2(264, 34), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            Transform tent = Ui.Pic("hud_pill", box, top, new Vector2(161, -CardTop - 40), new Vector2(276, 44), Color.white, 2.2f).transform;
            Ui.Icn("tent", tent, left, new Vector2(25, 2), 38);
            Text rest = Ui.Label("", tent, left, new Vector2(159, 0), new Vector2(226, 34), 21, Ui.Gold, TextAnchor.MiddleLeft, false);

            float y = -CardTop - CardLeast - 14 - more - 57;
            var thumbs = new LandThumb[Story.Lands.Length];
            for (int i = 0; i < thumbs.Length; i++)
            {
                int land = i;
                var t = thumbs[i] = new LandThumb { Root = Ui.Btn("view " + i, box, top, new Vector2((i - 2.5f) * 105.6f, y), new Vector2(100, 90), Ui.Card, () => { Click(); todayLand = land; Refresh(); }) };
                Transform face = t.Root.targetGraphic.transform;
                t.Look = Ui.Pic("mini_" + i, face, C, new Vector2(0, 8), new Vector2(90, 62), Color.white);
                t.Track = Ui.Pic("panel", face, C, new Vector2(0, -34), new Vector2(90, 13), Ui.Ink, 6f).gameObject;
                t.Fill = Ui.Pic("panel", t.Track.transform, left, new Vector2(2, 0), new Vector2(86, 9), Plenty, 8f).rectTransform;
                t.Fill.pivot = left;
                t.Lock = Ui.Icn("lock", face, C, new Vector2(0, 0), 36);
                t.Here = Ui.Icn("flag", face, new Vector2(1, 1), new Vector2(-14, -8), 40);
            }

            y -= 78;
            Ribbon(box, Lang.T("Что ещё можно успеть"), Ui.Blue, y);
            y -= 73;
            var works = new ChoreTile[deeds.Length];
            for (int i = 0; i < works.Length; i++)
            {
                Chore c = deeds[i];
                var t = works[i] = new ChoreTile { Root = Ui.Btn("chore " + (int)c, box, top, new Vector2(i % 2 == 0 ? -159 : 159, y - i / 2 * 92), new Vector2(310, 86), Color.white, () => DoChore(c, todayLand), "kit_deed" + i, 1.7f) };
                Transform face = t.Root.targetGraphic.transform;
                t.Glow = Ui.Pic("glow", face, left, new Vector2(48, 1), new Vector2(104, 82), deedLight[i]);
                t.Icon = Ui.Icn(ChoreIcon(c), face, left, new Vector2(48, 1), 76);
                t.Name = Ui.Label("", face, left, new Vector2(161, 10), new Vector2(144, 56), 21, Ui.Cream, TextAnchor.MiddleLeft);
                t.Count = Ui.Label("", face, new Vector2(1, 0.5f), new Vector2(-45, 0), new Vector2(84, 44), 28, Color.white);
                t.Done = Ui.Icn("check", face, new Vector2(1, 0.5f), new Vector2(-46, 0), 46);
                if (c != Chore.Bosses)
                {
                    t.Track = Ui.Pic("panel", face, left, new Vector2(154, -26), new Vector2(130, 12), new Color(0, 0, 0, 0.45f), 6f).gameObject;
                    t.Fill = Ui.Pic("panel", t.Track.transform, left, new Vector2(2, 0), new Vector2(126, 8), deedLight[i], 8f).rectTransform;
                    t.Fill.pivot = left;
                    continue;
                }
                // Имя у босса длинное, поэтому когда он вернётся, написано под ним
                t.Name.rectTransform.anchoredPosition = new Vector2(195, 16);
                t.Name.rectTransform.sizeDelta = new Vector2(204, 34);
                t.Count.rectTransform.anchorMin = t.Count.rectTransform.anchorMax = left;
                t.Count.rectTransform.anchoredPosition = new Vector2(195, -17);
                t.Count.rectTransform.sizeDelta = new Vector2(204, 34);
                t.Count.alignment = TextAnchor.MiddleLeft;
            }

            y -= 2 * 92 + 73;
            Ribbon(box, Lang.T("Подарки дня"), MeshKit.Hex(0xE07A1E), y);
            y -= 102;
            var tiles = todayGifts = new ChoreTile[gifts.Length];
            for (int i = 0; i < tiles.Length; i++)
            {
                Chore c = gifts[i];
                var t = tiles[i] = new ChoreTile { Root = Ui.Btn("chore " + (int)c, box, top, new Vector2((i - 1.5f) * 158.6f, y), new Vector2(152, 146), Color.white, () => DoChore(c, -1), "kit_rich", 1.5f) };
                Transform face = t.Root.targetGraphic.transform;
                t.Glow = Ui.Pic("glow", face, C, new Vector2(-34, 26), new Vector2(130, 118), new Color(1, 0.95f, 0.7f, 0.6f));
                t.Icon = Ui.Icn(ChoreIcon(c), face, C, new Vector2(-35, 27), 80);
                t.Count = Ui.Label("", face, C, new Vector2(34, 27), new Vector2(76, 44), 26, Color.white);
                t.Done = Ui.Icn("check", face, C, new Vector2(35, 27), 46);
                t.Name = Ui.Label(ChoreName(c), face, C, new Vector2(0, -40), new Vector2(140, 52), 19, Ui.Cream);
                t.Gift = Dot(face, new Vector2(1, 1), new Vector2(-8, -8), 26);
            }

            refreshWindow = () =>
            {
                day.text = Lang.T("До нового дня ") + (DayLeft >= 3600 ? (int)(DayLeft / 3600) + Lang.T(" ч") : Hours(DayLeft)); // с минутами строка не влезала в плашку
                tent.gameObject.SetActive(world.Rested > 0);
                rest.text = world.Rested > 0 ? Lang.T("Двойных наград: ") + world.Rested : "";
                Fill(view, todayLand);
                for (int i = 0; i < thumbs.Length; i++) Fill(thumbs[i], i);
                for (int i = 0; i < works.Length; i++) FillDeed(works[i], deeds[i]);
                for (int i = 0; i < tiles.Length; i++) FillGift(tiles[i], gifts[i]);
            };
            refreshWindow();
        }

        LandView BigLand(Transform box, Vector2 top, Vector2 left, float high)
        {
            var v = new LandView();
            Transform frame = Ui.Pic("kit_well", box, top, new Vector2(0, -CardTop - (high + 14) * 0.5f), new Vector2(628, high + 14), Color.white, 1.6f).transform;
            v.Card = new Postcard(frame, high);
            v.Lock = Ui.Icn("lock", frame, C, new Vector2(0, 46), 104);
            var low = new Vector2(0.5f, 0);
            Ui.Pic("fade", frame, low, new Vector2(0, 107), new Vector2(Postcard.Wide, 200), new Color(0.05f, 0.06f, 0.12f, 0.92f));
            Transform strip = Ui.Node("strip", frame, low, new Vector2(0, 70), new Vector2(Postcard.Wide, 126));
            v.Name = Ui.Label("", strip, left, new Vector2(222, 40), new Vector2(412, 50), 38, Color.white, TextAnchor.MiddleLeft);
            v.Track = Ui.Pic("kit_well", strip, left, new Vector2(212, -4), new Vector2(392, 35), Color.white, 2.8f).gameObject;
            v.Fill = Ui.Pic("panel", v.Track.transform, left, new Vector2(3, 0), new Vector2(386, 29), Plenty, 3.4f).rectTransform;
            v.Fill.pivot = left;
            v.Bar = Ui.Label("", v.Track.transform, C, Vector2.zero, new Vector2(384, 34), 21, Color.white);
            v.Now = Ui.Label("", strip, left, new Vector2(214, -40), new Vector2(396, 30), 20, Ui.Cream, TextAnchor.MiddleLeft, false);
            v.Go = Ui.Btn("land", strip, new Vector2(1, 0.5f), new Vector2(-100, 2), new Vector2(176, 82), Ui.Blue, () => GoTo(todayLand));
            v.GoText = Ui.Label("", v.Go.targetGraphic.transform, C, Vector2.zero, new Vector2(166, 60), 27, Color.white);
            Image flag = Ui.Icn("flag", strip, new Vector2(1, 0.5f), new Vector2(-100, 16), 62);
            Ui.Label(Lang.T("ты здесь"), flag.transform, C, new Vector2(0, -48), new Vector2(180, 32), 22, Ui.Gold);
            v.Here = flag.gameObject;
            return v;
        }

        /// <summary>Картина живёт, подарки, которые ждут, подпрыгивают по очереди.</summary>
        void TickToday(float dt)
        {
            if (todayView == null) return;
            if (window == null || Opened != "today")
            {
                todayIdle += dt;
                if (todayIdle < 1) return; // окно ещё уходит с экрана
                todayView = null;
                todayGifts = null;
                if (Opened != "stats" && Opened != "tower") Postcard.Drop();
                return;
            }
            todayAge += dt;
            todayView.Card.Tick(Mathf.Min(dt, 1 / 30f));
            for (int i = 0; i < todayGifts.Length; i++)
            {
                ChoreTile t = todayGifts[i];
                float beat = (todayAge * 0.55f + 4 - i * 0.22f) % 1, hop = t.Calls && beat < 0.32f ? Mathf.Sin(beat / 0.32f * Mathf.PI) : 0, squash = t.Calls && beat >= 0.32f && beat < 0.44f ? Mathf.Sin((beat - 0.32f) / 0.12f * Mathf.PI) : 0;
                t.Icon.rectTransform.anchoredPosition = new Vector2(-35, 27 + 11 * hop);
                t.Icon.rectTransform.localScale = new Vector3(1 + 0.08f * squash, 1 - 0.10f * squash, 1);
            }
        }

        /// <summary>Доля побед, что остались в этой земле на сегодня.</summary>
        static void Level(RectTransform fill, LandDay d, float wide)
        {
            float k = d.Full > 0 ? Mathf.Clamp01(d.Left / (float)d.Full) : 0;
            fill.gameObject.SetActive(k > 0.03f);
            fill.sizeDelta = new Vector2(wide * k, fill.sizeDelta.y);
            fill.GetComponent<Image>().color = k > 0.25f ? Plenty : Ui.Ember;
        }

        void Fill(LandView v, int land)
        {
            bool open = land <= world.OpenGates, here = Core.Map.ZoneOf(world.Pos) == land;
            LandDay d = open ? world.DayOf(land) : new LandDay();
            v.Card.Show(land, open);
            v.Lock.gameObject.SetActive(!open);
            v.Name.text = Story.Lands[land];
            v.Name.fontSize = v.Name.text.Length > 15 ? 32 : 38;
            v.Track.SetActive(open);
            if (open)
            {
                Level(v.Fill, d, 386);
                v.Bar.text = Lang.T("Побед осталось: ") + d.Left + Lang.T(" из ") + d.Full;
                v.Now.text = Lang.T("Врагов сейчас: ") + d.Now + ", " + (d.Now == d.All ? Lang.T("все на месте") : d.Soon > 0 ? "+1 " + Lang.T("через ") + Ui.Clock(d.Next) : Lang.T("остальные завтра"));
                v.Now.color = d.Quiet ? MeshKit.Hex(0xFF9C7A) : Ui.Cream;
            }
            else
            {
                v.Now.text = Lang.T("Откроется после ") + Content.GateBoss(land).Of;
                v.Now.color = Ui.Gold;
            }
            bool fire = FireIn(land) >= 0, can = open ? !fire || world.CanTravel : land == world.OpenGates + 1;
            v.Here.SetActive(here);
            v.Go.gameObject.SetActive(open ? !here : can);
            v.GoText.text = !open ? Lang.T("К боссу") : fire ? Lang.T("Туда") : Lang.T("Вести");
            v.Go.interactable = can;
            Ui.SetFace(v.Go, !can ? Ui.Grey : open && fire ? Ui.Ember : Ui.Blue);
        }

        void Fill(LandThumb t, int land)
        {
            bool open = land <= world.OpenGates;
            Ui.SetFace(t.Root, land == todayLand ? Ui.Gold : open ? Ui.Card : Spent);
            t.Look.color = open ? Color.white : Dusk;
            t.Lock.gameObject.SetActive(!open);
            t.Track.SetActive(open);
            t.Here.gameObject.SetActive(Core.Map.ZoneOf(world.Pos) == land);
            if (open) Level(t.Fill, world.DayOf(land), 86);
        }

        /// <summary>Дело в выбранной земле. У босса вместо счёта видно, ждёт ли он и когда вернётся.</summary>
        void FillDeed(ChoreTile t, Chore c)
        {
            ChoreDay d = world.DayOf(c, todayLand);
            bool open = todayLand <= world.OpenGates && d.All > 0, done = open && d.Ready == 0, boss = c == Chore.Bosses;
            Enemy lord = boss ? world.LordOf(todayLand) : null;
            string back = done && boss && lord.RevivesLeft > 0 ? Ui.Clock(lord.RespawnLeft) : null;
            if (boss) t.Icon.sprite = Ui.Icon("boss_" + Content.TowerBosses[todayLand]);
            t.Name.text = boss ? lord.Def.Name : ChoreName(c);
            t.Name.color = open ? Ui.Cream : MeshKit.Hex(0x8A97A6);
            t.Icon.color = open ? done ? new Color(0.7f, 0.74f, 0.8f, 0.75f) : Color.white : Dusk;
            t.Count.text = !open ? "" : back != null ? back : done ? "" : boss ? Lang.T("ждёт") : d.Ready + "/" + d.All;
            t.Count.color = back != null ? Ui.Cream : boss ? Ui.Gold : Color.white;
            Ui.Size(t.Count, boss ? 23 : 28);
            if (boss) t.Name.rectTransform.anchoredPosition = new Vector2(195, t.Count.text == "" ? 0 : 16);
            t.Done.color = Ui.Green;
            t.Done.gameObject.SetActive(done && back == null);
            t.Glow.gameObject.SetActive(open && !done);
            if (t.Track != null)
            {
                float k = open ? Mathf.Clamp01(d.Ready / (float)d.All) : 0;
                t.Track.SetActive(open && !done);
                t.Fill.sizeDelta = new Vector2(Mathf.Max(8, 126 * k), 8);
                t.Name.rectTransform.anchoredPosition = new Vector2(161, open && !done ? 10 : 0);
            }
            Paint(t.Root, open && !done);
        }

        /// <summary>Плитка в полном цвете или погасшая.</summary>
        static void Paint(Button b, bool lit)
        {
            Color c = lit ? Color.white : Tired;
            b.targetGraphic.color = c;
            b.GetComponent<Image>().color = MeshKit.Shade(c, 0.55f);
        }

        void FillGift(ChoreTile t, Chore c)
        {
            ChoreDay d = world.DayOf(c);
            bool tribute = c == Chore.Tower && world.TributeReady, gift = c != Chore.Tower && d.Ready > 0 || tribute, done = d.Open && d.Ready == 0 && !tribute;
            t.Icon.color = d.Open ? done ? new Color(0.7f, 0.74f, 0.8f, 0.75f) : Color.white : Dusk;
            t.Count.text = !d.Open ? c == Chore.Chest ? "VIP " + Content.DailyVip : "" : done ? "" : tribute && d.Ready == 0 ? "+" + Content.TributeCrystals(world.Floor) : d.All > 1 ? d.Ready + "/" + d.All : Lang.T("ждёт");
            Ui.Size(t.Count, d.Open && d.All == 1 && d.Ready > 0 || !d.Open ? 22 : 28);
            t.Count.color = d.Open ? Color.white : Ui.Gold;
            t.Done.sprite = Ui.Icon(d.Open ? "check" : "lock");
            t.Done.color = d.Open ? Ui.Green : Color.white;
            t.Done.gameObject.SetActive(done || !d.Open && c != Chore.Chest);
            t.Gift.SetActive(gift);
            t.Calls = gift;
            t.Glow.gameObject.SetActive(gift);
            t.Root.GetComponent<Image>().sprite = ((Image)t.Root.targetGraphic).sprite = Ui.Icon(gift ? "kit_gift" : "kit_rich");
            Paint(t.Root, d.Open && !done);
        }

        /// <summary>Горящий очаг этой земли, ближний к её началу, или -1.</summary>
        int FireIn(int land)
        {
            for (int i = 0; i < world.Lit.Length; i++) if (world.Lit[i] && Core.Map.ZoneOf(world.Map.Hearths[i].Pos) == land) return i;
            return -1;
        }

        void GoTo(int land)
        {
            if (land > world.OpenGates) { Lead(world.LordOf(land - 1).Home + new V2(0, -6)); return; } // ворота откроет её хозяин
            int fire = FireIn(land);
            if (fire >= 0) { if (world.Travel(fire)) { Flag = null; Close(); } else if (OnSound != null) OnSound("no"); return; }
            for (int i = 0; i < world.Map.Hearths.Count; i++) if (Core.Map.ZoneOf(world.Map.Hearths[i].Pos) == land) { Lead(world.Map.Hearths[i].Pos); return; }
        }

        /// <summary>Ставит метку и закрывает окно: дальше ведут стрелка и дорожка на земле.</summary>
        void Lead(V2 at)
        {
            Seek = null;
            Flag = at;
            if (OnSound != null) OnSound("flag");
            Close();
        }

        void DoChore(Chore c, int land)
        {
            ChoreDay d = world.DayOf(c, land);
            if (land > world.OpenGates) { if (OnSound != null) OnSound("no"); return; } // о замке уже сказано на картинке
            if (!d.Open && c != Chore.Chest)
            {
                if (OnSound != null) OnSound("no");
                Close();
                string boss = c == Chore.Soul ? Content.TreeBoss : c == Chore.Tower ? Content.TowerKey : null;
                Toast("lock", ChoreName(c), boss != null ? Lang.T("Откроется после ") + Content.Enemy(boss).Of : Lang.T("Откроется дальше по дороге"));
                return;
            }
            switch (c)
            {
                case Chore.Kits: OpenShop(ShopPower); return;
                case Chore.Soul: OpenShop(ShopSouls); return;
                case Chore.Chest: Close(); TakeDaily(); return;
            }
            if (d.At.HasValue) { Lead(d.At.Value); return; }
            if (OnSound != null) OnSound("no");
            if (c != Chore.Tower || !world.FloorLocked) return;
            Close();
            Toast("tower", ChoreName(c), Lang.T("Дальше только после ") + world.NextFloor.Boss.Of);
        }
    }
}
