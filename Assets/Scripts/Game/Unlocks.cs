using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Кнопки приходят по одной, когда для них появляется дело: в первую минуту на экране только карта, задание и герой.
    /// Новая кнопка показывается над полем боя, называет себя и летит на своё место. Героя карточка не закрывает и в драке ждёт. Что уже открыто, видно по ходу игры,
    /// поэтому сохранять тут нечего, а в продолженной игре всё сразу стоит на местах.
    /// </summary>
    public partial class Hud
    {
        /// <summary>Для проверок: все кнопки на местах с самого начала.</summary>
        public static bool AllButtons;

        class Arrival { public Button Button; public string Icon, Title; public System.Func<bool> Due; public bool Here; }

        const float ArriveHold = 1.25f, ArriveFly = 0.55f, ArrivePop = 0.45f, ArriveSize = 124;
        /// <summary>Середина карточки от верхнего края: там же, где сообщения о наградах, выше полоски здоровья отряда.</summary>
        const float ArriveTop = -330, ArriveWide = 440, ArriveIcon = -164;
        /// <summary>Сколько секунд кнопка ждёт конца драки, прежде чем показаться и так.</summary>
        const float ArrivePatience = 25;

        readonly List<Arrival> arrivals = new List<Arrival>();
        RectTransform arriveDisc, arriveRing;
        Transform arrivePlate;
        CanvasGroup arrivePlateLook;
        Image arriveIcon, arriveRingLook;
        Text arriveTitle;
        Arrival arriving, landed;
        float arriveAge, landedAge, arriveRest, arriveHeld;
        bool arrivalsKnown;
        GameObject purseChip, mightChip;

        void BuildArrivals(GameObject purse, GameObject might)
        {
            purseChip = purse;
            mightChip = might;
            Expect(shopButton, "shop", Lang.T("Лавка"), () => world.Quest > 0);
            Expect(squadButton, "squad", Lang.T("Отряд"), () => world.Quest > 1 || world.Copies.Count > 1);
            Expect(todayButton, "today", Lang.T("Сегодня"), () => world.Kills >= TodayFrom);
            Expect(dailyButton, "daily", Lang.T("Сундук VIP"), () => world.Quest > 2 || world.Vip > 0);
            Expect(gearButton, "gear_sword", Lang.T("Снаряжение"), () => world.Quest > 3 || world.Gear.Count > 1);
            Expect(titanButton, "star", Lang.T("Мощь Титана"), () => world.Quest > 4 || world.GemsFound > 0);
            Expect(treeButton, "tree", Lang.T("Древо душ"), () => world.TreeAwake);
            Shrinks(shopButton, SmallSide, shopIcon, shopWord);
            Shrinks(todayButton, SmallSide, todayIcon, todayWord);
            Shrinks(dailyButton, SmallSide, dailyIcon, dailyText);
            Shrinks(treeButton, SmallSide, treeFace, treeCount, treeSoul);
            Shrinks(offer.GetComponent<Button>(), 0.76f, null); // на ней важно число, поэтому подпись остаётся
            Yields(titanButton, () => world.TitanReady || world.IsTitan);

            arriveRing = Ui.Icn("ring", safe, C, Vector2.zero, 10).rectTransform;
            arriveRingLook = arriveRing.GetComponent<Image>();
            arrivePlate = Ui.Pic("panel", safe, C, Vector2.zero, new Vector2(ArriveWide, 108), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.9f), 1.9f).transform;
            arrivePlateLook = arrivePlate.gameObject.AddComponent<CanvasGroup>();
            Ui.Label(Lang.T("Новая кнопка"), arrivePlate, C, new Vector2(46, 25), new Vector2(310, 30), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            arriveTitle = Ui.Label("", arrivePlate, C, new Vector2(46, -14), new Vector2(316, 48), 34, Ui.Gold);
            arriveDisc = Ui.Pic("circle", safe, C, Vector2.zero, Vector2.one * ArriveSize, Ui.Gold).rectTransform;
            Ui.Pic("circle", arriveDisc, C, Vector2.zero, Vector2.one * (ArriveSize - 14), Ui.Panel);
            arriveIcon = Ui.Icn("shop", arriveDisc, C, Vector2.zero, ArriveSize * 0.68f);
            foreach (var t in new[] { arriveRing.gameObject, arrivePlate.gameObject, arriveDisc.gameObject }) t.SetActive(false);
        }

        void Expect(Button button, string icon, string title, System.Func<bool> due)
        {
            button.gameObject.SetActive(false);
            arrivals.Add(new Arrival { Button = button, Icon = icon, Title = title, Due = due });
        }

        /// <summary>Новая кнопка представляется: другим сообщениям лучше подождать.</summary>
        public bool Introducing { get { return arriving != null; } }
        /// <summary>На экране совет: новые кнопки подождут, пока его дочитают.</summary>
        public bool Advised;

        /// <summary>Кнопка уже на месте: на неё можно показывать пальцем.</summary>
        public bool Placed(string name)
        {
            foreach (var a in arrivals) if (a.Button.gameObject.name == name) return a.Here;
            return true;
        }

        /// <summary>Где кнопка стоит относительно середины экрана.</summary>
        Vector2 PlaceOf(Button b)
        {
            var r = (RectTransform)b.transform;
            float k = canvas.scaleFactor;
            var size = new Vector2(Screen.width * (safe.anchorMax.x - safe.anchorMin.x), Screen.height * (safe.anchorMax.y - safe.anchorMin.y)) / k;
            return new Vector2((r.anchorMin.x - 0.5f) * size.x, (r.anchorMin.y - 0.5f) * size.y) + r.anchoredPosition;
        }

        /// <summary>Середина карточки относительно середины экрана.</summary>
        Vector2 ArriveAt { get { return new Vector2(0, Screen.height * (safe.anchorMax.y - safe.anchorMin.y) / canvas.scaleFactor * 0.5f + ArriveTop); } }

        void TickArrivals(float dt)
        {
            bool old = AllButtons || world.Circle > 0;
            bool gems = old || world.Crystals > 0 || world.Quest > 0, strong = old || world.Kills > 0;
            if (purseChip.activeSelf != gems) purseChip.SetActive(gems);
            if (mightChip.activeSelf != strong) mightChip.SetActive(strong);

            // Что было открыто до начала этой игры, стоит на месте без представления
            foreach (var a in arrivals) if (!a.Here && (old || !arrivalsKnown && a.Due())) Settle(a);
            arrivalsKnown = true;
            Land(dt);

            if (arriving == null)
            {
                arriveRest -= dt;
                if (arriveRest > 0 || Advised || WindowOpen || world.Dead || toastLeft > 0 || toasts.Count > 0 || TitleShown || DuelShown || feasts.Count > 0) return;
                foreach (var a in arrivals)
                {
                    if (a.Here || !a.Due()) continue;
                    if (world.InCombat && (arriveHeld += dt) < ArrivePatience) return; // сначала бой, потом новости
                    Arrive(a);
                    break;
                }
                return;
            }
            // Открыли окно или начался разговор: кнопка просто встаёт на место
            if (WindowOpen || world.Dead) { Settle(arriving); Dismiss(); return; }
            arriveAge += dt;
            var from = ArriveAt + new Vector2(ArriveIcon, 0);
            float born = Mathf.Clamp01(arriveAge / 0.3f), fly = Mathf.Clamp01((arriveAge - ArriveHold) / ArriveFly), u = fly * fly * (3 - 2 * fly);
            Vector2 to = PlaceOf(arriving.Button), mid = (from + to) * 0.5f + new Vector2(to.x > 0 ? 120 : -120, 60);
            arriveDisc.anchoredPosition = Vector2.Lerp(Vector2.Lerp(from, mid, u), Vector2.Lerp(mid, to, u), u);
            arriveDisc.localScale = Vector3.one * (born * (1 + Mathf.Sin(born * Mathf.PI) * 0.35f) * Mathf.Lerp(1, 0.62f, u) + 0.001f);
            arrivePlateLook.alpha = Mathf.Clamp01((arriveAge - 0.12f) / 0.2f) * (1 - Mathf.Clamp01(fly * 4));
            float wave = Mathf.Clamp01(arriveAge / 0.55f);
            arriveRing.anchoredPosition = from;
            arriveRing.sizeDelta = Vector2.one * Mathf.Lerp(100, 260, wave);
            arriveRingLook.color = new Color(1f, 0.82f, 0.4f, (1 - wave) * 0.8f);
            if (fly < 1) return;
            Settle(arriving);
            landed = arriving;
            landedAge = 0;
            Dismiss();
            if (OnSound != null) OnSound("card");
        }

        void Arrive(Arrival a)
        {
            arriving = a;
            arriveAge = 0;
            arriveIcon.sprite = Ui.Icon(a.Icon);
            arriveTitle.text = a.Title;
            arriveTitle.fontSize = Mathf.Min(34, Mathf.FloorToInt(300 / (a.Title.Length * 0.64f)));
            arriveHeld = 0;
            ((RectTransform)arrivePlate).anchoredPosition = ArriveAt;
            arrivePlateLook.alpha = 0;
            arriveDisc.localScale = Vector3.one * 0.001f;
            foreach (var t in new[] { arriveRing, (RectTransform)arrivePlate, arriveDisc }) { t.gameObject.SetActive(true); t.SetAsLastSibling(); }
            if (OnSound != null) OnSound("accept");
        }

        void Settle(Arrival a)
        {
            a.Here = true;
            a.Button.gameObject.SetActive(true);
        }

        void Dismiss()
        {
            arriving = null;
            arriveRest = 2.5f; // следующая кнопка не наступает этой на пятки
            arriveDisc.gameObject.SetActive(false);
            arriveRing.gameObject.SetActive(false);
            arrivePlate.gameObject.SetActive(false);
        }

        /// <summary>Кнопка, которая только что прилетела, пружинит на своём месте.</summary>
        void Land(float dt)
        {
            if (landed == null) return;
            landedAge += dt;
            float k = Mathf.Clamp01(landedAge / ArrivePop);
            landed.Button.targetGraphic.transform.localScale = Vector3.one * (1 + Mathf.Sin(k * Mathf.PI * 2.5f) * (1 - k) * 0.4f);
            if (k >= 1) landed = null;
        }
    }
}
