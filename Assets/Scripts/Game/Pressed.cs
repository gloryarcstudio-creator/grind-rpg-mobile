using System;
using System.IO;
using System.IO.Compression;
using System.Text;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Ужатый файл модели или клипов. Пишет его art/press.py, правила в обоих файлах должны совпадать.
    /// Место точки записано сдвигом от подсказки соседних треугольников, нормаль отличием от нормали самих треугольников,
    /// цвет и кости отличием от соседней вершины, а повороты костей отличием от прошлого кадра. Поэтому файл впятеро меньше сетки в памяти.
    /// </summary>
    public class Pressed
    {
        const int Bend = 4, Tone = 3, Part = 3, Turn = 4, Back = 16, Fine = 8191;

        /// <summary>Всё, кроме сеток и кадров: имена, скелет, длины клипов.</summary>
        public readonly byte[] Head;
        public readonly int Parts;
        readonly byte[] file;
        readonly bool skinned, packed;
        readonly int[] raw, size, from;

        // Части файла читаются подряд
        byte[] b;
        int o;

        // Места: несколько вершин с разными нормалями или цветом могут стоять в одном
        int[] triangles, place;
        short[] at, fullAt;
        byte[] skin, fullSkin;

        public Pressed(byte[] data, string path)
        {
            if (data == null || data.Length < 12 || Encoding.ASCII.GetString(data, 0, 4) != "EMP1") throw new InvalidOperationException("Не читается файл модели " + path);
            file = data;
            skinned = data[4] == 1;
            packed = data[5] != 0;
            Parts = data[6];
            Head = new byte[BitConverter.ToInt32(data, 7)];
            Buffer.BlockCopy(data, 11, Head, 0, Head.Length);
            raw = new int[Parts]; size = new int[Parts]; from = new int[Parts];
            int p = 11 + Head.Length, start = p + Parts * 8;
            for (int i = 0; i < Parts; i++, p += 8)
            {
                raw[i] = BitConverter.ToInt32(data, p);
                size[i] = BitConverter.ToInt32(data, p + 4);
                from[i] = start;
                start += size[i];
            }
        }

        void Open(int part)
        {
            if (!packed) { b = file; o = from[part]; return; }
            b = new byte[raw[part]];
            o = 0;
            using (var s = new DeflateStream(new MemoryStream(file, from[part], size[part]), CompressionMode.Decompress))
                for (int got = 0, n; got < b.Length; got += n)
                    if ((n = s.Read(b, got, b.Length - got)) <= 0) throw new InvalidOperationException("Файл модели обрывается");
        }

        int I32() { int v = BitConverter.ToInt32(b, o); o += 4; return v; }
        static int Signed(int z) { return (z >> 1) ^ -(z & 1); }

        /// <summary>Сетка номер part: 0 полная, 1 лёгкая, 2 силуэт без нормалей и цвета. Лёгкая берёт места у полной.</summary>
        public Hide Read(int part)
        {
            float scale;
            if (part == 1 && fullAt == null && raw[1] > 16) { Open(0); Places(false, out scale); fullAt = at; fullSkin = skin; }
            Open(part);
            int n = Places(part == 1, out scale);
            if (part == 0) { fullAt = at; fullSkin = skin; }
            var h = new Hide { Points = new Vector3[n], Triangles = triangles };
            for (int i = 0; i < n; i++) { int p = place[i] * 3; h.Points[i] = new Vector3(at[p] * scale, at[p + 1] * scale, at[p + 2] * scale); }
            if (part < 2) { Normals(h, n); Colors(h, n); }
            if (skinned) Skin(h, n);
            if (part < 2 && n > 0 && o + n * 4 <= (packed ? b.Length : from[part] + raw[part])) Paint(h, n);
            return h;
        }

        /// <summary>Развёртка под рисованную текстуру (art/skins.py) или порода и направление волокон у построек и предметов (art/matter.py). Есть только у полной сетки.</summary>
        void Paint(Hide h, int n)
        {
            var c = new int[n * 2];
            h.Paint = new Vector2[n];
            for (int i = 0, next = 0; i < triangles.Length && next < n; i += 3)
                for (int k = 0; k < 3; k++)
                {
                    if (triangles[i + k] != next) continue;
                    int before = Before(i, next);
                    for (int w = 0; w < 2; w++) c[next * 2 + w] = (before < 0 ? 0 : c[before * 2 + w]) + Signed(b[o + w * n + next] << 8 | b[o + (w + 2) * n + next]) & 65535;
                    h.Paint[next] = new Vector2(c[next * 2] * (1f / Fine), 1 - c[next * 2 + 1] * (1f / Fine));
                    next++;
                }
            o += n * 4;
        }

        /// <summary>Вершина того же треугольника, встреченная раньше: от неё считаются цвет и развёртка.</summary>
        int Before(int i, int next)
        {
            int before = -1;
            for (int w = 0; w < 3; w++) if (triangles[i + w] < next && triangles[i + w] > before) before = triangles[i + w];
            return before < 0 ? next - 1 : before;
        }

        int Places(bool light, out float scale)
        {
            int n = I32(), m = I32(), t = I32() * 3;
            scale = BitConverter.ToSingle(b, o); o += 4;
            triangles = new int[t]; place = new int[n]; at = new short[m * 3]; skin = new byte[skinned ? m * 8 : 0];
            for (int i = 0, next = 0; i < t; i++)
            {
                int back = b[o + i] << 8 | b[o + t + i];
                triangles[i] = next - back;
                if (back == 0) next++;
            }
            o += t * 2;
            for (int i = 0, next = 0; i < n; i++)
            {
                int back = b[o + i] << 8 | b[o + n + i];
                place[i] = back > 0 ? next - back : next++;
            }
            o += n * 2;
            if (n == 0) return 0;
            if (light) Borrow(m); else Grow(m);
            return n;
        }

        /// <summary>Места появляются по одному, в том порядке, в каком их встречают треугольники.</summary>
        void Grow(int m)
        {
            var near = new int[m];
            int hi = o, lo = o + m * 3;
            for (int i = 0, next = 0; i < triangles.Length && next < m; i += 3)
                for (int k = 0; k < 3; k++)
                {
                    int v = place[triangles[i + k]];
                    if (v < next) continue;
                    int x = place[triangles[i + (k + 1) % 3]], y = place[triangles[i + (k + 2) % 3]], across = -1;
                    bool one = x < next, two = y < next;
                    if (one && two) across = Across(i, x, y);
                    int close = one ? x : two ? y : Math.Max(0, next - 1);
                    near[v] = close;
                    for (int c = 0; c < 3; c++)
                    {
                        int guess = one && two ? (across >= 0 ? at[x * 3 + c] + at[y * 3 + c] - at[across * 3 + c] : (at[x * 3 + c] + at[y * 3 + c]) >> 1) : v == 0 ? 0 : at[close * 3 + c];
                        int j = c * m + v;
                        at[v * 3 + c] = (short)(guess + Signed(b[hi + j] << 8 | b[lo + j]));
                    }
                    next++;
                }
            o += m * 6;
            if (!skinned) return;
            for (int v = 0; v < m; v++)
            {
                int s = v * 8, from = near[v] * 8, left = 255 / Part;
                for (int c = 0; c < 7; c++)
                {
                    int slot = c < 4 ? c : c + 1;
                    skin[s + slot] = (byte)((v == 0 ? 0 : skin[from + slot]) + Signed(b[o + c * m + v]));
                    if (c > 3) left -= skin[s + slot];
                }
                skin[s + 4] = (byte)left;
            }
            o += m * 7;
        }

        /// <summary>Вершина за ребром x-y: в одном из прошлых треугольников с тем же ребром.</summary>
        int Across(int i, int x, int y)
        {
            for (int j = i - 3, last = Math.Max(0, i - Back * 3); j >= last; j -= 3)
            {
                int p = place[triangles[j]], q = place[triangles[j + 1]], r = place[triangles[j + 2]];
                if ((p == x || q == x || r == x) && (p == y || q == y || r == y)) return p != x && p != y ? p : q != x && q != y ? q : r;
            }
            return -1;
        }

        /// <summary>Точки лёгкой сетки стоят там же, где точки полной. Немногие свои записаны следом.</summary>
        void Borrow(int m)
        {
            int refs = o, own = 0, last = 0;
            o += m * 2;
            int k = I32(), hi = o, lo = o + k * 3, bones = o + k * 6;
            for (int v = 0; v < m; v++)
            {
                int q = b[refs + v] << 8 | b[refs + m + v];
                if (q > 0)
                {
                    last += Signed(q - 1);
                    for (int c = 0; c < 3; c++) at[v * 3 + c] = fullAt[last * 3 + c];
                    if (skinned) Buffer.BlockCopy(fullSkin, last * 8, skin, v * 8, 8);
                    continue;
                }
                for (int c = 0; c < 3; c++) at[v * 3 + c] = (short)(b[hi + c * k + own] << 8 | b[lo + c * k + own]);
                if (skinned) for (int c = 0; c < 8; c++) skin[v * 8 + c] = b[bones + c * k + own];
                own++;
            }
            o = bones + (skinned ? k * 8 : 0);
        }

        void Normals(Hide h, int n)
        {
            var sum = new double[n * 3];
            for (int i = 0; i < triangles.Length; i += 3)
            {
                int p = place[triangles[i]] * 3, q = place[triangles[i + 1]] * 3, r = place[triangles[i + 2]] * 3;
                int ax = at[q] - at[p], ay = at[q + 1] - at[p + 1], az = at[q + 2] - at[p + 2], bx = at[r] - at[p], by = at[r + 1] - at[p + 1], bz = at[r + 2] - at[p + 2];
                int x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx;
                for (int k = 0; k < 3; k++) { int j = triangles[i + k] * 3; sum[j] += x; sum[j + 1] += y; sum[j + 2] += z; }
            }
            h.Normals = new Vector3[n];
            for (int i = 0, j = 0; i < n; i++, j += 3)
            {
                double x = sum[j], y = sum[j + 1], z = sum[j + 2], l = Math.Sqrt(x * x + y * y + z * z);
                if (l == 0) l = 1;
                h.Normals[i] = new Vector3(Lean(x / l, o + i), Lean(y / l, o + n + i), Lean(z / l, o + n * 2 + i));
            }
            o += n * 3;
        }

        float Lean(double along, int j)
        {
            int v = (Signed(b[j]) + (int)Math.Floor(along * (127.0 / Bend) + 0.5)) * Bend;
            return (v > 127 ? 127 : v < -127 ? -127 : v) * (1f / 127f);
        }

        void Colors(Hide h, int n)
        {
            var c = new byte[n * 4];
            for (int i = 0, next = 0; i < triangles.Length && next < n; i += 3)
                for (int k = 0; k < 3; k++)
                {
                    if (triangles[i + k] != next) continue;
                    int before = Before(i, next);
                    for (int w = 0; w < 4; w++) c[next * 4 + w] = (byte)((before < 0 ? 0 : c[before * 4 + w]) + Signed(b[o + w * n + next]));
                    next++;
                }
            o += n * 4;
            h.Colors = new Color32[n];
            for (int i = 0, j = 0; i < n; i++, j += 4)
            {
                byte g = c[j];
                h.Colors[i] = new Color32((byte)((byte)(g + c[j + 1]) * Tone), (byte)(g * Tone), (byte)((byte)(g + c[j + 2]) * Tone), c[j + 3]);
            }
        }

        void Skin(Hide h, int n)
        {
            h.Skin = new BoneWeight[n];
            const float k = Part / 255f;
            for (int i = 0; i < n; i++)
            {
                int s = place[i] * 8;
                h.Skin[i].boneIndex0 = skin[s]; h.Skin[i].boneIndex1 = skin[s + 1]; h.Skin[i].boneIndex2 = skin[s + 2]; h.Skin[i].boneIndex3 = skin[s + 3];
                h.Skin[i].weight0 = skin[s + 4] * k; h.Skin[i].weight1 = skin[s + 5] * k; h.Skin[i].weight2 = skin[s + 6] * k; h.Skin[i].weight3 = skin[s + 7] * k;
            }
        }

        int cursor, half;

        /// <summary>Кадры одного клипа: сдвиги корня и повороты костей. Клипы читаются подряд, первый открывает файл.</summary>
        public void Frames(Clip c, int bones)
        {
            if (b == null) { Open(0); half = raw[0] / 2; }
            int wide = bones * 4;
            c.Roots = new short[c.Frames * 3];
            c.Turns = new short[c.Frames * wide];
            for (int k = 0; k < 3 + wide; k++)
            {
                short v = 0;
                for (int f = 0; f < c.Frames; f++, cursor++)
                {
                    v = (short)(v + Signed(b[o + cursor] << 8 | b[o + half + cursor]));
                    if (k < 3) c.Roots[f * 3 + k] = v; else c.Turns[f * wide + k - 3] = (short)(v * Turn);
                }
            }
        }
    }
}
