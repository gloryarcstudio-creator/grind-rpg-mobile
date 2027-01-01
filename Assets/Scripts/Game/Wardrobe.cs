using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Окно снаряжения: ведущий стоит на помосте и сразу примеряет вещь, которой коснулись, даже если её ещё нет.
    /// Слева три места, внизу шесть вещей выбранного места, подробности, комплект и сундук мастера с шансами.
    /// </summary>
    public partial class Hud
    {
        const float GearCard = 598;

        /// <summary>Что примеряет ведущий, пока открыто окно снаряжения.</summary>
        public readonly GearDef[] Fitting = new GearDef[3];
        public bool Trying { get; private set; }
        /// <summary>В карточке вместо вещей сундук мастера.</summary>
        bool gearChest;

        void OpenGear()
        {
            gearWord = null;
            gearChest = false;
            if (gearPick == null) gearPick = world.Worn[0] != null ? world.Worn[0].Id : Content.Gear[0].Id;
            ShowGear();
        }

        void CloseGear()
        {
            Trying = false;
            gearMark = null;
            Stage(false, 0, 0);
        }

        /// <summary>Босс, после которого открывается вещь, если до него уже можно дойти.</summary>
        Enemy KeeperOf(GearDef g)
        {
            if (g.Boss == null) return null;
            foreach (var e in world.Enemies) if (e.Def.Id == g.Boss) return e.Alive && Core.Map.ZoneOf(e.Home) <= world.OpenGates ? e : null;
            return null;
        }

        void Pick(string id)
        {
            gearPick = id;
            gearWord = null;
            gearChest = false;
            Click();
            refreshWindow();
        }

        void ShowGear()
        {
            Close();
            if (OnSound != null) OnSound("open");
            Stick.Release();
            HideToast();
            HeroDef leader = world.Party[0].Hero;
            gearNew = null;
            for (int i = 0; i < 3; i++) Fitting[i] = i == (int)GearSlot.Helmet && !Attire.HelmSeen ? null : world.Worn[i];
            Trying = true;

            RectTransform area = Sheet("gear window", out window);
            Opened = "gear";
            Stage(true, GearCard + 26, 150);
            Podium.Show(leader.Id, false, Ui.RarityColor(Content.GearItem(gearPick).Rarity), false);

            var turn = Ui.Fill("turntable", area);
            turn.offsetMin = new Vector2(0, GearCard);
            turn.gameObject.AddComponent<Image>().color = Color.clear;
            var table = turn.gameObject.AddComponent<Turntable>();
            table.Podium = Podium;
            table.Canvas = canvas;

            Vector2 top = new Vector2(0.5f, 1), corner = new Vector2(0, 1), low = new Vector2(0.5f, 0), side = new Vector2(0, 0.5f);
            Ui.Label(Lang.T("Снаряжение"), area, top, new Vector2(0, -58), new Vector2(420, 70), 46, Color.white);
            Ui.Label(Lang.T("Вещи носит ведущий, а сила достаётся всему отряду"), area, top, new Vector2(0, -108), new Vector2(640, 32), 20, Ui.Cream, TextAnchor.MiddleCenter, false);
            var plate = Ui.Pic("hud_pill", area, corner, new Vector2(84, -56), new Vector2(140, 52), Color.white, 96f / 52).transform;
            Ui.Icn("crystal", plate, side, new Vector2(28, 0), 38);
            var purseText = Ui.Label("", plate, side, new Vector2(92, 0), new Vector2(86, 44), 26, Color.white, TextAnchor.MiddleLeft);
            var x = Ui.Btn("close", area, new Vector2(1, 1), new Vector2(-54, -56), new Vector2(68, 68), Ui.Red, () => { Click(); Close(); });
            Ui.Icn("close", x.targetGraphic.transform, C, Vector2.zero, 44);

            // Три места: что надето и что это даёт
            int slots = SlotNames.Length;
            var shelfRim = new Image[slots]; var shelf = new Button[slots]; var shelfPic = new Image[slots]; var shelfSum = new Text[slots]; var shelfLevel = new Text[slots];
            for (int s = 0; s < slots; s++)
            {
                int slot = s;
                var at = new Vector2(76, GearCard + 86 + (slots - 1 - s) * 134);
                shelfRim[s] = Ui.Pic("panel", area, Vector2.zero, at, new Vector2(126, 126), Color.white, 1.8f);
                shelf[s] = Ui.Btn("shelf " + s, area, Vector2.zero, at + new Vector2(0, 2), new Vector2(116, 114), Color.white, () => Pick((world.Worn[slot] ?? FirstOf(slot)).Id), "cell_off", 1.15f);
                Transform face = shelf[s].targetGraphic.transform;
                shelfPic[s] = Ui.Icn("gear_sword", face, C, new Vector2(0, 12), 86);
                shelfLevel[s] = Ui.Label("", face, corner, new Vector2(46, -19), new Vector2(70, 26), 17, Color.white, TextAnchor.MiddleLeft);
                Transform strip = Ui.Pic("kit_well", face, low, new Vector2(0, 19), new Vector2(102, 28), new Color(1, 1, 1, 0.86f), 3.4f).transform;
                Ui.Icn(SlotIcons[s], strip, side, new Vector2(17, 0), 28);
                shelfSum[s] = Ui.Label("", strip, side, new Vector2(69, 0), new Vector2(76, 28), 20, Ui.Gold);
            }

            // Глаз у шлема: виден ли он на ведущем в походе
            var helm = Ui.Btn("helm", area, Vector2.zero, new Vector2(172, GearCard + 86 + 134), new Vector2(66, 66), Ui.Blue, () => { Attire.HelmSeen = !Attire.HelmSeen; Click(); refreshWindow(); });
            var helmEye = Ui.Icn("eye", helm.targetGraphic.transform, C, Vector2.zero, 50);
            var helmOff = Ui.Icn("close", helm.targetGraphic.transform, new Vector2(1, 0), new Vector2(-14, 15), 30).gameObject;

            // Сундук мастера стоит напротив
            var master = Ui.Btn("master", area, new Vector2(1, 0), new Vector2(-84, GearCard + 92), new Vector2(136, 136), Ui.Ember, () => { gearChest = !gearChest; gearWord = null; Click(); refreshWindow(); });
            Ui.Icn("gear_hoard", master.targetGraphic.transform, C, new Vector2(0, 16), 112);
            Transform price = Ui.Pic("kit_well", master.targetGraphic.transform, low, new Vector2(0, 20), new Vector2(112, 34), new Color(1, 1, 1, 0.86f), 3f).transform;
            Ui.Icn("crystal", price, side, new Vector2(30, 0), 28);
            Ui.Label(Content.GearPrice.ToString(), price, side, new Vector2(72, 0), new Vector2(60, 32), 23, Color.white);
            var masterDot = Dot(master.targetGraphic.transform, new Vector2(1, 1), new Vector2(-6, -6), 30);

            Image rim;
            Transform box = Ui.Window(area, low, new Vector2(0, GearCard * 0.5f - 4), new Vector2(700, GearCard), out rim, false);
            rim.raycastTarget = true;
            RectTransform goods = Ui.Node("goods", box, C, Vector2.zero, new Vector2(700, GearCard)), chest = Ui.Node("chest", box, C, Vector2.zero, new Vector2(700, GearCard));

            // Шесть вещей места, от простой к проклятой
            int kinds = Content.Sets.Length;
            var frames = new Image[kinds]; var cells = new Button[kinds]; var faces = new Image[kinds]; var levels = new Text[kinds]; var ticks = new Image[kinds]; var locks = new Image[kinds];
            var shown = new GearDef[kinds];
            for (int i = 0; i < kinds; i++)
            {
                int k = i;
                var at = new Vector2((i - (kinds - 1) * 0.5f) * 112, -78);
                frames[i] = Ui.Pic("panel", goods, top, at, new Vector2(114, 132), Color.white, 1.8f);
                cells[i] = Ui.Btn("item " + i, goods, top, at + new Vector2(0, 3), new Vector2(106, 119), Color.white, () => Pick(shown[k].Id), "cell_off", 1.2f);
                Transform face = cells[i].targetGraphic.transform;
                faces[i] = Ui.Icn("gear_sword", face, C, new Vector2(0, 6), 90);
                levels[i] = Ui.Label("", face, Vector2.zero, new Vector2(47, 20), new Vector2(72, 28), 18, Color.white, TextAnchor.MiddleLeft);
                ticks[i] = Ui.Icn("check", face, new Vector2(1, 1), new Vector2(-16, -16), 34);
                locks[i] = Ui.Icn("lock", face, new Vector2(1, 0), new Vector2(-19, 21), 32);
            }

            // Подробности
            Image cardTone = Ui.Lux(goods, top, new Vector2(0, -267), new Vector2(664, 228));
            Transform card = cardTone.transform;
            gearMark = (RectTransform)card;
            // Слева сама вещь крупно, на свету своей редкости, справа всё о ней
            const float left = 198, wide = 450;
            var halo = Ui.Pic("glow", card, corner, new Vector2(102, -114), new Vector2(270, 270), Color.white);
            var stand = Ui.Pic("cell_off", card, corner, new Vector2(102, -114), new Vector2(176, 186), Color.white, 0.8f);
            var beams = Ui.Pic("rays", stand.transform, C, new Vector2(0, 2), new Vector2(160, 160), Color.white);
            var big = Ui.Icn("gear_sword", stand.transform, C, new Vector2(0, 2), 156);
            var name = Ui.Label("", card, corner, new Vector2(left + wide * 0.5f, -31), new Vector2(wide, 44), 33, Color.white, TextAnchor.MiddleLeft);
            var kind = Ui.Label("", card, corner, new Vector2(left + wide * 0.5f, -65), new Vector2(wide, 28), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            var pips = new Image[Content.GearMaxLevel];
            for (int i = 0; i < pips.Length; i++) pips[i] = Ui.Pic("panel", card, corner, new Vector2(left + 21 + i * 45.2f, -92), new Vector2(41, 15), Ui.Ink, 5f);
            var main = new GrowthStrip(Ui.Pic("kit_well", card, corner, new Vector2(left + wide * 0.5f, -131), new Vector2(wide, 50), Color.white, 2.5f).transform);
            var gift = Ui.Icn("chance", card, corner, new Vector2(left + 24, -189), 44);
            var help = Ui.Label("", card, corner, new Vector2(left + 56 + 197, -189), new Vector2(394, 56), 21, Color.white, TextAnchor.MiddleLeft, false);

            // Комплект
            var suit = Ui.Pic("kit_well", goods, top, new Vector2(0, -448), new Vector2(664, 122), Color.white, 1.8f);
            var suitPic = new Image[slots]; var suitTick = new GameObject[slots]; var suitPlate = new Image[slots];
            for (int s = 0; s < slots; s++)
            {
                suitPlate[s] = Ui.Pic("cell_off", suit.transform, side, new Vector2(50 + s * 78, 0), new Vector2(76, 82), Color.white, 1.6f);
                suitPic[s] = Ui.Icn("gear_sword", suitPlate[s].transform, C, Vector2.zero, 64);
                suitTick[s] = Ui.Icn("check", suitPlate[s].transform, new Vector2(1, 0), new Vector2(-10, 12), 28).gameObject;
            }
            var setName = Ui.Label("", suit.transform, side, new Vector2(0, 30), new Vector2(240, 30), 22, Ui.Gold, TextAnchor.MiddleLeft);
            var setHelp = Ui.Label("", suit.transform, side, new Vector2(0, -14), new Vector2(240, 60), 21, Color.white, TextAnchor.MiddleLeft, false);
            var all = Ui.Btn("wear set", suit.transform, new Vector2(1, 0.5f), new Vector2(-82, 0), new Vector2(144, 70), Ui.Green, () =>
            {
                bool ok = world.WearSet(Content.GearItem(gearPick).Rarity);
                gearWord = null;
                if (ok) gearPop = 1;
                if (OnSound != null) OnSound(ok ? "gear" : "no");
                Refresh();
            });
            Ui.Label(Lang.T("Надеть\nвсё"), all.targetGraphic.transform, C, Vector2.zero, new Vector2(136, 64), 23, Color.white);
            // Внизу большая кнопка, а когда жать нечего, подсказка
            var use = Ui.Btn("wear", goods, low, new Vector2(0, 49), new Vector2(430, 78), Ui.Green, UseGear);
            var useText = Ui.Label("", use.targetGraphic.transform, C, Vector2.zero, new Vector2(400, 60), 30, Color.white);
            var foot = Ui.Label("", goods, low, new Vector2(0, 48), new Vector2(660, 50), 19, Ui.Cream, TextAnchor.MiddleCenter, false);

            // Сундук мастера. Шансы видны до покупки, этого требуют App Store и Google Play
            Ui.Pic("glow", chest, top, new Vector2(-222, -112), new Vector2(230, 230), new Color(1f, 0.72f, 0.3f, 0.4f));
            Ui.Icn("gear_hoard", chest, top, new Vector2(-222, -112), 190);
            Ui.Label(Lang.T("Сундук мастера"), chest, top, new Vector2(108, -62), new Vector2(430, 50), 36, Ui.Gold, TextAnchor.MiddleLeft);
            Ui.Label(Lang.T("Внутри вещь наугад.\nПовтор поднимает её уровень"), chest, top, new Vector2(108, -126), new Vector2(430, 64), 22, Ui.Cream, TextAnchor.MiddleLeft, false);
            var odds = new Text[RarityNames.Length];
            for (int i = 0; i < odds.Length; i++)
            {
                var one = Ui.Pic("panel", chest, top, new Vector2((i % 3 - 1) * 222, -246 - i / 3 * 92), new Vector2(212, 82), Ui.RarityColor((Rarity)i), 2f).transform;
                Ui.Label(Lang.T(RarityNames)[i], one, top, new Vector2(0, -23), new Vector2(204, 30), 21, Color.white);
                odds[i] = Ui.Label("", one, low, new Vector2(0, 26), new Vector2(204, 36), 27, Color.white);
            }
            var back = Ui.Btn("to gear", chest, low, new Vector2(-222, 78), new Vector2(212, 92), Ui.Blue, () => { gearChest = false; Click(); refreshWindow(); });
            Ui.Label(Lang.T("К вещам"), back.targetGraphic.transform, C, Vector2.zero, new Vector2(200, 60), 28, Color.white);
            var buy = Ui.Btn("buy gear", chest, low, new Vector2(111, 78), new Vector2(434, 92), Ui.Ember, () =>
            {
                Unpack(new Parcel { Title = Lang.T("Сундук мастера"), Price = Content.GearPrice, Take = world.BuyGear });
            });
            Ui.Label(Lang.T("Открыть"), buy.targetGraphic.transform, C, new Vector2(-64, 0), new Vector2(220, 60), 32, Color.white);
            Ui.Icn("crystal", buy.targetGraphic.transform, C, new Vector2(80, 0), 46);
            Ui.Label(Content.GearPrice.ToString(), buy.targetGraphic.transform, C, new Vector2(142, 0), new Vector2(90, 60), 32, Color.white);

            string dressed = null;
            refreshWindow = () =>
            {
                GearDef p = Content.GearItem(gearPick);
                int slot = (int)p.Slot, level = world.GearLevel(p.Id), least = Mathf.Max(1, level);
                bool worn = world.Worn[slot] == p, full = level >= Content.GearMaxLevel, open = world.GearOpen(p);
                goods.gameObject.SetActive(!gearChest);
                chest.gameObject.SetActive(gearChest);
                purseText.text = Ui.Num(world.Crystals);
                bool can = world.Crystals >= Content.GearPrice;
                masterDot.SetActive(can && !gearChest);
                Ui.SetFace(master, gearChest ? Ui.Gold : Ui.Ember);

                for (int s = 0; s < slots; s++)
                {
                    GearDef on = world.Worn[s];
                    shelfRim[s].gameObject.SetActive(s == slot && !gearChest);
                    Ui.SetCell(shelf[s], on != null ? (int)on.Rarity : -1);
                    shelfPic[s].sprite = Ui.Icon("gear_" + (on ?? FirstOf(s)).Id);
                    shelfPic[s].color = on != null ? Color.white : new Color(0, 0, 0, 0.45f);
                    shelfLevel[s].text = on != null ? Lang.T("Ур. ") + world.GearLevel(on.Id) : "";
                    shelfSum[s].text = on == null ? Lang.T("пусто") : (s == 2 ? "-" : "+") + Percent(world.GearPower((GearSlot)s));
                }
                foreach (var g in Content.Gear)
                {
                    int i = (int)g.Rarity, have = world.GearLevel(g.Id);
                    if ((int)g.Slot != slot) continue;
                    shown[i] = g;
                    cells[i].gameObject.name = "item " + g.Id;
                    frames[i].gameObject.SetActive(g == p);
                    Ui.SetCell(cells[i], have > 0 ? (int)g.Rarity : -1);
                    faces[i].sprite = Ui.Icon("gear_" + g.Id);
                    faces[i].color = have > 0 ? Color.white : new Color(0.36f, 0.39f, 0.47f, 1);
                    levels[i].text = have > 0 ? Lang.T("Ур. ") + have : "";
                    ticks[i].gameObject.SetActive(world.Worn[slot] == g);
                    locks[i].gameObject.SetActive(have == 0 && !world.GearOpen(g));
                }

                name.text = p.Name;
                Ui.Size(name, Ui.Wide(p.Name, 31) > wide ? 25 : 31);
                kind.text = gearWord ?? Lang.T(RarityNames)[(int)p.Rarity] + (level > 0 || open ? Lang.T(" вещь") : "") + (level > 0 ? Lang.T(", уровень ") + level + Lang.T(" из ") + Content.GearMaxLevel : open ? Lang.T(", ещё не найдена") : Lang.T(", после ") + Content.Enemy(p.Boss).Of);
                kind.color = gearWord != null ? Ui.Green : Ui.Cream;
                for (int i = 0; i < pips.Length; i++) pips[i].color = i < level ? Ui.Gold : Ui.Ink;
                // Надетая вещь показывает следующий уровень, остальные сравниваются с той, что на ведущем
                string sign = p.Slot == GearSlot.Shield ? "-" : "+", mine = sign + Percent(p.Power(least));
                float gain = p.Power(least) - world.GearPower(p.Slot);
                bool same = Mathf.Abs(gain) < 0.0005f;
                main.Mark(SlotIcons[slot]);
                if (worn) main.Show(GearWord(p), full ? "" : mine, full ? mine : sign + Percent(p.Power(least + 1)), full, "");
                else main.Show(GearWord(p), same || world.Worn[slot] == null ? "" : sign + Percent(world.GearPower(p.Slot)), mine, same, "");
                if (!worn && !same && gain < 0) main.Worse();
                Color light = Ui.RarityColor(p.Rarity);
                halo.color = new Color(light.r, light.g, light.b, level > 0 ? 0.75f : 0.3f);
                beams.color = new Color(1, 0.94f, 0.78f, level > 0 ? 0.5f : 0.12f);
                stand.sprite = Ui.Icon(Ui.Cell(level > 0 ? (int)p.Rarity : -1));
                big.sprite = Ui.Icon("gear_" + p.Id);
                big.color = level > 0 ? Color.white : new Color(0.46f, 0.49f, 0.58f, 1);
                gift.sprite = Ui.Icon(TraitIcon(p.Trait));
                help.text = GearHelp(p, least);
                Enemy keeper = level == 0 && !open ? KeeperOf(p) : null;
                useText.text = level > 0 ? (worn ? Lang.T("Надето") : Lang.T("Надеть")) : open ? Lang.T("В сундуке") : keeper != null ? Lang.T("К боссу") : Lang.T("Закрыто");
                use.interactable = level > 0 ? !worn : open || keeper != null;
                use.gameObject.SetActive(use.interactable);
                foot.gameObject.SetActive(!use.interactable);
                Ui.SetFace(use, !use.interactable ? Ui.Grey : level > 0 ? MeshKit.Hex(0x45B04F) : open ? Ui.Ember : Ui.Blue);

                // Комплект выбранной вещи: чего не хватает, видно по тёмным картинкам
                int part = world.SetCount(p.Rarity);
                bool own = true;
                foreach (var g in Content.Gear)
                {
                    if (g.Rarity != p.Rarity) continue;
                    int s = (int)g.Slot;
                    bool has = world.GearLevel(g.Id) > 0;
                    own &= has;
                    suitPic[s].sprite = Ui.Icon("gear_" + g.Id);
                    suitPic[s].color = has ? Color.white : new Color(0, 0, 0, 0.5f);
                    suitPlate[s].sprite = Ui.Icon(Ui.Cell(has ? (int)g.Rarity : -1));
                    suitTick[s].SetActive(world.Worn[s] == g);
                }
                bool ready = own && part < slots;
                float room = ready ? 244 : 390;
                // Рядом с кнопкой описание набора занимает три строки
                setName.rectTransform.anchoredPosition = new Vector2(260 + room * 0.5f, ready ? 41 : 30);
                setHelp.rectTransform.anchoredPosition = new Vector2(260 + room * 0.5f, -14);
                setName.rectTransform.sizeDelta = new Vector2(room, 30);
                setHelp.rectTransform.sizeDelta = new Vector2(room, ready ? 80 : 60);
                setName.text = Content.Sets[(int)p.Rarity].Name + (part == slots ? Lang.T(": собран") : ": " + part + "/" + slots);
                Ui.Size(setName, Ui.Wide(setName.text, 22) > room ? 19 : 22);
                Ui.Tone(cardTone, Ui.RarityColor(p.Rarity), level > 0);
                setName.color = part == slots ? Ui.Green : Ui.Gold;
                setHelp.text = Content.Sets[(int)p.Rarity].Help;
                all.gameObject.SetActive(ready);
                helm.gameObject.SetActive(world.Worn[(int)GearSlot.Helmet] != null);
                helmEye.color = Attire.HelmSeen ? Color.white : new Color(0.72f, 0.76f, 0.86f, 1);
                helmOff.SetActive(!Attire.HelmSeen);
                Ui.SetFace(helm, Attire.HelmSeen ? Ui.Blue : Ui.Grey);
                foot.text = worn && p.Slot == GearSlot.Helmet ? (Attire.HelmSeen ? Lang.T("В походе ведущий ходит в шлеме, глаз его прячет") : Lang.T("В походе шлем спрятан, видно лицо героя, а сила остаётся")) : worn ? Lang.T("Коснись другой вещи, и ведущий её примерит") : level > 0 ? Lang.T("Ведущий примеряет вещь, она пока не надета") : Lang.T("Так вещь будет выглядеть на ведущем");

                for (int r = 0; r < odds.Length; r++)
                {
                    float chance = 0;
                    foreach (var g in Content.Gear) if ((int)g.Rarity == r) chance += world.GearChance(g);
                    odds[r].text = chance > 0 ? Percent(Mathf.Round(chance * 1000) / 1000) : Lang.T("нет");
                }
                buy.interactable = can;
                Ui.SetFace(buy, can ? Ui.Ember : Ui.Grey);

                // Ведущий переодевается, только когда вещи и правда сменились
                for (int s = 0; s < slots; s++) Fitting[s] = s == slot && !gearChest ? p : s == (int)GearSlot.Helmet && !Attire.HelmSeen ? null : world.Worn[s];
                string look = gearChest + "";
                foreach (var g in Fitting) look += g != null ? g.Id : "-";
                if (look == dressed) return;
                bool first = dressed == null;
                dressed = look;
                Podium.Refit(Ui.RarityColor(p.Rarity), gearChest || first && worn ? 14 : Attire.Side(leader.Id, p.Slot));
                if (!first && !gearChest && p.Slot == GearSlot.Weapon && Attire.Side(leader.Id, p.Slot) < 60) Podium.Strike(false); // новым клинком тут же замахивается
            };
            refreshWindow();
        }

        /// <summary>Главная кнопка: надеть, открыть страницу сундука или пойти к боссу, который держит вещь.</summary>
        void UseGear()
        {
            GearDef p = Content.GearItem(gearPick);
            if (world.GearLevel(p.Id) == 0)
            {
                Enemy keeper = KeeperOf(p);
                Click();
                if (world.GearOpen(p)) { gearChest = true; refreshWindow(); }
                else if (keeper != null) { Seek = keeper; Flag = null; Close(); }
                return;
            }
            bool ok = world.Wear(gearPick);
            gearWord = null;
            if (ok) { gearPop = 1; Podium.Cheer(); }
            if (OnSound != null) OnSound(ok ? "gear" : "no");
            Refresh();
        }

        /// <summary>Первая вещь места: её силуэт стоит в пустой ячейке.</summary>
        static GearDef FirstOf(int slot)
        {
            foreach (var g in Content.Gear) if ((int)g.Slot == slot) return g;
            return null;
        }
    }
}
