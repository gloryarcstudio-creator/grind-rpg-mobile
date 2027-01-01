using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Верхняя часть окна героя: палец поворачивает фигуру, короткое нажатие просит показать удар.</summary>
    public class Turntable : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        public Podium Podium;
        public Canvas Canvas;
        Vector2 last;
        float path;

        public void OnPointerDown(PointerEventData e) { last = e.position; path = 0; }

        public void OnDrag(PointerEventData e)
        {
            float x = (e.position.x - last.x) / Canvas.scaleFactor;
            last = e.position;
            path += Mathf.Abs(x);
            Podium.Turn(-x * 0.75f);
        }

        public void OnPointerUp(PointerEventData e) { if (path < 12) Podium.Strike(Random.value < 0.4f); }
    }

    /// <summary>Окно героя с живой фигурой и праздник, когда герой пришёл впервые или зажёг новую звезду.</summary>
    public partial class Hud
    {
        /// <summary>Сцена с помостом. Её создаёт GameRoot.</summary>
        public Podium Podium;
        /// <summary>Помост показан или убран: игра меняет свет и прячет полоски здоровья.</summary>
        public UnityEngine.Events.UnityAction<bool> OnStage;

        const float CardHeight = 540, FeastHeight = 500;
        static readonly string[] StarNames = { "Первая звезда", "Вторая звезда", "Третья звезда", "Четвёртая звезда", "Пятая звезда" };

        /// <summary>Кого чествовать: герой и его новая звезда, 0 — герой пришёл впервые.</summary>
        readonly List<KeyValuePair<string, int>> feasts = new List<KeyValuePair<string, int>>();
        GameObject feast, waiting;
        RectTransform feastTitle, feastStar, feastTap;
        float feastAge, feastIn;
        bool feastWorn; // новая звезда упала, герой уже преобразился
        /// <summary>Праздник эволюции: герой ещё покажет свой приём.</summary>
        HeroDef feastCrown;
        bool feastRises;
        string heroShown;
        /// <summary>Облик с каким числом звёзд сейчас примеряет герой в своём окне, 0 — свой.</summary>
        int heroLook;
        /// <summary>Какая медаль объясняется под дорожкой: звезда от 1 до 5 или эволюция.</summary>
        int heroPick;
        /// <summary>Игрок уже примерял облик, подсказка об этом больше не нужна.</summary>
        static bool triedLook;
        const int CrownPick = 6;
        UnityEngine.Events.UnityAction heroBack;

        /// <summary>Идёт праздник: бой стоит на паузе, экран ждёт нажатия.</summary>
        public bool Feasting { get { return feast != null; } }

        // ---------- Слова ----------
        /// <summary>Какую долю к своему урону герой получит с новой копией, до десятой процента.</summary>
        float CopyShare(HeroDef h) { return Mathf.Round(world.CopyGain(h) / world.HeroDamage(h, Mathf.Max(1, world.CopiesOf(h.Id))) * 1000) / 1000; }

        public static string RarityName(Rarity r) { return r == Rarity.Common ? Lang.T("Обычный") : r == Rarity.Uncommon ? Lang.T("Необычный") : r == Rarity.Rare ? Lang.T("Редкий") : Lang.T("Эпический"); }

        static string KindName(DamageType t) { return t == DamageType.Melee ? Lang.T("ближний бой") : t == DamageType.Ranged ? Lang.T("дальний бой") : Lang.T("магия"); }

        /// <summary>Приём героя словами. С четвёртой звездой он случается чаще.</summary>
        string SpecialText(HeroDef h) { return h.Special.Replace(Content.SpecialEvery + "-", world.SpecialEvery(h) + "-"); }

        static string TalentText(HeroDef h)
        {
            string v = Percent(h.TalentValue);
            switch (h.Talent)
            {
                case Talent.Heart: return Lang.T("Здоровье отряда больше на ") + v;
                case Talent.Eye: return Lang.T("Сильный удар у всех чаще на ") + v;
                case Talent.Grove: return Lang.T("Раны отряда заживают быстрее на ") + v;
                case Talent.Rock: return Lang.T("Отряд получает на ") + v + Lang.T(" меньше урона");
                case Talent.Hunter: return Lang.T("Урон отряда по боссам больше на ") + v;
                case Talent.Cold: return Lang.T("Удары отряда замедляют врагов на ") + v;
                case Talent.Wind: return Lang.T("Отряд ходит быстрее на ") + v;
                case Talent.Burn: return Lang.T("Удары отряда поджигают: ещё ") + v + Lang.T(" урона за ") + Content.BurnTime + Lang.T(" секунды");
                case Talent.Breaker: return Lang.T("Урон по слабому месту больше на ") + v;
                case Talent.Ambush: return Lang.T("Урон по врагам, у которых больше ") + Percent(Content.AmbushAbove) + Lang.T(" здоровья, выше на ") + v;
                case Talent.Reaper: return Lang.T("Враг слабее ") + v + Lang.T(" здоровья гибнет сразу, кроме боссов");
                default: return Lang.T("Шанс ") + v + Lang.T(" на двойную награду за победу");
            }
        }

        /// <summary>Что открывает звезда: заголовок и пояснение.</summary>
        string StarTitle(HeroDef h, int star) { return star == Content.StarSwift ? Lang.T("Сноровка") : star == Content.StarSpecial ? Lang.T("Приём") : star == Content.StarTalent ? h.TalentName : star == Content.StarMastery ? Lang.T("Мастерство") : Lang.T("Легенда"); }

        string StarText(HeroDef h, int star)
        {
            return star == Content.StarSwift ? Lang.T("Бьёт на ") + Percent(Content.SwiftBoost) + Lang.T(" чаще")
                : star == Content.StarSpecial ? SpecialText(h)
                : star == Content.StarTalent ? TalentText(h)
                : star == Content.StarMastery ? Lang.T("Приём случается каждый ") + Lang.Nth(Content.SpecialEvery - 1) + Lang.T(" удар")
                : Lang.T("Урон героя больше на ") + Percent(Content.LegendBoost);
        }

        /// <summary>Картинка звезды: что она даёт этому герою.</summary>
        static string StarIcon(HeroDef h, int star)
        {
            if (star == Content.StarSwift) return "star_swift";
            if (star == Content.StarMastery) return "star_mastery";
            if (star == Content.StarLegend) return "star_legend";
            if (star == Content.StarSpecial)
                return h.Leaps > 0 ? "star_chain" : h.Scatter > 0 ? "star_scatter" : h.Blast > 0 ? "habit_burst" : h.Pierce > 0 ? "star_pierce" : h.Crown == Crown.Orbit ? "star_discs"
                    : h.Type == DamageType.Melee ? "star_around" : h.Type == DamageType.Ranged ? "star_fan" : "regen";
            switch (h.Talent)
            {
                case Talent.Heart: return "heart";
                case Talent.Eye: return "star_eye";
                case Talent.Grove: return "star_grove";
                case Talent.Rock: return "star_rock";
                case Talent.Hunter: return "star_hunter";
                case Talent.Cold: return "star_cold";
                case Talent.Wind: return "star_wind";
                case Talent.Burn: return "fire";
                case Talent.Breaker: return "star_breaker";
                case Talent.Reaper: return "star_reaper";
                case Talent.Ambush: return "star_ambush";
                default: return "star_fortune";
            }
        }

        // ---------- Общее для окна и праздника ----------
        Color GlowOf(HeroDef h) { return h.Rarity == Rarity.Common ? MeshKit.Hex(0x86B8E8) : h.Rarity == Rarity.Uncommon ? MeshKit.Hex(0x7BE08A) : h.Rarity == Rarity.Rare ? MeshKit.Hex(0xFFA84A) : MeshKit.Hex(0xC08AFF); }

        /// <summary>Пока герой на помосте, всё остальное на экране спрятано.</summary>
        void Stage(bool on, float bottom, float top)
        {
            if (on)
            {
                float tall = Screen.height / canvas.scaleFactor;
                Podium.Bottom = bottom / tall;
                Podium.Top = top / tall;
            }
            else Podium.Hide();
            safe.gameObject.SetActive(!on);
            vignette.gameObject.SetActive(!on);
            arrow.gameObject.SetActive(false);
            if (OnStage != null) OnStage(on);
        }

        /// <summary>Прозрачный лист на весь экран и на нём область без вырезов телефона.</summary>
        RectTransform Sheet(string name, out GameObject sheet)
        {
            var back = Ui.Fill(name, canvas.transform);
            sheet = back.gameObject;
            var hit = sheet.AddComponent<Image>();
            hit.color = Color.clear;
            var area = Ui.Fill("area", back);
            area.anchorMin = safe.anchorMin;
            area.anchorMax = safe.anchorMax;
            if (name.EndsWith(" window"))
            {
                // Тень под заголовком: на светлом небе строка под ним терялась
                var shade = Ui.Pic("fade", back, new Vector2(0.5f, 1), new Vector2(0, -112), new Vector2(1600, 224), new Color(0.05f, 0.05f, 0.12f, 0.62f));
                shade.rectTransform.localRotation = Quaternion.Euler(0, 0, 180);
                shade.transform.SetAsFirstSibling();
                flow.Rise(name, sheet, area); // сцены движутся сами, окна двигает Flow
            }
            return area;
        }

        /// <summary>Ряд из пяти звёзд, горят первые stars.</summary>
        static Image[] StarRow(Transform parent, Vector2 anchor, Vector2 pos, float size, int stars)
        {
            var row = new Image[Content.StarCopies.Length];
            for (int i = 0; i < row.Length; i++)
            {
                row[i] = Ui.Icn("star", parent, anchor, pos + new Vector2((i - (row.Length - 1) * 0.5f) * size * 1.08f, 0), size);
                Light(row[i], i < stars);
            }
            return row;
        }

        static void Light(Image star, bool on) { star.color = on ? Color.white : new Color(0.16f, 0.2f, 0.3f, 0.85f); }

        void HeroHead(RectTransform area, HeroDef h, float y)
        {
            var top = new Vector2(0.5f, 1);
            Ui.Label(h.Name, area, top, new Vector2(0, y), new Vector2(520, 70), 56, Color.white);
            Color c = GlowOf(h);
            Ui.Label(RarityName(h.Rarity) + ", " + KindName(h.Type), area, top, new Vector2(0, y - 46), new Vector2(560, 36), 25, c);
        }

        // ---------- Окно героя ----------
        /// <summary>back — какое окно вернуть, когда это закроют.</summary>
        public void OpenHero(string id, UnityEngine.Events.UnityAction back)
        {
            Close();
            if (OnSound != null) OnSound("open");
            Stick.Release();
            HideToast();
            heroShown = id;
            heroBack = back;
            heroLook = 0;
            HeroDef h = Content.Hero(id);
            heroPick = Nearest(h);
            bool mine = world.CopiesOf(id) > 0;

            RectTransform area = Sheet("hero window", out window);
            Opened = "hero";
            Stage(true, CardHeight + 24, 150);
            Podium.Show(id, !mine, mine ? GlowOf(h) : MeshKit.Hex(0x5A6A90), false);

            var turn = Ui.Fill("turntable", area);
            turn.offsetMin = new Vector2(0, CardHeight);
            turn.gameObject.AddComponent<Image>().color = Color.clear;
            var table = turn.gameObject.AddComponent<Turntable>();
            table.Podium = Podium;
            table.Canvas = canvas;

            HeroHead(area, h, -58);
            // Портрет в углу: окно открывается на лице героя, а нажатие снова подводит камеру к нему
            var face = Ui.Btn("face", area, new Vector2(0, 1), new Vector2(66, -70), new Vector2(100, 100), Color.white, () => { Click(); Podium.Gaze(!Podium.Gazing); }, Ui.Cell((int)h.Rarity), 1.35f);
            Ui.Icn("hero_" + id, face.targetGraphic.transform, C, Vector2.zero, 86);
            Ui.Icn("lens", face.targetGraphic.transform, new Vector2(1, 0), new Vector2(-14, 14), 40);
            Podium.Gaze(true, 1.6f);
            var x = Ui.Btn("close", area, new Vector2(1, 1), new Vector2(-54, -56), new Vector2(68, 68), Ui.Red, () => { Click(); Close(); if (back != null) back(); });
            Ui.Icn("close", x.targetGraphic.transform, C, Vector2.zero, 44);
            int at = System.Array.IndexOf(Content.Heroes, h), n = Content.Heroes.Length;
            for (int side = -1; side <= 1; side += 2)
            {
                string other = Content.Heroes[(at + side + n) % n].Id;
                int way = side;
                var go = Ui.Btn(side < 0 ? "prev" : "next", area, new Vector2(side < 0 ? 0 : 1, 0), new Vector2(-side * 52, CardHeight + 150), new Vector2(68, 84), Ui.Panel, () => { flow.Way = way; OpenHero(other, back); });
                Ui.Icn("arrow", go.targetGraphic.transform, C, Vector2.zero, 44).transform.localRotation = Quaternion.Euler(0, 0, side < 0 ? 90 : -90);
            }

            Image rim;
            Transform box = Ui.Window(area, new Vector2(0.5f, 0), new Vector2(0, CardHeight * 0.5f - 4), new Vector2(700, CardHeight), out rim, false);
            rim.raycastTarget = true;
            Vector2 mid = new Vector2(0.5f, 1);
            // Пока облик не примеряли, над карточкой стоит подсказка, дальше только имя облика
            Text look = Ui.Label("", area, new Vector2(0.5f, 0), new Vector2(0, CardHeight + 30), new Vector2(600, 34), 21, Color.white);

            // Дорожка медалей: пять звёзд и эволюция. Нажатие объясняет медаль и показывает её на герое
            int count = Content.StarCopies.Length;
            var medals = new Medal[count + 1];
            for (int i = 0; i <= count; i++)
            {
                int pick = i + 1;
                medals[i] = Disc(box, pick == CrownPick ? "evolution" : "look " + pick, new Vector2(i * 111 - 281, -76), pick == CrownPick ? 112 : 98, pick == CrownPick ? "evolve" : StarIcon(h, pick), () =>
                {
                    Click();
                    heroLook = pick == CrownPick || heroLook == pick ? 0 : pick;
                    heroPick = pick;
                    if (heroLook > 0) triedLook = true;
                    Podium.Wear(heroLook == 0 ? -1 : heroLook);
                    if (pick == CrownPick) Podium.Perform(h);
                    refreshWindow();
                });
            }

            // Копии до следующей звезды
            Ui.Pic("kit_well", box, mid, new Vector2(0, -186), new Vector2(664, 34), Color.white, 3.1f);
            RectTransform fill = Ui.Pic("panel", box, mid, new Vector2(-329, -186), new Vector2(0, 28), Ui.Ember, 3.8f).rectTransform;
            fill.pivot = new Vector2(0, 0.5f);
            Text copies = Ui.Label("", box, mid, new Vector2(0, -186), new Vector2(640, 34), 21, Color.white);

            // Что даёт выбранная медаль
            Image noteTone = Ui.Lux(box, mid, new Vector2(0, -267), new Vector2(664, 116), 1.7f);
            Ui.Tone(noteTone, Ui.RarityColor(h.Rarity), mine);
            Transform note = noteTone.transform;
            Image noteIcon = Ui.Icn("star", note, new Vector2(0, 0.5f), new Vector2(55, 0), 84);
            Text noteHead = Ui.Label("", note, new Vector2(0, 0.5f), new Vector2(326, 32), new Vector2(440, 40), 27, Ui.Gold, TextAnchor.MiddleLeft);
            Text noteText = Ui.Label("", note, new Vector2(0, 0.5f), new Vector2(343, -16), new Vector2(474, 56), 20, Ui.Cream, TextAnchor.MiddleLeft, false);
            Image noteMark = Ui.Icn("lock", note, new Vector2(1, 0.5f), new Vector2(-46, 14), 40);
            Text noteNeed = Ui.Label("", note, new Vector2(1, 0.5f), new Vector2(-46, -26), new Vector2(92, 30), 21, Color.white);
            Button show = Ui.Btn("show", note, new Vector2(1, 0.5f), new Vector2(-48, 3), new Vector2(76, 76), Ui.Blue, () => { Click(); Podium.Perform(h); });
            Ui.Icn("play", show.targetGraphic.transform, C, Vector2.zero, 54);

            // Числа героя
            string[] icons = { Ui.TypeIcon(h.Type), "clock", "up", "eye" }, names = { Lang.T("Урон"), Lang.T("Перезарядка"), Lang.T("Копия"), Lang.T("Дальность") };
            var values = new Text[4];
            var captions = new Text[4];
            for (int i = 0; i < 4; i++)
            {
                Transform chip = Ui.Pic("kit_well", box, mid, new Vector2(i * 168 - 252, -373), new Vector2(160, 80), Color.white, 2.1f).transform;
                Ui.Icn(icons[i], chip, new Vector2(0, 0.5f), new Vector2(28, 13), 40);
                values[i] = Ui.Label("", chip, new Vector2(0, 0.5f), new Vector2(101, 14), new Vector2(110, 40), 27, i == 0 ? Ui.Gold : i == 2 ? Ui.Green : Color.white);
                captions[i] = Ui.Label(names[i], chip, C, new Vector2(0, -24), new Vector2(156, 26), 17, Ui.Cream, TextAnchor.MiddleCenter, false);
            }

            Button seek = Ui.Btn("sources", box, new Vector2(0.5f, 0), new Vector2(-170, 66), new Vector2(324, 84), Ui.Blue, () => { Click(); OpenSources(id, () => OpenHero(id, back)); });
            RectTransform glass = Ui.Icn("lens", seek.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(48, 0), 52).rectTransform;
            Text seekWord = Ui.Label(Lang.T("Где искать"), seek.targetGraphic.transform, C, new Vector2(28, 0), new Vector2(230, 60), 28, Color.white);
            Button lead = Ui.Btn("lead", box, new Vector2(0.5f, 0), new Vector2(-101, 66), new Vector2(270, 84), Ui.Ember, () => { if (world.Lead(id)) { Click(); Podium.Wear(-1); Podium.Cheer(); } else if (OnSound != null) OnSound("no"); Refresh(); });
            Ui.Icn("lead", lead.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(40, 1), 56);
            Ui.Label(Lang.T("Вести отряд"), lead.targetGraphic.transform, C, new Vector2(26, 0), new Vector2(200, 60), 25, Color.white);
            Button use = Ui.Btn("use", box, new Vector2(0.5f, 0), new Vector2(170, 66), new Vector2(324, 84), Ui.Green, () => { if (world.ToggleHero(id)) { Click(); if (world.Team.Contains(id)) Podium.Cheer(); } else if (OnSound != null) OnSound("no"); Refresh(); });
            Text label = Ui.Label("", use.targetGraphic.transform, C, Vector2.zero, new Vector2(310, 60), 26, Color.white);

            refreshWindow = () =>
            {
                int have = world.CopiesOf(id), lit = world.StarsOf(h);
                bool used = world.Team.Contains(id), full = world.Team.Count >= world.TeamSize;
                values[0].text = Ui.Num(world.HeroDamage(h, Mathf.Max(1, have)));
                values[1].text = Ui.Num(Mathf.Round(world.Reload(h) * 100) / 100) + Lang.T(" с");
                values[2].text = "+" + Ui.Num(world.CopyGain(h));
                float share = CopyShare(h);
                captions[2].text = names[2] + " +" + Percent(share < 1 ? share : Mathf.Round(share * 100) / 100);
                values[3].text = Ui.Num(h.Range) + Lang.T(" м");
                look.text = heroLook > 0 ? (heroLook == lit ? Lang.T("Так герой выглядит сейчас") : Lang.T("Облик: ") + Lang.T(StarNames)[heroLook - 1].ToLowerInvariant()) : triedLook ? "" : Lang.T("Нажми на звезду внизу и увидишь облик");
                look.color = heroLook == 0 ? Ui.Cream : Ui.Gold;
                int next = Content.NextStar(have), from = lit > 0 ? Content.StarCopies[lit - 1] : 0, rise = Content.EvolveAt(h);
                copies.text = have == 0 ? Lang.T("Героя пока нет") : next == 0 ? Lang.T("Копий: ") + have + Lang.T(", все звёзды горят") : Lang.T("Копий: ") + have + Lang.T(", до звезды ещё ") + (next - have);
                float part = next == 0 ? 1 : Mathf.Clamp01((have - from) / (float)(next - from));
                fill.gameObject.SetActive(part > 0.04f);
                fill.sizeDelta = new Vector2(658 * part, 28);
                for (int i = 0; i <= count; i++)
                {
                    bool crown = i == count, on = crown ? have >= rise : i < lit;
                    medals[i].Set(on, heroPick == i + 1, crown ? Ui.Gold : GlowOf(h), on ? "" : (crown ? rise : Content.StarCopies[i]).ToString());
                }
                // Пояснение к выбранной медали
                bool top = heroPick == CrownPick, has = top ? have >= rise : heroPick <= lit;
                noteIcon.sprite = Ui.Icon(top ? "evolve" : StarIcon(h, heroPick));
                noteHead.text = top ? h.CrownName : StarTitle(h, heroPick);
                noteHead.color = has ? Ui.Gold : Color.white;
                noteText.text = top ? h.CrownText : StarText(h, heroPick);
                // Для короны полоса над пояснением считает копии до эволюции
                if (top)
                {
                    copies.text = has ? Lang.T("Эволюция пройдена: урон +") + Percent(Content.CrownBoost) : Lang.T("Эволюция ") + have + "/" + rise + Lang.T(", урон +") + Percent(Content.CrownBoost);
                    part = Mathf.Clamp01(have / (float)rise);
                    fill.gameObject.SetActive(part > 0.04f);
                    fill.sizeDelta = new Vector2(658 * part, 28);
                }
                Ui.Size(noteText, Ui.Least);
                show.gameObject.SetActive(top);
                noteMark.gameObject.SetActive(!top);
                noteNeed.gameObject.SetActive(!top && !has);
                noteMark.sprite = Ui.Icon(has ? "check" : "lock");
                noteMark.rectTransform.anchoredPosition = new Vector2(-46, has ? 0 : 15);
                if (!top) noteNeed.text = Content.StarCopies[heroPick - 1] + Lang.T(" шт.");
                bool can = have > 0 && (used ? world.Team.Count > 1 : !full);
                // Спутника можно поставить во главе: кнопок становится три, от поиска остаётся одна лупа
                bool ahead = world.CanLead(id);
                lead.gameObject.SetActive(ahead);
                seekWord.gameObject.SetActive(!ahead);
                glass.anchoredPosition = new Vector2(ahead ? 42 : 48, 0);
                Stretch(seek, ahead ? -290 : -170, ahead ? 84 : 324);
                Stretch(use, ahead ? 189 : 170, ahead ? 286 : 324);
                label.rectTransform.sizeDelta = new Vector2(ahead ? 270 : 310, 60);
                label.text = have == 0 ? (world.HeroOpen(h) ? Lang.T("Ещё не с тобой") : Lang.T("После ") + Content.Enemy(h.Boss).Of) : used ? (can ? Lang.T("Убрать из отряда") : Lang.T("Уже в отряде")) : full ? Lang.T("В отряде нет места") : Lang.T("Взять в отряд");
                use.interactable = can;
                Ui.SetFace(use, !can ? Ui.Grey : used ? Ui.Blue : MeshKit.Hex(0x45B04F));
            };
            refreshWindow();
        }

        /// <summary>Какая цель ближе всего: следующая звезда или эволюция. Её медаль и объясняется, когда окно открылось.</summary>
        int Nearest(HeroDef h)
        {
            int have = world.CopiesOf(h.Id), next = Content.NextStar(have), rise = Content.EvolveAt(h);
            return have == 0 || next == 0 || have < rise && rise <= next ? CrownPick : System.Array.IndexOf(Content.StarCopies, next) + 1;
        }

        /// <summary>Круглая медаль: картинка награды в ободке, снизу звезда, у закрытой рядом число копий.</summary>
        class Medal
        {
            public Image Halo, Rim, Face, Icon, Star, Plate;
            public Text Need;

            public void Set(bool on, bool picked, Color metal, string need)
            {
                Halo.gameObject.SetActive(picked);
                Rim.color = on ? metal : new Color(0.26f, 0.33f, 0.45f, 1);
                Face.color = on ? MeshKit.Shade(metal, 0.42f) : Ui.Ink;
                Icon.color = on ? Color.white : new Color(0.5f, 0.55f, 0.64f, 1);
                bool open = need.Length == 0;
                Plate.gameObject.SetActive(!open);
                if (Star != null)
                {
                    Star.color = on ? Color.white : new Color(0.42f, 0.48f, 0.58f, 1);
                    Star.rectTransform.anchoredPosition = new Vector2(open ? 0 : -18, Star.rectTransform.anchoredPosition.y);
                    Star.rectTransform.sizeDelta = Vector2.one * (open ? 46 : 32);
                }
                Need.text = need;
            }
        }

        Medal Disc(Transform box, string name, Vector2 pos, float size, string icon, UnityEngine.Events.UnityAction press)
        {
            Vector2 mid = new Vector2(0.5f, 1);
            var m = new Medal();
            m.Halo = Ui.Pic("circle", box, mid, pos, Vector2.one * (size + 13), Color.white);
            m.Rim = Ui.Pic("circle", box, mid, pos, Vector2.one * size, Color.white);
            m.Rim.gameObject.name = name;
            m.Rim.raycastTarget = true;
            var b = m.Rim.gameObject.AddComponent<Button>();
            b.targetGraphic = m.Rim;
            b.onClick.AddListener(press);
            m.Face = Ui.Pic("circle", m.Rim.transform, C, Vector2.zero, Vector2.one * (size - 13), Color.white);
            m.Icon = Ui.Icn(icon, m.Rim.transform, C, new Vector2(0, 3), size * 0.68f);
            bool crown = icon == "evolve";
            m.Plate = Ui.Pic("panel", m.Rim.transform, new Vector2(0.5f, 0), new Vector2(0, crown ? -1 : -7), new Vector2(crown ? 56 : 78, 34), Ui.Ink, 3.1f);
            if (!crown) m.Star = Ui.Icn("star", m.Rim.transform, new Vector2(0.5f, 0), new Vector2(0, -6), 46);
            m.Need = Ui.Label("", m.Rim.transform, new Vector2(0.5f, 0), new Vector2(crown ? 0 : 15, crown ? -1 : -7), new Vector2(60, 32), 23, Color.white);
            return m;
        }

        /// <summary>Двигает кнопку внизу карточки и меняет её ширину.</summary>
        static void Stretch(Button b, float x, float wide)
        {
            foreach (var r in new[] { (RectTransform)b.transform, b.targetGraphic.rectTransform })
            {
                r.sizeDelta = new Vector2(wide, r.sizeDelta.y);
                if (r != b.targetGraphic.rectTransform) r.anchoredPosition = new Vector2(x, r.anchoredPosition.y);
            }
        }

        /// <summary>Баннер, который уже на экране, уступает место фигуре.</summary>
        void HideToast() { toastLeft = 0; toast.gameObject.SetActive(false); }

        void CloseHero()
        {
            heroShown = null;
            Stage(false, 0, 0);
        }

        // ---------- Праздник ----------
        /// <summary>Ставит праздник в очередь. Две новости об одном герое подряд сливаются в одну, но эволюция празднуется отдельно.</summary>
        public void Celebrate(string id, int star)
        {
            for (int i = 0; i < feasts.Count; i++)
                if (feasts[i].Key == id && feasts[i].Value != Ascent && star != Ascent) { feasts[i] = new KeyValuePair<string, int>(id, feasts[i].Value == 0 ? 0 : star); return; }
            if (feasts.Count == 0 && feast == null) feastIn = window != null ? 0.15f : 1.5f; // сначала видно, как разлетается клетка и герой выпрыгивает на волю
            feasts.Add(new KeyValuePair<string, int>(id, star));
            if (star == 0 && !id.StartsWith(PetFeast)) Podium.Expect(id);
        }

        /// <summary>Герой ждёт праздника: до него новый облик на поле не виден.</summary>
        public bool Awaits(string id)
        {
            for (int i = 0; i < feasts.Count; i++) if (feasts[i].Key == id) return true;
            return false;
        }

        void TickFeast(float dt, float time)
        {
            if (feast == null)
            {
                if (feasts.Count == 0 || world.Dead || Scene || unbox != null || Waking || Unpacking || vipSheet != null || vipFrom >= 0) return;
                feastIn -= dt;
                if (feastIn <= 0) OpenFeast(feasts[0].Key, feasts[0].Value);
                return;
            }
            float before = feastAge;
            feastAge += dt;
            float drum = feastFrom - Podium.DrumAt; // барабан бьёт в тот миг, когда силуэт вспыхивает
            if (feastFrom > 0 && before < drum && feastAge >= drum && OnSound != null) OnSound("hero");
            if (feastPlate != null) MovePlate();
            if (feastFace && feastAge >= feastFrom + 0.55f) { feastFace = false; Podium.Approach(2.8f); } // новый герой показывает лицо, потом камера отходит
            float k = Mathf.Clamp01((feastAge - feastFrom) / 0.3f);
            feastTitle.localScale = Vector3.one * (k * (1 + Mathf.Sin(k * Mathf.PI) * 0.35f) + 0.001f);
            if (feastStar != null)
            {
                // Новая звезда падает на своё место
                float s = Mathf.Clamp01((feastAge - 0.35f) / 0.28f);
                feastStar.localScale = Vector3.one * (s <= 0 ? 0.001f : Mathf.Lerp(3.2f, 1, s * s));
                feastStar.localRotation = Quaternion.Euler(0, 0, (1 - s) * 140);
                if (s >= 1 && !feastWorn) { feastWorn = true; Podium.Wear(-1); Podium.Cheer(); }
            }
            if (feastCrown != null && feastAge >= 0.75f) { HeroDef h = feastCrown; feastCrown = null; Podium.Burst(); Podium.Perform(h); }
            feastTap.gameObject.SetActive(feastAge > (feastRises ? 1.6f : 0.9f + feastFrom));
            feastTap.localScale = Vector3.one * (1 + Mathf.Sin(time * 4) * 0.03f);
        }

        void OpenFeast(string id, int star)
        {
            feasts.RemoveAt(0);
            RectTransform area = FeastSheet();
            if (id.StartsWith(PetFeast)) { PetArrives(area, Content.Pet(id.Substring(PetFeast.Length))); return; }
            HeroDef h = Content.Hero(id);
            // Со звездой герой выходит в прежнем облике и меняется, когда она встанет на место
            feastWorn = false;
            bool rises = star == Ascent;
            feastRises = rises;
            feastCrown = rises ? h : null; // герой покажет приём, когда прозвучит аккорд
            feastFace = star == 0;
            if (star == 0) { Podium.Arrive(id, GlowOf(h)); feastFrom = Podium.Veiled; }
            else Podium.Show(id, false, rises ? Ui.Gold : GlowOf(h), true, !rises ? star - 1 : -1);

            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0);
            feastTitle = Ui.Label(rises ? Lang.T("Эволюция!") : star == 0 ? Lang.T("Новый герой!") : Lang.T(StarNames)[star - 1] + "!", area, top, new Vector2(0, -118), new Vector2(700, 90), star == 0 || rises ? 68 : 60, Ui.Gold).rectTransform;
            feastTitle.localScale = Vector3.zero;
            // Табличка внизу: имя, звёзды и что они дали
            float high = star > 0 && !rises ? 330 : 262;
            Color glow = rises ? Ui.Gold : GlowOf(h);
            Transform card = FeastPlate(area, high, glow);
            Ui.Label(h.Name, card, top, new Vector2(0, -42), new Vector2(600, 64), 50, Color.white);
            Ui.Label(RarityName(h.Rarity) + ", " + KindName(h.Type), card, top, new Vector2(0, -84), new Vector2(600, 34), 24, glow);
            feastStar = null;
            if (star > 0 && !rises)
            {
                Image[] row = StarRow(card, top, new Vector2(0, -140), 70, star);
                feastStar = row[star - 1].rectTransform;
                feastStar.SetAsLastSibling();
            }
            Transform gift = Ui.Pic("kit_well", card, low, new Vector2(0, 76), new Vector2(616, 124), Color.white, 1.7f).transform;
            string head, text;
            if (rises) { head = h.CrownName; text = h.CrownText; }
            else if (star > 0) { head = StarTitle(h, star); text = StarText(h, star); }
            else
            {
                head = h.Title + Lang.T(", урон ") + Ui.Num(world.HeroDamage(h));
                text = world.Team.Contains(id) ? Lang.T("Уже идёт с отрядом") : Lang.T("Места в отряде пока нет, герой ждёт в запасе");
            }
            Ui.Icn(rises ? "evolve" : star > 0 ? StarIcon(h, star) : Ui.TypeIcon(h.Type), gift, new Vector2(0, 0.5f), new Vector2(66, 0), 84);
            Ui.Label(head, gift, C, new Vector2(52, 25), new Vector2(480, 44), 31, Ui.Gold);
            Ui.Label(text, gift, C, new Vector2(52, -21), new Vector2(480, 56), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            if (OnSound != null && star != 0) OnSound(rises ? "evolve" : "star_up");
        }

        /// <summary>Табличка праздника. Она въезжает снизу, когда героя уже видно.</summary>
        Transform FeastPlate(RectTransform area, float high, Color glow)
        {
            Vector2 low = new Vector2(0.5f, 0);
            feastPlate = Ui.Node("plate", area, low, new Vector2(0, 146 + high * 0.5f), new Vector2(660, high + 8));
            feastTall = high;
            Ui.Pic("panel", feastPlate, C, Vector2.zero, new Vector2(660, high + 8), glow, 1.35f);
            Transform card = Ui.Pic("panel", feastPlate, C, Vector2.zero, new Vector2(652, high), Ui.Panel, 1.4f).transform;
            MovePlate();
            return card;
        }

        RectTransform feastPlate;
        bool feastFace;
        float feastTall, feastFrom; // feastFrom — когда герой выходит из тени, раньше ни имени, ни заголовка нет
        void MovePlate()
        {
            float k = Mathf.Clamp01((feastAge - feastFrom - 0.1f) / 0.38f), b = k - 1, back = 1 + b * b * (2.2f * b + 1.2f); // чуть перелетает своё место
            feastPlate.anchoredPosition = new Vector2(0, -feastTall * 0.5f - 40 + (186 + feastTall) * (k <= 0 ? 0 : back));
        }

        /// <summary>Пустой лист праздника: помост открыт, внизу ждёт подсказка, касание закроет.</summary>
        RectTransform FeastSheet()
        {
            Stick.Release();
            // Открытое окно ждёт под праздником
            if (feast == null && window != null) { waiting = window; waiting.SetActive(false); }
            if (feast != null) Object.Destroy(feast);
            HideToast();
            RectTransform area = Sheet("feast", out feast);
            feastAge = feastFrom = 0;
            feastPlate = null;
            feastRises = false;
            feastStar = null;
            feastCrown = null;
            feastFace = false;
            Stage(true, FeastHeight, 230);
            feastTap = Ui.Label(Lang.T("Нажми, чтобы продолжить"), area, new Vector2(0.5f, 0), new Vector2(0, 84), new Vector2(600, 50), 27, Color.white).rectTransform;
            feastTap.gameObject.SetActive(false);
            var tap = feast.AddComponent<Button>();
            tap.targetGraphic = feast.GetComponent<Image>();
            tap.onClick.AddListener(EndFeast);
            return area;
        }

        void EndFeast()
        {
            if (feast == null || feastAge < (feastRises ? 1.2f : 0.6f + feastFrom)) return; // случайное касание в первый миг не считается
            Click();
            if (feasts.Count > 0) { OpenFeast(feasts[0].Key, feasts[0].Value); return; }
            Object.Destroy(feast);
            feast = null;
            Stage(false, 0, 0);
            Return();
        }

        /// <summary>Возвращает окно, которое ждало под праздником или под сундуком.</summary>
        void Return()
        {
            if (waiting == null) return;
            waiting.SetActive(true);
            waiting = null;
            // Под праздником могло стоять окно с помостом: его фигура возвращается
            if (heroShown != null) OpenHero(heroShown, heroBack); else if (titanOpen) OpenTitan(); else if (Trying) ShowGear(); else if (treeOpen) OpenTree(); else if (petsOpen) OpenPets(petShown); else if (squadOpen) ShowSquad(); else Refresh();
        }
    }
}
