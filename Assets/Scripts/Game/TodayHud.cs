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
        Text todayWord;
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
            todayButton = Ui.Btn("today", safe, new Vector2(0, 0.5f), new Vector2(64, ShopAt), new Vector2(104, 112), Color.white, OpenToday, "hud_dusk", 1.45f);
            todayIcon = Ui.Icn("today", todayButton.targetGraphic.transform, C, new Vector2(0, 16), 82);
            todayWord = Ui.Label(Lang.T("Сегодня"), todayButton.targetGraphic.transform, C, new Vector2(0, -37), new Vector2(110, 28), 18, Ui.Cream);
            todayGift = Dot(todayButton.targetGraphic.transform, new Vector2(1, 1), new Vector2(-10, -10), 30);

            restChip = Ui.Pic("hud_plate", safe, new Vector2(1, 1), Vector2.zero, new Vector2(ChipWide, 50), Color.white, 2.5f).rectTransform;
            Ui.Icn("tent", restChip, new Vector2(0, 0.5f), new Vector2(25, 0), 38);
            restText = Ui.Label("", restChip, C, new Vector2(19, 0), new Vector2(64, 32), 22, Ui.Gold);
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
                Toast("moon", Lang.T("На сегодня почти всё"), Lang.T("Новый день через ") + Hours(DayLeft) + ". " + Lang.T("Загляни в башню и к святыням"));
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
        // Сверху картинка одной земли: сколько побед в ней осталось и кнопка в путь. Под ней все шесть земель, что ещё сделать в выбранной и подарки дня.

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

        static readonly Color Spent = MeshKit.Hex(0x263142), Plenty = MeshKit.Hex(0x45B04F), Dusk = new Color(0.34f, 0.38f, 0.48f, 1), Shroud = new Color(0.05f, 0.07f, 0.11f, 0.8f);

        /// <summary>Большая картинка земли.</summary>
        class LandView { public Image Look, Lock; public Text Name, Bar, Now, GoText; public RectTransform Fill; public GameObject Track, Here; public Button Go; }
        class LandThumb { public Button Root; public Image Look, Lock, Here; public RectTransform Fill; public GameObject Track; }
        class ChoreTile { public Button Root; public Image Icon, Done; public Text Count, Name; public GameObject Gift; }

        /// <summary>Какая земля сейчас на большой картинке.</summary>
        int todayLand;

        void OpenToday()
        {
            Transform box = Open(Lang.T("Сегодня"), 1112);
            Opened = "today";
            var top = new Vector2(0.5f, 1);
            var left = new Vector2(0, 0.5f);
            todayLand = Mathf.Clamp(Core.Map.ZoneOf(world.Pos), 0, Story.Lands.Length - 1);

            Ui.Icn("moon", box, new Vector2(0, 1), new Vector2(42, -98), 42);
            Text day = Ui.Label("", box, new Vector2(0, 1), new Vector2(232, -98), new Vector2(330, 40), 20, Ui.Cream, TextAnchor.MiddleLeft, false);
            var tent = Ui.Icn("tent", box, new Vector2(1, 1), new Vector2(-246, -98), 38);
            Text rest = Ui.Label("", box, new Vector2(1, 1), new Vector2(-116, -98), new Vector2(222, 40), 19, Ui.Gold, TextAnchor.MiddleLeft, false);

            LandView view = BigLand(box, top, left);
            var thumbs = new LandThumb[Story.Lands.Length];
            for (int i = 0; i < thumbs.Length; i++)
            {
                int land = i;
                var t = thumbs[i] = new LandThumb { Root = Ui.Btn("view " + i, box, top, new Vector2((i - 2.5f) * 105.6f, -528), new Vector2(100, 90), Ui.Card, () => { Click(); todayLand = land; Refresh(); }) };
                Transform face = t.Root.targetGraphic.transform;
                t.Look = Ui.Pic("mini_" + i, face, C, new Vector2(0, 8), new Vector2(90, 62), Color.white);
                t.Track = Ui.Pic("panel", face, C, new Vector2(0, -34), new Vector2(90, 13), Ui.Ink, 6f).gameObject;
                t.Fill = Ui.Pic("panel", t.Track.transform, left, new Vector2(2, 0), new Vector2(86, 9), Plenty, 8f).rectTransform;
                t.Fill.pivot = left;
                t.Lock = Ui.Icn("lock", face, C, new Vector2(0, 0), 36);
                t.Here = Ui.Icn("flag", face, new Vector2(1, 1), new Vector2(-14, -8), 40);
            }

            Ui.Label(Lang.T("Что ещё можно успеть"), box, top, new Vector2(0, -603), new Vector2(620, 34), 25, Ui.Gold);
            var works = new ChoreTile[deeds.Length];
            for (int i = 0; i < works.Length; i++)
            {
                Chore c = deeds[i];
                var t = works[i] = new ChoreTile { Root = Ui.Btn("chore " + (int)c, box, top, new Vector2(i % 2 == 0 ? -159 : 159, -667 - i / 2 * 92), new Vector2(310, 84), Ui.Card, () => DoChore(c, todayLand)) };
                Transform face = t.Root.targetGraphic.transform;
                t.Icon = Ui.Icn(ChoreIcon(c), face, left, new Vector2(46, 1), 70);
                t.Name = Ui.Label("", face, left, new Vector2(155, 0), new Vector2(136, 60), 21, Ui.Cream, TextAnchor.MiddleLeft);
                t.Count = Ui.Label("", face, new Vector2(1, 0.5f), new Vector2(-48, 0), new Vector2(92, 44), 28, Color.white);
                t.Done = Ui.Icn("check", face, new Vector2(1, 0.5f), new Vector2(-48, 0), 44);
                if (c != Chore.Bosses) continue;
                // Имя у босса длинное, поэтому когда он вернётся, написано под ним
                t.Name.rectTransform.anchoredPosition = new Vector2(191, 16);
                t.Name.rectTransform.sizeDelta = new Vector2(208, 34);
                t.Count.rectTransform.anchorMin = t.Count.rectTransform.anchorMax = left;
                t.Count.rectTransform.anchoredPosition = new Vector2(191, -17);
                t.Count.rectTransform.sizeDelta = new Vector2(208, 34);
                t.Count.alignment = TextAnchor.MiddleLeft;
            }

            Ui.Label(Lang.T("Подарки дня"), box, top, new Vector2(0, -921), new Vector2(620, 34), 25, Ui.Gold);
            var tiles = new ChoreTile[gifts.Length];
            for (int i = 0; i < tiles.Length; i++)
            {
                Chore c = gifts[i];
                var t = tiles[i] = new ChoreTile { Root = Ui.Btn("chore " + (int)c, box, top, new Vector2((i - 1.5f) * 158.6f, -1014), new Vector2(152, 146), Ui.Card, () => DoChore(c, -1)) };
                Transform face = t.Root.targetGraphic.transform;
                t.Icon = Ui.Icn(ChoreIcon(c), face, C, new Vector2(-34, 27), 74);
                t.Count = Ui.Label("", face, C, new Vector2(37, 27), new Vector2(78, 44), 26, Color.white);
                t.Done = Ui.Icn("check", face, C, new Vector2(38, 27), 46);
                t.Name = Ui.Label(ChoreName(c), face, C, new Vector2(0, -40), new Vector2(144, 52), 19, Ui.Cream);
                t.Gift = Dot(face, new Vector2(1, 1), new Vector2(-8, -8), 26);
            }

            refreshWindow = () =>
            {
                day.text = Lang.T("Новый день через ") + Hours(DayLeft);
                tent.gameObject.SetActive(world.Rested > 0);
                rest.text = world.Rested > 0 ? Lang.T("Двойных наград: ") + world.Rested : "";
                Fill(view, todayLand);
                for (int i = 0; i < thumbs.Length; i++) Fill(thumbs[i], i);
                for (int i = 0; i < works.Length; i++) FillDeed(works[i], deeds[i]);
                for (int i = 0; i < tiles.Length; i++) FillGift(tiles[i], gifts[i]);
            };
            refreshWindow();
        }

        LandView BigLand(Transform box, Vector2 top, Vector2 left)
        {
            var v = new LandView();
            Transform frame = Ui.Pic("kit_well", box, top, new Vector2(0, -298), new Vector2(628, 346), Color.white, 1.6f).transform;
            v.Look = Ui.Pic("land_" + todayLand, frame, C, Vector2.zero, new Vector2(614, 332), Color.white);
            v.Lock = Ui.Icn("lock", frame, C, new Vector2(0, 52), 96);
            Transform strip = Ui.Pic("panel", frame, new Vector2(0.5f, 0), new Vector2(0, 68), new Vector2(618, 126), Shroud, 6f).transform;
            v.Name = Ui.Label("", strip, left, new Vector2(212, 37), new Vector2(392, 44), 33, Color.white, TextAnchor.MiddleLeft);
            v.Track = Ui.Pic("kit_well", strip, left, new Vector2(212, -3), new Vector2(392, 35), Color.white, 2.8f).gameObject;
            v.Fill = Ui.Pic("panel", v.Track.transform, left, new Vector2(3, 0), new Vector2(386, 29), Plenty, 3.4f).rectTransform;
            v.Fill.pivot = left;
            v.Bar = Ui.Label("", v.Track.transform, C, Vector2.zero, new Vector2(384, 34), 21, Color.white);
            v.Now = Ui.Label("", strip, left, new Vector2(212, -40), new Vector2(396, 30), 20, Ui.Cream, TextAnchor.MiddleLeft, false);
            v.Go = Ui.Btn("land", strip, new Vector2(1, 0.5f), new Vector2(-100, 2), new Vector2(176, 82), Ui.Blue, () => GoTo(todayLand));
            v.GoText = Ui.Label("", v.Go.targetGraphic.transform, C, Vector2.zero, new Vector2(166, 60), 27, Color.white);
            Image flag = Ui.Icn("flag", strip, new Vector2(1, 0.5f), new Vector2(-100, 16), 62);
            Ui.Label(Lang.T("ты здесь"), flag.transform, C, new Vector2(0, -48), new Vector2(180, 32), 22, Ui.Gold);
            v.Here = flag.gameObject;
            return v;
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
            v.Look.sprite = Ui.Icon("land_" + land);
            v.Look.color = open ? Color.white : Dusk;
            v.Lock.gameObject.SetActive(!open);
            v.Name.text = Story.Lands[land];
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
            t.Count.color = back != null ? Ui.Cream : boss ? Ui.Ember : Color.white;
            Ui.Size(t.Count, boss ? 23 : 28);
            t.Done.color = Ui.Green;
            t.Done.gameObject.SetActive(done && back == null);
            Ui.SetFace(t.Root, done || !open ? Spent : Ui.Card);
        }

        void FillGift(ChoreTile t, Chore c)
        {
            ChoreDay d = world.DayOf(c);
            bool tribute = c == Chore.Tower && world.TributeReady, gift = c != Chore.Tower && d.Ready > 0 || tribute, done = d.Open && d.Ready == 0 && !tribute;
            t.Icon.color = d.Open ? done ? new Color(0.7f, 0.74f, 0.8f, 0.75f) : Color.white : Dusk;
            t.Count.text = !d.Open ? c == Chore.Chest ? "VIP " + Content.DailyVip : "" : done ? "" : tribute && d.Ready == 0 ? "+" + Content.TributeCrystals(world.Floor) : d.All > 1 ? d.Ready + "/" + d.All : Lang.T("ждёт");
            Ui.Size(t.Count, d.Open && d.All == 1 && d.Ready > 0 || !d.Open ? 22 : 28);
            t.Count.color = gift ? Ui.Green : d.Open ? Color.white : Ui.Gold;
            t.Done.sprite = Ui.Icon(d.Open ? "check" : "lock");
            t.Done.color = d.Open ? Ui.Green : Color.white;
            t.Done.gameObject.SetActive(done || !d.Open && c != Chore.Chest);
            t.Gift.SetActive(gift);
            Ui.SetFace(t.Root, done || !d.Open ? Spent : Ui.Card);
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
