using UnityEngine;

namespace Ember.Game
{
    /// <summary>На что рассыпается павший: куски его цвета, кости, камни, льдинки, угли, перья, бинты, туман, песок, лепестки, клочья шерсти, лоскуты одежды, панцирь, щепки.</summary>
    public enum Ending { Chunks, Bones, Stone, Ice, Embers, Feathers, Wraps, Wisps, Sand, Petals, Fur, Rags, Shell, Wood }

    /// <summary>Очертания куска: камень, лоскут, клок шерсти, щепка, щиток панциря или чешуя, кость, льдинка.</summary>
    public enum Crumb { Brick, Rock, Rag, Tuft, Splinter, Plate, Bone, Shard }

    /// <summary>
    /// Горка, что остаётся на месте врага. Куски разлетаются по удару, подпрыгивают, ложатся плашмя и лежат пару секунд,
    /// потом уменьшаются и пропадают. Все куски сразу живут в одном меше: он освещён, как и всё вокруг, и отбрасывает тени.
    /// У каждого вида по шесть разных обломков, у обломка есть наружная сторона цвета тела и излом: он темнее, а у огненных раскалён.
    /// </summary>
    public class Remains
    {
        struct Piece
        {
            public Vector3 At, Speed, Half;
            public float Age, Life, Yaw, Pitch, Roll, SpinYaw, SpinPitch, SpinRoll, Taper, Floor, Heat, Heavy;
            public Color Tone;
            public bool Down, Long, Flat;
            public Form Form;
        }

        /// <summary>Готовый обломок: углы треугольников подряд, их светлота, нормали и какие треугольники — излом.</summary>
        class Form
        {
            public readonly System.Collections.Generic.List<Vector3> At = new System.Collections.Generic.List<Vector3>();
            public readonly System.Collections.Generic.List<float> Lit = new System.Collections.Generic.List<float>();
            public Vector3[] Points, Normals;
            public float[] Shade;
            public readonly System.Collections.Generic.List<bool> Cuts = new System.Collections.Generic.List<bool>();
            public bool[] Broken;
            public bool Soft;

            /// <summary>Треугольник, повёрнутый наружу от середины from. inner — это излом.</summary>
            public void Tri(Vector3 from, Vector3 a, Vector3 b, Vector3 c, float la, float lb, float lc, bool inner = false)
            {
                if (Vector3.Dot(Vector3.Cross(b - a, c - a), a + b + c - from * 3) < 0) { Vector3 t = b; b = c; c = t; float l = lb; lb = lc; lc = l; }
                At.Add(a); At.Add(b); At.Add(c);
                Lit.Add(la); Lit.Add(lb); Lit.Add(lc);
                Cuts.Add(inner);
            }

            public void Quad(Vector3 from, Vector3 a, Vector3 b, Vector3 c, Vector3 d, float la, float lb, float lc, float ld, bool inner = false)
            {
                Tri(from, a, b, c, la, lb, lc, inner);
                Tri(from, a, c, d, la, lc, ld, inner);
            }

            public void Close()
            {
                Points = At.ToArray(); Shade = Lit.ToArray(); Broken = Cuts.ToArray();
                Normals = new Vector3[Broken.Length];
                for (int i = 0; i < Normals.Length; i++) Normals[i] = Vector3.Cross(Points[i * 3 + 1] - Points[i * 3], Points[i * 3 + 2] - Points[i * 3]).normalized;
            }
        }

        const int Max = 420, Most = 15000; // кусков и углов на всю горку
        const float Shrink = 0.35f, Cooling = 0.95f;
        static readonly Color Hot = new Color(1f, 0.44f, 0.08f, 1), Dying = new Color(0.5f, 0.07f, 0.02f, 1);

        readonly Piece[] pieces = new Piece[Max];
        readonly Vector3[] points = new Vector3[Most], normals = new Vector3[Most];
        readonly Color32[] colors = new Color32[Most];
        readonly Mesh mesh;
        readonly GameObject heap;
        int count, drawn;

        public int Count { get { return count; } }

        const int Kinds = 8, Each = 6;
        static readonly Form[] forms = new Form[Kinds * Each];

        static float Rough(int seed) { float v = Mathf.Sin(seed * 12.9898f + 4.1f) * 43758.547f; return v - Mathf.Floor(v); }

        static Remains()
        {
            for (int kind = 0; kind < Kinds; kind++)
                for (int which = 0; which < Each; which++)
                {
                    var f = new Form();
                    int seed = kind * 97 + which * 31;
                    switch ((Crumb)kind)
                    {
                        case Crumb.Rock: Rocky(f, seed); break;
                        case Crumb.Rag: Ragged(f, seed); break;
                        case Crumb.Tuft: Tufted(f, seed); break;
                        case Crumb.Splinter: Split(f, seed); break;
                        case Crumb.Plate: Plated(f, seed); break;
                        case Crumb.Bone: Boned(f, seed); break;
                        case Crumb.Shard: Iced(f, seed); break;
                        default: Box(f, seed, 1, 0.12f); break;
                    }
                    f.Close();
                    forms[kind * Each + which] = f;
                }
        }

