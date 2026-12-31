using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Открытие сундука: он падает на помост, трясётся и распахивается, находки вылетают карточками по одной,
    /// в конце все лежат рядом. Одна сцена на все сундуки: с героями, с вещами и на ежедневный.
    /// </summary>
    public partial class Hud
    {
        /// <summary>Что открываем: как взять, сколько стоит взять ещё раз (0 — повторить нельзя).</summary>
        class Parcel
        {
            public string Title;
            public bool Rich;
            public int Price;
            public System.Func<bool> Take;
        }

        /// <summary>Одна находка и её карточка.</summary>
        class Find
        {
            public string Icon, Name, Kind, Line, Tag;
            /// <summary>Сколько урона герою дала эта копия.</summary>
            public string Gain;
            public Rarity Rarity;
            /// <summary>Полоска внизу карточки: доля до и после. Меньше нуля — полоски нет.</summary>
            public float From = -1, To;
            /// <summary>Полоска дошла до конца: звезда или последний уровень.</summary>
            public bool Full;

            public RectTransform Card, Bar;
            public GameObject Face, Back;
            public Vector2 At, Want;
            public float Size, Goal, Age;
            public bool Out;
        }

        const float FindWide = 300, FindTall = 404, BarWide = 246, FindBar = -358, UnboxLow = 200, UnboxTop = 130;
        /// <summary>Сколько сундук трясётся, через сколько вылетает первая карточка, сколько она летит и сколько ждёт следующую.</summary>
        const float ShakeTime = 0.95f, FirstWait = 0.32f, FlyTime = 0.55f, NextWait = 0.8f, RareWait = 1.3f;

        readonly List<Find> finds = new List<Find>();
        Parcel parcel;
        GameObject unbox, unboxEnd, unboxSkip;
        Image unboxDim;
        RectTransform unboxHint;
        Casket casket;
        float unboxAge, unboxTall, cardScale;
        int shownFinds;
        bool unboxLanded, unboxOpen, unboxDone, unboxHurry;

        /// <summary>Сундук взят, его содержимое придёт событиями в этом же кадре.</summary>
        public bool Unpacking { get; private set; }
        /// <summary>Идёт открытие сундука.</summary>
        public bool Unboxing { get { return unbox != null; } }

        void Unpack(Parcel p)
        {
            if (!p.Take()) { if (OnSound != null) OnSound("no"); Refresh(); return; }
            parcel = p;
            finds.Clear();
            Unpacking = true;
            if (OnSound != null) OnSound("buy");
        }

        // ---------- Что пришло ----------
        public void FindHero(string id, int copies, bool isNew)
        {
            HeroDef h = Content.Hero(id);
            int next = Content.NextStar(copies), star = System.Array.IndexOf(Content.StarCopies, copies) + 1;
            int goal = star > 0 ? copies : next, from = 0;
            foreach (int c in Content.StarCopies) if (c < copies) from = c;
            finds.Add(new Find
            {
                Icon = "hero_" + id, Name = h.Name, Rarity = h.Rarity, Kind = RarityName(h.Rarity) + ", " + KindName(h.Type),
                Gain = (isNew ? "" : "+") + Ui.Num(isNew ? world.HeroDamage(h, 1) : world.HeroDamage(h, copies) - world.HeroDamage(h, copies - 1)) + Lang.T(" урона"),
                Tag = isNew ? Lang.T("Новый!") : star > 0 ? Lang.T("Звезда!") : null,
                Line = star > 0 ? Lang.T(StarNames)[star - 1] : goal == 0 ? Lang.T("Копий: ") + copies : Lang.T("До звезды ещё ") + (goal - copies),
                From = goal == 0 ? 1 : (copies - 1 - from) / (float)(goal - from), To = goal == 0 ? 1 : (copies - from) / (float)(goal - from), Full = star > 0 || goal == 0
            });
        }

        public void FindGear(string id, int level, bool isNew)
        {
            GearDef g = Content.GearItem(id);
            finds.Add(new Find
            {
                Icon = "gear_" + id, Name = g.Name, Rarity = g.Rarity, Kind = Lang.T(RarityNames)[(int)g.Rarity] + Lang.T(" вещь"), Tag = isNew ? Lang.T("Новая!") : null,
                Line = Lang.T("Уровень ") + level + Lang.T(" из ") + Content.GearMaxLevel, From = (level - 1) / (float)Content.GearMaxLevel, To = level / (float)Content.GearMaxLevel, Full = level == Content.GearMaxLevel
            });
        }

        public void FindCrystals(float n, string why) { finds.Add(new Find { Icon = "crystal", Name = "+" + Ui.Num(n), Kind = why, Rarity = Rarity.Common }); }

        /// <summary>События кадра разобраны: если сундук взят, показываем его.</summary>
        public void EndFinds()
        {
            if (!Unpacking) return;
            Unpacking = false;
            if (finds.Count > 0) OpenUnbox(); else Refresh();
        }

        // ---------- Сцена ----------
        static Color FindGlow(Rarity r) { return r == Rarity.Common ? MeshKit.Hex(0x86B8E8) : r == Rarity.Uncommon ? MeshKit.Hex(0x7BE08A) : r == Rarity.Rare ? MeshKit.Hex(0xFFA84A) : r == Rarity.Epic ? MeshKit.Hex(0xC08AFF) : r == Rarity.Mythic ? MeshKit.Hex(0xFF6A55) : MeshKit.Hex(0x4CFFD0); }

        void OpenUnbox()
        {
            Stick.Release();
            HideToast();
            if (unbox != null) Object.Destroy(unbox);
            else if (window != null) { waiting = window; waiting.SetActive(false); }

            RectTransform area = Sheet("unbox", out unbox);
            var tap = unbox.AddComponent<Button>();
            tap.targetGraphic = unbox.GetComponent<Image>();
            tap.onClick.AddListener(TapUnbox);
            Stage(true, UnboxLow, UnboxTop);
            Rarity best = Rarity.Common;
            foreach (var f in finds) if (f.Rarity > best) best = f.Rarity;
            casket = Podium.Drop(parcel.Rich, FindGlow(best));
            unboxAge = 0;
            shownFinds = 0;
            unboxLanded = unboxOpen = unboxDone = unboxHurry = false;

            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0);
            unboxTall = Screen.height / canvas.scaleFactor * (area.anchorMax.y - area.anchorMin.y);
            cardScale = Mathf.Clamp((unboxTall - UnboxTop - 430) / 640, 0.62f, 1.25f); // на коротком экране карточка меньше
            unboxDim = Ui.Pic("panel", area, C, Vector2.zero, new Vector2(1600, 3200), Color.clear, 1);
            Ui.Label(parcel.Title, area, top, new Vector2(0, -62), new Vector2(700, 70), 46, Ui.Gold);
            foreach (var f in finds) MakeCard(f, area);
            string hint = Lang.T("Нажми, чтобы открыть");
            unboxHint = Ui.Pic("hud_pill", area, low, new Vector2(0, 90), new Vector2(Ui.Wide(hint, 27) + 76, 62), Color.white, 96f / 62).rectTransform;
            Ui.Label(hint, unboxHint, C, new Vector2(0, 1), new Vector2(600, 50), 27, Color.white);

            var end = Ui.Fill("end", area);
            unboxEnd = end.gameObject;
            bool more = parcel.Price > 0;
            var done = Ui.Btn("unbox done", end, low, new Vector2(more ? 164 : 0, 90), new Vector2(300, 84), MeshKit.Hex(0x45B04F), CloseUnbox);
            Ui.Label(Lang.T("Забрать"), done.targetGraphic.transform, C, Vector2.zero, new Vector2(280, 60), 32, Color.white);
            if (more)
            {
                Parcel again = parcel;
                bool can = world.Crystals >= again.Price;
                var b = Ui.Btn("unbox more", end, low, new Vector2(-164, 90), new Vector2(300, 84), can ? Ui.Ember : Ui.Grey, () => Unpack(again));
                b.interactable = can;
                Ui.Label(Lang.T("Ещё раз"), b.targetGraphic.transform, C, new Vector2(-48, 0), new Vector2(180, 60), 28, Color.white);
                Ui.Icn("crystal", b.targetGraphic.transform, C, new Vector2(58, 0), 40);
                Ui.Label(again.Price.ToString(), b.targetGraphic.transform, C, new Vector2(108, 0), new Vector2(80, 60), 28, Color.white);
            }
            unboxEnd.SetActive(false);
            var skip = Ui.Btn("unbox skip", area, new Vector2(1, 0), new Vector2(-104, 90), new Vector2(172, 64), Ui.Panel, () => { Click(); unboxHurry = true; });
            Ui.Label(Lang.T("Все сразу"), skip.targetGraphic.transform, C, Vector2.zero, new Vector2(164, 50), 23, Color.white);
            unboxSkip = skip.gameObject;
            unboxSkip.SetActive(false);
        }

        void MakeCard(Find f, Transform area)
        {
            Vector2 top = new Vector2(0.5f, 1);
            Color main = Ui.RarityColor(f.Rarity);
            f.Card = Ui.Node("find " + f.Icon, area, C, Vector2.zero, new Vector2(FindWide, FindTall));
            // Рубашка: видна, пока карточка кувыркается
            Vector2 whole = new Vector2(FindWide + 40, FindTall + 40); // у рамы поле под ленту, навершие и тень
            f.Back = Ui.Pic("card_rear", f.Card, C, Vector2.zero, whole, Color.white).gameObject;

            // Лицо снизу вверх: цвет редкости, портрет, рама с лентой, надписи. Картинки рисует art/cards.py
            int kind = (int)f.Rarity;
            Image front = Ui.Pic("cardback_" + kind, f.Card, C, Vector2.zero, new Vector2(FindWide, FindTall), Color.white);
            Transform face = front.transform;
            f.Face = face.gameObject;
            if (Ui.Portrait(f.Icon)) Ui.Pic("splash_" + f.Icon.Substring(5), face, top, new Vector2(0, -139), new Vector2(276, 262), Color.white);
            else
            {
                Ui.Pic("glow", face, top, new Vector2(0, -136), new Vector2(320, 300), Color.Lerp(main, Color.white, 0.45f));
                Ui.Icn(f.Icon, face, top, new Vector2(0, -140), 206);
            }
            Ui.Pic("card_" + kind, face, C, Vector2.zero, whole, Color.white);
            if (f.Gain != null)
            {
                var pill = Ui.Pic("hud_pill", face, top, new Vector2(0, -226), new Vector2(Ui.Wide(f.Gain, 24) + 74, 40), Color.white, 96f / 40).transform;
                Ui.Icn("up", pill, new Vector2(0, 0.5f), new Vector2(26, 0), 32);
                Ui.Label(f.Gain, pill, C, new Vector2(16, 0), new Vector2(230, 36), 24, Ui.Leaf);
            }
            float broad = Ui.Wide(f.Name, 36);
            Ui.Label(f.Name, face, top, new Vector2(0, -273), new Vector2(290, 46), broad > 272 ? Mathf.Max(24, Mathf.FloorToInt(36 * 272 / broad)) : 36, Color.white);
            Ui.Label(f.Kind, face, top, new Vector2(0, f.From < 0 ? -346 : -319), new Vector2(264, 64), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            if (f.From >= 0)
            {
                Ui.Pic("kit_well", face, top, new Vector2(0, FindBar), new Vector2(BarWide + 8, 40), Color.white, 2.7f);
                f.Bar = Ui.Pic("panel", face, top, new Vector2(-BarWide / 2, FindBar), new Vector2(0, 32), f.Full ? Ui.Gold : Ui.Ember, 3.4f).rectTransform;
                f.Bar.pivot = new Vector2(0, 0.5f);
                Ui.Label(f.Line, face, top, new Vector2(0, FindBar), new Vector2(BarWide, 36), 21, Color.white);
            }
            if (f.Tag != null)
            {
                var tag = Ui.Pic("panel", face, new Vector2(1, 1), new Vector2(-52, -12), new Vector2(132, 46), f.Full ? Ui.Gold : MeshKit.Hex(0x45B04F), 2.4f);
                Ui.Label(f.Tag, tag.transform, C, Vector2.zero, new Vector2(130, 40), 24, Color.white);
                tag.rectTransform.localRotation = Quaternion.Euler(0, 0, -8);
            }
            if ((int)f.Rarity >= Ui.Dear) Glint.On(front, 14, 6, 0.7f); // поверх всего: карточка блестит целиком
            f.Card.gameObject.SetActive(false);
        }

        /// <summary>Высота середины карточки, пока её рассматривают, и устье сундука: оттуда карточки вылетают.</summary>
        float CardY { get { return unboxTall / 2 - UnboxTop - FindTall / 2 * cardScale; } }
        float MouthY { get { return -unboxTall / 2 + UnboxLow + (unboxTall - UnboxLow - UnboxTop) * 0.25f; } }

        void TapUnbox()
        {
            if (unboxDone || !unboxLanded) return;
            if (!unboxOpen) { unboxAge = Mathf.Max(unboxAge, ShakeTime); return; }
            if (shownFinds == 0) return;
            Find f = finds[shownFinds - 1];
            if (f.Age < FlyTime) f.Age = FlyTime; else NextFind();
        }

        void NextFind()
        {
            if (shownFinds >= finds.Count) { EndUnbox(); return; }
            // Предыдущая карточка уходит в ряд внизу
            if (shownFinds > 0) ToTray(shownFinds - 1);
            Find f = finds[shownFinds++];
            f.Out = true;
            f.Age = unboxHurry ? FlyTime * 0.45f : 0;
            f.At = new Vector2(0, MouthY);
            f.Size = 0.08f;
            f.Want = new Vector2(0, CardY);
            f.Goal = cardScale;
            f.Card.gameObject.SetActive(true);
            f.Card.SetAsLastSibling();
            Podium.Pop(FindGlow(f.Rarity));
            if (OnSound != null) { OnSound("card"); OnSound(f.Rarity >= Rarity.Epic ? "findepic" : f.Rarity == Rarity.Rare || f.Tag != null ? "findrare" : "find"); }
        }

        void ToTray(int i)
        {
            finds[i].Age = Mathf.Max(finds[i].Age, FlyTime);
            finds[i].Want = new Vector2((i - (finds.Count - 1) * 0.5f) * 122, -unboxTall / 2 + 190);
            finds[i].Goal = 0.38f;
        }

        /// <summary>Всё вылетело: карточки ложатся рядом, появляются кнопки.</summary>
        void EndUnbox()
        {
            if (unboxDone) return;
            unboxDone = true;
            unboxEnd.SetActive(true);
            unboxEnd.transform.SetAsLastSibling();
            unboxSkip.SetActive(false);
            int n = finds.Count;
            if (n == 1) return;
            float size = Mathf.Clamp((unboxTall - UnboxTop - 190) / (2 * (FindTall + 26)), 0.4f, 0.72f), mid = (unboxTall / 2 - UnboxTop - unboxTall / 2 + 170) / 2;
            int upper = (n + 1) / 2, lower = n - upper;
            for (int i = 0; i < n; i++)
            {
                bool up = i < upper;
                int k = up ? i : i - upper, row = up ? upper : lower;
                finds[i].Want = new Vector2((k - (row - 1) * 0.5f) * (FindWide + 22) * size, mid + (lower == 0 ? 0 : (up ? 0.5f : -0.5f) * (FindTall + 26) * size));
                finds[i].Goal = size;
            }
        }

        void CloseUnbox()
        {
            Click();
            Object.Destroy(unbox);
            unbox = null;
            casket = null;
            Stage(false, 0, 0);
            Thank(); // под листом лавка: Зарина рада покупке
            // Новые герои и звёзды ждали, пока закроется сундук
            if (feasts.Count > 0) OpenFeast(feasts[0].Key, feasts[0].Value); else Return();
        }

        void TickUnbox(float dt)
        {
            if (unbox == null) return;
            if (casket.Landed && !unboxLanded)
            {
                unboxLanded = true;
                unboxAge = 0;
                if (OnSound != null) { OnSound("stone"); OnSound("rattle"); }
            }
            unboxAge += dt;
            if (unboxHint.gameObject.activeSelf != (unboxLanded && !unboxOpen)) unboxHint.gameObject.SetActive(unboxLanded && !unboxOpen);
            unboxHint.localScale = Vector3.one * (1 + Mathf.Sin(unboxAge * 9) * 0.03f);
            if (!unboxOpen)
            {
                if (!unboxLanded) return;
                casket.Tremble = Mathf.Clamp01(unboxAge / ShakeTime);
                if (unboxAge < ShakeTime) return;
                unboxOpen = true;
                unboxAge = 0;
                casket.Open();
                unboxHint.gameObject.SetActive(false);
                unboxSkip.SetActive(finds.Count > 1);
                if (OnSound != null) OnSound("hoard");
            }
            if (shownFinds == 0) { if (unboxAge > FirstWait) NextFind(); }
            else if (!unboxDone)
            {
                Find f = finds[shownFinds - 1];
                float wait = unboxHurry ? 0.24f : finds.Count == 1 ? 0.3f : f.Rarity >= Rarity.Rare || f.Tag != null ? RareWait : NextWait;
                if (f.Age > FlyTime + wait) NextFind();
            }

            unboxDim.color = new Color(0.05f, 0.07f, 0.11f, Mathf.MoveTowards(unboxDim.color.a, unboxDone && finds.Count > 1 ? 0.62f : 0, dt * 2.5f));
            foreach (var f in finds)
            {
                if (!f.Out) continue;
                f.Age += dt;
                float t = Mathf.Clamp01(f.Age / FlyTime), turn = 1;
                if (t < 1)
                {
                    // Вылетает из сундука, растёт и дважды переворачивается
                    float k = 1 - (1 - t) * (1 - t);
                    f.At = Vector2.Lerp(new Vector2(0, MouthY), f.Want, k) + new Vector2(0, Mathf.Sin(t * Mathf.PI) * 50);
                    f.Size = Mathf.Lerp(0.08f, f.Goal, k) * (1 + Mathf.Sin(t * Mathf.PI) * 0.12f);
                    turn = Mathf.Cos((1 - t) * (1 - t) * Mathf.PI * 3);
                }
                else
                {
                    float k = 1 - Mathf.Exp(-dt * 13);
                    f.At = Vector2.Lerp(f.At, f.Want, k);
                    f.Size = Mathf.Lerp(f.Size, f.Goal, k);
                }
                bool face = turn > 0;
                if (f.Face.activeSelf != face) { f.Face.SetActive(face); f.Back.SetActive(!face); }
                f.Card.anchoredPosition = f.At;
                f.Card.localScale = new Vector3(Mathf.Max(0.02f, Mathf.Abs(turn)) * f.Size, f.Size, 1);
                if (f.Bar != null) f.Bar.sizeDelta = new Vector2(BarWide * Mathf.Lerp(f.From, f.To, Mathf.Clamp01((f.Age - FlyTime - 0.1f) / 0.35f)), 32);
            }
        }
    }
}
