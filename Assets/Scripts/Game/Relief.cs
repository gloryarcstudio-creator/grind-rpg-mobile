using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Объём крупных надписей: буквы сверху светлее, снизу гуще, под ними виден торец, и всё обведено чернилами.
    /// Вешается в Ui.Label на всё, что крупнее Ui.Grand. Сетку пересобирает только новая надпись или новый цвет.
    /// Те же числа стоят в relief() в tools/WebPreview/wwwroot/host.js.
    /// </summary>
    public class Relief : BaseMeshEffect
    {
        const int Around = 8;
        const float RimLeast = 1.5f, RimShare = 0.035f, DropShare = 0.07f, Ascent = 0.935f, Tall = 0.72f, InkAlpha = 0.95f;
        static readonly List<UIVertex> from = new List<UIVertex>(), to = new List<UIVertex>();

        public override void ModifyMesh(VertexHelper mesh)
        {
            var text = graphic as Text;
            if (!IsActive() || text == null || mesh.currentVertCount == 0) return;
            from.Clear();
            to.Clear();
            mesh.GetUIVertexStream(from);
            float size = text.fontSize, rim = RimLeast + size * RimShare, drop = size * DropShare;
            // Чернила: кольцо вокруг букв и нижняя его половина ещё раз под торцом
            for (int i = 0; i < Around; i++)
            {
                float a = i * Mathf.PI * 2 / Around, x = Mathf.Cos(a) * rim, y = Mathf.Sin(a) * rim;
                Copy(x, y, Ui.Ink, InkAlpha);
                if (y < 0.01f) Copy(x, y - drop, Ui.Ink, InkAlpha);
            }
            Color own = from[0].color;
            Copy(0, -drop, Deep(own), 1);
            Color up = Up(own), low = Low(own);
            IList<UILineInfo> lines = text.cachedTextGenerator.lines;
            float unit = 1 / text.pixelsPerUnit;
            int line = 0;
            for (int i = 0; i < from.Count; i++)
            {
                UIVertex v = from[i];
                // Буква — шесть вершин подряд: строку ищем один раз на букву, по её середине
                if (i % 6 == 0 && i + 5 < from.Count)
                {
                    float mid = (from[i].position.y + from[i + 2].position.y) * 0.5f;
                    line = 0;
                    while (line + 1 < lines.Count && lines[line + 1].topY * unit > mid) line++;
                }
                float foot = line < lines.Count ? lines[line].topY * unit - Ascent * size : 0;
                Color c = Color.Lerp(low, up, Mathf.Clamp01((v.position.y - foot) / (Tall * size)));
                c.a = own.a;
                v.color = c;
                to.Add(v);
            }
            mesh.Clear();
            mesh.AddUIVertexTriangleStream(to);
        }

        void Copy(float x, float y, Color color, float share)
        {
            for (int i = 0; i < from.Count; i++)
            {
                UIVertex v = from[i];
                Color c = color;
                c.a = v.color.a / 255f * share;
                v.position += new Vector3(x, y, 0);
                v.color = c;
                to.Add(v);
            }
        }

        // Тёплые цвета книзу уходят в медь, холодные и белый — в синеву
        static float Warm(Color c) { return Mathf.Clamp01((c.r - c.b) * 1.5f); }
        static Color Mix(Color c, float r0, float g0, float b0, float r1, float g1, float b1)
        {
            float w = Warm(c);
            return new Color(c.r * Mathf.Lerp(r0, r1, w), c.g * Mathf.Lerp(g0, g1, w), c.b * Mathf.Lerp(b0, b1, w), c.a);
        }
        static Color Up(Color c) { return Color.Lerp(c, new Color(1, 1, 1, c.a), 0.5f); }
        static Color Low(Color c) { return Mix(c, 0.76f, 0.86f, 0.98f, 0.98f, 0.8f, 0.5f); }
        static Color Deep(Color c) { return Mix(c, 0.36f, 0.44f, 0.6f, 0.62f, 0.34f, 0.2f); }
    }
}
