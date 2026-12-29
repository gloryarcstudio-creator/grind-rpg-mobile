using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Коронные приёмы героев на сцене: у каждого своя картина. Пока приём идёт, её ведёт Crowns,
    /// мгновенные вспышки по ударам рисует CrownHit.
    /// </summary>
    public partial class Fx
    {
        /// <summary>Стрела, копьё или кусок льда: летит из точки в точку, потом немного торчит из земли.</summary>
        class Dart
        {
            public MeshRenderer Look;
            public MeshFilter Filter;
            public Vector3 From, To;
            public float Age, Time, Stand, Size, Trail;
            public Color Tail;
            public bool Down;
        }

        /// <summary>Что показывает один приём, пока он идёт.</summary>
        class Show
        {
            public Feat Of;
            public float In, Turn, Fall;
            public MeshRenderer Disc;
            public MeshRenderer[] Parts;
            public Vector3[] Was;
            /// <summary>Сколько секунд прошло после конца приёма: стая ещё улетает.</summary>
            public float Past;
        }

        /// <summary>За сколько секунд до удара звезда Золы появляется в небе.</summary>
        const float StarFall = 0.62f;

        readonly List<Dart> darts = new List<Dart>();
        readonly List<Show> shows = new List<Show>();
        readonly List<MeshRenderer> spareDiscs = new List<MeshRenderer>(), chakrams = new List<MeshRenderer>();
        Mesh waveMesh;
        MeshRenderer fallingStar, starFire;

        /// <summary>На слабых телефонах частиц вдвое меньше.</summary>
        static float Thin { get { return Quality.Level == Quality.Fast ? 2f : 1f; } }
        /// <summary>Язык пламени, который и на яркой траве остаётся рыжим: плотное пламя, а внутри светлая сердцевина.</summary>
        void Fire(Vector3 at, Vector3 speed, float life, float size)
        {
            Bits.Emit(Particles.Flame, Particles.Pose.Camera, at, speed, life, size, size * 0.2f, new Color(1f, 0.44f, 0.07f, 0.95f), new Color(0.8f, 0.09f, 0.02f, 0.1f), false, 0, 1f, R * 6, (R - 0.5f) * 5);
            if (R < 0.45f) Bits.Emit(Particles.Flame, Particles.Pose.Camera, at - cam.transform.forward * 0.1f, speed, life * 0.7f, size * 0.55f, 0.08f, new Color(1f, 0.72f, 0.3f, 0.9f), new Color(1f, 0.3f, 0.05f, 0.1f), true, 0, 1f, R * 6, (R - 0.5f) * 5);
        }

        static Vector3 On(float yaw, float r, float y) { return new Vector3(Mathf.Sin(yaw) * r, y, Mathf.Cos(yaw) * r); }

        // ---------- Начало и удары ----------
        /// <summary>Герой начал приём. at — середина, from — где стоит сам герой.</summary>
        public void CrownOn(Crown of, V2 from, V2 at, V2 dir, Color color)
        {
            CrownDef d = Content.CrownOf(of);
            // Общий знак: столб света под героем, чтобы было видно, кто это сделал
            Ring(from, color, 1.7f, 0.35f);
            Rise(Gfx.W(from, 0.1f), color, 12, 0.6f);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(from, 1.1f), Vector3.zero, 0.4f, 1.2f, 3.4f, Fade(color, 0.7f), Fade(color, 0), true);
            Vector3 way = new Vector3(dir.x, 0, dir.y);
            switch (of)
            {
                case Crown.Arrows:
                    for (int i = 0; i < 2; i++) Launch(Models.Shot("lisa"), Gfx.W(from, 1.9f), Gfx.W(from, 1.9f) + way * 1.6f + Vector3.up * 11, 0.45f, i * 0.12f + 0.42f, 0, 1.2f, new Color(1f, 0.85f, 0.4f, 1f));
                    break;
                case Crown.Roots:
                    Sprout("big_roots", at, Quaternion.Euler(0, R * 360, 0), d.Delay * 0.7f, d.Radius / 3f, d.Time - d.Delay + d.Hold * 0.6f);
                    break;
                case Crown.Quake: Dust(Gfx.W(from, 0.15f), MeshKit.Hex(0xBBAA94), 7, 2.6f, 1f); break;
                case Crown.Spears: for (int i = 0; i < 12; i++) Sand(Gfx.W(from, 0.1f) + Around(0.9f, 0), 2f, 0.7f); break;
                case Crown.Harvest: Ring(from, new Color(0.35f, 0.12f, 0.6f, 0.9f), d.Radius, 0.45f); break;
                case Crown.Flock: skyShot = d.Delay * 0.45f; skyFrom = from; skyWay = dir; break;
            }
        }

        /// <summary>Приём ударил. from и to — концы полосы, у круга from — середина; left — сколько ударов ещё будет.</summary>
        public void CrownHit(Crown of, V2 from, V2 to, int left, Color color)
        {
            CrownDef d = Content.CrownOf(of);
            Vector3 p = Gfx.W(from, 0.2f);
            switch (of)
            {
                case Crown.Whirl:
                    Slash(from, new V2(R - 0.5f, R - 0.5f), color, 1.75f, true);
                    Ring(from, new Color(1f, 0.5f, 0.14f, 0.8f), d.Radius * 1.05f, 0.28f);
                    if (left == 0) for (int i = 16; i > 0; i--) { Vector3 v = Around(5f + R * 2, 0.6f + R); Fire(p + Vector3.up * 0.5f, v, 0.45f, 1.1f); }
                    break;
                case Crown.Arrows:
                    Ring(from, new Color(1f, 0.85f, 0.45f, 0.5f), d.Radius, 0.2f);
                    break;
                case Crown.Roots:
                    Ring(from, new Color(0.45f, 1f, 0.5f, 0.75f), d.Radius * 1.05f, 0.4f);
                    Dust(p, MeshKit.Hex(0x7A6248), 5, 2.4f, 0.8f);
                    for (int i = 10; i > 0; i--) { Color c = MeshKit.Hex(R < 0.6f ? 0x7CC94E : 0xB6E36A); Bits.Emit(Particles.Leaf, Particles.Pose.Camera, p + Around(d.Radius * Mathf.Sqrt(R), 0.2f), Around(1.2f, 2f + R * 2.5f), 0.9f, 0.3f, 0.2f, c, Fade(c, 0), false, 4, 1f, R * 6, 3); }
                    break;
                case Crown.Quake:
                    Quake(from, d.Radius, new Color(0.55f, 0.82f, 1f, 1));
                    Sprout("big_stones", from, Quaternion.Euler(0, R * 360, 0), 0, 1, 0.6f);
                    Ring(from, new Color(0.7f, 0.85f, 1f, 1f), d.Radius * 1.5f, 0.5f);
                    for (int i = 0; i < 5; i++) { float a = i * Mathf.PI * 0.4f + R; Thunder(from + new V2(Mathf.Sin(a), Mathf.Cos(a)) * (1.6f + R * 1.6f)); }
                    break;
                case Crown.Bolt:
                    V2 run = to - from;
                    Vector3 dir = new Vector3(run.Norm.x, 0, run.Norm.y);
                    Launch(Models.Shot("klyk"), Gfx.W(from, 1.1f) + dir, Gfx.W(to, 1.1f), 0.17f, 0, 0, 3.4f, new Color(1f, 0.5f, 0.3f, 1f));
                    for (int i = 0; i < 26; i++)
                    {
                        float k = (i + 0.5f) / 26;
                        Vector3 at = Gfx.W(from, 1.1f) + dir * (0.8f + (run.Len - 0.8f) * k);
                        Bits.Emit(Particles.Spark, Particles.Pose.Along, at, dir * 8, 0.2f + 0.24f * k, 1.7f, 0.25f, new Color(1f, 0.97f, 0.9f, 1f), new Color(1f, 0.45f, 0.2f, 0.3f), true);
                        if (i % 2 == 0) Bits.Emit(Particles.Puff, Particles.Pose.Camera, at - Vector3.up * 0.9f, Around(1.4f, 0.8f), 0.55f, 0.5f, 1.3f, new Color(0.85f, 0.8f, 0.72f, 0.4f), new Color(0.85f, 0.8f, 0.72f, 0f), false, 0, 2, R * 6);
                    }
                    Bits.Emit(Particles.Star, Particles.Pose.Camera, Gfx.W(from, 1.2f) + dir * 0.9f, Vector3.zero, 0.16f, 1.2f, 2.8f, new Color(1f, 0.95f, 0.8f, 1f), Fade(color, 0.1f), true);
                    break;
                case Crown.Blizzard:
                    for (int i = left == 0 ? 0 : 2; i > 0; i--) Hail(from + Spot(d.Radius * 0.85f));
                    if (left > 0) break;
                    Sprout("big_frost", from, Quaternion.Euler(0, R * 360, 0), 0, d.Radius / 3f, 0.9f);
                    Ring(from, new Color(0.6f, 0.92f, 1f, 1f), d.Radius * 1.2f, 0.45f);
                    for (int i = 18; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, p + Around(d.Radius * Mathf.Sqrt(R), 0), new Vector3(0, 1.5f + R * 3, 0), 0.45f + R * 0.3f, 0.6f, 0.05f, new Color(0.75f, 0.95f, 1f, 0.75f), new Color(0.4f, 0.8f, 1f, 0f), true, 3);
                    break;
                case Crown.Spears:
                    for (int i = 0; i < 14; i++)
                    {
                        float a = (i + left * 0.5f) * Mathf.PI * 2 / 14;
                        Launch(Models.Env("shot_pike").Mesh, Gfx.W(from, 1.1f) + On(a, 0.5f, 0), Gfx.W(from, 0.35f) + On(a, d.Radius, 0), 0.2f, 0, 0.35f, 1, new Color(0.4f, 1f, 0.9f, 1f));
                    }
                    Ring(from, new Color(1f, 0.82f, 0.4f, 1f), d.Radius * 1.05f, 0.3f);
                    Dust(p, MeshKit.Hex(0xE3BF85), 7, 4f, 1.2f);
                    break;
                case Crown.Orbit: break; // диски и так на виду
                case Crown.Flock: Pecked(from, 1f); break;
                case Crown.Meteor:
                    Erupt(from, d.Radius, true);
                    for (int i = 22; i > 0; i--) { Vector3 v = Around(3f + R * 4, 1.5f + R * 4); Fire(p + v * 0.12f, v, 0.45f + R * 0.35f, 1.5f + R * 0.6f); }
                    Quake(from, d.Radius * 0.9f);
                    Ring(from, new Color(1f, 0.8f, 0.4f, 1f), d.Radius * 1.7f, 0.55f);
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(from, 1.2f), Vector3.zero, 0.35f, 8.5f, 3f, new Color(1f, 0.85f, 0.5f, 0.95f), new Color(1f, 0.4f, 0.1f, 0f), true);
                    break;
                case Crown.Cleave: Slash(from, to - from, new Color(1f, 0.55f, 0.2f, 1f), 2f, false); break;
                case Crown.Harvest:
                    Slash(from, new V2(0, 1), Reaping, 2.9f, false);
                    Slash(from, new V2(0, -1), Reaping, 2.9f, true);
                    Ring(from, Fade(Reaping, 1f), d.Radius * 1.05f, 0.4f);
                    for (int i = 26; i > 0; i--)
                    {
                        // Души вырывает со всего круга и тянет к косе
                        Vector3 off = Around(d.Radius * (0.45f + 0.55f * R), 0);
                        Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(from, 0.4f + R * 0.8f) + off, off * -1.5f + Vector3.up * (0.6f + R), 0.65f, 0.7f + R * 0.3f, 0.12f, new Color(0.62f, 0.36f, 1f, 0.95f), Fade(Reaping, 0.3f), i % 4 == 0, 0, 0, 0, 0, 1.5f);
                        if (i % 3 == 0) Bits.Emit(Particles.Spark, Particles.Pose.Along, Gfx.W(from, 1f) + off, off * -2.4f, 0.4f, 0.4f, 0.08f, new Color(0.7f, 1f, 0.85f, 1f), Fade(SoulGreen, 0.2f), true);
                    }
                    break;
            }
        }

        static V2 Spot(float r) { Vector3 v = Around(r * Mathf.Sqrt(R), 0); return new V2(v.x, v.z); }

        // ---------- Пока приём идёт ----------
        public void Crowns(float dt, float time, List<Feat> feats)
        {
            for (int i = shows.Count - 1; i >= 0; i--)
            {
                Show s = shows[i];
                if (feats.Contains(s.Of)) continue;
                if (s.Of.Kind == Crown.Flock && s.Past < FlockBack + FlockAway) { s.Past += dt; continue; }
                Finish(s);
                shows.RemoveAt(i);
            }
            foreach (var f in feats) if (!shows.Exists(s => s.Of == f)) shows.Add(new Show { Of = f, Turn = Mathf.Atan2(f.Dir.x, f.Dir.y) });
            foreach (var s in shows) Lead(s, dt, time);
            Darts(dt);
        }

        /// <summary>Убирает со сцены всё, что ещё торчит из земли рядом с этим местом: на помост вышел другой герой.</summary>
        public void Clear(V2 at)
        {
            Vector3 mid = Gfx.W(at);
            foreach (var g in growths) if ((g.Look.transform.position - mid).sqrMagnitude < 400) g.Look.gameObject.SetActive(false);
            foreach (var d in darts) if ((d.To - mid).sqrMagnitude < 400) { d.Age = d.Time + d.Stand + 1; d.Look.gameObject.SetActive(false); }
            foreach (var s in shows) if ((Gfx.W(s.Of.At) - mid).sqrMagnitude < 400) s.Past = 99;
            if (cracks != null && (cracks.transform.position - mid).sqrMagnitude < 400) { cracksLeft = 0; cracks.gameObject.SetActive(false); }
        }

        void Finish(Show s)
        {
            if (s.Disc != null) { s.Disc.gameObject.SetActive(false); spareDiscs.Add(s.Disc); }
            if (s.Parts != null) foreach (var p in s.Parts) { p.gameObject.SetActive(false); if (s.Of.Kind == Crown.Orbit) chakrams.Add(p); else if (s.Of.Kind == Crown.Flock) ravens.Add(p); }
        }

        /// <summary>Светлый круг под приёмом: видно, где он бьёт.</summary>
        void Floor(Show s, V2 at, float radius, Color color)
        {
            if (s.Disc == null)
            {
                if (spareDiscs.Count > 0) { s.Disc = spareDiscs[spareDiscs.Count - 1]; spareDiscs.RemoveAt(spareDiscs.Count - 1); }
                else s.Disc = Gfx.Make("crown floor", fillMesh, Gfx.Flat, root, false);
                s.Disc.gameObject.SetActive(true);
            }
            s.Disc.transform.position = Gfx.W(at, 0.065f);
            s.Disc.transform.localScale = Vector3.one * radius;
            Gfx.Color(s.Disc, color, Color.clear);
        }

        void Lead(Show s, float dt, float time)
        {
            Feat f = s.Of;
            CrownDef d = f.Def;
            float grow = Mathf.Clamp01(f.Age / Mathf.Max(0.1f, d.Delay));
            Vector3 mid = Gfx.W(f.At);
            s.In -= dt;
            switch (d.Id)
            {
                case Crown.Whirl:
                    Floor(s, f.At, d.Radius * grow, new Color(1f, 0.42f, 0.1f, 0.3f));
                    s.Turn += dt * 13;
                    for (int guard = 0; s.In <= 0 && guard < 8 && f.Age > d.Delay * 0.6f; guard++)
                    {
                        s.In += 0.006f * Thin;
                        float a = s.Turn + (int)(R * 2.99f) * Mathf.PI * 2 / 3 - R * 0.5f, r = 0.8f + Mathf.Sqrt(R) * (d.Radius - 0.9f);
                        Fire(mid + On(a, r, 0.35f + R * 0.9f), On(a + Mathf.PI * 0.5f, 5.5f, 0.5f + R), 0.28f + R * 0.16f, 0.85f + R * 0.5f);
                        if (R < 0.16f) Bits.Emit(Particles.Spark, Particles.Pose.Along, mid + On(a, r, 1f), On(a + Mathf.PI * 0.4f, 7f, 2f), 0.4f, 0.24f, 0.05f, new Color(1f, 0.95f, 0.7f, 1f), new Color(1f, 0.4f, 0.1f, 0.5f), true, 6);
                    }
                    break;
                case Crown.Arrows:
                    Floor(s, f.At, d.Radius, new Color(1f, 0.8f, 0.35f, 0.26f * grow));
                    for (int guard = 0; s.In <= 0 && guard < 4 && f.Age > d.Delay - 0.24f; guard++)
                    {
                        s.In += 0.032f * Thin;
                        Vector3 to = Gfx.W(f.At + Spot(d.Radius), 0.3f);
                        Launch(Models.Shot("lisa"), to + new Vector3(-1.5f, 8.5f, 1.3f), to, 0.22f, 0, 0.55f, 1.25f, new Color(1f, 0.85f, 0.45f, 1f));
                    }
                    break;
                case Crown.Roots:
                    Floor(s, f.At, d.Radius * grow, new Color(0.35f, 0.95f, 0.35f, 0.3f));
                    if (s.In > 0) break;
                    s.In = 0.03f * Thin;
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, mid + Around(d.Radius * Mathf.Sqrt(R), 0.2f), new Vector3(0, 1.2f + R, 0), 0.8f, 0.2f, 0.04f, new Color(0.65f, 1f, 0.5f, 0.9f), new Color(0.4f, 1f, 0.4f, 0f), true, 0, 0, 0, 0, 1.6f);
                    break;
                case Crown.Bolt:
                    // Свет стягивается к наконечнику
                    if (s.In > 0 || f.Left <= 0) break;
                    s.In = 0.012f * Thin;
                    Vector3 tip = mid + new Vector3(f.Dir.x, 0, f.Dir.y) * 0.9f + Vector3.up * 1.15f, off = Around(0.9f, (R - 0.5f) * 1.4f);
                    Bits.Emit(Particles.Spark, Particles.Pose.Along, tip + off, off * -4.5f, 0.2f, 0.3f, 0.06f, Color.white, new Color(1f, 0.55f, 0.3f, 0.8f), true);
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, tip, Vector3.zero, 0.06f, 0.5f + 1.1f * grow, 0.4f + 0.9f * grow, new Color(1f, 0.6f, 0.35f, 0.5f), new Color(1f, 0.4f, 0.2f, 0f), true);
                    break;
                case Crown.Blizzard:
                    Floor(s, f.At, d.Radius * grow, new Color(0.45f, 0.8f, 1f, 0.34f));
                    s.Turn += dt * 5;
                    for (int guard = 0; s.In <= 0 && guard < 12; guard++)
                    {
                        s.In += 0.0035f * Thin;
                        float a = R * Mathf.PI * 2, r = d.Radius * Mathf.Sqrt(0.05f + 0.95f * R), y = 0.2f + R * 2.6f;
                        Vector3 v = On(a + Mathf.PI * 0.62f, 6.5f, -0.7f);
                        float kind = R;
                        if (kind < 0.5f) Bits.Emit(Particles.Snow, Particles.Pose.Camera, mid + On(a, r, y), v, 0.42f, 0.42f, 0.24f, Color.white, new Color(0.85f, 0.97f, 1f, 0.2f), false, 0, 0, R * 6, 5);
                        else if (kind < 0.72f) Bits.Emit(Particles.Puff, Particles.Pose.Camera, mid + On(a, r * 0.85f, y * 0.7f), v * 0.7f, 0.5f, 1f, 2f, new Color(0.86f, 0.95f, 1f, 0.32f), new Color(0.86f, 0.95f, 1f, 0f), false, 0, 0, R * 6, 2);
                        else Bits.Emit(Particles.Spark, Particles.Pose.Along, mid + On(a, r, y), v * 1.4f, 0.26f, 0.5f, 0.15f, new Color(1f, 1f, 1f, 0.9f), new Color(0.7f, 0.93f, 1f, 0f), false);
                    }
                    break;
                case Crown.Orbit: Disks(s, f, d, mid, dt); break;
                case Crown.Flock: Murder(s, f, d, dt); break;
                case Crown.Meteor: Star(s, f, d, mid, time, dt); break;
                case Crown.Cleave: Wave(s, f, d); break;
                case Crown.Harvest:
                    Floor(s, f.At, d.Radius * grow, new Color(0.42f, 0.16f, 0.75f, 0.45f));
                    for (int guard = 0; s.In <= 0 && guard < 6; guard++)
                    {
                        s.In += 0.009f * Thin;
                        Vector3 side = Around(d.Radius * (0.5f + 0.5f * R), 0);
                        Bits.Emit(Particles.Glow, Particles.Pose.Camera, mid + side + Vector3.up * (0.2f + R), side * -1.9f + On(R * 6, 0.6f, 0.5f), 0.42f, 0.55f, 0.1f, new Color(0.6f, 0.34f, 1f, 0.95f), Fade(Reaping, 0.3f), false);
                    }
                    break;
            }
        }

        /// <summary>Три чакрама ходят вокруг Вихря, круг то шире, то уже.</summary>
        void Disks(Show s, Feat f, CrownDef d, Vector3 mid, float dt)
        {
            if (s.Parts == null)
            {
                s.Parts = new MeshRenderer[3];
                for (int i = 0; i < 3; i++)
                {
                    if (chakrams.Count > 0) { s.Parts[i] = chakrams[chakrams.Count - 1]; chakrams.RemoveAt(chakrams.Count - 1); s.Parts[i].gameObject.SetActive(true); }
                    else s.Parts[i] = Gfx.Make("chakram", Models.Shot("vikhr"), Gfx.Lit, root);
                    Gfx.Color(s.Parts[i], new Color(0.62f, 0.86f, 1f, 1f), new Color(0.2f, 0.55f, 1f, 0.22f));
                }
            }
            s.Turn += dt * 6.4f;
            float open = Mathf.Clamp01(f.Age / 0.35f) * Mathf.Clamp01((d.Time + 0.15f - f.Age) / 0.3f);
            bool trail = s.In <= 0;
            if (trail) s.In = 0.014f * Thin;
            Floor(s, f.At, d.Radius * open, new Color(0.35f, 0.75f, 1f, 0.2f));
            for (int i = 0; i < 3; i++)
            {
                float a = s.Turn + i * Mathf.PI * 2 / 3, r = (d.Radius - 0.75f + 0.4f * Mathf.Sin(f.Age * 3.1f + i)) * open;
                Vector3 at = mid + On(a, r, 1f + 0.15f * Mathf.Sin(f.Age * 5 + i * 2));
                Transform t = s.Parts[i].transform;
                t.position = at;
                t.rotation = Quaternion.Euler(0, f.Age * 1300, 0);
                t.localScale = Vector3.one * (1.9f * (0.35f + 0.65f * open));
                if (!trail) continue;
                Vector3 back = On(a - Mathf.PI * 0.5f, 1.2f, 0);
                Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, back, 0.34f, 0.85f, 0.15f, new Color(0.3f, 0.66f, 1f, 0.7f), new Color(0.2f, 0.5f, 1f, 0f), false);
                if (R < 0.4f) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, On(a + Mathf.PI * 0.5f, 3f, R * 1.5f) + Around(1.2f, 0), 0.25f, 0.22f, 0.05f, Color.white, new Color(0.4f, 0.8f, 1f, 0.4f), true, 4);
            }
        }

        /// <summary>Раскалённый камень кувыркается внутри огня, огонь тянется за ним против падения.</summary>
        static void Plunge(MeshRenderer stone, MeshRenderer fire, Vector3 at, Vector3 way, float size, float time)
        {
            Quaternion nose = Quaternion.Euler(Mathf.Atan2(way.y, Mathf.Sqrt(way.x * way.x + way.z * way.z)) * Mathf.Rad2Deg, Mathf.Atan2(way.x * -1f, way.z * -1f) * Mathf.Rad2Deg, 0);
            stone.transform.position = fire.transform.position = at;
            stone.transform.rotation = nose * Quaternion.Euler(time * 420, 0, 0);
            fire.transform.rotation = nose;
            stone.transform.localScale = Vector3.one * size;
            fire.transform.localScale = Vector3.one * (size * 1.2f);
            Gfx.Color(stone, Color.white, new Color(1f, 0.45f, 0.1f, 0.12f));
            Gfx.Color(fire, Color.white, new Color(0.80f, 0.12f, 0.02f, 0));
        }

        /// <summary>Отметка на земле и звезда, которая на неё падает.</summary>
        void Star(Show s, Feat f, CrownDef d, Vector3 mid, float time, float dt)
        {
            Floor(s, f.At, d.Radius * (0.25f + 0.75f * Mathf.Clamp01(f.Age / d.Delay)), new Color(1f, 0.4f + 0.15f * Mathf.Sin(time * 18), 0.1f, 0.5f));
            float left = d.Delay - f.Age;
            bool falls = left < StarFall;
            if (fallingStar == null)
            {
                if (!falls) return;
                fallingStar = Gfx.Make("falling star", Models.Env("big_star").Mesh, Gfx.Solid, root);
                starFire = Gfx.Make("star fire", Models.Env("big_comet").Mesh, Gfx.Blaze, root, false);
            }
            if (s.Parts == null && falls) s.Parts = new[] { fallingStar, starFire };
            if (fallingStar.gameObject.activeSelf != falls) { fallingStar.gameObject.SetActive(falls); starFire.gameObject.SetActive(falls); }
            if (!falls) return;
            Vector3 way = new Vector3(-3.4f, 11.5f, 2.6f), at = mid + Vector3.up * 0.4f + way * Mathf.Clamp01(left / StarFall);
            Plunge(fallingStar, starFire, at, way, 0.85f, time);
            for (int guard = 0; s.In <= 0 && guard < 6; guard++)
            {
                s.In += 0.012f * Thin;
                Fire(at + way * (0.02f + 0.06f * R) + Around(0.5f * R, 0), way * 0.3f + Around(0.6f, 0), 0.35f + R * 0.2f, 1.9f);
                if (R < 0.25f) Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + way * 0.2f, Around(0.4f, 0.3f), 0.9f, 0.9f, 2f, new Color(0.17f, 0.13f, 0.14f, 0.3f), new Color(0.2f, 0.17f, 0.18f, 0f), false, 0, 0, R * 6);
            }
        }

        /// <summary>Огненный серп бежит по земле, за ним остаётся горящая дорожка.</summary>
        void Wave(Show s, Feat f, CrownDef d)
        {
            float run = (f.Age - d.Delay) * Content.CleaveSpeed;
            if (run < 0) return;
            if (s.Parts == null)
            {
                if (waveMesh == null) waveMesh = Crescent();
                s.Parts = new[] { Gfx.Make("fire wave", waveMesh, Gfx.Flat, root, false) };
            }
            Vector3 dir = new Vector3(f.Dir.x, 0, f.Dir.y), side = new Vector3(f.Dir.y, 0, -f.Dir.x);
            run = Mathf.Min(run, d.Length);
            Vector3 front = Gfx.W(f.At) + dir * run;
            Transform t = s.Parts[0].transform;
            t.position = front + Vector3.up * 0.15f;
            t.rotation = Yaw(f.Dir);
            t.localScale = new Vector3(d.Radius, 1.1f + 0.2f * Mathf.Sin(run * 3), d.Radius);
            Gfx.Color(s.Parts[0], new Color(1f, 0.46f, 0.1f, 1f), Color.clear);
            for (; s.Fall < run; s.Fall += 0.28f * Thin)
                for (int i = 0; i < 3; i++)
                {
                    float w = (R * 2 - 1) * d.Radius * 0.85f;
                    Vector3 at = Gfx.W(f.At, 0.15f) + dir * (s.Fall - Mathf.Abs(w) * 0.4f) + side * w;
                    Fire(at, dir * (i == 0 ? 4f : 0.5f) + Vector3.up * (1f + R * 1.6f), 0.4f + R * 0.5f, 0.95f + R * 0.5f);
                    if (i == 0) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, dir * 5 + Around(1.5f, 2f + R * 2), 0.4f, 0.24f, 0.05f, new Color(1f, 0.95f, 0.7f, 1f), new Color(1f, 0.4f, 0.1f, 0.5f), true, 9);
                }
        }

        // ---------- Летящие куски ----------
        void Launch(Mesh mesh, Vector3 from, Vector3 to, float seconds, float late, float stand, float size, Color tail)
        {
            Dart d = darts.Find(x => !x.Look.gameObject.activeSelf && x.Age > x.Time);
            if (d == null)
            {
                if (darts.Count >= 48) return;
                d = new Dart { Look = Gfx.Make("dart", mesh, Gfx.Solid, root) };
                d.Filter = d.Look.GetComponent<MeshFilter>();
                darts.Add(d);
            }
            d.Filter.sharedMesh = mesh;
            d.From = from; d.To = to; d.Age = -late; d.Time = seconds; d.Stand = stand; d.Size = size; d.Trail = 0; d.Tail = tail; d.Down = false;
            Vector3 way = to - from;
            Transform t = d.Look.transform;
            t.position = from;
            t.rotation = Quaternion.Euler(-Mathf.Atan2(way.y, Mathf.Sqrt(way.x * way.x + way.z * way.z)) * Mathf.Rad2Deg, Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg, 0);
            t.localScale = Vector3.one * size;
            Gfx.Color(d.Look, Color.white, Color.clear);
            d.Look.gameObject.SetActive(late <= 0);
        }

        void Darts(float dt)
        {
            foreach (var d in darts)
            {
                if (d.Age > d.Time + d.Stand) continue;
                d.Age += dt;
                if (d.Age < 0) continue;
                if (d.Age > d.Time + d.Stand) { d.Look.gameObject.SetActive(false); continue; }
                if (!d.Look.gameObject.activeSelf) d.Look.gameObject.SetActive(true);
                float k = Mathf.Clamp01(d.Age / d.Time);
                Vector3 way = d.To - d.From;
                d.Look.transform.position = d.From + way * k;
                if (k < 1)
                {
                    d.Trail -= dt;
                    if (d.Trail > 0) continue;
                    d.Trail = 0.02f * Thin;
                    Bits.Emit(Particles.Spark, Particles.Pose.Along, d.Look.transform.position - way * 0.06f, way * 0.3f, 0.14f, 0.45f * d.Size, 0.1f, Fade(d.Tail, 0.85f), Fade(d.Tail, 0), true);
                    continue;
                }
                if (!d.Down)
                {
                    d.Down = true;
                    if (d.To.y < 0.6f)
                    {
                        Bits.Emit(Particles.Puff, Particles.Pose.Camera, d.To, Around(0.4f, 0.6f), 0.4f, 0.3f, 0.8f, new Color(0.8f, 0.72f, 0.6f, 0.45f), new Color(0.8f, 0.72f, 0.6f, 0f), false, 0, 2, R * 6);
                        for (int i = 0; i < 2; i++) Bits.Emit(Particles.Spark, Particles.Pose.Along, d.To, Around(1.6f, 1.6f + R), 0.25f, 0.2f, 0.04f, new Color(1f, 0.95f, 0.8f, 1f), Fade(d.Tail, 0.4f), true, 9);
                    }
                }
                float sink = Mathf.Clamp01((d.Age - d.Time - d.Stand * 0.6f) / Mathf.Max(0.01f, d.Stand * 0.4f));
                d.Look.transform.localScale = Vector3.one * (d.Size * (1 - sink * 0.9f));
            }
        }

        /// <summary>Кусок льда падает с неба и втыкается.</summary>
        void Hail(V2 at)
        {
            Vector3 to = Gfx.W(at, 0.35f);
            Launch(Models.Env("shot_hail").Mesh, to + new Vector3(1.4f, 7f, 0.8f), to, 0.26f, 0, 0.3f, 1.2f, new Color(0.7f, 0.94f, 1f, 1f));
        }

        /// <summary>Молния из неба: ломаная из ярких штрихов.</summary>
        void Thunder(V2 at)
        {
            Vector3 low = Gfx.W(at, 0.1f), last = low + new Vector3((R - 0.5f) * 2, 8, (R - 0.5f) * 1.5f);
            const int n = 9;
            for (int i = 1; i <= n; i++)
            {
                float k = i / (float)n;
                Vector3 next = new Vector3(Mathf.Lerp(last.x, low.x, k) + (i < n ? (R - 0.5f) * 0.9f : 0), 8 * (1 - k) + 0.1f, Mathf.Lerp(last.z, low.z, k)), way = next - last;
                Bits.Emit(Particles.Spark, Particles.Pose.Along, last + way * 0.5f, way * 0.2f, 0.17f, 1.1f, 0.7f, Color.white, new Color(0.45f, 0.7f, 1f, 0.7f), true);
                Bits.Emit(Particles.Glow, Particles.Pose.Camera, last + way * 0.5f, Vector3.zero, 0.2f, 0.9f, 0.4f, new Color(0.5f, 0.75f, 1f, 0.6f), new Color(0.3f, 0.5f, 1f, 0f), true);
                last = next;
            }
            Bits.Emit(Particles.Star, Particles.Pose.Camera, low + Vector3.up * 0.3f, Vector3.zero, 0.2f, 0.8f, 2.2f, new Color(0.9f, 0.96f, 1f, 1f), new Color(0.4f, 0.65f, 1f, 0f), true, 0, 0, R * 6);
        }

        // ---------- Меши ----------
        /// <summary>Стена огня серпом: x от -1 до 1, вогнутой стороной назад, высотой в метр.</summary>
        static Mesh Crescent()
        {
            var m = new MeshKit();
            const int n = 18;
            Vector3 lastLow = Vector3.zero, lastHigh = Vector3.zero, lastTail = Vector3.zero;
            float lastFade = 0;
            for (int i = 0; i <= n; i++)
            {
                float u = i / (float)n * 2 - 1, fade = 1 - u * u;
                Vector3 low = new Vector3(u, 0, -0.75f * u * u), high = low + new Vector3(0, 0.35f + 0.85f * fade, -0.35f), tail = low - new Vector3(0, 0, 0.35f + 0.9f * fade);
                if (i > 0)
                {
                    Color a = new Color(1, 1, 1, lastFade), b = new Color(1, 1, 1, fade), none = new Color(1, 1, 1, 0);
                    m.Tri(lastLow, lastHigh, high, a, none, none);
                    m.Tri(lastLow, high, low, a, none, b);
                    m.Tri(lastLow, low, tail, a, b, none);
                    m.Tri(lastLow, tail, lastTail, a, none, none);
                }
                lastLow = low; lastHigh = high; lastTail = tail; lastFade = fade;
            }
            return m.Build("fire crescent");
        }
    }
}
