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
            new[] { MeshKit.Hex(0x7C8A4E), MeshKit.Hex(0x66763F), MeshKit.Hex(0x3C4A34), MeshKit.Hex(0x23283E) },
            new[] { MeshKit.Hex(0x86806E), MeshKit.Hex(0x767A58), MeshKit.Hex(0x7A7A5E), MeshKit.Hex(0x9A9078) },
            new[] { MeshKit.Hex(0xB2C2DA), MeshKit.Hex(0xA2B5D2), MeshKit.Hex(0x93A9CC), MeshKit.Hex(0x9FB4D6) },
            new[] { MeshKit.Hex(0xC29F6A), MeshKit.Hex(0xB48E5C), MeshKit.Hex(0xAD8858), MeshKit.Hex(0xB89868) },
            new[] { MeshKit.Hex(0x7A4F45), MeshKit.Hex(0x5E3A38), MeshKit.Hex(0x4A2A2E), MeshKit.Hex(0x7E4238) },
            new[] { MeshKit.Hex(0x67637A), MeshKit.Hex(0x524E68), MeshKit.Hex(0x403C58), MeshKit.Hex(0x7C7094) }
        };

        /// <summary>Свет поляны. Он близок у всех земель, чтобы герои не меняли своих цветов.</summary>
        static readonly Mood[] lights =
        {
            new Mood { Sun = MeshKit.Hex(0xFFE6C4), Power = 0.92f, Sky = MeshKit.Hex(0x6F7FB4), Side = MeshKit.Hex(0x5A5684), Low = MeshKit.Hex(0x4A4058), Back = MeshKit.Hex(0x1A2038) },
            new Mood { Sun = MeshKit.Hex(0xFFE8C8), Power = 0.95f, Sky = MeshKit.Hex(0x7888B4), Side = MeshKit.Hex(0x666688), Low = MeshKit.Hex(0x56505C), Back = MeshKit.Hex(0xC2B596) },
            new Mood { Sun = MeshKit.Hex(0xFFF0E0), Power = 0.88f, Sky = MeshKit.Hex(0x7C90C4), Side = MeshKit.Hex(0x6472A0), Low = MeshKit.Hex(0x5A648C), Back = MeshKit.Hex(0xC8D8EC) },
            new Mood { Sun = MeshKit.Hex(0xFFE4B8), Power = 0.96f, Sky = MeshKit.Hex(0x7486AE), Side = MeshKit.Hex(0x6E6680), Low = MeshKit.Hex(0x6A5650), Back = MeshKit.Hex(0xE6CB92) },
            new Mood { Sun = MeshKit.Hex(0xFFDCB8), Power = 0.92f, Sky = MeshKit.Hex(0x7A6C96), Side = MeshKit.Hex(0x6C5070), Low = MeshKit.Hex(0x643C40), Back = MeshKit.Hex(0x7E4238) },
            new Mood { Sun = MeshKit.Hex(0xF6E4E0), Power = 0.86f, Sky = MeshKit.Hex(0x7470B0), Side = MeshKit.Hex(0x5C5088), Low = MeshKit.Hex(0x4C4064), Back = MeshKit.Hex(0x7C7094) }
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
            Paint(to - 1);
            if (lamp != null) Light(lamp, lens);
        }

        /// <summary>Скоро выйдет этот герой: его поляна собирается, пока поле ещё на экране, и праздник начинается без рывка.</summary>
        public void Expect(string hero)
        {
            int to = HomeOf(hero);
            if (Shown && land > 0 || Models.Coming) return; // помост занят, его картину не трогаем
            Raise(to);
            Paint(to - 1);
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
            if (of == 0) Dusk(g.Root); else Distance(g, of - 1);
            return g;
        }

        static readonly float[] rounds = { 0, 1.7f, 2.3f, 3, 3.9f, 5, 6.4f, 8.2f, 10.5f, 14, 24 };
        /// <summary>Земля в мелких гранях, как у всех моделей игры: у помоста ровная, дальше в буграх. Пятна чуть разного тона.</summary>
        static Mesh Field(Color[] c, int seed)
        {
            const int sides = 44;
            var k = new MeshKit();
            var last = new Vector3[sides + 1];
            var lastTone = new Color[sides + 1];
            for (int i = 0; i < rounds.Length; i++)
            {
                float r = rounds[i], swell = Mathf.Clamp01((r - 1.6f) * 0.12f) * (i == rounds.Length - 1 ? 0 : 1);
                Color tone = r < 3.2f ? Color.Lerp(c[0], c[1], r / 3.2f) : r < 8 ? Color.Lerp(c[1], c[2], (r - 3.2f) / 4.8f) : Color.Lerp(c[2], c[3], (r - 8) / 6);
                var now = new Vector3[sides + 1];
                var tones = new Color[sides + 1];
                for (int j = 0; j <= sides; j++)
                {
                    int id = seed * 1009 + i * 97 + j % sides;
                    float a = (j + (MeshKit.Hash(id) - 0.5f) * 0.7f + (i % 2) * 0.5f) * Mathf.PI * 2 / sides, far = r * (1 + (MeshKit.Hash(id + 331) - 0.5f) * 0.12f);
                    now[j] = new Vector3(Mathf.Sin(a) * far, Ground + (MeshKit.Hash(id + 557) - 0.5f) * swell, Mathf.Cos(a) * far);
                    tones[j] = MeshKit.Shade(tone, 0.93f + 0.14f * MeshKit.Hash(id + 773));
                }
                for (int j = 0; j < sides && i > 0; j++)
                {
                    // Разрез клетки чередуется, иначе видны спицы
                    if (i > 1 && (i + j) % 2 == 0) k.Tri(last[j], now[j], last[j + 1], lastTone[j], tones[j], lastTone[j + 1]); else if (i > 1) k.Tri(last[j], now[j], now[j + 1], lastTone[j], tones[j], tones[j + 1]);
                    if (i == 1 || (i + j) % 2 == 0) k.Tri(last[j + 1], now[j], now[j + 1], lastTone[j + 1], tones[j], tones[j + 1]); else k.Tri(last[j], now[j + 1], last[j + 1], lastTone[j], tones[j + 1], lastTone[j + 1]);
                }
                last = now;
                lastTone = tones;
            }
            return k.Build("podium ground");
        }

        static float Num(string s) { return float.Parse(s, System.Globalization.CultureInfo.InvariantCulture); }

        /// <summary>Лес отряда: небо в сумерках, полосы от тёплого края у земли к синеве, и две гряды гор.</summary>
        void Dusk(Transform to)
        {
            var k = new MeshKit();
            Color[] bands = { MeshKit.Hex(0x54405E), MeshKit.Hex(0x6E4C68), MeshKit.Hex(0x4A4574), MeshKit.Hex(0x2A3260), MeshKit.Hex(0x171C3A), MeshKit.Hex(0x10142A) };
            float[] ys = { -9, 0.6f, 3.4f, 7.5f, 13, 26 };
            for (int i = 0; i + 1 < ys.Length; i++) k.Quad(new Vector3(-30, ys[i], 0), new Vector3(30, ys[i], 0), new Vector3(30, ys[i + 1], 0), new Vector3(-30, ys[i + 1], 0), bands[i], bands[i + 1]);
            // Прозрачные слои рисуются от дальнего к ближнему, поэтому глубина задана местом объекта, а не вершинами
            Gfx.Make("sky", k.Build("podium sky"), Gfx.Flat, to, false).transform.localPosition = new Vector3(0, 0, 14);
            Ridge(12.5f, 2.6f, 5.4f, MeshKit.Hex(0x3C3A66), 3, to);
            Ridge(11f, 1.2f, 3.4f, MeshKit.Hex(0x2C2C50), 8, to);
        }

        /// <summary>Высота горизонта над полом помоста и насколько мельче рисуется даль: на телефоне видно восемь метров в ширину.</summary>
        const float Skyline = 0.55f, FarSize = 0.62f;
        /// <summary>Сдвиг картины вбок: вершина, пирамида или замок выглядывают из-за плеча героя.</summary>
        static readonly float[] shifts = { -3.1f, -1.3f, -0.2f, 1.1f, 0.2f };
        /// <summary>Насколько темнее небо и даль: на светлом небе не видно лучей и надписей.</summary>
        static readonly Color[] dusks = { new Color(0.66f, 0.66f, 0.84f, 1), new Color(0.62f, 0.7f, 0.9f, 1), new Color(0.78f, 0.68f, 0.76f, 1), new Color(1, 0.96f, 1, 1), new Color(0.88f, 0.88f, 1, 1) };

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
            g.Far.transform.localPosition = new Vector3(shifts[land - 1], line + 0.35f, wall + 0.4f);
            g.Haze.transform.localPosition = new Vector3(0, Ground, wall);
            g.Haze.transform.localScale = new Vector3(1, line - Ground, 1);
            Color dusk = dusks[land - 1], c = new Color(dusk.r * dim, dusk.g * dim, dusk.b * dim, 1);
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
