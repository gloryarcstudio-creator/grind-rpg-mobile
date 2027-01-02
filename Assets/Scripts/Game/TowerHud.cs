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
        /// <summary>Высота карточки снизу, высота картинки башни и сколько этажей на ней видно.</summary>
        const float TowerSheet = 640, WallHigh = 606;
        const int WallFloors = 5;
        bool towerOpen;
        /// <summary>Какой этаж сейчас рассматривают.</summary>
        int floorSeen;

        /// <summary>Башня на весь экран: слева её этажи, на помосте тот, кто ждёт на выбранном, внизу награда и подъём.</summary>
        public void OpenTower()
        {
            bool up = world.InTower;
            Close();
            if (OnSound != null) OnSound("tower_open");
            Stick.Release();
            HideToast();
            towerOpen = true;
            FloorDef next = world.NextFloor;
            floorSeen = next.N;

            RectTransform area = Sheet("tower window", out window);
            Opened = "tower";
            Stage(true, TowerSheet + 20, 176);

            var turn = Ui.Fill("turntable", area);
            turn.offsetMin = new Vector2(0, TowerSheet);
            turn.gameObject.AddComponent<Image>().color = Color.clear;
            var table = turn.gameObject.AddComponent<Turntable>();
            table.Podium = Podium;
            table.Canvas = canvas;

            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0), left = new Vector2(0, 0.5f), corner = Vector2.zero;

            // Башня растёт из карточки: снизу пройденное, выше то, что ждёт. Места окон те же, что в art/towerwall.py
            const float step = 109, sill = 15;
            float tall = Screen.height / canvas.scaleFactor * (Screen.height > 0 ? Screen.safeArea.height / Screen.height : 1);
            float size = Mathf.Clamp((tall - TowerSheet - 128) / WallHigh, 0.78f, 1.14f);
            RectTransform wall = Ui.Node("wall", area, corner, new Vector2(12 + 86 * size, TowerSheet - 14 + WallHigh * 0.5f * size), new Vector2(172, WallHigh));
            wall.localScale = Vector3.one * size;
            Ui.Icn("tower_wall", wall, C, Vector2.zero, WallHigh).rectTransform.sizeDelta = new Vector2(172, WallHigh);
            int first = Mathf.Max(1, next.N - 1);
            var picks = new Image[WallFloors];
            for (int i = 0; i < WallFloors; i++)
            {
                FloorDef at = Content.Floor(first + i);
                bool done = at.N <= world.Floor, here = at.N == next.N, strange = world.TimesBeaten(at.Boss.Id) == 0;
                float y = (i - 2) * step; // счёт снизу вверх
                if (here) Ui.Icn("glow", wall, C, new Vector2(sill, y), 176).color = new Color(1, 0.74f, 0.25f, 0.85f);
                picks[i] = Ui.Icn("ring", wall, C, new Vector2(sill, y), 112);
                picks[i].color = Ui.Gold;
                int n = at.N;
                Button hole = Ui.Btn("floor " + n, wall, C, new Vector2(sill, y), new Vector2(104, 104), Color.clear, () => { if (floorSeen == n) { Podium.Strike(true); return; } floorSeen = n; Click(); refreshWindow(); });
                hole.GetComponent<Image>().color = Color.clear;
                hole.targetGraphic.color = Color.clear;
                Image face = Ui.Icn("lord_" + at.Boss.Id, hole.targetGraphic.transform, C, Vector2.zero, here ? 96 : 88);
                face.color = strange ? Ui.Absent : done ? new Color(0.60f, 0.66f, 0.62f, 1) : Color.white;
                // Вымпел цвета земли: номер этажа и что на нём не так
                Image flag = Ui.Icn("tower_flag", wall, C, new Vector2(-60, y - 1), 90);
                flag.rectTransform.sizeDelta = new Vector2(44, 94);
                flag.color = here ? MeshKit.Hex(0xD8453C) : done ? MeshKit.Shade(landTones[at.Boss.Land], 0.7f) : landTones[at.Boss.Land];
                Ui.Label(at.N.ToString(), flag.transform, C, new Vector2(0, 23), new Vector2(44, 34), at.N > 99 ? 19 : at.N > 9 ? 25 : 28, here ? Ui.Gold : Color.white);
                Ui.Icn(done ? "check" : strange ? "lock" : TwistIcon(at.Twist), flag.transform, C, new Vector2(0, -8), 32);
                if (!done && at.N % Content.TowerTier == 0) Ui.Icn("gear_hoard", wall, C, new Vector2(sill + 42, y - 32), 46);
            }

            Ui.Label(Lang.T("Башня боссов"), area, top, new Vector2(0, -58), new Vector2(420, 70), 46, Color.white);
            Ui.Label(Lang.T("Пройдено этажей: ") + world.Floor, area, top, new Vector2(0, -104), new Vector2(500, 34), 23, Ui.Gold);
            var plate = Ui.Pic("hud_pill", area, new Vector2(0, 1), new Vector2(84, -56), new Vector2(140, 52), Color.white, 96f / 52).transform;
            Ui.Icn("crystal", plate, left, new Vector2(28, 0), 38);
            var purse = Ui.Label("", plate, left, new Vector2(92, 0), new Vector2(86, 44), 26, Color.white, TextAnchor.MiddleLeft);
            var x = Ui.Btn("close", area, new Vector2(1, 1), new Vector2(-54, -56), new Vector2(68, 68), Ui.Red, () => { Click(); Close(); });
            Ui.Icn("close", x.targetGraphic.transform, C, Vector2.zero, 44);

            Image rim;
            Transform box = Ui.Window(area, low, new Vector2(0, TowerSheet * 0.5f - 4), new Vector2(700, TowerSheet), out rim, false);
            rim.raycastTarget = true;
            RectTransform about = null;
            int told = 0;

            // Дань: за пройденные этажи башня платит каждый день. Наверху на её месте выход
            Transform row = Ui.Lux(box, low, new Vector2(0, 210), new Vector2(660, 90), 1.9f, TributeTone);
            Ui.Icn(up ? "tower" : "daily", row, left, new Vector2(50, 0), 78);
            Ui.Label(up ? Lang.T("Этаж ") + world.Climbing.N + Lang.T(" пройден") : Lang.T("Дань башни"), row, left, new Vector2(268, up || world.Floor > 0 ? 20 : 26), new Vector2(330, 34), 24, Ui.Gold, TextAnchor.MiddleLeft);
            var rowText = Ui.Label("", row, left, new Vector2(268, up ? -18 : -14), new Vector2(330, 48), 18, Ui.Cream, TextAnchor.MiddleLeft, false);
            var daily = Ui.Node("daily pay", row, left, new Vector2(268, -18), new Vector2(330, 36));
            Ui.Label(Lang.T("Каждый день"), daily, left, new Vector2(77, 0), new Vector2(152, 30), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            Ui.Icn("crystal", daily, left, new Vector2(166, 1), 32);
            var dailyGems = Ui.Label("", daily, left, new Vector2(210, 0), new Vector2(50, 32), 22, MeshKit.Hex(0x7DEBEE), TextAnchor.MiddleLeft);
            Ui.Icn("soul", daily, left, new Vector2(248, 1), 32);
            var dailySouls = Ui.Label("", daily, left, new Vector2(292, 0), new Vector2(50, 32), 22, SoulInk, TextAnchor.MiddleLeft);
            var take = Ui.Btn(up ? "leave" : "tribute", row, new Vector2(1, 0.5f), new Vector2(-102, 0), new Vector2(184, 66), up ? Ui.Blue : GoGreen, () =>
            {
                if (world.InTower) { Close(); if (OnDescend != null) OnDescend(); return; }
                if (!world.TakeTribute() && OnSound != null) OnSound("no");
                Refresh();
            });
            var takeText = Ui.Label("", take.targetGraphic.transform, C, Vector2.zero, new Vector2(176, 50), 26, Color.white);

            Ui.Label(Lang.T("Попытки"), box, low, new Vector2(-116, 142), new Vector2(140, 34), 21, Ui.Cream, TextAnchor.MiddleRight);
            var pips = new Image[Content.TowerTries + Content.TowerExtra];
            for (int i = 0; i < pips.Length; i++) pips[i] = Ui.Pic("circle", box, low, new Vector2(-22 + i * 34, 142), new Vector2(26, 26), Ui.Gold);
            var go = Ui.Btn("climb", box, low, new Vector2(0, 74), new Vector2(560, 92), GoGreen, () =>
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
                if (told != floorSeen)
                {
                    told = floorSeen;
                    FloorDef f = Content.Floor(floorSeen);
                    for (int i = 0; i < WallFloors; i++) picks[i].gameObject.SetActive(first + i == floorSeen);
                    Podium.ShowLord(f.Boss, world.TimesBeaten(f.Boss.Id) > 0, Color.Lerp(landTones[f.Boss.Land], Color.white, 0.25f));
                    if (about != null) Object.Destroy(about.gameObject);
                    about = Ui.Node("about", box, top, Vector2.zero, Vector2.zero);
                    FloorCard(about, f);
                }
                purse.text = Ui.Num(world.Crystals);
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
                goText.text = shut ? Lang.T("Сначала победи ") + next.Boss.Of + Lang.T(" на карте") : sale ? Lang.T("Ещё попытка") : left_ <= 0 ? Lang.T("Приходи завтра") : Lang.T("Подняться на этаж ") + next.N;
                Ui.Size(goText, shut ? Mathf.Min(27, Mathf.FloorToInt(900f / goText.text.Length)) : 32);
                goText.rectTransform.anchoredPosition = new Vector2(sale ? -58 : 0, 0);
                goGem.gameObject.SetActive(sale);
                goPrice.text = sale ? Content.TowerTryPrice.ToString() : "";
                goPrice.color = poor ? MeshKit.Hex(0xFFB3A6) : Color.white;
                Ui.SetFace(go, world.CanClimb ? GoGreen : sale && !poor ? Ui.Ember : Ui.Grey);
            };
            refreshWindow();
        }

        void CloseTower()
        {
            towerOpen = false;
            Stage(false, 0, 0);
        }

        /// <summary>Всё об одном этаже: кто ждёт и чем отличается, его сила, чем его бить, по силам ли он и что дадут. Отсчёт от верхнего края карточки.</summary>
        void FloorCard(Transform box, FloorDef f)
        {
            Vector2 side = new Vector2(0, 0.5f), right = new Vector2(1, 0.5f);
            bool done = f.N <= world.Floor;
            Transform head = Ui.Lux(box, C, new Vector2(0, -84), new Vector2(660, 124), 1.7f, landTones[f.Boss.Land]);
            Ui.Label(Lang.T("Этаж ") + f.N, head, side, new Vector2(156, 34), new Vector2(264, 34), 25, Ui.Gold, TextAnchor.MiddleLeft);
            Ui.Label(f.Boss.Name, head, side, new Vector2(184, -12), new Vector2(320, 56), Mathf.Min(44, Mathf.FloorToInt(480f / f.Boss.Name.Length)), Color.white, TextAnchor.MiddleLeft);
            Transform twist = Ui.Pic("kit_tint", head, right, new Vector2(-158, 30), new Vector2(284, 46), TwistColor(f.Twist), 2.6f).transform;
            Ui.Icn(TwistIcon(f.Twist), twist, side, new Vector2(30, 0), 38);
            Ui.Label(TwistName(f.Twist), twist, C, new Vector2(18, 0), new Vector2(230, 40), 24, Color.white);
            Ui.Label(TwistHelp(f), head, right, new Vector2(-158, -26), new Vector2(284, 56), 19, Ui.Cream, TextAnchor.MiddleCenter, false);

            FloorFact(box, -222, -174, "heart", Lang.T("Здоровье"), Ui.Num(f.Hp), Color.white);
            FloorFact(box, 0, -174, Ui.TypeIcon(f.Boss.Hits), Lang.T("Удар"), Ui.Num(f.Damage), Color.white);
            Kinds(box, 222, -174, f.Boss);

            Color tone;
            string word = OddsWord(f, out tone);
            Transform odds = Ui.Pic("kit_tint", box, C, new Vector2(0, -228), new Vector2(660, 48), done ? MeshKit.Hex(0x4E6B58) : tone, 2.4f).transform;
            Ui.Label(done ? Lang.T("Этаж уже пройден") : word + ": " + OddsHelp(word), odds, C, Vector2.zero, new Vector2(640, 40), 23, Color.white);

            int rich = (f.N + Content.TowerTier - 1) / Content.TowerTier * Content.TowerTier;
            Ui.Label(Lang.T("Награда за этаж"), box, C, new Vector2(-190, -274), new Vector2(270, 32), 21, Ui.Gold, TextAnchor.MiddleLeft);
            Ui.Label(rich == f.N ? Lang.T("Крупная награда!") : Lang.T("Крупная награда на этаже ") + rich, box, C, new Vector2(136, -274), new Vector2(380, 30), 18, Ui.Cream, TextAnchor.MiddleRight, false);
            int all = 3 + (f.Gear || f.Hero ? 1 : 0);
            float wide = (660 - (all - 1) * 8f) / all;
            for (int i = 0; i < all; i++)
            {
                Transform chip = Ui.Pic(i == 3 ? "cell_2" : "kit_well", box, C, new Vector2((i - (all - 1) * 0.5f) * (wide + 8), -331), new Vector2(wide, 74), Color.white, 2f).transform;
                string icon = i == 0 ? "crystal" : i == 1 ? "soul" : i == 2 ? Ui.StatIcon(Stat.Hp) : f.Gear ? "gear_hoard" : "chest";
                string text = i == 0 ? "+" + f.Crystals : i == 1 ? "+" + f.Souls : i == 2 ? "+" + Ui.Num(f.Amount) : f.Gear ? Lang.T("Вещь") : Lang.T("Герой");
                float mark = 58, word_ = Ui.Wide(text, 27), all_ = mark + 8 + word_;
                Ui.Icn(icon, chip, C, new Vector2(mark * 0.5f - all_ * 0.5f, 0), mark).color = done ? new Color(0.62f, 0.62f, 0.68f, 1) : Color.white;
                Ui.Label(text, chip, C, new Vector2(all_ * 0.5f - word_ * 0.5f, 0), new Vector2(word_ + 10, 40), 27, done ? Ui.Cream : i == 0 ? MeshKit.Hex(0x7DEBEE) : i == 1 ? SoulInk : i == 2 ? Ui.Green : Color.white);
            }
        }

        static void FloorFact(Transform card, float x, float y, string icon, string what, string value, Color tone)
        {
            Transform chip = Ui.Pic("kit_well", card, new Vector2(0.5f, 1), new Vector2(x, y), new Vector2(214, 46), Color.white, 2.4f).transform;
            Ui.Icn(icon, chip, new Vector2(0, 0.5f), new Vector2(26, 0), 36);
            Ui.Tiny(Ui.Label(what, chip, new Vector2(0, 0.5f), new Vector2(98, 0), new Vector2(98, 36), 18, Ui.Cream, TextAnchor.MiddleLeft, false), 18);
            Ui.Label(value, chip, new Vector2(1, 0.5f), new Vector2(-52, 0), new Vector2(90, 40), 24, tone, TextAnchor.MiddleRight);
        }

        /// <summary>Чем босса бить, а чем не стоит: знак оружия со стрелкой вверх или вниз.</summary>
        static void Kinds(Transform card, float x, float y, EnemyDef d)
        {
            Transform chip = Ui.Pic("kit_well", card, new Vector2(0.5f, 1), new Vector2(x, y), new Vector2(214, 46), Color.white, 2.4f).transform;
            var kinds = new List<DamageType>();
            for (int pass = 0; pass < 2; pass++)
                for (int t = 0; t < 3; t++) { float k = d.Versus((DamageType)t); if (pass == 0 ? k > 1.05f : k < 0.95f) kinds.Add((DamageType)t); }
            if (kinds.Count == 0) { Ui.Label(Lang.T("Любое оружие"), chip, C, Vector2.zero, new Vector2(204, 40), 20, Ui.Cream, TextAnchor.MiddleCenter, false); return; }
            float step = Mathf.Min(66, 196f / kinds.Count);
            for (int i = 0; i < kinds.Count; i++)
            {
                bool good = d.Versus(kinds[i]) > 1;
                float at = (i - (kinds.Count - 1) * 0.5f) * step;
                Ui.Icn(Ui.TypeIcon(kinds[i]), chip, C, new Vector2(at - 9, 0), 38);
                Ui.Icn(Ui.EdgeIcon(d.Versus(kinds[i])), chip, C, new Vector2(at + 18, -6), good ? 26 : 22);
            }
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
