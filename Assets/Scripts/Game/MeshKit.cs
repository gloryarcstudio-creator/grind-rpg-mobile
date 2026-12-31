using System.Collections.Generic;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Собирает низкополигональные модели из простых фигур с цветом в вершинах.</summary>
    public class MeshKit
    {
        readonly List<Vector3> verts = new List<Vector3>();
        readonly List<Vector3> normals = new List<Vector3>();
        readonly List<Color> colors = new List<Color>();
        readonly List<int> tris = new List<int>();
        List<Vector2> paint; // порода и направление волокон, если среди добавленного есть вещи с рисунком
        Vector3 offset = Vector3.zero;
        Quaternion turn = Quaternion.identity;
        float scale = 1f;

        public int VertexCount { get { return verts.Count; } }

        /// <summary>Сдвиг, поворот и масштаб для всех следующих фигур.</summary>
        public MeshKit At(Vector3 position, Quaternion rotation, float size)
        {
            offset = position; turn = rotation; scale = size;
            return this;
        }

        public static Color Hex(int rgb) { return new Color(((rgb >> 16) & 255) / 255f, ((rgb >> 8) & 255) / 255f, (rgb & 255) / 255f, 1f); }
        public static Color Shade(Color c, float k) { return new Color(Mathf.Clamp01(c.r * k), Mathf.Clamp01(c.g * k), Mathf.Clamp01(c.b * k), c.a); }

        public void Tri(Vector3 a, Vector3 b, Vector3 c, Color ca, Color cb, Color cc)
        {
            a = offset + turn * (a * scale); b = offset + turn * (b * scale); c = offset + turn * (c * scale);
            Vector3 n = Vector3.Cross(b - a, c - a).normalized;
            int i = verts.Count;
            verts.Add(a); verts.Add(b); verts.Add(c);
            normals.Add(n); normals.Add(n); normals.Add(n);
            colors.Add(ca); colors.Add(cb); colors.Add(cc);
            tris.Add(i); tris.Add(i + 1); tris.Add(i + 2);
        }

        /// <summary>Добавляет готовую модель окружения с текущим сдвигом, поворотом и масштабом. over — какую долю её цвета заменить на veil.</summary>
        public void Add(Hide m, float shade = 1f, Color veil = default(Color), float over = 0)
        {
            int from = verts.Count;
            const float k = 1f / 255f;
            float s = k * shade * (1 - over);
            veil = new Color(veil.r * over, veil.g * over, veil.b * over, 0);
            for (int i = 0; i < m.Points.Length; i++)
            {
                verts.Add(offset + turn * (m.Points[i] * scale));
                if (m.Normals == null) { normals.Add(Vector3.up); colors.Add(Color.white); continue; } // силуэт для теней
                normals.Add(turn * m.Normals[i]);
                Color32 c = m.Colors[i];
                colors.Add(new Color(c.r * s + veil.r, c.g * s + veil.g, c.b * s + veil.b, c.a * k));
            }
            for (int i = 0; i < m.Triangles.Length; i++) tris.Add(from + m.Triangles[i]);
            if (m.Paint == null || m.Normals == null) return;
            if (paint == null) paint = new List<Vector2>();
            while (paint.Count < from) paint.Add(Vector2.zero);
            Vector2 last = Vector2.zero, code = Vector2.zero;
            for (int i = 0; i < m.Points.Length; i++)
            {
                Vector2 p = i < m.Paint.Length ? m.Paint[i] : Vector2.zero;
                if (p.x != last.x || p.y != last.y) { last = p; code = Turned(p, turn); }
                paint.Add(code);
            }
        }

        /// <summary>
        /// Порода и направление волокон записаны в двух числах, как их пишет art/matter.py и читает EmberMatter: целая часть — порода и единица,
        /// дробная — поворот вокруг вертикали в долях полуоборота, второе число — наклон. У повёрнутой вещи волокна поворачиваются вместе с ней.
        /// </summary>
        public static Vector2 Turned(Vector2 code, Quaternion turn)
        {
            if (code.x < 2 || code.y < 0) return code; // своё или снег: у него волокна лежат по ветру, а не вдоль вещи
            float kind = Mathf.Floor(code.x), az = (code.x - kind - 0.02f) / 0.96f * Mathf.PI, el = ((code.y - 0.01f) / 0.98f - 0.5f) * Mathf.PI, flat = Mathf.Cos(el);
            Vector3 d = turn * new Vector3(Mathf.Cos(az) * flat, Mathf.Sin(el), Mathf.Sin(az) * flat);
            if (d.z < 0) d = d * -1f;
            az = Mathf.Atan2(d.z, d.x) / Mathf.PI;
            flat = Mathf.Sqrt(d.x * d.x + d.z * d.z);
            return new Vector2(kind + 0.02f + 0.96f * Mathf.Clamp(az, 0, 0.9999f), 0.01f + 0.98f * (Mathf.Atan2(d.y, flat) / Mathf.PI + 0.5f));
        }

        /// <summary>
        /// Гладкая поверхность из рядов точек, по cols точек в ряду. ring — ряды замкнуты в кольца.
        /// Крайние ряды смотрят прямо вверх, чтобы свет на них был таким же, как на ровной земле рядом.
        /// </summary>
        public void Sheet(Vector3[] p, int cols, bool ring, bool bothEdges, Color color)
        {
            int rows = p.Length / cols, from = verts.Count, last = ring ? cols : cols - 1;
            for (int j = 0; j < rows; j++)
                for (int i = 0; i < cols; i++)
                {
                    int l = ring ? (i + cols - 1) % cols : Mathf.Max(0, i - 1), r = ring ? (i + 1) % cols : Mathf.Min(cols - 1, i + 1);
                    Vector3 n = Vector3.Cross(p[Mathf.Min(rows - 1, j + 1) * cols + i] - p[Mathf.Max(0, j - 1) * cols + i], p[j * cols + r] - p[j * cols + l]).normalized;
                    if (n.y < 0) n = n * -1f;
                    if (j == rows - 1 || bothEdges && j == 0) n = Vector3.up;
                    verts.Add(p[j * cols + i]); normals.Add(n); colors.Add(color);
                }
            for (int j = 0; j < rows - 1; j++)
                for (int i = 0; i < last; i++)
                {
                    int a = j * cols + i, b = j * cols + (i + 1) % cols, c = a + cols, d = b + cols;
                    bool up = Vector3.Cross(p[b] - p[a], p[d] - p[a]).y > 0;
                    tris.Add(from + a); tris.Add(from + (up ? b : d)); tris.Add(from + (up ? d : b));
                    tris.Add(from + a); tris.Add(from + (up ? d : c)); tris.Add(from + (up ? c : d));
                }
        }

        /// <summary>
        /// Гладкая лента со своим цветом в каждой точке. По lap крайних столбцов с обеих сторон только считается свет:
        /// соседний кусок ленты начинается с тех же точек, и стыка не видно.
        /// </summary>
        public void Sheet(Vector3[] p, int cols, Color[] c, int lap)
        {
            int tint = colors.Count, faces = tris.Count, rows = p.Length / cols, from = verts.Count;
            Sheet(p, cols, false, true, Color.white);
            for (int i = 0; i < c.Length; i++) colors[tint + i] = c[i];
            var kept = new List<int>();
            for (int i = faces; i < tris.Count; i += 3)
            {
                bool inside = true;
                for (int k = 0; k < 3; k++) { int col = (tris[i + k] - from) % cols; if (col < lap || col >= cols - lap) inside = false; }
                if (inside) for (int k = 0; k < 3; k++) kept.Add(tris[i + k]);
            }
            tris.RemoveRange(faces, tris.Count - faces);
            tris.AddRange(kept);
        }

        public void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color low, Color high)
        {
            // a,b — низ, c,d — верх
            Tri(a, b, c, low, low, high);
            Tri(a, c, d, low, high, high);
        }

        public void Box(Vector3 center, Vector3 size, Color color, float taper = 1f) { Box(center, size, color, taper, Quaternion.identity); }

        public void Box(Vector3 center, Vector3 size, Color color, float taper, Quaternion rot)
        {
            Vector3 h = size * 0.5f;
            var p = new Vector3[8];
            for (int i = 0; i < 8; i++)
            {
                bool top = i >= 4;
                float k = top ? taper : 1f;
                float sx = (i & 3) == 0 || (i & 3) == 3 ? -1 : 1, sz = (i & 3) < 2 ? -1 : 1;
                p[i] = center + rot * new Vector3(sx * h.x * k, top ? h.y : -h.y, sz * h.z * k);
            }
            Color low = Shade(color, 0.78f);
            Quad(p[1], p[0], p[4], p[5], low, color); // к камере (-Z)
            Quad(p[3], p[2], p[6], p[7], low, color);
            Quad(p[0], p[3], p[7], p[4], low, color);
            Quad(p[2], p[1], p[5], p[6], low, color);
            Quad(p[5], p[4], p[7], p[6], color, color);
            Quad(p[0], p[1], p[2], p[3], low, low);
        }

        public void Cyl(Vector3 bottom, float r0, float r1, float height, int sides, Color color) { Cyl(bottom, r0, r1, height, sides, color, Quaternion.identity); }

        public void Cyl(Vector3 bottom, float r0, float r1, float height, int sides, Color color, Quaternion rot)
        {
            Color low = Shade(color, 0.74f);
            for (int i = 0; i < sides; i++)
            {
                float a = i * Mathf.PI * 2 / sides, b = (i + 1) * Mathf.PI * 2 / sides;
                Vector3 d0 = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), d1 = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)), up = new Vector3(0, height, 0);
                Vector3 p0 = bottom + rot * (d0 * r0), p1 = bottom + rot * (d1 * r0), q0 = bottom + rot * (d0 * r1 + up), q1 = bottom + rot * (d1 * r1 + up);
                if (r1 > 0.001f) { Quad(p1, p0, q0, q1, low, color); Tri(bottom + rot * up, q1, q0, color, color, color); }
                else Tri(p1, p0, bottom + rot * up, low, low, color);
            }
        }

        static Vector3[] icoVerts;
        static int[] icoTris;

        /// <summary>Округлый «камешек»: икосаэдр с одним делением и небольшим шумом.</summary>
        public void Blob(Vector3 center, Vector3 radius, Color color, float noise = 0f, int seed = 1, float bottomShade = 0.62f)
        {
            if (icoVerts == null) BuildIco();
            var p = new Vector3[icoVerts.Length];
            var c = new Color[icoVerts.Length];
            for (int i = 0; i < p.Length; i++)
            {
                Vector3 v = icoVerts[i];
                float n = 1f;
                if (noise > 0) n += (Hash(i * 31 + seed * 977) - 0.5f) * 2f * noise;
                p[i] = center + new Vector3(v.x * radius.x * n, v.y * radius.y * n, v.z * radius.z * n);
                c[i] = Shade(color, Mathf.Lerp(bottomShade, 1.08f, v.y * 0.5f + 0.5f));
            }
            for (int i = 0; i < icoTris.Length; i += 3)
                Tri(p[icoTris[i]], p[icoTris[i + 1]], p[icoTris[i + 2]], c[icoTris[i]], c[icoTris[i + 1]], c[icoTris[i + 2]]);
        }

        public static float Hash(int n)
        {
            unchecked
            {
                uint x = (uint)n * 747796405u + 2891336453u;
                x = ((x >> 16) ^ x) * 277803737u;
                x = (x >> 15) ^ x;
                return (x & 0xFFFFFF) / 16777216f;
            }
        }

        static void BuildIco()
        {
            float t = 1.618034f;
            var v = new List<Vector3>
            {
                new Vector3(-1, t, 0), new Vector3(1, t, 0), new Vector3(-1, -t, 0), new Vector3(1, -t, 0),
                new Vector3(0, -1, t), new Vector3(0, 1, t), new Vector3(0, -1, -t), new Vector3(0, 1, -t),
                new Vector3(t, 0, -1), new Vector3(t, 0, 1), new Vector3(-t, 0, -1), new Vector3(-t, 0, 1),
            };
            for (int i = 0; i < v.Count; i++) v[i] = v[i].normalized;
            int[] f = { 0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1 };
            var mid = new Dictionary<int, int>();
            var o = new List<int>();
            for (int i = 0; i < f.Length; i += 3)
            {
                int a = f[i], b = f[i + 1], c = f[i + 2];
                int ab = Mid(v, mid, a, b), bc = Mid(v, mid, b, c), ca = Mid(v, mid, c, a);
                o.AddRange(new[] { a, ab, ca, b, bc, ab, c, ca, bc, ab, bc, ca });
            }
            icoVerts = v.ToArray();
            icoTris = o.ToArray();
            // Unity считает лицевыми треугольники по часовой стрелке: проверяем обход
            for (int i = 0; i < icoTris.Length; i += 3)
            {
                Vector3 a = icoVerts[icoTris[i]], b = icoVerts[icoTris[i + 1]], c = icoVerts[icoTris[i + 2]];
                if (Vector3.Dot(Vector3.Cross(b - a, c - a), a) < 0) { int s = icoTris[i + 1]; icoTris[i + 1] = icoTris[i + 2]; icoTris[i + 2] = s; }
            }
        }

        static int Mid(List<Vector3> v, Dictionary<int, int> mid, int a, int b)
        {
            int key = Mathf.Min(a, b) * 1000 + Mathf.Max(a, b), i;
            if (mid.TryGetValue(key, out i)) return i;
            v.Add(((v[a] + v[b]) * 0.5f).normalized);
            mid[key] = v.Count - 1;
            return v.Count - 1;
        }

        /// <summary>Купол из треугольных стёкол: рёбра светлые, середина почти прозрачная. keep — какая доля стёкол цела, низа у купола нет.</summary>
        public void Panes(float keep, int seed)
        {
            if (icoVerts == null) BuildIco();
            Color edge = new Color(1, 1, 1, 0.5f), mid = new Color(1, 1, 1, 0.05f);
            for (int i = 0; i < icoTris.Length; i += 3)
            {
                Vector3 a = icoVerts[icoTris[i]], b = icoVerts[icoTris[i + 1]], c = icoVerts[icoTris[i + 2]], o = (a + b + c) * (1f / 3);
                if (o.y < -0.62f || Hash(i * 13 + seed) > keep) continue;
                a = o + (a - o) * 0.95f; b = o + (b - o) * 0.95f; c = o + (c - o) * 0.95f;
                Tri(a, b, o, edge, edge, mid); Tri(b, c, o, edge, edge, mid); Tri(c, a, o, edge, edge, mid);
            }
        }

        /// <summary>Плоский круг или кольцо на земле. Прозрачность берётся из цвета.</summary>
        public void Ring(float inner, float outer, int sides, Color inColor, Color outColor, float y = 0f)
        {
            for (int i = 0; i < sides; i++)
            {
                float a = i * Mathf.PI * 2 / sides, b = (i + 1) * Mathf.PI * 2 / sides;
                Vector3 d0 = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), d1 = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)), up = new Vector3(0, y, 0);
                Tri(d0 * inner + up, d1 * outer + up, d0 * outer + up, inColor, outColor, outColor);
                if (inner > 0.001f) Tri(d0 * inner + up, d1 * inner + up, d1 * outer + up, inColor, inColor, outColor);
            }
        }

        /// <summary>То же самое, обрезанное по кругу радиуса r вокруг начала координат: так в кольцо портала вставлена картина.</summary>
        public MeshKit Round(float r, int sides)
        {
            var cut = new MeshKit();
            List<Vector3> p = new List<Vector3>(), q = new List<Vector3>();
            List<Color> c = new List<Color>(), d = new List<Color>();
            float near = r * Mathf.Cos(Mathf.PI / sides);
            for (int i = 0; i < tris.Count; i += 3)
            {
                p.Clear(); c.Clear();
                bool inside = true;
                for (int k = 0; k < 3; k++)
                {
                    Vector3 v = verts[tris[i + k]];
                    p.Add(v); c.Add(colors[tris[i + k]]);
                    inside &= v.x * v.x + v.y * v.y < near * near;
                }
                // Срезаем треугольник по очереди каждой стороной многоугольника
                for (int s = 0; s < sides && !inside && p.Count > 0; s++)
                {
                    float a = s * Mathf.PI * 2 / sides, nx = Mathf.Cos(a), ny = Mathf.Sin(a);
                    q.Clear(); d.Clear();
                    for (int k = 0; k < p.Count; k++)
                    {
                        int l = (k + 1) % p.Count;
                        float u = p[k].x * nx + p[k].y * ny - near, w = p[l].x * nx + p[l].y * ny - near;
                        if (u <= 0) { q.Add(p[k]); d.Add(c[k]); }
                        if (u < 0 && w > 0 || u > 0 && w < 0) { q.Add(Vector3.Lerp(p[k], p[l], u / (u - w))); d.Add(Color.Lerp(c[k], c[l], u / (u - w))); }
                    }
                    List<Vector3> pp = p; p = q; q = pp;
                    List<Color> cc = c; c = d; d = cc;
                }
                for (int k = 1; k + 1 < p.Count; k++) cut.Tri(p[0], p[k], p[k + 1], c[0], c[k], c[k + 1]);
            }
            return cut;
        }

        public Mesh Build(string name)
        {
            var m = new Mesh();
            m.name = name;
            if (verts.Count > 65000) m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            m.SetVertices(verts);
            m.SetNormals(normals);
            m.SetColors(colors);
            if (paint != null)
            {
                while (paint.Count < verts.Count) paint.Add(Vector2.zero);
                m.SetUVs(0, paint);
            }
            m.SetTriangles(tris, 0);
            m.RecalculateBounds();
            return m;
        }
    }
}
