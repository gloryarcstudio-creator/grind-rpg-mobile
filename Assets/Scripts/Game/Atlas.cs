using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Снимок всего мира с высоты и облака над тем, чего отряд ещё не видел. Их показывают миникарта и окно карты.
    /// Снимок лежит в Resources/Atlas и снят с самой игры (tools/atlas.js, art/atlas.py). Рядом примета мира, с которого он снят:
    /// если карту в Core/Map.cs поменяли, а снимок нет, мир при запуске рисуется кодом, и карта всё равно не врёт.
    /// </summary>
    public class Atlas
    {
        /// <summary>Точек рисунка на метр и метров в клетке открытого.</summary>
        const int PerUnit = 10, Rough = 2, FogCell = 2;
        public const float X0 = Map.MinX - 4, Y0 = Map.MinY - 4, W = Map.MaxX - Map.MinX + 8, H = Map.MaxY - Map.MinY + 8;
        public static readonly Color FogColor = new Color32(214, 222, 236, 255);
        /// <summary>Крупный снимок разрезан на квадраты такой высоты: в окне карты видно не больше трёх сразу.</summary>
        public const float SheetTall = 60;
        public const int Sheets = 5;

        enum Shape { Ball, Cone, Stone, Palm }

        /// <summary>Мир в каждом круге один и тот же, поэтому рисунок хранится до конца игры.</summary>
        static Texture2D shared;
        /// <summary>Настоящий ли это снимок и сколько метров он накрывает с юга на север.</summary>
        static bool real;
        static float span;
        static readonly Texture2D[] sheets = new Texture2D[Sheets];

        public Texture2D Picture { get { return shared; } }
        readonly World world;
        Color32[] pic;
        readonly bool[] seen;
        readonly int tw, th, fw, fh;

        public Atlas(World world)
        {
            this.world = world;
            tw = (int)W * PerUnit; th = (int)H * PerUnit;
            fw = (int)(W / FogCell); fh = (int)(H / FogCell);
            seen = new bool[fw * fh];
            if (shared == null)
            {
                var note = Resources.Load<TextAsset>("Atlas/stamp");
                real = note != null && Same(System.Text.Encoding.UTF8.GetString(note.bytes), Stamped(world.Map));
                if (real) { shared = Resources.Load<Texture2D>("Atlas/world"); span = SheetTall * Sheets; }
                else { Paint(); span = H; }
            }
            Puffs();
        }

        /// <summary>Какую часть рисунка показать, если в центре точка (x, y), а вокруг wide на high метров.</summary>
        public static Rect Part(float x, float y, float wide, float high) { return new Rect((x - wide / 2 - X0) / W, (y - high / 2 - Y0) / span, wide / W, high / span); }

        /// <summary>Квадрат крупного снимка. Пусто, если снимок устарел и мир нарисован кодом.</summary>
        public static Texture2D Sheet(int i)
        {
            if (!real) return null;
            if (sheets[i] == null) sheets[i] = Resources.Load<Texture2D>("Atlas/world" + i);
            return sheets[i];
        }

        /// <summary>Читает заранее снимок, который карта покажет первым, и облака над ним.</summary>
        public static void Around(float y)
        {
            Sheet(Mathf.Clamp((int)((y - Y0) / SheetTall), 0, Sheets - 1));
            Clouds.Load();
        }

        // ---------- Примета мира ----------
        /// <summary>Несколько чисел, которые меняются, если на карте передвинули, добавили или убрали хоть одну вещь.</summary>
        public static string Stamped(Map map)
        {
            double n = 0, x = 0, y = 0, mix = 0;
            System.Action<V2, int> add = (at, kind) => { n++; x += at.x; y += at.y; mix += (kind + 1) * (at.x * 0.37 + at.y * 0.11); };
            foreach (var p in map.Props) add(p.A, (int)p.Kind);
            foreach (var s in map.Sights) add(s.At, s.Model.Length);
            foreach (var h in map.Hearths) add(h.Pos, 1);
            foreach (var v in map.Vents) add(v, 2);
            var c = System.Globalization.CultureInfo.InvariantCulture;
            return n.ToString("0", c) + " " + x.ToString("0.0", c) + " " + y.ToString("0.0", c) + " " + mix.ToString("0", c);
        }

        /// <summary>На разных телефонах последние знаки дробей чуть расходятся, поэтому числа сравниваются с запасом.</summary>
        static bool Same(string a, string b)
        {
            string[] p = a.Trim().Split(' '), q = b.Split(' ');
            if (p.Length != q.Length) return false;
            for (int i = 0; i < p.Length; i++)
            {
                double u, v;
                var c = System.Globalization.CultureInfo.InvariantCulture;
                if (!double.TryParse(p[i], System.Globalization.NumberStyles.Float, c, out u) || !double.TryParse(q[i], System.Globalization.NumberStyles.Float, c, out v) || System.Math.Abs(u - v) > (i == 0 ? 0 : i == 3 ? 3 : 0.35)) return false;
            }
            return true;
        }

        // ---------- Рисунок ----------
        void Paint()
        {
            pic = new Color32[tw * th];
            Ground();
            foreach (var p in world.Map.Props) if (Long(p)) Wall(p);
            var tall = new System.Collections.Generic.List<Prop>();
            foreach (var p in world.Map.Props) if (!Long(p)) tall.Add(p);
            tall.Sort((a, b) => b.A.y.CompareTo(a.A.y)); // ближние рисуются поверх дальних
            foreach (var v in world.Map.Vents) Stamp(v, v, 0.55f, Shape.Stone, MeshKit.Hex(0xF08A34), v.x);
            foreach (var s in world.Map.Sights) Draw(s);
            foreach (var p in tall) Draw(p);
            shared = new Texture2D(tw, th, TextureFormat.RGBA32, false) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
            shared.SetPixels32(pic);
            shared.Apply(false);
            pic = null;
        }

        void Ground()
        {
            // Цвет земли считается на редкой сетке, между её узлами точки смешиваются
            const int step = PerUnit / Rough;
            int gw = (int)W * Rough + 2, gh = (int)H * Rough + 2;
            var grid = new Color32[gw * gh];
            for (int y = 0; y < gh; y++)
                for (int x = 0; x < gw; x++) grid[y * gw + x] = Scenery.GroundColor(world.Map, X0 + (x - 0.5f) / Rough, Y0 + (y - 0.5f) / Rough);
            for (int y = 0; y < th; y++)
            {
                int row = (y + step / 2 + 1) / step, fy = (y + step / 2 + 1) % step;
                for (int x = 0; x < tw; x++)
                {
                    int col = (x + step / 2 + 1) / step, fx = (x + step / 2 + 1) % step, i = row * gw + col;
                    Color32 a = grid[i], b = grid[i + 1], c = grid[i + gw], d = grid[i + gw + 1];
                    int p = (step - fx) * (step - fy), q = fx * (step - fy), r = (step - fx) * fy, s = fx * fy, n = step * step;
                    pic[y * tw + x] = new Color32((byte)((a.r * p + b.r * q + c.r * r + d.r * s) / n), (byte)((a.g * p + b.g * q + c.g * r + d.g * s) / n), (byte)((a.b * p + b.b * q + c.b * r + d.b * s) / n), 255);
                }
            }
        }

        /// <summary>Крыши посёлков, по землям.</summary>
        static readonly int[] Roofs = { 0xE0B040, 0x6E7C8C, 0xEEF4FA, 0xE8C48C, 0x59525F, 0x6A5276 };

        static bool Long(Prop p) { return p.Kind == PropKind.Fence || p.Kind == PropKind.Wall || p.Kind == PropKind.IceWall || p.Kind == PropKind.SandWall || p.Kind == PropKind.BasaltWall || p.Kind == PropKind.GraveWall || p.Kind == PropKind.Palisade; }

        void Wall(Prop p)
        {
            Color c = MeshKit.Hex(p.Kind == PropKind.Fence ? 0x9A6238 : p.Kind == PropKind.Wall ? 0x8E8698 : p.Kind == PropKind.IceWall ? 0x9CD4F0 : p.Kind == PropKind.SandWall ? 0xB8603E : p.Kind == PropKind.Palisade ? (Map.ZoneOf(p.A) == 4 ? 0x4A4454 : Map.ZoneOf(p.A) == 5 ? 0xC2B490 : Map.ZoneOf(p.A) == 3 ? 0xC8A050 : Map.ZoneOf(p.A) == 1 ? 0x7A6E70 : 0x7E5230) : p.Kind == PropKind.GraveWall ? 0x868A84 : 0x7A6C78);
            Stamp(p.A, p.B, Mathf.Max(0.42f, p.R * 0.8f), Shape.Ball, c, 0);
        }

        void Draw(Prop p)
        {
            float s = p.Scale > 0 ? p.Scale : 1, seed = p.A.x * 1.7f + p.A.y * 0.9f;
            switch (p.Kind)
            {
                case PropKind.Tree: Stamp(p.A, p.A, 1.35f * s, Shape.Ball, MeshKit.Hex(Mathf.Sin(seed * 3) > 0.1f ? 0xE2762C : Mathf.Sin(seed * 5) > 0 ? 0xF0B032 : 0xC8482A), seed); break;
                case PropKind.Pine: Stamp(p.A, p.A, 1.15f * s, Shape.Cone, MeshKit.Hex(0x2F7A5E), seed); break;
                case PropKind.SnowPine: Stamp(p.A, p.A, 1.15f * s, Shape.Cone, MeshKit.Hex(0x7FB4BE), seed); break;
                case PropKind.Bush: Stamp(p.A, p.A, 0.7f * s, Shape.Ball, MeshKit.Hex(0x7C9A3C), seed); break;
                case PropKind.Rock: Stamp(p.A, p.A, Mathf.Max(0.7f, p.R * 1.1f), Shape.Stone, MeshKit.Hex(0x9A96A2), seed); break;
                case PropKind.SnowRock: Stamp(p.A, p.A, Mathf.Max(0.7f, p.R * 1.1f), Shape.Stone, MeshKit.Hex(0xD5DEE8), seed); break;
                case PropKind.SandRock: Stamp(p.A, p.A, Mathf.Max(0.7f, p.R * 1.1f), Shape.Stone, MeshKit.Hex(0xB8604A), seed); break;
                case PropKind.Stump: Stamp(p.A, p.A, 0.45f, Shape.Ball, MeshKit.Hex(0xA5764A), seed); break;
                case PropKind.Shack: Stamp(p.A, p.A, 1.4f, Shape.Cone, MeshKit.Hex(0x7488A0), seed); break;
                case PropKind.Tent: Stamp(p.A, p.A, 1.5f, Shape.Cone, MeshKit.Hex(0xE09A44), seed); break;
                case PropKind.Nomad: Stamp(p.A, p.A, 1.5f, Shape.Cone, MeshKit.Hex(0xD8543C), seed); break;
                case PropKind.Yurt: Stamp(p.A, p.A, 1.4f, Shape.Cone, MeshKit.Hex(0xC2AE92), seed); break;
                case PropKind.Tower: Stamp(p.A, p.A, 1f, Shape.Stone, MeshKit.Hex(0xA06A3A), seed); break;
                case PropKind.Booty: Stamp(p.A, p.A, 0.6f, Shape.Ball, MeshKit.Hex(0xC98A44), seed); break;
                case PropKind.SoulTree: Stamp(p.A, p.A, 1.5f, Shape.Ball, MeshKit.Hex(0x49C6D8), seed); break;
                case PropKind.Spire: Stamp(p.A, p.A, p.R, Shape.Stone, MeshKit.Hex(0xA49CB0), seed); break;
                case PropKind.Brazier: Stamp(p.A, p.A, 0.5f, Shape.Ball, MeshKit.Hex(0xF08A34), seed); break;
                case PropKind.Cart: Stamp(p.A, p.B, 0.7f, Shape.Ball, MeshKit.Hex(0x9A6A3C), seed); break;
                case PropKind.Wayside: if (p.Model.StartsWith("house")) Stamp(p.A, p.B, 1.35f, Shape.Stone, MeshKit.Hex(Roofs[p.Model[5] - '0']), seed); else if (p.Model.StartsWith("shed")) Stamp(p.A, p.B, 0.8f, Shape.Stone, MeshKit.Hex(Roofs[p.Model[4] - '0']), seed); else if (!p.Model.StartsWith("lamp") && p.Model != "signpost0") Stamp(p.A, p.B, Mathf.Clamp(p.R, 0.4f, 0.9f), Shape.Ball, MeshKit.Hex(p.Model == "well0" || p.Model == "obelisk0" || p.Model == "cairn0" ? 0xB4AEB8 : p.Model == "hay0" || p.Model == "wagon0" ? 0xE0B850 : p.Model == "awning0" ? 0xD8543C : 0x9A6A3C), seed); break;
                case PropKind.Palm: Stamp(p.A, p.A, 1.5f * s, Shape.Palm, MeshKit.Hex(0x5FA83E), seed); break;
                case PropKind.Cactus: Stamp(p.A + new V2(0, -0.3f), p.A + new V2(0, 0.7f), 0.32f, Shape.Ball, MeshKit.Hex(0x4E9A56), seed); break;
                case PropKind.Thorn: Stamp(p.A, p.A, 0.6f * s, Shape.Palm, MeshKit.Hex(0x6AA896), seed); break;
                case PropKind.Basalt: Stamp(p.A, p.A, Mathf.Max(0.7f, p.R * 1.05f), Shape.Stone, MeshKit.Hex(0x8A7C8C), seed); break;
                case PropKind.LavaRock: Stamp(p.A, p.A, Mathf.Max(0.7f, p.R * 1.05f), Shape.Stone, MeshKit.Hex(0xC4643A), seed); break;
                case PropKind.Obsidian: Stamp(p.A, p.A, Mathf.Max(0.6f, p.R), Shape.Stone, MeshKit.Hex(0x5C4C7E), seed); break;
                case PropKind.Charred: Stamp(p.A, p.A, 0.75f * s, Shape.Palm, MeshKit.Hex(0x5E5056), seed); break;
                case PropKind.Ribs: case PropKind.Skull: Stamp(p.A, p.A, Mathf.Max(0.6f, p.R * 0.8f), Shape.Ball, MeshKit.Hex(0xE8DCC0), seed); break;
                case PropKind.Forge: Stamp(p.A, p.A, 1.4f, Shape.Cone, MeshKit.Hex(0x8A6248), seed); break;
                case PropKind.Kiln: Stamp(p.A, p.A, 1.2f, Shape.Stone, MeshKit.Hex(0xC06A3C), seed); break;
                case PropKind.Bridge: Stamp(p.A, p.B, 0.3f, Shape.Ball, MeshKit.Hex(0xC0B0A8), seed); break;
                case PropKind.Grave: Stamp(p.A, p.A + new V2(0, 0.3f), 0.38f, Shape.Stone, MeshKit.Hex(0xB4B8AE), seed); break;
                case PropKind.DeadTree: Stamp(p.A, p.A, 0.95f * s, Shape.Palm, MeshKit.Hex(0x6E5E54), seed); break;
                case PropKind.Yew: Stamp(p.A, p.A, 1.2f * s, Shape.Cone, MeshKit.Hex(0x2C5A44), seed); break;
                case PropKind.Crypt: Stamp(p.A, p.A, 1.45f, Shape.Stone, MeshKit.Hex(0x9A9E98), seed); break;
                case PropKind.Pillar: Stamp(p.A, p.A, 0.8f, Shape.Stone, MeshKit.Hex(0xB8604A), seed); break;
                case PropKind.Column: Stamp(p.A, p.A, 0.6f, Shape.Stone, MeshKit.Hex(0xE2C592), seed); break;
            }
        }

        /// <summary>Приметные вещи: статуи, ивы, арки и кости видны на карте издали.</summary>
        void Draw(Sight s)
        {
            double a = s.Turn * System.Math.PI / 180;
            var ahead = new V2((float)System.Math.Sin(a), (float)System.Math.Cos(a)) * s.Scale;
            if (s.Model == "willow0") Stamp(s.At, s.At, 1.3f * s.Scale, Shape.Ball, MeshKit.Hex(0x86A83A), s.At.x);
            else if (s.Model.StartsWith("statue")) Stamp(s.At, s.At, 0.72f, Shape.Stone, MeshKit.Hex(0xC9C6D0), s.At.x);
            else if (s.Model == "root1") Stamp(s.At, s.At, 1.1f * s.Scale, Shape.Ball, MeshKit.Hex(0xE0B080), s.At.x);
            else if (s.Model == "root2") Stamp(s.At, s.At, 1.1f * s.Scale, Shape.Stone, MeshKit.Hex(0xB8604A), s.At.x);
            else if (s.Model == "root3") Stamp(s.At, s.At, 1.3f * s.Scale, Shape.Palm, MeshKit.Hex(0x8E6E56), s.At.x);
            else if (s.Model == "root4") Stamp(s.At, s.At, 0.7f * s.Scale, Shape.Palm, MeshKit.Hex(0x8E6E56), s.At.x);
            else if (s.Model == "root0")
            {
                var side = new V2(ahead.y, -ahead.x) * 2.9f;
                Stamp(s.At - side, s.At + side, 0.42f, Shape.Stone, MeshKit.Hex(0xB8604A), 0);
            }
            else if (s.Model == "arch0") Stamp(s.At - new V2(1.6f, 0), s.At + new V2(1.6f, 0), 0.34f, Shape.Stone, MeshKit.Hex(0xB5AFBC), 0);
            else if (s.Model == "boat0") Stamp(s.At - ahead * 0.8f, s.At + ahead * 0.8f, 0.42f, Shape.Ball, MeshKit.Hex(0x9A6A3C), 0);
            else if (s.Model == "mammoth0") { Stamp(s.At - ahead * 3.2f, s.At, 0.5f, Shape.Ball, MeshKit.Hex(0xE8DCC0), 0); Stamp(s.At, s.At, 0.85f, Shape.Ball, MeshKit.Hex(0xF4EBD6), 0); }
            else if (s.Model.StartsWith("ruin") || s.Model == "chapel0")
            {
                // Стены: отрезки в осях самой постройки
                var side = new V2(ahead.y, -ahead.x);
                Color stone = MeshKit.Hex(0xA4A8A0);
                System.Action<float, float, float, float> wall = (x0, y0, x1, y1) => Stamp(s.At + side * x0 + ahead * y0, s.At + side * x1 + ahead * y1, 0.34f, Shape.Stone, stone, 0);
                if (s.Model == "ruin0") { wall(0, 0, 3.4f, 0); wall(0, 0, 0, 2.6f); }
                else if (s.Model == "ruin1") wall(-2.4f, 0, 2.4f, 0);
                else { wall(-4, 2.8f, 4, 2.8f); wall(-4, -2.8f, -4, 2.8f); wall(-4, -2.8f, 0.4f, -2.8f); wall(2.5f, -2.8f, 4, -2.8f); wall(4, 1.7f, 4, 2.8f); wall(4, -1.7f, 4, -2.8f); }
            }
            else if (s.Model == "wyrm0")
            {
                for (int i = -2; i <= 1; i++) { var rib = new V2(ahead.y, -ahead.x) * (2.1f - Mathf.Abs(i) * 0.2f); Stamp(s.At + ahead * (i * 1.5f) - rib, s.At + ahead * (i * 1.5f) + rib, 0.2f, Shape.Ball, MeshKit.Hex(0xE0D2B4), 0); }
                Stamp(s.At - ahead * 6.4f, s.At + ahead * 4, 0.3f, Shape.Ball, MeshKit.Hex(0xEFE4CC), 0);
                Stamp(s.At + ahead * 5.2f, s.At + ahead * 5.8f, 0.85f, Shape.Ball, MeshKit.Hex(0xF7EEDA), 0);
            }
        }

        /// <summary>Значок с тёмным контуром, светом сверху слева и тенью. a и b — концы, для круглых вещей они совпадают.</summary>
        void Stamp(V2 a, V2 b, float radius, Shape shape, Color fill, float seed)
        {
            float r = radius * PerUnit, ax = (a.x - X0) * PerUnit, ay = (a.y - Y0) * PerUnit, bx = (b.x - X0) * PerUnit, by = (b.y - Y0) * PerUnit, reach = r * 1.5f + 3;
            for (int pass = 0; pass < 2; pass++)
            {
                bool shade = pass == 0;
                float ox = shade ? 2.2f : 0, oy = shade ? -2.2f : 0;
                int x0 = Mathf.Max(0, (int)(Mathf.Min(ax, bx) + ox - reach)), x1 = Mathf.Min(tw - 1, (int)(Mathf.Max(ax, bx) + ox + reach));
                int y0 = Mathf.Max(0, (int)(Mathf.Min(ay, by) + oy - reach)), y1 = Mathf.Min(th - 1, (int)(Mathf.Max(ay, by) + oy + reach));
                float lx = bx - ax, ly = by - ay, len = lx * lx + ly * ly;
                for (int y = y0; y <= y1; y++)
                    for (int x = x0; x <= x1; x++)
                    {
                        float px = x + 0.5f - ox - ax, py = y + 0.5f - oy - ay;
                        float t = len > 0.01f ? Mathf.Clamp01((px * lx + py * ly) / len) : 0, dx = px - lx * t, dy = py - ly * t, d;
                        if (shape == Shape.Cone) d = Mathf.Max(-dy - 0.8f * r, (Mathf.Abs(dx) * 2.15f + dy - 1.35f * r) * 0.42f);
                        else
                        {
                            d = Mathf.Sqrt(dx * dx + dy * dy);
                            if (d > r * 1.2f + 1) continue;
                            float turn = shape == Shape.Ball ? 0 : Mathf.Atan2(dy, dx);
                            d -= shape == Shape.Ball ? r : shape == Shape.Stone ? r * (0.92f + 0.13f * Mathf.Sin(turn * 3 + seed) + 0.06f * Mathf.Sin(turn * 5 + seed * 2)) : r * (0.5f + 0.5f * Mathf.Abs(Mathf.Cos(turn * 2.5f + seed)));
                        }
                        float cover = Mathf.Clamp01(0.5f - d);
                        if (cover <= 0) continue;
                        int i = y * tw + x;
                        if (shade) { pic[i] = Color32.Lerp(pic[i], new Color32(24, 30, 46, 255), cover * 0.34f); continue; }
                        float rim = Mathf.Clamp01(d + 1.9f), light = (0.98f + 0.26f * Mathf.Clamp((dy - dx) / Mathf.Max(1, r), -1, 1)) * (1 - 0.58f * rim);
                        pic[i] = Color32.Lerp(pic[i], new Color32(Byte(fill.r * light), Byte(fill.g * light), Byte(fill.b * light), 255), cover);
                    }
            }
        }

        static byte Byte(float v) { return (byte)Mathf.Clamp(v * 255, 0, 255); }

        // ---------- Облака ----------
        /// <summary>Клуб облака: стоит на своём месте, у края открытого мельчает, над открытым тает.</summary>
        public struct Puff { public V2 At; public float Size, Now, Goal; public int Kind; public Color32 Tint, Low; }

        /// <summary>Клубы лежат с севера на юг: ближний закрывает низ дальнего. Ряды изогнуты волной, чтобы гряды не шли по линейке.</summary>
        public const float RowStep = 4.6f, ColStep = 5.1f, PuffSize = 11.8f, Biggest = PuffSize * 1.42f;
        public Puff[] Sky { get; private set; }
        /// <summary>Растёт, пока облака двигаются: тогда карту пора перерисовать.</summary>
        public int SkyTurn { get; private set; }
        bool moving;

        void Puffs()
        {
            int cols = Mathf.CeilToInt(W / ColStep) + 2, rows = Mathf.CeilToInt(H / RowStep) + 3;
            Sky = new Puff[cols * rows];
            for (int i = 0; i < Sky.Length; i++)
            {
                int row = i / cols, col = i % cols;
                float a = MeshKit.Hash(i + 11), b = MeshKit.Hash(i + 3907), c = MeshKit.Hash(i + 7411);
                float wave = 1.6f * Mathf.Sin(col * 1.1f + row * 2.4f) + 0.9f * Mathf.Sin(col * 0.45f - row * 1.7f);
                Sky[i] = new Puff
                {
                    At = new V2(X0 + (col - 0.5f + (row % 2) * 0.5f + (a - 0.5f) * 0.45f) * ColStep, Y0 + H + (1 - row + (b - 0.5f) * 0.3f) * RowStep + wave),
                    Size = PuffSize * (0.84f + 0.56f * c * c), Now = 1, Goal = 1, Kind = (int)(a * 97 + b * 53) % Clouds.Kinds
                };
                Sky[i].Tint = Haze(Hazes, Sky[i].At.y);
                Sky[i].Low = Haze(Shades, Sky[i].At.y);
            }
            System.Array.Sort(Sky, (p, q) => q.At.y.CompareTo(p.At.y));
        }

        /// <summary>Облака окрашены в тон земли под ними, по землям: сверху свет, снизу тень. По цвету видно, где кончается одна земля и начинается другая.</summary>
        static readonly Color[] Hazes = { new Color(1, 0.99f, 0.95f), new Color(0.93f, 0.91f, 0.98f), new Color(0.93f, 0.98f, 1), new Color(1, 0.92f, 0.78f), new Color(0.9f, 0.74f, 0.7f), new Color(0.74f, 0.78f, 0.9f) },
            Shades = { new Color(0.84f, 0.93f, 0.95f), new Color(0.8f, 0.78f, 0.9f), new Color(0.76f, 0.88f, 1), new Color(0.95f, 0.76f, 0.64f), new Color(0.68f, 0.48f, 0.52f), new Color(0.52f, 0.52f, 0.74f) };

        static Color32 Haze(Color[] tones, float y)
        {
            // Края земель смешаны полосой в 18 м
            float r = 0, g = 0, b = 0;
            for (int i = -3; i <= 3; i++)
            {
                Color c = tones[Mathf.Clamp(Map.ZoneOf(new V2(0, y + i * 3)), 0, tones.Length - 1)];
                r += c.r / 7; g += c.g / 7; b += c.b / 7;
            }
            return new Color(r, g, b, 1);
        }

        /// <summary>Куда теперь стремится каждый клуб. Зовётся только когда открылось что-то новое.</summary>
        void Clear()
        {
            const int far = 3;
            for (int i = 0; i < Sky.Length; i++)
            {
                if (Sky[i].Goal <= 0) continue;
                V2 at = Sky[i].At;
                int cx = Mathf.FloorToInt((at.x - X0) / FogCell), cy = Mathf.FloorToInt((at.y - Y0) / FogCell);
                float near = 99;
                for (int y = Mathf.Max(0, cy - far); y <= Mathf.Min(fh - 1, cy + far); y++)
                    for (int x = Mathf.Max(0, cx - far); x <= Mathf.Min(fw - 1, cx + far); x++)
                        if (seen[y * fw + x]) near = Mathf.Min(near, V2.Dist(Mid(y * fw + x), at));
                float goal = near < 1.7f ? 0 : Mathf.Clamp01((near + 0.5f) / 5.2f);
                if (goal < Sky[i].Goal) { Sky[i].Goal = goal; moving = true; }
            }
        }

        /// <summary>Облака расходятся не сразу. at once: без движения, при загрузке.</summary>
        public void Drift(float dt, bool atOnce = false)
        {
            if (!moving) return;
            moving = false;
            for (int i = 0; i < Sky.Length; i++)
            {
                if (Sky[i].Now <= Sky[i].Goal) continue;
                Sky[i].Now = atOnce ? Sky[i].Goal : Mathf.Max(Sky[i].Goal, Sky[i].Now - dt * 1.5f);
                moving |= Sky[i].Now > Sky[i].Goal;
            }
            SkyTurn++;
        }

        bool Reveal(V2 at, float radius)
        {
            bool any = false;
            int cx = (int)((at.x - X0) / FogCell), cy = (int)((at.y - Y0) / FogCell), n = Mathf.CeilToInt(radius / FogCell);
            for (int y = Mathf.Max(0, cy - n); y <= Mathf.Min(fh - 1, cy + n); y++)
                for (int x = Mathf.Max(0, cx - n); x <= Mathf.Min(fw - 1, cx + n); x++)
                {
                    int i = y * fw + x;
                    if (seen[i] || (x - cx) * (x - cx) + (y - cy) * (y - cy) > radius * radius / (FogCell * FogCell)) continue;
                    Open(i);
                    any = true;
                }
            return any;
        }

        /// <summary>Отряд видит вокруг себя.</summary>
        public void Look(V2 at) { if (Reveal(at, 9)) Clear(); }

        /// <summary>Горящие очаги открывают карту вокруг.</summary>
        public void RevealAll()
        {
            bool any = false;
            for (int i = 0; i < world.Lit.Length; i++) if (world.Lit[i]) any |= Reveal(world.Map.Hearths[i].Pos, 15);
            any |= Reveal(world.Pos, 9);
            if (any) Clear();
        }

        public bool Seen(V2 p)
        {
            int x = (int)((p.x - X0) / FogCell), y = (int)((p.y - Y0) / FogCell);
            return x >= 0 && y >= 0 && x < fw && y < fh && seen[y * fw + x];
        }

        /// <summary>Горит ли в локации хоть один очаг: он показывает её сундуки и хранителей.</summary>
        public bool HearthIn(int zone)
        {
            for (int i = 0; i < world.Lit.Length; i++) if (world.Lit[i] && Map.ZoneOf(world.Map.Hearths[i].Pos) == zone) return true;
            return false;
        }

        /// <summary>Какая доля локации уже открыта, от 0 до 1.</summary>
        public float Known(int zone)
        {
            int all = 0, open = 0;
            for (int i = 0; i < seen.Length; i++)
            {
                V2 p = Mid(i);
                if (!Inside(p) || Map.ZoneOf(p) != zone) continue;
                all++;
                if (seen[i]) open++;
            }
            return all > 0 ? open / (float)all : 0;
        }

        V2 Mid(int i) { return new V2(X0 + (i % fw + 0.5f) * FogCell, Y0 + (i / fw + 0.5f) * FogCell); }

        /// <summary>За краем мира открывать нечего: в долю открытого он не входит.</summary>
        static bool Inside(V2 p) { return Map.Inside(p); }

        void Open(int i) { seen[i] = true; packed = null; }

        /// <summary>Последняя запись, пока не открылось ничего нового.</summary>
        string packed;

        public string Save()
        {
            if (packed != null) return packed;
            var bytes = new byte[(seen.Length + 7) / 8];
            for (int i = 0; i < seen.Length; i++) if (seen[i]) bytes[i / 8] |= (byte)(1 << (i % 8));
            return packed = System.Convert.ToBase64String(bytes);
        }

        public void Load(string data)
        {
            if (!string.IsNullOrEmpty(data))
            {
                byte[] bytes;
                try { bytes = System.Convert.FromBase64String(data); } catch (System.FormatException) { bytes = new byte[0]; }
                // Карта выросла только вверх, поэтому открытое в старых версиях остаётся на своих местах
                if (bytes.Length <= (seen.Length + 7) / 8)
                    for (int i = 0; i < seen.Length && i / 8 < bytes.Length; i++)
                        if ((bytes[i / 8] & (1 << (i % 8))) != 0) Open(i);
            }
            RevealAll();
            Clear();
            Drift(0, true);
        }
    }
}
