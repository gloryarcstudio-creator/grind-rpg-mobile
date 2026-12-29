using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Все мелкие эффекты одним мешем и одним вызовом отрисовки: пламя, искры, пыль, снег.
    /// Картинки лежат в атласе particles.png 4×4, его рисует art/motes.py. Дым и огонь изнашиваются: рвутся от краёв к середине.
    /// </summary>
    public class Particles
    {
        public const int Glow = 0, Flame = 1, Spark = 2, Puff = 3, Star = 4, Leaf = 5, Ring = 6, Snow = 7, Haze = 8, Streak = 9, Heart = 10, Zed = 11, Chip = 12, Maple = 13, Plus = 14;
        public enum Pose { Camera, Along, Ground }

        struct Bit
        {
            public int Sprite, Cell;
            public Pose Pose;
            public Vector3 At, Speed;
            public float Age, Life, From, To, Turn, Spin, Gravity, Drag, Sway;
            public Color First, Last;
            public bool Add;
        }

        const int Max = 900, Quads = 1400;
        readonly Bit[] bits = new Bit[Max];
        readonly Vector3[] points = new Vector3[Quads * 4];
        readonly Vector2[] uv = new Vector2[Quads * 4];
        readonly Color32[] colors = new Color32[Quads * 4];
        readonly Mesh mesh;
        readonly Camera cam;
        int count, drawn, born;

        public int Count { get { return count; } }

        public Particles(Transform root, Camera cam)
        {
            this.cam = cam;
            var tris = new int[Quads * 6];
            for (int i = 0; i < Quads; i++)
            {
                int v = i * 4, t = i * 6;
                tris[t] = v; tris[t + 1] = v + 2; tris[t + 2] = v + 1; tris[t + 3] = v + 1; tris[t + 4] = v + 2; tris[t + 5] = v + 3;
            }
            mesh = new Mesh { name = "particles" };
            mesh.MarkDynamic();
            mesh.vertices = points;
            mesh.uv = uv;
            mesh.colors32 = colors;
            mesh.triangles = tris;
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 2000);
            Gfx.Make("particles", mesh, Gfx.Particles, root, false);
        }

        /// <summary>first — цвет в начале жизни, last — в конце. add — светится и складывается с фоном.
        /// У Streak в turn лежит, во сколько раз струя длиннее своей ширины.</summary>
        public void Emit(int sprite, Pose pose, Vector3 at, Vector3 speed, float life, float from, float to, Color first, Color last, bool add, float gravity = 0, float drag = 0, float turn = 0, float spin = 0, float sway = 0)
        {
            if (count >= Max) return;
            Bit b;
            b.Sprite = sprite; b.Pose = pose; b.At = at; b.Speed = speed; b.Age = 0; b.Life = life; b.From = from; b.To = to; b.First = first; b.Last = last;
            b.Add = add; b.Gravity = gravity; b.Drag = drag; b.Turn = turn; b.Spin = spin; b.Sway = sway;
            if (sprite == Chip && spin == 0) { b.Turn = life * 50; b.Spin = Mathf.Sin(life * 90) * 9; }
            b.Cell = CellOf(sprite, ++born);
            bits[count++] = b;
        }

        /// <summary>Клетка атласа. У дыма три рисунка, у огня два, они чередуются.</summary>
        static int CellOf(int sprite, int turn)
        {
            if (sprite == Puff) { int k = turn % 3; return k == 0 ? 3 : k == 1 ? 10 : 14; }
            if (sprite == Flame) return turn % 2 == 0 ? 1 : 13;
            if (sprite == Haze) return 15;
            if (sprite == Streak) return Leaf; // струя дождя: сильно вытянутый листок
            return sprite < Heart ? sprite : sprite == Heart ? 8 : sprite == Zed ? 9 : sprite == Maple ? 11 : 12;
        }

        public void Tick(float dt)
        {
            Quaternion look = cam.transform.rotation;
            Vector3 right = look * new Vector3(1, 0, 0), up = look * new Vector3(0, 1, 0), fwd = look * new Vector3(0, 0, 1);
            int n = 0, quads = 0;
            for (int i = 0; i < count; i++)
            {
                Bit b = bits[i];
                b.Age += dt;
                if (b.Age >= b.Life) continue;
                if (b.Drag > 0) b.Speed = b.Speed * Mathf.Exp(-b.Drag * dt);
                b.Speed.y -= b.Gravity * dt;
                b.At = b.At + b.Speed * dt;
                if (b.Sway > 0) b.At.x += Mathf.Sin(b.Age * 2.3f + b.Life * 40) * b.Sway * dt;
                if (b.Gravity > 0 && b.At.y < 0.05f) { b.At.y = 0.05f; b.Speed = new Vector3(b.Speed.x * 0.5f, -b.Speed.y * 0.3f, b.Speed.z * 0.5f); b.Spin *= 0.6f; }
                b.Turn += b.Spin * dt;
                bits[n++] = b;
                if (b.Sprite == Chip) quads = Chunk(quads, ref b, fwd);
                else if (quads < Quads) Quad(quads++, ref b, right, up, fwd);
            }
            count = n;
            for (int i = quads * 4; i < drawn * 4; i++) points[i] = Vector3.zero;
            drawn = quads;
            mesh.vertices = points;
            mesh.uv = uv;
            mesh.colors32 = colors;
        }

        /// <summary>Осколок, который кувыркается на лету: верх у него уже низа и сдвинут, у каждого по-своему. Рисуются три грани, повёрнутые к камере, верхняя светлее боковых.</summary>
        int Chunk(int quad, ref Bit b, Vector3 fwd)
        {
            if (quad + 3 > Quads) return quad;
            float k = b.Age / b.Life, size = Mathf.Lerp(b.From, b.To, k * k * k) * 0.5f, a = Mathf.Min(1, b.Age * 14), odd = Mathf.Sin(b.Life * 731);
            Quaternion q = Quaternion.Euler(b.Turn * 57, b.Life * 2000 + b.Turn * 31, b.Turn * 23);
            Vector3 x = q * new Vector3(size, 0, 0), y = q * new Vector3(0, size * 0.7f, 0), z = q * new Vector3(0, 0, size * 0.86f);
            Vector3 topX = x * (0.42f + 0.22f * odd), topZ = z * (0.5f - 0.24f * odd), top = y + x * (0.42f * odd), low = y * -1f;
            Color c = Color.Lerp(b.First, b.Last, k);
            // У каждой оси рисуется та сторона, что смотрит на камеру
            Vector3 near = Vector3.Dot(x, fwd) > 0 ? x * -1f : x, nearTop = Vector3.Dot(x, fwd) > 0 ? topX * -1f : topX;
            Side(quad, b.At, low + near - z, low + near + z, top + nearTop - topZ, top + nearTop + topZ, near, c, a, b.Add);
            near = Vector3.Dot(z, fwd) > 0 ? z * -1f : z; nearTop = Vector3.Dot(z, fwd) > 0 ? topZ * -1f : topZ;
            Side(quad + 1, b.At, low + near - x, low + near + x, top + nearTop - topX, top + nearTop + topX, near, c, a, b.Add);
            if (Vector3.Dot(y, fwd) > 0) Side(quad + 2, b.At, low - x - z, low + x - z, low - x + z, low + x + z, low, c, a, b.Add);
            else Side(quad + 2, b.At, top - topX - topZ, top + topX - topZ, top - topX + topZ, top + topX + topZ, y, c, a, b.Add);
            return quad + 3;
        }

        void Side(int i, Vector3 at, Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3, Vector3 n, Color c, float a, bool add)
        {
            int o = i * 4;
            points[o] = at + p0; points[o + 1] = at + p1; points[o + 2] = at + p2; points[o + 3] = at + p3;
            uv[o] = uv[o + 1] = uv[o + 2] = uv[o + 3] = new Vector2(0.125f, 0.875f); // середина свечения: сплошной цвет
            float light = 0.72f + 0.5f * Vector3.Dot(n.normalized, new Vector3(0.35f, 0.8f, -0.45f));
            Color32 q = new Color(c.r * light * a, c.g * light * a, c.b * light * a, add ? 0 : a);
            colors[o] = q; colors[o + 1] = q; colors[o + 2] = q; colors[o + 3] = q;
        }

        void Quad(int i, ref Bit b, Vector3 right, Vector3 up, Vector3 fwd)
        {
            float k = b.Age / b.Life, size = Mathf.Lerp(b.From, b.To, k) * 0.5f;
            Vector3 x, y;
            if (b.Pose == Pose.Along)
            {
                float v = b.Speed.magnitude;
                Vector3 d = v > 0.01f ? b.Speed * (1f / v) : up;
                x = Vector3.Cross(fwd, d).normalized * size;
                y = d * (size * (b.Sprite == Streak ? b.Turn : 1f + Mathf.Min(3f, v * 0.22f)));
            }
            else
            {
                if (b.Pose == Pose.Ground) { right = new Vector3(1, 0, 0); up = new Vector3(0, 0, 1); }
                float s = Mathf.Sin(b.Turn) * size, c = Mathf.Cos(b.Turn) * size;
                x = right * c + up * s;
                y = up * c - right * s;
                if (b.Sprite == Maple) x = x * (0.3f + 0.7f * Mathf.Abs(Mathf.Cos(b.Age * 2.7f + b.Life * 40))); // лист кувыркается
            }
            int o = i * 4;
            points[o] = b.At - x - y; points[o + 1] = b.At + x - y; points[o + 2] = b.At - x + y; points[o + 3] = b.At + x + y;
            // В целых частях координат едут поворот картинки и износ, их разбирает шейдер
            float turned = b.Pose == Pose.Along ? 0 : Mathf.Floor(Mathf.Repeat(b.Turn / 6.2832f, 1) * 256) * 2;
            float worn = b.Sprite == Puff || b.Sprite == Flame ? Mathf.Floor(8 + 160 * k * Mathf.Sqrt(k)) * 2 : 0;
            float u0 = (b.Cell & 3) * 0.25f + 0.004f + turned, v0 = 0.754f - (b.Cell >> 2) * 0.25f + worn, u1 = u0 + 0.242f, v1 = v0 + 0.242f;
            uv[o] = new Vector2(u0, v0); uv[o + 1] = new Vector2(u1, v0); uv[o + 2] = new Vector2(u0, v1); uv[o + 3] = new Vector2(u1, v1);
            // Цвет умножен на прозрачность, поэтому свечение и обычное наложение живут в одном материале
            float g = 1 - k, thin = worn > 0 ? k * k : k, a = (b.First.a * (1 - thin) + b.Last.a * thin) * Mathf.Min(1, b.Age * 14); // дым не бледнеет сразу, его рвёт износ
            var tint = new Color((b.First.r * g + b.Last.r * k) * a, (b.First.g * g + b.Last.g * k) * a, (b.First.b * g + b.Last.b * k) * a, b.Add ? 0 : a);
            Color32 q = tint;
            colors[o] = q; colors[o + 1] = q; colors[o + 2] = q; colors[o + 3] = q;
        }
    }
}
