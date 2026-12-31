using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Королевская сокровищница над окном VIP: балдахин с короной, трон и то, что даёт показанный уровень. Листаешь карты, и она
    /// наполняется: растут горы золота, приходят золотые звери, на подлокотник садится жар-птица. Место то же, что у прилавка лавки
    /// (Stall.cs): на коротком экране и на планшете окно стоит по середине, как раньше. Картинки снимает и красит art/throne.sh.
    /// </summary>
    public partial class Hud
    {
        const float VipHeight = 1124;
        const float PropTime = 0.34f;

        /// <summary>Вещь сокровищницы: стоит на месте, пока показан уровень от From и выше.</summary>
        class Prop
        {
            public RectTransform Rect;
            public Vector2 Home;
            public int From;
            /// <summary>Насколько вещь вышла: 0 её не видно, 1 стоит на месте.</summary>
            public float In;
            /// <summary>Гора золота: размер на первом уровне. У остальных вещей единица.</summary>
            public float Small = 1, Size;
            public float Wait, Sway;
        }
        readonly List<Prop> hoard = new List<Prop>();
        RectTransform hall, hallCrown;
        Image hallGlow;
        float hallSeen, hallAge, hallCheer;
        int hallPage;

        /// <summary>Собирает сокровищницу за рамой окна. seen: сколько балдахина видно над верхним краем рамы.</summary>
        void Treasury(float seen, int page)
        {
            hoard.Clear();
            hall = null;
            if (seen <= 0) return;
            hallSeen = seen;
            hallPage = page;
            Vector2 low = new Vector2(0.5f, 0);
            hall = Ui.Node("treasury", window.transform, C, Vector2.zero, new Vector2(StallWide, 0));
            hall.SetAsFirstSibling(); // окно рисуется поверх
            float head = seen + StallLid;
            Vector2 middle = new Vector2(0, head - StallHigh * 0.5f), sheet = new Vector2(StallWide, StallHigh);
            Ui.Pic("throne_back", hall, low, middle, sheet, Color.white);
            Gear("throne_beast1", new Vector2(-152, head - 340), new Vector2(162, 170), BeastVip(0), 1, 0.05f, 0.5f);
            Gear("throne_beast2", new Vector2(152, head - 346), new Vector2(92, 188), BeastVip(1), 1, 0.10f, 0.4f);

            // Корона парит над подушкой трона, под ней тёплый свет
            hallGlow = Ui.Pic("glow", hall, low, new Vector2(0, head - 236), new Vector2(230, 200), new Color(1, 0.80f, 0.36f, 0.5f));
            hallCrown = Ui.Node("crown", hall, low, new Vector2(0, head - 240), new Vector2(92, 92));
            Ui.Icn("vip", hallCrown, C, Vector2.zero, 92);
            Gear("throne_bird", new Vector2(66, head - 284), new Vector2(136, 99), BirdVip(), 1, 0.16f, 1.6f);

            float sink = 62 + (StallMost - seen) * 0.8f; // окно ниже: горы тоже опускаются, чтобы не закрывать зверей
            Gear("throne_pile0", new Vector2(-206, -sink), new Vector2(270, 150), 1, 0.74f, 0, 0);
            Gear("throne_pile1", new Vector2(208, -sink), new Vector2(258, 170), 1, 0.70f, 0.06f, 0);
            Ui.Pic("throne_top", hall, low, middle, sheet, Color.white);
            for (int i = 0; i < 6; i++) Star(hall, low, new Vector2((i % 2 * 2 - 1) * (150 + i * 18), 26 + i * 13), 26 + i % 3 * 6, i * 0.7f);
            Star(hall, low, new Vector2(22, head - 214), 28, 1.1f);
            Star(hall, low, new Vector2(-6, head - 20), 32, 2.0f);
            if (Flow.Still) { hallAge = 9; foreach (var p in hoard) p.In = page >= p.From ? 1 : 0; }
            PoseTreasury(0, 0);
        }

        int BeastVip(int zone) { return zone < world.Map.Vips.Count ? world.Map.Vips[zone].Vip : 99; }
        static int BirdVip() { foreach (var p in Content.Pets) if (p.Vip > 0) return p.Vip; return 99; }

        void Gear(string pic, Vector2 at, Vector2 size, int from, float small, float wait, float sway)
        {
            RectTransform r = Ui.Node(pic, hall, new Vector2(0.5f, 0), at, size);
            r.pivot = new Vector2(0.5f, 0);
            Ui.Pic(pic, r, C, Vector2.zero, size, Color.white);
            hoard.Add(new Prop { Rect = r, Home = at, From = from, Small = small, Size = Rich(small, hallPage), Wait = wait, Sway = sway });
        }

        /// <summary>Размер горы золота: на первом уровне small, на последнем единица.</summary>
        static float Rich(float small, int page) { return Mathf.Lerp(small, 1, (page - 1f) / (Content.Vips.Length - 2)); }

        /// <summary>Показан другой уровень: сокровищница меняется вместе с картой.</summary>
        void Stock(int page) { if (hall == null || page == hallPage) return; hallPage = page; hallCheer = 1; }

        void TickTreasury(float dt, float time)
        {
            if (hall == null) return;
            if (window == null || Opened != "vip") { hall = null; hoard.Clear(); hallAge = 0; hallCheer = 0; return; }
            float step = Mathf.Min(dt, 1 / 30f);
            hallAge += step;
            hallCheer = Mathf.Max(0, hallCheer - step * 1.6f);
            PoseTreasury(step, time);
        }

        void PoseTreasury(float step, float time)
        {
            // Балдахин поднимается из-за окна, следом по очереди выходит всё, что на этом уровне есть
            hall.gameObject.SetActive(hallAge > 0.12f);
            float rest = 1 - Mathf.Clamp01((hallAge - 0.12f) / RiseTime), up = 1 - rest * rest * rest, edge = ((RectTransform)window.transform.GetChild(1)).anchoredPosition.y + (VipHeight + 40) * 0.5f;
            hall.anchoredPosition = new Vector2(0, edge - (hallSeen + 30) * (1 - up));
            for (int i = 0; i < hoard.Count; i++)
            {
                Prop p = hoard[i];
                bool here = hallPage >= p.From;
                if (hallAge > 0.34f + p.Wait) p.In = Mathf.MoveTowards(p.In, here ? 1 : 0, step / PropTime);
                p.Size = Mathf.MoveTowards(p.Size, Rich(p.Small, hallPage), step * 1.4f);
                float k = here ? Leap(p.In) : p.In * p.In;
                p.Rect.gameObject.SetActive(p.In > 0.001f);
                float jolt = p.Small < 1 ? 0.06f * Mathf.Sin(hallCheer * 12) * hallCheer : 0, breath = p.Sway > 0 ? 0.010f * Mathf.Sin(time * (1.6f + p.Sway * 0.5f) + i) : 0;
                p.Rect.anchoredPosition = new Vector2(p.Home.x, p.Home.y - (1 - p.Size) * 70 - p.Rect.sizeDelta.y * 0.8f * (1 - k)); // изогнутый низ горы прячется за рамой
                p.Rect.localScale = new Vector3(p.Size * (1 - jolt * 0.5f), p.Size * (1 + jolt + breath), 1);
                p.Rect.localRotation = Quaternion.Euler(0, 0, p.Sway * Mathf.Sin(time * 1.3f + i * 2));
            }
            float leap = hallCheer > 0 ? 22 * Mathf.Abs(Mathf.Sin(hallCheer * Mathf.PI * 1.5f)) * hallCheer : 0;
            hallCrown.anchoredPosition = new Vector2(0, hallSeen + StallLid - 240 + 5 * Mathf.Sin(time * 1.7f) + leap);
            hallCrown.localRotation = Quaternion.Euler(0, 0, 3 * Mathf.Sin(time * 1.1f));
            hallGlow.color = new Color(1, 0.80f, 0.36f, 0.46f + 0.10f * Mathf.Sin(time * 2.3f) + 0.3f * hallCheer);
        }
    }
}
