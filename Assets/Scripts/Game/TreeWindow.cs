using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Окно Древа душ: само Древо на поляне, двенадцать даров цветут на трёх его ветвях, внизу карточка выбранного дара.
    /// Купленный уровень виден на дереве, а новый возраст Древо встречает прямо здесь.
    /// </summary>
    public partial class Hud
    {
        const float GroveCard = 428;
        /// <summary>Дар, цветок и сияние рядом с радиусом дара на поляне, который отдаёт Podium.OrbRadius.</summary>
        const float GiftOnOrb = 2.8f, PetalSize = Gift.Size * 1.62f, PickSize = Gift.Size * 1.53f;

        /// <summary>Кнопка поверх цветка и значки на нём.</summary>
        class BoonMark { public RectTransform Rect, Ready, Bloom; public Image Petals; public Gift Gift; public GameObject Lock; }

        bool treeOpen;
        int boon;
        BoonMark[] boonMarks;
        RectTransform[] limbSigns;
        /// <summary>Золотое сияние вокруг выбранного дара.</summary>
        RectTransform boonPick;
        /// <summary>Табличка «Древо выросло»: сколько ей ещё висеть.</summary>
        RectTransform grownSign;
        CanvasGroup grownLook;
        Text grownAge, grownGift;
        float grownLeft;
        /// <summary>До какого возраста выросло Древо, пока сок ещё бежит, и сколько кристаллов за это упало.</summary>
        int grownStage = -1, grownCrystals;

        /// <summary>Открыто окно Древа: рост показывают в нём.</summary>
        public bool TreeOpen { get { return treeOpen; } }

        /// <summary>Что даёт дар, без числа.</summary>
        static string BoonWhat(Boon b)
        {
            switch (b)
            {
                case Boon.Might: return Lang.T("Урон отряда");
                case Boon.Sight: return Lang.T("Шанс крита");
                case Boon.Edge: return Lang.T("Сила крита");
                case Boon.Burst: return Lang.T("Взрывается враг");
                case Boon.Vigor: return Lang.T("Здоровье отряда");
                case Boon.Harvest: return Lang.T("Победа лечит");
                case Boon.Bark: return Lang.T("Урон по отряду");
                case Boon.Veil: return Lang.T("Щит гасит удар");
                case Boon.Thirst: return Lang.T("Врагов с душой");
                case Boon.Wisdom: return Lang.T("Сила за победу");
                case Boon.Plenty: return Lang.T("Кристаллов в добыче");
                default: return Lang.T("Враги вернутся раньше");
            }
        }

        /// <summary>Само число на этом уровне. На нулевом его ещё нет.</summary>
        static string BoonSum(Boon b, int level)
        {
            if (level == 0 && b != Boon.Thirst) return "";
            float v = Content.Boons[(int)b].Per * level;
            switch (b)
            {
                case Boon.Burst: return Lang.T("каждый ") + Lang.Nth(World.BurstAt(level));
                case Boon.Veil: return Lang.T("раз в ") + Mathf.RoundToInt(World.VeilAt(level)) + Lang.T(" с");
                case Boon.Bark: return "−" + Percent(v);
                case Boon.Thirst: return Percent(Content.HauntChance + v);
                case Boon.Call: return Lang.T("на ") + Percent(v);
                default: return "+" + Percent(v);
            }
        }

        /// <summary>Одной строкой, как это выглядит в бою.</summary>
        static string BoonAbout(Boon b)
        {
            switch (b)
            {
                case Boon.Might: return Lang.T("Каждый удар героев становится сильнее");
                case Boon.Sight: return Lang.T("Криты выпадают чаще, а бьют намного больнее");
                case Boon.Edge: return Lang.T("Каждый крит забирает ещё больше здоровья");
                case Boon.Burst: return Lang.T("Взрыв бьёт всех рядом двойным ударом");
                case Boon.Vigor: return Lang.T("Отряд дольше держится в бою");
                case Boon.Harvest: return Lang.T("Раны затягиваются прямо в бою, без костра");
                case Boon.Bark: return Lang.T("Кора принимает на себя часть каждого удара");
                case Boon.Veil: return Lang.T("Души целиком берут один удар на себя");
                case Boon.Thirst: return Lang.T("Такой враг крепче, но прячет душу и силу вдвое");
                case Boon.Wisdom: return Lang.T("Каждый побеждённый даёт отряду больше силы");
                case Boon.Plenty: return Lang.T("Больше кристаллов в сундуках и у врагов");
                default: return Lang.T("Запас возвращений на день остаётся прежним");
            }
        }

        public void OpenTree()
        {
            Close();
            if (OnSound != null) OnSound("tree_open");
            Stick.Release();
            HideToast();
            treeOpen = true;
            int n = Content.Boons.Length;
            // Сразу показываем то, на что хватает душ
            if (!world.CanGrow(Content.Boons[boon])) for (int i = 0; i < n; i++) if (world.CanGrow(Content.Boons[i])) { boon = i; break; }

            RectTransform area = Sheet("tree window", out window);
            Opened = "tree";
            Podium.ShowTree(world.TreeStage, world.TreeAwake);
            Podium.Pick(boon);
            Stage(true, GroveCard + 40, 126);

            var turn = Ui.Fill("turntable", area);
            turn.offsetMin = new Vector2(0, GroveCard);
            turn.gameObject.AddComponent<Image>().color = Color.clear;
            var table = turn.gameObject.AddComponent<Turntable>();
            table.Podium = Podium;
            table.Canvas = canvas;

            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0), corner = new Vector2(0, 1), side = new Vector2(0, 0.5f);
            Ui.Label(Lang.T("Древо душ"), area, top, new Vector2(0, -58), new Vector2(400, 70), 48, Color.white);
            var plate = Ui.Pic("hud_pill", area, corner, new Vector2(84, -56), new Vector2(140, 52), Color.white, 96f / 52).transform;
            Ui.Icn("soul", plate, side, new Vector2(30, 0), 44);
            var souls = Ui.Label("", plate, side, new Vector2(94, 0), new Vector2(86, 44), 28, SoulInk, TextAnchor.MiddleLeft);
            var x = Ui.Btn("close", area, new Vector2(1, 1), new Vector2(-54, -56), new Vector2(68, 68), Ui.Red, () => { Click(); Close(); });
            Ui.Icn("close", x.targetGraphic.transform, C, Vector2.zero, 44);

            // Цветы лежат ниже всех оправ, поэтому лепестки соседей ничего не закрывают
            RectTransform bed = Ui.Fill("blooms", area);
            boonMarks = new BoonMark[n];
            for (int i = 0; i < n; i++)
            {
                var m = boonMarks[i] = new BoonMark();
                m.Petals = Ui.Icn("gift_" + i / Content.BoonsInBranch, bed, Vector2.zero, new Vector2(-500, 0), PetalSize);
                m.Bloom = m.Petals.rectTransform;
            }
            boonPick = Ui.Icn("gift_pick", bed, Vector2.zero, new Vector2(-500, 0), PickSize).rectTransform;

            limbSigns = new RectTransform[Content.Branches.Length];
            for (int b = 0; b < limbSigns.Length; b++)
            {
                string word = Content.Branches[b];
                float wide = Ui.Wide(word, 24) + 44;
                limbSigns[b] = Ui.Pic("panel", area, Vector2.zero, new Vector2(-500, 0), new Vector2(wide, 42), Ui.Ink, 2.8f).rectTransform;
                Ui.Pic("panel", limbSigns[b], C, Vector2.zero, new Vector2(wide - 6, 36), BranchColors[b], 3.1f);
                Ui.Label(word, limbSigns[b], C, Vector2.zero, new Vector2(wide, 36), 24, Color.white);
            }
            for (int i = 0; i < n; i++)
            {
                int k = i;
                var m = boonMarks[i];
                var b = Ui.Btn("boon " + Content.Boons[i].Id, area, Vector2.zero, new Vector2(-500, 0), new Vector2(118, 118), Color.clear, () => Choose(k));
                b.GetComponent<Image>().color = Color.clear;
                b.targetGraphic.color = Color.clear;
                m.Rect = (RectTransform)b.transform;
                Transform face = b.targetGraphic.transform;
                m.Gift = new Gift(face, C, Vector2.zero, Gift.Size);
                var shut = Ui.Icn("circle", face, C, new Vector2(24, -24), 34);
                shut.color = Ui.Ink;
                Ui.Icn("lock", shut.transform, C, Vector2.zero, 24);
                m.Lock = shut.gameObject;
                m.Ready = Ui.Icn("up", face, C, new Vector2(36, 36), 40).rectTransform;
            }

            Image rim;
            Transform box = Ui.Window(area, low, new Vector2(0, GroveCard * 0.5f - 4), new Vector2(700, GroveCard), out rim, false);
            rim.raycastTarget = true;

            // Возраст Древа: сколько уровней осталось до следующего роста и что за это упадёт
            const float road = 610;
            Transform age = Ui.Pic("kit_well", box, top, new Vector2(0, -6), new Vector2(road + 10, 50), Color.white, 2.6f).transform;
            var fill = Ui.Pic("panel", age, side, new Vector2(5, 0), new Vector2(road, 40), SoulDeep, 3f).rectTransform;
            fill.pivot = new Vector2(0, 0.5f);
            Ui.Icn("tree", age, side, new Vector2(28, 5), 66);
            var ageText = Ui.Label("", age, C, new Vector2(0, 0), new Vector2(420, 40), 22, Color.white);
            Transform prize = Ui.Node("prize", age, new Vector2(1, 0.5f), new Vector2(-54, 0), new Vector2(90, 40));
            Ui.Icn("crystal", prize, C, new Vector2(-22, 0), 36);
            var prizeText = Ui.Label("", prize, C, new Vector2(20, 0), new Vector2(60, 36), 23, MeshKit.Hex(0x7DEBEE));

            // Выбранный дар
            Image cardTone = Ui.Lux(box, top, new Vector2(0, -164), new Vector2(664, 244));
            Transform card = cardTone.transform;
            var cardGift = new Gift(card, corner, new Vector2(72, -65), 116);
            var name = Ui.Label("", card, corner, new Vector2(142 + 200, -36), new Vector2(400, 46), 34, Color.white, TextAnchor.MiddleLeft);
            var rank = Ui.Label("", card, corner, new Vector2(142 + 200, -72), new Vector2(400, 30), 20, Ui.Cream, TextAnchor.MiddleLeft, false);
            const int most = 10;
            var pips = new Image[most];
            for (int i = 0; i < most; i++) pips[i] = Ui.Pic("panel", card, corner, new Vector2(160 + i * 40, -102), new Vector2(36, 15), Ui.Ink, 5f);

            Transform sum = Ui.Pic("kit_well", card, top, new Vector2(0, -156), new Vector2(636, 62), Color.white, 2.2f).transform;
            var strip = new GrowthStrip(sum);
            var about = Ui.Label("", card, low, new Vector2(0, 27), new Vector2(636, 40), 21, Color.white, TextAnchor.MiddleCenter, false);

            // Кнопки: вырастить дар, показать нужный, найти босса или пойти за душами
            var grow = Ui.Btn("grow", box, low, new Vector2(0, 66), new Vector2(430, 92), Ui.Green, GrowBoon);
            Transform gf = grow.targetGraphic.transform;
            var growText = Ui.Label("", gf, C, new Vector2(-54, 0), new Vector2(270, 60), 33, Color.white);
            var growIcon = Ui.Icn("soul", gf, C, new Vector2(104, 1), 54);
            var growPrice = Ui.Label("", gf, C, new Vector2(166, 0), new Vector2(70, 60), 36, Color.white, TextAnchor.MiddleLeft);
            var more = Ui.Btn("get souls", box, low, new Vector2(234, 66), new Vector2(196, 92), Ui.Blue, () => { Click(); OpenShop(ShopSouls); });
            Ui.Icn("shop", more.targetGraphic.transform, side, new Vector2(38, 0), 54);
            Ui.Label(Lang.T("Ещё души"), more.targetGraphic.transform, C, new Vector2(30, 0), new Vector2(116, 70), 23, Color.white);
            var lead = Ui.Btn("need", box, low, new Vector2(0, 66), new Vector2(520, 92), Ui.Blue, () =>
            {
                if (world.TreeAwake) { Choose(boon - 1); return; }
                foreach (var e in world.Enemies) if (e.Def.Id == Content.TreeBoss && !e.Tower) { Seek = e; Flag = null; }
                Click();
                Close();
            });
            var leadIcon = Ui.Icn("lens", lead.targetGraphic.transform, side, new Vector2(48, 0), 58);
            var leadText = Ui.Label("", lead.targetGraphic.transform, C, new Vector2(28, 0), new Vector2(420, 60), 28, Color.white);
            var done = Ui.Label(Lang.T("Дар раскрыт полностью"), box, low, new Vector2(0, 66), new Vector2(600, 60), 32, Ui.Gold);

            // Табличка роста лежит над кроной и ждёт своего часа
            grownSign = Ui.Node("grown", area, top, new Vector2(0, -236), new Vector2(660, 200));
            grownLook = Ui.Veil(grownSign.gameObject);
            Ui.Label(Lang.T("Древо выросло!"), grownSign, C, new Vector2(0, 52), new Vector2(700, 80), 58, Ui.Gold);
            Transform band = Ui.Pic("kit_well", grownSign, C, new Vector2(0, -20), new Vector2(520, 62), Color.white, 2f).transform;
            Ui.Pic("panel", band, C, Vector2.zero, new Vector2(512, 54), SoulDeep, 2.3f);
            grownAge = Ui.Label("", band, side, new Vector2(24 + 150, 0), new Vector2(310, 50), 27, Color.white, TextAnchor.MiddleLeft);
            Ui.Icn("crystal", band, new Vector2(1, 0.5f), new Vector2(-116, 0), 48);
            grownGift = Ui.Label("", band, new Vector2(1, 0.5f), new Vector2(-46, 0), new Vector2(90, 50), 32, MeshKit.Hex(0xB8FBFF), TextAnchor.MiddleLeft);
            grownSign.gameObject.SetActive(false);

            refreshWindow = () =>
            {
                souls.text = Ui.Num(world.Souls);
                int stage = world.TreeStage, have = world.TreeLevel;
                bool full = stage + 1 >= Content.TreeStages.Length;
                float part = full ? 1 : (have - Content.TreeStages[stage]) / (float)(Content.TreeStages[stage + 1] - Content.TreeStages[stage]);
                fill.gameObject.SetActive(part > 0.05f && world.TreeAwake);
                fill.sizeDelta = new Vector2(road * part, 40);
                ageText.text = !world.TreeAwake ? Lang.T("Древо спит") : full ? Lang.T(TreeAges)[stage] : Lang.T(TreeAges)[stage] + Lang.T(", до роста ") + (Content.TreeStages[stage + 1] - have) + Lang.T(" ур.");
                prize.gameObject.SetActive(!full);
                if (!full) prizeText.text = "+" + Content.TreeGift[stage + 1];
                for (int i = 0; i < n; i++)
                {
                    BoonDef d = Content.Boons[i];
                    bool open = world.BoonOpen(d);
                    Podium.Ripen(i, world.BoonLevel(d.Id), open);
                    boonMarks[i].Lock.SetActive(!open);
                    boonMarks[i].Ready.gameObject.SetActive(world.CanGrow(d));
                }

                BoonDef on = Content.Boons[boon];
                int at = world.BoonLevel(on.Id);
                bool all = at == on.Max, may = world.BoonOpen(on), can = world.CanGrow(on);
                Color c = BranchColors[boon / Content.BoonsInBranch];
                Ui.Tone(cardTone, c, may);
                cardGift.Show(boon, BoonIcons[boon], at, may);
                name.text = on.Name;
                rank.text = !world.TreeAwake ? Lang.T("Древо спит до победы над боссом: ") + Content.Enemy(Content.TreeBoss).Name
                    : !may ? Lang.T("Нужен дар «") + Content.Boons[boon - 1].Name + Lang.T("» уровня ") + on.Need : Content.Branches[boon / Content.BoonsInBranch] + ", " + Small(Lang.T("Уровень ")) + at + Lang.T(" из ") + on.Max;
                rank.color = may ? Ui.Cream : Ui.Gold;
                for (int i = 0; i < most; i++)
                {
                    pips[i].gameObject.SetActive(i < on.Max);
                    pips[i].color = i < at ? (all ? Ui.Gold : Color.Lerp(c, Color.white, 0.25f)) : Ui.Ink;
                }
                strip.Show(BoonWhat(on.Id), all ? "" : BoonSum(on.Id, at), BoonSum(on.Id, all ? at : at + 1), all, "");
                about.text = BoonAbout(on.Id);

                grow.gameObject.SetActive(may && !all);
                done.gameObject.SetActive(may && all);
                lead.gameObject.SetActive(!may);
                bool poor = may && !all && !can;
                more.gameObject.SetActive(poor);
                ((RectTransform)grow.transform).anchoredPosition = new Vector2(poor ? -102 : 0, 61);
                Ui.SetFace(grow, can ? MeshKit.Hex(0x45B04F) : Ui.Grey);
                growText.text = at == 0 ? Lang.T("Открыть") : Lang.T("Улучшить");
                growPrice.text = world.BoonPrice(on).ToString();
                growPrice.color = can ? Color.white : MeshKit.Hex(0xFFB3A6);
                if (may) return;
                leadIcon.sprite = Ui.Icon(world.TreeAwake ? BoonIcons[boon - 1] : "lens");
                leadText.text = world.TreeAwake ? Lang.T("К дару «") + Content.Boons[boon - 1].Name + Lang.T("»") : Lang.T("Найти босса");
            };
            refreshWindow();
        }

        void Choose(int k)
        {
            boon = k;
            Podium.Pick(k);
            Click();
            refreshWindow();
        }

        void GrowBoon()
        {
            bool ok = world.GrowBoon((Boon)boon);
            if (ok) Podium.Pour(boon);
            else if (OnSound != null) OnSound("no");
            Refresh();
        }

        /// <summary>Древо стало старше. Окно покажет это, когда сок добежит до цветка.</summary>
        public void TreeGrew(int stage, int crystals)
        {
            grownStage = stage;
            grownCrystals = crystals;
            if (!treeOpen) TellGrown();
        }

        void TellGrown()
        {
            Toast("tree", Lang.T("Древо выросло!"), Lang.T("С ветвей упало кристаллов: ") + grownCrystals);
            if (OnSound != null) OnSound("tree_grow");
            grownStage = -1;
        }

        void CloseTree()
        {
            treeOpen = false;
            boonMarks = null;
            limbSigns = null;
            grownLeft = 0;
            Stage(false, 0, 0);
            if (grownStage >= 0) TellGrown(); // окно закрыли раньше, чем добежал сок
        }

        static string Small(string s) { return char.ToLowerInvariant(s[0]) + s.Substring(1); }

        void TickTreeWindow(float dt, float time, Camera cam)
        {
            if (!treeOpen || !Podium.TreeShown || boonMarks == null) return;
            Vector2 zero = Corner();
            float scale = canvas.scaleFactor, beat = 1 + Mathf.Sin(time * 5) * 0.08f;
            Vector3 a = cam.WorldToScreenPoint(Podium.OrbAt(0)), b = cam.WorldToScreenPoint(Podium.OrbAt(0) + new Vector3(1, 0, 0));
            float unit = (b.x - a.x) / scale; // сколько точек окна в метре поляны
            for (int i = 0; i < boonMarks.Length; i++)
            {
                BoonMark m = boonMarks[i];
                Vector3 s = cam.WorldToScreenPoint(Podium.OrbAt(i));
                m.Rect.anchoredPosition = new Vector2(s.x, s.y) / scale - zero;
                float r = Podium.OrbRadius(i) * unit;
                int level; bool open; float flower, flash;
                Podium.OrbLook(i, out level, out open, out flower, out flash);
                float size = r * GiftOnOrb / Gift.Size;
                m.Gift.Show(i, BoonIcons[i], level, open);
                m.Gift.Pulse(flash);
                m.Gift.Body.localScale = Vector3.one * size;
                bool grown = flower > 0.02f;
                if (m.Bloom.gameObject.activeSelf != grown) m.Bloom.gameObject.SetActive(grown);
                if (grown)
                {
                    m.Petals.sprite = Ui.Icon("gift_" + i / Content.BoonsInBranch + (level == Content.Boons[i].Max ? "g" : ""));
                    m.Bloom.anchoredPosition = m.Rect.anchoredPosition;
                    m.Bloom.localScale = Vector3.one * (size * flower * (1 + flash * 0.18f + Mathf.Sin(time * 1.6f + i) * 0.02f));
                    m.Bloom.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(time * 0.5f + i) * 5);
                }
                if (i == boon)
                {
                    boonPick.anchoredPosition = m.Rect.anchoredPosition;
                    boonPick.localScale = Vector3.one * (size * (1 + Mathf.Sin(time * 4) * 0.025f));
                    boonPick.localRotation = Quaternion.Euler(0, 0, time * -14);
                }
                m.Ready.anchoredPosition = new Vector2(r, r) * 0.98f;
                m.Ready.localScale = Vector3.one * beat;
                ((RectTransform)m.Lock.transform).anchoredPosition = new Vector2(r, -r) * 0.72f;
            }
            for (int i = 0; i < limbSigns.Length; i++)
            {
                Vector3 s = cam.WorldToScreenPoint(Podium.LimbTop(i));
                limbSigns[i].anchoredPosition = new Vector2(s.x, s.y) / scale - zero;
            }

            if (grownStage >= 0 && !Podium.Flowing)
            {
                Podium.GrowTree(grownStage);
                grownAge.text = Lang.T(TreeAges)[grownStage];
                grownGift.text = "+" + grownCrystals;
                grownStage = -1;
                grownLeft = 3.2f;
                grownSign.gameObject.SetActive(true);
                if (OnSound != null) OnSound("tree_grow");
            }
            if (grownLeft <= 0) return;
            grownLeft -= dt;
            float t = Mathf.Clamp01((3.2f - grownLeft) / 0.32f);
            grownSign.localScale = Vector3.one * (t * (1 + Mathf.Sin(t * Mathf.PI) * 0.35f) + 0.001f);
            grownLook.alpha = Mathf.Clamp01(grownLeft / 0.4f);
            foreach (var sign in limbSigns) sign.gameObject.SetActive(grownLeft <= 0.4f); // имена ветвей уступают место
            if (grownLeft <= 0) grownSign.gameObject.SetActive(false);
        }
    }
}
