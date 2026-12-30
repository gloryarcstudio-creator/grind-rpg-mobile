using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Экранный интерфейс: миникарта, задание, отряд, лавка, настройки.</summary>
    public partial class Hud
    {
        public readonly Joystick Stick;
        public readonly Minimap Map;
        public UnityAction OnReset, OnVipReset, OnFast, OnCheckup, OnPortal, OnLanguage, OnQuit;
        /// <summary>Переключают музыку и звуки, возвращают новое состояние.</summary>
        public System.Func<bool> OnMusic, OnSounds;
        public bool MusicOn, SoundOn;
        /// <summary>Какое окно открыто: shop, squad, gear, titan, map или ничего.</summary>
        public string Opened;
        /// <summary>Куда вести вместо задания: например, к костру, когда здоровья мало.</summary>
        public V2? Detour;
        public UnityAction<PackDef> OnPack;
        public UnityAction<string> OnSound;

        readonly World world;
        readonly Canvas canvas;
        /// <summary>Капсула hud_pill высотой 46: край картинки 47 точек сжат ровно до половины высоты.</summary>
        const float PillThick = 96f / 46;
        readonly RectTransform safe, arrow, questBox, toast;
        readonly Text questTitle, questText, crystals, power, toastText, toastSub;
        readonly Image toastIcon, vignette, brim, fade, questIcon;
        readonly Button[] slots = new Button[Content.MaxSlots];
        readonly GameObject[] slotTag = new GameObject[Content.MaxSlots];
        readonly Image[] slotFace = new Image[Content.MaxSlots], slotType = new Image[Content.MaxSlots];
        readonly Text[] slotLevel = new Text[Content.MaxSlots];
        readonly Button squadButton, shopButton, dailyButton;
        readonly Image shopIcon;
        readonly Text shopWord;
        readonly GameObject shopGift;
        readonly Text vipLevel, dailyText, slotVip, petLevel;
        readonly Button petSlot;
        readonly Image petFace, petLock;
        readonly Image dailyIcon;
        class News { public string Icon, Title, Text; public Urge When; }
        readonly List<News> toasts = new List<News>();
        News told;
        float toastLeft, questPulse, hurt;
        GameObject window;
        readonly Flow flow;
        UnityAction refreshWindow;
        bool confirmReset;

        static readonly Vector2 C = new Vector2(0.5f, 0.5f);
        /// <summary>Высота кнопки лавки у правого края, от середины экрана.</summary>
        public const float ShopAt = 54;

        public bool WindowOpen { get { return window != null || feast != null || unbox != null || vipSheet != null || wakeSheet != null || Unpacking || Scene; } }

        public Hud(World world, Canvas canvas)
        {
            this.world = world;
            this.canvas = canvas;
            flow = new Flow(canvas.transform);

            vignette = Ui.Pic("vignette", canvas.transform, C, Vector2.zero, Vector2.zero, Color.clear);
            Stretch(vignette.rectTransform);
            brim = Ui.Pic("brim", canvas.transform, C, Vector2.zero, Vector2.zero, Color.clear);
            Stretch(brim.rectTransform);
            brim.gameObject.SetActive(false);
            Stick = Ui.Fill("joystick", canvas.transform).gameObject.AddComponent<Joystick>();
            Stick.Canvas = canvas;
            Stick.Build();

            safe = Ui.Fill("safe area", canvas.transform);
            FitSafeArea();

            // Верх: карта слева, задание и кристаллы справа
            Map = new Minimap(world, safe, new Vector2(98, -98), 160, OpenMap);
            if (world.Circle > 0)
            {
                var badge = Ui.Pic("panel", safe, new Vector2(0, 1), new Vector2(98, -172), new Vector2(104, 30), Ui.Ink, 3f);
                Ui.Label(Lang.T("Круг ") + (world.Circle + 1), badge.transform, C, Vector2.zero, new Vector2(100, 28), 19, Ui.Gold);
            }
            Ui.Btn("settings", safe, new Vector2(0, 1), new Vector2(48, -216), new Vector2(62, 62), Color.white, OpenSettings, "hud_dusk", 2f).gameObject.AddComponent<CanvasGroup>().alpha = 0.92f;
            Ui.Icn("gear", safe.GetChild(safe.childCount - 1).GetChild(0), C, Vector2.zero, 44);

            var vip = Ui.Btn("vip", safe, new Vector2(0, 1), new Vector2(136, -216), new Vector2(108, 62), Color.white, () => OpenVip(0), "hud_dusk", 2f);
            vip.gameObject.AddComponent<CanvasGroup>().alpha = 0.92f;
            Ui.Icn("vip", vip.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(25, 3), 46);
            vipLevel = Ui.Label("", vip.targetGraphic.transform, C, new Vector2(20, 0), new Vector2(70, 40), 19, Ui.Gold);

            questBox = Ui.Pic("hud_plate", safe, new Vector2(1, 1), new Vector2(-196, -64), new Vector2(364, 100), Color.white, 1.7f).rectTransform;
            questBox.gameObject.name = "quest";
            var ask = questBox.gameObject.AddComponent<Button>();
            ask.targetGraphic = questBox.GetComponent<Image>();
            ask.targetGraphic.raycastTarget = true;
            ask.onClick.AddListener(ShowGoal);
            questIcon = Ui.Icn("quest", questBox, new Vector2(0, 0.5f), new Vector2(42, 0), 60);
            questTitle = Ui.Label("", questBox, new Vector2(0, 1), new Vector2(212, -24), new Vector2(280, 34), 25, Ui.Gold, TextAnchor.MiddleLeft);
            questText = Ui.Label("", questBox, new Vector2(0, 1), new Vector2(209, -66), new Vector2(274, 54), Ui.Least, Ui.Cream, TextAnchor.MiddleLeft, false);

            var purse = Ui.Pic("hud_pill", safe, new Vector2(1, 1), new Vector2(-84, -146), new Vector2(136, 46), Color.white, PillThick);
            Ui.Icn("crystal", purse.transform, new Vector2(0, 0.5f), new Vector2(19, 1), 52);
            crystals = Ui.Label("0", purse.transform, C, new Vector2(18, 0), new Vector2(96, 40), 25, Color.white);
            var might = Ui.Pic("hud_pill", safe, new Vector2(1, 1), new Vector2(-240, -146), new Vector2(146, 46), Color.white, PillThick);
            Ui.Icn("crit", might.transform, new Vector2(0, 0.5f), new Vector2(19, 1), 52);
            power = Ui.Label("0", might.transform, C, new Vector2(18, 0), new Vector2(110, 40), 25, Color.white);

            // Стрелка к цели задания
            arrowFace = Ui.Icn("arrow", canvas.transform, Vector2.zero, Vector2.zero, 46);
            arrow = arrowFace.rectTransform;
            arrow.SetSiblingIndex(1);

            // Низ: отряд, последнее место открывает VIP
            const int vipSlot = Content.MaxSlots - 1;
            leadRim = Ui.Pic("panel", safe, new Vector2(0, 0), new Vector2(46, 66), new Vector2(91, 93), Ui.Gold, 1.7f);
            for (int i = 0; i < slots.Length; i++)
            {
                int k = i;
                slots[i] = Ui.Btn("slot " + i, safe, new Vector2(0, 0), new Vector2(46 + i * 83, 66), new Vector2(80, 80), Color.white, () => PressSlot(k), "cell_off", 1.2f);
                Transform face = slots[i].targetGraphic.transform;
                slotFace[i] = Ui.Icn("lock", face, C, Vector2.zero, 72);
                slotType[i] = Ui.Badge("melee", face, new Vector2(0, 1), new Vector2(9, -7), 36);
                slotTag[i] = Ui.Pic("panel", face, new Vector2(1, 0), new Vector2(-23, 15), new Vector2(42, 25), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.78f), 3.6f).gameObject;
                slotLevel[i] = Ui.Label("", slotTag[i].transform, C, Vector2.zero, new Vector2(60, 25), 21, Color.white);
                BuildCharge(i);
            }
            leadMark = Ui.Icn("lead", slots[0].targetGraphic.transform, new Vector2(0.5f, 1), new Vector2(0, 13), 40);
            BuildShouts();
            slotVip = Ui.Label("", slots[vipSlot].targetGraphic.transform, new Vector2(0.5f, 0), new Vector2(0, 17), new Vector2(90, 26), 18, Ui.Gold);
            // За чертой место питомца
            Ui.Pic("panel", safe, new Vector2(0, 0), new Vector2(424, 66), new Vector2(4, 66), new Color(1, 1, 1, 0.55f), 20f);
            petSlot = Ui.Btn("pet", safe, new Vector2(0, 0), new Vector2(471, 66), new Vector2(81, 81), Color.white, OpenPets, "cell_off", 1.2f);
            petFace = Ui.Icn("paw", petSlot.targetGraphic.transform, C, Vector2.zero, 72);
            petLock = Ui.Icn("lock", petSlot.targetGraphic.transform, new Vector2(1, 0), new Vector2(-15, 16), 28);
            petLevel = Ui.Label("", petSlot.targetGraphic.transform, new Vector2(1, 0), new Vector2(-19, 14), new Vector2(70, 28), 20, Color.white);
            BuildGearButton();
            BuildTitan();
            BuildTreeButton();
            squadButton = Ui.Btn("squad", safe, new Vector2(1, 0), new Vector2(-57, 66), new Vector2(94, 94), Color.white, OpenSquad, "hud_sky", 1.6f);
            Ui.Icn("squad", squadButton.targetGraphic.transform, C, new Vector2(0, 5), 92);
            squadBetter = Dot(squadButton.targetGraphic.transform, new Vector2(1, 1), new Vector2(-6, -6), 30);
            squadBetter.SetActive(false);

            // Справа лавка, под ней ежедневный сундук для VIP
            shopButton = Ui.Btn("shop", safe, new Vector2(1, 0.5f), new Vector2(-64, ShopAt), new Vector2(104, 112), Color.white, OpenShop, "hud_hot", 1.45f);
            shopIcon = Ui.Icn("shop", shopButton.targetGraphic.transform, C, new Vector2(0, 17), 88);
            shopWord = Ui.Label(Lang.T("Лавка"), shopButton.targetGraphic.transform, C, new Vector2(0, -37), new Vector2(110, 28), 19, Color.white);
            shopGift = Dot(shopButton.targetGraphic.transform, new Vector2(1, 1), new Vector2(-10, -10), 30);
            dailyButton = Ui.Btn("daily", safe, new Vector2(1, 0.5f), new Vector2(-64, -70), new Vector2(104, 112), Color.white, TakeDaily, "hud_dusk", 1.45f);
            dailyIcon = Ui.Icn("daily", dailyButton.targetGraphic.transform, C, new Vector2(0, 16), 86);
            dailyText = Ui.Label("", dailyButton.targetGraphic.transform, C, new Vector2(0, -37), new Vector2(110, 28), 19, Ui.Cream);

            BuildToday();
            BuildOrders();

            BuildOffer();
            BuildArrivals(purse.gameObject, might.gameObject);

            // Баннер события
            toast = Ui.Pic("hud_plate", canvas.transform, new Vector2(0.5f, 1), new Vector2(0, -330), new Vector2(620, 128), Color.white, 1.5f).rectTransform;
            Transform inner = Ui.Node("inner", toast, C, Vector2.zero, new Vector2(610, 118));
            toastIcon = Ui.Icn("heart", inner, new Vector2(0, 0.5f), new Vector2(62, 0), 92);
            toastText = Ui.Label("", inner, C, new Vector2(52, 23), new Vector2(480, 44), 32, Ui.Gold);
            toastSub = Ui.Label("", inner, C, new Vector2(52, -23), new Vector2(480, 50), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            toast.gameObject.SetActive(false);

            BuildFloorBox();
            BuildBlessings();
            BuildPrep();
            BuildRaid();
            BuildDuel(questBox, purse.rectTransform, might.rectTransform, raidBox);

            // Экран поражения
            fade = Ui.Pic(Ui.Flat, canvas.transform, C, Vector2.zero, Vector2.zero, Color.clear, 1f);
            Stretch(fade.rectTransform);

            Refresh();
        }

        public Guide NewGuide() { return new Guide(world, this, canvas.transform, safe); }

        static void Stretch(RectTransform r) { r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = Vector2.zero; r.offsetMax = Vector2.zero; }

        public void FitSafeArea()
        {
            Rect s = Screen.safeArea;
            if (Screen.width <= 0 || Screen.height <= 0) return;
            safe.anchorMin = new Vector2(s.xMin / Screen.width, s.yMin / Screen.height);
            safe.anchorMax = new Vector2(s.xMax / Screen.width, s.yMax / Screen.height);
            safe.offsetMin = Vector2.zero;
            safe.offsetMax = Vector2.zero;
        }

        /// <summary>Записывает всё, что сейчас стоит на экране, чтобы полоски и таймеры над полем не прятались под кнопками наполовину.</summary>
        public void Cover(Taken taken)
        {
            float wide = Screen.width / canvas.scaleFactor, high = Screen.height / canvas.scaleFactor;
            Vector2 low = new Vector2(safe.anchorMin.x * wide, safe.anchorMin.y * high), size = new Vector2((safe.anchorMax.x - safe.anchorMin.x) * wide, (safe.anchorMax.y - safe.anchorMin.y) * high);
            for (int i = 0; i < safe.childCount; i++)
            {
                var r = (RectTransform)safe.GetChild(i);
                if (!r.gameObject.activeSelf || r.anchorMin.x != r.anchorMax.x) continue; // растянутые на весь экран места не занимают
                float w = r.sizeDelta.x * r.localScale.x, h = r.sizeDelta.y * r.localScale.y;
                if (w < 24 || h < 24) continue; // черта между местами и точки
                var look = r.GetComponent<CanvasGroup>();
                if (look != null && look.alpha < 0.3f && !(r == title && titleAge < 1)) continue; // название земли занимает место, ещё не проступив
                // У названия земли и у слов о приёме босса рамки нет, они уже своей строки
                taken.Add(low.x + r.anchorMin.x * size.x + r.anchoredPosition.x, low.y + r.anchorMin.y * size.y + r.anchoredPosition.y, Mathf.Min(w, 620), h);
            }
            if (toast.gameObject.activeSelf) taken.Add(wide * 0.5f, high + toast.anchoredPosition.y, toast.sizeDelta.x, toast.sizeDelta.y);
        }

        void Click() { if (OnSound != null) OnSound("click"); }

        /// <summary>Перерисовать всё, что меняется редко.</summary>
        public void Refresh()
        {
            var q = world.CurrentQuest;
            TalkDef talk = world.GemsReady ? null : world.Waiting; // задание ждёт разговора: вместо него в табличке житель
            questIcon.sprite = Ui.Icon(talk != null ? "folk_" + Story.Folk[talk.Folk].Id : "quest");
            questIcon.rectTransform.sizeDelta = Vector2.one * (talk != null ? 82 : 54);
            questTitle.text = world.GemsReady ? Lang.T("Мощь Титана") : talk != null ? Story.Folk[talk.Folk].Name + Lang.T(" ждёт") : q != null ? q.Title : Lang.T("Все земли свободны!");
            questText.text = world.GemsReady ? Lang.T("Отнеси самоцветы к алтарю в лесу") : talk != null ? Lang.T("Место: ") + world.Map.Hearths[Story.Folk[talk.Folk].Hearth].Name : q != null ? q.Text : Lang.T("Все задания выполнены");
            RefreshPrep(q);
            if (!prepOn && q != null && talk == null && !world.GemsReady && q.Count > 1) prepNote.text = world.QuestCount + "/" + q.Count;
            crystals.text = Ui.Num(world.Crystals);
            power.text = Ui.Num(world.TeamPower);
            for (int i = 0; i < slots.Length; i++)
            {
                // Последнее место открывает VIP: оно идёт сразу за местами, которые дают задания
                bool vipOnly = i == slots.Length - 1;
                int at = vipOnly ? world.Slots : i;
                bool open = vipOnly ? world.Perks.Slots > 0 : i < world.Slots, used = open && at < world.Team.Count;
                HeroDef h = used ? Content.Hero(world.Team[at]) : null;
                slotFace[i].gameObject.SetActive(!open || used);
                slotFace[i].sprite = Ui.Icon(used ? "hero_" + h.Id : "lock");
                slotFace[i].rectTransform.sizeDelta = Vector2.one * (used ? 82 : 38);
                slotFace[i].color = used ? Color.white : new Color(1, 1, 1, 0.6f);
                slotType[i].transform.parent.gameObject.SetActive(used);
                slotTag[i].SetActive(used);
                if (!used) continue;
                slotType[i].sprite = Ui.Icon(Ui.TypeIcon(h.Type));
                slotLevel[i].text = "×" + world.CopiesOf(h.Id);
                ((RectTransform)slotTag[i].transform).sizeDelta = new Vector2(Ui.Wide(slotLevel[i].text, 21) + 11, 25);
            }
            bool many = world.Team.Count > 1; // пока герой один, выбирать ведущего не из кого
            leadRim.gameObject.SetActive(many);
            leadMark.gameObject.SetActive(many);
            slotVip.text = world.Perks.Slots > 0 ? "" : "VIP " + SlotVip;
            Image last = slotFace[slots.Length - 1];
            last.rectTransform.anchoredPosition = new Vector2(0, world.Perks.Slots > 0 ? 0 : 11);
            if (world.Perks.Slots == 0) { last.sprite = Ui.Icon("vip"); last.color = Color.white; last.rectTransform.sizeDelta = Vector2.one * 44; }
            RefreshPet();
            RefreshGearButton();
            RefreshTreeButton();
            vipLevel.text = "VIP " + world.Vip;
            bool vip = world.Vip >= Content.DailyVip;
            dailyText.text = !vip ? "VIP " + Content.DailyVip : world.DailyReady ? Lang.T("Забери") : Lang.T("завтра");
            dailyText.color = !vip ? Ui.Gold : world.DailyReady ? Ui.Green : Ui.Cream;
            dailyIcon.color = world.DailyReady ? Color.white : new Color(0.62f, 0.66f, 0.74f, 1);
            if (refreshWindow != null) refreshWindow();
        }

        /// <summary>С какого уровня VIP даёт место в отряде.</summary>
        static int SlotVip { get { int n = 0; while (Content.Vips[n].Slots == 0) n++; return n; } }

        void RefreshPet()
        {
            PetDef p = world.Buddy == null ? null : world.Buddy.Def;
            petFace.sprite = Ui.Icon(p == null ? "paw" : "pet_" + p.Id);
            petFace.rectTransform.sizeDelta = Vector2.one * (p == null ? 50 : 73);
            petFace.color = p != null || world.Pets.Count > 0 ? Color.white : new Color(1, 1, 1, 0.45f);
            petLock.gameObject.SetActive(world.Pets.Count == 0);
            petLevel.text = p == null ? "" : world.PetLevel(p.Id).ToString();
            Ui.SetCell(petSlot, p != null ? PetRank(p) : -1);
        }

        void OpenVipSlot() { if (world.Perks.Slots > 0) OpenSquad(); else OpenVip(SlotVip); }

        void TakeDaily()
        {
            if (world.DailyReady) { Unpack(new Parcel { Title = Lang.T("Ежедневный сундук"), Rich = true, Take = world.TakeDaily }); return; }
            if (world.Vip < Content.DailyVip) OpenVip(Content.DailyVip);
            else { if (OnSound != null) OnSound("no"); Toast("daily", Lang.T("Сундук уже открыт"), Lang.T("Следующий будет завтра")); }
        }

        /// <summary>Края экрана краснеют от удара: чем большую долю здоровья он снял, тем сильнее.</summary>
        public void Hurt(float share) { hurt = Mathf.Min(1, hurt + Mathf.Clamp(share * 3.5f, 0.06f, 0.5f)); }
        /// <summary>Победа: края экрана на миг вспыхивают зелёным, как в роликах. Частые победы сливаются в одну вспышку, экран не мигает.</summary>
        public void Win() { if (wonAgo > 0.6f) { won = 1; wonAgo = 0; } }
        float won, wonAgo = 9;
        /// <summary>Нижний край таблички с новостью. Ноль, если её нет или она внизу.</summary>
        public float NewsLow { get { return toast.gameObject.activeSelf && window == null ? Screen.height / canvas.scaleFactor + toast.anchoredPosition.y - toast.sizeDelta.y * 0.5f : 0; } }
        public void QuestPulse() { questPulse = 1; }
        public void Toast(string icon, string title, string text, Urge when = Urge.Soon)
        {
            if (collecting) { spoils.Add(new[] { icon, title, text }); return; }
            foreach (var t in toasts) if (t.Icon == icon && t.Title == title && t.Text == text) return; // такой уже ждёт очереди
            toasts.Add(new News { Icon = icon, Title = title, Text = text, When = when });
        }

        /// <summary>На какой высоте сейчас полоска здоровья отряда.</summary>
        public float OwnBar;
        /// <summary>Верх таблички «Бой: огонь не лечит», 0 — её сейчас нет.</summary>
        public float OwnLid;
        /// <summary>Слова вокруг отряда, которые стрелка к цели обходит.</summary>
        public Taken Written;
        /// <summary>Дальше этого стрелка от отряда не отходит: лучше погаснет.</summary>
        const float ArrowMost = 210;
        float arrowFar, arrowLook;
        bool arrowShut;
        readonly Image arrowFace;

        public void Tick(float dt, float time, Camera cam)
        {
            flow.Tick(dt);
            Squash.Step(dt);
            Glint.Step(dt);
            V2 goal;
            bool has = world.QuestPoint(out goal);
            if (!world.InTower) Map.Tick(dt, time, has, goal, Flag);
            TickMap(dt, time);
            TickBlessings(dt);
            TickCharge(dt, time);
            has &= !world.InTower;
            if (Detour.HasValue) { goal = Detour.Value; has = true; }

            // Стрелка видна, только когда цель за экраном
            Vector3 view = cam.WorldToViewportPoint(Gfx.W(goal, 0.5f));
            bool off = has && !Podium.Shown && !Scene && !world.Dead && !world.IsTitan && (view.x < 0.04f || view.x > 0.96f || view.y < 0.1f || view.y > 0.86f);
            arrowLook = Mathf.MoveTowards(arrowLook, off && !arrowShut ? 1 : 0, dt * 6);
            if (!off) { arrowLook = 0; arrowShut = false; }
            arrow.gameObject.SetActive(off && arrowLook > 0);
            if (off)
            {
                V2 d = (goal - world.Pos).Norm;
                Vector3 me = cam.WorldToScreenPoint(Gfx.W(world.Pos, 0.5f));
                float r = 150 + Mathf.Sin(time * 6) * 8;
                Vector2 feet = new Vector2(me.x, me.y) / canvas.scaleFactor;
                // Кверху стрелка отходит дальше: там полоска здоровья отряда, число на ней должно читаться
                float up = d.y > 0 ? Mathf.Max(r * 0.85f, OwnBar - feet.y + r - 102) : r * 0.85f;
                Vector2 tip = feet + new Vector2(d.x * r, d.y * up);
                float lid = OwnLid > 0 ? OwnLid : OwnBar + 14; // ни полоску, ни слова у костра она не закрывает
                if (Mathf.Abs(d.x * r) < (OwnLid > 0 ? 150 : 88) && tip.y > OwnBar - 20) tip.y = Mathf.Max(tip.y, lid + 24);
                // Стоит на словах: отходит дальше в ту же сторону. В драке цель подождёт, а бойцов должно быть видно
                Vector2 way = (tip - feet).normalized;
                float far = 0;
                while (far < ArrowMost && Worded(tip + way * far)) far += 14;
                arrowFar = arrowLook > 0 ? Mathf.MoveTowards(arrowFar, far, dt * 520) : far;
                tip += way * arrowFar;
                arrowShut = Brawl || far >= ArrowMost || Worded(tip);
                arrowFace.color = new Color(1, 1, 1, arrowLook);
                arrow.anchoredPosition = tip;
                arrow.localRotation = Quaternion.Euler(0, 0, -Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg);
            }

            TickBrawl(dt);
            TickPrep(dt);
            questPulse = Mathf.MoveTowards(questPulse, 0, dt * 1.5f);
            questBox.localScale = Vector3.one * (1 + Mathf.Sin(questPulse * Mathf.PI) * 0.1f);

            hurt = Mathf.MoveTowards(hurt, 0, dt * 1.8f);
            won = Mathf.MoveTowards(won, 0, dt * 2.6f);
            wonAgo += dt;
            bool glad = won > 0.02f && vignette.gameObject.activeSelf;
            if (brim.gameObject.activeSelf != glad) brim.gameObject.SetActive(glad);
            if (glad) brim.color = new Color(0.35f, 0.95f, 0.15f, won * 0.6f);
            float low = world.Dead ? 0 : Mathf.Clamp01(0.32f - world.Hp / world.MaxHp) * (1.6f + Mathf.Sin(time * 7) * 0.5f);
            bool heal = world.Recovering && !world.InCombat;
            float a = Mathf.Max(hurt * 0.6f, low);
            vignette.color = a > 0.02f ? new Color(0.9f, 0.1f, 0.1f, a) : heal ? new Color(0.6f, 0.95f, 0.3f, 0.3f) : world.IsTitan ? new Color(1f, 0.45f, 0.12f, 0.24f + Mathf.Sin(time * 5) * 0.05f) : world.Wrath > 0 ? new Color(1f, 0.25f, 0.08f, 0.2f + Mathf.Sin(time * 6) * 0.05f) : Color.clear;

            TickOffer(time);
            TickLead(dt);
            shopGift.SetActive(world.AnyKitFree || world.SoulFree);
            shopButton.transform.localScale = Vector3.one * (world.Crystals >= Content.ChestPrice ? 1 + Mathf.Max(0, Mathf.Sin(time * 5)) * 0.06f : 1);

            dailyButton.transform.localScale = Vector3.one * (world.DailyReady ? 1 + Mathf.Sin(time * 4) * 0.035f : 1);

            TickToday(dt, time);
            treeButton.transform.localScale = Vector3.one;
            TickSides(dt);
            TickOrders(dt);
            TickUnbox(dt);
            TickFeast(dt, time);
            TickTalk(dt, time, cam);
            TickMeet(dt);
            TickRise(dt);
            TickTriumph(dt);
            TickPassage(dt);
            TickCrossing(dt);
            TickDuel(dt, time);
            TickRaid(dt, time); // после полосы босса: она каждый кадр ставит таблички на место
            TickSpoils(dt);
            TickTitle(dt);
            TickFront(dt);
            TickToast(dt);
            TickArrivals(dt);
            TickSettings(dt);
            TickGear(dt);
            TickShop(dt, time);
            TickVip(dt, time);
            TickTree(dt, time, cam);
            TickPets(dt);
            TickSquad(dt, time, cam);
            TickFloorBox(dt);
            TickTitan(dt, time, cam);

            TickFall(dt, time);
        }

        bool Worded(Vector2 at) { return Written != null && Written.Covers(at.x - 24, at.y - 24, at.x + 24, at.y + 24); }

        void TickToast(float dt)
        {
            if (cue.gameObject.activeSelf && !WindowOpen)
            {
                // Крупные слова и табличка стоят на одном месте, поэтому идут по очереди. Предупреждение ждёт, только пока слова прочтут
                if (cueAge > CueRead && cueAge < CueLasts - 0.2f && toasts.Exists(x => x.When == Urge.Now)) cueAge = CueLasts - 0.2f;
                return;
            }
            if (toasts.Exists(x => x.When == Urge.Now)) // опасность не ждёт: и прежняя табличка, и название места уступают
            {
                if (toastLeft > 0 && told != null && told.When != Urge.Now) toastLeft = 0;
                if (!WindowOpen) HideTitle();
            }
            if (toastLeft <= 0)
            {
                if (toasts.Count == 0 || world.Dead || Podium.Shown || Scene || Passing || Crossing || Opened == "map") return; // пока герой на помосте, идёт разговор или открыта карта, баннеры ждут
                int next = NextToast(dt);
                if (next < 0) return;
                told = toasts[next];
                if (told.When != Urge.Now && (TitleShown || Introducing && !WindowOpen || titles.Count > 0 && !WindowOpen && !Brawl)) return; // и заставке места тоже нужно место
                toasts.RemoveAt(next);
                Shape(told, Brawl && !WindowOpen && told.When != Urge.Now);
                toast.gameObject.SetActive(true);
                toast.SetAsLastSibling(); // поверх открытого окна, чтобы было видно, что выпало из сундука
            }
            // Началась драка, а табличка ещё висит: дочитать можно и в строке
            else if (Brawl && !strip && told != null && told.When != Urge.Now && !WindowOpen) Shape(told, true);
            toastLeft -= dt * (toasts.Count > 1 ? 1.6f : 1f);
            float k = (strip ? StripLife : ToastLife) - toastLeft;
            float s = k < 0.18f ? Mathf.Lerp(0.4f, 1.08f, k / 0.18f) : k < 0.28f ? Mathf.Lerp(1.08f, 1f, (k - 0.18f) * 10) : toastLeft < 0.18f ? Mathf.Clamp01(toastLeft / 0.18f) : 1f;
            toast.localScale = Vector3.one * Mathf.Max(0.01f, s);
            if (toastLeft <= 0) toast.gameObject.SetActive(false);
        }

        /// <summary>Заливает экран светом портала. Дальше свет гаснет сам.</summary>
        public void Flood(float k, Color c) { fade.color = new Color(Mathf.Lerp(c.r, 1, 0.55f), Mathf.Lerp(c.g, 1, 0.55f), Mathf.Lerp(c.b, 1, 0.55f), k); fade.transform.SetAsLastSibling(); }

        // ---------- Окна ----------
        /// <summary>Портал в следующий круг: что изменится и что останется.</summary>
        public void OpenPortal()
        {
            int next = world.Circle + 1;
            Mood mood = Mood.Of(next);
            string times = Ui.Num(Content.CircleReward(next) / Content.CircleReward(next - 1));
            Transform box = Open(Lang.T("Круг ") + (next + 1), 800);
            Vector2 top = new Vector2(0.5f, 1);
            Ui.Label(mood.Name, box, top, new Vector2(0, -88), new Vector2(600, 40), 25, new Color(Mathf.Lerp(mood.Gate.r, 1, 0.3f), Mathf.Lerp(mood.Gate.g, 1, 0.3f), Mathf.Lerp(mood.Gate.b, 1, 0.3f), 1));
            FormDef form = Content.Form(next);
            string habit, beasts = HabitNews(next, out habit);
            string[] icons = { "star", habit, "skull", "crit", "heart", "lock" };
            string[] lines = { form.Name + Lang.T(" облик боссов. ") + form.News, beasts, Lang.T("Враги и боссы вернулись и стали сильнее"), Lang.T("Награды и урон героев больше в ") + times + Lang.T(" раз"), Lang.T("Герои, питомцы, сила и кристаллы остаются"), Lang.T("Ворота и очаги надо открыть заново") };
            for (int i = 0; i < icons.Length; i++)
            {
                var row = Ui.Pic("panel", box, top, new Vector2(0, -160 - i * 86), new Vector2(620, 78), i < 2 ? Aspect.Of(form).Deep : Ui.Card, 2f).transform;
                Ui.Icn(icons[i], row, new Vector2(0, 0.5f), new Vector2(52, 0), 54);
                Ui.Label(lines[i], row, new Vector2(0, 0.5f), new Vector2(350, 0), new Vector2(500, 70), 22, Color.white, TextAnchor.MiddleLeft, false);
            }
            var go = Ui.Btn("enter", box, new Vector2(0.5f, 0), new Vector2(0, 66), new Vector2(460, 88), Ui.Ember, () => { BeginCrossing(); if (OnPortal != null) OnPortal(); });
            Ui.Icn("portal", go.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(56, 0), 60);
            Ui.Label(Lang.T("Войти в портал"), go.targetGraphic.transform, C, new Vector2(28, 0), new Vector2(360, 60), 32, Color.white);
        }

        Transform Open(string title, float height, string sound = "open")
        {
            Close();
            if (OnSound != null) OnSound(sound);
            Stick.Release();
            Image shade = Ui.Pic(Ui.Flat, canvas.transform, C, Vector2.zero, Vector2.zero, new Color(0.05f, 0.07f, 0.11f, 0.72f));
            shade.raycastTarget = true;
            Stretch(shade.rectTransform);
            window = shade.gameObject;
            Image rim;
            Transform box = Ui.Window(shade.transform, C, Vector2.zero, new Vector2(660, height), out rim);
            Ui.Label(title, box, new Vector2(0.5f, 1), new Vector2(0, -44), new Vector2(480, 56), 40, Ui.Gold);
            var x = Ui.Btn("close", box, new Vector2(1, 1), new Vector2(-46, -44), new Vector2(64, 64), Ui.Red, () => { Click(); Close(); });
            Ui.Icn("close", x.targetGraphic.transform, C, Vector2.zero, 42);
            flow.Rise(title, window, shade, rim.rectTransform, box);
            return box;
        }

        public void Close()
        {
            if (window != null) flow.Leave(window);
            window = null;
            refreshWindow = null;
            confirmReset = false;
            Opened = null;
            if (heroShown != null) CloseHero();
            if (titanOpen) CloseTitan();
            if (treeOpen) CloseTree();
            if (petsOpen) ClosePets();
            if (squadOpen) CloseSquad();
            if (Trying) CloseGear();
        }

        /// <summary>
        /// Кнопка «Назад» на Android и Escape на клавиатуре: закрывает то, что лежит сверху, а на пустом поле
        /// спрашивает, выйти ли из игры. Сцены, которые идут сами, досматриваются до конца.
        /// </summary>
        public void Back()
        {
            if (unbox != null) { if (unboxDone) CloseUnbox(); }
            else if (vipSheet != null) EndVipRise();
            else if (wakeSheet != null) EndWake();
            else if (feast != null) EndFeast();
            else if (talk != null) { Click(); EndTalk(); }
            else if (front != null) { if (home != null) { Click(); Depart(null); } else if (rise <= 0 && OnQuit != null) OnQuit(); }
            else if (world.Dead) { if (fallSheet != null) { Click(); StandUp(null); } }
            else if (winPress != null && win != null) winPress();
            else if (passSheet != null) LeavePassage();
            else if (Scene || Unpacking) { }
            else if (window != null) { Click(); Close(); }
            else OpenQuit();
        }

        void OpenQuit()
        {
            Transform box = Open(Lang.T("Выйти из игры?"), 330);
            Ui.Label(world.InTower ? Lang.T("Подъём прервётся, но награды\nза пройденные этажи останутся") : Lang.T("Всё записано, отряд подождёт\nна этом же месте"), box, C, new Vector2(0, 22), new Vector2(600, 90), 25, Ui.Cream, TextAnchor.MiddleCenter, false);
            var go = Ui.Btn("quit", box, new Vector2(0.5f, 0), new Vector2(-150, 74), new Vector2(276, 88), Ui.Red, () => { Click(); if (OnQuit != null) OnQuit(); });
            Ui.Label(Lang.T("Выйти"), go.targetGraphic.transform, C, Vector2.zero, new Vector2(260, 60), 30, Color.white);
            var stay = Ui.Btn("stay", box, new Vector2(0.5f, 0), new Vector2(150, 74), new Vector2(276, 88), Ui.Green, () => { Click(); Close(); });
            Ui.Label(Lang.T("Играть дальше"), stay.targetGraphic.transform, C, Vector2.zero, new Vector2(260, 60), 28, Color.white);
        }
    }
}