        /// <summary>Брусок с неровными углами. far — толщина дальнего конца, rough — насколько сбиты углы. Торец у дальнего конца — излом.</summary>
        static void Box(Form f, int seed, float far, float rough)
        {
            var p = new Vector3[8];
            for (int i = 0; i < 8; i++)
            {
                float x = (i & 1) == 0 ? -1 : 1, thick = x > 0 ? far : 1;
                p[i] = new Vector3(x * (1 - rough * 2 * Rough(seed + i)), ((i & 2) == 0 ? -1 : 1) * thick * (1 - rough * Rough(seed + i + 40)), ((i & 4) == 0 ? -1 : 1) * thick * (1 - rough * Rough(seed + i + 80)));
            }
            Vector3 o = Vector3.zero;
            f.Quad(o, p[2], p[3], p[7], p[6], 1.12f, 1.02f, 1.10f, 1.18f);
            f.Quad(o, p[0], p[1], p[5], p[4], 0.70f, 0.66f, 0.72f, 0.70f);
            f.Quad(o, p[0], p[1], p[3], p[2], 0.80f, 0.78f, 1.0f, 1.04f);
            f.Quad(o, p[4], p[5], p[7], p[6], 0.78f, 0.80f, 1.02f, 1.0f);
            f.Quad(o, p[0], p[2], p[6], p[4], 0.84f, 1.0f, 1.0f, 0.84f);
            f.Quad(o, p[1], p[3], p[7], p[5], 0.9f, 1.1f, 1.1f, 0.9f, true);
        }

        /// <summary>Комок: низ и один бок — излом, верх сходится к сбитой набок вершине.</summary>
        static void Rocky(Form f, int seed)
        {
            var ring = new Vector3[2, 5];
            float turn = Rough(seed + 7) * 1.2f;
            for (int i = 0; i < 5; i++)
            {
                float a = turn + (i + 0.55f * (Rough(seed + i) - 0.5f)) * Mathf.PI * 0.4f, r = 0.86f + 0.36f * Rough(seed + i + 10), k = 0.62f + 0.3f * Rough(seed + i + 20);
                ring[0, i] = new Vector3(Mathf.Cos(a) * r, -0.75f - 0.25f * Rough(seed + i + 30), Mathf.Sin(a) * r);
                ring[1, i] = new Vector3(Mathf.Cos(a + 0.2f) * r * k, 0.25f + 0.5f * Rough(seed + i + 50), Mathf.Sin(a + 0.2f) * r * k);
            }
            Vector3 top = new Vector3(0.5f * (Rough(seed + 61) - 0.5f), 0.95f + 0.25f * Rough(seed + 62), 0.5f * (Rough(seed + 63) - 0.5f)), low = new Vector3(0, -0.8f, 0), o = Vector3.zero;
            for (int i = 0; i < 5; i++)
            {
                int j = (i + 1) % 5;
                float t = 0.94f + 0.16f * Rough(seed + i + 70);
                f.Tri(o, low, ring[0, i], ring[0, j], 0.62f, 0.72f, 0.72f, true);
                f.Quad(o, ring[0, i], ring[0, j], ring[1, j], ring[1, i], 0.74f * t, 0.74f * t, 1.02f * t, 1.02f * t, i == 0);
                f.Tri(o, top, ring[1, i], ring[1, j], 1.2f * t, 1.06f * t, 1.06f * t);
            }
        }

        /// <summary>Лоскут: волнистая полоска, видная с обеих сторон, края рваные.</summary>
        static void Ragged(Form f, int seed)
        {
            const int n = 4;
            var p = new Vector3[2, n + 1];
            for (int i = 0; i <= n; i++)
                for (int s = 0; s < 2; s++)
                    p[s, i] = new Vector3(-1 + 2f * i / n + 0.22f * (Rough(seed + i * 2 + s) - 0.5f), 3.4f * Mathf.Sin(i * 1.7f + Rough(seed + 9) * 6) + 2 * (Rough(seed + i + s * 9 + 20) - 0.5f), (s == 0 ? -1 : 1) * (0.62f + 0.5f * Rough(seed + i * 3 + s + 40)));
            var above = new Vector3(0, -90, 0);
            for (int i = 0; i < n; i++)
            {
                float l = i % 2 == 0 ? 0.86f : 1.06f, m = i % 2 == 0 ? 1.06f : 0.86f;
                f.Quad(above, p[0, i], p[0, i + 1], p[1, i + 1], p[1, i], l, m, m, l);
                f.Quad(above * -1, p[0, i], p[0, i + 1], p[1, i + 1], p[1, i], l * 0.7f, m * 0.7f, m * 0.7f, l * 0.7f, true);
            }
            f.Soft = true;
        }

