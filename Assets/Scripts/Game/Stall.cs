using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Прилавок над окном лавки: полосатый полог с фонарями, занавес, товар открытой вкладки и караванщица Зарина. Верхний край окна
    /// служит ей стойкой. Прилавок виден, когда над окном есть место (высокие телефоны); на коротком экране и на планшете окно стоит
    /// по середине, как раньше. Картинки снимает и красит art/stall.sh.
    /// </summary>
    public partial class Hud
    {
        const float StallWide = 720, StallHigh = 360; // картинки полога и занавеса
        const float StallLid = 23;                    // сколько пустоты над коньком в самой картинке
        const float StallMost = 316, StallLeast = 236; // сколько полога видно над окном: больше незачем, меньше у продавщицы не видно лица
        const float KeeperWide = 288, KeeperHigh = 252, KeeperLow = 326; // её картинка и низ картинки, считая от верха полога
        const float RiseTime = 0.36f, GladTime = 1.5f;

        class Ware { public RectTransform Rect; public float X; }
        readonly List<Ware> wares = new List<Ware>();
        RectTransform stall, keeper;
        GameObject keeperCalm, keeperGlad;
        Image lampLeft, lampRight;
        float stallSeen, stallAge, waresAge, gladLeft, keeperX, keeperY;
        int stallTab = -1;

        /// <summary>Сколько полога поместится над окном высотой tall и на сколько опустить само окно. Ноль: места нет.</summary>
        float StallRoom(float tall, out float down)
        {
            float high = Screen.height / canvas.scaleFactor, low = safe.anchorMin.y * high, lid = (1 - safe.anchorMax.y) * high;
            tall += 40; // рама шире окна
            float free = high - low - lid - tall - 28, seen = Mathf.Min(free, StallMost);
            down = 0;
            if (seen < StallLeast) return 0;
            down = high * 0.5f - (low + 16 + (free - seen) * 0.45f + tall * 0.5f);
            return seen;
        }

        /// <summary>Что лежит на прилавке: лучшее из открытой вкладки. Набор силы, который ещё не продаётся, не показываем.</summary>
        string[] Display(int tab)
        {
            if (tab == ShopHeroes) return new[] { "gear_hoard", "chest_elite" };
            if (tab == ShopSouls) return new[] { "pack_souls3", "pack_souls4" };
            if (tab == ShopCrystals) return new[] { "pack_crystals4", "pack_crystals3", "pack_crystals5", "pack_crystals6" };
            var list = new List<string>();
            foreach (Stat s in Content.KitStats) if (world.KitOpen(s)) list.Add(PackIcon(s) + 3);
            if (list.Count > 4) list.RemoveAt(1); // пятой кучке места нет: лук виден в ячейках
            return list.ToArray();
        }

        static readonly float[][] WareX = { new float[0], new[] { -172f }, new[] { -172f, 172 }, new[] { -172f, 128, 222 }, new[] { -218f, -124, 124, 218 } };
        static readonly float[] WareSize = { 0, 134, 134, 106, 100 };

        /// <summary>Собирает прилавок за рамой окна. seen: сколько полога видно над верхним краем рамы.</summary>
        void Stall(int tab, float seen)
        {
            wares.Clear();
            stall = null;
            if (seen <= 0) return;
            stallSeen = seen;
            var rim = (RectTransform)window.transform.GetChild(0);
            Vector2 low = new Vector2(0.5f, 0);
            float edge = rim.anchoredPosition.y + rim.sizeDelta.y * 0.5f;
            stall = Ui.Node("stall", window.transform, C, new Vector2(0, edge), new Vector2(StallWide, 0));
            stall.SetAsFirstSibling(); // окно рисуется поверх: это и есть стойка
            float head = seen + StallLid;
            Ui.Pic("stall_back", stall, low, new Vector2(0, head - StallHigh * 0.5f), new Vector2(StallWide, StallHigh), Color.white);
            lampLeft = Lamp(-203, head);
            lampRight = Lamp(203, head);

            keeper = Ui.Node("keeper", stall, low, Vector2.zero, new Vector2(KeeperWide, KeeperHigh));
            keeper.pivot = new Vector2(0.5f, 0);
            keeperY = Mathf.Min(head - KeeperLow - 6, -8);
            keeperCalm = Ui.Pic("keeper_0", keeper, C, Vector2.zero, new Vector2(KeeperWide, KeeperHigh), Color.white).gameObject;
            keeperGlad = Ui.Pic("keeper_1", keeper, C, Vector2.zero, new Vector2(KeeperWide, KeeperHigh), Color.white).gameObject;

            string[] names = Display(tab);
            int n = Mathf.Min(names.Length, WareX.Length - 1);
            for (int i = 0; i < n; i++)
            {
                float size = WareSize[n];
                RectTransform r = Ui.Node("ware", stall, low, new Vector2(WareX[n][i], -10), new Vector2(size, size));
                r.pivot = new Vector2(0.5f, 0);
                Ui.Pic("glow", r, C, new Vector2(0, -size * 0.1f), new Vector2(size * 1.5f, size * 1.4f), new Color(1, 0.76f, 0.42f, 0.34f));
                Ui.Icn(names[i], r, C, Vector2.zero, size);
                wares.Add(new Ware { Rect = r, X = WareX[n][i] });
            }
            Ui.Pic("stall_top", stall, low, new Vector2(0, head - StallHigh * 0.5f), new Vector2(StallWide, StallHigh), Color.white);

            if (Flow.Still) { stallAge = 9; waresAge = 9; }
            else if (stallTab != tab) waresAge = 0;
            stallTab = tab;
            PoseStall(0);
        }

        Image Lamp(float x, float head) { return Ui.Pic("glow", stall, new Vector2(0.5f, 0), new Vector2(x, head - 172), new Vector2(190, 190), new Color(1, 0.72f, 0.30f, 0.5f)); }

        /// <summary>Покупка удалась: Зарина подпрыгивает, поднимает фонарь и улыбается.</summary>
        void Thank() { gladLeft = GladTime; }

        /// <summary>Выскок с лёгким перелётом: 0 в начале, 1 в конце.</summary>
        static float Leap(float t) { t = Mathf.Clamp01(t) - 1; return 1 + t * t * (2.5f * t + 1.5f); }

        void TickStall(float dt, float time)
        {
            if (stall == null) return;
            if (window == null || Opened != "shop") { stall = null; wares.Clear(); stallAge = 0; stallTab = -1; gladLeft = 0; return; }
            float step = Mathf.Min(dt, 1 / 30f);
            stallAge += step;
            waresAge += step;
            gladLeft = Mathf.Max(0, gladLeft - step);
            PoseStall(time);
        }

        void PoseStall(float time)
        {
            // Полог поднимается из-за окна, за ним выглядывает продавщица, последним на стойку прыгает товар
            stall.gameObject.SetActive(stallAge > 0.12f); // сначала встаёт само окно
            float rest = 1 - Mathf.Clamp01((stallAge - 0.12f) / RiseTime), up = 1 - rest * rest * rest, edge = ((RectTransform)window.transform.GetChild(1)).anchoredPosition.y + (ShopHeight + 40) * 0.5f;
            stall.anchoredPosition = new Vector2(0, edge - (stallSeen + 30) * (1 - up));
            bool glad = gladLeft > 0;
            keeperCalm.SetActive(!glad);
            keeperGlad.SetActive(glad);
            float peek = Leap((stallAge - 0.3f) / 0.34f), hop = 0, wide = 1, tall = 1 + 0.008f * Mathf.Sin(time * 2.1f);
            if (glad)
            {
                // Два прыжка: на первом выше, приземляясь, чуть приседает
                float t = GladTime - gladLeft, k = t / 0.36f;
                if (k < 2) { float h = k % 1; hop = 4 * h * (1 - h) * (k < 1 ? 16 : 8); float squat = Mathf.Max(0, 1 - Mathf.Min(h, 1 - h) * 7) * 0.05f; tall -= squat; wide += squat * 0.7f; }
            }
            keeper.anchoredPosition = new Vector2(2.5f * Mathf.Sin(time * 0.9f), keeperY + hop - 190 * (1 - peek));
            keeper.localScale = new Vector3(wide, tall, 1);
            keeper.localRotation = Quaternion.Euler(0, 0, 1.1f * Mathf.Sin(time * 0.9f + 0.5f));
            for (int i = 0; i < wares.Count; i++)
            {
                float k = Leap((waresAge - (stallAge < 1 ? 0.42f : 0.02f) - i * 0.06f) / 0.26f), beat = glad ? Mathf.Max(0, Mathf.Sin((GladTime - gladLeft) * 14 - i * 0.7f)) * gladLeft * 4 : 0;
                wares[i].Rect.anchoredPosition = new Vector2(wares[i].X, -10 - 90 * (1 - k) + beat);
                wares[i].Rect.localScale = new Vector3(0.7f + 0.3f * k, 0.7f + 0.3f * k, 1);
            }
            float burn = 0.46f + 0.07f * Mathf.Sin(time * 5.3f) + 0.05f * Mathf.Sin(time * 8.9f + 1);
            lampLeft.color = new Color(1, 0.72f, 0.30f, burn);
            lampRight.color = new Color(1, 0.72f, 0.30f, burn + 0.05f * Mathf.Sin(time * 6.7f + 2));
        }
    }
}
