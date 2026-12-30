using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.Events;

namespace Ember.Game
{
    /// <summary>
    /// Ворота между землями и калитки VIP-зон. Столбы с перекладиной стоят всегда, а створки держит печать босса на двух цепях.
    /// Когда босс пал, печать разгорается и ломается пополам, цепи повисают на столбах, створки распахиваются,
    /// и навстречу летит воздух новой земли. Ворота, которых отряд не видит, открываются без сцены.
    /// </summary>
    public class Gateways
    {
        const float Near = 26, Hinge = 2.42f, Depth = 0.3f, Wide = 116;
        /// <summary>По секундам: печать лопнула, створки пошли, сколько они идут, обломки исчезли, всё улеглось.</summary>
        public const float Crack = 0.75f, Swing = 1.1f, SwingTime = 1.7f;
        const float Swept = 3.4f, Settled = 7f;
        const float Slack = 26, Hang = 64; // цепь: наклон, пока она держит печать, и сколько до отвеса

        class Gate
        {
            public V2 At;
            public int Land; // куда ведут, 0 у калиток
            public int Vip;  // уровень для калитки, 0 у ворот
            public bool Open;
            public float Age = -1, Dust;
            public GameObject Go;
            // Первая половина стоит справа. В файлах ось x смотрит в другую сторону, поэтому печать там зовётся левой
            public readonly Transform[] Leaves = new Transform[2], Chains = new Transform[2];
            public readonly MeshRenderer[] Seal = new MeshRenderer[2];
            public readonly Vector3[] Fly = new Vector3[2];
            public readonly float[] Turn = new float[2];
            public MeshRenderer Beam, Glare;
        }

        readonly World world;
        readonly Particles bits;
        readonly List<Gate> gates = new List<Gate>();
        float fireIn, moteIn;

        /// <summary>Камера летит над землёй и видит ворота на другом её краю.</summary>
        public bool Far;
        /// <summary>Номер ворот, которые ждут своей сцены после победы. -1 — ждать некого.</summary>
        public int Held = -1;
        /// <summary>Печать разгорается, лопнула, створки пошли, створки ударились о стену.</summary>
        public UnityAction<V2> OnHeat, OnCrack, OnSwing, OnStop;

        static float R { get { return Random.value; } }
        static readonly Vector3 SealAt = new Vector3(0, 1.45f, 0.02f);

        /// <summary>Свет новой земли в проёме: каменоломня, перевал, пески, гора, погост. Первый — золото VIP-зон.</summary>
        static readonly Color[] tones =
        {
            new Color(1f, 0.8f, 0.3f, 1f), new Color(1f, 0.84f, 0.5f, 1f), new Color(0.62f, 0.88f, 1f, 1f),
            new Color(1f, 0.8f, 0.36f, 1f), new Color(1f, 0.42f, 0.12f, 1f), new Color(0.4f, 1f, 0.56f, 1f)
        };
        /// <summary>Где горит огонь на столбах ворот: отступ от середины и высота. У первых двух ворот чаш нет.</summary>
        static readonly Vector2[] bowls = { Vector2.zero, Vector2.zero, new Vector2(2.88f, 3.7f), new Vector2(2.84f, 3.74f), new Vector2(2.86f, 3.26f) };

        public Gateways(World world, Transform root, Particles bits)
        {
            this.world = world;
            this.bits = bits;
            Mesh beam = BeamMesh(), glare = GlareMesh();
            for (int i = 0; i < world.Map.Gates.Count; i++) gates.Add(Build(root, world.Map.Gates[i].Mid, i, i, i + 1, 0, beam, glare));
            foreach (var z in world.Map.Vips)
            {
                gates.Add(Build(root, z.Gate.Mid, 5, 5, 0, z.Vip, beam, glare));
                Transform t = gates[gates.Count - 1].Go.transform;
                Gfx.Make("carpet", Models.Env("carpet0").Mesh, Gfx.Lit, t, false);
                if (z.Line == 3) Gfx.Make("floor", Models.Env("vaultfloor0").Mesh, Gfx.Lit, t, false).transform.localPosition = new Vector3(0, 0, 5.2f);
            }
            for (int i = 0; i < gates.Count; i++) Pose(gates[i], Wants(i));
        }