        /// <summary>Клок шерсти: два загнутых острия из одного корня, к кончику светлее.</summary>
        static void Tufted(Form f, int seed)
        {
            for (int k = 0; k < 2; k++)
            {
                float side = (k == 0 ? -0.35f : 0.42f), far = k == 0 ? 1.15f : 0.75f, fat = k == 0 ? 0.62f : 0.5f, up = 0.5f + 1.1f * Rough(seed + k);
                Vector3 root = new Vector3(-1, -0.2f, side * 0.6f), mid = new Vector3(-0.05f, 0.35f + up * 0.35f, side), tip = new Vector3(far, 0.1f + up, side * (1.5f + Rough(seed + k + 5))), heart = (root + mid) * 0.5f;
                var a = new Vector3[3];
                var b = new Vector3[3];
                for (int i = 0; i < 3; i++)
                {
                    float w = (i * 120 + 30 + 40 * Rough(seed + i + k * 7)) * Mathf.Deg2Rad;
                    var d = new Vector3(0, Mathf.Sin(w) * 0.9f, Mathf.Cos(w));
                    a[i] = root + d * fat * 0.7f;
                    b[i] = mid + d * fat;
                }
                f.Tri(heart, a[0], a[1], a[2], 0.6f, 0.6f, 0.6f, true);
                for (int i = 0; i < 3; i++)
                {
                    int j = (i + 1) % 3;
                    f.Quad(heart, a[i], a[j], b[j], b[i], 0.68f, 0.68f, 0.98f, 0.98f);
                    f.Tri((mid + tip) * 0.5f, b[i], b[j], tip, 0.98f, 0.98f, 1.28f);
                }
            }
            f.Soft = true;
        }

        /// <summary>Щепка: длинная, дальний конец обломан наискось двумя зубцами.</summary>
        static void Split(Form f, int seed)
        {
            var a = new[] { new Vector3(-1, -0.9f, -1), new Vector3(-1, 0.9f, -1), new Vector3(-1, 0.9f, 1), new Vector3(-1, -0.9f, 1) };
            var b = new Vector3[4];
            for (int i = 0; i < 4; i++) b[i] = new Vector3(0.25f + 0.6f * Rough(seed + i), a[i].y * 0.85f, a[i].z * 0.9f);
            Vector3 o = Vector3.zero, tip = new Vector3(1.25f, 0.4f * (Rough(seed + 9) - 0.5f), Rough(seed + 8) - 0.5f);
            f.Quad(o, a[0], a[1], a[2], a[3], 1.1f, 1.1f, 1.1f, 1.1f, true);
            for (int i = 0; i < 4; i++)
            {
                int j = (i + 1) % 4;
                float t = i == 1 ? 1.08f : i == 3 ? 0.72f : 0.9f;
                f.Quad(o, a[i], a[j], b[j], b[i], t, t, t * 0.94f, t * 0.94f);
                f.Tri(new Vector3(0.5f, 0, 0), b[i], b[j], tip, 1.12f * t, 1.12f * t, 1.3f * t, true);
            }
        }

        /// <summary>Щиток: выпуклый, с хребтом посередине и острым концом, изнутри вогнутый и тёмный.</summary>
        static void Plated(Form f, int seed)
        {
            var e = new Vector3[6];
            for (int i = 0; i < 6; i++)
            {
                float x = i == 0 || i == 5 ? -0.95f : i == 1 || i == 4 ? -0.05f : 0.55f, z = i == 0 || i == 5 ? 0.55f : i == 1 || i == 4 ? 1f : 0.66f;
                e[i] = new Vector3(x + 0.2f * (Rough(seed + i) - 0.5f), -0.9f + 0.4f * Rough(seed + i + 9), (i < 3 ? 1 : -1) * z * (0.85f + 0.3f * Rough(seed + i + 20)));
            }
            Vector3 tip = new Vector3(1.25f, -0.7f, 0.3f * (Rough(seed + 30) - 0.5f)), back = new Vector3(-0.6f, 1f, 0), front = new Vector3(0.5f, 0.75f, 0), under = new Vector3(0, 0.1f, 0), o = new Vector3(0, -6, 0), over = new Vector3(0, 6, 0);
            f.Tri(o, back, e[0], e[1], 1.2f, 0.82f, 0.86f);
            f.Tri(o, back, e[1], front, 1.2f, 0.86f, 1.14f);
            f.Tri(o, front, e[1], e[2], 1.14f, 0.86f, 0.9f);
            f.Tri(o, front, e[2], tip, 1.14f, 0.9f, 1.25f);
            f.Tri(o, front, tip, e[3], 1.02f, 1.2f, 0.8f);
            f.Tri(o, front, e[3], e[4], 1.02f, 0.8f, 0.76f);
            f.Tri(o, back, front, e[4], 1.08f, 1.02f, 0.76f);
            f.Tri(o, back, e[4], e[5], 1.08f, 0.76f, 0.74f);
            f.Tri(o, back, e[5], e[0], 1.0f, 0.72f, 0.8f);
            Vector3 was = e[5];
            for (int i = 0; i < 7; i++)
            {
                Vector3 next = i < 3 ? e[i] : i == 3 ? tip : e[i - 1];
                f.Tri(over, under, was, next, 0.5f, 0.78f, 0.78f, true);
                was = next;
            }
        }

