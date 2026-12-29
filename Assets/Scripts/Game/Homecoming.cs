using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Возвращение после долгого перерыва. Отряд сидит у костра, над ним светает, а внизу по одной появляются
    /// крупные плитки: сколько побед дадут двойную награду, сколько врагов вернулось и сколько подарков ждёт.
    /// «В бой!» поднимает камеру на обычное место, как на заставке.
    /// </summary>
    public partial class Hud
    {
        const float HomeTall = 566, TileFrom = 0.55f, TileStep = 0.32f;

        class NewsTile { public RectTransform Root; public Text Number; public Image Icon; public float At, Shown, Value, Bump; public string Sign; public bool Heard; }

        RectTransform home, homeHead;
        NewsTile[] news;
        NewsTile restTile;
        Image homeVeil;
        float homeAge;
        UnityAction homeNext;

        /// <summary>За заставкой последует рассказ о том, что случилось без игрока.</summary>
        public bool Returning;
        /// <summary>Есть ли о чём рассказать.</summary>
        public bool HasNews { get { return world.DayTurned || world.Returned > 0 || world.RestGift > 0 || world.GiftsReady > 0; } }
        /// <summary>На какую долю экрана поднять костёр над листом с наградами.</summary>
        public float HomeLift { get { return home == null ? 0 : 0.19f * Smooth(Mathf.Clamp01(homeAge / 1.1f)); } }

        /// <summary>Возвращение без заставки: игра была свёрнута. Перемену места прячет короткое затемнение.</summary>
        public void OpenWelcome()
        {
            Close();
            Stick.Release();
            OpenFront();
            Returning = true;
            homeVeil = Ui.Fill("veil", canvas.transform).gameObject.AddComponent<Image>();
            homeVeil.color = Ui.Ink;
            homeVeil.raycastTarget = false;
            frontName.color = Color.clear;
            ComeHome();
        }

        void ComeHome()
        {
            if (OnSound != null) OnSound("open");
            frontGlobe.gameObject.SetActive(false);
            Opened = "welcome";
            homeAge = 0;
            homeNext = null;
            var top = new Vector2(0.5f, 1);
            var low = new Vector2(0.5f, 0);
            RectTransform area = Ui.Fill("home", front.transform);
            area.anchorMin = safe.anchorMin;
            area.anchorMax = safe.anchorMax;

            homeHead = Ui.Node("head", area, top, new Vector2(0, 200), new Vector2(720, 160));
            Ui.Label(Lang.T("С возвращением!"), homeHead, C, new Vector2(0, 26), new Vector2(700, 90), 60, Ui.Gold);
            string slept = Lang.T("Отряд ждал у костра ") + Hours(world.Away);
            Ui.Pic("panel", homeHead, C, new Vector2(0, -42), new Vector2(Ui.Wide(slept, 25) + 56, 52), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.72f), 2.4f);
            Ui.Label(slept, homeHead, C, new Vector2(0, -42), new Vector2(690, 44), 25, Ui.Cream);

            // Лист уходит за нижний край экрана, поэтому под вырезом телефона не остаётся щели
            home = Ui.Node("sheet", area, low, new Vector2(0, -HomeTall), new Vector2(760, HomeTall));
            Ui.Pic("panel", home, top, new Vector2(0, -HomeTall * 0.5f - 90), new Vector2(772, HomeTall + 192), Ui.Ink, 1.1f).raycastTarget = true;
            Ui.Pic("panel", home, top, new Vector2(0, -HomeTall * 0.5f - 96), new Vector2(760, HomeTall + 192), Ui.Panel, 1.15f);

            bool dawn = world.DayTurned;
            string head = dawn ? Lang.T("Новый день: возрождения снова полные") : Lang.T("Пока тебя не было");
            Ui.Label(head, home, top, new Vector2(dawn ? 24 : 0, -52), new Vector2(620, 44), 27, Ui.Cream);
            if (dawn) Ui.Icn("today", home, top, new Vector2(24 - Ui.Wide(head, 27) * 0.5f - 34, -50), 50);

            int gifts = world.GiftsReady, n = (world.RestGift > 0 ? 1 : 0) + (world.Returned > 0 ? 1 : 0) + (gifts > 0 ? 1 : 0), k = 0;
            news = new NewsTile[n];
            restTile = null;
            if (world.RestGift > 0) restTile = news[k] = Tell(k++, n, "tent", world.Rested, "", Lang.T("побед с двойной\nнаградой"), null);
            if (world.Returned > 0) news[k] = Tell(k++, n, "skull", world.Returned, "+", Lang.T("врагов\nвернулось"), null);
            if (gifts > 0) news[k] = Tell(k++, n, "daily", gifts, "", Lang.T("подарков\nждёт"), () => { Click(); Depart(OpenToday); });

            bool more = world.RestGift > 0;
            var fight = Ui.Btn("fight", home, low, new Vector2(more ? 172 : 0, 84), new Vector2(more ? 324 : 460, 100), Ui.Ember, () => { Click(); Depart(null); });
            Ui.Label(Lang.T("В бой!"), fight.targetGraphic.transform, C, Vector2.zero, new Vector2(300, 70), 38, Color.white);
            if (!more) return;

            // Место под рекламу за награду, как у предложения слева
            Text words = null;
            Button ad = null;
            ad = Ui.Btn("rest more", home, low, new Vector2(-172, 84), new Vector2(324, 100), Ui.Blue, () =>
            {
                if (rise > 0 || !world.RestMore()) return;
                if (OnSound != null) OnSound("buy");
                if (OnEarned != null) OnEarned();
                restTile.Value = world.Rested;
                restTile.Bump = 1;
                Refresh();
            });
            Ui.Icn("play", ad.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(52, 0), 60);
            words = Ui.Label("", ad.targetGraphic.transform, C, new Vector2(32, 0), new Vector2(236, 64), 29, Color.white);
            refreshWindow = () =>
            {
                bool can = world.RestGift > 0;
                ad.interactable = can;
                Ui.SetFace(ad, can ? Ui.Blue : Ui.Grey);
                words.text = can ? Lang.T("Отдых ×2") : Lang.T("Удвоено");
            };
            refreshWindow();
        }

        /// <summary>Крупная плитка с одной новостью. Подарки можно открыть прямо с неё.</summary>
        NewsTile Tell(int i, int n, string icon, int value, string sign, string words, UnityAction open)
        {
            var at = new Vector2((i - (n - 1) * 0.5f) * 228, -216);
            var size = new Vector2(216, 262);
            var t = new NewsTile { At = TileFrom + i * TileStep, Value = value, Sign = sign };
            t.Root = Ui.Node("news " + i, home, new Vector2(0.5f, 1), at, size);
            Transform face;
            if (open != null) face = Ui.Btn("see today", t.Root, C, Vector2.zero, size, Ui.Blue, open).targetGraphic.transform;
            else face = Ui.Pic("panel", t.Root, C, Vector2.zero, size, Ui.Card, 1.7f).transform;
            var glow = Ui.Pic("glow", face, C, new Vector2(0, 58), new Vector2(200, 200), new Color(1f, 0.86f, 0.5f, 0.3f));
            glow.raycastTarget = false;
            t.Icon = Ui.Icn(icon, face, C, new Vector2(0, 58), 124);
            t.Number = Ui.Label("", face, C, new Vector2(0, -30), new Vector2(206, 60), 50, Ui.Gold);
            Ui.Label(words, face, C, new Vector2(0, -88), new Vector2(208, 60), 22, Color.white);
            if (open != null) Dot(face, new Vector2(1, 1), new Vector2(-12, -12), 32);
            t.Root.localScale = Vector3.zero;
            return t;
        }

        /// <summary>Отряд встаёт, лист уезжает вниз. next откроется, когда камера вернётся на место.</summary>
        void Depart(UnityAction next)
        {
            if (home == null || rise > 0 || homeAge < FrontHolds) return;
            homeNext = next;
            rise = 0.001f;
            if (OnBegin != null) OnBegin();
        }

        void TickHome(float dt, float gone)
        {
            homeAge += dt;
            float come = Smooth(Mathf.Clamp01((homeAge - 0.15f) / 0.55f));
            home.anchoredPosition = new Vector2(0, HomeTall * 0.5f - HomeTall * (1 - come) - gone * gone * HomeTall);
            homeHead.anchoredPosition = new Vector2(0, Mathf.Lerp(200, -124, come) + gone * gone * 320);
            if (homeVeil != null)
            {
                float dark = 1 - Mathf.Clamp01(homeAge / 0.6f);
                homeVeil.color = new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, dark);
                if (dark <= 0) { Object.Destroy(homeVeil.gameObject); homeVeil = null; }
            }
            foreach (var t in news)
            {
                float k = Mathf.Clamp01((homeAge - t.At) / 0.34f);
                if (k > 0 && !t.Heard) { t.Heard = true; if (OnSound != null) OnSound("card"); }
                t.Bump = Mathf.MoveTowards(t.Bump, 0, dt * 2.4f);
                // Плитка чуть перелетает свой размер и возвращается
                float grown = k < 1 ? 1 + 2.4f * (k - 1) * (k - 1) * (k - 1) + 1.4f * (k - 1) * (k - 1) : 1;
                t.Root.localScale = Vector3.one * (Mathf.Max(0, grown) + 0.12f * Mathf.Sin(t.Bump * Mathf.PI));
                t.Icon.rectTransform.localScale = Vector3.one * (1 + 0.035f * Mathf.Sin((homeAge - t.At) * 2.6f));
                float was = t.Shown;
                if (homeAge > t.At + 0.1f) t.Shown = Mathf.MoveTowards(t.Shown, t.Value, dt * Mathf.Max(8, t.Value * 1.7f));
                if (was != t.Shown || t.Number.text == "") t.Number.text = t.Sign + Ui.Num(Mathf.Round(t.Shown));
            }
        }

        /// <summary>Сцена закончилась.</summary>
        void LeaveHome()
        {
            Returning = false;
            homeNext = null;
            if (homeVeil != null) Object.Destroy(homeVeil.gameObject);
            homeVeil = null;
            if (home == null) return;
            home = null;
            news = null;
            Opened = null;
            refreshWindow = null;
        }
    }
}