        /// <summary>Насколько далеко от края ковра VIP-калитки это место: больше нуля — на ковре.</summary>
        public static float Rug(VipZone z, float x, float y) { return Mathf.Min(1.2f - Mathf.Abs(x - z.Gate.Mid.x), Mathf.Min(y - z.Y0 + 3.9f, z.Y0 + 2.7f - y)); }

        bool Wants(int i) { Gate g = gates[i]; return g.Vip > 0 ? world.Vip >= g.Vip : i < world.OpenGates; }

        Gate Build(Transform root, V2 at, int look, int seal, int land, int vip, Mesh beam, Mesh glare)
        {
            var g = new Gate { At = at, Land = land, Vip = vip, Go = new GameObject("gate") };
            Transform t = g.Go.transform;
            t.SetParent(root, false);
            t.position = Gfx.W(at);
            Gfx.Make("frame", Models.Env("gate" + look).Mesh, Gfx.Solid, t);
            if (vip == 0 && bowls[look].y > 0)
                for (int s = -1; s <= 1; s += 2) Flame.Bowl(t, new Vector3(bowls[look].x * s, bowls[look].y - 0.12f, 0), 0.30f, 0.86f, land == 5 ? Flame.Dead : Flame.Warm, look * 0.23f + s * 0.31f);
            for (int i = 0; i < 2; i++)
            {
                float side = i == 0 ? 1 : -1;
                MeshRenderer leaf = Gfx.Make("leaf", Models.Env("leaf" + look).Mesh, Gfx.Solid, t);
                leaf.transform.localPosition = new Vector3(Hinge * side, 0, Depth);
                g.Leaves[i] = leaf.transform;
                g.Seal[i] = Gfx.Make("seal", Models.Env("seal" + seal + (i == 0 ? "_l" : "_r")).Mesh, Gfx.Solid, t);
                if (vip > 0) continue;
                var post = new GameObject("post");
                post.transform.SetParent(t, false);
                post.transform.localPosition = new Vector3(2.36f * side, 2.6f, -0.02f);
                post.transform.localRotation = Quaternion.Euler(0, i == 0 ? 180 : 0, 0);
                g.Chains[i] = Gfx.Make("chain", Models.Env("chain0").Mesh, Gfx.Solid, post.transform).transform;
            }
            g.Beam = Gfx.Make("beam", beam, Gfx.Shine, t, false);
            g.Beam.transform.localPosition = new Vector3(0, 0.05f, Depth);
            g.Glare = Gfx.Make("glare", glare, Gfx.Shine, t, false);
            g.Glare.transform.localPosition = new Vector3(0, 0, Depth + 0.25f);
            return g;
        }

        /// <summary>Дорожка света на земле перед воротами, к отряду она шире и бледнее.</summary>
        static Mesh BeamMesh()
        {
            var m = new MeshKit();
            Color hot = new Color(1, 1, 1, 0.5f), warm = new Color(1, 1, 1, 0.24f), off = new Color(1, 1, 1, 0);
            Fan(m, -2.6f, 0.95f, -0.2f, 1f, off, hot);
            Fan(m, -0.2f, 1f, 2.2f, 1.25f, hot, warm);
            Fan(m, 2.2f, 1.25f, 5.6f, 1.7f, warm, off);
            return m.Build("gate beam");
        }

        static void Fan(MeshKit m, float near, float a, float far, float b, Color hot, Color cold)
        {
            Color rim = new Color(1, 1, 1, 0);
            Vector3 n0 = new Vector3(-a * 0.7f, 0, -near), n1 = new Vector3(a * 0.7f, 0, -near), f0 = new Vector3(-b * 0.7f, 0, -far), f1 = new Vector3(b * 0.7f, 0, -far);
            Quad(m, f0, n0, n1, f1, cold, hot, hot, cold);
            Quad(m, new Vector3(-b, 0, -far), new Vector3(-a, 0, -near), n0, f0, rim, rim, hot, cold);
            Quad(m, f1, n1, new Vector3(a, 0, -near), new Vector3(b, 0, -far), cold, hot, rim, rim);
        }

        static void Quad(MeshKit m, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color ca, Color cb, Color cc, Color cd) { m.Tri(a, b, c, ca, cb, cc); m.Tri(a, c, d, ca, cc, cd); }

