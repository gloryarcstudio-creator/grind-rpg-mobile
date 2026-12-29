using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Рыба в лесном озере и в оазисе: плавает под водой кругами, от шагов на берегу и причале удирает, а время от времени
    /// выпрыгивает и поднимает брызги. Только для глаз: поймать её нельзя.
    /// </summary>
    public class Fishes
    {
        class Fish
        {
            public MeshRenderer Top, Body; // вид сверху сквозь воду и сама рыба в воздухе
            public float Angle, Phase, Speed, Size, Wag, Leap = -1, Yaw, Drip;
            public Vector3 From, To;
            public int Coat;
        }

        class Round { public MeshRenderer Look; public Vector3 At; public float Age, Size, Wait; }

        class Coat { public Color Back, Patch, Belly; public float Seen = 0.96f; public Mesh[] Tops, Bodies; }

        /// <summary>Окраска: пёстрые карпы в озере, золотые рыбки в оазисе, тёмные большие рыбы подо льдом перевала.</summary>
        static readonly Coat[] coats =
        {
            new Coat { Back = MeshKit.Hex(0xFF7A2A), Patch = MeshKit.Hex(0xFFF3E2), Belly = MeshKit.Hex(0xFFE2B8) },
            new Coat { Back = MeshKit.Hex(0xFFF0DC), Patch = MeshKit.Hex(0xF0522C), Belly = MeshKit.Hex(0xFFFFFF) },
            new Coat { Back = MeshKit.Hex(0xFFC93C), Patch = MeshKit.Hex(0xFF9A3C), Belly = MeshKit.Hex(0xFFF6D8) },
            new Coat { Back = MeshKit.Hex(0x0E3558), Patch = MeshKit.Hex(0x1A4A70), Belly = MeshKit.Hex(0x1A4A70), Seen = 0.62f } // подо льдом видно только тёмную спину
        };

        const int School = 5, Bends = 5;
        const float Near = 15, Far = 11, Air = 0.85f, High = 0.95f, Jump = 1.5f;

        readonly World world;
        readonly Transform stage;
        readonly Particles bits;
        readonly Sfx sfx;
        readonly Fish[] fish = new Fish[School];
        readonly Round[] rounds = new Round[6];
        readonly Pond[] pools;
        Pond pool;
        float leapIn = 3;
        int turn;

        /// <summary>Прыгать пора сейчас же, для проверки.</summary>
        public void Call() { leapIn = 0; }

        static float R { get { return Random.value; } }

        public Fishes(World world, Transform stage, Particles bits, Sfx sfx)
        {
            this.world = world; this.stage = stage; this.bits = bits; this.sfx = sfx;
            sfx.Load("splash");
            // Замёрзшее зеркало в логове Хозяина Стужи: круг, в котором тоже плавают
            V2 rink = world.Map.Courts.Find(c => c.Land == 2).At;
            pools = new[] { Map.Lake, Map.Spring, Map.Ice, new Pond { Ice = true, Mid = rink, At = new[] { rink }, R = new[] { 4.9f } } };
        }

        public void Tick(float dt, V2 eye)
        {
            Pond here = null;
            if (!world.InTower) foreach (var p in pools) if (p.Dist(eye) < (here == null ? p.Ice ? Far : Near : here.Dist(eye))) here = p;
            if (here != pool) Move(here);
            foreach (var r in rounds) if (r != null && r.Look.gameObject.activeSelf) Spread(r, dt);
            if (pool == null) return;
            leapIn -= dt;
            foreach (var f in fish)
            {
                if (f.Leap >= 0) Fly(f, dt);
                else Swim(f, dt);
            }
        }

        /// <summary>Отряд подошёл к другой воде или ушёл от этой.</summary>
        void Move(Pond to)
        {
            pool = to;
            for (int i = 0; i < School; i++)
            {
                Fish f = fish[i];
                if (f == null)
                {
                    if (pool == null) continue;
                    fish[i] = f = new Fish { Top = Gfx.Make("fish below", Tops(coats[0])[2], Gfx.Flat, stage, false), Body = Gfx.Make("fish", Bodies(coats[0])[2], Gfx.Lit, stage) };
                    f.Phase = R * 9;
                }
                f.Leap = -1;
                f.Top.gameObject.SetActive(pool != null);
                f.Body.gameObject.SetActive(false);
                if (pool == null) continue;
                f.Coat = pool.Ice ? 3 : pool == Map.Spring ? 2 : i % 2;
                f.Angle = i * 6.283f / School + R * 0.5f;
                f.Size = pool.Ice ? 0.95f + R * 0.5f : pool == Map.Spring ? 0.66f + R * 0.18f : 0.7f + R * 0.24f;
                f.Speed = 0.5f;
                f.Top.transform.localScale = f.Body.transform.localScale = Vector3.one * f.Size;
            }
        }

        /// <summary>Путь под водой: круг, который то ближе к берегу, то к середине, но не там, где уже видно дно.</summary>
        Vector3 Way(Fish f, float a)
        {
            float rim = pool.Rim(a), far = Mathf.Min(rim - 0.75f, rim * (0.62f + 0.2f * Mathf.Sin(a * 2 + f.Phase) + 0.08f * Mathf.Sin(a * 5 + f.Phase * 3)));
            return Gfx.W(pool.Mid, 0.05f) + new Vector3(Mathf.Cos(a) * far, 0, Mathf.Sin(a) * far);
        }

        void Swim(Fish f, float dt)
        {
            Vector3 at = Way(f, f.Angle);
            float away = V2.Dist(new V2(at.x, at.z), world.Pos), want = away < 2.4f ? 2.4f : 0.45f + 0.2f * Mathf.Sin(f.Phase * 0.7f);
            f.Speed = Mathf.MoveTowards(f.Speed, want, dt * (want > f.Speed ? 9 : 1.2f));
            f.Phase += dt;
            Vector3 next = Way(f, f.Angle + 0.05f), step = next - at;
            f.Angle += 0.05f * f.Speed * dt / Mathf.Max(0.01f, step.magnitude);
            f.Wag += dt * (3 + f.Speed * 7);
            f.Yaw = Mathf.Atan2(step.x, step.z) * Mathf.Rad2Deg;
            Bend(f.Top, Tops(coats[f.Coat]), f.Wag);
            f.Top.transform.position = at;
            f.Top.transform.rotation = Quaternion.Euler(0, f.Yaw + 7 * Mathf.Sin(f.Wag), 0);
            if (leapIn > 0 || away < 1.6f || away > 9 || pool.Ice) return;
            Vector3 to = at + step.normalized * Jump;
            if (!Open(at) || !Open(to) || !Open((at + to) * 0.5f)) return;
            leapIn = 5 + R * 6;
            f.Leap = 0; f.From = at; f.To = to; f.Drip = 0;
            f.Top.gameObject.SetActive(false);
            f.Body.gameObject.SetActive(true);
            Splash(at, 0.7f);
        }

        /// <summary>Чистая вода: не под причалом, не под лодкой и не у самого берега.</summary>
        bool Open(Vector3 at)
        {
            var p = new V2(at.x, at.z);
            if (pool.Dist(p) > -0.6f) return false;
            for (int i = 0; i < 4; i++) if (Map.OnPier(p + new V2(i < 2 ? 0.5f : -0.5f, i % 2 == 0 ? 0.9f : -0.5f))) return false;
            foreach (var s in world.Map.Sights) if (V2.Dist(s.At, p) < 1.6f && !Map.OnPier(s.At)) return false;
            return true;
        }

        void Fly(Fish f, float dt)
        {
            f.Leap += dt / Air;
            f.Wag += dt * 26;
            float k = Mathf.Clamp01(f.Leap), rise = High * f.Size * 1.5f;
            Vector3 at = Vector3.Lerp(f.From, f.To, k);
            at.y = 4 * rise * k * (1 - k) - 0.08f;
            float tilt = Mathf.Atan2(4 * rise * (1 - 2 * k), Jump) * Mathf.Rad2Deg;
            Bend(f.Body, Bodies(coats[f.Coat]), f.Wag);
            f.Body.transform.position = at;
            f.Body.transform.rotation = Quaternion.Euler(-tilt, f.Yaw, 24 * Mathf.Sin(k * 5));
            f.Drip -= dt;
            if (f.Drip <= 0 && k < 0.7f) { f.Drip = 0.05f; Drop(at, new Vector3((R - 0.5f) * 0.5f, 0.2f, (R - 0.5f) * 0.5f), 0.1f); }
            if (f.Leap < 1) return;
            f.Leap = -1;
            f.Body.gameObject.SetActive(false);
            f.Top.gameObject.SetActive(true);
            // Дальше плывёт оттуда, где нырнула
            f.Angle = Mathf.Atan2(f.To.z - pool.Mid.y, f.To.x - pool.Mid.x);
            f.Speed = 1.6f;
            Splash(f.To, 1);
        }

        /// <summary>Брызги венчиком и два круга по воде.</summary>
        void Splash(Vector3 at, float power)
        {
            at.y = 0.06f;
            for (int i = 0; i < 20; i++)
            {
                float a = (i + R * 0.7f) * 6.283f / 20, out1 = (0.5f + R * 0.8f) * power;
                Drop(at, new Vector3(Mathf.Cos(a) * out1, (1.7f + R * 1.7f) * power, Mathf.Sin(a) * out1), 0.14f + R * 0.13f);
            }
            bits.Emit(Particles.Haze, Particles.Pose.Camera, at + Vector3.up * 0.12f, new Vector3(0, 0.6f, 0), 0.32f, 0.35f * power, 1f * power, new Color(0.95f, 1, 1, 0.75f), new Color(0.85f, 1, 1, 0), false, 0, 1, R * 6);
            Ring(at, 1.05f * power, 0);
            Ring(at, 0.7f * power, 0.16f);
            sfx.Play("splash", new V2(at.x, at.z), 1.15f - 0.2f * power, 0.4f * power);
        }

        void Drop(Vector3 at, Vector3 way, float size)
        {
            bits.Emit(Particles.Glow, Particles.Pose.Camera, at, way, 0.34f + way.y * 0.13f, size, size * 0.6f, new Color(0.9f, 1, 1, 1), new Color(0.6f, 0.9f, 1, 0.7f), false, 8);
        }

        void Ring(Vector3 at, float size, float wait)
        {
            Round r = rounds[turn = (turn + 1) % rounds.Length];
            if (r == null) rounds[turn] = r = new Round { Look = Gfx.Make("water ring", Circle(), Gfx.Flat, stage, false) };
            r.At = at; r.Size = size; r.Age = 0; r.Wait = wait;
            r.Look.gameObject.SetActive(true);
            Spread(r, 0);
        }

        void Spread(Round r, float dt)
        {
            r.Wait -= dt;
            if (r.Wait <= 0) r.Age += dt / 1.3f;
            if (r.Age >= 1) { r.Look.gameObject.SetActive(false); return; }
            float k = 1 - (1 - r.Age) * (1 - r.Age), wide = Mathf.Lerp(0.12f, 1, k) * r.Size;
            r.Look.transform.position = new Vector3(r.At.x, 0.055f, r.At.z);
            r.Look.transform.localScale = new Vector3(wide, 1, wide);
            Gfx.Color(r.Look, new Color(1, 1, 1, r.Wait > 0 ? 0 : (1 - r.Age) * 0.9f), Color.clear);
        }

        // ---------- Сетки ----------
        static Mesh circle;
        static Mesh Circle()
        {
            if (circle != null) return circle;
            var m = new MeshKit();
            Color line = new Color(0.95f, 1, 1, 0.9f), gone = new Color(0.95f, 1, 1, 0), dark = new Color(0.02f, 0.25f, 0.4f, 0.28f);
            m.Ring(0.66f, 0.86f, 36, gone, dark);
            m.Ring(0.84f, 0.91f, 36, gone, line);
            m.Ring(0.91f, 0.95f, 36, line, line);
            m.Ring(0.95f, 1.0f, 36, line, gone);
            return circle = m.Build("water ring");
        }

        static void Bend(MeshRenderer r, Mesh[] poses, float wag)
        {
            var f = r.GetComponent<MeshFilter>();
            Mesh m = poses[Mathf.RoundToInt((Mathf.Sin(wag) * 0.5f + 0.5f) * (Bends - 1))];
            if (f.sharedMesh != m) f.sharedMesh = m;
        }

        /// <summary>Рыба длиной метр, носом вперёд: где сечение и какой оно высоты.</summary>
        static readonly float[] Along = { 0.5f, 0.4f, 0.24f, 0.06f, -0.12f, -0.28f, -0.4f }, Tall = { 0.03f, 0.1f, 0.155f, 0.17f, 0.14f, 0.085f, 0.04f };

        /// <summary>Изгиб: нос почти на месте, хвост уходит вбок.</summary>
        static Vector3 Spine(float z, float bend) { float k = 0.5f - z; return new Vector3(bend * 0.2f * k * k, 0, z); }

        static Color Dye(Coat c, int i, int seed) { return MeshKit.Hash(i * 7 + seed) > 0.6f ? c.Patch : c.Back; }

        static Mesh[] Bodies(Coat c)
        {
            if (c.Bodies != null) return c.Bodies;
            c.Bodies = new Mesh[Bends];
            const int sides = 8;
            for (int n = 0; n < Bends; n++)
            {
                float bend = (n / (Bends - 1f) - 0.5f) * 2;
                var m = new MeshKit();
                for (int i = 0; i + 1 < Along.Length; i++)
                    for (int s = 0; s < sides; s++)
                    {
                        Vector3 a = Hoop(i, s, sides, bend), b = Hoop(i, s + 1, sides, bend), d = Hoop(i + 1, s, sides, bend), e = Hoop(i + 1, s + 1, sides, bend), mid = Spine((Along[i] + Along[i + 1]) / 2, bend);
                        float up = Mathf.Sin((s + 0.5f) * 6.283f / sides);
                        Color dye = up < -0.3f ? c.Belly : Dye(c, i * 5 + (s < sides / 2 ? s : sides - 1 - s), 3);
                        Skin(m, a, b, e, mid, dye);
                        Skin(m, a, e, d, mid, dye);
                    }
                Vector3 root = Spine(-0.38f, bend), end = Spine(-0.62f, bend);
                Fin(m, root, end + new Vector3(0, 0.17f, 0), Spine(-0.5f, bend), c.Back);
                Fin(m, root, end - new Vector3(0, 0.17f, 0), Spine(-0.5f, bend), c.Back);
                Fin(m, Spine(0.16f, bend) + new Vector3(0, 0.15f, 0), Spine(-0.06f, bend) + new Vector3(0, 0.29f, 0), Spine(-0.16f, bend) + new Vector3(0, 0.12f, 0), c.Patch);
                foreach (float side in new[] { -1f, 1f }) Fin(m, new Vector3(side * 0.08f, -0.05f, 0.18f), new Vector3(side * 0.24f, -0.1f, 0.02f), new Vector3(side * 0.08f, -0.06f, 0.06f), c.Patch);
                foreach (float side in new[] { -1f, 1f }) m.Box(new Vector3(side * 0.062f, 0.035f, 0.385f), new Vector3(0.03f, 0.05f, 0.05f), MeshKit.Hex(0x1B1E2A));
                c.Bodies[n] = m.Build("fish");
            }
            return c.Bodies;
        }

        static Vector3 Hoop(int i, int s, int sides, float bend)
        {
            float a = s * 6.283185f / sides;
            return Spine(Along[i], bend) + new Vector3(Mathf.Cos(a) * Tall[i] * 0.62f, Mathf.Sin(a) * Tall[i], 0);
        }

        /// <summary>Треугольник, повёрнутый наружу от середины.</summary>
        static void Skin(MeshKit m, Vector3 a, Vector3 b, Vector3 c, Vector3 mid, Color dye)
        {
            if (Vector3.Dot(Vector3.Cross(b - a, c - a), a + b + c - mid * 3) < 0) { Vector3 t = b; b = c; c = t; }
            m.Tri(a, b, c, dye, dye, dye);
        }

        static void Fin(MeshKit m, Vector3 a, Vector3 b, Vector3 c, Color dye) { m.Tri(a, b, c, dye, dye, dye); m.Tri(a, c, b, dye, dye, dye); }

        const int Slices = 13;

        /// <summary>Полуширина рыбы сверху: плавный переход между сечениями.</summary>
        static float Wide(float z)
        {
            if (z >= Along[0]) return Tall[0] * 0.86f;
            for (int i = 0; i + 1 < Along.Length; i++)
                if (z >= Along[i + 1])
                {
                    float k = (Along[i] - z) / (Along[i] - Along[i + 1]);
                    return Mathf.Lerp(Tall[i], Tall[i + 1], k * k * (3 - 2 * k)) * 0.86f;
                }
            return Tall[Tall.Length - 1] * 0.86f;
        }

        /// <summary>Рыба сквозь воду: плоский силуэт с мягким краем, приглушённый синевой, и тень на дне под ним.</summary>
        static Mesh[] Tops(Coat c)
        {
            if (c.Tops != null) return c.Tops;
            c.Tops = new Mesh[Bends];
            for (int n = 0; n < Bends; n++)
            {
                float bend = (n / (Bends - 1f) - 0.5f) * 2;
                var m = new MeshKit();
                Outline(m, bend, new Vector3(0.14f, 0, -0.2f), null, 0.05f);
                Outline(m, bend, Vector3.zero, c, 0.014f);
                c.Tops[n] = m.Build("fish below");
            }
            return c.Tops;
        }

        /// <summary>Очертание рыбы сверху: тело, хвост вилкой, плавники. Без окраски это тень, soft — ширина размытого края.</summary>
        static void Outline(MeshKit m, float bend, Vector3 off, Coat c, float soft)
        {
            System.Func<int, float, Color> paint = (k, tone) => c == null ? Shade : Deep(c, MeshKit.Shade(Color.Lerp(Dye(c, k / 3 * 5 + 1, 3), Dye(c, (k / 3 + 1) * 5 + 1, 3), k % 3 / 3f), tone));
            for (int k = 0; k + 1 < Slices; k++)
            {
                float za = Mathf.Lerp(0.5f, -0.42f, k / (Slices - 1f)), zb = Mathf.Lerp(0.5f, -0.42f, (k + 1) / (Slices - 1f)), wa = Wide(za), wb = Wide(zb);
                Vector3 a = Spine(za, bend) + off, b = Spine(zb, bend) + off;
                Color ma = paint(k, 1.06f), mb = paint(k + 1, 1.06f), ea = paint(k, 0.84f), eb = paint(k + 1, 0.84f), ga = Gone(ea), gb = Gone(eb);
                foreach (float s in new[] { -1f, 1f })
                {
                    Vector3 pa = a + new Vector3(s * wa, 0, 0), pb = b + new Vector3(s * wb, 0, 0), oa = a + new Vector3(s * (wa + soft), 0, 0), ob = b + new Vector3(s * (wb + soft), 0, 0);
                    Side(m, a, pa, pb, ma, ea, eb, s); Side(m, a, pb, b, ma, eb, mb, s);
                    Side(m, pa, oa, ob, ea, ga, gb, s); Side(m, pa, ob, pb, ea, gb, eb, s);
                }
                if (k == 0) { Vector3 tip = a + new Vector3(0, 0, 0.05f), l = a - new Vector3(wa, 0, 0), r = a + new Vector3(wa, 0, 0); m.Tri(l, tip, r, ea, ea, ea); }
            }
            Color root = paint(Slices, 0.9f), end = Gone(root); end.a = root.a * 0.45f;
            Vector3 at = Spine(-0.42f, bend) + off, notch = Spine(-0.55f, bend * 1.1f) + off;
            foreach (float s in new[] { -1f, 1f })
            {
                // Хвост: лопасть с прогибом, концы светятся насквозь
                Vector3 edge = at + new Vector3(s * Wide(-0.42f), 0, 0), belly = Spine(-0.55f, bend * 1.1f) + off + new Vector3(s * 0.085f, 0, 0), tip = Spine(-0.72f, bend * 1.2f) + off + new Vector3(s * 0.135f, 0, 0);
                Side(m, at, edge, notch, root, root, root, s); Side(m, edge, belly, notch, root, root, root, s); Side(m, notch, belly, tip, root, root, end, s);
                // Плавники растут от края тела и загибаются назад
                Paddle(m, bend, off, 0.24f, 0.09f, s, 0.17f, root, end);
                Paddle(m, bend, off, -0.15f, -0.25f, s, 0.09f, root, end);
            }
        }

        /// <summary>Округлый плавник: передний край выгнут, задний прижат к телу.</summary>
        static void Paddle(MeshKit m, float bend, Vector3 off, float front, float back, float s, float reach, Color root, Color end)
        {
            Vector3 a = Spine(front, bend) + off + new Vector3(s * Wide(front) * 0.9f, 0, 0), b = Spine(back, bend) + off + new Vector3(s * Wide(back) * 0.9f, 0, 0);
            Vector3 knee = a + new Vector3(s * reach * 0.95f, 0, -reach * 0.25f), tip = b + new Vector3(s * reach * 0.8f, 0, -reach * 0.75f), last = a;
            const int n = 5;
            for (int i = 1; i <= n; i++)
            {
                // Кривая: от корня через колено к концу и назад к телу
                float t = i / (float)n, u = 1 - t;
                Vector3 at = a * (u * u * u) + knee * (3 * u * u * t) + tip * (3 * u * t * t) + b * (t * t * t);
                Side(m, b, last, at, root, i == 1 ? root : end, i == n ? root : end, s);
                last = at;
            }
        }

        static Color Gone(Color c) { c.a = 0; return c; }

        /// <summary>Треугольник лицом вверх, с какой бы стороны рыбы он ни был.</summary>
        static void Side(MeshKit m, Vector3 a, Vector3 b, Vector3 c, Color ca, Color cb, Color cc, float s)
        {
            if (s > 0) m.Tri(a, b, c, ca, cb, cc); else m.Tri(a, c, b, ca, cc, cb);
        }

        static readonly Color Shade = new Color(0.01f, 0.14f, 0.27f, 0.26f);
        static Color Deep(Coat of, Color c) { if (of.Seen < 0.9f) return new Color(c.r, c.g, c.b, of.Seen); Color d = Color.Lerp(c, new Color(0.35f, 0.78f, 0.85f, 1), 0.06f); d.a = 0.96f; return d; }
    }
}
