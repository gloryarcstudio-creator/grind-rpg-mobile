using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Алтарь Титана и самоцветы. Самоцвет кружит вокруг своего хранителя, после победы улетает к отряду,
    /// а у алтаря встаёт в гнездо и зажигает свою дугу на полу. С седьмым статуя открывает глаза.
    /// </summary>
    public class Altar
    {
        /// <summary>Цвета самоцветов по порядку номеров.</summary>
        public static readonly Color[] Colors =
        {
            MeshKit.Hex(0xFF3B30), MeshKit.Hex(0xFF8A1E), MeshKit.Hex(0xFFD93A), MeshKit.Hex(0x4FD65A), MeshKit.Hex(0x59D9FF), MeshKit.Hex(0x4A6BFF), MeshKit.Hex(0xB55CFF)
        };

        class Gem
        {
            public Enemy Guard;
            public MeshRenderer Look, Empty, Arc, Aura;
            public Vector3 Socket, From, At;
            /// <summary>Полёт от 0 до 1, отрицательный — самоцвет никуда не летит. Home — летит в гнездо, а не к отряду.</summary>
            public float Fly = -1, Flash, SparkIn;
            public bool Home;
        }

        const float StatueAt = 3.7f, FlyTime = 0.55f;
        static readonly Color ember = new Color(1f, 0.55f, 0.16f, 1f);

        readonly World world;
        readonly Fx fx;
        readonly Transform root;
        readonly MeshRenderer eyes, heart, beam;
        readonly Gem[] gems = new Gem[Content.GemCount];
        float lit, wake, emberIn;

        public Altar(World world, Transform parent, Fx fx)
        {
            this.world = world;
            this.fx = fx;
            root = new GameObject("Altar").transform;
            root.SetParent(parent, false);
            root.position = Gfx.W(world.Map.Altar);
            Gfx.Make("stones", Models.Env("altar").Mesh, Gfx.Solid, root);
            Gfx.Make("titan statue", Models.Env("altar_titan").Mesh, Gfx.Solid, root).transform.localPosition = new Vector3(0, 0, StatueAt);
            eyes = Gfx.Make("eyes", Models.Env("altar_eyes").Mesh, Gfx.Flat, root, false);
            eyes.transform.localPosition = new Vector3(0, 0, StatueAt - 0.02f);

            var k = new MeshKit();
            k.Ring(0, 0.3f, 24, Color.white, new Color(1, 1, 1, 0.95f));
            k.Ring(0.3f, 0.9f, 24, new Color(1, 1, 1, 0.5f), new Color(1, 1, 1, 0));
            heart = Gfx.Make("heart", k.Build("altar heart"), Gfx.Flat, root, false);
            heart.transform.localPosition = new Vector3(0, 0.17f, 0);
            beam = Gfx.Make("beam", Beam(), Gfx.Shine, root, false);
            beam.transform.localPosition = new Vector3(0, 0.15f, 0);

            var ring = new MeshKit();
            ring.Ring(0, 0.72f, 28, new Color(1, 1, 1, 0.3f), new Color(1, 1, 1, 0.12f));
            ring.Ring(0.72f, 0.9f, 28, new Color(1, 1, 1, 0.12f), new Color(1, 1, 1, 0.95f));
            ring.Ring(0.9f, 1.1f, 28, new Color(1, 1, 1, 0.6f), new Color(1, 1, 1, 0));
            Mesh aura = ring.Build("guard ring"), stone = Models.Env("titan_gem").Mesh;

            for (int i = 0; i < gems.Length; i++)
            {
                var g = gems[i] = new Gem();
                foreach (var e in world.Enemies) if (e.Def.Gem == i + 1) g.Guard = e;
                bool brow = i == gems.Length - 1;
                g.Socket = brow ? root.position + new Vector3(0, 2f, StatueAt - 0.76f) : Gfx.W(world.Map.AltarStone(i), i % 3 == 1 ? 1.5f : 1.4f);
                Color c = Colors[i];
                g.Empty = Gfx.Make("socket", stone, Gfx.Lit, root, false);
                g.Empty.transform.position = g.Socket - Vector3.up * (brow ? 0 : 0.1f);
                g.Empty.transform.localScale = Vector3.one * 0.5f;
                Gfx.Color(g.Empty, new Color(c.r * 0.34f + 0.06f, c.g * 0.34f + 0.06f, c.b * 0.34f + 0.06f, 1), Color.clear);
                g.Look = Gfx.Make("gem", stone, Gfx.Lit, parent);
                g.Arc = Gfx.Make("arc", Arc(i), Gfx.Flat, root, false);
                g.Arc.transform.localPosition = new Vector3(0, 0.08f, 0);
                g.Aura = Gfx.Make("guard ring", aura, Gfx.Flat, parent, false);
            }
            lit = world.AltarLit ? 1 : 0;
        }

        /// <summary>Дуга самоцвета в щели между плитами: каждому своя седьмая часть круга, по порядку камней.</summary>
        static Mesh Arc(int gem)
        {
            var k = new MeshKit();
            float mid = (gem == 6 ? 0 : gem < 3 ? -126 + gem * 41 : gem * 41 - 79) * Mathf.Deg2Rad, half = (gem == 0 || gem == 5 ? 23 : gem == 6 ? 22 : 17) * Mathf.Deg2Rad;
            // Свет сидит в самой щели: светлая сердцевина, по бокам свой цвет, дальше мягкое зарево. К концам дуга гаснет
            Color own = Colors[gem], core = Color.Lerp(own, Color.white, 0.4f);
            const int steps = 14;
            for (int i = 0; i < steps; i++)
            {
                float a = mid - half + 2 * half * i / steps, b = mid - half + 2 * half * (i + 1) / steps;
                float ka = Mathf.Clamp01(Mathf.Min(i, steps - i) / 3f), kb = Mathf.Clamp01(Mathf.Min(i + 1, steps - i - 1) / 3f);
                Glow(k, a, b, 1.29f, 1.35f, 0.02f, Thin(core, ka), Thin(core, ka), Thin(core, kb), Thin(core, kb));
                Glow(k, a, b, 1.35f, 1.44f, 0.02f, Thin(core, ka), Thin(own, ka * 0.5f), Thin(core, kb), Thin(own, kb * 0.5f));
                Glow(k, a, b, 1.2f, 1.29f, 0.02f, Thin(own, ka * 0.5f), Thin(core, ka), Thin(own, kb * 0.5f), Thin(core, kb));
                Glow(k, a, b, 1.44f, 1.86f, 0.05f, Thin(own, ka * 0.5f), Thin(own, 0), Thin(own, kb * 0.5f), Thin(own, 0));
                Glow(k, a, b, 0.84f, 1.2f, 0.07f, Thin(own, 0), Thin(own, ka * 0.5f), Thin(own, 0), Thin(own, kb * 0.5f));
            }
            return k.Build("altar arc");
        }

        static Color Thin(Color c, float a) { return new Color(c.r, c.g, c.b, a); }

        static void Glow(MeshKit k, float a, float b, float inner, float outer, float y, Color aIn, Color aOut, Color bIn, Color bOut)
        {
            Vector3 p = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)), q = new Vector3(Mathf.Sin(b), 0, Mathf.Cos(b)), up = Vector3.up * y;
            k.Tri(p * inner + up, p * outer + up, q * outer + up, aIn, aOut, bOut);
            k.Tri(p * inner + up, q * outer + up, q * inner + up, aIn, bOut, bIn);
        }

        /// <summary>Столб света: лист лицом к камере, к бокам и кверху сходит на нет. Поворачивать его не надо, камера всегда смотрит с юга.</summary>
        static Mesh Beam()
        {
            var k = new MeshKit();
            const int across = 12, along = 14;
            for (int j = 0; j < along; j++)
                for (int i = 0; i < across; i++) { Ray(k, i, j, across, along); }
            return k.Build("altar beam");
        }

        static void Ray(MeshKit k, int i, int j, int across, int along)
        {
            Color ca, cb, cc, cd;
            Vector3 a = RayAt(i, j, across, along, out ca), b = RayAt(i + 1, j, across, along, out cb), c = RayAt(i + 1, j + 1, across, along, out cc), d = RayAt(i, j + 1, across, along, out cd);
            k.Tri(a, d, c, ca, cd, cc);
            k.Tri(a, c, b, ca, cc, cb);
        }

        static Vector3 RayAt(int i, int j, int across, int along, out Color c)
        {
            float u = i / (float)across * 2 - 1, v = j / (float)along, wide = Mathf.Lerp(0.5f, 1.05f, v), side = Mathf.Cos(u * Mathf.PI * 0.5f);
            c = new Color(1, 1, 1, side * side * (1 - v) * Mathf.Clamp01(v * 7));
            return new Vector3(u * wide, v * 6, 0);
        }

        /// <summary>Хранитель повержен: самоцвет летит к отряду.</summary>
        public void Found(int gem)
        {
            Gem g = gems[gem];
            g.From = g.At.sqrMagnitude > 0 ? g.At : Gfx.W(g.Guard.Pos, 1);
            g.Fly = 0;
            g.Home = false;
        }

        /// <summary>Самоцвет летит от отряда в своё гнездо.</summary>
        public void Put(int gem)
        {
            Gem g = gems[gem];
            g.From = Gfx.W(world.Pos, 1.5f);
            g.Fly = 0;
            g.Home = true;
        }

        public void Wake() { wake = 1; }

        public void Tick(float dt, float time, Vector3 focus)
        {
            bool near = (root.position - focus).sqrMagnitude < 26 * 26;
            if (root.gameObject.activeSelf != near) root.gameObject.SetActive(near);
            for (int i = 0; i < gems.Length; i++) Move(i, gems[i], dt, time, near);
            if (!near) return;

            wake = Mathf.MoveTowards(wake, 0, dt * 0.4f);
            lit = Mathf.MoveTowards(lit, world.AltarLit ? 1 : 0, dt * 1.2f);
            float part = world.GemsPlaced / (float)gems.Length, beat = 0.86f + Mathf.Sin(time * 3.1f) * 0.14f;
            Gfx.Color(eyes, Color.Lerp(new Color(0.17f, 0.15f, 0.2f, 1), new Color(1f, 0.72f + 0.12f * beat, 0.28f, 1), Mathf.Max(lit * (0.75f + 0.25f * beat), part * 0.25f)), Color.clear);
            heart.gameObject.SetActive(part > 0);
            if (part > 0) Gfx.Color(heart, new Color(1f, 0.6f + 0.2f * wake, 0.22f + 0.4f * wake, Mathf.Lerp(part * 0.6f, 1, lit) * beat), Color.clear);
            beam.gameObject.SetActive(lit > 0);
            if (lit > 0)
            {
                Gfx.Color(beam, new Color(1f, 0.6f, 0.25f, lit * (0.34f + 0.12f * beat + wake * 0.5f)), Color.clear);
                beam.transform.localScale = new Vector3(1 + wake * 1.6f, 1, 1 + wake * 1.6f);
            }
            emberIn -= dt * (lit + wake * 5);
            for (int guard = 0; emberIn <= 0 && lit > 0 && guard < 8; guard++)
            {
                emberIn += 0.09f;
                // Угли поднимаются из глаз статуи, с рогов и из круга
                float r = Random.value;
                Vector3 at = r < 0.4f ? root.position + new Vector3((Random.value < 0.5f ? -1 : 1) * 0.22f, 1.72f, StatueAt - 0.66f)
                    : r < 0.6f ? root.position + new Vector3((Random.value < 0.5f ? -1 : 1) * 0.88f, 2.95f, StatueAt - 0.3f)
                    : root.position + new Vector3((Random.value - 0.5f) * 0.6f, 0.2f, (Random.value - 0.5f) * 0.6f);
                fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3((Random.value - 0.5f) * 0.4f, 0.8f + Random.value * 1.4f, -0.1f), 0.8f + Random.value * 0.7f, 0.12f + 0.08f * wake, 0.02f, new Color(1f, 0.78f, 0.35f, 1f), new Color(1f, 0.35f, 0.08f, 0f), true, 0, 0.3f, 0, 0, 0.8f);
            }
        }

        void Move(int i, Gem g, float dt, float time, bool near)
        {
            Color c = Colors[i];
            bool held = !world.Gems[i] && g.Fly < 0, close = held && g.Guard.Alive && V2.Dist(g.Guard.Pos, world.Pos) < 20;
            float size = 1.35f;
            if (g.Fly >= 0)
            {
                g.Fly += dt / FlyTime;
                float k = Mathf.Clamp01(g.Fly), ease = k * k * (3 - 2 * k);
                g.At = Vector3.Lerp(g.From, g.Home ? g.Socket : Gfx.W(world.Pos, 1.2f), ease) + Vector3.up * (Mathf.Sin(k * Mathf.PI) * (g.Home ? 1.6f : 1.1f));
                size = g.Home ? 1.2f : 1.5f - k;
                fx.PetTrail(g.At, c, 0.3f, 0.3f);
                if (g.Fly >= 1)
                {
                    g.Fly = -1;
                    if (g.Home)
                    {
                        g.Flash = 1;
                        fx.Rise(g.Socket, c, 14, 0.3f);
                        fx.Bits.Emit(Particles.Star, Particles.Pose.Camera, g.Socket + Vector3.back * 0.5f, Vector3.zero, 0.28f, 0.6f, 1.9f, Color.white, new Color(c.r, c.g, c.b, 0.1f), true);
                    }
                }
            }
            else if (close)
            {
                float a = time * 1.9f + i * 2, r = g.Guard.Def.Radius + 0.5f;
                g.At = Gfx.W(g.Guard.Pos, Models.Enemy(g.Guard.Def).Height * g.Guard.Def.Scale * 0.72f + Mathf.Sin(time * 2.6f) * 0.08f) + new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r);
                g.SparkIn -= dt;
                if (g.SparkIn <= 0) { g.SparkIn = 0.07f; fx.PetTrail(g.At, c, 0.2f, 0.15f); }
            }
            bool placed = world.Placed[i] && g.Fly < 0;
            if (placed) { g.At = g.Socket + Vector3.up * (Mathf.Sin(time * 2 + i) * 0.035f); size = i == gems.Length - 1 ? 1.45f : 1.2f; }

            bool shown = g.Fly >= 0 || close || placed && near;
            if (g.Look.gameObject.activeSelf != shown) g.Look.gameObject.SetActive(shown);
            if (shown)
            {
                g.Look.transform.position = g.At;
                g.Look.transform.localRotation = Quaternion.Euler(0, time * (placed ? 40 : 120) + i * 40, placed ? 0 : 12);
                g.Look.transform.localScale = Vector3.one * (size * (1 + g.Flash * 0.5f));
                Gfx.Color(g.Look, new Color(c.r, c.g, c.b, 1), new Color(1, 1, 1, g.Flash * 0.8f + Mathf.Max(0, Mathf.Sin(time * 2.4f + i * 0.9f) - 0.8f)));
            }
            if (g.Aura.gameObject.activeSelf != close) g.Aura.gameObject.SetActive(close);
            if (close)
            {
                float r = (g.Guard.Def.Radius + 0.45f) * (1 + Mathf.Sin(time * 3 + i) * 0.04f);
                g.Aura.transform.position = Gfx.W(g.Guard.Pos, 0.055f);
                g.Aura.transform.localScale = new Vector3(r, 1, r);
                Gfx.Color(g.Aura, new Color(c.r, c.g, c.b, 0.85f), Color.clear);
            }
            if (!near) return;
            g.Flash = Mathf.MoveTowards(g.Flash, 0, dt * 2.2f);
            if (g.Empty.gameObject.activeSelf == placed) g.Empty.gameObject.SetActive(!placed);
            if (g.Arc.gameObject.activeSelf != placed) g.Arc.gameObject.SetActive(placed);
            float glow = 0.82f + Mathf.Sin(time * 2.6f - i * 0.9f) * 0.12f;
            if (placed) Gfx.Color(g.Arc, new Color(1 + g.Flash * 0.5f, 1 + g.Flash * 0.5f, 1 + g.Flash * 0.5f, Mathf.Min(1, glow + g.Flash)), Color.clear);
        }
    }
}