        /// <summary>Сияние в самом проёме: у земли ярче, кверху и к створкам гаснет.</summary>
        static Mesh GlareMesh()
        {
            var m = new MeshKit();
            Color hot = new Color(1, 1, 1, 0.9f), mid = new Color(1, 1, 1, 0.45f), off = new Color(1, 1, 1, 0);
            float[] y = { 0, 1.2f, 2.9f };
            Color[] core = { hot, mid, off };
            for (int i = 0; i < 2; i++)
                for (int s = -1; s <= 1; s += 2)
                {
                    Vector3 a = new Vector3(0, y[i], 0), b = new Vector3(s, y[i], 0), c = new Vector3(s, y[i + 1], 0), d = new Vector3(0, y[i + 1], 0);
                    if (s > 0) Quad(m, a, d, c, b, core[i], core[i + 1], off, off);
                    else Quad(m, b, c, d, a, off, off, core[i + 1], core[i]);
                }
            return m.Build("gate glare");
        }

        /// <summary>Ставит ворота сразу закрытыми или сразу открытыми.</summary>
        static void Pose(Gate g, bool open)
        {
            g.Open = open;
            g.Age = open ? Settled : -1;
            for (int i = 0; i < 2; i++)
            {
                Transform s = g.Seal[i].transform;
                g.Seal[i].gameObject.SetActive(!open);
                s.localPosition = SealAt;
                s.localRotation = Quaternion.identity;
                s.localScale = Vector3.one;
            }
            g.Beam.gameObject.SetActive(false);
            g.Glare.gameObject.SetActive(false);
            Lean(g);
        }

        /// <summary>Начинает сцену: печать разгорается и лопается.</summary>
        public void Release(int i)
        {
            Held = -1;
            if (i < 0 || i >= gates.Count || gates[i].Open) return;
            gates[i].Open = true;
            gates[i].Age = 0;
            if (OnHeat != null) OnHeat(gates[i].At);
        }

        /// <summary>Заставка снимает костёр от самой земли: распахнутые створки ближних ворот не должны торчать перед огнём.</summary>
        public void Aside(V2 fire, bool low)
        {
            foreach (var g in gates)
            {
                bool shown = !low || V2.Dist(g.At, fire) > 9;
                for (int i = 0; i < 2; i++) if (g.Leaves[i].gameObject.activeSelf != shown) g.Leaves[i].gameObject.SetActive(shown);
            }
        }

        /// <summary>Насколько распахнуты створки: в конце они отскакивают от стены.</summary>
        static float Spread(float age)
        {
            float k = Mathf.Clamp01((age - Swing) / SwingTime), after = age - Swing - SwingTime;
            float turn = Wide * k * k * (3 - 2 * k);
            return after > 0 && after < 2 ? turn - Mathf.Abs(Mathf.Sin(after * 5.5f)) * 6 * Mathf.Exp(-after * 3) : turn;
        }

        static void Lean(Gate g)
        {
            float turn = Spread(g.Age), loose = g.Age - Crack;
            g.Leaves[0].localRotation = Quaternion.Euler(0, 180 + turn, 0);
            g.Leaves[1].localRotation = Quaternion.Euler(0, -turn, 0);
            if (g.Vip > 0) return;
            // Отпущенная цепь качается и стучит о столб
            float hang = loose < 0 ? Hang : loose > 4 ? 0 : Mathf.Abs(Mathf.Cos(loose * 5.4f)) * Hang * Mathf.Exp(-loose * 1.7f);
            for (int i = 0; i < 2; i++) g.Chains[i].localRotation = Quaternion.Euler(0, 0, hang - Slack - Hang);
        }

        public void Tick(float dt, float time, Vector3 focus)
        {
            fireIn -= dt;
            moteIn -= dt;
            for (int i = 0; i < gates.Count; i++)
            {
                Gate g = gates[i];
                bool near = V2.Dist(g.At, new V2(focus.x, focus.z)) < (Far ? Near + 20 : Near), wants = Wants(i);
                if (g.Go.activeSelf != near) g.Go.SetActive(near);
                if (g.Open && !wants) Pose(g, false); // VIP кончился
                else if (!g.Open && wants && i != Held) { if (near) Release(i); else Pose(g, true); }
                if (!near) { if (g.Open && g.Age < Settled) Pose(g, true); continue; }
                if (fireIn <= 0 && g.Vip == 0 && bowls[i].y > 0) Bowls(g, bowls[i]);
                if (!g.Open) { Wait(g, time); continue; }
                if (g.Age < Settled) Run(g, dt, time);
            }
            if (fireIn <= 0) fireIn = 0.075f;
            if (moteIn <= 0) moteIn = 0.16f;
        }

