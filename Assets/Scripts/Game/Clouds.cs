using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Облака над неоткрытой частью карты. Все клубы идут одной сеткой за один вызов отрисовки,
    /// а у края листа клуб обрезается вместе со своей картинкой, поэтому маска не нужна.
    /// </summary>
    public class Clouds : MaskableGraphic
    {
        /// <summary>Сколько разных клубов на картинке: два ряда по два.</summary>
        public const int Kinds = 4;

        static Texture2D look;
        Atlas atlas;
        float metre, wave;
        V2 center = new V2(-999, -999);
        int turn = -1;

        public override Texture mainTexture { get { return look; } }

        public static void Load() { if (look == null) look = Resources.Load<Texture2D>("Atlas/clouds"); }

        public static Clouds Over(Transform parent, Atlas atlas, Vector2 size, float metre)
        {
            Load();
            var c = Ui.Node("clouds", parent, new Vector2(0.5f, 0.5f), Vector2.zero, size).gameObject.AddComponent<Clouds>();
            c.raycastTarget = false;
            c.atlas = atlas;
            c.metre = metre;
            return c;
        }

        /// <summary>Что сейчас в середине листа. С часами облака ещё и покачиваются.</summary>
        public void Show(V2 at, float time = 0)
        {
            if (V2.Dist(at, center) < 0.001f && turn == atlas.SkyTurn && time == wave) return;
            center = at;
            turn = atlas.SkyTurn;
            wave = time;
            SetVerticesDirty();
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            if (atlas == null) return;
            Vector2 half = rectTransform.sizeDelta * 0.5f;
            float wide = half.x / metre, high = half.y / metre, slack = Atlas.PuffSize * 0.75f;
            // Ряды идут с севера на юг, лишние даже не перебираются
            float top = Atlas.Y0 + Atlas.H;
            int from = Mathf.Max(0, Mathf.FloorToInt((top - center.y - high - slack) / Atlas.RowStep)), to = Mathf.Min(atlas.SkyRows - 1, Mathf.CeilToInt((top - center.y + high + slack) / Atlas.RowStep) + 1);
            int n = 0;
            for (int row = from; row <= to; row++)
                for (int col = 0; col < atlas.SkyCols; col++)
                {
                    int i = row * atlas.SkyCols + col;
                    Atlas.Puff p = atlas.Sky[i];
                    if (p.Now <= 0.02f) continue;
                    float r = p.Size * 0.5f * metre * (0.35f + 0.65f * p.Now);
                    float x = (p.At.x - center.x) * metre, y = (p.At.y - center.y) * metre;
                    if (wave > 0) { x += Mathf.Sin(wave * 0.45f + i * 1.7f) * 0.34f * metre; y += Mathf.Sin(wave * 0.37f + i * 2.9f) * 0.2f * metre; }
                    float x0 = Mathf.Max(x - r, -half.x), x1 = Mathf.Min(x + r, half.x), y0 = Mathf.Max(y - r, -half.y), y1 = Mathf.Min(y + r, half.y);
                    if (x1 - x0 < 0.5f || y1 - y0 < 0.5f) continue;
                    float u = (p.Kind % 2) * 0.5f, v = (p.Kind / 2) * 0.5f, k = 0.25f / r;
                    float u0 = u + (x0 - x + r) * k, u1 = u + (x1 - x + r) * k, v0 = v + (y0 - y + r) * k, v1 = v + (y1 - y + r) * k;
                    var tint = p.Tint;
                    tint.a = (byte)(255 * Mathf.Clamp01(p.Now * 2.4f));
                    vh.AddVert(new Vector3(x0, y0, 0), tint, new Vector2(u0, v0));
                    vh.AddVert(new Vector3(x0, y1, 0), tint, new Vector2(u0, v1));
                    vh.AddVert(new Vector3(x1, y1, 0), tint, new Vector2(u1, v1));
                    vh.AddVert(new Vector3(x1, y0, 0), tint, new Vector2(u1, v0));
                    vh.AddTriangle(n, n + 1, n + 2);
                    vh.AddTriangle(n + 2, n + 3, n);
                    n += 4;
                }
        }
    }
}
