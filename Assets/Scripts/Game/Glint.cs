using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Блик, который изредка пробегает по главной кнопке, дорогому портрету или клетке, как по стеклу.
    /// Косая полоса лежит одной картинкой, а по форме кнопки её режут строки сетки, поэтому маска не нужна:
    /// в скруглённых углах строки короче. Все блики идут по одним часам, каждый следующий чуть позже соседа.
    /// </summary>
    public class Glint : MaskableGraphic
    {
        /// <summary>Как часто, как быстро в точках макета за секунду и насколько сосед отстаёт.</summary>
        const float Every = 4.6f, Pace = 620, Behind = 0.24f, First = 0.7f;
        const int Turns = 4; // на сколько строк режется угол

        static readonly List<Glint> live = new List<Glint>();
        static Texture2D look;
        static int born;

        float round, wait, run = -1, trip;
        Color32 tone;
        Vector2 half;

        public override Texture mainTexture { get { return look; } }

        /// <summary>По какой вещи бежит блик. inset — сколько отступить от её края, round — радиус угла того, что осталось.</summary>
        public static Glint On(Graphic host, float inset, float round, float strength)
        {
            if (look == null) look = Ui.Icon("sheen").texture;
            Vector2 size = host.rectTransform.sizeDelta - new Vector2(inset * 2, inset * 2);
            var g = Ui.Node("glint", host.transform, new Vector2(0.5f, 0.5f), Vector2.zero, size).gameObject.AddComponent<Glint>();
            g.raycastTarget = false;
            g.tone = new Color32(255, 255, 255, (byte)(255 * strength));
            g.half = size * 0.5f;
            g.round = Mathf.Min(round, g.half.y);
            g.trip = (size.x + size.y) / Pace + 0.12f;
            if (live.Count == 0) born = 0;
            g.wait = First + born++ % 8 * Behind;
            live.Add(g);
            return g;
        }

        /// <summary>Блик сразу: кнопку только что нажали.</summary>
        public void Now() { run = 0; }

        public static void Step(float dt)
        {
            for (int i = live.Count - 1; i >= 0; i--)
            {
                Glint g = live[i];
                if (g == null) { live.RemoveAt(i); continue; }
                if (g.gameObject.activeInHierarchy) g.Tick(dt);
            }
        }

        void Tick(float dt)
        {
            if (run < 0)
            {
                if (Flow.Still || Quality.Level == Quality.Fast) return; // слабому телефону лишняя сборка окна ни к чему
                wait -= dt;
                if (wait > 0) return;
                run = 0;
            }
            run += dt / trip;
            if (run >= 1) { run = -1; wait = Every; }
            SetVerticesDirty();
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            if (run < 0 || half.x <= 0) return;
            float wide = half.y * 2, x = Mathf.Lerp(-half.x - wide, half.x, run); // полоса квадратная: её наклон не зависит от длины кнопки
            int n = 0;
            float y = -half.y;
            for (int i = 0; i < Turns; i++) Row(vh, ref y, -half.y + round * Rise(i + 1), x, wide, ref n);
            Row(vh, ref y, half.y - round, x, wide, ref n);
            for (int i = Turns - 1; i >= 0; i--) Row(vh, ref y, half.y - round * Rise(i), x, wide, ref n);
        }

        /// <summary>Высота i-й строки угла в долях радиуса: у самого края строки тоньше, там дуга круче уходит вбок.</summary>
        static float Rise(int i) { float t = i / (float)Turns; return t * t; }

        void Row(VertexHelper vh, ref float from, float to, float x, float wide, ref int n)
        {
            float y0 = from, y1 = to;
            from = to;
            if (y1 - y0 < 0.01f) return;
            float mid = Mathf.Max(0, Mathf.Abs((y0 + y1) * 0.5f) - half.y + round), edge = half.x - round + Mathf.Sqrt(Mathf.Max(0, round * round - mid * mid));
            float x0 = Mathf.Max(x, -edge), x1 = Mathf.Min(x + wide, edge);
            if (x1 - x0 < 0.5f) return;
            float u0 = (x0 - x) / wide, u1 = (x1 - x) / wide, v0 = (y0 + half.y) / wide, v1 = (y1 + half.y) / wide;
            vh.AddVert(new Vector3(x0, y0, 0), tone, new Vector2(u0, v0));
            vh.AddVert(new Vector3(x0, y1, 0), tone, new Vector2(u0, v1));
            vh.AddVert(new Vector3(x1, y1, 0), tone, new Vector2(u1, v1));
            vh.AddVert(new Vector3(x1, y0, 0), tone, new Vector2(u1, v0));
            vh.AddTriangle(n, n + 1, n + 2);
            vh.AddTriangle(n + 2, n + 3, n);
            n += 4;
        }
    }
}