        void Bowls(Gate g, Vector2 at)
        {
            bool dead = g.Land == 5;
            for (int s = -1; s <= 1; s += 2)
                Lairs.Fire(bits, Gfx.W(g.At + new V2(at.x * s, 0), at.y), dead ? new Color(0.3f, 1f, 0.55f, 0.9f) : new Color(1f, 0.62f, 0.14f, 0.95f), dead ? new Color(0.04f, 0.6f, 0.42f, 0.1f) : new Color(0.95f, 0.16f, 0.04f, 0.1f));
        }

        /// <summary>Закрыто: знак на печати дышит, от него поднимаются редкие искры.</summary>
        void Wait(Gate g, float time)
        {
            float k = 1.02f + Mathf.Sin(time * 2.1f + g.At.y) * 0.16f;
            foreach (var s in g.Seal) Gfx.Color(s, new Color(k, k, k, 1), Color.clear);
            if (moteIn > 0) return;
            Color c = SealTone(g);
            bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(g.At + new V2((R - 0.5f) * 0.9f, -0.2f), 1.1f + R * 0.7f), new Vector3((R - 0.5f) * 0.2f, 0.35f + R * 0.3f, 0), 1.3f + R * 0.6f, 0.1f, 0.03f, c, new Color(c.r, c.g, c.b, 0), true, 0, 0, 0, 0, 0.6f);
        }

        /// <summary>Цвет знака: лапа медведя, лицо голема, снежинка, скорпион, дракон.</summary>
        static readonly Color[] signs = { new Color(1f, 0.69f, 0.23f, 1f), new Color(1f, 0.76f, 0.29f, 1f), new Color(0.8f, 0.96f, 1f, 1f), new Color(0.77f, 0.49f, 1f, 1f), new Color(1f, 0.42f, 0.15f, 1f) };
        static Color SealTone(Gate g) { return g.Vip > 0 ? tones[0] : signs[g.Land - 1]; }

        void Run(Gate g, float dt, float time)
        {
            float was = g.Age;
            g.Age += dt;
            Color c = SealTone(g), tone = tones[g.Land];
            Vector3 mid = Gfx.W(g.At);
            if (g.Age < Crack)
            {
                // Печать наливается светом и дрожит всё сильнее
                float heat = g.Age / Crack, jolt = heat * heat * 0.05f;
                for (int i = 0; i < 2; i++)
                {
                    g.Seal[i].transform.localPosition = SealAt + new Vector3(Mathf.Sin(time * 61 + i) * jolt + (i == 0 ? 0.03f : -0.03f) * heat, Mathf.Sin(time * 73) * jolt, 0);
                    Gfx.Color(g.Seal[i], new Color(1 + heat, 1 + heat, 1 + heat, 1), new Color(c.r, c.g, c.b, heat * heat * 0.75f));
                }
                for (int i = 0; i < 2 && R < heat; i++)
                {
                    float a = R * Mathf.PI * 2;
                    bits.Emit(Particles.Spark, Particles.Pose.Along, mid + SealAt + new Vector3(Mathf.Cos(a) * 0.3f, Mathf.Sin(a) * 0.3f, -0.15f), new Vector3(Mathf.Cos(a) * 3, Mathf.Sin(a) * 3 + 1, -0.6f), 0.35f, 0.14f, 0.03f, c, new Color(c.r, c.g, c.b, 0), true, 6);
                }
            }
            else
            {
                if (was < Crack) Shatter(g, mid, c);
                if (g.Age < Swept) for (int i = 0; i < 2; i++) Fall(g, i, dt);
                else if (was < Swept) foreach (var s in g.Seal) s.gameObject.SetActive(false);
            }
            Lean(g);

            float open = Mathf.Clamp01((g.Age - Swing) / SwingTime), stop = Swing + SwingTime;
            if (was < Swing && g.Age >= Swing && OnSwing != null) OnSwing(g.At);
            if (was < stop && g.Age >= stop) { Thump(g); if (OnStop != null) OnStop(g.At); }
            // Проём растёт вместе с поворотом створок, свет в нём сначала слепит, потом остаётся только дорожка на земле
            bool lit = g.Age > Swing && g.Age < Settled - 1;
            if (g.Beam.gameObject.activeSelf != lit) { g.Beam.gameObject.SetActive(lit); g.Glare.gameObject.SetActive(lit); }
            if (lit)
            {
                float gap = Mathf.Clamp(Hinge - 2.4f * Mathf.Cos(Spread(g.Age) * Mathf.Deg2Rad), 0.02f, 2.3f), rise = Mathf.Clamp01((g.Age - Swing) * 2.5f), fade = Mathf.Clamp01((Settled - 1 - g.Age) / 2.2f);
                g.Beam.transform.localScale = new Vector3(gap, 1, 1);
                g.Glare.transform.localScale = new Vector3(gap, 1, 1);
                Gfx.Color(g.Beam, new Color(tone.r, tone.g, tone.b, rise * fade * 0.55f), Color.clear);
                Gfx.Color(g.Glare, new Color(tone.r, tone.g, tone.b, rise * (1 - open * 0.8f) * fade), Color.clear);
            }
            if (g.Age < Swing || g.Age > Settled - 1.5f) return;
            g.Dust -= dt;
            if (g.Dust > 0) return;
            g.Dust = 0.03f;
            if (open < 1) Scrape(g);
            if (R < 0.9f) Breath(g, open);
        }