        /// <summary>Кость: трёхгранная, посередине тонкая, на концах мослы.</summary>
        static void Boned(Form f, int seed)
        {
            float[] at = { -1f, -0.62f, 0.62f + 0.1f * Rough(seed), 1f }, fat = { 0.95f, 1.35f, 1.3f, 0.9f }, thin = { 1.08f, 1.0f, 1.0f, 1.12f };
            var r = new Vector3[4, 3];
            for (int k = 0; k < 4; k++)
                for (int i = 0; i < 3; i++)
                {
                    float a = (i * 120 + 90 + 14 * (Rough(seed + k * 3 + i) - 0.5f)) * Mathf.Deg2Rad;
                    r[k, i] = new Vector3(at[k], Mathf.Sin(a) * fat[k], Mathf.Cos(a) * fat[k]);
                }
            var m = new Vector3[3]; // тонкая середина
            for (int i = 0; i < 3; i++) { float a = (i * 120 + 90) * Mathf.Deg2Rad; m[i] = new Vector3(0, Mathf.Sin(a) * 0.62f, Mathf.Cos(a) * 0.62f); }
            f.Tri(Vector3.zero, r[0, 0], r[0, 1], r[0, 2], thin[0], thin[0], thin[0]);
            f.Tri(Vector3.zero, r[3, 0], r[3, 1], r[3, 2], 0.8f, 0.8f, 0.8f, true);
            for (int i = 0; i < 3; i++)
            {
                int j = (i + 1) % 3;
                float t = i == 1 ? 0.72f : 1;
                f.Quad(new Vector3(-0.8f, 0, 0), r[0, i], r[0, j], r[1, j], r[1, i], 1.1f * t, 1.1f * t, 1.02f * t, 1.02f * t);
                f.Quad(new Vector3(-0.4f, 0, 0), r[1, i], r[1, j], m[j], m[i], 0.98f * t, 0.98f * t, 0.86f * t, 0.86f * t);
                f.Quad(new Vector3(0.4f, 0, 0), m[i], m[j], r[2, j], r[2, i], 0.86f * t, 0.86f * t, 0.98f * t, 0.98f * t);
                f.Quad(new Vector3(0.8f, 0, 0), r[2, i], r[2, j], r[3, j], r[3, i], 1.02f * t, 1.02f * t, 1.1f * t, 1.1f * t);
            }
        }

        /// <summary>Льдинка: длинный гранёный осколок, светлый на острие.</summary>
        static void Iced(Form f, int seed)
        {
            const int n = 5;
            var a = new Vector3[n];
            for (int i = 0; i < n; i++)
            {
                float w = (i + 0.5f * Rough(seed + i)) * Mathf.PI * 2 / n, r = 0.8f + 0.4f * Rough(seed + i + 10);
                a[i] = new Vector3(-0.45f + 0.35f * (Rough(seed + i + 20) - 0.5f), Mathf.Sin(w) * r, Mathf.Cos(w) * r);
            }
            Vector3 tip = new Vector3(1.15f, 0.2f * Rough(seed + 30), 0), heel = new Vector3(-1, 0, 0);
            for (int i = 0; i < n; i++)
            {
                int j = (i + 1) % n;
                float t = 0.8f + 0.36f * Rough(seed + i + 40);
                f.Tri(Vector3.zero, a[i], a[j], tip, 0.84f * t, 0.84f * t, 1.36f * t);
                f.Tri(Vector3.zero, a[i], a[j], heel, 0.84f * t, 0.84f * t, 1.05f * t, true);
            }
        }

        public Remains(Transform root)
        {
            var tris = new int[Most];
            for (int i = 0; i < Most; i++) tris[i] = i;
            mesh = new Mesh { name = "remains" };
            mesh.MarkDynamic();
            mesh.vertices = points;
            mesh.normals = normals;
            mesh.colors32 = colors;
            mesh.triangles = tris;
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 2000);
            heap = Gfx.Make("remains", mesh, Gfx.Lit, root).gameObject;
            heap.SetActive(false);
        }

        /// <summary>half — половины сторон куска, cut — его очертания. taper — во сколько раз сужается его дальний конец. heat — насколько раскалён сначала.</summary>
        public void Add(Vector3 at, Vector3 speed, Vector3 half, Color tone, float life, float taper = 1, float heat = 0, float heavy = 15, Crumb cut = Crumb.Rock)
        {
            int i = count < Max ? count++ : (int)(Random.value * (Max - 1));
            Piece p;
            p.At = at; p.Speed = speed; p.Half = half; p.Tone = tone; p.Age = 0; p.Life = life; p.Taper = taper; p.Heat = heat; p.Heavy = heavy;
            p.Yaw = Random.value * 360; p.Pitch = Random.value * 360; p.Roll = Random.value * 360;
            p.SpinYaw = (Random.value - 0.5f) * 500; p.SpinPitch = (Random.value - 0.5f) * 1300; p.SpinRoll = (Random.value - 0.5f) * 1300;
            p.Long = half.x > half.y * 1.5f;
            p.Flat = cut == Crumb.Plate || cut == Crumb.Rag;
            p.Floor = Mathf.Min(half.y, half.z) + Random.value * Random.value * half.x * (p.Long ? 0.5f : 1.3f); // кто-то ложится поверх других
            p.Down = false;
            p.Form = forms[(int)cut * Each + Mathf.Min(Each - 1, (int)(Random.value * Each))];
            pieces[i] = p;
        }

