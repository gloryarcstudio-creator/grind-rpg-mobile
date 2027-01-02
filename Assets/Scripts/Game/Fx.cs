using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Следы ударов, снаряды, вспышки, пыль и круги на земле.</summary>
    public partial class Fx
    {
        class Bit { public MeshRenderer Look; public Transform T; public Vector3 V, Spin; public float Life, Max, Size; }
        class Flash { public MeshRenderer Look; public Transform T; public float Life, Max, From, To, Yaw, Sweep; public Quaternion Tilt; public Color Tint; public bool Active; }
        class Arrow { public MeshFilter Filter; public MeshRenderer Face, Tail; public Transform T; public string Look; public float Trail; }

        /// <summary>Отметка на земле, куда ударит огонь, и сам летящий снаряд.</summary>
        class Peril { public MeshRenderer Zone, Rim, Fill, Ball, Tail, Pot, Shard, Ray; public Mark Mark; public float Trail; }

        public readonly Particles Bits;
        readonly Transform root;
        readonly Camera cam;
        readonly List<Bit> debris = new List<Bit>();
        readonly List<Flash> slashes = new List<Flash>(), rings = new List<Flash>(), crests = new List<Flash>();
        readonly List<Arrow> arrows = new List<Arrow>();
        readonly List<Flash> scars = new List<Flash>();
        readonly List<Peril> perils = new List<Peril>();
        readonly MeshRenderer warn, cone;
        V2 warnAt;
        readonly Mesh fillMesh;
        float warnLeft, streamIn, burnIn;
        int nextBit, nextSlash, nextRing, nextScar;

        public Fx(Transform root, Camera cam)
        {
            this.root = root;
            this.cam = cam;
            Bits = new Particles(root, cam);
            Heap = new Remains(root);
            var chips = new Mesh[4];
            for (int i = 0; i < chips.Length; i++)
            {
                var chip = new MeshKit();
                chip.Blob(Vector3.zero, new Vector3(0.72f - 0.08f * i, 0.4f + 0.05f * i, 0.56f), Color.white, 0.38f, 7 + i * 5, 0.6f);
                chips[i] = chip.Build("chip");
            }
            for (int i = 0; i < 40; i++)
            {
                var look = Gfx.Make("chip", chips[i % chips.Length], Gfx.Lit, root, false);
                look.gameObject.SetActive(false);
                debris.Add(new Bit { Look = look, T = look.transform });
            }

            Mesh[] arcs = { Arc(3), Arc(17), Arc(41) };
            for (int i = 0; i < 8; i++) slashes.Add(NewFlash(arcs[i % arcs.Length], "slash", Gfx.Trail));

            Mesh wave = Wave(), crest = Crest();
            for (int i = 0; i < 8; i++) { rings.Add(NewFlash(wave, "ring", Gfx.Flat)); crests.Add(NewFlash(crest, "ring crest", Gfx.Shine)); }

            var fill = new MeshKit(); fill.Ring(0f, 1f, 40, new Color(1, 1, 1, 0.35f), new Color(1, 1, 1, 0.8f));
            fillMesh = fill.Build("floor fill");
            warn = NewZone("warn");
            cone = NewZone("cone");
            var burnt = new MeshKit();
            burnt.Ring(0f, 0.5f, 28, Color.white, new Color(1, 1, 1, 0.8f));
            burnt.Ring(0.5f, 1f, 28, new Color(1, 1, 1, 0.8f), new Color(1, 1, 1, 0f));
            Mesh burntMesh = burnt.Build("scar");
            for (int i = 0; i < 6; i++) scars.Add(NewFlash(burntMesh, "scar", Gfx.Flat));
            ReadyStrikes();
            ReadyRibbons();
        }

        /// <summary>Волна по земле: тонкий яркий гребень, за ним к середине тянутся лучи разной длины.</summary>
        static Mesh Wave()
        {
            const int Sides = 60;
            var kit = new MeshKit();
            Color none = new Color(1, 1, 1, 0), soft = new Color(1, 1, 1, 0.42f), full = new Color(1, 1, 1, 0.95f);
            for (int i = 0; i < Sides; i++)
            {
                float a = i * Mathf.PI * 2 / Sides, b = (i + 1) * Mathf.PI * 2 / Sides, m = (a + b) * 0.5f;
                float deep = 0.80f - 0.20f * Mathf.Abs(Mathf.Sin(i * 2.1f)) - (i % 5 == 0 ? 0.16f : 0);
                Vector3 l = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), r = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)), tip = new Vector3(Mathf.Cos(m), 0, Mathf.Sin(m)) * deep;
                kit.Tri(tip, r * 0.925f, l * 0.925f, none, soft, soft);
            }
            kit.Ring(0.925f, 0.962f, Sides, soft, full);
            kit.Ring(0.962f, 0.980f, Sides, full, full);
            kit.Ring(0.980f, 1.012f, Sides, full, none);
            return kit.Build("ring");
        }

        /// <summary>Свет на гребне волны и тонкое кольцо, что бежит следом.</summary>
        static Mesh Crest()
        {
            var kit = new MeshKit();
            Color none = new Color(1, 1, 1, 0), full = new Color(1, 1, 1, 0.8f), thin = new Color(1, 1, 1, 0.34f);
            kit.Ring(0.935f, 0.970f, 60, none, full);
            kit.Ring(0.970f, 0.990f, 60, full, none);
            kit.Ring(0.800f, 0.815f, 60, none, thin);
            kit.Ring(0.815f, 0.830f, 60, thin, none);
            return kit.Build("ring crest");
        }

        /// <summary>Полумесяц для EmberTrail.shader: голова сплошная, хвост рвётся на пряди.</summary>
        static Mesh Arc(float seed)
        {
            const int n = 24;
            var points = new Vector3[(n + 1) * 2];
            var spots = new Vector2[(n + 1) * 2];
            var colors = new Color32[(n + 1) * 2];
            var tris = new int[n * 6];
            for (int i = 0; i <= n; i++)
            {
                float u = i / (float)n, a = Mathf.Lerp(-95, 75, u) * Mathf.Deg2Rad, fat = 0.7f * Mathf.Sqrt(Mathf.Max(0, Mathf.Sin(Mathf.Pow(u, 1.35f) * Mathf.PI)));
                Vector3 d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a));
                points[i * 2] = d * (1.5f - fat);
                points[i * 2 + 1] = d * 1.54f;
                for (int k = 0; k < 2; k++)
                {
                    spots[i * 2 + k] = new Vector2(seed + u * 4.4f, k);
                    colors[i * 2 + k] = new Color(1, 1, 1, Mathf.Min(0.88f, u * 1.2f));
                }
                if (i == n) break;
                int v = i * 2, t = i * 6;
                tris[t] = v; tris[t + 1] = v + 1; tris[t + 2] = v + 3; tris[t + 3] = v; tris[t + 4] = v + 3; tris[t + 5] = v + 2;
            }
            var mesh = new Mesh { name = "slash" };
            mesh.vertices = points;
            mesh.uv = spots;
            mesh.colors32 = colors;
            mesh.triangles = tris;
            mesh.RecalculateBounds();
            return mesh;
        }

        Flash NewFlash(Mesh mesh, string name, Material mat)
        {
            var look = Gfx.Make(name, mesh, mat, root, false);
            look.gameObject.SetActive(false);
            return new Flash { Look = look, T = look.transform };
        }

        static float R { get { return Random.value; } }
        static Vector3 Around(float side, float up) { float a = R * Mathf.PI * 2; return new Vector3(Mathf.Cos(a) * side, up, Mathf.Sin(a) * side); }
        static Color Fade(Color c, float a) { c.a = a; return c; }

        /// <summary>Крупные осколки: камни, щепки, комья.</summary>
        public void Burst(Vector3 at, Color color, int count, float power, float size)
        {
            for (int i = 0; i < count; i++)
            {
                Bit b = debris[nextBit++ % debris.Count];
                b.V = Around(R * power, power * (0.6f + R * 0.8f));
                b.Spin = new Vector3(R * 600, R * 600, 0);
                b.Max = b.Life = 0.45f + R * 0.4f;
                b.Size = size * (0.6f + R * 0.8f);
                b.T.position = at;
                b.T.rotation = Quaternion.Euler(b.Spin);
                b.T.localScale = Vector3.one * b.Size;
                b.Look.gameObject.SetActive(true);
                Gfx.Color(b.Look, MeshKit.Shade(color, 0.85f + R * 0.3f), Color.clear);
            }
        }

        /// <summary>Попадание: вспышка-звезда и искры от удара.</summary>
        public void Impact(Vector3 at, V2 dir, Color color, bool strong)
        {
            float k = strong ? 1.6f : 0.7f; // обычный удар видно по клинку и по самому врагу, вспышка его лишь отмечает
            at = at - cam.transform.forward * 1.1f; // ближе к камере, чтобы вспышку не закрыло тело врага
            Bits.Emit(Particles.Star, Particles.Pose.Camera, at, Vector3.zero, 0.13f, 0.5f * k, 1.25f * k, new Color(1, 1, 0.92f, 1), Fade(color, 0.2f), true, 0, 0, R * 6);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, Vector3.zero, 0.2f, 1.5f * k, 0.6f * k, Fade(color, 0.55f), Fade(color, 0), true);
            var push = new Vector3(dir.x, 0, dir.y) * 2.6f;
            for (int i = strong ? 9 : 5; i > 0; i--)
                Bits.Emit(Particles.Spark, Particles.Pose.Along, at, push * (0.4f + R) + Around(1.2f + R * 2.4f, 1f + R * 3.4f), 0.2f + R * 0.22f, strong ? 0.38f : 0.24f, 0.05f, new Color(1, 0.96f, 0.8f, 1), Fade(color, 0.6f), true, 11, 2);
        }

        public void Dust(Vector3 at, Color color, int count, float power, float size)
        {
            for (int i = 0; i < count; i++)
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + Around(0.12f * power, 0.05f), Around(power * (0.3f + R * 0.5f), 0.25f + R * 0.45f * power), 0.45f + R * 0.35f, size * 0.5f, size * (1.1f + R * 0.6f), Fade(color, 0.6f), Fade(color, 0), false, 0, 3f, R * 6, (R - 0.5f) * 2);
        }

        /// <summary>Тормозит юзом: пыль и комья летят вперёд, туда, куда его несло. big — крупнее ли это обычного бойца.</summary>
        public void Skid(Vector3 at, V2 way, Color color, float big)
        {
            var along = new Vector3(way.x, 0, way.y);
            for (int i = 0; i < 7; i++)
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + along * (0.1f + R * 0.25f) + Around(0.14f, 0.05f), along * (1.1f + R * 1.9f) + Around(0.35f, 0.3f + R * 0.5f), 0.4f + R * 0.35f, 0.2f * big, (0.62f + R * 0.5f) * big, Fade(MeshKit.Shade(color, 1.12f), 0.78f), Fade(color, 0), false, -0.2f, 2.6f);
            Color clod = MeshKit.Shade(color, 0.62f);
            for (int i = 0; i < 8; i++)
                Bits.Emit(Particles.Chip, Particles.Pose.Camera, at + along * 0.25f + Around(0.16f, 0.06f), along * (1.6f + R * 2.4f) + Around(0.8f, 1.1f + R * 1.5f), 0.34f + R * 0.2f, (0.07f + R * 0.07f) * big, 0.04f, Fade(clod, 1), Fade(clod, 0.7f), false, 8, 0.4f, R * 6, (R - 0.5f) * 14);
        }

        /// <summary>Рухнуло что-то огромное: пыль валом катится из-под тела во все стороны. body — насколько широко лежит тело.</summary>
        public void Wave(Vector3 at, Color color, float body, float power)
        {
            const int Clouds = 26;
            for (int i = 0; i < Clouds; i++)
            {
                float a = (i + R * 0.8f) * Mathf.PI * 2 / Clouds, far = 0.75f + R * 0.5f;
                var way = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + way * (body * far), way * (power * (0.7f + R * 0.6f)) + new Vector3(0, 0.25f + R * 0.5f, 0), 0.7f + R * 0.5f, 0.45f + R * 0.35f, 0.9f + R * 1.1f, Fade(MeshKit.Shade(color, 0.86f + R * 0.24f), 0.74f), Fade(color, 0), false, 0, 2.6f, R * 6, (R - 0.5f) * 1.6f);
            }
        }

        /// <summary>Искры вверх: награда, лечение, очаг.</summary>
        public void Rise(Vector3 at, Color color, int count, float radius)
        {
            for (int i = 0; i < count; i++)
                Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Around(radius * Mathf.Sqrt(R), R * 0.4f), new Vector3(0, 1.4f + R * 1.8f, 0), 0.5f + R * 0.5f, 0.10f + R * 0.12f, 0.02f, Fade(color, 1), Fade(color, 0.3f), true, 0, 0.6f, 0, 0, 1.2f);
        }

        static readonly Color GazeHot = new Color(0.34f, 1f, 0.52f, 0.62f), GazeMid = new Color(0.04f, 0.78f, 0.32f, 0.62f), GazeCool = new Color(0, 0.34f, 0.12f, 0);

        /// <summary>Живой огонь в глазницах: языки срываются наружу и вверх, в глубине тлеет свет.</summary>
        public void Gaze(Actor a, float dt)
        {
            Flare[] all = a.Look.Flares;
            if (all == null || dt <= 0 || !a.Go.activeSelf) return;
            for (int i = 0; i < all.Length; i++)
            {
                Vector3 at, way;
                float k = all[i].Size * a.Tall / 3f;
                if (!a.FlareAt(i, out at, out way)) continue;
                if (R < dt * 20) Bits.Emit(Particles.Flame, Particles.Pose.Camera, at + Around(0.012f * k, 0), way * ((0.30f + R * 0.25f) * k) + Vector3.up * ((0.30f + R * 0.30f) * k), 0.30f + R * 0.18f, (0.17f + R * 0.08f) * k, 0.13f * k, R < 0.3f ? GazeHot : GazeMid, GazeCool, true, -1.0f * k, 0.8f, (R - 0.5f) * 0.5f - way.x * 0.5f, (R - 0.5f) * 1.2f);
                if (R < dt * 7) Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + way * (0.03f * k), Vector3.up * (0.1f * k), 0.5f, 0.36f * k, 0.44f * k, Fade(GazeMid, 0.22f), Fade(GazeMid, 0), true);
            }
        }

        /// <summary>Выпад копьём: светлая полоса от героя к цели. Приём бьёт дальше и ярче.</summary>
        public void Thrust(V2 from, V2 to, Color color, bool strong)
        {
            V2 way = to - from;
            float length = way.Len;
            Vector3 dir = new Vector3(way.Norm.x, 0, way.Norm.y), at = Gfx.W(from, 1.1f);
            int n = strong ? 13 : 4;
            for (int i = 0; i < n; i++)
            {
                float k = (i + 0.5f) / n;
                Bits.Emit(Particles.Spark, Particles.Pose.Along, at + dir * (0.6f + (length - 0.6f) * k), dir * (strong ? 9f : 5f), 0.13f + 0.09f * k, strong ? 0.75f : 0.42f, 0.12f, new Color(1, 1, 1, 0.95f), Fade(color, 0.3f), true);
                if (strong) Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + dir * (length * k), Around(0.5f, 0.3f), 0.3f, 0.85f * (1 - k * 0.5f), 0.1f, Fade(color, 0.6f), Fade(color, 0), true);
            }
        }

        // ---------- Огонь дракона и горы ----------
        /// <summary>Дыхание: сначала сектор на земле наливается красным, потом по нему идёт пламя. e == null — никто не дышит.</summary>
        public void Breath(float dt, Enemy e, Vector3 mouth)
        {
            bool on = e != null, fire = on && e.Breath <= Content.BreathTime;
            if (cone.gameObject.activeSelf != on) cone.gameObject.SetActive(on);
            if (!on) return;
            float ready = Mathf.Clamp01((Content.BreathWarn + Content.BreathTime - e.Breath) / Content.BreathWarn), left = Mathf.Clamp01(e.Breath * 3);
            Quaternion yaw = Quaternion.Euler(0, Mathf.Atan2(e.Aim.x, e.Aim.y) * Mathf.Rad2Deg, 0);
            Zone(cone, Sector, e.Pos, e.Aim, e.Def.Breath, Content.BreathHalf * Mathf.Deg2Rad, 0.1f, fire ? 1 : ready * 0.97f, FireHeart, left);
            streamIn -= dt;
            for (int guard = 0; streamIn <= 0 && guard < 7; guard++)
            {
                if (!fire)
                {
                    // Вдох: искры стягиваются к пасти
                    streamIn += 0.035f;
                    Vector3 from = Around(1.1f, (R - 0.4f) * 1.4f);
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, mouth + from, from * -2.4f, 0.4f, 0.16f, 0.05f, new Color(1f, 0.7f, 0.25f, 0.2f), new Color(1f, 0.45f, 0.1f, 1f), true);
                    continue;
                }
                streamIn += 0.0075f;
                float wide = (R + R - 1) * Content.BreathHalf * 0.86f, life = 0.5f + R * 0.2f, reach = e.Def.Breath * (0.75f + R * 0.3f);
                Vector3 way = Quaternion.Euler(0, wide, 0) * yaw * new Vector3(0, 0, 1), to = Gfx.W(e.Pos, 0.25f + R * 0.9f) + way * reach;
                Vector3 speed = (to - mouth) * (1f / life);
                float hot = 1 - Mathf.Abs(wide) / Content.BreathHalf;
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, mouth, speed, life, 0.55f, 1.9f + R * 0.8f, new Color(1f, 0.72f + 0.2f * hot, 0.25f + 0.25f * hot, 0.85f), new Color(1f, 0.2f, 0.03f, 0.12f), true, 0, 0, R * 6, (R - 0.5f) * 3);
                if (R < 0.3f) Bits.Emit(Particles.Spark, Particles.Pose.Along, mouth, speed * 1.15f + Around(0.8f, R), life, 0.3f, 0.08f, new Color(1f, 0.95f, 0.7f, 1f), new Color(1f, 0.4f, 0.1f, 0.5f), true);
                if (R < 0.07f) Bits.Emit(Particles.Puff, Particles.Pose.Camera, to + Vector3.up * 0.4f, new Vector3(0, 1.2f, 0), 0.9f, 0.9f, 2.2f, new Color(0.24f, 0.09f, 0.06f, 0.3f), new Color(0.22f, 0.14f, 0.13f, 0f), false, 0, 0.5f, R * 6, 0.6f);
            }
            streamIn = Mathf.Max(streamIn, -0.03f);
        }

        const float FallTime = 0.55f;

        /// <summary>Круги, куда вот-вот ударит огонь: на гейзерах бурлит земля, а с неба летит снаряд дракона.</summary>
        public void Perils(float dt, float time, List<Hazard> list)
        {
            Safe(list, time);
            while (perils.Count < list.Count)
                perils.Add(new Peril { Zone = NewZone("peril"), Rim = Dormant("peril sign"), Fill = NewPuddle("peril pit"), Ball = Gfx.Make("peril ball", Models.Env("big_star").Mesh, Gfx.Solid, root), Tail = Gfx.Make("peril tail", Models.Env("big_comet").Mesh, Gfx.Blaze, root, false) });
            for (int i = 0; i < perils.Count; i++)
            {
                Peril p = perils[i];
                bool on = i < list.Count, falls = on && list[i].Owner != null && list[i].Of == BossMove.None && list[i].Look == HazardLook.Fire && list[i].Warn < FallTime;
                if (p.Pot != null && p.Pot.gameObject.activeSelf && (!on || list[i].Look != HazardLook.Pot)) p.Pot.gameObject.SetActive(false);
                if (p.Shard != null && p.Shard.gameObject.activeSelf && (!on || list[i].Of != BossMove.Shards)) p.Shard.gameObject.SetActive(false);
                if (p.Ray != null && p.Ray.gameObject.activeSelf && (!on || list[i].Of != BossMove.Beams)) p.Ray.gameObject.SetActive(false);
                if (p.Zone.gameObject.activeSelf != on) p.Zone.gameObject.SetActive(on);
                if (!on) Shape(p, Mark.Plain);
                if (p.Ball.gameObject.activeSelf != falls) p.Ball.gameObject.SetActive(falls);
                if (p.Tail.gameObject.activeSelf != falls) p.Tail.gameObject.SetActive(falls);
                if (!on) continue;
                Hazard h = list[i];
                float ready = 1 - Mathf.Clamp01(h.Warn / h.Time);
                p.Trail += dt;
                if (h.Of >= BossMove.Shards) { FormMark(p, h, i, ready, time); continue; }
                if (h.Of != BossMove.None) { MoveMark(p, h, i, ready, time, dt); continue; }
                if (h.Look >= HazardLook.Leap) { HabitMark(p, h, i, ready, time); continue; }
                Shape(p, Mark.Plain);
                Zone(p.Zone, Disc, h.Pos, h.Pos, h.Radius, 0, 0.08f + i * 0.003f, ready, h.Look == HazardLook.Hands ? GraveHeart : h.Look == HazardLook.Quake ? StoneHeart : FireHeart);
                if (h.Look == HazardLook.Pot) PotFlight(p, h, ready);
                else if (h.Look == HazardLook.Quake) QuakeMark(p, h, ready);
                else if (h.Look == HazardLook.Hands) HandsMark(p, h, ready);
                else if (falls)
                {
                    float k = h.Warn / FallTime;
                    Vector3 fall = new Vector3(-2.6f, 9.5f, 2.2f), at = Gfx.W(h.Pos, 0.4f) + fall * k;
                    Plunge(p.Ball, p.Tail, at, fall, 0.42f, time + i);
                    if (p.Trail < 0.016f) continue;
                    p.Trail = 0;
                    Bits.Emit(Particles.Flame, Particles.Pose.Camera, at + fall * 0.04f, fall * 0.35f, 0.32f + R * 0.15f, 1.15f, 0.25f, new Color(1f, 0.7f, 0.25f, 0.8f), new Color(1f, 0.2f, 0.03f, 0.1f), true, 0, 0, R * 6, R * 3);
                    if (R < 0.3f) Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + fall * 0.08f, Around(0.3f, 0.3f), 0.8f, 0.5f, 1.3f, new Color(0.17f, 0.13f, 0.14f, 0.35f), new Color(0.2f, 0.17f, 0.18f, 0f), false, 0, 0, R * 6);
                }
                else if (h.Owner == null && p.Trail > 0.05f - 0.03f * ready)
                {
                    p.Trail = 0;
                    Vector3 at = Gfx.W(h.Pos, 0.15f) + Around(0.5f * Mathf.Sqrt(R), 0);
                    Bits.Emit(Particles.Flame, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.5f, 0.8f + 2.2f * ready, 0), 0.45f, 0.3f + 0.6f * ready, 0.1f, new Color(1f, 0.6f, 0.16f, 0.7f), new Color(1f, 0.2f, 0.03f, 0.1f), true, 0, 0, (R - 0.5f), R - 0.5f);
                    if (R < 0.3f) Bits.Emit(Particles.Puff, Particles.Pose.Camera, at, new Vector3(0, 1.3f, 0), 0.8f, 0.4f, 1.1f, new Color(0.8f, 0.72f, 0.68f, 0.25f), new Color(0.6f, 0.55f, 0.55f, 0f), false, 0, 0, R * 6);
                }
            }
        }

        /// <summary>Огонь ударил: столб из гейзера или взрыв снаряда.</summary>
        public void Erupt(V2 at, float radius, bool vent)
        {
            Vector3 p = Gfx.W(at, 0.2f);
            Ring(at, new Color(1f, 0.55f, 0.18f, 1f), radius * 1.25f, 0.4f);
            Fireball(p + Vector3.up * 0.4f, radius * (vent ? 0.4f : 0.56f), vent ? 5 : 9, 0.62f, Hot, Ashen);
            for (int i = vent ? 34 : 10; i > 0; i--)
            {
                float k = R;
                Vector3 side = Around(radius * 0.45f * Mathf.Sqrt(R), 0);
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, p + side * (vent ? 0.5f : 1f), vent ? new Vector3(side.x * 0.8f, 3f + 8f * k, side.z * 0.8f) : side * 3.2f + Vector3.up * (1f + 2.6f * k), 0.35f + R * 0.45f, 1f + R * 0.9f, 0.3f, new Color(1f, 0.78f, 0.3f, 0.8f), new Color(1f, 0.18f, 0.03f, 0.08f), true, 0, vent ? 1.4f : 2.4f, R * 6, (R - 0.5f) * 4);
            }
            for (int i = 12; i > 0; i--) Bits.Emit(Particles.Spark, Particles.Pose.Along, p, Around(1.5f + R * 3, 3f + R * 5), 0.5f + R * 0.5f, 0.3f, 0.05f, new Color(1f, 0.93f, 0.65f, 1f), new Color(1f, 0.35f, 0.08f, 0.6f), true, 12, 0.5f);
            Burst(p, MeshKit.Hex(0x5A4A48), vent ? 6 : 9, 4.2f, 0.17f);
            Scar(at, radius * 1.15f);
        }

        /// <summary>Взрыв заклинания Золы: огонь задевает соседей цели.</summary>
        public void Blast(V2 at, float radius)
        {
            Vector3 p = Gfx.W(at, 0.7f);
            Ring(at, new Color(1f, 0.6f, 0.2f, 0.9f), radius, 0.3f);
            Fireball(p, radius * 0.42f, 6, 0.3f, Hot, Ashen);
            for (int i = 6; i > 0; i--)
            {
                Vector3 v = Around(radius * (1.1f + R * 1.4f), 0.4f + R * 1.6f);
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, p, v, 0.3f + R * 0.2f, 0.75f + R * 0.5f, 0.15f, new Color(1f, 0.78f, 0.3f, 0.7f), new Color(1f, 0.2f, 0.03f, 0.08f), true, 0, 2.5f, R * 6, (R - 0.5f) * 4);
            }
        }

        /// <summary>Тёмное пятно гари, которое медленно бледнеет.</summary>
        void Scar(V2 at, float radius)
        {
            Flash f = scars[nextScar++ % scars.Count];
            f.T.position = Gfx.W(at, 0.045f + 0.003f * (nextScar % scars.Count));
            f.Sweep = 0; f.Yaw = 0; f.Tilt = Quaternion.identity;
            Play(f, new Color(0.09f, 0.05f, 0.05f, 0.7f), 4f, radius, radius);
        }

        /// <summary>Огоньки на подожжённых врагах.</summary>
        public void Burning(float dt, List<Enemy> list, V2 near)
        {
            burnIn -= dt;
            if (burnIn > 0) return;
            burnIn = 0.05f;
            foreach (var e in list)
                if (e.Burn > 0 && e.Alive && V2.Dist(e.Pos, near) < 14)
                    Bits.Emit(Particles.Flame, Particles.Pose.Camera, Gfx.W(Gfx.Stands(e), 0.25f + R * e.Def.Radius * 1.2f) + Around(e.Def.Radius * 0.75f * R, 0), new Vector3((R - 0.5f) * 0.4f, 1.3f + R, 0), 0.4f + R * 0.15f, 0.42f + R * 0.3f, 0.08f, new Color(1f, 0.66f, 0.2f, 0.75f), new Color(1f, 0.2f, 0.03f, 0.1f), true, 0, 0, (R - 0.5f), (R - 0.5f) * 2);
        }

        /// <summary>Сердечки: питомца погладили или отряд рад победе.</summary>
        public void Hearts(Vector3 at, int count, float size)
        {
            for (int i = 0; i < count; i++)
            {
                float x = Random.value - 0.5f, k = 0.7f + Random.value * 0.5f;
                var red = i % 3 == 0 ? new Color(1f, 0.55f, 0.66f, 1) : new Color(1f, 0.3f, 0.42f, 1);
                Bits.Emit(Particles.Heart, Particles.Pose.Camera, at + new Vector3(x * size * 2.4f, Random.value * size, 0), new Vector3(x * 0.9f, 0.7f + Random.value * 0.6f, 0), 0.8f + Random.value * 0.5f, size * 0.4f * k, size * k, red, new Color(red.r, red.g, red.b, 0), false, 0, 0.8f, -x * 0.5f, 0, 0.35f);
            }
        }

        /// <summary>Буква сна над тем, кто дремлет.</summary>
        public void Snore(Vector3 at, bool big, float size)
        {
            var soft = new Color(0.86f, 0.94f, 1f, 0.95f);
            Bits.Emit(Particles.Zed, Particles.Pose.Camera, at, new Vector3(0.24f, 0.42f, 0), 2.1f, (big ? 0.17f : 0.12f) * size, (big ? 0.36f : 0.26f) * size, soft, new Color(soft.r, soft.g, soft.b, 0), false, 0, 0.35f, 0.25f, -0.22f, 0.25f);
        }

        /// <summary>След питомца: угольки за жар-птицей, лунная пыль за оленёнком.</summary>
        public void PetTrail(Vector3 at, Color color, float size, float lift)
        {
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Around(0.16f * R, (R - 0.5f) * 0.2f), Around(0.15f, lift * (0.4f + R)), 0.5f + R * 0.5f, size * (0.6f + R * 0.6f), 0.02f, Fade(color, 0.85f), Fade(color, 0), true, 0, 1f);
        }

        /// <summary>Золотой зверь искрится: пару раз в секунду на нём вспыхивает звёздочка.</summary>
        public void Gilded(Actor a, V2 at, float wide, float dt)
        {
            if (R > dt * 2.4f) return;
            Vector3 p = Gfx.W(at, Mathf.Max(0.3f, a.Tall * (0.3f + 0.6f * R))) + Around(wide * Mathf.Sqrt(R), 0);
            Twinkle(p - cam.transform.forward * (wide + 0.2f), 0.6f);
        }

        /// <summary>Звёздочка на золоте: вспыхивает и гаснет на месте.</summary>
        public void Twinkle(Vector3 at, float size)
        {
            size *= 0.7f + R * 0.6f;
            Bits.Emit(Particles.Star, Particles.Pose.Camera, at, Vector3.zero, 0.34f + R * 0.2f, size, 0.02f, new Color(1f, 0.97f, 0.8f, 1f), new Color(1f, 0.8f, 0.35f, 0.5f), true, 0, 0, R * 1.5f, 2f);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, Vector3.zero, 0.4f, size * 0.9f, size * 0.3f, new Color(1f, 0.8f, 0.35f, 0.5f), new Color(1f, 0.7f, 0.2f, 0f), true);
        }

        public void Slash(V2 at, V2 dir, Color color, float size, bool flip)
        {
            Flash f = slashes[nextSlash++ % slashes.Count];
            f.T.position = Gfx.W(at, 1f) - cam.transform.forward * 0.2f;
            f.Yaw = Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg;
            f.Tilt = Quaternion.Euler(-6, 0, (flip ? 180 : 0) + 14 + R * 14);
            f.Sweep = flip ? -70 : 70;
            Play(f, color, 0.24f, size, size * 1.2f);
        }

        public void Ring(V2 at, Color color, float to, float seconds)
        {
            int n = nextRing++ % rings.Count;
            float yaw = Random.value * 360;
            Wave(rings[n], at, 0.12f, yaw, color, to, seconds);
            Wave(crests[n], at, 0.13f, yaw, Color.Lerp(color, new Color(1, 1, 1, color.a), 0.45f), to, seconds);
        }

        static void Wave(Flash f, V2 at, float up, float yaw, Color color, float to, float seconds)
        {
            f.T.position = Gfx.W(at, up);
            f.Sweep = 14; f.Yaw = yaw; f.Tilt = Quaternion.identity;
            Play(f, color, seconds, 0.3f, to);
        }

        static void Play(Flash f, Color color, float seconds, float from, float to)
        {
            f.Tint = color; f.Max = f.Life = seconds; f.From = from; f.To = to; f.Active = true;
            f.Look.gameObject.SetActive(true);
            TickFlash(f, 0);
        }

        public void Warn(V2 at)
        {
            warnLeft = World.SlamTime;
            warnAt = at;
            warn.gameObject.SetActive(true);
            Zone(warn, Disc, at, at, World.SlamRadius, 0, 0.1f, 0, StoneHeart);
        }

        public void StopWarn() { warnLeft = 0; warn.gameObject.SetActive(false); }

        public void Tick(float dt, List<Shot> shots)
        {
            foreach (var b in debris)
            {
                if (b.Life <= 0) continue;
                b.Life -= dt;
                if (b.Life <= 0) { b.Look.gameObject.SetActive(false); continue; }
                b.V += Vector3.down * (14 * dt);
                Vector3 p = b.T.position + b.V * dt;
                if (p.y < 0.08f) { p.y = 0.08f; b.V = new Vector3(b.V.x * 0.5f, -b.V.y * 0.35f, b.V.z * 0.5f); }
                b.T.position = p;
                b.T.rotation = Quaternion.Euler(b.Spin * b.Life);
                b.T.localScale = Vector3.one * (b.Size * Mathf.Clamp01(b.Life / b.Max * 2));
            }
            foreach (var f in slashes) if (f.Active) TickFlash(f, dt);
            foreach (var f in rings) if (f.Active) TickFlash(f, dt);
            foreach (var f in crests) if (f.Active) TickFlash(f, dt);
            foreach (var f in scars) if (f.Active) TickFlash(f, dt);

            if (warnLeft > 0)
            {
                warnLeft -= dt;
                Zone(warn, Disc, warnAt, warnAt, World.SlamRadius, 0, 0.1f, Mathf.Clamp01(1 - warnLeft / World.SlamTime), StoneHeart);
                if (warnLeft <= 0) StopWarn();
            }
            Shots(dt, shots);
            Discs(dt);
            TickBoss(dt);
            TickVolley(dt);
            Strikes(dt);
            Swings(dt);
            Hefts(dt);
            Ribbons(dt);
            Bits.Tick(dt);
            Heap.Tick(dt);
        }

        void Shots(float dt, List<Shot> shots)
        {
            while (arrows.Count < shots.Count)
            {
                var look = Gfx.Make("shot", null, Gfx.Lit, root);
                arrows.Add(new Arrow { Filter = look.GetComponent<MeshFilter>(), Face = look, T = look.transform, Tail = NewTail() });
            }
            for (int i = 0; i < arrows.Count; i++)
            {
                Arrow a = arrows[i];
                bool on = i < shots.Count;
                a.T.gameObject.SetActive(on);
                a.Tail.gameObject.SetActive(on);
                if (!on) continue;
                Shot s = shots[i];
                if (a.Look != s.Look) { a.Look = s.Look; a.Filter.sharedMesh = Models.Shot(s.Look); Gfx.Color(a.Face, Color.white, s.Pet && !Fiery(s.Look) && s.Look != "skull" ? Fade(ShotColor(s.Look), 0.85f) : Color.clear); }
                Vector3 at = Gfx.W(s.Pos, 1.15f);
                if (Sent(s, ref at)) { a.T.gameObject.SetActive(false); a.Tail.gameObject.SetActive(false); continue; }
                a.T.position = at;
                float yaw = Mathf.Atan2(s.Dir.x, s.Dir.y) * Mathf.Rad2Deg, born = Born(s);
                bool disc = s.Look == "vikhr" || s.Look == "mara";
                a.T.rotation = disc ? Quaternion.Euler(0, Time.unscaledTime * 1100, 0) : Quaternion.Euler(0, yaw, Roll(s)); // чакрам и серп крутятся плашмя, остальное вокруг пути
                a.T.localScale = Vector3.one * (0.45f + 0.55f * born);
                Streak(a.Tail, s, at);
                a.Trail += dt;
                bool magic = s.Look == "veresk" || s.Look == "sever" || s.Look == "spirit" || s.Look == "djinn" || s.Look == "mara" || s.Look == "ghost" || s.Look == "bonemage" || s.Look == "necro" || Fiery(s.Look) || s.Pet;
                if (a.Trail < (magic ? 0.018f : 0.03f)) continue;
                a.Trail = 0;
                Color c = ShotColor(s.Look);
                Vector3 back = new Vector3(s.Dir.x, 0, s.Dir.y);
                if (magic)
                {
                    // отсвет бежит по земле под заклинанием
                    if (Quality.Level != Quality.Fast) Bits.Emit(Particles.Glow, Particles.Pose.Ground, new Vector3(at.x, 0.05f, at.z), Vector3.zero, 0.16f, 1.9f * born, 1.5f, Fade(c, 0.16f), Fade(c, 0), true);
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, at - back * 0.2f, Around(0.4f, 0.2f), 0.3f, 0.62f, 0.1f, Fade(c, 0.7f), Fade(c, 0), true);
                    if (Fiery(s.Look)) Bits.Emit(Particles.Flame, Particles.Pose.Camera, at - back * 0.25f, Around(0.3f, 0.7f), 0.3f + R * 0.12f, 0.7f, 0.12f, new Color(1f, 0.7f, 0.25f, 0.7f), new Color(1f, 0.2f, 0.03f, 0.1f), true, 0, 0, R * 6, R * 3);
                    else if (R < 0.5f) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, Around(1.3f, 1f) - back * 2, 0.35f, 0.16f, 0.03f, Color.white, Fade(c, 0.5f), true, 3);
                }
                else if (s.Look == "voron") Bits.Emit(Particles.Spark, Particles.Pose.Along, at - back * 0.6f, back * 3f, 0.13f, 0.55f, 0.1f, Fade(c, 0.8f), Fade(c, 0), true);
                else Bits.Emit(Particles.Spark, Particles.Pose.Along, at - back * 0.5f, back * 2f, 0.16f, 0.2f, 0.06f, Fade(c, 0.5f), Fade(c, 0), true);
            }
        }

        /// <summary>Сколько снаряд уже вырос после вылета: 0 у руки, 1 через миг. Сколько ему отпущено жить, решает World.</summary>
        static float Born(Shot s)
        {
            float full = s.Hostile ? 1.3f : s.Life > 1.6f ? 1.8f : 1.6f;
            return Mathf.Clamp01((full - s.Life) / 0.09f);
        }

        /// <summary>Поворот вокруг пути. Стрелу крутит оперение, огонь и листья вьются, череп и призрак только покачиваются: у них есть лицо.</summary>
        static float Roll(Shot s)
        {
            switch (s.Look)
            {
                case "bonemage": case "necro": case "skull": case "ghost": return 14 * Mathf.Sin(s.Life * 11);
                case "sever": return s.Life * 330;
                case "voron": return 0;
                case "lisa": case "klyk": case "bowman": case "bonearcher": case "imp_archer": return s.Life * 620;
                default: return s.Life * 460;
            }
        }

        static bool Fiery(string look) { return look == "zola" || look == "cinder" || look == "salamander" || look == "drake"; }

        public static Color ShotColor(string look)
        {
            switch (look)
            {
                case "veresk": return new Color(0.45f, 1f, 0.55f, 1f);
                case "sever": return new Color(0.5f, 0.88f, 1f, 1f);
                case "spirit": return new Color(0.4f, 0.7f, 1f, 1f);
                case "mara": return Reaping;
                case "ghost": return new Color(0.6f, 1f, 0.95f, 1f);
                case "bonearcher": return new Color(0.7f, 1f, 0.6f, 1f);
                case "bonemage": case "necro": case "skull": return SoulGreen;
                case "fawn": return new Color(0.78f, 0.84f, 1f, 1f);
                case "fire": return new Color(1f, 0.55f, 0.14f, 1f);
                case "zola": case "drake": case "cinder": case "salamander": return new Color(1f, 0.48f, 0.1f, 1f);
                case "imp_archer": return new Color(1f, 0.5f, 0.18f, 1f);
                case "djinn": return new Color(1f, 0.78f, 0.35f, 1f);
                case "cactusman": return new Color(0.75f, 1f, 0.45f, 1f);
                case "vikhr": return new Color(0.55f, 0.8f, 1f, 1f);
                case "voron": return powder;
                default: return new Color(1f, 0.9f, 0.7f, 1f);
            }
        }

        static void TickFlash(Flash f, float dt)
        {
            f.Life -= dt;
            if (f.Life <= 0) { f.Active = false; f.Look.gameObject.SetActive(false); return; }
            float k = 1 - f.Life / f.Max, ease = 1 - (1 - k) * (1 - k);
            f.T.localScale = Vector3.one * Mathf.Lerp(f.From, f.To, ease);
            f.T.rotation = Quaternion.Euler(0, f.Yaw + f.Sweep * (ease - 0.75f), 0) * f.Tilt;
            Color c = f.Tint; c.a *= 1 - k * k;
            Gfx.Color(f.Look, c, Color.clear);
        }
    }
}
