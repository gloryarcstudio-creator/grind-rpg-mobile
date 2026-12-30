using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Чем зарастает земля в следующих кругах. Свет круга задаёт Mood, а здесь то, что растёт: три масти листвы, цвет травы,
    /// три растения и свет под ними. Порядок тот же, что у обликов боссов в Content.Forms: лунный, багровый, сияющий, золотой.
    /// </summary>
    public class Strain
    {
        /// <summary>Имя, с которого начинаются модели: s0 большое, s1 кристалл, s2 мелкое. Лепит их art/marvels.py.</summary>
        public string Name;
        /// <summary>Масти листвы: у каждой тень, середина и свет.</summary>
        public Color[][] Crowns;
        /// <summary>Два цвета травы, они сменяют друг друга пятнами.</summary>
        public Color[] Field, Patch;
        /// <summary>Свет растений на земле, пылинки над ними и оттенок карты.</summary>
        public Color Light, Mote, Chart;
        /// <summary>Свет факела отряда. От рыжего огня синяя трава стала бы зелёной.</summary>
        public Color Torch = new Color(0.85f, 0.52f, 0.27f, 1);
        /// <summary>Какую долю своего цвета теряют листва и трава.</summary>
        public float Leaf = 0.88f, Grown = 0.72f;

        static readonly Strain[] all =
        {
            new Strain
            {
                Name = "moon", Torch = new Color(0.60f, 0.50f, 0.52f, 1), Light = Hex(0x7FA8FF), Mote = Hex(0xC8DCFF), Chart = Hex(0xB4C6F4),
                Crowns = new[] { Set(0x1C3466, 0x5E8ED6, 0xDCEBFF), Set(0x3A2C78, 0x8E7AE0, 0xE6DCFF), Set(0x124650, 0x3FA2AC, 0xC4F4EC) },
                Field = Set(0x24405A, 0x4A7288, 0xA8C8D4), Patch = Set(0x30345E, 0x5E6696, 0xB4BCE0)
            },
            new Strain
            {
                Name = "crim", Light = Hex(0xFF5A2C), Mote = Hex(0xFF9A4A), Chart = Hex(0xFFB49C),
                Crowns = new[] { Set(0x4A1420, 0xA83440, 0xEE8C78), Set(0x2A1626, 0x6E3448, 0xC87C78), Set(0x54241A, 0xB45A3E, 0xEAB488) },
                Field = Set(0x38292A, 0x6C4A48, 0xB48E7E), Patch = Set(0x32282E, 0x5E4852, 0xA88C88)
            },
            new Strain
            {
                Name = "aur", Torch = new Color(0.54f, 0.52f, 0.52f, 1), Light = Hex(0x3CF0C0), Mote = Hex(0x9CFFE0), Chart = Hex(0xA8F0E0),
                Crowns = new[] { Set(0x0C4A50, 0x22B49C, 0xB4FFDC), Set(0x34207C, 0x9458E8, 0xF0C4FF), Set(0x1C4A78, 0x48A4E4, 0xC8F4FF) },
                Field = Set(0x1C464C, 0x388478, 0xA0E0C0), Patch = Set(0x302E5E, 0x5E589A, 0xB8B0E4)
            },
            new Strain
            {
                Name = "gold", Light = Hex(0xFFC04A), Mote = Hex(0xFFE9A0), Chart = Hex(0xFFE6A8),
                Crowns = new[] { Set(0x74461A, 0xD6A440, 0xF8E8AC), Set(0x80602A, 0xD8C274, 0xFBF4DC), Set(0x5C3418, 0xBC7C40, 0xF0CC88) },
                Field = Set(0x524A2A, 0x8C7E4C, 0xD8CEA4), Patch = Set(0x46561E, 0x7E923C, 0xCCD48C)
            },
        };

        static Color Hex(int rgb) { return MeshKit.Hex(rgb); }
        static Color[] Set(int dark, int mid, int light) { return new[] { Hex(dark), Hex(mid), Hex(light) }; }

        /// <summary>null — первый круг, там всё растёт как росло.</summary>
        public static Strain Of(int circle) { return circle <= 0 ? null : all[(circle - 1) % all.Length]; }

        /// <summary>Ковёр листвы под деревом той же масти, что и крона.</summary>
        public Color Litter(int coat) { return MeshKit.Shade(Crowns[coat % Crowns.Length][1], 0.8f); }

        /// <summary>Оттенок снимка карты: снимали её в первом круге.</summary>
        public static Color Paper(int circle) { return circle <= 0 ? Color.white : Of(circle).Chart; }

        static float Glow(Color c) { return c.r * 0.3f + c.g * 0.5f + c.b * 0.2f; }

        /// <summary>Цвет той же светлоты, но из красок этого круга.</summary>
        public static Color Ramp(Color[] set, float light)
        {
            return light < 0.42f ? Color.Lerp(set[0], set[1], light / 0.42f) : Color.Lerp(set[1], set[2], (light - 0.42f) / 0.5f);
        }

        /// <summary>Земля и трава: чем гуще трава, тем сильнее чужой цвет. Альфа не меняется.</summary>
        public Color Soil(Color c, float x, float y, float grown)
        {
            float wave = Mathf.Sin(x * 0.23f + y * 0.13f + 0.8f) + Mathf.Sin(y * 0.29f - x * 0.17f), patch = Mathf.Clamp01(wave * 0.8f + 0.4f);
            float light = Glow(c) * 1.15f;
            Color own = Color.Lerp(Ramp(Field, light), Ramp(Patch, light), patch);
            float a = c.a;
            c = Color.Lerp(c, own, Grown * (0.3f + 0.7f * Mathf.Min(1, grown * 1.25f)));
            c.a = a;
            return c;
        }

        readonly Dictionary<string, StaticModel> coats = new Dictionary<string, StaticModel>();

        /// <summary>
        /// Та же модель с листвой другой масти. У деревьев и трав альфа вершины говорит, как сильно её качает ветер:
        /// у ствола качания нет, поэтому и цвет остаётся свой. whole — красить всё, это опавшая листва и тисы.
        /// </summary>
        public StaticModel Dress(string file, int coat, bool whole)
        {
            string key = file + coat % Crowns.Length;
            StaticModel m;
            if (coats.TryGetValue(key, out m)) return m;
            StaticModel raw = Models.Env(file);
            Color[] set = Crowns[coat % Crowns.Length];
            var colors = new Color32[raw.Colors.Length];
            for (int i = 0; i < colors.Length; i++)
            {
                Color32 was = raw.Colors[i];
                Color c = was;
                float k = whole ? 0.85f : Mathf.InverseLerp(0.97f, 0.78f, c.a);
                k *= Mathf.Clamp01((0.86f - Mathf.Min(c.r, Mathf.Min(c.g, c.b))) * 7); // снег на ветках остаётся снегом
                if (k > 0) c = Color.Lerp(c, Ramp(set, Glow(c) * 1.05f), k * Leaf);
                Color32 now = c;
                now.a = was.a;
                colors[i] = now;
            }
            m = new StaticModel { Height = raw.Height, Points = raw.Points, Normals = raw.Normals, Colors = colors, Triangles = raw.Triangles, Paint = raw.Paint, Light = raw.Light, Shade = raw.Shade };
            m.Mesh = new Mesh { name = key, vertices = m.Points, normals = m.Normals, colors32 = m.Colors };
            if (m.Paint != null) m.Mesh.uv = m.Paint;
            m.Mesh.triangles = m.Triangles;
            m.Mesh.RecalculateBounds();
            return coats[key] = m;
        }

        static Strain worn;
        /// <summary>Начался новый круг: крашеные сетки прошлого больше не нужны.</summary>
        public static void Wear(Strain next)
        {
            if (worn != null && worn != next)
            {
                foreach (var m in worn.coats.Values) Object.Destroy(m.Mesh);
                worn.coats.Clear();
            }
            worn = next;
        }
    }

    /// <summary>Диковины круга: что где растёт, свет под ними и пылинки. Ходить сквозь них можно, на правила они не влияют.</summary>
    public partial class Scenery
    {
        class Marvel { public string Model; public V2 At; public float Turn, Size, Glow; }

        const float Thin = 2.4f; // ближе друг к другу диковины не растут
        readonly Strain strain;
        List<Marvel> marvels;
        /// <summary>Свет под растениями: по куску на ряд местности. Рядом середина ряда.</summary>
        readonly List<MeshRenderer> glades = new List<MeshRenderer>();
        readonly List<float> gladeAt = new List<float>();
        float moteIn;

        /// <summary>Большие стоят у подножия деревьев и камней, малые горят вдоль дороги.</summary>
        List<Marvel> Marvels()
        {
            if (marvels != null) return marvels;
            marvels = new List<Marvel>();
            if (strain == null) return marvels;
            int salt = world.Circle * 977;
            for (int i = 0; i < world.Map.Props.Count; i++)
            {
                Prop p = world.Map.Props[i];
                if (!Hosts(p.Kind) || MeshKit.Hash(i * 5 + 7100 + salt) > 0.42f) continue;
                float a = (MeshKit.Hash(i * 5 + 7101 + salt) - 0.5f) * 2.6f, size = 0.95f + MeshKit.Hash(i * 5 + 7102 + salt) * 0.5f; // с той стороны, что видна камере
                Grow(MeshKit.Hash(i * 5 + 7103 + salt) < 0.64f ? "_s0" : "_s1", p.A + new V2(Mathf.Sin(a), -Mathf.Cos(a)) * (p.R + 0.5f * size), size, 1.75f, i);
            }
            float gone = 0;
            int side = 1;
            for (int i = 1; i < world.Map.Path.Count; i++)
            {
                V2 a = world.Map.Path[i - 1], b = world.Map.Path[i], d = (b - a).Norm;
                for (float far = V2.Dist(a, b), t = 0; t < far; t += 0.5f)
                {
                    gone += 0.5f;
                    if (gone < 4) continue;
                    int n = marvels.Count;
                    float dice = MeshKit.Hash(n * 3 + 8200 + salt);
                    if (!Grow(dice < 0.62f ? "_s2" : dice < 0.82f ? "_s1" : "_s0", a + d * t + new V2(d.y, -d.x) * (side * (2.1f + dice * 0.8f)), 0.9f + MeshKit.Hash(n * 3 + 8201 + salt) * 0.4f, 1.45f, n)) continue;
                    gone = 0;
                    side = -side;
                }
            }
            return marvels;
        }

        static bool Hosts(PropKind k)
        {
            return k <= PropKind.Stump || k == PropKind.Palm || k == PropKind.Cactus || k == PropKind.SandRock || k == PropKind.Pillar || k == PropKind.Column || k >= PropKind.Basalt && k <= PropKind.Ribs || k == PropKind.Grave || k == PropKind.DeadTree || k == PropKind.Yew;
        }

        bool Grow(string kind, V2 at, float size, float glow, int seed)
        {
            if (world.Map.PathDist(at) < 1.6f || !Vacant(at) || at.y > AshFrom && at.y < GraveFrom && Melt(at.x, at.y) > 0.2f) return false;
            foreach (var m in marvels) if (V2.Dist(m.At, at) < Thin) return false;
            foreach (var s in world.Map.Spawns) if (V2.Dist(s.Pos, at) < 1.1f) return false;
            marvels.Add(new Marvel { Model = strain.Name + kind, At = at, Turn = MeshKit.Hash(seed + 60) * 360, Size = size, Glow = glow * size });
            return true;
        }

        /// <summary>Свободна ли здесь земля: нет ли костра, круга босса, ковра, воды, мостовой, предмета.</summary>
        bool Vacant(V2 at)
        {
            float x = at.x, y = at.y;
            foreach (var h in world.Map.Hearths) if (V2.Dist(h.Pos, at) < 3.6f) return false;
            foreach (var c in world.Map.Courts) if (V2.Dist(c.At, at) < c.R + 0.3f) return false;
            foreach (var z in world.Map.Vips) if (Gateways.Rug(z, x, y) > -0.2f || z.Line == 3 && z.Has(x, y)) return false; // ковёр и пол сокровищницы чистые
            return !(Map.Ice.Dist(at) < 0.5f || Map.Lake.Dist(at) < 0.4f || V2.Dist(Map.Plaza, at) < Map.PlazaRadius + 0.3f || V2.Dist(world.Map.SoulTree, at) < 1.9f || V2.Dist(Map.Tower, at) < 3.2f || V2.Dist(Map.TowerDoor, at) < 1.9f || y < 0 && Map.RoadDist(at) < 0.9f || y > AshFrom && Melt(x, y) > 0.38f || V2.Dist(world.Map.Altar, at) < 3.8f || V2.Dist(Map.Ring, at) < Map.RingRadius + 0.4f || Mathf.Abs(x - Map.Chapel.x) < 4 && Mathf.Abs(y - Map.Chapel.y) < 2.8f || V2.Dist(world.Map.Resolve(at, 0.3f, world.Map.Gates.Count, Content.Vips.Length), at) > 0.01f);
        }

        /// <summary>Модель этого ряда: в следующих кругах листва другой масти.</summary>
        StaticModel Coat(string file, int seed, bool whole = false) { return strain == null ? Models.Env(file) : strain.Dress(file, Variety(seed + 11) / 5, whole); }

        /// <summary>Что растёт вместо цветка, гриба или кристалла в следующих кругах. null — то же, что и было.</summary>
        string Instead(string name, int i)
        {
            if (strain == null) return null;
            float dice = MeshKit.Hash(i * 7 + 9300 + world.Circle);
            switch (name)
            {
                case "flowers": case "mushrooms": case "rose": case "fireflower": return strain.Name + "_s2";
                case "crystal": case "icecrystal": case "glowshroom": return strain.Name + (dice < 0.6f ? "_s1" : "_s0");
                case "drybush": case "burntbush": case "tussock": return dice < 0.4f ? strain.Name + (dice < 0.28f ? "_s2" : "_s0") : null;
                default: return null;
            }
        }

        /// <summary>Свет растений впитан в землю: трава рядом берёт цвет отсюда же.</summary>
        void Glades(Color[] px, int w, int h, float cell)
        {
            foreach (var o in Marvels())
            {
                float r = o.Glow * 1.15f;
                for (int j = Mathf.Max(0, (int)((o.At.y - r - Y0) / cell)); j <= Mathf.Min(h - 1, (int)((o.At.y + r - Y0) / cell)); j++)
                    for (int i = Mathf.Max(0, (int)((o.At.x - r - X0) / cell)); i <= Mathf.Min(w - 1, (int)((o.At.x + r - X0) / cell)); i++)
                    {
                        float k = Mathf.Clamp01(1 - V2.Dist(o.At, new V2(X0 + (i + 0.5f) * cell, Y0 + (j + 0.5f) * cell)) / r);
                        Color c = px[j * w + i], l = strain.Light;
                        k *= k * (3 - 2 * k) * (l.b < 0.35f ? 0.45f : 0.62f) * (1 - 0.8f * Mathf.Max(c.r, c.g)); // на снегу и песке и без того светло
                        px[j * w + i] = new Color(Mathf.Min(1, c.r + l.r * k * 0.6f), Mathf.Min(1, c.g + l.g * k * 0.6f), Mathf.Min(1, c.b + l.b * k * 0.6f), c.a);
                    }
            }
        }

        /// <summary>Ставит диковины своего ряда и круги света под ними.</summary>
        void Plant(Dictionary<int, MeshKit> glow)
        {
            var light = new MeshKit();
            foreach (var o in Marvels())
            {
                if (!Here(o.At)) continue;
                Place(glow, o.Model, o.At, o.Turn, o.Size);
                Color l = strain.Light;
                int land = Map.ZoneOf(o.At);
                float pale = (land == 2 || land == 3 ? 0.2f : 0.38f) * (l.b < 0.35f ? 0.7f : 1); // тёплые огни и так ярче
                Color core = new Color(l.r, l.g, l.b, pale), mid = new Color(l.r, l.g, l.b, pale * 0.38f), rim = new Color(l.r, l.g, l.b, 0);
                Vector3 c = new Vector3(o.At.x, 0, o.At.y);
                for (int i = 0; i < 14; i++)
                {
                    float a = i * Mathf.PI / 7, b = a + Mathf.PI / 7;
                    Vector3 u = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * o.Glow, v = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)) * o.Glow;
                    light.Tri(c, c + v * 0.42f, c + u * 0.42f, core, mid, mid);
                    light.Quad(c + u * 0.42f, c + v * 0.42f, c + v, c + u, mid, rim);
                }
            }
            if (light.VertexCount == 0) return;
            MeshRenderer r = Gfx.Make("glades", light.Build("glades"), Gfx.Shine, root, false);
            r.transform.position = new Vector3(0, 0.04f, 0);
            glades.Add(r);
            gladeAt.Add((laying + 0.5f) * ChunkSize - 100);
        }

        /// <summary>Свет под растениями дышит, над теми, что рядом, поднимаются пылинки.</summary>
        void Breathe(float dt, float time, Vector3 focus)
        {
            if (strain == null) return;
            for (int i = 0; i < glades.Count; i++)
            {
                bool near = Mathf.Abs(gladeAt[i] - focus.z) < 26;
                if (glades[i].gameObject.activeSelf != near) glades[i].gameObject.SetActive(near);
                float k = 0.86f + 0.14f * Mathf.Sin(time * 1.3f + i * 1.7f);
                if (near) Gfx.Color(glades[i], new Color(k, k, k, k), Color.clear);
            }
            moteIn -= dt;
            if (moteIn > 0) return;
            moteIn = Quality.Level == Quality.Fast ? 0.3f : 0.14f;
            Marvel o = marvels.Count == 0 ? null : marvels[(int)(R * 0.999f * marvels.Count)];
            for (int i = 0; i < 40 && o != null && !Close(o, focus); i++) o = marvels[(int)(R * 0.999f * marvels.Count)];
            if (o == null || !Close(o, focus)) return;
            float turn = R * Mathf.PI * 2, far = 0.15f + R * 0.5f * o.Size;
            Color c = strain.Mote;
            bits.Emit(R < 0.3f ? Particles.Spark : Particles.Glow, Particles.Pose.Camera, Gfx.W(o.At, 0.25f + R * 0.6f) + new Vector3(Mathf.Cos(turn) * far, 0, Mathf.Sin(turn) * far), new Vector3((R - 0.5f) * 0.3f, 0.3f + R * 0.4f, (R - 0.5f) * 0.3f),
                1.8f + R * 1.4f, 0.11f + R * 0.07f, 0.02f, new Color(c.r, c.g, c.b, 0.95f), new Color(c.r, c.g, c.b, 0), true, 0, 0, R * 6, 0, 0.6f);
        }

        static bool Close(Marvel o, Vector3 focus) { return Mathf.Abs(o.At.x - focus.x) < 7 && o.At.y - focus.z > -8 && o.At.y - focus.z < 13; }
    }
}