        public void Tick(float dt)
        {
            if (count == 0 && drawn == 0) return;
            int n = 0, o = 0;
            for (int i = 0; i < count; i++)
            {
                Piece p = pieces[i];
                p.Age += dt;
                if (p.Age >= p.Life) continue;
                if (p.Down)
                {
                    p.Speed = p.Speed * Mathf.Exp(-9 * dt);
                    p.At = p.At + p.Speed * dt;
                    float k = 1 - Mathf.Exp(-16 * dt), flat = p.Long ? 180 : 90, lie = p.Flat ? 180 : 90;
                    p.Pitch = Mathf.Lerp(p.Pitch, Mathf.Round(p.Pitch / lie) * lie, k);
                    p.Roll = Mathf.Lerp(p.Roll, Mathf.Round(p.Roll / flat) * flat, k);
                }
                else
                {
                    p.Speed.y -= p.Heavy * dt;
                    if (p.Heavy < 8) p.Speed = p.Speed * Mathf.Exp(-2.4f * dt); // бинты парят
                    p.At = p.At + p.Speed * dt;
                    p.Yaw += p.SpinYaw * dt; p.Pitch += p.SpinPitch * dt; p.Roll += p.SpinRoll * dt;
                    if (p.At.y < p.Floor && p.Speed.y < 0)
                    {
                        p.At.y = p.Floor;
                        if (p.Speed.y > -2.2f) { p.Down = true; p.Speed.y = 0; }
                        else { p.Speed = new Vector3(p.Speed.x * 0.55f, p.Speed.y * -0.34f, p.Speed.z * 0.55f); p.SpinYaw *= 0.5f; p.SpinPitch *= 0.5f; p.SpinRoll *= 0.5f; }
                    }
                }
                pieces[n++] = p;
                if (o + p.Form.Points.Length <= Most) o = Draw(o, ref p);
            }
            count = n;
            for (int i = o; i < drawn; i++) points[i] = Vector3.zero;
            drawn = o;
            if (heap.activeSelf != n > 0) heap.SetActive(n > 0);
            mesh.vertices = points;
            mesh.normals = normals;
            mesh.colors32 = colors;
        }

        static Color32 Toned(Color c, float k, float solid)
        {
            float r = c.r * k * 255, g = c.g * k * 255, b = c.b * k * 255;
            return new Color32((byte)(r > 255 ? 255 : r), (byte)(g > 255 ? 255 : g), (byte)(b > 255 ? 255 : b), (byte)(solid * 255));
        }

