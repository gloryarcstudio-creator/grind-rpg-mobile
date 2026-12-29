using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Метка у края экрана: там, за кадром, стоит враг, который бьёт отряд. На метке его лицо и стрелка в его сторону,
    /// перед ударом она вздрагивает. Камера старается держать всех дерущихся в кадре (см. Framing.cs), а метка нужна, когда враги с обеих сторон.
    /// </summary>
    public class Beyond
    {
        class Mark { public RectTransform Root, Tip; public CanvasGroup Look; public Image Face, Ring; public Enemy Of; public float Y, Late, Beat; public bool Right, On; }

        /// <summary>Меток не больше трёх. Out — на сколько точек враг ушёл за край, Wait — сколько он должен там пробыть, Edge — отступ метки от края.</summary>
        const int Most = 3;
        const float Out = 6, Wait = 0.2f, Edge = 40, Size = 62, Reach = 8.5f, Step = 34;
        static readonly Color Alarm = new Color(0.95f, 0.27f, 0.25f, 1);

        readonly Bars bars;
        readonly Mark[] marks = new Mark[Most];

        public Beyond(Bars bars)
        {
            this.bars = bars;
            var c = new Vector2(0.5f, 0.5f);
            for (int i = 0; i < Most; i++)
            {
                var m = marks[i] = new Mark { Root = Ui.Node("beyond", bars.Root.transform, Vector2.zero, Vector2.zero, new Vector2(Size, Size)) };
                m.Look = m.Root.gameObject.AddComponent<CanvasGroup>();
                m.Look.alpha = 0;
                m.Tip = Ui.Icn("arrow", m.Root, c, Vector2.zero, 34).rectTransform;
                m.Tip.GetComponent<Image>().color = new Color(1, 0.5f, 0.42f, 1);
                Ui.Pic("circle", m.Root, c, Vector2.zero, new Vector2(Size, Size), Ui.Ink);
                m.Ring = Ui.Pic("ring", m.Root, c, Vector2.zero, new Vector2(Size, Size), Alarm);
                m.Face = Ui.Pic("skull", m.Root, c, Vector2.zero, new Vector2(48, 48), Color.white);
                m.Root.gameObject.SetActive(false);
            }
        }

        public void Tick(World w, float dt)
        {
            foreach (var m in marks) m.On = false;
            if (!w.Dead)
                foreach (var e in w.Enemies)
                {
                    if (!e.Alive || !e.Angry || e.Damage <= 0 || e == w.Duel || V2.Dist(e.Pos, w.Pos) > Reach) continue;
                    Vector2 at = bars.ToUi(Gfx.W(e.Pos, 0.7f));
                    if (at.x > -Out && at.x < bars.Wide + Out) continue;
                    Mark mine = null, spare = null;
                    foreach (var m in marks) { if (m.Of == e) mine = m; else if (m.Of == null) spare = m; }
                    if (mine == null)
                    {
                        if (spare == null) continue;
                        mine = spare;
                        mine.Of = e; mine.Late = 0; mine.Y = at.y; mine.Beat = 0;
                        mine.Face.sprite = Ui.Icon(Hud.FoeFace(e.Def));
                    }
                    mine.On = true;
                    mine.Late += dt;
                    mine.Right = at.x > 0;
                    if (e.Windup > 0) mine.Beat = 1;
                    float y = Free(mine, at.y);
                    mine.Y = mine.Look.alpha <= 0 ? y : Mathf.MoveTowards(mine.Y, y, dt * 420);
                }
            foreach (var m in marks)
            {
                if (m.Of == null) continue;
                bool show = m.On && m.Late > Wait;
                m.Look.alpha = Mathf.MoveTowards(m.Look.alpha, show ? 1 : 0, dt * 6);
                bool on = m.Look.alpha > 0;
                if (m.Root.gameObject.activeSelf != on) m.Root.gameObject.SetActive(on);
                if (!on) { if (!m.On) m.Of = null; continue; }
                m.Beat = Mathf.MoveTowards(m.Beat, 0, dt * 3);
                float x = m.Right ? bars.Wide - Edge : Edge;
                m.Root.anchoredPosition = new Vector2(x, m.Y);
                m.Root.localScale = Vector3.one * (1 + 0.22f * Mathf.Sin(m.Beat * Mathf.PI));
                m.Ring.color = Color.Lerp(Alarm, Color.white, m.Beat * 0.6f);
                m.Tip.anchoredPosition = new Vector2(m.Right ? 33 : -33, 0);
                m.Tip.localRotation = Quaternion.Euler(0, 0, m.Right ? -90 : 90);
                bars.Taken.Add(x, m.Y, Size + 8, Size + 8, m);
            }
        }

        /// <summary>Ближайшая высота, где метка не ляжет на кнопку, табличку или другую метку.</summary>
        float Free(Mark m, float y)
        {
            float x = m.Right ? bars.Wide - Edge : Edge, half = Size * 0.5f + 2;
            y = Mathf.Clamp(y, 170, bars.High - 300);
            for (int i = 0; i < 15; i++)
            {
                float at = y + ((i & 1) == 0 ? -1 : 1) * ((i + 1) / 2) * Step;
                if (at < 150 || at > bars.High - 280 || bars.Taken.Covers(x - half, at - half, x + half, at + half, m)) continue;
                bool alone = true;
                foreach (var o in marks) if (o != m && o.On && o.Right == m.Right && Mathf.Abs(o.Y - at) < Size + 4) alone = false;
                if (alone) return at;
            }
            return y;
        }
    }
}
