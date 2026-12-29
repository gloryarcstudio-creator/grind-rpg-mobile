using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Что остаётся от ударов Титана: плиты, вставшие дыбом вокруг ямы, раскалённая земля в ней и комья, которые разлетаются.</summary>
    public partial class Fx
    {
        class Melt { public MeshRenderer Look; public float Age, Life, Size; public V2 At; }

        readonly List<Melt> melts = new List<Melt>();
        int melted;

        /// <summary>Земля накаляется под ударом и остывает за life секунд.</summary>
        public void Molten(V2 at, float size, float life)
        {
            Melt m = melts.Find(x => !x.Look.gameObject.activeSelf);
            if (m == null) melts.Add(m = new Melt { Look = NewPuddle("melt") });
            m.At = at; m.Age = 0; m.Life = life; m.Size = size;
            Puddle(m.Look, Coals, at, size, 0.045f + melted++ % 6 * 0.004f, 1, 0);
            m.Look.gameObject.SetActive(true);
        }

        void Melts(float dt)
        {
            foreach (var m in melts)
            {
                if (!m.Look.gameObject.activeSelf) continue;
                m.Age += dt;
                if (m.Age >= m.Life) { m.Look.gameObject.SetActive(false); continue; }
                float k = m.Age / m.Life;
                Puddle(m.Look, Coals, m.At, m.Size * Mathf.Min(1, 0.55f + m.Age * 5), m.Look.transform.position.y, 1 - k * k, Mathf.Clamp01(m.Age * 14) * Mathf.Clamp01((1 - k) * 3));
            }
        }

        /// <summary>Комья земли и камни взлетают из-под удара.</summary>
        void Clods(V2 at, float wide, int count, float up)
        {
            Color earth = GameRoot.DustColor(at);
            if (Quality.Level == Quality.Fast) count /= 2;
            for (int i = 0; i < count; i++)
            {
                Vector3 from = Gfx.W(at, 0.15f) + Around(wide * (0.3f + 0.5f * R), 0), way = from - Gfx.W(at);
                way.y = 0;
                float size = 0.07f + R * R * 0.12f;
                Heap.Add(from, way * (1.6f + R * 1.8f) + Around(0.6f, up * (0.5f + R * 0.7f)), new Vector3(size, size * (0.7f + R * 0.3f), size * (0.8f + R * 0.3f)), Fade(MeshKit.Shade(earth, 0.5f + R * 0.35f), 1), 1.1f + R * 0.8f, 0.85f, i % 4 == 0 ? 0.8f : 0, 17);
            }
        }

        /// <summary>Кулак ушёл в землю: яма, вокруг неё плиты дыбом.</summary>
        public void Dent(V2 at)
        {
            Sprout("big_dent", at, Quaternion.Euler(0, R * 360, 0), 0, 1.12f, 0.7f);
            Molten(at, 0.85f, 1.5f);
            Clods(at, 0.9f, 9, 5.5f);
        }

        /// <summary>Оба кулака разом: земля встаёт кольцами до самого края удара.</summary>
        public void Upheave(V2 at, float radius, bool hot = true)
        {
            Sprout("big_quake", at, Quaternion.Euler(0, R * 360, 0), 0, radius / 2.9f, 0.85f);
            if (hot) Molten(at, radius * 0.5f, 2.1f);
            Clods(at, radius * 0.6f, 18, 7.5f);
        }

        /// <summary>Рука прошла низом: дуга пыли и сорванной земли по ходу удара. way — куда она шла.</summary>
        public void Swept(V2 at, V2 dir, V2 way, bool hot = true)
        {
            Color earth = GameRoot.DustColor(at);
            int count = Quality.Level == Quality.Fast ? 7 : 14;
            for (int i = 0; i < count; i++)
            {
                float k = i / (count - 1f), side = (k - 0.42f) * 3.2f;
                V2 p = at + way * side + dir * (0.75f * (1 - side * side * 0.32f));
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(p, 0.15f + R * 0.25f), Gfx.W(way * (2.2f + 2.4f * k) + dir * 0.6f, 0.8f + R), 0.45f + R * 0.35f, 0.5f, 1.25f, Fade(earth, 0.6f), Fade(earth, 0), false, 0, 1.6f, R * 6, (R - 0.5f) * 2);
                if (hot && i % 2 == 0) Bits.Emit(Particles.Flame, Particles.Pose.Camera, Gfx.W(p, 0.4f + R * 0.5f), Gfx.W(way * (3 + 2 * k), 0.9f), 0.3f + R * 0.2f, 0.42f, 0.1f, new Color(1f, 0.62f, 0.16f, 0.9f), new Color(1f, 0.25f, 0.05f, 0), true);
            }
        }
    }
}