        int Draw(int o, ref Piece p)
        {
            float size = Mathf.Clamp01((p.Life - p.Age) / Shrink);
            Quaternion q = Quaternion.Euler(p.Pitch, p.Yaw, p.Roll);
            Vector3 x = q * new Vector3(1, 0, 0), y = q * new Vector3(0, 1, 0), z = q * new Vector3(0, 0, 1);
            Vector3 hx = x * (p.Half.x * size), hy = y * (p.Half.y * size), hz = z * (p.Half.z * size), at = p.At;
            at.y -= (1 - size) * p.Floor;
            // Раскалён излом, а корка едва тлеет: видно, что внутри был огонь
            float heat = p.Heat > 0 ? p.Heat * Mathf.Clamp01(1 - p.Age / Cooling) : 0, coal = heat * 0.12f;
            Color crust = Color.Lerp(p.Tone, Hot, coal), core = heat > 0 ? Color.Lerp(p.Tone, Color.Lerp(Dying, Hot, heat), Mathf.Min(1, heat * 2.2f)) : p.Tone; // остывает как уголь: рыжий, багровый, чёрный
            float dark = 1 - 0.8f * coal, bright = 1 - 0.85f * Mathf.Min(1, heat * 1.2f);
            // Кусок сплющен по-своему, поэтому нормали общей формы растягиваются в обратную сторону
            float sx = 1 / p.Half.x, sy = 1 / p.Half.y, sz = 1 / p.Half.z;
            Form f = p.Form;
            for (int t = 0, i = 0; t < f.Broken.Length; t++)
            {
                Vector3 n = f.Normals[t];
                n = (x * (n.x * sx) + y * (n.y * sy) + z * (n.z * sz)).normalized;
                // У шерсти и ткани нет острых граней, а у остальных кусков низ не должен проваливаться в черноту
                n = (f.Soft ? n * 0.6f + new Vector3(0, 0.5f, 0) : n * 0.8f + new Vector3(0, 0.34f, 0)).normalized;
                bool inner = f.Broken[t];
                for (int k = 0; k < 3; k++, i++, o++)
                {
                    Vector3 v = f.Points[i];
                    float a = v.x, thin = a > 0 ? p.Taper : 1, b = v.y * thin, d = v.z * thin;
                    points[o] = new Vector3(at.x + hx.x * a + hy.x * b + hz.x * d, at.y + hx.y * a + hy.y * b + hz.y * d, at.z + hx.z * a + hy.z * b + hz.z * d);
                    normals[o] = n;
                    colors[o] = inner ? Toned(core, heat > 0.05f ? 0.2f + 0.8f * f.Shade[i] : 0.24f + f.Shade[i] * 0.66f, bright) : Toned(crust, f.Shade[i], dark);
                }
            }
            return o;
        }
    }

    public partial class Fx
    {
        public Remains Heap;

        /// <summary>Щепки и крошка от удара по дереву и камню: брызжут назад, к тому, кто бьёт, и ложатся вокруг.</summary>
        public void Chips(Vector3 at, Ember.Core.V2 push, Color tone, Crumb cut, int count)
        {
            if (Quality.Level == Quality.Fast) count = (count + 1) / 2;
            for (int i = 0; i < count; i++)
            {
                float size = 0.035f + R * R * 0.06f, side = (R - 0.5f) * 3.6f;
                Vector3 speed = new Vector3(-push.x * (0.6f + R * 1.9f) - push.y * side, 1.8f + R * 2.6f, -push.y * (0.6f + R * 1.9f) + push.x * side), half = cut == Crumb.Splinter ? new Vector3(size * 2.1f, size * 0.4f, size * 0.55f) : cut == Crumb.Shard ? new Vector3(size * 1.7f, size * 0.55f, size * 0.55f) : cut == Crumb.Rag ? new Vector3(size * 1.5f, size * 0.14f, size) : new Vector3(size, size * 0.8f, size * 0.9f);
                Heap.Add(at + Around(0.12f, 0.1f), speed, half, Fade(MeshKit.Shade(tone, 0.8f + R * 0.45f), 1), 1.3f + R * 1.1f, 1, 0, 14, cut);
            }
        }
        static readonly Color Ivory = new Color(0.93f, 0.88f, 0.76f, 1), Linen = new Color(0.86f, 0.76f, 0.55f, 1);

        /// <summary>Цвет куска: тёмная кожа и железо на мелком обломке читаются как грязь, поэтому он светлее и сочнее тела.</summary>
        static Color Vivid(Color c, float k)
        {
            float top = Mathf.Max(c.r, Mathf.Max(c.g, c.b)), grey = (c.r + c.g + c.b) / 3;
            if (top < 0.02f) return new Color(0.4f * k, 0.39f * k, 0.42f * k, 1);
            float up = (0.44f + 0.56f * top) / top * k;
            return new Color(Mathf.Clamp01((grey + (c.r - grey) * 1.12f) * up), Mathf.Clamp01((grey + (c.g - grey) * 1.12f) * up), Mathf.Clamp01((grey + (c.b - grey) * 1.12f) * up), 1);
        }

        /// <summary>Хлопок на месте тела: вспышка, кольцо и клубы, из которых вылетают куски. Призрак тает своим туманом.</summary>
        void Poof(Actor a, Ending of)
        {
            if (of == Ending.Wisps) return;
            float r;
            Vector3 mid = a.Middle(out r);
            r = Mathf.Clamp(r * 0.72f, 0.34f, 1.6f);
            Color smoke = new Color(1f, 0.95f, 0.85f, 1), light = new Color(1f, 0.93f, 0.72f, 1);
            switch (of)
            {
                case Ending.Embers: smoke = new Color(0.62f, 0.45f, 0.38f, 1); light = new Color(1f, 0.62f, 0.22f, 1); break;
                case Ending.Ice: smoke = new Color(0.84f, 0.95f, 1f, 1); light = new Color(0.7f, 0.93f, 1f, 1); break;
                case Ending.Bones: smoke = new Color(0.86f, 0.9f, 0.8f, 1); light = new Color(0.62f, 1f, 0.78f, 1); break;
                case Ending.Stone: case Ending.Sand: case Ending.Wood: smoke = new Color(0.9f, 0.82f, 0.68f, 1); break;
            }
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, mid, Vector3.zero, 0.2f, r * 3.6f, r * 1.2f, Fade(light, 0.85f), Fade(light, 0), true);
            Bits.Emit(Particles.Ring, Particles.Pose.Camera, mid, Vector3.zero, 0.24f, r * 0.7f, r * 3.4f, Fade(light, 0.7f), Fade(light, 0), true);
            bool huge = a.Tall > 2.4f;
            int clouds = (Quality.Level == Quality.Fast ? 4 : 8) * (huge ? 2 : 1);
            for (int i = 0; i < clouds; i++)
            {
                float w = (i + R * 0.7f) * Mathf.PI * 2 / clouds, go = r * (2.1f + R * 1.3f);
                var way = new Vector3(Mathf.Cos(w), 0.25f + R * 0.5f, Mathf.Sin(w));
                if (huge)
                {
                    // Великана одно облако не прикроет, а белый ком выглядит ватой: дым легче и поднимается со всего тела
                    Color any;
                    Bits.Emit(Particles.Puff, Particles.Pose.Camera, a.Shard(out any), way * (go * 0.4f) + a.Blow * 0.3f, 0.5f + R * 0.35f, r * (0.32f + R * 0.2f), r * (0.8f + R * 0.4f), Fade(smoke, 0.5f), Fade(smoke, 0), false, -0.5f, 3.5f, R * 6, (R - 0.5f) * 3);
                    continue;
                }
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, mid + way * (r * 0.4f) + new Vector3(0, -0.4f * r * R, 0), way * go + a.Blow * 0.5f, 0.36f + R * 0.24f, r * (0.6f + R * 0.3f), r * (1.15f + R * 0.5f), Fade(smoke, 0.95f), Fade(smoke, 0), false, -0.6f, 5f, R * 6, (R - 0.5f) * 3);
            }
            for (int i = clouds; i > 0; i--)
                Bits.Emit(Particles.Spark, Particles.Pose.Along, mid, Around(r * (3f + R * 3f), 1.2f + R * 3f), 0.22f + R * 0.16f, 0.3f + r * 0.16f, 0.05f, new Color(1, 1, 0.92f, 1), Fade(light, 0.5f), true, 6, 2.4f);
        }

        /// <summary>Последний удар вышибает из хозяина земли то, из чего он сделан: клочья шерсти, камни, льдинки, чешую, кости.</summary>
        public void Spray(Actor a, int count)
        {
            if (Quality.Level == Quality.Fast) count /= 2;
            Ending of = a.Look.Ends;
            for (int i = 0; i < count; i++)
            {
                Color c;
                Vector3 at = a.Shard(out c), away = at - a.Go.transform.position;
                away.y = 0;
                float size = (0.06f + R * R * 0.1f) * Mathf.Clamp(a.Tall * 0.45f, 0.9f, 1.5f);
                Vector3 speed = a.Blow * (0.6f + R * 2) + away * (0.9f + R * 1.5f) + Around(0.6f + R * 1.8f, 2f + R * 2.8f);
                Vector3 half = new Vector3(size, size * 0.8f, size * 0.85f);
                Crumb cut = Crumb.Brick;
                switch (of)
                {
                    case Ending.Fur: cut = Crumb.Tuft; half = new Vector3(size * 1.4f, size * 0.55f, size * 0.8f); break;
                    case Ending.Stone: cut = Crumb.Rock; break;
                    case Ending.Ice: cut = Crumb.Shard; half = new Vector3(size * 1.7f, size * 0.5f, size * 0.5f); c = Color.Lerp(c, Color.white, 0.3f); break;
                    case Ending.Embers: case Ending.Shell: cut = Crumb.Plate; half = new Vector3(size * 1.25f, size * 0.4f, size * 0.95f); break;
                    case Ending.Bones: cut = R < 0.5f ? Crumb.Bone : Crumb.Splinter; half = new Vector3(size * 1.9f, size * 0.35f, size * 0.35f); c = Color.Lerp(c, Ivory, 0.6f); break;
                }
                Heap.Add(at, speed, half, Vivid(c, 0.9f + R * 0.25f), 1.1f + R * 0.8f, 1, of == Ending.Embers && R < 0.4f ? 0.6f + R * 0.4f : 0, of == Ending.Fur ? 9 : 16, cut);
            }
        }

        /// <summary>Павший рассыпается на то, из чего сделан: кусочки его цвета летят туда, куда пришёлся удар, и остаются лежать горкой.</summary>
        public void Crumble(Actor a, float dt)
        {
            Ending of = a.Look.Ends;
            if (a.Burst()) Poof(a, of);
            float much = Quality.Level == Quality.Fast ? 0.35f : 0.62f;
            if (of == Ending.Stone || of == Ending.Wisps) much *= 0.7f;
            for (int n = a.Shed(dt, much); n > 0; n--)
            {
                Color c;
                Vector3 at = a.Shard(out c), away = at - a.Go.transform.position;
                float up = away.y;
                away.y = 0;
                float big = R, size = (0.045f + big * big * 0.075f) * Mathf.Min(1.7f, 0.55f + a.Tall * 0.32f), stay = 0.75f + R * 0.6f + (a.Tall > 2.4f ? 0.7f : 0);
                c = Vivid(c, 0.9f + R * 0.2f);
                Vector3 speed = a.Blow * (0.8f + R * 3f) + away * (1.4f + R * 1.8f) + Around(0.2f + R * 0.7f, 1f + R * 2.6f + up * 0.5f);
                switch (of)
                {
                    case Ending.Bones:
                        if (R < 0.62f) Heap.Add(at, speed, new Vector3(size * 1.9f, size * 0.34f, size * 0.34f), Color.Lerp(c, Ivory, 0.7f), stay, 1, 0, 15, R < 0.25f ? Crumb.Splinter : Crumb.Bone);
                        else Heap.Add(at, speed, new Vector3(size * 0.9f, size * 0.75f, size * 0.8f), c, stay);
                        break;
                    case Ending.Stone:
                        Heap.Add(at, speed * 0.75f, new Vector3(size * (1.2f + R * 0.5f), size * (0.8f + R * 0.3f), size * (0.9f + R * 0.4f)), c, stay, 0.75f, 0, 19);
                        break;
                    case Ending.Ice:
                        Heap.Add(at, speed * 1.1f, new Vector3(size * (1.5f + R * 0.9f), size * 0.5f, size * 0.5f), Fade(Color.Lerp(c, Color.white, 0.25f), 0.9f), stay, 1, 0, 15, Crumb.Shard);
                        if (R < 0.25f) Bits.Emit(Particles.Snow, Particles.Pose.Camera, at, speed * 0.25f, 0.7f + R * 0.6f, 0.2f, 0.05f, new Color(0.85f, 0.97f, 1, 0.9f), new Color(0.85f, 0.97f, 1, 0), true, 0.8f, 1.2f, R * 6, R * 3);
                        break;
                    case Ending.Embers:
                        float ember = R < 0.45f ? 0.55f + R * 0.45f : 0; // раскалён не каждый кусок, иначе это рыжая бумага
                        if (a.Tall > 2.4f && R < 0.65f) Heap.Add(at, speed, new Vector3(size * 1.15f, size * 0.36f, size * 0.85f), c, stay, 1, ember, 17, Crumb.Plate); // чешуя дракона
                        else Heap.Add(at, speed, new Vector3(size, size * 0.8f, size * 0.85f), c, stay, 1, ember);
                        if (R < 0.3f) Rise(at, new Color(1f, 0.55f, 0.18f, 1), 1, 0.1f);
                        break;
                    case Ending.Feathers:
                        if (R < 0.5f) Heap.Add(at, speed, new Vector3(size, size * 0.8f, size * 0.85f), c, stay);
                        else Bits.Emit(Particles.Leaf, Particles.Pose.Camera, at, speed * 0.55f, 1.3f + R * 0.9f, 0.34f, 0.26f, Fade(Color.Lerp(c, Color.white, 0.15f), 1), Fade(c, 0), false, 1.4f, 1.7f, R * 6, (R - 0.5f) * 5, 1.2f);
                        break;
                    case Ending.Wraps:
                        if (R < 0.45f) Heap.Add(at, speed * 0.8f, new Vector3(size * 1.9f, size * 0.1f, size * 0.5f), Color.Lerp(c, Linen, 0.75f), stay + 0.4f, 1, 0, 5, Crumb.Rag);
                        else Heap.Add(at, speed, new Vector3(size, size * 0.8f, size * 0.85f), c, stay);
                        break;
                    case Ending.Wisps:
                        c = Color.Lerp(c, new Color(0.8f, 1, 1, 1), 0.45f);
                        Bits.Emit(Particles.Puff, Particles.Pose.Camera, at, Around(0.3f + R * 0.5f, 0.9f + R * 1.9f), 0.8f + R * 0.7f, 0.42f, 0.12f, Fade(c, 0.6f), Fade(c, 0), false, -0.5f, 0.7f, R * 6, (R - 0.5f) * 3, 1.3f);
                        if (R < 0.4f) Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, Around(0.3f, 1.4f + R * 1.8f), 0.9f + R * 0.6f, 0.22f, 0.03f, Fade(c, 1), Fade(c, 0), true, 0, 0.5f, 0, 0, 1.6f);
                        break;
                    case Ending.Sand:
                        Heap.Add(at, speed * 0.35f, new Vector3(size * 0.62f, size * 0.55f, size * 0.6f), c, stay);
                        if (R < 0.25f) Dust(at, c, 1, 0.8f, 0.4f);
                        break;
                    case Ending.Petals:
                        if (R < 0.7f) Heap.Add(at, speed, new Vector3(size, size * 0.8f, size * 0.85f), c, stay);
                        else Bits.Emit(Particles.Maple, Particles.Pose.Camera, at, speed * 0.6f, 1.2f + R * 0.8f, 0.3f, 0.22f, c, Fade(c, 0), false, 1.6f, 1.5f, R * 6, (R - 0.5f) * 6, 1f);
                        break;
                    case Ending.Fur:
                        c = Color.Lerp(c, Color.white, 0.08f);
                        if (R < 0.6f) Heap.Add(at, speed * 0.85f, new Vector3(size * 1.25f, size * 0.5f, size * 0.72f), c, stay, 1, 0, 8, Crumb.Tuft);
                        else if (R < 0.5f) Heap.Add(at, speed, new Vector3(size, size * 0.8f, size * 0.9f), c, stay);
                        else Bits.Emit(Particles.Puff, Particles.Pose.Camera, at, speed * 0.5f, 0.5f + R * 0.5f, size * 3f, size * 6f, Fade(Color.Lerp(c, Color.white, 0.35f), 0.55f), Fade(Color.Lerp(c, Color.white, 0.5f), 0), false, 0.2f, 2.6f, R * 6, (R - 0.5f) * 3, 0.8f); // пух
                        break;
                    case Ending.Rags:
                        if (R < 0.2f) Heap.Add(at, speed * 0.85f, new Vector3(size * 1.3f, size * 0.16f, size * 0.8f), c, stay, 1, 0, 7, Crumb.Rag);
                        else Heap.Add(at, speed, new Vector3(size, size * 0.85f, size * 0.95f), c, stay, 0.8f, 0, 15, R < 0.35f ? Crumb.Brick : Crumb.Rock);
                        break;
                    case Ending.Shell:
                        Heap.Add(at, speed, new Vector3(size * 1.35f, size * 0.5f, size * 1.0f), c, stay, 1, 0, 19, Crumb.Plate);
                        break;
                    case Ending.Wood: // хвоя осыпается листьями, ствол колется в щепки
                        bool green = c.g > c.r * 1.06f;
                        if (green && R < 0.5f) Bits.Emit(Particles.Leaf, Particles.Pose.Camera, at, speed * 0.5f, 1.1f + R * 0.9f, 0.3f, 0.2f, c, Fade(c, 0), false, 1.6f, 1.6f, R * 6, (R - 0.5f) * 5, 1.1f);
                        else if (green) Heap.Add(at, speed, new Vector3(size * 1.1f, size * 0.36f, size * 0.7f), c, stay, 1, 0, 8, Crumb.Tuft);
                        else Heap.Add(at, speed, new Vector3(size * 2.1f, size * 0.36f, size * 0.42f), c, stay, 1, 0, 15, Crumb.Splinter);
                        break;
                    default:
                        Heap.Add(at, speed, new Vector3(size, size * (0.7f + R * 0.3f), size * (0.75f + R * 0.25f)), c, stay);
                        break;
                }
            }
        }
    }
}
