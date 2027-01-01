using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Кость модели. Пружинные кости (плащ, волосы) не анимируются клипами, их двигает физика в Actor.</summary>
    public class Bone
    {
        public string Name;
        public int Parent;
        public bool Upper, Spring;
        public Vector3 At, Tip;
        public Quaternion Rest;
        public float Stiffness, Damping, Weight, Limit;
    }

    /// <summary>Кусочек поверхности: место в осях кости и цвет. Из таких кусочков рассыпается павший.</summary>
    public struct Shard
    {
        public int Bone;
        public Vector3 At;
        public Color32 Color;
    }

    /// <summary>Точки, нормали, цвета, кости и треугольники одной сетки.</summary>
    public class Hide
    {
        public Vector3[] Points, Normals;
        public Color32[] Colors;
        /// <summary>Где вершина на рисованной текстуре героя. Нули — рисунка у неё нет, так у всего надетого.</summary>
        public Vector2[] Paint;
        public BoneWeight[] Skin;
        public int[] Triangles;
    }

    /// <summary>
    /// Три сетки каждого бойца: полная, лёгкая для слабых телефонов (вершин втрое меньше) и силуэт для карты теней.
    /// Копии готовит art/lean.py, они лежат в том же файле следом за полной.
    /// </summary>
    public enum Part { Full, Light, Shade }

    /// <summary>Боец в том, что на нём надето. Каждая из трёх сеток собирается, когда понадобится впервые.</summary>
    public class Suit
    {
        readonly Model model;
        readonly Worn[] worn;
        public Worn[] Worn { get { return worn; } }
        /// <summary>Сколько бойцов сейчас в этих сетках.</summary>
        public int Users;
        readonly Color? cloth;
        readonly Mesh[] made = new Mesh[48];
        /// <summary>Сетки нужны не одному бойцу, поэтому с его смертью или переодеванием не пропадают.</summary>
        public bool Shared;
        /// <summary>Полная сетка, прочитанная вместе со скелетом: чтобы не читать файл второй раз.</summary>
        Hide ready;
        /// <summary>Кости, которых у тела уже нет: у дерева отрубили ветку, от глыбы откололи кусок. null — тело целое.</summary>
        readonly bool[] lost;
        /// <summary>Оружие отобрали: так сидят в клетке.</summary>
        readonly bool unarmed;

        public Suit(Model model, List<Worn> worn, Color? cloth, Hide ready = null, bool[] lost = null, bool unarmed = false) { this.lost = lost; this.unarmed = unarmed; this.model = model; this.worn = worn == null ? new Worn[0] : worn.ToArray(); this.cloth = cloth; this.ready = ready; }

        /// <param name="gone">Каких брошенных вещей сейчас нет в руках: 1 — в правой, 2 — в левой, см. Thrown.cs; 4 — руки совсем пусты, как на крупном плане.</param>
        public Mesh Get(Part part, int gone = 0)
        {
            if ((gone & 8) != 0 && !Brimmed) gone &= ~8;
            int i = (int)part + gone * 3;
            if (made[i] != null) return made[i];
            Hide h = part == Part.Full && gone == 0 ? ready : null;
            if (gone == 0) ready = null;
            h = h ?? ModelFiles.Dress(model, part, (gone & 8) != 0 ? Hatless() : worn, cloth);
            if (unarmed || (gone & 4) != 0) h = ModelFiles.Unarmed(model, h);
            if ((gone & 3) != 0)
            {
                var off = new bool[model.Bones.Length];
                for (int k = 0; k < 2; k++) if ((gone & 1 << k) != 0 && model.Holds[k] >= 0) off[model.Holds[k]] = true;
                h = ModelFiles.Without(h, off);
            }
            return made[i] = ModelFiles.Sew(model, lost == null ? h : ModelFiles.Without(h, lost));
        }

        bool Brimmed { get { for (int i = 0; i < worn.Length; i++) if (worn[i].Brim) return true; return false; } }
        /// <summary>Вещи без широких шляп, для тени на помосте.</summary>
        Worn[] Hatless()
        {
            var left = new List<Worn>();
            foreach (var w in worn) if (!w.Brim) left.Add(w);
            return left.ToArray();
        }

        /// <summary>Убирает сетки, когда боец переоделся.</summary>
        public void Drop() { for (int i = 0; i < made.Length; i++) if (made[i] != null) { UnityEngine.Object.Destroy(made[i]); made[i] = null; } }
    }

    /// <summary>Персонаж или зверь: сетки с весами и скелет.</summary>
    public class Model
    {
        public string Name;
        /// <summary>Spread — насколько зверь широк у земли: от этого зависит пятно под ним.</summary>
        public float Height, Spread, RootScale;
        /// <summary>Как далеко от середины тела выдаётся морда.</summary>
        public float Snout;
        public Bone[] Bones;
        /// <summary>Место и поворот каждой кости в покое.</summary>
        public Vector3[] At;
        public Quaternion[] Turn;
        /// <summary>Без вещей и попоны: общий для всех, кто так выглядит.</summary>
        public Suit Bare;
        /// <summary>Есть ли у модели рисованная текстура в Resources/Skins.</summary>
        public bool Inked;
        public Shard[] Shards;
        /// <summary>Подушки под плащом: спина, пояс, ноги. Пусто — плаща нет.</summary>
        public Pad[] Pads;
        /// <summary>Остриё оружия в правой и левой руке, в осях запястья. Ноль — в руке ничего длинного нет.</summary>
        public Vector3[] Tips;
        /// <summary>Кости правой и левой руки, на которых висит то, что бросают. -1 — такого у бойца нет.</summary>
        public int[] Holds;
        public ClipSet Clips;
        /// <summary>Чем покрашены помеченные ткани: главный цвет и отделка. null — у модели свои цвета.</summary>
        public Color[] Dyes;
        /// <summary>Номер кости в клипах для каждой кости модели, -1 — в клипах её нет.</summary>
        public int[] Map;

        public int Find(string bone) { for (int i = 0; i < Bones.Length; i++) if (Bones[i].Name == bone) return i; return -1; }
    }

    /// <summary>Одна анимация: повороты костей по кадрам и сдвиг корня.</summary>
    public class Clip
    {
        public string Name;
        public float Time, Stride, Hit;
        public int Frames;
        public bool Loop;
        public short[] Roots, Turns;
    }

    public class ClipSet
    {
        public string[] Bones;
        readonly Dictionary<string, Clip> clips = new Dictionary<string, Clip>();
        public void Add(Clip c) { clips[c.Name] = c; }
        public Clip Get(string name) { Clip c; return clips.TryGetValue(name, out c) ? c : null; }
    }

    /// <summary>Неподвижная модель окружения. Вершины хранятся, чтобы склеивать заборы и мелочи в большие куски.</summary>
    public class StaticModel : Hide
    {
        public Mesh Mesh;
        public float Height;
        /// <summary>У вещей героев есть те же две копии, что у самих бойцов, у скал и построек только силуэт.</summary>
        public Hide Light, Shade;
        Mesh thin;
        /// <summary>Сетка для отдельной вещи: на слабом телефоне лёгкая копия, если она есть.</summary>
        public Mesh Fit
        {
            get
            {
                if (Light == null || Quality.Level != Quality.Fast) return Mesh;
                if (thin != null) return thin;
                thin = new Mesh { name = Mesh.name + " light", vertices = Light.Points, normals = Light.Normals, colors32 = Light.Colors };
                if (Light.Paint != null) thin.uv = Light.Paint;
                thin.triangles = Light.Triangles;
                thin.RecalculateBounds();
                return thin;
            }
        }
        public Hide Get(Part part) { return part == Part.Light && Light != null ? Light : part == Part.Shade && Shade != null ? Shade : this; }
        float radius;
        /// <summary>Насколько модель широка: расстояние от оси до самой дальней точки.</summary>
        public float Radius
        {
            get
            {
                if (radius > 0) return radius;
                foreach (var p in Points) radius = Mathf.Max(radius, p.x * p.x + p.z * p.z);
                return radius = Mathf.Sqrt(radius);
            }
        }
    }

    /// <summary>
    /// Вещь на герое: модель в осях кости и имя этой кости. Fitted — модель стоит прямо на герое в покое:
    /// имя со звёздочкой значит левую или правую кость, смотря с какой стороны точка, пустое — ближнее место тела.
    /// </summary>
    public struct Worn
    {
        public StaticModel Model;
        public string Bone;
        public bool Fitted;
        /// <summary>Часть самого героя: его шапка или волосы под шлемом.</summary>
        public bool Own;
        /// <summary>Шляпа с широкими полями: на помосте тени не бросает, иначе под ней не видно лица. На портретах под полями светло.</summary>
        public bool Brim;
        /// <summary>Вещь не в руке, а за спиной или на поясе, null — там, где ей и место.</summary>
        public Sling Sling;
        /// <summary>Шлем закрывает голову, и волосы уходят под него. null — под вещью ничего не прячется.</summary>
        public Shell Shell;
    }

    /// <summary>Что закрывает шлем: до какой высоты спереди и сзади и где у него темя. Мерки сняты с головы до того, как она выросла.</summary>
    public class Shell { public float Front, Back, Top; }

    /// <summary>
    /// Как повесить на героя вещь, сделанную для руки. Вещь берут за точку Hold в той позе, в какой её держит стоящий герой,
    /// поворачивают и переносят этой точкой в At. Дальше она держится за кость Worn.Bone.
    /// </summary>
    public class Sling
    {
        /// <summary>В осях какой кости сделана вещь.</summary>
        public string From;
        public Vector3 Hold, At;
        public Quaternion Turn;
    }

    /// <summary>
    /// Читает файлы из Assets/Resources/Models. Их пишет набор скриптов art из архива с инструментами, а ужимает art/press.py.
    /// Здесь скелет и сборка бойца из частей, сами сетки и кадры разворачивает Pressed.
    /// </summary>
    public static class ModelFiles
    {
        /// <summary>Читает заголовок: имена, скелет, длины клипов.</summary>
        class Reader
        {
            readonly byte[] d;
            int o;
            public Reader(Pressed file) { d = file.Head; }
            public byte U8() { return d[o++]; }
            public sbyte I8() { return unchecked((sbyte)d[o++]); }
            public int U16() { int v = d[o] | d[o + 1] << 8; o += 2; return v; }
            public float F() { float v = BitConverter.ToSingle(d, o); o += 4; return v; }
            public Vector3 V3() { float x = F(), y = F(), z = F(); return new Vector3(x, y, z); }
            public string Text() { int n = U8(); string s = Encoding.UTF8.GetString(d, o, n); o += n; return s; }
        }

        static Pressed Load(string path)
        {
            var asset = Resources.Load<TextAsset>("Models/" + path);
            return new Pressed(asset == null ? null : asset.bytes, path);
        }

        static readonly Dictionary<string, ClipSet> clipSets = new Dictionary<string, ClipSet>();

        /// <summary>Читает скелет, клипы и полную сетку бойца.</summary>
        public static Model Read(string name, Color[] dyes = null)
        {
            var file = Load(name);
            var r = new Reader(file);
            var m = new Model { Name = name, Dyes = dyes };
            string rig = r.Text();
            m.Height = r.F();
            m.RootScale = r.F();
            m.Bones = new Bone[r.U8()];
            m.At = new Vector3[m.Bones.Length];
            m.Turn = new Quaternion[m.Bones.Length];
            for (int i = 0; i < m.Bones.Length; i++)
            {
                var b = new Bone { Name = r.Text(), Parent = r.I8() };
                int flags = r.U8();
                b.Upper = (flags & 1) != 0;
                b.Spring = (flags & 2) != 0;
                b.At = r.V3();
                b.Rest = new Quaternion(r.F(), r.F(), r.F(), r.F());
                if (b.Spring) { b.Tip = r.V3(); b.Stiffness = r.F(); b.Damping = r.F(); b.Weight = r.F(); b.Limit = r.F(); }
                m.Bones[i] = b;
                m.At[i] = b.Parent < 0 ? b.At : m.At[b.Parent] + m.Turn[b.Parent] * b.At;
                m.Turn[i] = b.Parent < 0 ? b.Rest : m.Turn[b.Parent] * b.Rest;
            }

            Hide h = Dye(file.Read(0), dyes);
            Vector3 middle = Vector3.zero;
            foreach (var p in h.Points) middle += p;
            middle *= 1f / h.Points.Length;
            foreach (var p in h.Points) m.Snout = Mathf.Max(m.Snout, p.z);
            foreach (var p in h.Points) m.Spread += (p.x - middle.x) * (p.x - middle.x) + (p.z - middle.z) * (p.z - middle.z);
            m.Spread = Mathf.Sqrt(m.Spread / h.Points.Length);
            m.Shards = Shards(h.Points, h.Colors, h.Skin, h.Triangles, m.At, m.Turn);
            m.Tips = new[] { TipOf(m, h, "Wrist.R"), TipOf(m, h, "Wrist.L") };
            m.Pads = Pads(m, h);
            m.Holds = new[] { m.Find("Hold.R"), m.Find("Hold.L") };
            m.Bare = new Suit(m, null, null, h);
            m.Inked = h.Paint != null;

            if (!clipSets.TryGetValue(rig, out m.Clips)) clipSets[rig] = m.Clips = ReadClips(rig);
            m.Map = new int[m.Bones.Length];
            for (int i = 0; i < m.Map.Length; i++) m.Map[i] = m.Bones[i].Spring ? -1 : Array.IndexOf(m.Clips.Bones, m.Bones[i].Name);
            return m;
        }

        /// <summary>Читает одну из трёх сеток. Вещи и попона вливаются в неё и не стоят лишних вызовов отрисовки.</summary>
        public static Hide Dress(Model m, Part part, Worn[] worn, Color? cloth)
        {
            var file = Load(m.Name);
            Hide h = null, full = null;
            // Попона и знаки на плаще ложатся по полной сетке, даже если шьются для лёгкой
            bool close = cloth.HasValue;
            foreach (var w in worn) close |= w.Fitted && w.Bone.Length == 0;
            if (part == Part.Full || close) h = full = Dye(file.Read(0), m.Dyes);
            if (part != Part.Full && file.Parts > 1)
            {
                h = file.Read((int)part);
                if (part == Part.Light) Dye(h, m.Dyes);
            }
            else if (h == null) return Dress(m, Part.Full, worn, cloth); // в файле только полная сетка
            int bare = full == null ? 0 : full.Points.Length, own = h.Points.Length;
            foreach (var w in worn)
                if (w.Fitted)
                {
                    int from = h.Points.Length;
                    Fit(h, w.Model.Get(part), w.Bone, m, full, bare);
                    if (h.Colors != null) Dye(h, m.Dyes, from);
                    if (w.Own && from == own) own = h.Points.Length;
                }
                else
                {
                    if (w.Shell != null) Tuck(m, h, own, w.Shell);
                    int bone = m.Find(w.Bone);
                    Vector3 at = m.At[bone];
                    Quaternion turn = m.Turn[bone];
                    if (w.Sling != null) Hang(m, w.Sling, out at, out turn);
                    PutOn(h, w.Model.Get(part), bone, at, turn);
                }
            if (cloth.HasValue) Drape.Put(m.Name, cloth.Value, Models.Trim, m.Bones, full.Points, full.Skin, h);
            return h;
        }

        /// <summary>
        /// Волосы, хвосты и банты уходят под шлем, а ниже его края плавно возвращаются на своё место. То, что ушло, держится уже за голову:
        /// иначе хвост на бегу пробивал бы шлем изнутри. own — сколько точек принадлежит самому герою. Копия в art/helms.py.
        /// </summary>
        static void Tuck(Model m, Hide h, int own, Shell shell)
        {
            const float grown = 1.16f, wide = 0.134f, deep = 1.12f, middle = 0.01f, temple = 1.735f, soft = 0.13f;
            Vector3 root = new Vector3(0, 1.55f, 0.01f);
            int head = m.Find("Head");
            var hair = new bool[m.Bones.Length];
            for (int i = 0; i < hair.Length; i++) hair[i] = i == head || m.Bones[i].Name.StartsWith("Tail");
            for (int i = 0; i < own; i++)
            {
                BoneWeight s = h.Skin[i];
                float held = (hair[s.boneIndex0] ? s.weight0 : 0) + (hair[s.boneIndex1] ? s.weight1 : 0) + (hair[s.boneIndex2] ? s.weight2 : 0) + (hair[s.boneIndex3] ? s.weight3 : 0);
                if (held <= 0.5f) continue;
                Vector3 p = root + (h.Points[i] - root) * (1 / grown);
                float rim = Mathf.Lerp(shell.Back, shell.Front, Mathf.SmoothStep(0, 1, (p.z + 0.03f) / 0.1f)), under = Mathf.SmoothStep(0, 1, (p.y - rim + soft) / soft);
                if (under <= 0) continue;
                float up = Mathf.Clamp01((p.y - temple) / (shell.Top - temple)), r = wide * Mathf.Sqrt(Mathf.Max(0.02f, 1 - up * up)), x = p.x / r, z = (p.z - middle) / (r * deep), far = Mathf.Sqrt(x * x + z * z);
                float k = far > 1 ? 1 + (1 / far - 1) * under : 1;
                h.Points[i] = root + (new Vector3(p.x * k, Mathf.Min(p.y, shell.Top), middle + (p.z - middle) * k) - root) * grown;
                if (under > 0.5f && s.boneIndex0 != head) h.Skin[i] = new BoneWeight { boneIndex0 = head, weight0 = 1 };
            }
        }

        /// <summary>Ткань помечена четвёртым каналом цвета: 254 — главный цвет, 253 — отделка. Так одна модель одевает жителей всех земель.</summary>
        static Hide Dye(Hide h, Color[] dyes, int from = 0)
        {
            if (dyes == null) return h;
            for (int i = from; i < h.Colors.Length; i++)
            {
                Color32 c = h.Colors[i];
                if (c.a != 254 && c.a != 253) continue;
                Color d = dyes[254 - c.a];
                const float cloth = 220; // светлота ткани в самой модели
                h.Colors[i] = new Color32((byte)Mathf.Min(255, d.r * c.r * 255 / cloth), (byte)Mathf.Min(255, d.g * c.r * 255 / cloth), (byte)Mathf.Min(255, d.b * c.r * 255 / cloth), 255);
            }
            return h;
        }

        /// <summary>Та же сетка без треугольников на потерянных костях.</summary>
        public static Hide Without(Hide h, bool[] lost) { return Pick(h, i => !lost[h.Skin[i].boneIndex0]); }

        /// <summary>Тот же боец с пустыми руками: всё, что торчит из кисти дальше пальцев, убрано.</summary>
        public static Hide Unarmed(Model m, Hide h)
        {
            const float fingers = 0.27f;
            int right = m.Find("Wrist.R"), left = m.Find("Wrist.L"), limb = m.Find("LimbU");
            return Pick(h, i =>
            {
                int b = h.Skin[i].boneIndex0;
                if (limb >= 0 && b >= limb && b < limb + 3) return false; // плечи лука и тетива
                if (b == m.Holds[0] || b == m.Holds[1]) return false; // то, что бросают
                return b != right && b != left || h.Skin[i].weight0 < 0.9f || (h.Points[i] - m.At[b]).sqrMagnitude < fingers * fingers;
            });
        }

        static Hide Pick(Hide h, Func<int, bool> keep)
        {
            var map = new int[h.Points.Length];
            var from = new List<int>();
            for (int i = 0; i < map.Length; i++) { map[i] = -1; if (keep(i)) { map[i] = from.Count; from.Add(i); } }
            var tris = new List<int>();
            for (int i = 0; i < h.Triangles.Length; i += 3)
            {
                int a = map[h.Triangles[i]], b = map[h.Triangles[i + 1]], c = map[h.Triangles[i + 2]];
                if (a >= 0 && b >= 0 && c >= 0) { tris.Add(a); tris.Add(b); tris.Add(c); }
            }
            var o = new Hide { Points = new Vector3[from.Count], Skin = new BoneWeight[from.Count], Triangles = tris.ToArray() };
            if (h.Normals != null) { o.Normals = new Vector3[from.Count]; o.Colors = new Color32[from.Count]; }
            if (h.Paint != null) o.Paint = new Vector2[from.Count];
            for (int i = 0; i < from.Count; i++)
            {
                o.Points[i] = h.Points[from[i]];
                o.Skin[i] = h.Skin[from[i]];
                if (h.Normals != null) { o.Normals[i] = h.Normals[from[i]]; o.Colors[i] = h.Colors[from[i]]; }
                if (h.Paint != null && from[i] < h.Paint.Length) o.Paint[i] = h.Paint[from[i]];
            }
            return o;
        }

        /// <summary>Отдельный кусок тела на одной кости. Середина куска в начале координат, оси как у кости, at — где середина стоит в осях кости, wide — насколько кусок велик.</summary>
        public static Mesh Piece(Model m, int bone, out Vector3 at, out float wide)
        {
            Hide all = Dress(m, Part.Light, m.Bare.Worn, null), h = Pick(all, i => all.Skin[i].boneIndex0 == bone);
            Quaternion back = Quaternion.Inverse(m.Turn[bone]);
            Vector3 low = Vector3.one * 99, high = Vector3.one * -99;
            for (int i = 0; i < h.Points.Length; i++)
            {
                Vector3 p = back * (h.Points[i] - m.At[bone]);
                low = Vector3.Min(low, p); high = Vector3.Max(high, p);
                h.Points[i] = p;
                h.Normals[i] = back * h.Normals[i];
            }
            at = (low + high) * 0.5f;
            Vector3 size = high - low;
            wide = Mathf.Min(size.x, Mathf.Min(size.y, size.z)) * 0.5f;
            for (int i = 0; i < h.Points.Length; i++) h.Points[i] -= at;
            var mesh = new Mesh { name = m.Name + " piece", vertices = h.Points, normals = h.Normals, colors32 = h.Colors };
            if (h.Paint != null) mesh.uv = h.Paint;
            mesh.triangles = h.Triangles;
            return mesh;
        }

        /// <summary>
        /// Нормали силуэта. В файлах их нет, чтобы не занимать место, а нужны они и светлой черте вокруг заслонённого бойца, и тени:
        /// Unity сдвигает её по нормали, и с пустой нормалью тень пропала бы.
        /// </summary>
        static Vector3[] Swell(Hide h)
        {
            var sum = new Vector3[h.Points.Length];
            var same = new Dictionary<Vector3, int>(h.Points.Length);
            var first = new int[h.Points.Length];
            for (int i = 0; i < first.Length; i++)
            {
                int at;
                if (!same.TryGetValue(h.Points[i], out at)) same[h.Points[i]] = at = i;
                first[i] = at;
            }
            for (int i = 0; i < h.Triangles.Length; i += 3)
            {
                int a = first[h.Triangles[i]], b = first[h.Triangles[i + 1]], c = first[h.Triangles[i + 2]];
                Vector3 n = Vector3.Cross(h.Points[b] - h.Points[a], h.Points[c] - h.Points[a]);
                sum[a] += n; sum[b] += n; sum[c] += n;
            }
            for (int i = 0; i < sum.Length; i++) sum[i] = first[i] < i ? sum[first[i]] : sum[i].sqrMagnitude > 0 ? sum[i].normalized : Vector3.up;
            return sum;
        }

        public static Mesh Sew(Model m, Hide h)
        {
            var binds = new Matrix4x4[m.Bones.Length];
            for (int i = 0; i < binds.Length; i++) binds[i] = Matrix4x4.TRS(m.At[i], m.Turn[i], Vector3.one).inverse;
            var mesh = new Mesh { name = m.Name, vertices = h.Points, boneWeights = h.Skin, bindposes = binds };
            if (h.Normals != null) { mesh.normals = h.Normals; mesh.colors32 = h.Colors; } else mesh.normals = Swell(h);
            if (h.Paint != null)
            {
                Array.Resize(ref h.Paint, h.Points.Length); // надетое пришито следом, рисунка у него нет
                mesh.uv = h.Paint;
            }
            mesh.triangles = h.Triangles;
            mesh.RecalculateBounds();
            return mesh;
        }

        /// <summary>Самая дальняя от запястья точка того, что в руке. Кулак короткий, щит в левой руке широкий: они не считаются.</summary>
        static Vector3 TipOf(Model m, Hide h, string hand)
        {
            int bone = m.Find(hand);
            Vector3 tip = Vector3.zero;
            if (bone < 0) return tip;
            Quaternion back = Quaternion.Inverse(m.Turn[bone]);
            for (int i = 0; i < h.Points.Length; i++)
                if (h.Skin[i].boneIndex0 == bone && h.Skin[i].weight0 > 0.9f)
                {
                    Vector3 p = back * (h.Points[i] - m.At[bone]);
                    if (p.sqrMagnitude > tip.sqrMagnitude) tip = p;
                }
            float far = tip.magnitude, wide = 0;
            if (far < 0.36f) return Vector3.zero;
            Vector3 along = tip * (1 / far);
            for (int i = 0; i < h.Points.Length; i++)
                if (h.Skin[i].boneIndex0 == bone && h.Skin[i].weight0 > 0.9f)
                {
                    Vector3 p = back * (h.Points[i] - m.At[bone]);
                    float up = Vector3.Dot(p, along);
                    if (up > far * 0.3f && up < far * 0.7f) wide = Mathf.Max(wide, (p - along * up).magnitude);
                }
            return hand == "Wrist.L" && wide > far * 0.42f ? Vector3.zero : tip;
        }

        static readonly string[] padded = { "Torso", "Abdomen", "Hips", "UpperLeg.L", "UpperLeg.R", "LowerLeg.L", "LowerLeg.R", "Foot.L", "Foot.R" };

        /// <summary>
        /// Самые близкие к плащу места тела: у туловища по три в ряд, у ног по одному, каждая кость поделена по высоте.
        /// Что в покое висит поверх плаща, как колчан, подушкой не считается.
        /// </summary>
        static Pad[] Pads(Model m, Hide h)
        {
            int first = m.Find("Cape1"), second = m.Find("Cape2"), third = m.Find("Cape3");
            if (first < 0 || second < 0 || third < 0 || m.Find("Chest") < 0 || m.Find("Hips") < 0) return new Pad[0];
            Vector3 a = m.At[first], b = m.At[second], c = m.At[third], d = c + m.Turn[third] * m.Bones[third].Tip;
            const int rows = 3, wide = 3;
            var list = new List<Pad>();
            for (int k = 0; k < padded.Length; k++)
            {
                int bone = m.Find(padded[k]);
                if (bone < 0) continue;
                float low = 99, high = -99;
                for (int i = 0; i < h.Points.Length; i++)
                    if (h.Skin[i].boneIndex0 == bone) { low = Mathf.Min(low, h.Points[i].y); high = Mathf.Max(high, h.Points[i].y); }
                if (high <= low) continue;
                var best = new float[rows * wide];
                var spot = new Vector3[rows * wide];
                for (int n = 0; n < best.Length; n++) best[n] = 99;
                for (int i = 0; i < h.Points.Length; i++)
                {
                    Vector3 p = h.Points[i];
                    if (h.Skin[i].boneIndex0 != bone || p.y > a.y - 0.05f || Mathf.Abs(p.x) > 0.3f) continue;
                    float cloth = p.y > b.y ? Mathf.Lerp(b.z, a.z, (p.y - b.y) / (a.y - b.y)) : p.y > c.y ? Mathf.Lerp(c.z, b.z, (p.y - c.y) / (b.y - c.y)) : Mathf.Lerp(d.z, c.z, (p.y - d.y) / (c.y - d.y));
                    float room = p.z - cloth;
                    if (room < 0) continue;
                    int n = Mathf.Min(rows - 1, (int)((p.y - low) / (high - low) * rows)) * wide + (k > 2 ? 1 : p.x < -0.07f ? 0 : p.x > 0.07f ? 2 : 1);
                    // У краёв плащ загнут вперёд, поэтому бокам нужно больше места
                    float tight = room - Hem(p.x);
                    if (tight < best[n]) { best[n] = tight; spot[n] = p; }
                }
                Quaternion back = Quaternion.Inverse(m.Turn[bone]);
                for (int n = 0; n < best.Length; n++)
                    if (best[n] < 90) list.Add(new Pad { Bone = bone, At = back * (spot[n] - m.At[bone]), Room = Mathf.Min(Hem(spot[n].x), best[n] + Hem(spot[n].x)) });
            }
            return list.ToArray();
        }

        static float Hem(float x) { return 0.03f + 0.13f * Mathf.Pow(Mathf.Abs(x) / 0.29f, 2.2f); }

        /// <summary>Набирает кусочки поверхности равномерно по площади, чтобы лицо и пальцы не получили их больше, чем спина.</summary>
        static Shard[] Shards(Vector3[] points, Color32[] colors, BoneWeight[] skin, int[] triangles, Vector3[] at, Quaternion[] rot)
        {
            const int count = 120;
            var list = new Shard[count];
            float all = 0;
            for (int i = 0; i < triangles.Length; i += 3) all += Vector3.Cross(points[triangles[i + 1]] - points[triangles[i]], points[triangles[i + 2]] - points[triangles[i]]).magnitude;
            float step = all / count, sum = 0;
            int n = 0;
            for (int i = 0; i < triangles.Length && n < count; i += 3)
            {
                Vector3 a = points[triangles[i]], b = points[triangles[i + 1]], c = points[triangles[i + 2]];
                sum += Vector3.Cross(b - a, c - a).magnitude;
                for (; n < count && sum > step * (n + 0.5f); n++)
                {
                    int bone = skin[triangles[i]].boneIndex0;
                    list[n] = new Shard { Bone = bone, At = Quaternion.Inverse(rot[bone]) * ((a + b + c) * (1f / 3) - at[bone]), Color = colors[triangles[i]] };
                }
            }
            for (; n < count; n++) list[n] = list[0];
            return list;
        }

        /// <summary>Где на стоящем герое окажется вещь, повешенная за спину.</summary>
        public static void Hang(Model m, Sling s, out Vector3 at, out Quaternion turn)
        {
            int from = m.Find(s.From);
            at = s.At + s.Turn * (m.At[from] - s.Hold);
            turn = s.Turn * m.Turn[from];
        }

        static void PutOn(Hide on, Hide thing, int bone, Vector3 at, Quaternion turn)
        {
            int n = Join(on, thing);
            for (int i = 0; i < thing.Points.Length; i++)
            {
                on.Points[n + i] = at + turn * thing.Points[i];
                on.Skin[n + i].boneIndex0 = bone;
                on.Skin[n + i].weight0 = 1;
                if (on.Normals != null) on.Normals[n + i] = turn * thing.Normals[i];
            }
        }

        /// <summary>Пришивает вещь, которая уже стоит на герое. bare — сколько точек у самого тела, без вещей.</summary>
        static void Fit(Hide on, Hide thing, string name, Model m, Hide body, int bare)
        {
            bool pair = name.EndsWith("*");
            int one = pair ? m.Find(name.Replace("*", "L")) : m.Find(name), other = pair ? m.Find(name.Replace("*", "R")) : one;
            int n = Join(on, thing), limb = m.Find("LimbU");
            for (int i = 0; i < thing.Points.Length; i++)
            {
                Vector3 p = thing.Points[i];
                on.Points[n + i] = p;
                if (on.Normals != null) on.Normals[n + i] = thing.Normals[i];
                if (name.Length == 0)
                {
                    int near = 0;
                    float best = float.MaxValue;
                    for (int k = 0; k < bare; k++)
                    {
                        Vector3 q = body.Points[k];
                        float x = q.x - p.x, y = q.y - p.y, z = q.z - p.z, far = x * x + y * y + z * z;
                        if (far < best) { best = far; near = k; }
                    }
                    on.Skin[n + i] = body.Skin[near];
                    continue;
                }
                int bone = m.At[one].x > 0 == p.x > 0 ? one : other;
                // Украшения лука гнутся вместе с его плечами
                if (limb > 0 && bone == m.Bones[limb].Parent)
                {
                    float along = Vector3.Dot(p - (m.At[limb] + m.At[limb + 1]) * 0.5f, (m.At[limb] - m.At[limb + 1]).normalized);
                    if (along > 0.11f) bone = limb; else if (along < -0.11f) bone = limb + 1;
                }
                on.Skin[n + i].boneIndex0 = bone;
                on.Skin[n + i].weight0 = 1;
            }
        }

        /// <summary>Освобождает в сетке место под вещь, переносит цвета и треугольники и говорит, с какой точки она начинается.</summary>
        static int Join(Hide on, Hide thing)
        {
            int n = on.Points.Length, t = on.Triangles.Length, all = n + thing.Points.Length;
            Array.Resize(ref on.Points, all);
            Array.Resize(ref on.Skin, all);
            Array.Resize(ref on.Triangles, t + thing.Triangles.Length);
            if (on.Normals != null) { Array.Resize(ref on.Normals, all); Array.Resize(ref on.Colors, all); Array.Copy(thing.Colors, 0, on.Colors, n, thing.Colors.Length); }
            if (on.Paint != null && thing.Paint != null) { Array.Resize(ref on.Paint, all); Array.Copy(thing.Paint, 0, on.Paint, n, thing.Paint.Length); }
            for (int i = 0; i < thing.Triangles.Length; i++) on.Triangles[t + i] = thing.Triangles[i] + n;
            return n;
        }

        static ClipSet ReadClips(string rig)
        {
            var file = Load(rig + ".anim");
            var r = new Reader(file);
            var set = new ClipSet { Bones = new string[r.U8()] };
            for (int i = 0; i < set.Bones.Length; i++) set.Bones[i] = r.Text();
            for (int n = r.U16(); n > 0; n--)
            {
                var c = new Clip { Name = r.Text(), Time = r.F(), Frames = r.U16(), Loop = r.U8() != 0, Stride = r.F(), Hit = r.F() };
                file.Frames(c, set.Bones.Length);
                set.Add(c);
            }
            return set;
        }

        static readonly string[] crowned = { "tree", "pine", "snowpine", "palm", "yew", "willow", "soultree", "gildtree", "deadtree", "charred" };
        static bool Crown(string name)
        {
            if (name.EndsWith("_s")) return false;
            foreach (var c in crowned) if (name.StartsWith(c)) return true;
            return false;
        }

        /// <summary>
        /// Крона над отрядом тает листьями: каждый съёживается в свою середину (EmberLit, _Hole), поэтому у просвета нет ни точек, ни зубцов.
        /// Здесь для каждой точки записано, где середина её листа: x — минус (1 + X * 4096 + Z), y — Y * 256 + очередь листа (0..255), место с шагом 1/128 м.
        /// У ствола, толстых веток и ядер кроны остаётся ноль: они срезаются
        /// </summary>
        static Vector2[] Leafage(Hide h)
        {
            int n = h.Points.Length;
            var up = new int[n];
            var met = new Dictionary<Vector3, int>(n);
            for (int i = 0; i < n; i++)
            {
                int same;
                if (met.TryGetValue(h.Points[i], out same)) up[i] = same;
                else { met[h.Points[i]] = i; up[i] = i; }
            }
            for (int i = 0; i < h.Triangles.Length; i += 3)
            {
                int a = Top(up, h.Triangles[i]);
                for (int k = 1; k < 3; k++)
                {
                    int b = Top(up, h.Triangles[i + k]);
                    if (a < b) up[b] = a;
                    else { up[a] = b; a = b; }
                }
            }
            var low = new Vector3[n];
            var high = new Vector3[n];
            for (int i = 0; i < n; i++)
            {
                int t = Top(up, i);
                Vector3 p = h.Points[i];
                if (t == i) { low[i] = high[i] = p; continue; } // корень всегда первый в своём листе
                low[t] = new Vector3(Mathf.Min(low[t].x, p.x), Mathf.Min(low[t].y, p.y), Mathf.Min(low[t].z, p.z));
                high[t] = new Vector3(Mathf.Max(high[t].x, p.x), Mathf.Max(high[t].y, p.y), Mathf.Max(high[t].z, p.z));
            }
            var code = new Vector2[n];
            for (int i = 0; i < n; i++)
            {
                int t = Top(up, i);
                if ((high[t] - low[t]).magnitude > 1.2f) continue;
                Vector3 mid = (low[t] + high[t]) * 0.5f;
                code[i] = new Vector2(-(1 + Mark(mid.x) * 4096 + Mark(mid.z)), Mark(mid.y) * 256 + (int)(MeshKit.Hash(t * 3 + 17) * 255));
            }
            return code;
        }

        static int Top(int[] up, int i)
        {
            while (up[i] != i) { up[i] = up[up[i]]; i = up[i]; }
            return i;
        }

        static int Mark(float v) { return Mathf.Clamp(Mathf.RoundToInt((v + 16) * 128), 0, 4095); }

        public static StaticModel ReadStatic(string name)
        {
            var file = Load("env/" + name);
            Hide h = file.Read(0);
            var m = new StaticModel { Height = new Reader(file).F(), Points = h.Points, Normals = h.Normals, Colors = h.Colors, Triangles = h.Triangles, Paint = h.Paint };
            if (file.Parts > 1)
            {
                m.Light = file.Read(1);
                m.Shade = file.Read(2);
                if (m.Light.Points.Length == 0) m.Light = null; // скалам и постройкам лёгкая сетка не нужна
            }
            m.Mesh = new Mesh { name = name, vertices = m.Points, normals = m.Normals, colors32 = m.Colors };
            if (m.Paint == null && Crown(name)) m.Paint = Leafage(m);
            if (m.Paint != null) m.Mesh.uv = m.Paint;
            m.Mesh.triangles = m.Triangles;
            m.Mesh.RecalculateBounds();
            return m;
        }
    }
}
