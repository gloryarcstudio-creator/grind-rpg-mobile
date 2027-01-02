using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Древо душ на поляне: само дерево своего возраста, а перед ним три живые жилы, на каждой четыре дара.
    /// Сами дары (цветок, оправа, камни уровней) рисует окно поверх сцены, см. Gift.cs и TreeWindow.cs, здесь их места, рост и свет за ними.
    /// Купленный уровень виден как сок: свет бежит от корней по жиле и вливается в цветок.
    /// </summary>
    public partial class Podium
    {
        class Bloom
        {
            public Transform At;
            public MeshRenderer Halo;
            public Vector3 Home;
            public int Level, Want;
            public bool Open, WantOpen;
            /// <summary>Насколько раскрылся бутон и цветок, от 0 до 1, и вспышка от только что пришедшего сока.</summary>
            public float Bud, Flower, Flash;
        }

        /// <summary>Сок в пути: к какому дару бежит и какую часть дороги прошёл.</summary>
        class Sap { public int Boon; public float Way; }

        const float TreeRoom = 5.35f, TreeWide = 3.95f, TreeGround = -0.6f, SapSpeed = 7.5f, OrbSize = 0.27f;
        /// <summary>На сколько цветы ближе к камере, чем ствол: крона не должна их закрывать.</summary>
        const float Before = 2.9f;
        const int Smooth = 9;
        static readonly float[] treeSizes = { 2.1f, 1.42f, 1.2f, 1.06f };
        static readonly Color soul = new Color(0.45f, 0.93f, 1f, 1);
        static readonly Mood night = new Mood
        {
            Sun = MeshKit.Hex(0xB4C6FF), Power = 0.66f, Sky = MeshKit.Hex(0x5470B8), Side = MeshKit.Hex(0x4A4C8C), Low = MeshKit.Hex(0x30365C), Back = MeshKit.Hex(0x161C38)
        };

        Transform treeRoot, arbor;
        Renderer[] treeWood, treeCrown;
        MeshRenderer treeHalo;
        Bloom[] blooms;
        readonly List<Vector3[]> veins = new List<Vector3[]>();
        MeshRenderer[] barks, saps;
        readonly List<Sap> running = new List<Sap>();
        bool treeOn, treeAwake;
        int treeStage;
        float treeSwell = 1, treeMote, treeLeaf;

        public bool TreeShown { get { return treeOn; } }
        /// <summary>Сок дошёл, дар вырос.</summary>
        public System.Action<int> OnRipe;
        /// <summary>Сок ещё бежит по жилам.</summary>
        public bool Flowing { get { return running.Count > 0; } }

        /// <summary>Место дара: средняя ветвь прямая, крайние расходятся в стороны, как у настоящей кроны. По этим же точкам art/soultree.py лепит сами ветви.</summary>
        static Vector3 Limb(int boon)
        {
            int branch = boon / Content.BoonsInBranch, place = boon % Content.BoonsInBranch;
            if (branch == 1) return new Vector3(new[] { 0.05f, -0.1f, 0.08f, -0.03f }[place], 0.88f + place * 0.98f, 0);
            float x = new[] { 0.86f, 1.32f, 1.44f, 1.2f }[place];
            return new Vector3(branch == 0 ? -x : x, 0.62f + place * 0.96f, 0);
        }

        /// <summary>Где дар на экране, чтобы окно поставило на него значок и кнопку.</summary>
        public Vector3 OrbAt(int boon) { return root.position + blooms[boon].At.localPosition; }
        /// <summary>Радиус дара в мире: по нему окно считает размер значка.</summary>
        public float OrbRadius(int boon) { return OrbSize * blooms[boon].At.localScale.x; }
        /// <summary>Каким окно рисует дар: выращенный уровень (сок уже добежал), насколько раскрыт цветок и вспышка.</summary>
        public void OrbLook(int boon, out int level, out bool open, out float flower, out float flash)
        {
            Bloom b = blooms[boon];
            level = Mathf.Max(0, b.Level);
            open = b.Open;
            flower = b.Flower;
            flash = b.Flash;
        }
        /// <summary>Место таблички с именем ветви, над её верхушкой.</summary>
        public Vector3 LimbTop(int branch) { return root.position + Limb(branch * Content.BoonsInBranch + Content.BoonsInBranch - 1) + new Vector3(branch == 1 ? 0 : branch == 0 ? -0.06f : 0.06f, 0.65f, 0); }

        // ---------- Сборка ----------
        void BuildTree()
        {
            treeRoot = new GameObject("Soul tree").transform;
            treeRoot.SetParent(root, false);
            treeRoot.localPosition = new Vector3(0, TreeGround, 0);
            int ages = Content.TreeStages.Length;
            treeWood = new Renderer[ages];
            treeCrown = new Renderer[ages];
            for (int i = 0; i < ages; i++)
            {
                treeWood[i] = Gfx.Make("soul wood", Models.Env("soultree" + i).Mesh, Gfx.Embers, treeRoot);
                treeCrown[i] = Gfx.Make("soul crown", Models.Env("soultree" + i + "_l").Mesh, Gfx.Leaves, treeRoot);
            }
            var k = new MeshKit();
            k.Ring(0f, 1.1f, 32, new Color(1, 1, 1, 0.5f), new Color(1, 1, 1, 0.3f));
            k.Ring(1.1f, 3.4f, 32, new Color(1, 1, 1, 0.3f), new Color(1, 1, 1, 0f));
            treeHalo = Gfx.Make("soul ground", k.Build("soul ground"), Gfx.Shine, root, false);
            treeHalo.transform.localPosition = new Vector3(0, TreeGround + 0.05f, 0);

            arbor = new GameObject("Arbor").transform;
            arbor.SetParent(root, false);
            int n = Content.Boons.Length, row = Content.BoonsInBranch;
            barks = new MeshRenderer[n];
            saps = new MeshRenderer[n];
            for (int b = 0; b < n / row; b++)
            {
                // Жила идёт от корней через все дары ветви
                var stops = new List<Vector3> { new Vector3((b - 1) * 0.1f, -0.5f, 0) };
                for (int i = 0; i < row; i++) stops.Add(Limb(b * row + i));
                var line = new Vector3[row * Smooth + 1];
                for (int i = 0; i < row; i++)
                {
                    Vector3 p0 = i == 0 ? stops[0] + new Vector3(0, -0.8f, 0) : stops[i - 1], p1 = stops[i], p2 = stops[i + 1], p3 = i + 2 < stops.Count ? stops[i + 2] : stops[i + 1] * 2 - stops[i];
                    for (int s = 0; s <= Smooth; s++) line[i * Smooth + s] = Spline(p0, p1, p2, p3, s / (float)Smooth);
                }
                veins.Add(line);
                for (int i = 0; i < row; i++)
                {
                    float thick = 0.085f - i * 0.014f;
                    barks[b * row + i] = Gfx.Make("vein", Models.Env("soulvein" + (b * row + i)).Mesh, Gfx.Embers, arbor, false);
                    saps[b * row + i] = Gfx.Make("sap", Stripe(line, i * Smooth, thick), Gfx.Shine, arbor, false);
                    saps[b * row + i].transform.localPosition = new Vector3(0, 0, -0.12f);
                }
            }

            Mesh halo = Fan(24, 1.05f, new Color(1, 1, 1, 0.8f), new Color(1, 1, 1, 0));
            blooms = new Bloom[n];
            for (int i = 0; i < n; i++)
            {
                var b = blooms[i] = new Bloom { Home = Limb(i), Level = -1 };
                b.At = new GameObject("boon").transform;
                b.At.SetParent(arbor, false);
                b.Halo = Part("boon halo", halo, Gfx.Shine, b.At, 0.05f);
            }
        }

        static MeshRenderer Part(string name, Mesh mesh, Material mat, Transform parent, float z)
        {
            var p = Gfx.Make(name, mesh, mat, parent, false);
            p.transform.localPosition = new Vector3(0, 0, z);
            return p;
        }

        static Vector3 Spline(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float t)
        {
            float t2 = t * t, t3 = t2 * t;
            return (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t2 + (b * 3 - a - c * 3 + d) * t3) * 0.5f;
        }

        /// <summary>Треугольник виден с обеих сторон.</summary>
        static void Leaf(MeshKit k, Vector3 a, Vector3 b, Vector3 c, Color ca, Color cb, Color cc) { k.Tri(a, b, c, ca, cb, cc); k.Tri(a, c, b, ca, cc, cb); }

        /// <summary>Свет внутри ветви: яркая нить с мягкими краями.</summary>
        static Mesh Stripe(Vector3[] line, int from, float thick)
        {
            var k = new MeshKit();
            Color core = new Color(1, 1, 1, 0.62f), none = new Color(1, 1, 1, 0);
            for (int s = 0; s < Smooth; s++)
            {
                Vector3 a = line[from + s], b = line[from + s + 1], along = (b - a).normalized, side = new Vector3(along.y, -along.x, 0);
                for (int h = -1; h <= 1; h += 2)
                {
                    Vector3 far = side * (thick * 1.15f * h);
                    Leaf(k, a, b + far, b, core, none, core);
                    Leaf(k, a, a + far, b + far, core, none, none);
                }
            }
            return k.Build("soul sap");
        }

        /// <summary>Доля кольца лицом к камере.</summary>
        static void Slice(MeshKit k, float inner, float outer, float from, float to, Color near, Color far)
        {
            Vector3 p = new Vector3(Mathf.Cos(from), Mathf.Sin(from), 0), q = new Vector3(Mathf.Cos(to), Mathf.Sin(to), 0);
            k.Tri(p * inner, q * outer, p * outer, near, far, far);
            if (inner > 0.001f) k.Tri(p * inner, q * inner, q * outer, near, near, far);
        }

        static Mesh Fan(int sides, float size, Color near, Color far)
        {
            var k = new MeshKit();
            for (int i = 0; i < sides; i++) Slice(k, 0, size, i * Mathf.PI * 2 / sides, (i + 1) * Mathf.PI * 2 / sides, near, far);
            return k.Build("boon fan");
        }

        // ---------- Показ ----------

        /// <summary>Выводит Древо на поляну. stage — возраст, awake — босс, который его будит, уже побеждён.</summary>
        public void ShowTree(int stage, bool awake)
        {
            Vacate();
            if (casket != null) { casket.Hide(); casket = null; }
            now = null;
            Demo.Clear();
            fx.Clear(at);
            Dwell(0);
            root.gameObject.SetActive(true);
            foreach (var kv in actors) kv.Value.Go.SetActive(false);
            if (blooms == null) BuildTree();
            treeOn = true;
            treeStage = stage;
            treeAwake = awake;
            treeSwell = 1;
            running.Clear();
            glow = awake ? soul : MeshKit.Hex(0x5A6690);
            turn = turnWant = 0;
            Plant(true);
            Backlight(2.6f);
            foreach (var b in blooms) b.Level = -1; // первое же Ripen покажет всё сразу, без полёта сока
        }

        /// <summary>Древо растёт прямо на поляне: помост и чаши с огнём уходят, на их месте корни.</summary>
        void Plant(bool on)
        {
            treeOn = on;
            treeRoot.gameObject.SetActive(on);
            treeHalo.gameObject.SetActive(on);
            arbor.gameObject.SetActive(on);
            stand.gameObject.SetActive(!on);
            foreach (var b in braziers) b.gameObject.SetActive(!on);
            if (!on) return;
            for (int i = 0; i < treeWood.Length; i++) { treeWood[i].gameObject.SetActive(i == treeStage); treeCrown[i].gameObject.SetActive(i == treeStage && treeAwake); }
            float g = treeAwake ? 1 : 0.42f;
            Gfx.Color(treeWood[treeStage], new Color(g, g, g, 1), Color.clear);
            if (lamp != null) Light(lamp, lens); // у Древа своя ночь
        }

        /// <summary>Убирает с помоста того, под кого он переделан.</summary>
        void Vacate()
        {
            if (TitanShown) Fit(false);
            if (LordShown) LordAway();
            if (treeOn) Plant(false);
            if (petsOn) PetsAway();
            if (squadOn) SquadAway();
        }

        /// <summary>Какого уровня дар и открыт ли он. Новый уровень покажется, когда до цветка добежит сок.</summary>
        public void Ripen(int boon, int level, bool open)
        {
            Bloom b = blooms[boon];
            b.Want = level;
            b.WantOpen = open;
            if (b.Level < 0) { Settle(boon); b.Bud = open ? 1 : 0; b.Flower = Flower(boon); }
        }

        /// <summary>По жиле к дару побежал сок.</summary>
        public void Pour(int boon) { running.Add(new Sap { Boon = boon }); }

        public void Pick(int boon) { blooms[boon].Flash = Mathf.Max(blooms[boon].Flash, 0.45f); }

        void Settle(int boon)
        {
            Bloom b = blooms[boon];
            b.Level = b.Want;
            b.Open = b.WantOpen;
        }

        static float Full(int level, int max) { return level == 0 ? 0 : 0.76f + 0.16f * level / max; }
        float Flower(int boon) { return Full(blooms[boon].Level, Content.Boons[boon].Max); }

        /// <summary>Древо на глазах становится старше.</summary>
        public void GrowTree(int stage)
        {
            treeStage = stage;
            treeSwell = 0;
            Plant(true);
            Burst();
            Jolt();
            for (int i = 0; i < 34; i++) Fall(0.6f + Random.value * 1.6f);
            fx.Rise(root.position + new Vector3(0, TreeGround + 0.2f, 0), soul, 40, 1.6f);
        }

        /// <summary>Лист срывается с кроны.</summary>
        void Fall(float push)
        {
            float a = Random.value * Mathf.PI * 2, r = 0.5f + Random.value * 1.5f, high = TreeGround + treeSizes[treeStage] * (1.1f + treeStage * 0.85f) * (0.75f + Random.value * 0.4f);
            Color c = Random.value < 0.3f ? MeshKit.Hex(0xC7B8FF) : Random.value < 0.5f ? MeshKit.Hex(0x86EDEA) : MeshKit.Hex(0x4FD0DC);
            fx.Bits.Emit(Particles.Leaf, Particles.Pose.Camera, root.position + new Vector3(Mathf.Cos(a) * r, high, -1.2f - Random.value * 1.4f), new Vector3(Mathf.Cos(a) * push, push * 0.5f, 0), 2.4f + Random.value * 1.4f, 0.17f, 0.12f, c, new Color(c.r, c.g, c.b, 0), false, 0.55f, 0.7f, Random.value * 360, (Random.value - 0.5f) * 200, 0.9f);
        }

        /// <summary>Точка у цветов в мире: они ближе к камере, но на экране стоят там же.</summary>
        Vector3 Bough(Vector3 p) { float k = arbor.localScale.x; return root.position + arbor.localPosition + p * k; }

        void TickTree(float dt, float time)
        {
            turnWant = Mathf.Abs(turnWant) > 360 ? turnWant % 360 : turnWant;
            turn = Mathf.LerpAngle(turn, turnWant, 1 - Mathf.Exp(-dt * 14));
            treeSwell = Mathf.Min(1, treeSwell + dt * 0.85f);
            // Новый возраст вырастает рывком, чуть больше нужного, и успокаивается
            float up = Mathf.Clamp01(treeSwell * 3), bounce = 1 + Mathf.Sin(treeSwell * Mathf.PI * 3) * (1 - treeSwell) * 0.22f;
            treeRoot.localScale = Vector3.one * (treeSizes[treeStage] * Mathf.Lerp(0.6f, 1, up) * bounce);
            treeRoot.localRotation = Quaternion.Euler(0, 200 + turn + Mathf.Sin(time * 0.25f) * 8, 0);
            float shine = Mathf.Clamp01(1 - treeSwell * 1.6f);
            float g = treeAwake ? 1 : 0.42f;
            Gfx.Color(treeWood[treeStage], new Color(g, g, g, 1), new Color(0.8f, 1f, 1f, shine));
            if (treeAwake) Gfx.Color(treeCrown[treeStage], new Color(0.86f, 0.86f, 0.9f, 1), new Color(0.8f, 1f, 1f, shine));
            float beat = 0.8f + 0.2f * Mathf.Sin(time * 1.7f);
            Gfx.Color(treeHalo, new Color(soul.r, soul.g, soul.b, treeAwake ? beat * 0.8f : 0.12f), Color.clear);

            for (int i = running.Count - 1; i >= 0; i--)
            {
                Sap s = running[i];
                int row = Content.BoonsInBranch, last = (s.Boon % row + 1) * Smooth;
                Vector3[] line = veins[s.Boon / row];
                Color c = Color.Lerp(Hud.BranchColors[s.Boon / row], Color.white, 0.45f);
                float was = s.Way;
                s.Way = Mathf.Min(last, s.Way + dt * SapSpeed * Smooth * 0.75f);
                for (float w = was; w < s.Way; w += 0.7f)
                {
                    int j = Mathf.Min(last - 1, (int)w);
                    fx.PetTrail(Bough(Vector3.Lerp(line[j], line[j + 1], w - j) + new Vector3(0, 0, -0.2f)), Random.value < 0.5f ? c : soul, 0.3f, 0.1f);
                }
                Vector3 head = Bough(line[Mathf.Min(last, (int)s.Way)] + new Vector3(0, 0, -0.25f));
                fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, head, Vector3.zero, 0.12f, 0.62f, 0.3f, Color.white, new Color(c.r, c.g, c.b, 0.2f), true);
                if (s.Way < last) continue;
                running.RemoveAt(i);
                Bloom b = blooms[s.Boon];
                b.Flash = 1;
                Vector3 mid = Bough(b.Home + new Vector3(0, 0, -0.65f));
                fx.Bits.Emit(Particles.Ring, Particles.Pose.Camera, mid, Vector3.zero, 0.45f, 0.4f, 2.1f, new Color(c.r, c.g, c.b, 1), new Color(c.r, c.g, c.b, 0), true);
                for (int p = 0; p < 18; p++)
                {
                    float a = Random.value * Mathf.PI * 2, v = 0.8f + Random.value * 1.9f;
                    fx.Bits.Emit(p % 3 == 0 ? Particles.Star : Particles.Glow, Particles.Pose.Camera, mid, new Vector3(Mathf.Cos(a) * v, Mathf.Sin(a) * v + 0.4f, 0), 0.45f + Random.value * 0.5f, p % 3 == 0 ? 0.26f : 0.13f, 0.02f, new Color(c.r, c.g, c.b, 1), new Color(c.r, c.g, c.b, 0), true, 0, 1.4f);
                }
                for (int p = 0; p < blooms.Length; p++) Settle(p);
                if (OnRipe != null) OnRipe(s.Boon);
            }

            for (int i = 0; i < blooms.Length; i++)
            {
                Bloom b = blooms[i];
                int max = Content.Boons[i].Max;
                Color limb = Hud.BranchColors[i / Content.BoonsInBranch];
                b.Flash = Mathf.MoveTowards(b.Flash, 0, dt * 2f);
                b.Bud = Mathf.MoveTowards(b.Bud, b.Open ? 1 : 0, dt * 2.6f);
                b.Flower = Mathf.MoveTowards(b.Flower, Flower(i), dt * 1.4f);
                float pop = Mathf.Sin(b.Bud * Mathf.PI) * 0.25f + Mathf.Sin(b.Flash * Mathf.PI) * 0.16f;
                b.At.localPosition = b.Home + new Vector3(Mathf.Sin(time * 0.9f + i * 1.7f) * 0.012f, Mathf.Sin(time * 1.3f + i * 0.9f) * 0.018f, -0.45f); // цветы рисуются после света ветвей
                b.At.localScale = Vector3.one * (Mathf.Lerp(0.74f, 1, b.Bud) + pop);
                bool full = b.Level == max;
                float lit = b.Open ? (b.Level > 0 ? 0.42f : 0.16f) + (full ? 0.2f : 0) : 0;
                Color h = full ? Color.Lerp(limb, MeshKit.Hex(0xFFC83A), 0.6f) : Color.Lerp(limb, Color.white, 0.2f);
                Gfx.Color(b.Halo, new Color(h.r, h.g, h.b, Mathf.Min(1, lit * (0.8f + 0.2f * Mathf.Sin(time * 2.2f + i)) + b.Flash * 0.6f)), Color.clear);

                // Жила к дару: живая светится, и свет по ней течёт снизу вверх
                Gfx.Color(barks[i], b.Open ? Color.white : new Color(0.5f, 0.52f, 0.66f, 1), Color.clear);
                float flow = 0.55f + 0.3f * Mathf.Sin(time * 3 - (i % Content.BoonsInBranch) * 1.4f);
                Color s = Color.Lerp(limb, soul, 0.55f);
                Gfx.Color(saps[i], new Color(s.r, s.g, s.b, b.Bud * (b.Level > 0 ? flow : flow * 0.45f)), Color.clear);
            }
            if (!treeAwake) return;
            treeMote -= dt;
            if (treeMote <= 0)
            {
                treeMote = 0.12f;
                float a = Random.value * Mathf.PI * 2, r = 0.5f + Random.value * 1.6f;
                Color c = Random.value < 0.3f ? new Color(0.78f, 0.6f, 1f, 1) : soul;
                fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, root.position + new Vector3(Mathf.Cos(a) * r, TreeGround + Random.value * 3.2f, Mathf.Sin(a) * r), new Vector3(0, 0.35f + Random.value * 0.4f, 0), 1.8f, 0.1f, 0.2f, new Color(c.r, c.g, c.b, 0.9f), new Color(c.r, c.g, c.b, 0), true, 0, 0, 0, 0, 0.5f);
            }
            treeLeaf -= dt;
            if (treeLeaf > 0) return;
            treeLeaf = 0.9f + Random.value;
            if (treeStage > 0) Fall(0.15f);
        }

        /// <summary>Тронули ствол: с кроны сыплются листья.</summary>
        void Rustle()
        {
            if (!treeAwake || treeSwell < 1) return;
            treeSwell = 0.72f;
            for (int i = 0; i < 4 + treeStage * 3; i++) Fall(0.4f);
        }
    }
}
