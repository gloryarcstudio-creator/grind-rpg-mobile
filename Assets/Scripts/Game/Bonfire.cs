using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Живой огонь из трёх рисованных листов (EmberBlaze.shader): дальний красный и высокий, средний и передний светлый, языки бегут вверх сами.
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

        readonly Particles bits;
        readonly GameObject root;
        readonly MeshRenderer[] sheets = new MeshRenderer[3];
        readonly bool dead;
        float power, licks;

        /// <param name="dead">Мёртвое зелёное пламя нежити.</param>
        public Bonfire(Transform parent, Particles bits, bool dead = false)
        {
            this.bits = bits;
            this.dead = dead;
            root = new GameObject(dead ? "dead fire" : "fire");
            root.transform.SetParent(parent, false);
            for (int i = 0; i < sheets.Length; i++) sheets[i] = Flame.Make(root.transform);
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
            float side = (shape.Wide * 1.15f + shape.Tall * 0.17f) * (1 - 0.35f * young);
            bool plain = Quality.Level == Quality.Fast;
            for (int i = 0; i < sheets.Length; i++)
            {
                // среднему листу на слабой графике отдыхать: дальний и передний держат весь рисунок
                bool rest = plain && i == 1;
                if (sheets[i].gameObject.activeSelf == rest) sheets[i].gameObject.SetActive(!rest);
                if (rest) continue;
                // два ритма с разной скоростью: пламя то вытягивается, то приседает
                float beat = Mathf.Sin(time * (3.1f + i * 1.3f) + i * 2.4f) * 0.06f + Mathf.Sin(time * (7.7f + i) + i * 4f) * 0.035f;
                float tall = shape.Tall * (i == 0 ? shape.Pot ? 1.32f : 1.36f : i == 1 ? shape.Pot ? 0.92f : 1.08f : shape.Pot ? 0.66f : 0.74f) * (1 + beat);
                Transform t = sheets[i].transform;
                t.localPosition = new Vector3((i - 1) * shape.Wide * 0.12f, 0, (1 - i) * shape.Wide * 0.62f);
                t.localScale = new Vector3(side * (i == 0 ? 1f : i == 1 ? 0.86f : 0.74f) * (1 - beat * 0.6f), tall, 1) * Mathf.Max(0.01f, all);
                Flame.Paint(sheets[i], dead ? Flame.Dead : Flame.Warm, i, i * 0.37f + 0.11f);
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
