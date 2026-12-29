using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Лавка: сила наборами, сундуки с героями, души и кристаллы. Вкладка душ в SoulTree.cs.</summary>
    public partial class Hud
    {
        const int ShopPower = 0, ShopHeroes = 1, ShopSouls = 2, ShopCrystals = 3;
        const float ShopHeight = 1070;

        void OpenShop() { OpenShop(ShopPower); }

        void OpenShop(int tab)
        {
            int odds = oddsOf;
            oddsOf = -1;
            Transform box = Open(Lang.T("Лавка"), ShopHeight);
            Opened = "shop";
            SetPurse(box);

            System.Action page = tab == ShopPower ? PowerTab(box) : tab == ShopHeroes ? odds >= 0 ? OddsTab(box, odds) : HeroTab(box) : tab == ShopSouls ? SoulTab(box) : CrystalTab(box);

            string[] names = { Lang.T("Сила"), Lang.T("Герои"), Lang.T("Души"), Lang.T("Кристаллы") }, icons = { "crit", "chest", "soul", "crystal" };
            var tabs = new Button[names.Length];
            for (int i = 0; i < names.Length; i++)
            {
                int k = i;
                tabs[i] = Ui.Btn("tab " + i, box, new Vector2(0.5f, 0), new Vector2(-240 + i * 160, 50), new Vector2(154, 72), i == tab ? Ui.Ember : Ui.Grey, () => { if (k == tab && odds < 0) return; flow.Way = k > tab ? 1 : -1; Click(); OpenShop(k); });
                Ui.Icn(icons[i], tabs[i].targetGraphic.transform, C, new Vector2(0, 15), 42);
                Ui.Label(names[i], tabs[i].targetGraphic.transform, C, new Vector2(0, -20), new Vector2(150, 30), 22, Color.white);
            }
            var gift = Dot(tabs[ShopPower].targetGraphic.transform, new Vector2(1, 1), new Vector2(-8, -8), 26);
            var soul = Dot(tabs[ShopSouls].targetGraphic.transform, new Vector2(1, 1), new Vector2(-8, -8), 26);

            refreshWindow = () => { gift.SetActive(world.AnyKitFree); soul.SetActive(world.SoulFree); page(); };
            refreshWindow();
        }

        /// <summary>Красная точка: здесь есть что забрать бесплатно.</summary>
        static GameObject Dot(Transform parent, Vector2 anchor, Vector2 pos, float size)
        {
            var rim = Ui.Pic("circle", parent, anchor, pos, new Vector2(size, size), Ui.Ink);
            Ui.Pic("circle", rim.transform, C, Vector2.zero, new Vector2(size - 7, size - 7), Ui.Red);
            return rim.gameObject;
        }

        /// <summary>Наборы силы: по три размера на каждую характеристику. Малый раз в день бесплатный.</summary>
        System.Action PowerTab(Transform box)
        {
            int rows = 0;
            foreach (Stat s in Content.KitStats) if (world.KitOpen(s)) rows++;
            // Пока видов атаки мало, карточки выше: окно не пустует
            float w = 204, h = Mathf.Min(214, 736f / rows - 6);
            bool wide = h < 170; // в низкой карточке картинка стоит слева от числа, в высокой под ним
            var update = new List<System.Action>();
            float y = -106;
            int shown = 0;
            foreach (Stat stat in Content.KitStats)
            {
                Stat s = stat;
                if (!world.KitOpen(s)) continue;
                if (shown++ == 0) { Ribbon(box, Lang.T("Урон"), Ui.Blue, y); y -= 28 + h / 2; }
                else if (s == Stat.Hp) { y += h / 2 - 28; Ribbon(box, Lang.T("Здоровье"), MeshKit.Hex(0xD8404F), y); y -= 28 + h / 2; }
                for (int i = 0; i < Content.KitPrice.Length; i++)
                {
                    int size = i;
                    var card = Ui.Pic("panel", box, new Vector2(0.5f, 1), new Vector2(-210 + i * 210, y), new Vector2(w, h), Ui.Card, 1.9f).transform;
                    var sum = Ui.Label("", card, new Vector2(0.5f, 1), wide ? new Vector2(47, -46) : new Vector2(0, -20), new Vector2(wide ? 104 : w - 10, 34), 25, Color.white);
                    Transform pic = Goods(PackIcon(s) + (size + 1), card, new Vector2(0.5f, 1), wide ? new Vector2(-46, -48) : new Vector2(0, -38 - (h - 88) / 2), wide ? 92 : Mathf.Min(126, h - 84), GlowOf(s), 0);
                    var buy = Ui.Btn("kit " + s + " " + size, card, new Vector2(0.5f, 0), new Vector2(0, 27), new Vector2(w - 20, 42), Ui.Ember, () =>
                    {
                        string gain = Ui.Amount(s, world.KitAmount(s, size));
                        bool ok = world.BuyKit(s, size);
                        if (OnSound != null) OnSound(ok ? "buy" : "no");
                        if (ok) Praise(pic, gain, GlowOf(s));
                        Refresh();
                    });
                    var gem = Ui.Icn("crystal", buy.targetGraphic.transform, C, new Vector2(-30, 0), 32).gameObject;
                    var price = Ui.Label("", buy.targetGraphic.transform, C, Vector2.zero, new Vector2(w - 20, 38), 24, Color.white);
                    var dot = Dot(card, new Vector2(1, 1), new Vector2(-10, -10), 26);
                    update.Add(() =>
                    {
                        bool free = world.KitFree(s, size), can = free || world.Crystals >= Content.KitPrice[size];
                        sum.text = Ui.Amount(s, world.KitAmount(s, size));
                        price.text = free ? Lang.T("БЕСПЛАТНО") : Content.KitPrice[size].ToString();
                        price.fontSize = price.text.Length > 9 ? 21 : 24;
                        price.rectTransform.anchoredPosition = new Vector2(free ? 0 : 18, 0);
                        gem.SetActive(!free);
                        dot.SetActive(free);
                        buy.interactable = can;
                        Ui.SetFace(buy, free ? MeshKit.Hex(0x45B04F) : can ? Ui.Ember : Ui.Grey);
                    });
                }
                y -= h + 6;
            }
            Ui.Label(Lang.T("Малый набор раз в день бесплатный"), box, new Vector2(0.5f, 0), new Vector2(0, 109), new Vector2(636, 30), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            return () => { foreach (var u in update) u(); };
        }

        static readonly string[] ChestNames = { "Новобранец", "Ветеран", "Элита", "Чемпион" }, ChestIcons = { "gear_hoard", "chest_veteran", "chest_elite", "chest_champion" };

        /// <summary>Чьи шансы сейчас на вкладке «Герои»: номер сундука, -1 — сами сундуки.</summary>
        int oddsOf = -1;

        void ShowOdds(int kind)
        {
            oddsOf = kind;
            flow.Way = 1;
            OpenShop(ShopHeroes);
        }

        /// <summary>
        /// Два сундука во всю ширину: кто внутри видно по портретам, рядом кнопки на одного и на пятерых.
        /// Точные шансы на отдельной карточке, до покупки к ней ведёт кнопка на каждом сундуке: этого требуют App Store и Google Play.
        /// </summary>
        System.Action HeroTab(Transform box)
        {
            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0), left = new Vector2(0, 0.5f);
            const int kinds = 2;
            var buy = new Button[kinds * 2];
            var shut = new GameObject[kinds];
            var open = new GameObject[kinds];
            var pics = new Image[kinds];
            for (int k = 0; k < kinds; k++)
            {
                Chest kind = (Chest)k;
                int who = k;
                bool rich = kind == Chest.Elite;
                Color light = rich ? MeshKit.Hex(0xB48CFF) : MeshKit.Hex(0xFFC45A);
                var card = Ui.Pic("panel", box, top, new Vector2(0, -284 - k * 398), new Vector2(628, 386), rich ? MeshKit.Hex(0x463A78) : Ui.Card, 1.4f).transform;
                Ui.Pic("glow", card, new Vector2(0, 1), new Vector2(136, -140), new Vector2(330, 330), new Color(light.r, light.g, light.b, 0.34f));
                pics[k] = Ui.Icn(ChestIcons[k * 2], card, new Vector2(0, 1), new Vector2(136, -138), 236);
                Ui.Label(Lang.T(ChestNames)[k * 2], card, new Vector2(0, 1), new Vector2(358, -42), new Vector2(212, 48), 31, Color.white, TextAnchor.MiddleLeft);
                var look = Ui.Btn("odds " + k, card, new Vector2(1, 1), new Vector2(-84, -42), new Vector2(140, 56), Ui.Blue, () => { Click(); ShowOdds(who); }).targetGraphic.transform;
                Ui.Icn("lens", look, left, new Vector2(26, 0), 34);
                Ui.Label(Lang.T("Шансы"), look, C, new Vector2(16, 0), new Vector2(96, 46), 21, Color.white);
                Faces(card, kind);

                // Пока сундук закрыт, вместо кнопок видно, кто его откроет
                var wait = Ui.Pic("panel", card, low, new Vector2(0, 58), new Vector2(604, 92), Ui.Ink, 2f).transform;
                Ui.Icn("lock", wait, C, new Vector2(-190, 0), 52);
                Ui.Label(Lang.T("Откроется после ") + Content.Enemy(Content.EliteBoss).Of, wait, C, new Vector2(34, 0), new Vector2(420, 60), 25, Ui.Gold);
                shut[k] = wait.gameObject;
                Transform deals = Ui.Node("deals", card, low, new Vector2(0, 58), new Vector2(604, 92));
                open[k] = deals.gameObject;
                for (int m = 0; m < 2; m++)
                {
                    bool many = m == 1;
                    int cost = Content.ChestCost(kind, many), i = k * 2 + m;
                    string name = Lang.T(ChestNames)[i];
                    buy[i] = Ui.Btn("chest " + i, deals, C, new Vector2(m * 306 - 153, 0), new Vector2(296, 92), Ui.Ember, () => Unpack(new Parcel { Title = name, Rich = rich, Price = cost, Take = () => world.BuyChest(many, kind) }));
                    Transform face = buy[i].targetGraphic.transform;
                    Ui.Label(many ? Content.ChestMany + Lang.T(" героев") : Lang.T("1 герой"), face, C, new Vector2(-70, 0), new Vector2(148, 60), 26, Color.white);
                    Ui.Icn("crystal", face, C, new Vector2(38, 0), 44);
                    Ui.Label(cost.ToString(), face, C, new Vector2(98, 0), new Vector2(84, 60), 34, Color.white);
                    if (!many) continue;
                    var tag = Ui.Pic("panel", face, new Vector2(1, 1), new Vector2(-34, -2), new Vector2(82, 36), Ui.Red, 3f).transform;
                    Ui.Label("-" + Mathf.RoundToInt(100 - cost * 100f / (Content.ChestCost(kind, false) * Content.ChestMany)) + "%", tag, C, Vector2.zero, new Vector2(80, 32), 21, Color.white);
                }
            }
            Ui.Label(Lang.T("Копии прибавляют урон и зажигают звёзды.\nС VIP и новым кругом редкие герои чаще."), box, low, new Vector2(0, 121), new Vector2(630, 56), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            return () =>
            {
                for (int k = 0; k < kinds; k++)
                {
                    bool can = world.ChestOpen((Chest)k);
                    open[k].SetActive(can);
                    shut[k].SetActive(!can);
                    pics[k].color = can ? Color.white : new Color(0.45f, 0.45f, 0.55f, 1);
                }
                for (int i = 0; i < buy.Length; i++)
                {
                    bool can = world.Crystals >= Content.ChestCost((Chest)(i / 2), i % 2 == 1);
                    buy[i].interactable = can;
                    Ui.SetFace(buy[i], can ? Ui.Ember : Ui.Grey);
                }
            };
        }

        /// <summary>Портреты тех, кто может выйти из сундука, редкие впереди.</summary>
        void Faces(Transform card, Chest kind)
        {
            const float wide = 360;
            List<HeroDef> inside = Inside(kind);
            int ready = inside.Count;
            // Рядом с открытыми видно и тех, кого в этот же сундук приведёт следующий босс
            HeroDef next = null;
            if (kind != Chest.Elite) foreach (var h in Content.Heroes) if (next == null && !world.HeroOpen(h)) next = h;
            if (next != null)
            {
                foreach (var h in Content.Heroes) if (h.Boss == next.Boss) inside.Add(h);
                string after = Lang.T("Новые после ") + Content.Enemy(next.Boss).Of;
                Ui.Label(after, card, new Vector2(0, 1), new Vector2(430, -252), new Vector2(380, 34), Mathf.Min(21, Mathf.FloorToInt(21 * 356 / Ui.Wide(after, 21))), Ui.Cream);
            }
            int n = inside.Count, row = n <= 4 ? n : (n + 1) / 2;
            if (n == 0) return;
            float size = Mathf.Min(n <= 4 ? 96 : 74, wide / row - 8);
            for (int i = 0; i < n; i++)
            {
                int line = i / row, inLine = Mathf.Min(row, n - line * row), lines = (n + row - 1) / row;
                var at = new Vector2(430 + (i % row - (inLine - 1) * 0.5f) * (size + 8), (next == null ? -166 : -152) + ((lines - 1) * 0.5f - line) * (size + 8));
                bool shut = i >= ready;
                var mark = Ui.Pic("panel", card, new Vector2(0, 1), at, new Vector2(size, size), shut ? MeshKit.Hex(0x39465C) : Ui.RarityColor(inside[i].Rarity), 2.6f);
                var face = Ui.Icn("hero_" + inside[i].Id, mark.transform, C, Vector2.zero, size - 4);
                if (!shut) continue;
                face.color = Ui.Absent;
                Ui.Icn("lock", mark.transform, new Vector2(1, 0), new Vector2(-15, 16), 34);
            }
        }

        /// <summary>Кто сейчас может выйти: редкие впереди. Если сундук ещё закрыт, показываем тех, на кого стоит надеяться.</summary>
        List<HeroDef> Inside(Chest kind)
        {
            var list = new List<HeroDef>();
            for (int r = (int)Rarity.Epic; r >= 0; r--)
                foreach (var h in Content.Heroes)
                    if ((int)h.Rarity == r && (world.ChestOpen(kind) ? world.ChestChance(h, kind) > 0 : kind != Chest.Elite || h.Rarity >= Rarity.Rare)) list.Add(h);
            return list;
        }

        /// <summary>Шансы одного сундука: крупные портреты, под каждым процент. Героя можно рассмотреть до покупки.</summary>
        System.Action OddsTab(Transform box, int which)
        {
            var kind = (Chest)which;
            Vector2 top = new Vector2(0.5f, 1);
            Ribbon(box, Lang.T("Кто внутри, сундуки уровня ") + world.ChestLevel, kind == Chest.Elite ? MeshKit.Hex(0x6B52B8) : Ui.Blue, -112);
            var list = Inside(kind);
            if (world.ChestOpen(kind)) foreach (var h in Content.Heroes) if (!world.HeroOpen(h) && (kind != Chest.Elite || h.Rarity >= Rarity.Rare)) list.Add(h); // следом те, кого откроют боссы
            int n = list.Count, row = n > 9 ? 4 : 3;
            float w = (628 + 8f) / row - 8, h0 = row == 4 ? 210 : 226;
            for (int i = 0; i < n; i++)
            {
                HeroDef h = list[i];
                int line = i / row, inLine = Mathf.Min(row, n - line * row);
                bool open = world.HeroOpen(h);
                float chance = world.ChestChance(h, kind);
                Transform cell = Ui.Btn("look " + h.Id, box, top, new Vector2((i % row - (inLine - 1) * 0.5f) * (w + 8), -150 - h0 * 0.5f - line * (h0 + 8)), new Vector2(w, h0), open ? Ui.Card : Spent, () => OpenHero(h.Id, () => ShowOdds(which))).targetGraphic.transform;
                var mark = Ui.Pic("panel", cell, top, new Vector2(0, -66), new Vector2(112, 112), Ui.RarityColor(h.Rarity), 2.2f);
                Ui.Icn("hero_" + h.Id, mark.transform, C, Vector2.zero, 106).color = open ? Color.white : Ui.Absent;
                Ui.Label(h.Name, cell, top, new Vector2(0, -140), new Vector2(w - 8, 30), 21, Color.white);
                if (open && chance > 0) Ui.Label(Percent(Mathf.Round(chance * 1000) / 1000), cell, top, new Vector2(0, -174), new Vector2(w - 8, 40), 30, Ui.Gold);
                else
                {
                    // Кто откроет героя, видно по лицу босса: длинное имя в клетку не влезает
                    Ui.Label(Lang.T("После ").Trim(), cell, top, new Vector2(-30, -178), new Vector2(84, 34), 21, Ui.Cream);
                    Ui.Icn("boss_" + h.Boss, cell, top, new Vector2(42, -178), 58);
                }
            }
            var back = Ui.Btn("back", box, new Vector2(0.5f, 0), new Vector2(0, 136), new Vector2(300, 76), Ui.Blue, () => { flow.Way = -1; Click(); OpenShop(ShopHeroes); });
            Ui.Label(Lang.T("К сундукам"), back.targetGraphic.transform, C, Vector2.zero, new Vector2(280, 56), 26, Color.white);
            return () => { };
        }

        /// <summary>Наборы кристаллов: вместе с ними приходят очки VIP.</summary>
        System.Action CrystalTab(Transform box)
        {
            Vector2 top = new Vector2(0.5f, 1);
            var progress = Ui.Btn("progress", box, top, new Vector2(0, -128), new Vector2(620, 74), Ui.Ink, () => OpenVip(0));
            Ui.Icn("vip", progress.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(44, 1), 56);
            var points = Ui.Label("", progress.targetGraphic.transform, C, new Vector2(26, 0), new Vector2(520, 50), 24, Ui.Gold);
            for (int i = 0; i < Content.Packs.Length; i++)
            {
                PackDef p = Content.Packs[i];
                var card = Ui.Pic("panel", box, top, new Vector2(-210 + i % 3 * 210, -336 - i / 3 * 338), new Vector2(202, 322), Ui.Card, 1.7f).transform;
                Ui.Label(p.Crystals < 1000 ? p.Crystals.ToString() : p.Crystals / 1000 + (Lang.Slavic ? " " : ",") + (p.Crystals % 1000).ToString("000"), card, top, new Vector2(0, -36), new Vector2(180, 38), 31, Color.white);
                packPics[i] = Goods(p.Id.Replace("_", ""), card, top, new Vector2(0, -130), 166, MeshKit.Hex(0x49D6DE), 2 + i / 2);
                int gain = Purchases.Gain(p);
                if (gain >= 5)
                {
                    var tag = Ui.Pic("panel", card, new Vector2(0, 1), new Vector2(34, -4), new Vector2(82, 36), Ui.Red, 3f).transform;
                    tag.localRotation = Quaternion.Euler(0, 0, 8);
                    Ui.Label("+" + gain + "%", tag, C, Vector2.zero, new Vector2(80, 32), 22, Color.white);
                }
                var chip = Ui.Pic("panel", card, top, new Vector2(0, -222), new Vector2(146, 38), Ui.Ink, 3f).transform;
                Ui.Icn("vip", chip, new Vector2(0, 0.5f), new Vector2(24, 1), 34);
                Ui.Label("+" + p.Vip + " VIP", chip, C, new Vector2(18, 0), new Vector2(120, 32), 20, Ui.Gold);
                var pay = Ui.Btn("pay " + i, card, new Vector2(0.5f, 0), new Vector2(0, 46), new Vector2(178, 62), MeshKit.Hex(0x45B04F), () => { if (OnPack != null) OnPack(p); Refresh(); });
                Ui.Label(Purchases.Price(p), pay.targetGraphic.transform, C, Vector2.zero, new Vector2(174, 46), 26, Color.white);
            }
            Ui.Label(Lang.T("Процент показывает, на сколько больше кристаллов\nза те же деньги, чем в первом наборе"), box, new Vector2(0.5f, 0), new Vector2(0, Purchases.Test ? 152 : 126), new Vector2(620, 46), 18, Ui.Cream, TextAnchor.MiddleCenter, false);
            if (Purchases.Test) Ui.Label(Lang.T("Тестовый режим: деньги не списываются"), box, new Vector2(0.5f, 0), new Vector2(0, 109), new Vector2(620, 30), 18, Ui.Cream, TextAnchor.MiddleCenter, false);
            return () => points.text = "VIP " + world.Vip + Lang.T(", очков ") + VipProgress();
        }
    }
}
