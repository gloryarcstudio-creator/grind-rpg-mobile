using System;
using Ember.Core;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Ember.Game
{
    /// <summary>
    /// Как разгорается холодный очаг. Ведущий бьёт клинком по камню, из-под него летят искры, зола темнеет докрасна,
    /// показывается первый язычок, а по кругу с двух сторон бежит огонь. Когда концы встретятся, очаг вспыхивает.
    /// Отошёл раньше времени — круг гаснет и дымит.
    /// </summary>
    public class Tinder
    {
        const int Half = 12, All = Half * 2;
        const float Radius = 3.24f, Swing = 0.26f;
        /// <summary>Доли пути, на которых клинок бьёт по камню.</summary>
        static readonly float[] Blows = { 0.12f, 0.34f, 0.56f, 0.78f };
        static readonly Color Hot = new Color(1f, 0.86f, 0.5f, 1f), Warm = new Color(1f, 0.52f, 0.16f, 1f), Red = new Color(0.8f, 0.16f, 0.03f, 1f);

        readonly Particles bits;
        readonly GameObject root;
        readonly MeshRenderer[] arcs = new MeshRenderer[All];
        readonly float[] heat = new float[All];
        int swung, struck;
        float licks, flare, last;
        Vector3 at;

        /// <summary>Пора замахнуться: удар через столько секунд. Удар пришёлся.</summary>
        public Action<float> OnSwing;
        public Action<Vector3> OnSpark;

        /// <summary>Сколько пройдено: 0 — холодный, 1 — загорелся.</summary>
        public float Share { get; private set; }

        public Tinder(Transform parent, Particles bits)
        {
            this.bits = bits;
            root = new GameObject("tinder");
            root.transform.SetParent(parent, false);
            Mesh arc = Arc();
            for (int i = 0; i < All; i++)
            {
                arcs[i] = Gfx.Make("arc", arc, Gfx.Shine, root.transform, false);
                // нулевая дуга ближе к камере, дальше они ложатся по очереди вправо и влево
                float turn = 180 + (i % 2 == 0 ? 1 : -1) * (i / 2 + 0.5f) * 360f / All;
                arcs[i].transform.localRotation = Quaternion.Euler(0, turn, 0);
            }
            root.SetActive(false);
        }

        static float R { get { return Random.value; } }

        /// <summary>Кусочек круга: яркая жила и мягкий свет по обе стороны.</summary>
        static Mesh Arc()
        {
            var m = new MeshKit();
            const int steps = 3;
            float wide = Mathf.PI * 2 / All;
            float[] r = { Radius - 0.62f, Radius - 0.10f, Radius - 0.03f, Radius + 0.03f, Radius + 0.10f, Radius + 0.42f }, a = { 0, 0.34f, 1, 1, 0.34f, 0 };
            for (int s = 0; s < steps; s++)
                for (int k = 0; k + 1 < r.Length; k++)
                {
                    float from = (s / (float)steps - 0.5f) * wide, to = ((s + 1) / (float)steps - 0.5f) * wide;
                    Vector3 p = On(from, r[k]), q = On(from, r[k + 1]), u = On(to, r[k + 1]), v = On(to, r[k]);
                    Color near = new Color(1, 1, 1, a[k]), far = new Color(1, 1, 1, a[k + 1]);
                    m.Tri(p, q, u, near, far, far);
                    m.Tri(p, u, v, near, far, near);
                }
            return m.Build("tinder arc");
        }

        static Vector3 On(float angle, float r) { return new Vector3(Mathf.Sin(angle) * r, 0, Mathf.Cos(angle) * r); }

        /// <summary>Место на круге, до которого добежал огонь: side 1 справа, -1 слева.</summary>
        Vector3 Head(float share, int side) { return at + On(Mathf.PI + side * share * Mathf.PI, Radius); }

        /// <param name="share">Насколько очаг разгорелся, или меньше нуля, если его никто не разжигает.</param>
        public void Tick(float dt, float time, float share, Vector3 place)
        {
            bool on = share >= 0;
            if (on && Share <= 0 && flare <= 0) { at = place; swung = struck = 0; for (int i = 0; i < All; i++) heat[i] = 0; }
            if (!on && last > 0 && flare <= 0) Fizzle();
            last = Share = on ? share : 0;
            flare = Mathf.Max(0, flare - dt * 1.5f);
            if (on) Work(dt, share);
            bool any = false;
            for (int i = 0; i < All; i++)
            {
                bool lit = on && (i / 2 + 0.5f) / Half <= share;
                heat[i] = lit ? Mathf.MoveTowards(heat[i], 1, dt * 3) : flare > 0 ? flare : Mathf.MoveTowards(heat[i], 0, dt * 2.2f);
                bool seen = heat[i] > 0.01f;
                any |= seen;
                if (arcs[i].gameObject.activeSelf != seen) arcs[i].gameObject.SetActive(seen);
                if (!seen) continue;
                // только что занялся — белый, потом остывает до рыжего и дышит
                float young = lit ? Mathf.Clamp01(1.6f - (share * Half - i / 2) * 0.55f) : flare, beat = 0.82f + 0.12f * Mathf.Sin(time * 9 + i * 1.9f) + 0.06f * Mathf.Sin(time * 21 + i);
                Color c = Color.Lerp(Warm, Hot, young);
                Gfx.Color(arcs[i], new Color(c.r, c.g, c.b, heat[i] * beat * (0.7f + 0.3f * young)), Color.clear);
            }
            if (root.activeSelf != any) root.SetActive(any);
            if (!any) return;
            root.transform.position = at + Vector3.up * 0.09f;
            root.transform.localScale = Vector3.one * (flare > 0 && !on ? 1 + (1 - flare) * 0.32f : 1);
        }

        void Work(float dt, float share)
        {
            float lead = Swing / Content.HearthLightTime;
            if (swung < Blows.Length && share >= Blows[swung] - lead) { swung++; if (OnSwing != null) OnSwing(Swing); }
            if (struck < Blows.Length && share >= Blows[struck]) { struck++; Strike(struck / (float)Blows.Length); }
            licks -= dt;
            for (int guard = 0; licks <= 0 && guard < 4; guard++)
            {
                licks += 0.035f;
                for (int side = -1; side <= 1; side += 2)
                {
                    Vector3 head = Head(share, side), way = (Head(share + 0.02f, side) - head).normalized;
                    bits.Emit(Particles.Flame, Particles.Pose.Camera, head + new Vector3(0, 0.12f, 0), way * 0.5f + new Vector3(0, 0.9f + R * 0.6f, 0), 0.26f + R * 0.14f, 0.5f + R * 0.2f, 0.08f, new Color(1f, 0.62f, 0.2f, 0.85f), new Color(0.9f, 0.18f, 0.03f, 0.1f), true, 0, 0.4f, (R - 0.5f) * 0.6f);
                    if (R < 0.45f) bits.Emit(Particles.Spark, Particles.Pose.Along, head + new Vector3(0, 0.15f, 0), way * (2 + R * 2) + new Vector3((R - 0.5f) * 1.6f, 1.6f + R * 2, (R - 0.5f) * 1.6f), 0.32f + R * 0.2f, 0.2f, 0.04f, Hot, Red, true, 9);
                    // за бегущим концом остаются невысокие язычки
                    Vector3 back = Head(share * R, side);
                    if (R < 0.5f) bits.Emit(Particles.Flame, Particles.Pose.Camera, back + new Vector3(0, 0.10f, 0), new Vector3(0, 0.7f + R * 0.5f, 0), 0.3f + R * 0.16f, 0.26f + R * 0.16f, 0.05f, new Color(1f, 0.5f, 0.12f, 0.6f), new Color(0.85f, 0.14f, 0.02f, 0.08f), true, 0, 0.3f, (R - 0.5f) * 0.6f);
                }
                if (share > 0.08f && R < 0.30f)
                    bits.Emit(Particles.Puff, Particles.Pose.Camera, at + new Vector3((R - 0.5f) * 0.7f, 0.5f, (R - 0.5f) * 0.7f), new Vector3(0.15f, 0.9f + R * 0.5f, 0), 1.2f + R * 0.5f, 0.35f, 1.15f, new Color(0.42f, 0.38f, 0.38f, 0.26f), new Color(0.5f, 0.48f, 0.5f, 0), false, 0, 0, R * 6, 0.4f, 0.4f);
            }
            licks = Mathf.Max(licks, -0.05f);
        }

        /// <summary>Клинок лязгнул о камень: сноп искр, каждый следующий гуще.</summary>
        void Strike(float strong)
        {
            Vector3 from = at + new Vector3(0, 0.42f, -0.25f);
            bits.Emit(Particles.Glow, Particles.Pose.Camera, from, Vector3.zero, 0.16f, 1.1f + strong, 1.9f + strong, new Color(1f, 0.9f, 0.6f, 0.9f), new Color(1f, 0.45f, 0.1f, 0), true);
            for (int i = 8 + (int)(strong * 14); i > 0; i--)
            {
                float a = R * Mathf.PI * 2, out_ = 1.2f + R * 3.2f;
                bits.Emit(Particles.Spark, Particles.Pose.Along, from, new Vector3(Mathf.Cos(a) * out_, 2.2f + R * 3.6f, Mathf.Sin(a) * out_), 0.4f + R * 0.35f, 0.26f, 0.05f, new Color(1f, 0.92f, 0.62f, 1f), Red, true, 11);
            }
            if (OnSpark != null) OnSpark(from);
        }

        /// <summary>Очаг занялся: круг вспыхивает и расходится, из середины встаёт столб пламени.</summary>
        public void Flare(Vector3 place)
        {
            at = place;
            flare = 1;
            Share = last = 0;
            for (int i = 0; i < All; i++)
            {
                Vector3 way = On(i * Mathf.PI * 2 / All, 1);
                bits.Emit(Particles.Flame, Particles.Pose.Camera, at + way * Radius + new Vector3(0, 0.15f, 0), way * (1.4f + R) + new Vector3(0, 1.8f + R * 1.2f, 0), 0.42f + R * 0.2f, 0.75f + R * 0.3f, 0.1f, new Color(1f, 0.66f, 0.24f, 0.9f), new Color(0.9f, 0.16f, 0.03f, 0.05f), true, 0, 1.2f, (R - 0.5f) * 0.6f);
            }
            for (int i = 0; i < 12; i++)
                bits.Emit(Particles.Flame, Particles.Pose.Camera, at + new Vector3((R - 0.5f) * 0.8f, 0.5f + R * 0.5f, (R - 0.5f) * 0.6f), new Vector3((R - 0.5f) * 1.4f, 3.2f + R * 3f, 0), 0.4f + R * 0.3f, 1.2f + R * 0.5f, 0.2f, new Color(1f, 0.62f, 0.2f, 0.85f), new Color(0.9f, 0.16f, 0.03f, 0.05f), true, 0, 1.4f, (R - 0.5f) * 0.6f, (R - 0.5f) * 1.5f);
            for (int i = 0; i < 26; i++)
            {
                float a = R * Mathf.PI * 2, out_ = 1f + R * 2.6f;
                bits.Emit(Particles.Spark, Particles.Pose.Along, at + new Vector3(0, 0.8f, 0), new Vector3(Mathf.Cos(a) * out_, 4.5f + R * 4.5f, Mathf.Sin(a) * out_), 0.7f + R * 0.5f, 0.3f, 0.05f, Hot, Red, true, 9);
            }
        }

        /// <summary>Не дождался: огонь по кругу гаснет, остаётся дымок.</summary>
        void Fizzle()
        {
            for (int i = 0; i < All; i++)
                if (heat[i] > 0.1f) bits.Emit(Particles.Puff, Particles.Pose.Camera, at + On(Mathf.PI + (i % 2 == 0 ? 1 : -1) * (i / 2 + 0.5f) * Mathf.PI / Half, Radius) + new Vector3(0, 0.12f, 0), new Vector3(0.1f, 0.5f + R * 0.4f, 0), 0.8f + R * 0.4f, 0.28f, 0.8f, new Color(0.4f, 0.38f, 0.4f, 0.3f), new Color(0.5f, 0.5f, 0.52f, 0), false, 0, 0, R * 6, 0.4f, 0.3f);
        }
    }
}
