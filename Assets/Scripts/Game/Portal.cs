using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Чёрное кольцо с рогатым черепом за кругом некроманта. Пока он жив, знаки тлеют красным. После победы загорается и ведёт в следующий круг.</summary>
    public class Portal
    {
        /// <summary>Радиус по середине кольца и высота его центра: те же числа, что в модели portal1.</summary>
        const float Radius = 2.1f;
        public const float Middle = 2.45f;
        static readonly Color ember = new Color(1f, 0.16f, 0.1f, 1f);

        readonly World world;
        readonly Particles bits;
        readonly Transform root;
        readonly MeshRenderer runes, halo;
        readonly MeshRenderer[] swirls = new MeshRenderer[3];
        readonly Color light;
        float power, sparkIn, gulp;
        /// <summary>Победа ещё показывается: портал ждёт, пока до него долетит камера.</summary>
        public bool Held;

        /// <summary>Насколько портал разгорелся, от 0 до 1.</summary>
        public float Power { get { return power; } }
        public Color Light { get { return light; } }
        public Vector3 Center { get { return root.position + new Vector3(0, Middle, 0); } }

        /// <summary>Придуманные знаки: ломаные линии, числа идут парами x и y.</summary>
        static readonly float[][][] signs =
        {
            new[]
            {
                new[] { 0, -0.26f, -0.16f, -0.1f, -0.17f, 0.03f, -0.06f, 0.14f, -0.03f, 0.29f, 0.09f, 0.16f, 0.08f, 0.05f, 0.16f, 0.1f, 0.18f, -0.06f, 0, -0.26f },
                new[] { 0, -0.17f, -0.06f, -0.08f, 0, 0.03f, 0.06f, -0.08f, 0, -0.17f },
            },
            new[]
            {
                new[] { -0.25f, 0, -0.1f, 0.13f, 0.1f, 0.13f, 0.25f, 0, 0.1f, -0.13f, -0.1f, -0.13f, -0.25f, 0 },
                new[] { 0, 0.05f, 0.05f, 0, 0, -0.05f, -0.05f, 0, 0, 0.05f },
            },
            new[] { new[] { 0.03f, 0, 0.03f, 0.06f, -0.05f, 0.07f, -0.1f, 0, -0.06f, -0.1f, 0.05f, -0.13f, 0.15f, -0.06f, 0.18f, 0.07f, 0.1f, 0.18f, -0.05f, 0.22f } },
        };

        public Portal(World world, Transform parent, Particles bits)
        {
            this.world = world;
            this.bits = bits;
            light = Mood.Of(world.Circle + 1).Gate;
            root = new GameObject("Portal").transform;
            root.SetParent(parent, false);
            root.position = Gfx.W(world.Map.Portal);
            power = world.Won ? 1 : 0;

            Vector3 mid = new Vector3(0, Middle, 0);
            Gfx.Make("portal", Models.Env("portal1").Mesh, Gfx.Solid, root);
            // Знаки светятся на каждом втором камне кольца: огонёк, глаз и спираль по очереди, верх смотрит наружу
            var rune = new MeshKit();
            for (int i = 0; i < 10; i++)
            {
                Quaternion turn = Quaternion.Euler(0, 0, (i * 2 + 0.5f) * 18f);
                foreach (float[] line in signs[i % signs.Length])
                    for (int n = 0; n + 3 < line.Length; n += 2)
                    {
                        Vector3 a = new Vector3(line[n + 1], -line[n], 0), d = new Vector3(line[n + 3], -line[n + 2], 0) - a;
                        rune.Box(mid + turn * (a + d * 0.5f + new Vector3(Radius + 0.03f, 0, -0.375f)), new Vector3(d.magnitude + 0.03f, 0.05f, 0.03f), Color.white, 1f, turn * Quaternion.Euler(0, 0, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg));
                    }
            }
            runes = Gfx.Make("runes", rune.Build("runes"), Gfx.Flat, root, false);

            // В кольце видно новый круг, а по краю крутятся два слоя рукавов
            for (int i = 0; i < swirls.Length; i++)
            {
                var k = new MeshKit();
                if (i > 0) Arms(k, i == 1 ? 5 : 7, i == 1 ? 2.6f : -3.4f);
                swirls[i] = Gfx.Make("swirl", i == 0 ? Vista.Glimpse(Mood.Of(world.Circle + 1), Radius - 0.25f) : k.Build("swirl"), i == 0 ? Gfx.Flat : Gfx.Shine, root, false);
                swirls[i].transform.localPosition = mid + new Vector3(0, 0, -0.03f * i);
            }
            var pool = new MeshKit();
            pool.Ring(0, 1.6f, 32, new Color(1, 1, 1, 0.5f), new Color(1, 1, 1, 0.22f));
            pool.Ring(1.6f, 4.2f, 32, new Color(1, 1, 1, 0.22f), new Color(1, 1, 1, 0));
            halo = Gfx.Make("portal light", pool.Build("portal light"), Gfx.Shine, root, false);
            halo.transform.localPosition = new Vector3(0, 0.06f, -1.1f);
        }

        /// <summary>Изогнутые рукава, которые сходятся к середине.</summary>
        static void Arms(MeshKit k, int count, float bend)
        {
            const int steps = 14;
            for (int n = 0; n < count; n++)
                for (int i = 0; i < steps; i++)
                {
                    float t0 = i / (float)steps, t1 = (i + 1) / (float)steps;
                    Color c0 = new Color(1, 1, 1, Glow(t0)), c1 = new Color(1, 1, 1, Glow(t1)), none = new Color(1, 1, 1, 0);
                    float a = n * Mathf.PI * 2 / count, w = Mathf.PI / count * 0.9f;
                    Vector3 p0 = Arm(a, t0, bend), p1 = Arm(a, t1, bend), q0 = Arm(a + w, t0, bend), q1 = Arm(a + w, t1, bend);
                    k.Tri(p0, p1, q1, c0, c1, none);
                    k.Tri(p0, q1, q0, c0, none, none);
                }
        }

        /// <summary>К середине рукава гаснут, чтобы не закрывать картину.</summary>
        static float Glow(float t) { return t * t * t * t * Mathf.Min(1, (1 - t) * 7) * 0.9f; }

        /// <summary>Кольцо проглотило бойца: вспышка и круг искр.</summary>
        public void Swallow()
        {
            gulp = 1;
            Color c = Color.Lerp(light, Color.white, 0.45f);
            for (int i = 0; i < 22; i++)
            {
                float a = i / 22f * Mathf.PI * 2;
                Vector3 side = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0);
                bits.Emit(Particles.Glow, Particles.Pose.Camera, Center + side * 0.5f + Vector3.back * 0.25f, side * (3.2f + Random.value) + Vector3.back * 0.8f, 0.45f + Random.value * 0.2f, 0.2f, 0.04f, c, new Color(c.r, c.g, c.b, 0), true);
            }
        }

        static Vector3 Arm(float a, float t, float bend)
        {
            float r = 0.12f + t * (Radius - 0.4f);
            a += (1 - t) * bend;
            return new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r);
        }

        public void Tick(float dt, float time, Vector3 focus)
        {
            bool near = (root.position - focus).sqrMagnitude < 24 * 24;
            if (root.gameObject.activeSelf != near) root.gameObject.SetActive(near);
            if (!near) return;
            power = Mathf.MoveTowards(power, world.Won && !Held ? 1 : 0, dt * 0.7f);
            gulp = Mathf.MoveTowards(gulp, 0, dt * 2.4f);
            bool on = power > 0.01f;
            float beat = 0.9f + Mathf.Sin(time * 2.6f) * 0.1f + gulp * 0.6f;
            Color c = light;
            Gfx.Color(runes, Color.Lerp(new Color(ember.r, ember.g, ember.b, 0.62f + 0.3f * Mathf.Sin(time * 1.7f)), new Color(Mathf.Lerp(c.r, 1, 0.35f), Mathf.Lerp(c.g, 1, 0.35f), Mathf.Lerp(c.b, 1, 0.35f), 0.35f + 0.65f * beat), power), Color.clear);
            for (int i = 0; i < swirls.Length; i++)
            {
                swirls[i].gameObject.SetActive(on);
                if (!on) continue;
                // Кольца лежат в плоскости земли, поэтому их ставим лицом к камере
                swirls[i].transform.localRotation = i == 0 ? Quaternion.identity : Quaternion.Euler(-90, 0, 0) * Quaternion.Euler(0, time * (i == 1 ? 70 : -46), 0);
                swirls[i].transform.localScale = Vector3.one * (power * (i == 0 ? 1 : 0.97f + Mathf.Sin(time * 3 + i * 2) * 0.03f + gulp * 0.05f));
                Color tint = i == 0 ? new Color(1 + gulp * 0.5f, 1 + gulp * 0.5f, 1 + gulp * 0.5f, 1) : i == 1 ? new Color(c.r, c.g, c.b, 0.7f) : new Color(1, 1, 1, 0.38f);
                Gfx.Color(swirls[i], tint, Color.clear);
            }
            halo.gameObject.SetActive(on);
            if (!on) return;
            Gfx.Color(halo, new Color(c.r, c.g, c.b, power * beat * 0.9f), Color.clear);

            sparkIn -= dt * power;
            for (int guard = 0; sparkIn <= 0 && guard < 4; guard++)
            {
                sparkIn += 0.05f;
                float a = Random.value * Mathf.PI * 2, r = Radius * (0.55f + Random.value * 0.5f);
                Vector3 side = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0), along = new Vector3(-Mathf.Sin(a), Mathf.Cos(a), 0);
                bits.Emit(Particles.Glow, Particles.Pose.Camera, Center + side * r + Vector3.back * 0.2f, along * 1.6f - side * 0.9f + Vector3.back * (0.3f + Random.value * 0.8f), 0.7f + Random.value * 0.6f, 0.13f, 0.02f, new Color(Mathf.Lerp(c.r, 1, 0.4f), Mathf.Lerp(c.g, 1, 0.4f), Mathf.Lerp(c.b, 1, 0.4f), 1), new Color(c.r, c.g, c.b, 0.2f), true, 0, 0.6f, 0, 0, 0.5f);
            }
        }
    }
}
