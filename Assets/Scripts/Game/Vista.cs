using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Даль, когда камера опускается: при встрече с боссом и когда открылась новая земля. Камера видит дальше, чем рисует,
    /// и земля обрывалась бы на полпути. Поэтому поперёк взгляда стоит стена воздуха: внизу прозрачная дымка, над ней небо
    /// этого круга, а на горизонте та земля, что лежит впереди: картина Far/farN, её собирает art/far.py. Четыре вызова отрисовки.
    /// </summary>
    public class Vista
    {
        /// <summary>Сколько метров от того, на что смотрит камера, до стены. Дальше рисовать нечего.</summary>
        public const float Behind = 26;
        const float Wide = 46, Foot = 5; // Foot — насколько горы в кольце портала уходят ниже горизонта и тают в дымке
        /// <summary>Картина дали: половина ширины, низ и верх в метрах от горизонта, как в art/far.py. По бокам она продолжается зеркально.</summary>
        const float Half = 14, Low = -1.2f, Top = 5.8f;

        /// <summary>Воздух земель: каменоломня, перевал, пески, гора, погост, то, что за порталом, и родная долина отряда: её видно только с помоста.</summary>
        static readonly Color[] haze = { Hex(0xE8DDBE), Hex(0xDDEBF4), Hex(0xF5E4B8), Hex(0x9A5A48), Hex(0xAA9CB8), Hex(0x6C5C92), Hex(0xE6AE94) };
        static readonly Color[] skies = { Hex(0x9CBAD2), Hex(0x8CB6DA), Hex(0x9DC3D8), Hex(0x4E3040), Hex(0x4C4874), Hex(0x221C44), Hex(0x4E56A0) };
        public const int Vale = 6;
        static readonly float[] rows = { 0, 0.25f, 0.5f, 0.75f, 1 }, dense = { 0, 0.1f, 0.35f, 0.7f, 1 };
        static readonly float[] steps = { -0.4f, 1.5f, 4, 8, 14, 60 };

        readonly MeshRenderer near, sky, high, far;
        readonly Material picture;
        int seen = -1;
        readonly Mesh[] nears = new Mesh[7], heavens = new Mesh[7], puffs = new Mesh[7];
        Mood of;
        Color day; // свет круга относительно обычного дня

        static Color Hex(int rgb) { return MeshKit.Hex(rgb); }
        static Color Clear(Color c, float a) { return new Color(c.r, c.g, c.b, a); }
        Color Lit(Color c) { return new Color(Mathf.Min(1, c.r * day.r), Mathf.Min(1, c.g * day.g), Mathf.Min(1, c.b * day.b), c.a); }

        public Vista(Transform parent)
        {
            Take(Mood.Of(0));
            Fill(0);
            sky = Gfx.Make("sky", heavens[0], Gfx.Flat, parent, false);
            high = Gfx.Make("clouds", puffs[0], SkySheet(), parent, false);
            picture = Gfx.Load("EmberFar");
            far = Gfx.Make("far lands", Panorama(), picture, parent, false);
            near = Gfx.Make("haze", nears[0], Gfx.Flat, parent, false);
            // Сначала небо и облака, потом горы и дымка, а поверх них круги на земле
            sky.sortingOrder = -4;
            high.sortingOrder = -3;
            far.sortingOrder = -2;
            near.sortingOrder = -1;
            Set(false);
        }

        Vista(Mood mood) { Take(mood); }

        /// <summary>Лист под картину дали: середина и по отражению с боков, y = 0 на горизонте.</summary>
        public static Mesh Panorama()
        {
            var wide = new Sheet();
            for (int i = -1; i <= 1; i++) wide.Add(i * 2 * Half - Half, Low, i * 2 * Half + Half, Top, i == 0 ? 0 : 1, 0, i == 0 ? 1 : 0, 1, Color.white, Color.white);
            return wide.Build("far lands");
        }

        /// <summary>Небо, облака и дымка одной земли при обычном дне: из них собрана поляна вокруг помоста.</summary>
        public static void Backdrop(int land, out Mesh sky, out Mesh clouds, out Mesh haze)
        {
            var v = new Vista(Mood.Of(0));
            v.Fill(land);
            sky = v.heavens[land];
            clouds = v.puffs[land];
            haze = v.nears[land];
        }

        static readonly Texture2D[] held = new Texture2D[7];
        static readonly int[] holds = new int[7];
        /// <summary>Картина дали и сколько хозяев на неё смотрят: сцены боссов и помост. Последний отпускает её из памяти.</summary>
        public static Texture2D Hold(int land)
        {
            if (holds[land]++ == 0 || held[land] == null) held[land] = Resources.Load<Texture2D>("Far/far" + land);
            return held[land];
        }
        public static void Release(int land)
        {
            if (--holds[land] > 0 || held[land] == null) return;
            Resources.UnloadAsset(held[land]);
            held[land] = null;
        }

        /// <summary>Картина нового круга для кольца портала: его небо, горы каменоломни и лес с дорогой у их подножия. Середина в начале координат.</summary>
        public static Mesh Glimpse(Mood mood, float radius)
        {
            var v = new Vista(mood);
            Color air = v.Lit(haze[0]), high = v.Lit(skies[0]), grass = v.Lit(Hex(0x7E9A4C)), deep = v.Lit(Hex(0x3E5A34)), road = v.Lit(Hex(0xC9A878));
            var kit = new MeshKit();
            kit.At(new Vector3(0.55f, -0.78f, 0), Quaternion.identity, radius / 5.6f);
            for (int i = 0; i + 1 < steps.Length; i++) Band(kit, steps[i], steps[i + 1], Color.Lerp(air, high, Mathf.Max(0, steps[i] / 14)), Color.Lerp(air, high, Mathf.Min(1, steps[i + 1] / 14)));
            v.Lights(kit, 0);
            v.Puffs(kit);
            v.Quarry(kit, air);
            Band(kit, -1.6f, 0, grass, air);
            Band(kit, -9, -1.6f, deep, grass);
            // Дорога сужается к горизонту
            float[] way = { -9, 0.4f, 2.6f, -4, -0.9f, 1.3f, -2, 0.5f, 0.62f, -0.9f, 0.1f, 0.3f, -0.1f, 0.5f, 0.1f };
            for (int i = 0; i + 3 < way.Length; i += 3)
                kit.Quad(new Vector3(way[i + 1] - way[i + 2], way[i], 0), new Vector3(way[i + 1] + way[i + 2], way[i], 0), new Vector3(way[i + 4] + way[i + 5], way[i + 3], 0), new Vector3(way[i + 4] - way[i + 5], way[i + 3], 0), Color.Lerp(road, air, i / 15f), Color.Lerp(road, air, (i + 3) / 15f));
            for (int i = 0; i < 26; i++)
            {
                // Дальние ели ниже и бледнее ближних, у дороги их нет
                float near = i / 25f, side = i % 2 == 0 ? -1 : 1, x = side * (1.1f + near * 1.7f + MeshKit.Hash(i * 7 + 3) * 4.6f), y = Mathf.Lerp(-0.4f, -4.6f, near * near), h = Mathf.Lerp(0.8f, 3, near);
                Color lit = Color.Lerp(v.Lit(Hex(i % 5 == 1 ? 0xC98A3C : 0x5C8446)), air, 0.35f * (1 - near)), dark = MeshKit.Shade(lit, 0.66f);
                for (int k = 0; k < 3; k++)
                {
                    float w = h * (0.34f - 0.08f * k), low = y + h * 0.26f * k, top = low + h * 0.46f;
                    kit.Tri(new Vector3(x - w, low, 0), new Vector3(x, top, 0), new Vector3(x + w * 0.2f, low, 0), lit, lit, lit);
                    kit.Tri(new Vector3(x + w * 0.2f, low, 0), new Vector3(x, top, 0), new Vector3(x + w, low, 0), dark, dark, dark);
                }
            }
            return kit.Round(radius, 36).Build("glimpse");
        }

        void Set(bool on)
        {
            if (near.gameObject.activeSelf == on) return;
            near.gameObject.SetActive(on);
            sky.gameObject.SetActive(on);
            high.gameObject.SetActive(on);
            far.gameObject.SetActive(on);
        }

        void Take(Mood mood)
        {
            of = mood;
            Mood sun = Mood.Of(0);
            day = new Color(mood.Sun.r * mood.Power / (sun.Sun.r * sun.Power), mood.Sun.g * mood.Power / (sun.Sun.g * sun.Power), mood.Sun.b * mood.Power / (sun.Sun.b * sun.Power), 1);
        }

        void Fill(int land)
        {
            Color air = Lit(haze[land]), high = Lit(skies[land]);
            var kit = new MeshKit();
            for (int i = 0; i + 1 < rows.Length; i++) Band(kit, rows[i], rows[i + 1], Clear(air, dense[i]), Clear(air, dense[i + 1]));
            nears[land] = kit.Build("haze");
            kit = new MeshKit();
            for (int i = 0; i + 1 < steps.Length; i++) Band(kit, steps[i], steps[i + 1], Color.Lerp(air, high, Mathf.Max(0, steps[i] / 14)), Color.Lerp(air, high, Mathf.Min(1, steps[i + 1] / 14)));
            Lights(kit, land);
            heavens[land] = kit.Build("sky");
            puffs[land] = Clouds(land, air).Build("clouds");
        }

        static void Band(MeshKit m, float y0, float y1, Color low, Color high)
        {
            m.Quad(new Vector3(-Wide, y0, 0), new Vector3(Wide, y0, 0), new Vector3(Wide, y1, 0), new Vector3(-Wide, y1, 0), low, high);
        }

        public void Hide() { Set(false); }

        /// <summary>k — насколько камера уже внизу, yaw — куда она смотрит, at — на что смотрит: стена встанет позади. land — какая земля впереди.</summary>
        public void Show(float k, V2 at, float yaw, int land, Mood mood, Camera cam)
        {
            if (of != mood)
            {
                Take(mood);
                for (int i = 0; i < nears.Length; i++)
                {
                    if (nears[i] == null) continue;
                    Object.Destroy(nears[i]);
                    Object.Destroy(heavens[i]);
                    Object.Destroy(puffs[i]);
                    nears[i] = heavens[i] = puffs[i] = null;
                }
            }
            if (nears[land] == null) Fill(land);
            Dress(near, nears[land]);
            Dress(sky, heavens[land]);
            Dress(high, puffs[land]);
            Hang(land);
            Quaternion turn = Quaternion.Euler(0, yaw, 0);
            Vector3 eye = cam.transform.position, way = turn * new Vector3(0, 0, 1);
            // За погостом земля кончается раньше, чем взгляд: стена встаёт перед её краем
            Vector3 wall = Gfx.W(at) + way * (way.z > 0.3f ? Mathf.Min(Behind, (Scenery.End - 3.5f - at.y) / way.z) : Behind);
            float flat = Vector3.Dot(wall - eye, way), edge = Mathf.Max(flat + 6, cam.farClipPlane * 0.94f);
            if (way.z > 0.3f) edge = Mathf.Max(flat + 1, Mathf.Min(edge, (Scenery.End - 0.5f - eye.z) / way.z));
            float line = Mathf.Max(0.4f, eye.y * (1 - flat / edge)); // здесь луч к краю видимой земли проходит сквозь стену
            Stand(near, wall, turn, line);
            Stand(sky, wall + way * 0.4f + new Vector3(0, line, 0), turn, 1);
            Stand(high, wall + way * 0.3f + new Vector3(0, line, 0), turn, 1);
            // Горизонт на высоте глаз, но с высокой камеры между ним и краем земли осталась бы пустая полоса, поэтому картина не отрывается от земли
            Stand(far, wall + way * 0.2f + new Vector3(0, Mathf.Min(eye.y, line + 0.9f), 0), turn, 1);
            var tint = new Color(1, 1, 1, Mathf.Clamp01(k * 4)); // на полпути вниз край земли уже виден
            Gfx.Color(near, tint, Color.clear);
            Gfx.Color(sky, tint, Color.clear);
            Gfx.Color(high, tint, Color.clear);
            Gfx.Color(far, new Color(Mathf.Min(1, day.r), Mathf.Min(1, day.g), Mathf.Min(1, day.b), tint.a), Color.clear);
            Set(true);
        }

        /// <summary>Картина занимает мегабайт, поэтому в памяти только та, что нужна сейчас.</summary>
        void Hang(int land)
        {
            if (seen == land) return;
            int old = seen;
            seen = land;
            picture.SetTexture("_MainTex", Hold(land));
            if (old >= 0) Release(old);
        }

        static void Dress(MeshRenderer r, Mesh m) { var f = r.GetComponent<MeshFilter>(); if (f.sharedMesh != m) f.sharedMesh = m; }

        static void Stand(MeshRenderer r, Vector3 at, Quaternion turn, float tall)
        {
            r.transform.position = at;
            r.transform.rotation = turn;
            r.transform.localScale = new Vector3(1, tall, 1);
        }

        // ---------- Небо ----------
        // Здесь и ниже y = 0 это горизонт, x = 0 середина экрана. На телефоне видно восемь метров в каждую сторону, на планшете двадцать.

        static void Disc(MeshKit m, float x, float y, float r, Color core, Color rim)
        {
            for (int i = 0; i < 20; i++)
            {
                float a = i * Mathf.PI / 10, b = a + Mathf.PI / 10;
                m.Tri(new Vector3(x, y, 0), new Vector3(x + Mathf.Sin(a) * r, y + Mathf.Cos(a) * r, 0), new Vector3(x + Mathf.Sin(b) * r, y + Mathf.Cos(b) * r, 0), core, rim, rim);
            }
        }

        static void Cloud(MeshKit m, float x, float y, float w, Color c)
        {
            // Плоское брюхо и три горба
            Color low = Clear(c, 0);
            for (int i = 0; i < 6; i++)
            {
                float a = i / 6f, b = (i + 1) / 6f;
                float ha = Mathf.Sin(a * Mathf.PI) * (0.75f + 0.25f * Mathf.Cos(a * 14)), hb = Mathf.Sin(b * Mathf.PI) * (0.75f + 0.25f * Mathf.Cos(b * 14));
                m.Quad(new Vector3(x + (a - 0.5f) * w, y, 0), new Vector3(x + (b - 0.5f) * w, y, 0), new Vector3(x + (b - 0.5f) * w, y + hb * w * 0.2f, 0), new Vector3(x + (a - 0.5f) * w, y + ha * w * 0.2f, 0), low, c);
            }
        }

        static bool Gloomy(int land) { return land >= 3 && land != Vale; }

        void Lights(MeshKit m, int land)
        {
            bool dark = Gloomy(land);
            if (of == Mood.Of(1) || of == Mood.Of(3))
                for (int i = 0; i < 70; i++)
                {
                    float x = (MeshKit.Hash(i * 3 + 1) - 0.5f) * 60, y = 1 + MeshKit.Hash(i * 3 + 2) * 14, r = 0.03f + 0.05f * MeshKit.Hash(i * 3 + 3);
                    Color c = new Color(0.9f, 0.95f, 1, 0.35f + 0.5f * MeshKit.Hash(i * 5 + 9));
                    m.Quad(new Vector3(x - r, y, 0), new Vector3(x, y - r, 0), new Vector3(x + r, y, 0), new Vector3(x, y + r, 0), c, c);
                }
            if (of == Mood.Of(1)) Halo(m, land, true);
            else if (of == Mood.Of(2))
            {
                Disc(m, -2.2f, 1.6f, 7.5f, new Color(1, 0.62f, 0.26f, 0.75f), new Color(1, 0.5f, 0.25f, 0));
                Disc(m, -2.2f, 1.6f, 1.9f, new Color(1, 0.93f, 0.7f, 1), new Color(1, 0.8f, 0.45f, 1));
            }
            else if (of == Mood.Of(3)) for (int i = 0; i < 3; i++) Ribbon(m, i);
            else if (dark && land >= 4) Halo(m, land, false);
            else if (land == Vale) Disc(m, -5.2f, 1.2f, 9, new Color(1, 0.8f, 0.52f, 0.85f), new Color(1, 0.6f, 0.42f, 0)); // солнце уже за горой
            else if (!dark)
            {
                Disc(m, -4.2f, 4.4f, 6.5f, new Color(1, 0.97f, 0.82f, 0.8f), new Color(1, 0.95f, 0.8f, 0));
                Disc(m, -4.2f, 4.4f, 0.85f, new Color(1, 1, 0.96f, 1), new Color(1, 0.99f, 0.88f, 1));
            }
        }

        /// <summary>Простые облака для маленькой картины в кольце портала.</summary>
        void Puffs(MeshKit m)
        {
            Color puff = Lit(new Color(1, 1, 1, 0.75f));
            float[] at = { -5.5f, 6.6f, 4.6f, 4.4f, 5.2f, 5.2f, 1.2f, 7.6f, 3.4f };
            for (int i = 0; i < at.Length; i += 3) Cloud(m, at[i], at[i + 1], at[i + 2], puff);
        }

        // Лист sky.png, 1024 на 512: четыре облака, дым и луна. Те же числа в SKY из art/far.py
        static readonly float[] cells = { 0, 0, 512, 192, 512, 0, 512, 192, 0, 192, 512, 160, 0, 352, 512, 160, 512, 192, 240, 320, 768, 208, 240, 240 };
        const int Smoke = 4, MoonCell = 5;

        static void Piece(Sheet s, int cell, float x, float y, float w, bool flip, Color low, Color top)
        {
            int c = cell * 4;
            float h = w * cells[c + 3] / cells[c + 2], u0 = cells[c] / 1024, u1 = (cells[c] + cells[c + 2]) / 1024, v1 = 1 - cells[c + 1] / 512, v0 = 1 - (cells[c + 1] + cells[c + 3]) / 512;
            s.Add(x - w * 0.5f, y, x + w * 0.5f, y + h, flip ? u1 : u0, v0, flip ? u0 : u1, v1, low, top);
        }

        /// <summary>Одно облако с листа шириной в метр, середина внизу: их пускает вокруг себя Башня боссов.</summary>
        public static Mesh Puff(int kind)
        {
            var s = new Sheet();
            Piece(s, kind % Smoke, 0, 0, 1, false, new Color(0.86f, 0.90f, 0.98f, 1), Color.white);
            return s.Build("cloud");
        }

        /// <summary>Лист с облаками. _Tint — их цвет.</summary>
        public static Material SkySheet()
        {
            Material sheet = Gfx.Load("EmberFar");
            sheet.SetTexture("_MainTex", Resources.Load<Texture2D>("Far/sky"));
            return sheet;
        }

        Sheet Clouds(int land, Color air)
        {
            var s = new Sheet();
            bool dark = Gloomy(land), night = of == Mood.Of(1);
            if (night || dark && land >= 4 && of != Mood.Of(2) && of != Mood.Of(3))
            {
                Vector3 at = MoonAt(land, night);
                Color c = MoonColor(land, night);
                Piece(s, MoonCell, at.x, at.y - at.z * 1.06f, at.z * 2.12f, false, c, c);
            }
            Color top = Lit(dark ? Color.Lerp(skies[land], haze[land], 0.8f) : Color.white), low = Color.Lerp(top, air, dark ? 0.35f : 0.5f);
            if (land == 3) { top = Lit(Hex(0x7A4A4C)); low = Lit(Hex(0xD07A4E)); }
            if (land == Vale) { top = Lit(Hex(0xC79AC0)); low = Lit(Hex(0xFFC49C)); }
            top.a = dark ? 0.75f : 0.95f;
            low.a = dark ? 0.6f : 0.85f;
            // x, y, ширина и который из четырёх. В каждой земле ряд начинается с другого облака
            float[] row = { -23, 5.6f, 7, -15.5f, 4.4f, 6, -8.2f, 6.2f, 5.4f, -1.6f, 4.9f, 4.2f, 4.6f, 6.6f, 6, 11.4f, 5, 5.6f, 18, 6.4f, 7, 25, 4.8f, 6 };
            for (int i = 0; i < row.Length / 3; i++) Piece(s, (i + land) % 4, row[i * 3], row[i * 3 + 1] + (MeshKit.Hash(i + land * 11) - 0.5f) * 1.2f, row[i * 3 + 2], (i * 5 + land) % 3 == 0, low, top);
            if (land == 3) Piece(s, Smoke, 4.05f, 3.7f, 3.9f, false, Hex(0xE8743C), Lit(Hex(0x5A3A40)));
            return s;
        }

        /// <summary>Прямоугольники с картинкой: у каждого свои края на листе.</summary>
        class Sheet
        {
            readonly List<Vector3> points = new List<Vector3>();
            readonly List<Vector2> uv = new List<Vector2>();
            readonly List<Color32> colors = new List<Color32>();

            public void Add(float x0, float y0, float x1, float y1, float u0, float v0, float u1, float v1, Color low, Color top)
            {
                points.Add(new Vector3(x0, y0, 0)); points.Add(new Vector3(x0, y1, 0)); points.Add(new Vector3(x1, y1, 0)); points.Add(new Vector3(x1, y0, 0));
                uv.Add(new Vector2(u0, v0)); uv.Add(new Vector2(u0, v1)); uv.Add(new Vector2(u1, v1)); uv.Add(new Vector2(u1, v0));
                colors.Add(low); colors.Add(top); colors.Add(top); colors.Add(low);
            }

            public Mesh Build(string name)
            {
                var tris = new int[points.Count / 4 * 6];
                for (int i = 0, v = 0; i < tris.Length; i += 6, v += 4)
                {
                    tris[i] = v; tris[i + 1] = v + 1; tris[i + 2] = v + 2;
                    tris[i + 3] = v; tris[i + 4] = v + 2; tris[i + 5] = v + 3;
                }
                var m = new Mesh { name = name, vertices = points.ToArray(), uv = uv.ToArray(), colors32 = colors.ToArray(), triangles = tris };
                m.RecalculateBounds();
                return m;
            }
        }

        /// <summary>Где луна и её радиус: x, y, z.</summary>
        static Vector3 MoonAt(int land, bool night) { return night ? new Vector3(-3.6f, 5.2f, 1.1f) : new Vector3(-3.4f, 4.8f, 1.25f); }
        static Color MoonColor(int land, bool night) { return night ? Hex(0xE8F0FF) : land == 4 ? Hex(0xF6EEDA) : Hex(0xCFF2E0); }

        static void Halo(MeshKit m, int land, bool night)
        {
            Vector3 at = MoonAt(land, night);
            Color c = MoonColor(land, night);
            Disc(m, at.x, at.y, at.z * 4, Clear(c, 0.42f), Clear(c, 0));
        }

        /// <summary>Лента сияния: снизу ярче, кверху тает.</summary>
        static void Ribbon(MeshKit m, int n)
        {
            Color low = n == 1 ? new Color(0.62f, 0.45f, 1, 0.55f) : new Color(0.36f, 1, 0.72f, 0.6f), top = Clear(low, 0);
            float height = 4.2f - n * 0.7f, lift = 2.6f + n * 1.7f;
            for (int i = 0; i < 40; i++)
            {
                float a = -20 + i, b = a + 1, ya = lift + Mathf.Sin(a * 0.42f + n * 2.1f) * 0.9f + Mathf.Sin(a * 0.17f + n) * 0.8f, yb = lift + Mathf.Sin(b * 0.42f + n * 2.1f) * 0.9f + Mathf.Sin(b * 0.17f + n) * 0.8f;
                m.Quad(new Vector3(a, ya, 0), new Vector3(b, yb, 0), new Vector3(b, yb + height, 0), new Vector3(a, ya + height, 0), low, top);
                m.Quad(new Vector3(a, ya - 0.5f, 0), new Vector3(b, yb - 0.5f, 0), new Vector3(b, yb, 0), new Vector3(a, ya, 0), top, low);
            }
        }

        // ---------- Горы в кольце портала ----------
        // Там картина с ладонь, ей хватает простых фигур
        /// <summary>Склон от вершины до подножия: у горизонта он того же цвета, что и воздух, ниже тает.</summary>
        static void Flank(MeshKit m, Vector2 top, float left, float right, Color c, Color air)
        {
            Flank(m, top, top, left, right, c, air);
        }

        /// <summary>То же со срезанной вершиной: t0…t1 — верхний край.</summary>
        static void Flank(MeshKit m, Vector2 t0, Vector2 t1, float left, float right, Color c, Color air)
        {
            float k0 = t0.y / (t0.y + Foot), k1 = t1.y / (t1.y + Foot);
            Vector3 a = new Vector3(Mathf.Lerp(t0.x, left, k0), 0, 0), b = new Vector3(Mathf.Lerp(t1.x, right, k1), 0, 0);
            Color mid = Color.Lerp(c, air, 0.45f), low = Clear(air, 0);
            Vector3 p = new Vector3(t0.x, t0.y, 0), q = new Vector3(t1.x, t1.y, 0);
            m.Quad(a, b, q, p, mid, c);
            m.Quad(new Vector3(left, -Foot, 0), new Vector3(right, -Foot, 0), b, a, low, mid);
        }

        /// <summary>Гора из двух склонов, левый на свету.</summary>
        static void Peak(MeshKit m, float x, float w, float h, float lean, Color lit, Color shade, Color air)
        {
            var top = new Vector2(x + lean, h);
            float mid = x + w * 0.22f;
            Flank(m, top, x - w, mid, lit, air);
            Flank(m, top, mid, x + w, shade, air);
        }

        /// <summary>Уступы карьера: плоские ступени одна на другой.</summary>
        static void Mesa(MeshKit m, float x, float w, float h, int levels, Color lit, Color shade, Color air)
        {
            for (int i = 0; i < levels; i++)
            {
                float k = (i + 1f) / levels, top = h * k, half = w * (1 - 0.62f * i / levels), cut = half * 0.86f;
                Color a = Color.Lerp(lit, air, 0.35f * (1 - k)), b = Color.Lerp(shade, air, 0.35f * (1 - k));
                float side = x + cut * 0.35f;
                Flank(m, new Vector2(x - cut, top), new Vector2(side, top), x - half - 1, side + 0.3f, a, air);
                Flank(m, new Vector2(side, top), new Vector2(x + cut, top - 0.12f), side + 0.3f, x + half + 1, b, air);
                m.Quad(new Vector3(x - cut, top - 0.09f, 0), new Vector3(side, top - 0.09f, 0), new Vector3(side, top, 0), new Vector3(x - cut, top, 0), a, MeshKit.Shade(a, 1.16f));
            }
        }

        void Quarry(MeshKit m, Color air)
        {
            Color lit = Lit(Hex(0xD2B78E)), shade = Lit(Hex(0xA08A82)), pale = Lit(Hex(0xC9C0B4)), dim = Lit(Hex(0xB0ACAE));
            Peak(m, -12, 5, 3.4f, 0.4f, pale, dim, air);
            Peak(m, -1.5f, 4.6f, 2.3f, 0.4f, pale, dim, air);
            Peak(m, 13, 6, 3.6f, 0.4f, pale, dim, air);
            Mesa(m, 6.4f, 5.2f, 2.9f, 3, lit, shade, air);
            Mesa(m, -8.6f, 4.4f, 2.1f, 3, lit, shade, air);
        }
    }
}
