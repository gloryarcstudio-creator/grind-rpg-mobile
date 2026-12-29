using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Поляна вокруг помоста. У каждой земли она своя: свой свет, даль, деревья и камни, и герой стоит у себя на родине,
    /// там, где отряд нашёл его в клетке. Поляна собирается, когда её покажут впервые, картина дали лежит в памяти,
    /// только пока на неё смотрят.
    /// </summary>
    public partial class Podium
    {
        class Glade { public Transform Root; public MeshRenderer Sky, Clouds, Far, Haze, Top; }

        /// <summary>Цвет земли от помоста к горизонту.</summary>
        static readonly Color[][] soil =
        {
            new[] { MeshKit.Hex(0x7C8A4E), MeshKit.Hex(0x6E8044), MeshKit.Hex(0x6A7A44), MeshKit.Hex(0xA88E60) },
            new[] { MeshKit.Hex(0x86806E), MeshKit.Hex(0x767A58), MeshKit.Hex(0x7A7A5E), MeshKit.Hex(0x9A9078) },
            new[] { MeshKit.Hex(0xB2C2DA), MeshKit.Hex(0xA2B5D2), MeshKit.Hex(0x93A9CC), MeshKit.Hex(0x9FB4D6) },
            new[] { MeshKit.Hex(0xC29F6A), MeshKit.Hex(0xB48E5C), MeshKit.Hex(0xAD8858), MeshKit.Hex(0xB89868) },
            new[] { MeshKit.Hex(0x7A4F45), MeshKit.Hex(0x5E3A38), MeshKit.Hex(0x4A2A2E), MeshKit.Hex(0x7E4238) },
            new[] { MeshKit.Hex(0x67637A), MeshKit.Hex(0x524E68), MeshKit.Hex(0x403C58), MeshKit.Hex(0x7C7094) }
        };

        /// <summary>Свет поляны. Он близок у всех земель, чтобы герои не меняли своих цветов.</summary>
        static readonly Mood[] lights =
        {
            new Mood { Sun = MeshKit.Hex(0xFFE6C4), Power = 1.01f, Sky = MeshKit.Hex(0x5F6D9A), Side = MeshKit.Hex(0x4D4971), Low = MeshKit.Hex(0x3F374B), Back = MeshKit.Hex(0xE6AE94) },
            new Mood { Sun = MeshKit.Hex(0xFFE8C8), Power = 1.04f, Sky = MeshKit.Hex(0x67749A), Side = MeshKit.Hex(0x575774), Low = MeshKit.Hex(0x49444F), Back = MeshKit.Hex(0xC2B596) },
            new Mood { Sun = MeshKit.Hex(0xFFF0E0), Power = 0.97f, Sky = MeshKit.Hex(0x6A7BA8), Side = MeshKit.Hex(0x566289), Low = MeshKit.Hex(0x4D5678), Back = MeshKit.Hex(0xC8D8EC) },
            new Mood { Sun = MeshKit.Hex(0xFFE4B8), Power = 1.05f, Sky = MeshKit.Hex(0x637395), Side = MeshKit.Hex(0x5E576E), Low = MeshKit.Hex(0x5B4944), Back = MeshKit.Hex(0xE6CB92) },
            new Mood { Sun = MeshKit.Hex(0xFFDCB8), Power = 1.01f, Sky = MeshKit.Hex(0x685C81), Side = MeshKit.Hex(0x5C4460), Low = MeshKit.Hex(0x563337), Back = MeshKit.Hex(0x7E4238) },
            new Mood { Sun = MeshKit.Hex(0xF6E4E0), Power = 0.95f, Sky = MeshKit.Hex(0x636097), Side = MeshKit.Hex(0x4F4474), Low = MeshKit.Hex(0x413756), Back = MeshKit.Hex(0x7C7094) }
        };

        /// <summary>
        /// Что стоит на поляне: имя, место x и z от середины помоста, поворот и размер. Первые шесть держат края кадра
        /// на телефоне и на планшете, потом камни у помоста и мелочь перед ним.
        /// </summary>
        static readonly string[] things =
        {
            "pine0 -3.4 4.6 0 .8,pine1 -5.2 3.2 77 .9,pine1 3.6 4.9 154 1,pine0 5.4 3.4 231 .9,pine1 -7.4 6.2 308 1,pine0 7.6 6.4 25 1,pine0 -1.9 7.6 100 .9,pine1 2.4 8.2 179 1," +
            "rock0 -3.5 2.2 40 .8,rock1 3.7 2.4 200 .8,fern -1.9 -.9 10 1,fern 2.3 -.5 130 1,mushrooms 1.75 -1.1 0 1,bush0 -3 1.6 0 .8,bush1 3.1 1.5 90 .8",
            "tree1 -3.5 4.4 20 .9,crane0 3.5 5 200 .95,tree0 -5.8 3.4 80 .9,tree2 5.8 3.6 40 .9,blocks0 -7.4 5.8 60 1.2,tree1 8 6.4 130 1,tree2 -1.8 8 0 .8," +
            "block0 -3.1 2.1 25 .8,blocks0 3.4 2.2 -30 .8,crystal -2.2 -.4 0 1.1,pebbles1 2 -.9 60 1,crystal 2.55 .5 90 .8,pebbles1 -1.5 -1.5 200 .9,leafbed1 -2.6 -2.2 30 .5",
            "snowpine0 -3.4 4.4 0 .9,snowpine1 3.7 5 90 1,ice0 -5.3 3 40 1,snowpine1 5.7 3.6 200 1,snowpine0 -7.6 6.2 60 1.1,icefan0 7.8 5.6 -20 1.3,snowpine1 -1.9 8 140 .9," +
            "snowrock0 -3.3 2.2 30 .75,ice1 3.3 2.4 100 .7,drift -2.1 -.8 20 .7,drift 2.2 -.9 170 .8,icecrystal 2.5 .5 0 .9,snowman0 -2.35 6.2 190 .9",
            "palm1 -3.5 4.4 0 .95,palm0 3.8 4.8 120 1,sandrock1 -5.6 3.2 40 1.1,column0 5.6 3.8 0 1,cactus0 -7.4 5.6 60 1.2,palm1 8 6.4 80 1.1,column1 2 7.4 30 .9," +
            "cactus1 -3 1.8 20 .8,jars0 3 1.9 -40 .9,drygrass -2 -.9 0 1,drygrass 2.4 -.4 100 1.1,pebbles3 1.6 -1.4 30 1,pots -2.6 .6 200 .8",
            "charred0 -3.4 4.4 10 1,basalt1 3.6 4.8 60 .95,basalt0 -5.5 3.2 30 1,charred1 5.7 3.6 140 .95,basalt1 -7.6 6 0 1.2,obsidian0 7.6 5.8 90 1.6,dskull0 -2 7.8 160 .9," +
            "obsidian0 -3 2 40 .7,obsidian1 3.1 2.1 200 .9,fireflower -2.1 -.7 0 1.2,burntbush 2.4 -.5 60 .9,pebbles4 1.6 -1.4 0 1,pebbles4 -1.6 -1.5 120 1",
            "deadtree1 -3.5 4.4 30 1.05,statue0 3.5 4.9 200 .95,yew0 -5.4 3.2 0 1.1,deadtree0 5.7 3.6 100 1.1,crypt0 -8 6.4 40 1,yew0 7.8 5.8 80 1.2,yew0 -1.9 8 0 1," +
            "grave0 -3 2 -14 .8,grave1 3 2 12 .8,gravelamp -2.35 .5 180 .7,candles 2.2 -.7 0 1,glowshroom -2.1 -1 40 1.1,pebbles5 1.5 -1.5 20 1"
        };

        /// <summary>Свет от неба за спиной: он обводит края героя.</summary>
        static readonly Color[] contours = { MeshKit.Hex(0xFFC49C), MeshKit.Hex(0xFFEBC4), MeshKit.Hex(0xCFE4FF), MeshKit.Hex(0xFFE2AC), MeshKit.Hex(0xFFA066), MeshKit.Hex(0xCDB8FF) };

        readonly Glade[] glades = new Glade[6];
        Material picture;
        /// <summary>В какой земле сейчас отряд: там стоят его тумбы и живут питомцы.</summary>
        public int Here;
        /// <summary>Чья земля вокруг помоста сейчас и чья картина держится в памяти, -1 — ничья.</summary>
        int land, painted = -1;

        /// <summary>Земля, где героя держали в клетке: там его и нашёл отряд.</summary>
        static int HomeOf(string hero)
        {
            int least = 5;
            foreach (var d in Content.Enemies) if (d.Hero == hero) least = Mathf.Min(least, d.Land);
            return least;
        }

        /// <summary>Меняет поляну вокруг помоста. Пока модели этой земли ещё в пути, остаётся лес.</summary>
        void Dwell(int to)
        {
            if (Models.Coming) to = 0;
            if (glades[to] == null) glades[to] = Lay(to);
            if (to != land && glades[land] != null) glades[land].Root.gameObject.SetActive(false);
            land = to;
            glades[to].Root.gameObject.SetActive(true);
            Paint(Afar(to));
            if (lamp != null) Light(lamp, lens);
        }

        /// <summary>Скоро выйдет этот герой: его поляна собирается, пока поле ещё на экране, и праздник начинается без рывка.</summary>
        public void Expect(string hero)
        {
            int to = HomeOf(hero);
            if (Shown && land > 0 || Models.Coming) return; // помост занят, его картину не трогаем
            Raise(to);
            Paint(Afar(to));
        }

        /// <summary>Собирает поляну заранее и прячет.</summary>
        void Raise(int to)
        {
            if (glades[to] != null || Models.Coming) return;
            glades[to] = Lay(to);
            glades[to].Root.gameObject.SetActive(false);
        }

        /// <summary>Картина дали. Одна занимает мегабайт, поэтому прежнюю сразу отпускаем, а последнюю держим: окно откроют снова.</summary>
        void Paint(int far)
        {
            if (painted == far) return;
            if (far >= 0) { if (picture == null) picture = Gfx.Load("EmberFar"); picture.SetTexture("_MainTex", Vista.Hold(far)); }
            if (painted >= 0) Vista.Release(painted);
            painted = far;
        }

        Glade Lay(int of)
        {
            var g = new Glade { Root = new GameObject("Glade").transform };
            g.Root.SetParent(root, false);
            Gfx.Make("ground", Field(soil[of], of), Gfx.Lit, g.Root);
            foreach (string thing in things[of].Split(','))
            {
                string[] p = thing.Split(' ');
                Put(p[0], new Vector3(Num(p[1]), Ground, Num(p[2])), Num(p[3]), Num(p[4]), g.Root);
            }
            Distance(g, Afar(of));
            return g;
        }

        /// <summary>Земля вокруг помоста: у него ровная, дальше в мягких буграх. Пятна разного тона плывут без граней и швов.</summary>
        static Mesh Field(Color[] c, int seed)
        {
            const int sides = 72, lap = 1, cols = sides + 1 + lap * 2, rows = 22;
            var points = new Vector3[cols * rows];
            var tones = new Color[points.Length];
            for (int i = 0; i < rows; i++)
            {
                float r = 0.6f + 23.4f * Mathf.Pow(i / (rows - 1f), 1.9f), swell = Mathf.Clamp01((r - 1.7f) * 0.14f) * Mathf.Clamp01((23 - r) * 0.2f);
                for (int j = 0; j < cols; j++)
                {
                    float a = (j - lap) * Mathf.PI * 2 / sides, x = Mathf.Sin(a) * r, z = Mathf.Cos(a) * r;
                    float patch = Cloudy(x * 0.9f, z * 0.9f, seed) * 0.6f + Cloudy(x * 2.3f, z * 2.3f, seed + 5) * 0.4f;
                    points[i * cols + j] = new Vector3(x, Ground + (Cloudy(x * 0.45f, z * 0.45f, seed + 9) - 0.5f) * 1.1f * swell, z);
                    Color tone = r < 3.2f ? Color.Lerp(c[0], c[1], r / 3.2f) : r < 8 ? Color.Lerp(c[1], c[2], (r - 3.2f) / 4.8f) : Color.Lerp(c[2], c[3], (r - 8) / 6);
                    tones[i * cols + j] = MeshKit.Shade(tone, 0.58f + 0.36f * patch);
                }
            }
            var k = new MeshKit();
            k.Sheet(points, cols, tones, lap);
            return k.Build("podium ground");
        }

        /// <summary>Плавные пятна от 0 до 1.</summary>
        static float Cloudy(float x, float y, int seed)
        {
            int i = Mathf.FloorToInt(x), j = Mathf.FloorToInt(y);
            float u = x - i, v = y - j;
            u = u * u * (3 - 2 * u);
            v = v * v * (3 - 2 * v);
            return Mathf.Lerp(Mathf.Lerp(Spot(i, j, seed), Spot(i + 1, j, seed), u), Mathf.Lerp(Spot(i, j + 1, seed), Spot(i + 1, j + 1, seed), u), v);
        }
        static float Spot(int i, int j, int seed) { return MeshKit.Hash((i + 64) * 131 + (j + 64) * 7 + seed * 977); }

        static float Num(string s) { return float.Parse(s, System.Globalization.CultureInfo.InvariantCulture); }

        /// <summary>Какая картина стоит за этой землёй: у леса своя долина, у остальных та, что видна от хозяина прошлой земли.</summary>
        static int Afar(int land) { return land == 0 ? Vista.Vale : land - 1; }

        /// <summary>Высота горизонта над полом помоста и насколько мельче рисуется даль: на телефоне видно восемь метров в ширину.</summary>
        const float Skyline = 0.55f, FarSize = 0.62f;
        /// <summary>Сдвиг картины вбок: вершина, пирамида или замок выглядывают из-за плеча героя.</summary>
        static readonly float[] shifts = { -3.1f, -1.3f, -0.2f, 1.1f, 0.2f, 0, -1.6f };
        /// <summary>Насколько темнее небо и даль: на светлом небе не видно лучей и надписей.</summary>
        static readonly Color[] dusks = { new Color(0.66f, 0.66f, 0.84f, 1), new Color(0.62f, 0.7f, 0.9f, 1), new Color(0.78f, 0.68f, 0.76f, 1), new Color(1, 0.96f, 1, 1), new Color(0.88f, 0.88f, 1, 1), Color.white, new Color(0.72f, 0.7f, 0.86f, 1) };

        /// <summary>Та же даль, что стоит за хозяевами земель: небо, облака, горы и дымка у горизонта.</summary>
        void Distance(Glade g, int far)
        {
            Mesh sky, clouds, haze;
            Vista.Backdrop(far, out sky, out clouds, out haze);
            if (picture == null) picture = Gfx.Load("EmberFar");
            g.Sky = Hang("sky", sky, Gfx.Flat, 14, -4, g.Root, FarSize);
            g.Clouds = Hang("clouds", clouds, Vista.SkySheet(), 13.8f, -3, g.Root, FarSize);
            g.Far = Hang("far lands", Vista.Panorama(), picture, 13.4f, -2, g.Root, FarSize);
            g.Haze = Hang("haze", haze, Gfx.Flat, 13, -1, g.Root, 1);
            // Кверху темнее: там стоят имя героя и заголовки
            var k = new MeshKit();
            Color none = new Color(0.07f, 0.08f, 0.16f, 0), full = new Color(0.07f, 0.08f, 0.16f, 0.62f);
            k.Quad(new Vector3(-40, 3.4f, 0), new Vector3(40, 3.4f, 0), new Vector3(40, 8.6f, 0), new Vector3(-40, 8.6f, 0), none, full);
            k.Quad(new Vector3(-40, 8.6f, 0), new Vector3(40, 8.6f, 0), new Vector3(40, 40, 0), new Vector3(-40, 40, 0), full, full);
            g.Top = Hang("dusk", k.Build("podium dusk"), Gfx.Flat, 12.9f, 0, g.Root, 1);
        }

        /// <summary>
        /// Ставит горизонт там, где взгляд камеры касается края земли: камера подходит и отходит, а земля не должна обрываться.
        /// dim — насколько вокруг темно, пока герой стоит силуэтом.
        /// </summary>
        void Skyward(Vector3 eye, float dim)
        {
            Glade g = glades[land];
            if (g == null || g.Sky == null) return;
            Vector3 cam = eye - root.position;
            const float wall = 13, edge = 20;
            float line = Mathf.Max(Ground + 0.4f, cam.y + (Ground - cam.y) * (wall - cam.z) / (edge - cam.z));
            g.Sky.transform.localPosition = new Vector3(0, line, wall + 1);
            g.Clouds.transform.localPosition = new Vector3(0, line, wall + 0.8f);
            g.Far.transform.localPosition = new Vector3(shifts[Afar(land)], line + 0.35f, wall + 0.4f);
            g.Haze.transform.localPosition = new Vector3(0, Ground, wall);
            g.Haze.transform.localScale = new Vector3(1, line - Ground, 1);
            Color dusk = dusks[Afar(land)], c = new Color(dusk.r * dim, dusk.g * dim, dusk.b * dim, 1);
            Gfx.Color(g.Sky, c, Color.clear);
            Gfx.Color(g.Clouds, c, Color.clear);
            Gfx.Color(g.Far, c, Color.clear);
            Gfx.Color(g.Haze, c, Color.clear);
        }

        static MeshRenderer Hang(string name, Mesh mesh, Material mat, float z, int order, Transform to, float size)
        {
            MeshRenderer r = Gfx.Make(name, mesh, mat, to, false);
            r.transform.localPosition = new Vector3(0, Skyline, z);
            r.transform.localScale = new Vector3(size, size, 1);
            r.sortingOrder = order;
            return r;
        }
    }
}