        void Shatter(Gate g, Vector3 mid, Color c)
        {
            for (int i = 0; i < 2; i++)
            {
                float side = i == 0 ? 1 : -1;
                g.Fly[i] = new Vector3(1.9f * side, 2.6f + 0.5f * i, -2.4f - 0.6f * i);
                g.Turn[i] = 0;
                Gfx.Color(g.Seal[i], new Color(0.8f, 0.8f, 0.8f, 1), new Color(c.r, c.g, c.b, 0.12f));
            }
            Vector3 at = mid + SealAt;
            bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Vector3.back * 0.3f, Vector3.zero, 0.32f, 1.6f, 4.6f, new Color(c.r, c.g, c.b, 0.95f), new Color(c.r, c.g, c.b, 0), true);
            bits.Emit(Particles.Ring, Particles.Pose.Camera, at + Vector3.back * 0.3f, Vector3.zero, 0.45f, 0.8f, 5.4f, new Color(1, 1, 1, 0.9f), new Color(c.r, c.g, c.b, 0), true);
            for (int i = 0; i < 34; i++)
            {
                float a = R * Mathf.PI * 2, v = 2.5f + R * 4.5f;
                var speed = new Vector3(Mathf.Cos(a) * v, Mathf.Sin(a) * v * 0.7f + 2, -1 - R * 3);
                if (i % 3 == 0) bits.Emit(Particles.Spark, Particles.Pose.Along, at, speed * 1.2f, 0.5f + R * 0.3f, 0.2f, 0.04f, Color.white, new Color(c.r, c.g, c.b, 0), true, 9);
                else bits.Emit(Particles.Chip, Particles.Pose.Camera, at, speed, 0.7f + R * 0.5f, 0.09f + R * 0.11f, 0.04f, i % 3 == 1 ? c : new Color(0.36f, 0.33f, 0.36f, 1), new Color(0.3f, 0.28f, 0.3f, 0.2f), false, 13, 0, R * 6, (R - 0.5f) * 14);
            }
            if (OnCrack != null) OnCrack(g.At);
        }

        /// <summary>Половина печати летит вперёд, подпрыгивает на земле и рассыпается.</summary>
        static void Fall(Gate g, int i, float dt)
        {
            Transform t = g.Seal[i].transform;
            float side = i == 0 ? 1 : -1;
            Vector3 v = g.Fly[i], p = t.localPosition + v * dt;
            v.y -= 13 * dt;
            g.Turn[i] = Mathf.MoveTowards(g.Turn[i], 90, dt * (p.y > 0.16f ? 150 : 520)); // ложится лицом вверх
            if (p.y < 0.12f) { p.y = 0.12f; v = new Vector3(v.x * 0.45f, v.y < -2 ? -v.y * 0.28f : 0, v.z * 0.45f); }
            g.Fly[i] = v;
            t.localPosition = p;
            t.localRotation = Quaternion.Euler(g.Turn[i], g.Turn[i] * 0.25f * side, 0);
            t.localScale = Vector3.one * Mathf.Clamp01((Swept - g.Age) / 0.35f);
        }

        Color Dirt(Gate g)
        {
            switch (g.Land)
            {
                case 2: return new Color(0.9f, 0.95f, 1f, 0.42f);
                case 3: return new Color(0.9f, 0.76f, 0.5f, 0.4f);
                case 4: return new Color(0.42f, 0.36f, 0.36f, 0.4f);
                case 5: return new Color(0.5f, 0.54f, 0.46f, 0.34f);
                default: return new Color(0.7f, 0.58f, 0.44f, 0.38f);
            }
        }

        /// <summary>Край створки скребёт по земле.</summary>
        void Scrape(Gate g)
        {
            float turn = Spread(g.Age) * Mathf.Deg2Rad, far = 1.2f + R * 1.2f;
            float side = R < 0.5f ? 1 : -1;
            var at = new V2((Hinge - Mathf.Cos(turn) * far) * side, Depth + Mathf.Sin(turn) * far);
            Color c = Dirt(g);
            bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(g.At + at, 0.12f), new Vector3((R - 0.5f) * 0.6f, 0.4f + R * 0.4f, 0.5f), 0.8f + R * 0.4f, 0.3f, 0.95f, c, new Color(c.r, c.g, c.b, 0), false, 0, 0, R * 6, 0.5f);
        }

        void Thump(Gate g)
        {
            Color c = Dirt(g);
            for (int s = -1; s <= 1; s += 2)
                for (int i = 0; i < 9; i++)
                    bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(g.At + new V2((2.7f + R * 1.9f) * s, 0.7f + R * 0.9f), 0.15f + R * 1.6f), new Vector3((R - 0.5f) * 1.6f, 0.5f + R * 0.6f, (R - 0.3f) * 1.2f), 0.9f + R * 0.5f, 0.35f, 1.3f, c, new Color(c.r, c.g, c.b, 0), false, 0, 1, R * 6, 0.5f);
        }

        /// <summary>Воздух новой земли летит навстречу: каменная пыль, снег, песок, угольки, зелёный туман, золотые искры.</summary>
        void Breath(Gate g, float open)
        {
            var at = Gfx.W(g.At + new V2((R - 0.5f) * 4.2f * open, 0.8f + R), 0.2f + R * 2.4f);
            var speed = new Vector3((R - 0.5f) * 1.2f, (R - 0.4f) * 0.7f, -2.4f - R * 2.4f);
            float life = 1.3f + R * 0.9f;
            Color c = tones[g.Land];
            switch (g.Land)
            {
                case 2: bits.Emit(Particles.Snow, Particles.Pose.Camera, at, speed, life, 0.12f + R * 0.12f, 0.08f, Color.white, new Color(1, 1, 1, 0), false, 0, 0.3f, R * 6, 1, 1.4f); break;
                case 3:
                case 1: bits.Emit(R < 0.6f ? Particles.Puff : Particles.Glow, Particles.Pose.Camera, at, speed, life, 0.25f, 0.9f, new Color(c.r, c.g, c.b, 0.3f), new Color(c.r, c.g, c.b, 0), false, 0, 0.4f, R * 6, 0.4f, 0.5f); break;
                case 4: bits.Emit(Particles.Glow, Particles.Pose.Camera, at, speed + Vector3.up * 0.5f, life, 0.09f + R * 0.09f, 0.03f, new Color(1f, 0.6f, 0.2f, 1f), new Color(1f, 0.2f, 0.05f, 0), true, 0, 0.3f, 0, 0, 1.6f); break;
                case 5: bits.Emit(R < 0.4f ? Particles.Glow : Particles.Puff, Particles.Pose.Camera, at, speed * 0.7f, life * 1.2f, 0.22f, 1.1f, new Color(0.42f, 0.95f, 0.6f, 0.26f), new Color(0.3f, 0.7f, 0.5f, 0), false, 0, 0.3f, R * 6, 0.4f, 0.7f); break;
                default: bits.Emit(Particles.Star, Particles.Pose.Camera, at, speed * 0.6f, life, 0.1f, 0.34f, new Color(1f, 0.9f, 0.5f, 1f), new Color(1f, 0.8f, 0.3f, 0), true, 0, 0.5f, R * 6, 2); break;
            }
        }
    }
}
