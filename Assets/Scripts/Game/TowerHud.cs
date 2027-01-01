using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Башня боссов в интерфейсе: окно у двери, табличка этажа на вершине и выбор после победы.</summary>
    public partial class Hud
    {
        /// <summary>Подняться на следующий этаж и выйти к двери.</summary>
        public System.Action OnClimb, OnDescend;

        const float SureLasts = 2.5f;
        static readonly Color GoGreen = MeshKit.Hex(0x45B04F);

        RectTransform floorBox;
        Text floorNumber, floorTwist, floorGoText;
        Image floorIcon;
        Button floorGo;
        float sure;
        int floorTold = -1;

        // ---------- Слова ----------
        static string TwistName(Twist t) { return t == Twist.Fury ? Lang.T("Ярость") : t == Twist.Pack ? Lang.T("Стая") : t == Twist.Swift ? Lang.T("Спешка") : t == Twist.Thirst ? Lang.T("Жажда") : Lang.T("Дуэль"); }
        static string TwistIcon(Twist t) { return t == Twist.Fury ? "fire" : t == Twist.Pack ? "paw" : t == Twist.Swift ? "speed" : t == Twist.Thirst ? "heart" : "melee"; }
        static readonly Color TributeTone = MeshKit.Hex(0xB98A2E);
        static Color TwistColor(Twist t) { return t == Twist.Fury ? MeshKit.Hex(0xC2452C) : t == Twist.Pack ? MeshKit.Hex(0x9A6A2E) : t == Twist.Swift ? MeshKit.Hex(0x2F78B4) : t == Twist.Thirst ? MeshKit.Hex(0xA02F5C) : MeshKit.Hex(0x4F6078); }

        static string TwistHelp(FloorDef f)
        {
            switch (f.Twist)
            {
                case Twist.Fury: return Lang.T("Босс взбешён с первой секунды");
                case Twist.Pack: return Lang.T("Вместе с ним стая: ") + f.Helper.Name + " ×" + Content.PackSize;
                case Twist.Swift: return Lang.T("Ходит и бьёт быстрее на ") + Percent(Content.SwiftPace - 1);
                case Twist.Thirst: return Lang.T("Каждый удар по отряду лечит босса");
                default: return Lang.T("Честный бой без добавок");
            }
        }

        /// <summary>По силам ли этаж отряду, одним словом.</summary>
        string OddsWord(FloorDef f, out Color color)
        {
            float k = world.Odds(f);
            color = k >= 2 ? MeshKit.Hex(0x3C9A48) : k >= 0.9f ? MeshKit.Hex(0x5E8F36) : k >= 0.4f ? MeshKit.Hex(0xC07A22) : MeshKit.Hex(0xB23A33);
            return k >= 2 ? Lang.T("Легко") : k >= 0.9f ? Lang.T("По силам") : k >= 0.4f ? Lang.T("Опасно") : Lang.T("Рано");
        }

        static string OddsHelp(string word) { return word == Lang.T("Легко") ? Lang.T("отряд сильнее") : word == Lang.T("По силам") ? Lang.T("силы равны") : word == Lang.T("Опасно") ? Lang.T("не стой под ударами") : Lang.T("сначала стань сильнее"); }

        /// <summary>Крупные слова при подъёме: какой этаж и что на нём не так, как внизу.</summary>
        public void ShowFloor(FloorDef f) { sure = 0; Cue(Lang.T("Этаж ") + f.N, f.Boss.Name + ". " + TwistHelp(f), Ui.Gold, 0.6f); }

        // ---------- Табличка на вершине ----------
        /// <summary>Встаёт на место миникарты: наверху карта не нужна.</summary>
        void BuildFloorBox()
        {
            floorBox = Ui.Pic("hud_plate", safe, new Vector2(0, 1), new Vector2(98, -98), new Vector2(172, 172), Color.white, 1.6f).rectTransform;
            Transform inner = Ui.Pic("panel", floorBox, C, Vector2.zero, new Vector2(160, 160), Ui.Panel, 2f).transform;
            Vector2 top = new Vector2(0.5f, 1);
            Ui.Icn("tower", inner, top, new Vector2(-46, -36), 66);
            Ui.Label(Lang.T("Этаж"), inner, top, new Vector2(28, -20), new Vector2(90, 26), 19, Ui.Cream);
            floorNumber = Ui.Label("", inner, top, new Vector2(28, -52), new Vector2(90, 48), 42, Ui.Gold);
            floorIcon = Ui.Icn("melee", inner, top, new Vector2(-62, -86), 27);
            floorTwist = Ui.Label("", inner, top, new Vector2(15, -86), new Vector2(124, 28), 21, Color.white);
            floorGo = Ui.Btn("floor out", inner, new Vector2(0.5f, 0), new Vector2(0, 31), new Vector2(148, 50), Ui.Red, FloorOut);
            floorGoText = Ui.Label("", floorGo.targetGraphic.transform, C, Vector2.zero, new Vector2(144, 44), 23, Color.white);
            floorBox.gameObject.SetActive(false);
        }

        void FloorOut()
        {
            if (world.Dead) return;
            if (world.FloorWon) { OpenTower(); return; }
            Click();
            if (sure > 0) { sure = 0; if (OnDescend != null) OnDescend(); return; }
            sure = SureLasts; // первое нажатие только переспрашивает: попытка пропадёт
        }

        void TickFloorBox(float dt)
        {
            bool up = world.InTower;
            if (floorBox.gameObject.activeSelf != up)
            {
                floorBox.gameObject.SetActive(up);
                Map.Shown = !up;
                questBox.gameObject.SetActive(!up);
            }
            if (!up) return;
            sure = Mathf.Max(0, sure - dt);
            FloorDef f = world.Climbing;
            int now = f.N * 4 + (world.FloorWon ? 2 : sure > 0 ? 1 : 0);
            if (floorTold == now) return;
            floorTold = now;
            floorNumber.text = f.N.ToString();
            Ui.Size(floorNumber, f.N > 99 ? 32 : 42);
            floorTwist.text = TwistName(f.Twist);
            floorIcon.sprite = Ui.Icon(TwistIcon(f.Twist));
            floorGoText.text = world.FloorWon ? Lang.T("Дальше") : sure > 0 ? Lang.T("Точно?") : Lang.T("Сдаться");
            Ui.SetFace(floorGo, world.FloorWon ? GoGreen : sure > 0 ? Ui.Ember : Ui.Grey);
        }

        // ---------- Окно ----------
        public void OpenTower()
        {
            bool up = world.InTower;
            Transform box = Open(Lang.T("Башня боссов"), 942, "tower_open");
            Opened = "tower";
            Vector2 top = new Vector2(0.5f, 1), left = new Vector2(0, 0.5f), low = new Vector2(0.5f, 0);
            Ui.Icn("crystal", box, new Vector2(0, 1), new Vector2(38, -44), 42);
            var purse = Ui.Label("", box, new Vector2(0, 1), new Vector2(118, -44), new Vector2(110, 44), 28, Color.white, TextAnchor.MiddleLeft);
            FloorDef f = world.NextFloor;

            // Слева сама башня: снизу пройденное, на свету следующий этаж. Места окон те же, что в art/towerwall.py
            const float step = 109, side = -238, sill = 15;
            int first = Mathf.Max(1, f.N - 1);
            Ui.Icn("tower_wall", box, top, new Vector2(side, -391), 606).rectTransform.sizeDelta = new Vector2(172, 606);
            for (int i = 0; i < 5; i++)
            {
                FloorDef at = Content.Floor(first + i);
                bool done = at.N <= world.Floor, here = at.N == f.N, strange = world.TimesBeaten(at.Boss.Id) == 0;
                float y = -391 + (i - 2) * step; // счёт снизу вверх
                if (here) { Ui.Icn("glow", box, top, new Vector2(side + sill, y), 176).color = new Color(1, 0.74f, 0.25f, 0.85f); Ui.Icn("ring", box, top, new Vector2(side + sill, y), 112).color = Ui.Gold; }
                Image face = Ui.Icn("lord_" + at.Boss.Id, box, top, new Vector2(side + sill, y), here ? 96 : 84);
                face.color = strange ? Ui.Absent : done ? new Color(0.55f, 0.62f, 0.58f, 1) : here ? Color.white : new Color(0.80f, 0.80f, 0.88f, 1);
                // Вымпел цвета земли: номер этажа и что на нём не так
                Image flag = Ui.Icn("tower_flag", box, top, new Vector2(side - 60, y - 1), 90);
                flag.rectTransform.sizeDelta = new Vector2(44, 94);
                flag.color = here ? MeshKit.Hex(0xD8453C) : done ? MeshKit.Shade(landTones[at.Boss.Land], 0.7f) : landTones[at.Boss.Land];
                Ui.Label(at.N.ToString(), flag.transform, C, new Vector2(0, 23), new Vector2(44, 34), at.N > 99 ? 19 : at.N > 9 ? 25 : 28, here ? Ui.Gold : Color.white);
                Ui.Icn(done ? "check" : strange ? "lock" : TwistIcon(at.Twist), flag.transform, C, new Vector2(0, -8), 32);
                if (!done && at.N % Content.TowerTier == 0) Ui.Icn("gear_hoard", box, top, new Vector2(side + sill + 42, y - 32), 44);
            }

            // Справа следующий этаж: кто, чем отличается, чем бить и что дадут
            const float cardAt = 84;
            Color tone_ = landTones[f.Boss.Land];
            Transform card = Ui.Lux(box, top, new Vector2(cardAt, -391), new Vector2(466, 606), 1.7f, tone_);
            FloorView(card, f.Boss.Land);
            Image big = Ui.Icn("boss_" + f.Boss.Id, card, new Vector2(0, 1), new Vector2(96, -97), 166);
            Transform plate = big.transform;
            if (world.FloorLocked) { big.color = Ui.Absent; Ui.Icn("lock", plate, C, Vector2.zero, 74); }
            Ui.Label(Lang.T("Этаж ") + f.N, card, new Vector2(0, 1), new Vector2(318, -32), new Vector2(270, 34), 24, Ui.Cream, TextAnchor.MiddleLeft);
            Ui.Label(f.Boss.Name, card, new Vector2(0, 1), new Vector2(318, -68), new Vector2(270, 46), Mathf.Min(38, Mathf.FloorToInt(400f / f.Boss.Name.Length)), Color.white, TextAnchor.MiddleLeft);
            Transform twist = Ui.Pic("kit_tint", card, new Vector2(0, 1), new Vector2(301, -109), new Vector2(236, 42), TwistColor(f.Twist), 2.6f).transform;
            Ui.Icn(TwistIcon(f.Twist), twist, left, new Vector2(26, 0), 34);
            Ui.Label(TwistName(f.Twist), twist, C, new Vector2(18, 0), new Vector2(190, 36), 22, Color.white);
            Ui.Label(TwistHelp(f), card, new Vector2(0, 1), new Vector2(318, -153), new Vector2(272, 52), 21, Ui.Cream, TextAnchor.MiddleLeft, false);

            FloorFact(card, -118, -210, "heart", Lang.T("Здоровье"), Ui.Num(f.Hp), Color.white);
            FloorFact(card, 118, -210, Ui.TypeIcon(f.Boss.Hits), Lang.T("Удар"), Ui.Num(f.Damage), Color.white);
            var weak = new List<DamageType>();
            var tough = new List<DamageType>();
            for (int t = 0; t < 3; t++) { float k = f.Boss.Versus((DamageType)t); if (k > 1.05f) weak.Add((DamageType)t); else if (k < 0.95f) tough.Add((DamageType)t); }
            if (weak.Count + tough.Count == 0)
            {
                Transform any = Ui.Pic("kit_well", card, top, new Vector2(0, -262), new Vector2(446, 46), Color.white, 2.4f).transform;
                Ui.Label(Lang.T("Любое оружие берёт одинаково"), any, C, Vector2.zero, new Vector2(430, 40), 19, Ui.Cream, TextAnchor.MiddleCenter, false);
            }
            Kinds(card, tough.Count > 0 ? -118 : 0, weak, Lang.T("Слабость"), Ui.Green);
            Kinds(card, weak.Count > 0 ? 118 : 0, tough, Lang.T("Не берёт"), MeshKit.Hex(0xFFB3A6));

            Transform odds = Ui.Pic("kit_tint", card, top, new Vector2(0, -318), new Vector2(442, 48), Color.white, 2.4f).transform;
            var oddsBack = odds.GetComponent<Image>();
            var oddsText = Ui.Label("", odds, C, Vector2.zero, new Vector2(430, 40), 23, Color.white);

            Ui.Label(Lang.T("Награда за этаж"), card, top, new Vector2(0, -368), new Vector2(430, 32), 21, Ui.Gold);
            int all = 3 + (f.Gear || f.Hero ? 1 : 0);
            float wide = all == 4 ? 108 : 144;
            for (int i = 0; i < all; i++)
            {
                Transform chip = Ui.Pic(i == 3 ? "cell_2" : "kit_well", card, top, new Vector2((i - (all - 1) * 0.5f) * (wide + 5), -446), new Vector2(wide, 110), Color.white, 2f).transform;
                string icon = i == 0 ? "crystal" : i == 1 ? "soul" : i == 2 ? Ui.StatIcon(Stat.Hp) : f.Gear ? "gear_hoard" : "chest";
                string text = i == 0 ? "+" + f.Crystals : i == 1 ? "+" + f.Souls : i == 2 ? "+" + Ui.Num(f.Amount) : f.Gear ? Lang.T("Вещь") : Lang.T("Герой");
                Ui.Icn(icon, chip, C, new Vector2(0, 15), i == 3 ? 70 : 62);
                Ui.Label(text, chip, C, new Vector2(0, -35), new Vector2(wide - 4, 30), 24, i == 0 ? MeshKit.Hex(0x7DEBEE) : i == 1 ? SoulInk : i == 2 ? Ui.Green : Color.white);
            }
            int rich = (f.N + Content.TowerTier - 1) / Content.TowerTier * Content.TowerTier;
            Ui.Label(rich == f.N ? Lang.T("Крупная награда: каждый третий этаж") : Lang.T("Крупная награда на этаже ") + rich, card, low, new Vector2(0, 60), new Vector2(440, 26), 17, Ui.Cream, TextAnchor.MiddleCenter, false);
            Ui.Label(Lang.T("Пройдено этажей: ") + world.Floor, card, low, new Vector2(0, 28), new Vector2(440, 30), 20, Color.white);

            // Дань: за пройденные этажи башня платит каждый день. Наверху на её месте выход
            Transform row = Ui.Lux(box, low, new Vector2(0, 194), new Vector2(636, 84), 1.9f, TributeTone);
            Ui.Icn(up ? "tower" : "daily", row, left, new Vector2(48, 0), 74);
            var rowHead = Ui.Label(up ? Lang.T("Этаж ") + world.Climbing.N + Lang.T(" пройден") : Lang.T("Дань башни"), row, left, new Vector2(258, 17), new Vector2(320, 34), 24, Ui.Gold, TextAnchor.MiddleLeft);
            rowHead.rectTransform.sizeDelta = new Vector2(330, 34);
            var rowText = Ui.Label("", row, left, new Vector2(258, -16), new Vector2(330, 40), 17, Ui.Cream, TextAnchor.MiddleLeft, false);
            var daily = Ui.Node("daily pay", row, left, new Vector2(258, -17), new Vector2(330, 36));
            Ui.Label(Lang.T("Каждый день"), daily, left, new Vector2(72, 0), new Vector2(152, 30), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            Ui.Icn("crystal", daily, left, new Vector2(166, 1), 32);
            var dailyGems = Ui.Label("", daily, left, new Vector2(210, 0), new Vector2(50, 32), 22, MeshKit.Hex(0x7DEBEE), TextAnchor.MiddleLeft);
            Ui.Icn("soul", daily, left, new Vector2(248, 1), 32);
            var dailySouls = Ui.Label("", daily, left, new Vector2(292, 0), new Vector2(50, 32), 22, SoulInk, TextAnchor.MiddleLeft);
            var take = Ui.Btn(up ? "leave" : "tribute", row, new Vector2(1, 0.5f), new Vector2(-98, 0), new Vector2(176, 62), up ? Ui.Blue : GoGreen, () =>
            {
                if (world.InTower) { Close(); if (OnDescend != null) OnDescend(); return; }
                if (!world.TakeTribute() && OnSound != null) OnSound("no");
                Refresh();
            });
            var takeText = Ui.Label("", take.targetGraphic.transform, C, Vector2.zero, new Vector2(170, 50), 26, Color.white);

            Ui.Label(Lang.T("Попытки"), box, low, new Vector2(-116, 130), new Vector2(140, 34), 21, Ui.Cream, TextAnchor.MiddleRight);
            var pips = new Image[Content.TowerTries + Content.TowerExtra];
            for (int i = 0; i < pips.Length; i++) pips[i] = Ui.Pic("circle", box, low, new Vector2(-22 + i * 34, 130), new Vector2(26, 26), Ui.Gold);
            var go = Ui.Btn("climb", box, low, new Vector2(0, 62), new Vector2(560, 92), GoGreen, () =>
            {
                if (world.CanClimb) { Close(); if (OnClimb != null) OnClimb(); return; }
                bool sold = !world.FloorLocked && world.TriesLeft <= 0 && world.BuyTry();
                if (OnSound != null) OnSound(sold ? "buy" : "no");
                Refresh();
            });
            Transform gf = go.targetGraphic.transform;
            var goText = Ui.Label("", gf, C, Vector2.zero, new Vector2(540, 70), 32, Color.white);
            var goGem = Ui.Icn("crystal", gf, C, new Vector2(118, 0), 46);
            var goPrice = Ui.Label("", gf, C, new Vector2(174, 0), new Vector2(70, 60), 32, Color.white);

            refreshWindow = () =>
            {
                purse.text = Ui.Num(world.Crystals);
                Color tone;
                string word = OddsWord(f, out tone);
                oddsBack.color = tone;
                oddsText.text = word + ": " + OddsHelp(word);
                if (up) { rowText.text = Lang.T("Награда уже у тебя"); takeText.text = Lang.T("Выйти"); }
                else
                {
                    bool any = world.Floor > 0;
                    dailyGems.text = "+" + Content.TributeCrystals(world.Floor);
                    dailySouls.text = "+" + Content.TributeSouls(world.Floor);
                    rowText.text = any ? "" : Lang.T("Пройди первый этаж, и башня\nначнёт платить каждый день");
                    takeText.text = world.TributeReady ? Lang.T("Забрать") : any ? Lang.T("Завтра") : Lang.T("Закрыто");
                    take.interactable = world.TributeReady;
                    Ui.SetFace(take, world.TributeReady ? GoGreen : Ui.Grey);
                }
                daily.gameObject.SetActive(!up && world.Floor > 0);
                int left_ = world.TriesLeft;
                for (int i = 0; i < pips.Length; i++)
                {
                    pips[i].gameObject.SetActive(i < Mathf.Max(Content.TowerTries, left_));
                    pips[i].color = i < left_ ? Ui.Gold : Ui.Ink;
                }
                bool shut = world.FloorLocked, sale = !shut && left_ <= 0 && world.TriesForSale > 0, poor = world.Crystals < Content.TowerTryPrice;
                goText.text = shut ? Lang.T("Сначала победи ") + f.Boss.Of + Lang.T(" на карте") : sale ? Lang.T("Ещё попытка") : left_ <= 0 ? Lang.T("Приходи завтра") : Lang.T("Подняться на этаж ") + f.N;
                Ui.Size(goText, shut ? Mathf.Min(27, Mathf.FloorToInt(900f / goText.text.Length)) : 32);
                goText.rectTransform.anchoredPosition = new Vector2(sale ? -58 : 0, 0);
                goGem.gameObject.SetActive(sale);
                goPrice.text = sale ? Content.TowerTryPrice.ToString() : "";
                goPrice.color = poor ? MeshKit.Hex(0xFFB3A6) : Color.white;
                Ui.SetFace(go, world.CanClimb ? GoGreen : sale && !poor ? Ui.Ember : Ui.Grey);
            };
            refreshWindow();
        }

        /// <summary>Верх карточки этажа: вид земли, откуда пришёл босс. Картину потом убирает TickStats.</summary>
        void FloorView(Transform card, int land)
        {
            var size = new Vector2(450, 176);
            photoIdle = 0;
            RawImage view = Minimap.Layer(card, Postcard.Photo(land), size);
            view.rectTransform.anchoredPosition = new Vector2(0, 207);
            float part = size.y / size.x * Postcard.Shape;
            view.uvRect = new Rect(0, 1 - 0.14f - part, 1, part);
            view.color = new Color(0.50f, 0.52f, 0.62f, 1); // поверх неё белые буквы
            Ui.Pic("kit_hem", card, C, new Vector2(0, 207), size + new Vector2(8, 8), Color.white, 1.9f);
        }

        static void FloorFact(Transform card, float x, float y, string icon, string what, string value, Color tone)
        {
            Transform chip = Ui.Pic("kit_well", card, new Vector2(0.5f, 1), new Vector2(x, y), new Vector2(210, 46), Color.white, 2.4f).transform;
            Ui.Icn(icon, chip, new Vector2(0, 0.5f), new Vector2(26, 0), 36);
            Ui.Tiny(Ui.Label(what, chip, new Vector2(0, 0.5f), new Vector2(98, 0), new Vector2(98, 36), 18, Ui.Cream, TextAnchor.MiddleLeft, false), 18);
            Ui.Label(value, chip, new Vector2(1, 0.5f), new Vector2(-52, 0), new Vector2(90, 40), 24, tone, TextAnchor.MiddleRight);
        }

        static void Kinds(Transform card, float x, List<DamageType> types, string what, Color tone)
        {
            if (types.Count == 0) return;
            Transform chip = Ui.Pic("kit_well", card, new Vector2(0.5f, 1), new Vector2(x, -262), new Vector2(210, 46), Color.white, 2.4f).transform;
            Ui.Label(what, chip, new Vector2(0, 0.5f), new Vector2(66, 0), new Vector2(110, 40), 19, tone, TextAnchor.MiddleLeft);
            for (int i = 0; i < types.Count; i++) Ui.Icn(Ui.TypeIcon(types[i]), chip, new Vector2(1, 0.5f), new Vector2(-28 - i * 40, 0), 38);
        }

        /// <summary>Низ окна победы на этаже: что ждёт выше, подняться или выйти.</summary>
        void NextStep(Transform box)
        {
            Vector2 low = new Vector2(0.5f, 0);
            FloorDef f = world.NextFloor;
            bool may = world.CanClimb;
            Transform row = Ui.Pic("kit_well", box, low, new Vector2(0, 140), new Vector2(624, 62), Color.white, 2.2f).transform;
            Color tone;
            string word = OddsWord(f, out tone);
            Ui.Icn("boss_" + f.Boss.Id, row, new Vector2(0, 0.5f), new Vector2(40, 0), 58).color = world.FloorLocked ? new Color(0, 0, 0, 0.75f) : Color.white;
            string next = world.FloorLocked ? Lang.T("Выше ") + f.Boss.Name + Lang.T(": сначала победа на карте") : Lang.T("Выше ") + f.Boss.Name + ", " + TwistName(f.Twist).ToLowerInvariant();
            Ui.Label(next, row, new Vector2(0, 0.5f), new Vector2(world.FloorLocked ? 346 : 266, 0), new Vector2(world.FloorLocked ? 540 : 380, 50), 20, Color.white, TextAnchor.MiddleLeft, false);
            if (!world.FloorLocked)
            {
                Transform chip = Ui.Pic("panel", row, new Vector2(1, 0.5f), new Vector2(-84, 0), new Vector2(146, 44), tone, 2.6f).transform;
                Ui.Label(word, chip, C, Vector2.zero, new Vector2(140, 40), 22, Color.white);
            }
            var out_ = Ui.Btn("leave", box, low, new Vector2(may ? -196 : 0, 58), new Vector2(may ? 220 : 360, 80), Ui.Blue, () => { Close(); if (OnDescend != null) OnDescend(); });
            Ui.Label(Lang.T("Выйти"), out_.targetGraphic.transform, C, Vector2.zero, new Vector2(210, 60), 30, Color.white);
            if (!may) return;
            var go = Ui.Btn("climb", box, low, new Vector2(118, 58), new Vector2(388, 80), GoGreen, () => { Close(); if (OnClimb != null) OnClimb(); });
            Ui.Label(Lang.T("На этаж ") + f.N, go.targetGraphic.transform, C, new Vector2(18, 0), new Vector2(300, 60), 32, Color.white);
            Ui.Icn("up", go.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(46, 2), 44);
        }
    }
}
