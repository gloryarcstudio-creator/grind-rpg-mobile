using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Значки действующих святынь под кошельком: что усилено и сколько осталось.</summary>
    public partial class Hud
    {
        class Blessing { public RectTransform Root; public Text Left; public RectTransform Fill; public int Told = -1; public float Size; }

        const float ChipWide = 94, ChipBar = 74;
        readonly Blessing[] blessings = new Blessing[Content.Shrines.Length];

        void BuildBlessings()
        {
            for (int i = 0; i < blessings.Length; i++)
            {
                ShrineDef d = Content.Shrines[i];
                var box = Ui.Pic("panel", safe, new Vector2(1, 1), Vector2.zero, new Vector2(ChipWide, 48), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.85f), 2.6f);
                Ui.Icn(d.Icon, box.transform, new Vector2(0, 0.5f), new Vector2(24, 4), 34);
                var c = blessings[i] = new Blessing { Root = box.rectTransform };
                c.Left = Ui.Label("", box.transform, C, new Vector2(17, 4), new Vector2(64, 32), 21, Color.white);
                c.Fill = Ui.Pic("panel", box.transform, new Vector2(0, 0), new Vector2(10, 7), new Vector2(ChipBar, 5), Sights.Tone(d), 12f).rectTransform;
                c.Fill.pivot = new Vector2(0, 0.5f);
                box.gameObject.SetActive(false);
            }
        }

        void TickBlessings(float dt)
        {
            float x = -61;
            for (int i = 0; i < blessings.Length; i++)
            {
                Blessing c = blessings[i];
                float left = world.Blessed[i];
                bool on = left > 0;
                c.Size = Mathf.MoveTowards(c.Size, on ? 1 : 0, dt * 5);
                if (c.Root.gameObject.activeSelf != c.Size > 0) c.Root.gameObject.SetActive(c.Size > 0);
                if (c.Size <= 0) continue;
                // Под конец значок мигает, чтобы силу успели потратить
                float beat = on && left < 15 ? 1 + Mathf.Abs(Mathf.Sin(left * 3)) * 0.09f : 1;
                c.Root.localScale = Vector3.one * (c.Size * beat);
                c.Root.anchoredPosition = new Vector2(x, -198);
                x -= (ChipWide + 6) * c.Size;
                c.Fill.sizeDelta = new Vector2(Mathf.Max(5, ChipBar * left / Content.BlessTime), 5);
                int now = Mathf.CeilToInt(left);
                if (now == c.Told) continue;
                c.Told = now;
                c.Left.text = Ui.Clock(now);
                c.Left.color = now < 15 ? MeshKit.Hex(0xFF9C7A) : Color.white;
            }
            TickRest(dt, TickWrath(dt, x));
        }
    }
}
