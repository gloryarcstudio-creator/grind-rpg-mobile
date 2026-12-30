using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Башня боссов: сама башня у первого лагеря, запертая до победы над Шатуном, и площадка на её вершине.
    /// У каждого босса своя площадка (art/summit.py), а под ней в дымке стоят его леса, скалы или пики.
    /// </summary>
    public class Spire
    {
        const float Sees = 19, Reads = 7.5f, BowlAt = 8.98f;
        const int Bowls = 8;
        static readonly Vector2 C = new Vector2(0.5f, 0.5f);
        public static readonly Color Light = new Color(1f, 0.78f, 0.36f, 1);
        /// <summary>Из какого камня стена под площадкой. Умножается на серый камень модели.</summary>
        static readonly Color[] stone = { new Color(0.80f, 0.94f, 0.78f), new Color(1.12f, 1.06f, 0.86f), new Color(0.72f, 0.88f, 1.06f), new Color(1.40f, 0.90f, 0.60f), new Color(0.56f, 0.50f, 0.52f), new Color(0.66f, 0.68f, 0.84f) };
        /// <summary>Огонь в чашах: у Стужи он синий, у Морока зелёный.</summary>
        static readonly Color warm = new Color(1f, 0.72f, 0.24f), hot = new Color(1f, 0.26f, 0.05f), cold = new Color(0.62f, 0.90f, 1f), blue = new Color(0.10f, 0.42f, 1f), pale = new Color(0.70f, 1f, 0.66f), green = new Color(0.06f, 0.72f, 0.30f);
        /// <summary>Что видно под башней в дымке: модели этой земли, во сколько раз они больше обычных.</summary>
        static readonly string[][] land =
        {
            new[] { "pine0", "tree1", "pine1", "tree0" }, new[] { "grey1", "grey0", "statue0", "grey1" }, new[] { "snowrock1", "ice0", "snowrock0", "ice1" },
            new[] { "pillar0", "arch0", "pillar0", "obelisk0" }, new[] { "basalt0", "basalt1", "basalt0", "basalt1" }, new[] { "ruin0", "yew0", "ruin1", "yew0" },
        };
        static readonly float[] grown = { 2.3f, 4.2f, 4.0f, 2.8f, 4.4f, 2.6f };
        /// <summary>Дымка под башней. Та, что в файле модели, лесная.</summary>
        static readonly Color[] haze = { MeshKit.Hex(0x7FA0C4), MeshKit.Hex(0xA59A92), MeshKit.Hex(0xAFC6E2), MeshKit.Hex(0xD6B78C), MeshKit.Hex(0x7C4038), MeshKit.Hex(0x4E6E6A) };

        readonly World world;
        readonly Fx fx;
        readonly Bars bars;
        readonly Transform parent, root;
        readonly GameObject door;
        readonly MeshRenderer gleam, ring;
        readonly RectTransform plate, open, shut;
        readonly Text next;
        readonly GameObject gift;
        readonly Mood mood;
        float plateSize, flameIn, moteIn, unlock;
        int told = -1;

        // Площадка собирается при первом подъёме
        Transform top;
        MeshFilter floor, cast, wall, below;
        MeshRenderer stairs, beam, sky;
        Transform[] clouds;
        int zone = -1;
        float bowlIn, risen;
        /// <summary>Огонь на верхушке башни, пока она открыта, и в восьми чашах наверху.</summary>
        Transform beacon;
        float blaze, burnt = 1;
        readonly Transform[] braziers = new Transform[Bowls];

        public Spire(World world, Transform parent, Fx fx, Bars bars)
        {
            this.world = world; this.parent = parent; this.fx = fx; this.bars = bars;
            mood = Mood.Of(world.Circle);
            root = new GameObject("Boss tower").transform;
            root.SetParent(parent, false);
            root.position = Gfx.W(Map.Tower);
            Gfx.Make("tower", Models.Env("spire").Mesh, Gfx.Painted("spire", true), root);
            door = Gfx.Make("tower door", Models.Env("spiredoor").Mesh, Gfx.Painted("spiredoor", true), root).gameObject;
            gleam = Gfx.Make("tower light", Doorway(), Gfx.Flat, root, false);
            ring = Gfx.Make("tower ring", Landing(), Gfx.Flat, root, false);
            ring.transform.localPosition = Gfx.W(Map.TowerDoor - Map.Tower, 0.05f);
            unlock = world.TowerOpen ? 1 : 0;
            beacon = Flame.Bowl(root, new Vector3(0, 6.36f, 0), 0.72f, 1.9f, Flame.Warm, 0.17f);
            beacon.gameObject.SetActive(false);

            plate = Ui.Pic("hud_pill", bars.Root.transform, Vector2.zero, Vector2.zero, new Vector2(190, 54), Color.white, 96f / 54).rectTransform;
            open = Ui.Node("open", plate, C, Vector2.zero, new Vector2(190, 54));
            Ui.Icn("tower", open, C, new Vector2(-66, 3), 56);
            next = Ui.Label("", open, C, new Vector2(24, 0), new Vector2(130, 44), 25, Ui.Gold);
            gift = Ui.Pic("circle", open, new Vector2(1, 1), new Vector2(-6, -6), new Vector2(26, 26), Ui.Red).gameObject;
            Ui.Label("!", gift.transform, C, Vector2.zero, new Vector2(26, 26), 19, Color.white);
            shut = Ui.Node("shut", plate, C, Vector2.zero, new Vector2(270, 54));
            Ui.Icn("lock", shut, C, new Vector2(-110, 2), 38);
            Ui.Label(Lang.T("Победи ") + Content.Enemy(Content.TowerKey).Of, shut, C, new Vector2(20, 0), new Vector2(214, 40), 21, Ui.Cream);
            plate.gameObject.SetActive(false);
        }

        /// <summary>Свет в дверном проёме, по форме арки.</summary>
        static Mesh Doorway()
        {
            const float w = 0.6f, h = 1.36f, z = -2.14f;
            const int n = 14;
            var k = new MeshKit();
            var mid = new Vector3(0, 0.95f, z);
            Color core = new Color(1f, 0.88f, 0.5f, 0.42f), rim = new Color(1f, 0.6f, 0.18f, 0.16f);   // дымка, сквозь неё видна лестница
            Vector3 was = new Vector3(w, 0.02f, z), first = was;
            for (int i = 0; i <= n; i++)
            {
                float a = i / (float)n * Mathf.PI;
                var p = new Vector3(Mathf.Cos(a) * w, h + Mathf.Sin(a) * w, z);
                k.Tri(mid, was, p, core, rim, rim);
                was = p;
            }
            var last = new Vector3(-w, 0.02f, z);
            k.Tri(mid, was, last, core, rim, rim);
            k.Tri(mid, last, first, core, rim, rim);
            return k.Build("tower light");
        }

        /// <summary>Золотой круг, в который надо встать.</summary>
        static Mesh Landing()
        {
            var k = new MeshKit();
            k.Ring(0f, 1.18f, 32, new Color(1f, 0.8f, 0.35f, 0.34f), new Color(1f, 0.8f, 0.35f, 0.14f));
            k.Ring(1.18f, 1.3f, 32, new Color(1f, 0.86f, 0.46f, 0.95f), new Color(1f, 0.86f, 0.46f, 0.95f));
            k.Ring(1.3f, 1.62f, 32, new Color(1f, 0.8f, 0.35f, 0.4f), new Color(1f, 0.8f, 0.35f, 0));
            return k.Build("tower ring");
        }

        // ---------- Площадка на вершине ----------
        /// <summary>Отсюда поднимаются выше, когда босс этажа повержен.</summary>
        static V2 StairsAt(int zone) { return Map.Arena(zone) + new V2(0, 5.6f); }
        public bool AtStairs { get { return world.FloorWon && !world.Dead && risen >= 1 && V2.Dist(world.Pos, StairsAt(zone)) < 1.3f; } }
        /// <summary>Каким светом заливает экран при подъёме.</summary>
        public Color Dawn { get { return Near(world.InTower ? Map.ZoneOf(world.Pos) : 0); } }

        /// <summary>Дымка этого круга: ночью она тёмная, на закате рыжая.</summary>
        Color Near(int zone)
        {
            Color c = haze[zone];
            float r = mood.Sky.r + mood.Sun.r * mood.Power * 0.5f, g = mood.Sky.g + mood.Sun.g * mood.Power * 0.5f, b = mood.Sky.b + mood.Sun.b * mood.Power * 0.5f;
            return new Color(Mathf.Min(1, c.r * r), Mathf.Min(1, c.g * g), Mathf.Min(1, c.b * b), 1);
        }

        /// <summary>Готовит площадку к бою на этаже.</summary>
        public void Enter(int zone)
        {
            if (top == null) BuildTop();
            risen = 0;
            if (this.zone == zone) return;
            this.zone = zone;
            for (int i = 0; i < Bowls; i++) Flame.Dye(braziers[i], zone == 2 ? Flame.Cold : zone == 5 ? Flame.Dead : Flame.Warm, i * 0.29f);
            top.position = Gfx.W(Map.Arena(zone));
            StaticModel summit = Models.Env("summit" + zone);
            floor.sharedMesh = summit.Mesh;
            cast.sharedMesh = Solid(summit.Get(Part.Shade));
            wall.sharedMesh = Wall(zone);
            below.sharedMesh = Below(zone);
            var k = new MeshKit();
            Color near = Near(zone), far = Color.Lerp(near, new Color(mood.Sun.r, mood.Sun.g, mood.Sun.b, 1), 0.42f), low = MeshKit.Shade(near, 0.72f);
            k.Quad(new Vector3(-0.5f, -0.5f, 0), new Vector3(0.5f, -0.5f, 0), new Vector3(0.5f, 0.05f, 0), new Vector3(-0.5f, 0.05f, 0), low, near);
            k.Quad(new Vector3(-0.5f, 0.05f, 0), new Vector3(0.5f, 0.05f, 0), new Vector3(0.5f, 0.5f, 0), new Vector3(-0.5f, 0.5f, 0), near, far);
            sky.GetComponent<MeshFilter>().sharedMesh = k.Build("tower sky");
            Color puff = Color.Lerp(near, Color.white, zone == 4 ? 0.25f : zone == 5 ? 0.40f : 0.85f);
            puff.a = 0.9f;
            foreach (var c in clouds) Gfx.Color(c.GetComponent<Renderer>(), puff, Color.clear);
        }

        void BuildTop()
        {
            top = new GameObject("Tower top").transform;
            for (int i = 0; i < Bowls; i++) braziers[i] = Flame.Bowl(top, new Vector3(Mathf.Cos(i * Mathf.PI / 4) * BowlAt, 1.2f, Mathf.Sin(i * Mathf.PI / 4) * BowlAt), 0.36f, 1.0f, Flame.Warm, i * 0.29f);
            top.SetParent(parent, false);
            MeshRenderer slabs = Gfx.Make("floor", null, Gfx.Solid, top), shade = Gfx.Make("floor shade", null, Gfx.Solid, top);
            slabs.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            shade.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly;
            floor = slabs.GetComponent<MeshFilter>();
            cast = shade.GetComponent<MeshFilter>();
            wall = Gfx.Make("wall", null, Gfx.Solid, top, false).GetComponent<MeshFilter>();
            below = Gfx.Make("land below", null, Gfx.Solid, top, false).GetComponent<MeshFilter>();
            sky = Gfx.Make("sky", null, Gfx.Flat, top, false);
            stairs = Gfx.Make("stairs", Landing(), Gfx.Flat, top, false);
            stairs.transform.localPosition = new Vector3(0, 0.06f, 5.6f);
            // Столб света над ступенями
            var k = new MeshKit();
            for (int i = 0; i < 20; i++)
            {
                float a = i / 20f * Mathf.PI * 2, b = (i + 1) / 20f * Mathf.PI * 2;
                Vector3 p = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * 1.2f, q = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)) * 1.2f;
                k.Quad(p, q, q + Vector3.up * 4.6f, p + Vector3.up * 4.6f, new Color(1f, 0.76f, 0.32f, 0.36f), new Color(1f, 0.7f, 0.3f, 0));
            }
            beam = Gfx.Make("beam", k.Build("beam"), Gfx.Shine, top, false);
            beam.transform.localPosition = stairs.transform.localPosition;
            // Облака плывут ниже площадки
            clouds = new Transform[16];
            Material sheet = Vista.SkySheet();
            var kinds = new Mesh[4];
            for (int i = 0; i < kinds.Length; i++) kinds[i] = Vista.Puff(i);
            for (int i = 0; i < clouds.Length; i++)
            {
                MeshRenderer c = Gfx.Make("cloud", kinds[i % 4], sheet, top, false);
                c.sortingOrder = -3;
                clouds[i] = c.transform;
            }
            sky.sortingOrder = -4;
        }

        static Mesh Solid(Hide h)
        {
            var mesh = new Mesh { name = "tower top", vertices = h.Points, normals = h.Normals, colors32 = h.Colors, triangles = h.Triangles };
            mesh.RecalculateBounds();
            return mesh;
        }

        /// <summary>Стена из камня этой земли. Книзу она тонет в дымке своего цвета: в файле она уже тонет в лесной.</summary>
        static Mesh Wall(int zone)
        {
            StaticModel m = Models.Env("roofwall");
            Color tint = stone[zone], mist = haze[zone], file = haze[0];
            var paint = new Color32[m.Colors.Length];
            for (int i = 0; i < paint.Length; i++)
            {
                Color c = m.Colors[i];
                float a = c.a, k = Mathf.Clamp01((-1.2f - m.Points[i].y) / 10.5f) * 0.96f;
                float r = a > 0.99f ? tint.r : 1, g = a > 0.99f ? tint.g : 1, b = a > 0.99f ? tint.b : 1;
                c = new Color(Mathf.Clamp01((c.r - file.r * k) * r + mist.r * k), Mathf.Clamp01((c.g - file.g * k) * g + mist.g * k), Mathf.Clamp01((c.b - file.b * k) * b + mist.b * k), 1);
                c.a = a;
                paint[i] = c;
            }
            var mesh = new Mesh { name = "tower wall", vertices = m.Points, normals = m.Normals, colors32 = paint, triangles = m.Triangles };
            mesh.RecalculateBounds();
            return mesh;
        }

        /// <summary>Земля босса под башней: верхушки леса, скалы, пики. Чем ниже, тем сильнее их съедает дымка.</summary>
        static Mesh Below(int zone)
        {
            const int n = 22, north = 14; // камера смотрит на север, там земля видна чаще и гуще
            Color mist = haze[zone];
            var points = new List<Vector3>();
            var normals = new List<Vector3>();
            var colors = new List<Color32>();
            var faces = new List<int>();
            for (int i = 0; i < n; i++)
            {
                StaticModel m = Models.Env(land[zone][i % 4]);
                float a = i < north ? (i + 0.8f * MeshKit.Hash(i * 7 + zone)) * Mathf.PI / north : Mathf.PI + (i - north + 0.8f * MeshKit.Hash(i * 7 + zone)) * Mathf.PI / (n - north);
                float r = 12f + (i % 2 == 0 ? 0 : 3.4f) + 2.2f * MeshKit.Hash(i * 11 + zone * 3 + 1), size = grown[zone] * (0.8f + 0.45f * MeshKit.Hash(i * 13 + 2)), turn = MeshKit.Hash(i * 5 + 4) * 6.28f;
                float cs = Mathf.Cos(turn), sn = Mathf.Sin(turn), top = -1.4f - 2.4f * MeshKit.Hash(i * 17 + 5) - m.Height * size;
                int first = points.Count;
                for (int j = 0; j < m.Points.Length; j++)
                {
                    Vector3 p = m.Points[j], q = m.Normals[j];
                    points.Add(new Vector3((p.x * cs + p.z * sn) * size + Mathf.Cos(a) * r, p.y * size + top, (p.z * cs - p.x * sn) * size + Mathf.Sin(a) * r));
                    normals.Add(new Vector3(q.x * cs + q.z * sn, q.y, q.z * cs - q.x * sn));
                    Color c = m.Colors[j];
                    float glow = c.a;
                    c = Color.Lerp(c, mist, 0.26f + 0.74f * Mathf.Clamp01((-2.2f - points[first + j].y) / 7.5f));
                    c.a = glow;
                    colors.Add(c);
                }
                foreach (int t in m.Triangles) faces.Add(first + t);
            }
            var mesh = new Mesh { name = "land below", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32, vertices = points.ToArray(), normals = normals.ToArray(), colors32 = colors.ToArray(), triangles = faces.ToArray() };
            mesh.RecalculateBounds();
            return mesh;
        }

        // ---------- Каждый кадр ----------
        public void Tick(float dt, float time, Vector3 focus, bool scene, Camera cam)
        {
            Vector3 at = root.position;
            bool near = (at - focus).sqrMagnitude < Sees * Sees;
            if (root.gameObject.activeSelf != near) root.gameObject.SetActive(near);
            if (near) Outside(dt, time, at);
            Plate(dt, near && V2.Dist(world.Pos, Map.TowerDoor) < Reads && !scene && !world.Dead, at);
            if (top == null) return;
            bool up = Map.OnArena(new V2(focus.x, focus.z));
            if (top.gameObject.activeSelf != up) top.gameObject.SetActive(up);
            if (up) Inside(dt, time, cam);
        }

        void Outside(float dt, float time, Vector3 at)
        {
            bool free = world.TowerOpen;
            if (free && unlock < 1)
            {
                // Створки растворяются, из проёма льётся свет
                if (unlock <= 0) fx.Rise(at + new Vector3(0, 0.6f, -2.3f), Light, 40, 0.9f);
                unlock = Mathf.Min(1, unlock + dt * 0.9f);
                Gfx.Color(door.GetComponent<Renderer>(), new Color(1, 1, 1, 1 - unlock), Color.clear);
            }
            if (door.activeSelf != unlock < 1) door.SetActive(unlock < 1);
            if (gleam.gameObject.activeSelf != free) { gleam.gameObject.SetActive(free); ring.gameObject.SetActive(free); }
            // Отряд за Башней виден сквозь неё, поэтому огонь на крыше в это время пригасает
            V2 way = world.Pos - Map.Tower;
            bool behind = way.y > 2.2f && way.y < 7.2f && Mathf.Abs(way.x) < 1.7f;
            blaze = Mathf.MoveTowards(blaze, free && !behind ? 1 : 0, dt * 3.5f);
            if (beacon.gameObject.activeSelf != blaze > 0) beacon.gameObject.SetActive(blaze > 0);
            if (blaze > 0 && blaze != burnt) beacon.localScale = new Vector3(0.6f + 0.4f * blaze, blaze, 0.6f + 0.4f * blaze);
            burnt = blaze;
            if (!free) return;
            float beat = 0.86f + Mathf.Sin(time * 2.3f) * 0.14f;
            Gfx.Color(gleam, new Color(1, 1, 1, unlock * beat), Color.clear);
            Gfx.Color(ring, new Color(1, 1, 1, unlock * (0.7f + 0.3f * beat)), Color.clear);
            ring.transform.localScale = Vector3.one * (1 + Mathf.Sin(time * 2.3f) * 0.03f);
            flameIn -= dt;
            for (int guard = 0; flameIn <= 0 && guard < 4; guard++)
            {
                flameIn += 0.14f;
                if (blaze > 0.6f) Lick(at + new Vector3(0, 7.3f, 0), 0.5f, 0.6f, warm, hot);
            }
            moteIn -= dt;
            if (moteIn > 0) return;
            moteIn = 0.12f;
            float a = Random.value * Mathf.PI * 2;
            Vector3 mote = Gfx.W(Map.TowerDoor, 0.1f) + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * 1.2f;
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, mote, new Vector3(0, 0.7f + Random.value * 0.6f, 0), 1.2f, 0.16f, 0.04f, new Color(1f, 0.72f, 0.2f, 0.95f), new Color(1f, 0.6f, 0.2f, 0), false);
        }

        /// <summary>Язычок, который сорвался с пламени, и искра.</summary>
        void Lick(Vector3 at, float wide, float size, Color core, Color tip)
        {
            float a = Random.value * Mathf.PI * 2, r = Mathf.Sqrt(Random.value) * wide, heat = 1 - r / wide;
            fx.Bits.Emit(Particles.Flame, Particles.Pose.Camera, at + new Vector3(Mathf.Cos(a) * r, 0.1f, Mathf.Sin(a) * r), new Vector3(-Mathf.Cos(a) * r * 0.7f, 1.2f + heat * 1.5f, -Mathf.Sin(a) * r * 0.7f), 0.45f + heat * 0.35f,
                size * (0.8f + Random.value * 0.4f), size * 0.2f, new Color(core.r, core.g, core.b, 0.85f), new Color(tip.r, tip.g, tip.b, 0), true, 0, 0.4f, 0, 0, 0.35f);
            if (Random.value < 0.08f) fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3((Random.value - 0.5f) * 0.9f, 1.6f + Random.value * 1.4f, (Random.value - 0.5f) * 0.9f), 1.1f, 0.08f, 0.03f, new Color(core.r, core.g, core.b, 1f), new Color(tip.r, tip.g, tip.b, 0), true);
        }

        void Plate(float dt, bool on, Vector3 at)
        {
            plateSize = Mathf.MoveTowards(plateSize, on ? 1 : 0, dt * 5);
            if (plate.gameObject.activeSelf != plateSize > 0) plate.gameObject.SetActive(plateSize > 0);
            if (plateSize <= 0) return;
            bool free = world.TowerOpen;
            int now = free ? world.Floor + 1 : 0;
            if (told != now)
            {
                told = now;
                open.gameObject.SetActive(free);
                shut.gameObject.SetActive(!free);
                plate.sizeDelta = new Vector2(free ? 190 : 270, 54);
                next.text = Lang.T("Этаж ") + now;
            }
            if (free && gift.activeSelf != world.TributeReady) gift.SetActive(world.TributeReady);
            bars.Place(plate, bars.ToUi(at + new Vector3(0, 4.85f, -2f))); // на золотом пояске: выше её закрыло бы задание
            plate.localScale = Vector3.one * plateSize;
        }

        void Inside(float dt, float time, Camera cam)
        {
            // Небо стоит за всем, что видно, и всегда лицом к камере
            float d = cam.farClipPlane - 1.5f, tall = 2 * d * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * 1.04f;
            Transform eye = cam.transform;
            sky.transform.position = eye.position + eye.forward * d;
            sky.transform.rotation = eye.rotation;
            sky.transform.localScale = new Vector3(tall * Mathf.Max(0.3f, Screen.width / (float)Mathf.Max(1, Screen.height)) * 1.04f, tall, 1);
            for (int i = 0; i < clouds.Length; i++)
            {
                // Облака повёрнуты к камере, поэтому сбоку не видно, что они плоские
                float a = i * 2.4f + time * (0.018f + 0.006f * (i % 3)), r = 13f + i % 4 * 2.8f, size = 7f + i % 3 * 2.4f;
                clouds[i].localPosition = new Vector3(Mathf.Cos(a) * r, -5f - i % 5 * 1.3f, Mathf.Sin(a) * r);
                clouds[i].rotation = eye.rotation;
                clouds[i].localScale = new Vector3(i % 2 == 0 ? size : -size, size, 1);
            }
            risen = Mathf.MoveTowards(risen, world.FloorWon ? 1 : 0, dt * 0.8f);
            bool way = risen > 0;
            if (stairs.gameObject.activeSelf != way) { stairs.gameObject.SetActive(way); beam.gameObject.SetActive(way); }
            if (way)
            {
                Gfx.Color(stairs, new Color(1, 1, 1, risen * (0.85f + Mathf.Sin(time * 3) * 0.15f)), Color.clear);
                Gfx.Color(beam, new Color(1, 1, 1, risen * (0.85f + Mathf.Sin(time * 2.1f) * 0.15f)), Color.clear);
                beam.transform.localScale = new Vector3(1, risen, 1);
            }
            bowlIn -= dt;
            for (int guard = 0; bowlIn <= 0 && guard < 3; guard++)
            {
                bowlIn += 0.22f;
                for (int i = 0; i < Bowls; i++)
                {
                    float a = i * Mathf.PI / 4;
                    var at = new Vector3(Mathf.Cos(a) * BowlAt, 1.3f, Mathf.Sin(a) * BowlAt);
                    if (Mathf.Abs(top.position.x + at.x - world.Pos.x) < 8) Lick(top.position + at + new Vector3(0, 0.45f, 0), 0.2f, 0.34f, zone == 2 ? cold : zone == 5 ? pale : warm, zone == 2 ? blue : zone == 5 ? green : hot);
                }
            }
        }
    }
}
