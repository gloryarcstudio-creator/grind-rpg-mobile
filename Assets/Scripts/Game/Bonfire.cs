using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Живой огонь из гранёных язычков: они тянутся вверх, опадают и покачиваются каждый сам по себе.
    /// Один и тот же огонь переезжает к ближнему очагу или лагерю, второго рядом не бывает.
    /// Искры, дым и мягкое свечение добавляют частицы.
    /// </summary>
    public class Bonfire
    {
        /// <summary>Каким быть пламени: высота, радиус кольца язычков, сдвиг середины на юг, висит ли над ним котёл.</summary>
        public struct Shape
        {
            public float Tall, Wide, South, Base;
            public bool Pot;
            public Shape(float tall, float wide, float south = 0, bool pot = false, float low = 0.10f) { Tall = tall; Wide = wide; South = south; Pot = pot; Base = low; }
        }

        static readonly Color[] Tones = { new Color(1, 0.80f, 0.62f, 1), new Color(1, 0.92f, 0.80f, 1), new Color(1, 0.70f, 0.52f, 1) };
        const int Around = 6, Front = 3, All = 1 + Around + Front;
        readonly Particles bits;
        readonly GameObject root;
        readonly Transform[] tongues = new Transform[All];
        readonly bool dead;
        float power, licks;

        /// <param name="dead">Мёртвое зелёное пламя нежити.</param>
        public Bonfire(Transform parent, Particles bits, bool dead = false)
        {
            this.bits = bits;
            this.dead = dead;
            root = new GameObject(dead ? "dead fire" : "fire");
            root.transform.SetParent(parent, false);
            Mesh mesh = Models.Env(dead ? "tongue1" : "tongue0").Mesh;
            for (int i = 0; i < All; i++)
            {
                MeshRenderer r = Gfx.Make("tongue", mesh, Gfx.Lit, root.transform, false);
                // дальние язычки краснее, передние светлее: пламя не сливается в одно пятно
                if (!dead) Gfx.Color(r, i == 0 || i > Around ? Color.white : Tones[i % 3], Color.clear);
                tongues[i] = r.transform;
            }
            root.SetActive(false);
        }

        static float R { get { return Random.value; } }

        /// <summary>Огонь только что занялся: из первого язычка вырастает во весь рост с перехлёстом.</summary>
        public void Kindle() { power = 0.3f; }

        public void Out() { if (root.activeSelf) root.SetActive(false); power = 1; }

        /// <param name="heat">Сила огня: 1 горит вовсю, 0 погас.</param>
        public void Burn(float dt, float time, Vector3 at, Shape shape, float heat)
        {
            if (!root.activeSelf) root.SetActive(true);
            power = Mathf.MoveTowards(power, 1, dt * 1.4f);
            float grown = power * power * (3 - 2 * power) + Mathf.Sin(power * Mathf.PI) * 0.35f, all = grown * heat;
            // молодой огонёк держится кучкой посередине, поверх дров, и только потом расходится вширь
            float young = Mathf.Clamp01((1 - heat) * 2);
            root.transform.position = at + new Vector3(0, shape.Base + 0.14f * young, -shape.South);
            for (int i = 0; i < All; i++)
            {
                bool core = i == 0, front = i > Around;
                float seed = i * 2.4f, a = core ? 0 : front ? -Mathf.PI / 2 + (i - Around - 2) * 0.85f : (i + 0.5f) * Mathf.PI * 2 / Around;
                float r = core ? 0 : shape.Wide * (front ? 1.12f : 0.72f) * (1 - 0.55f * young);
                // два ритма с разной скоростью: язычок то вытягивается, то приседает
                float beat = Mathf.Sin(time * (6.1f + i % 3 * 1.3f) + seed) * 0.17f + Mathf.Sin(time * (13.7f + i % 4) + seed * 1.7f) * 0.09f;
                float tall = shape.Tall * (core ? shape.Pot ? 0.62f : 1.12f : front ? 0.42f : shape.Pot ? 0.80f : 0.70f + 0.14f * (i % 2)) * (1 + beat);
                float girth = shape.Tall * (core ? 1.0f : front ? 0.50f : 0.72f) * (1 - beat * 0.7f);
                Transform t = tongues[i];
                t.localPosition = new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r);
                t.localScale = new Vector3(girth, tall, girth) * Mathf.Max(0.01f, all);
                // наклон: боковые язычки сходятся к середине, все вместе ложатся по ветру
                float sway = Mathf.Sin(time * 3.3f + seed) * 6, lean = core ? 0 : front ? 5 : shape.Pot ? -4 : 12;
                t.localRotation = Quaternion.Euler(-Mathf.Sin(a) * lean + sway * 0.6f, 0, Mathf.Cos(a) * lean - 4 + sway) * Quaternion.Euler(0, time * (i % 2 == 0 ? 34 : -27) + i * 57, 0);
            }
            Licks(dt, at + new Vector3(0, 0, -shape.South), shape, all);
        }

        void Licks(float dt, Vector3 at, Shape shape, float all)
        {
            licks -= dt;
            for (int guard = 0; licks <= 0 && guard < 4; guard++)
            {
                licks += 0.07f;
                float a = R * Mathf.PI * 2, r = Mathf.Sqrt(R) * shape.Wide * 0.8f;
                // язычок сорвался с пламени и тает
                bits.Emit(Particles.Flame, Particles.Pose.Camera, at + new Vector3(Mathf.Cos(a) * r, shape.Tall * (0.55f + R * 0.3f), Mathf.Sin(a) * r), new Vector3(-Mathf.Cos(a) * r * 0.6f, 1.2f + R * 0.9f, -Mathf.Sin(a) * r * 0.6f), 0.36f + R * 0.2f, (0.34f + R * 0.2f) * shape.Tall * all, 0.05f,
                    dead ? new Color(0.3f, 0.9f, 0.45f, 0.5f) : new Color(1f, 0.5f, 0.10f, 0.6f), dead ? new Color(0.05f, 0.5f, 0.3f, 0.1f) : new Color(0.9f, 0.15f, 0.03f, 0.12f), true, 0, 0.3f, (R - 0.5f) * 0.5f, (R - 0.5f) * 1.2f, 0.6f);
                if (R < 0.42f) bits.Emit(Particles.Glow, Particles.Pose.Camera, at + new Vector3((R - 0.5f) * 0.6f, 0.6f, (R - 0.5f) * 0.6f), new Vector3((R - 0.5f) * 0.8f, 1.5f + R * 1.6f, (R - 0.5f) * 0.8f), 1.1f + R, 0.075f, 0.03f,
                    dead ? new Color(0.6f, 1f, 0.7f, 1f) : new Color(1f, 0.75f, 0.35f, 1f), dead ? new Color(0.1f, 0.8f, 0.4f, 0.4f) : new Color(1f, 0.3f, 0.1f, 0.4f), true, 0, 0.4f, 0, 0, 2.2f);
                if (power >= 1 && all > 0.8f && R < 0.17f) bits.Emit(Particles.Puff, Particles.Pose.Camera, at + new Vector3(0, shape.Tall + 0.35f, 0), new Vector3(0.12f, 0.9f, 0), 1.8f, 0.45f, 1.5f,
                    shape.Pot ? new Color(0.85f, 0.86f, 0.9f, 0.15f) : new Color(0.2f, 0.18f, 0.2f, 0.16f), shape.Pot ? new Color(0.85f, 0.86f, 0.9f, 0f) : new Color(0.3f, 0.3f, 0.33f, 0f), false, 0, 0, R * 6, 0.4f, 0.5f);
            }
            licks = Mathf.Max(licks, -0.05f);
        }
    }
}
