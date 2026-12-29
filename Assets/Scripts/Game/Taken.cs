using System.Collections.Generic;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Места экрана, занятые кнопками, табличками и крупными словами. Полоски, имена и таймеры над полем не прячутся под ними наполовину:
    /// у тех, кто дерётся, полоска отходит в сторону, остальные надписи гаснут, пока место занято.
    /// Каждый, кто что-то показал, записывается сам, и список собирается заново каждый кадр.
    /// </summary>
    public class Taken
    {
        struct Spot { public float X0, Y0, X1, Y1; public object Of; }

        /// <summary>Столько можно зайти под чужой край: углы у табличек круглые, а у значков пустые поля.</summary>
        const float Slack = 5;
        List<Spot> now = new List<Spot>(), next = new List<Spot>();
        readonly List<float> tries = new List<float>();

        /// <summary>Всё, что записали с прошлого раза, с этой минуты занято.</summary>
        public void Turn() { List<Spot> old = now; now = next; next = old; next.Clear(); }

        /// <summary>Записывает место: середина и размер в единицах интерфейса от левого нижнего угла экрана. of — табличка, которая его заняла: сама себе она не мешает.</summary>
        public void Add(float x, float y, float wide, float tall, object of = null) { next.Add(new Spot { X0 = x - wide * 0.5f, X1 = x + wide * 0.5f, Y0 = y - tall * 0.5f, Y1 = y + tall * 0.5f, Of = of }); }

        /// <summary>Надпись, занимающая этот прямоугольник, оказалась бы под чем-то.</summary>
        public bool Covers(float x0, float y0, float x1, float y1, object me = null)
        {
            for (int i = 0; i < now.Count; i++)
            {
                Spot s = now[i];
                if (me != null && s.Of != null) continue;
                if (x0 < s.X1 - Slack && x1 > s.X0 + Slack && y0 < s.Y1 - Slack && y1 > s.Y0 + Slack) return true;
            }
            // Табличка уступает другой табличке, только если та уже встала в этом кадре: иначе погасли бы обе и замигали
            for (int i = 0; me != null && i < next.Count; i++)
            {
                Spot s = next[i];
                if (s.Of != null && s.Of != me && x0 < s.X1 - Slack && x1 > s.X0 + Slack && y0 < s.Y1 - Slack && y1 > s.Y0 + Slack) return true;
            }
            return false;
        }

        /// <summary>На сколько отойти вбок, чтобы надпись была видна целиком. false — рядом места нет. wide — ширина экрана, most — дальше не отходить.</summary>
        public bool Aside(float x0, float y0, float x1, float y1, float wide, float most, out float shift, object me = null)
        {
            shift = 0;
            if (x0 >= 0 && x1 <= wide && !Covers(x0, y0, x1, y1, me)) return true;
            tries.Clear();
            tries.Add(-x0);
            tries.Add(wide - x1);
            for (int i = 0; i < now.Count; i++)
            {
                Spot s = now[i];
                if (me != null && s.Of != null) continue;
                if (y0 >= s.Y1 - Slack || y1 <= s.Y0 + Slack) continue;
                tries.Add(s.X0 - x1);
                tries.Add(s.X1 - x0);
            }
            float best = most;
            bool found = false;
            foreach (float t in tries)
            {
                if (Mathf.Abs(t) >= best || x0 + t < -0.5f || x1 + t > wide + 0.5f || Covers(x0 + t, y0, x1 + t, y1, me)) continue;
                best = Mathf.Abs(t);
                shift = t;
                found = true;
            }
            return found;
        }
    }
}
