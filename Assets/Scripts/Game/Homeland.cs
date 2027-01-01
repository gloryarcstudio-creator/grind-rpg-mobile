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
        class Glade { public Transform Root; public MeshRenderer Sky, Clouds, Far, Haze, Top; public readonly List<MeshRenderer> Near = new List<MeshRenderer>(); public float Shaded; }

        /// <summary>Свет поляны. Он близок у всех земель, чтобы герои не меняли своих цветов.</summary>
        static readonly Mood[] lights =
        {
            new Mood { Sun = MeshKit.Hex(0xFFE6C4), Power = 1.01f, Sky = MeshKit.Hex(0x5F6D9A), Side = MeshKit.Hex(0x4D4971), Low = MeshKit.Hex(0x3F374B), Back = MeshKit.Hex(0xE6AE94) },
            new Mood { Sun = MeshKit.Hex(0xFFE8C8), Power = 1.04f, Sky = MeshKit.Hex(0x67749A), Side = MeshKit.Hex(0x575774), Low = MeshKit.Hex(0x49444F), Back = MeshKit.Hex(0xC2B596) },
            new Mood { Sun = MeshKit.Hex(0xFFF0E0), Power = 0.97f, Sky = MeshKit.Hex(0x6A7BA8), Side = MeshKit.Hex(0x566289), Low = MeshKit.Hex(0x4D5678), Back = MeshKit.Hex(0xC8D8EC) },
            new Mood { Sun = MeshKit.Hex(0xFFE4B8), Power = 1.05f, Sky = MeshKit.Hex(0x637395), Side = MeshKit.Hex(0x5E576E), Low = MeshKit.Hex(0x5B4944), Back = MeshKit.Hex(0xE6CB92) },
            new Mood { Sun = MeshKit.Hex(0xFFDCB8), Power = 1.01f, Sky = MeshKit.Hex(0x685C81), Side = MeshKit.Hex(0x5C4460), Low = MeshKit.Hex(0x563337), Back = MeshKit.Hex(0x7E4238) },
            new Mood { Sun = MeshKit.Hex(0xFFEBDC), Power = 0.97f, Sky = MeshKit.Hex(0x636A90), Side = MeshKit.Hex(0x524E6E), Low = MeshKit.Hex(0x443E52), Back = MeshKit.Hex(0x7C7094) }
        };

        /// <summary>
        /// Свет портрета: спереди сбоку светит тёплое солнце, вокруг темно, край фигуры обведён сзади, и даль уходит в тень.
        /// Число — насколько сильно: герой один в кадре целиком в этом свете, отряд почти целиком, питомцы наполовину, у Древа своя ночь.
        /// </summary>
        float Hush { get { return treeOn ? 0 : petsOn ? 0.45f : squadOn ? 0.85f : 1; } }
        float hush;
        MeshRenderer veil;
        /// <summary>Где за помостом висит тень.</summary>
        const float Curtain = 2.75f;
        /// <summary>Цвет тени за героем, свой у каждой земли.</summary>
        static readonly Color[] shades = { MeshKit.Hex(0x24305C), MeshKit.Hex(0x24457A), MeshKit.Hex(0x0F3F78), MeshKit.Hex(0x4A2236), MeshKit.Hex(0x3A0A26), MeshKit.Hex(0x24114E) };
        /// <summary>Сияние у горизонта за спинами, как на картинах загрузки: по нему глаз находит фигуры. Свой цвет у каждой земли.</summary>
        static readonly Color[] glows = { MeshKit.Hex(0xFFD07E), MeshKit.Hex(0xFFDCB0), MeshKit.Hex(0xC8F2FF), MeshKit.Hex(0xFFC066), MeshKit.Hex(0xFF9444), MeshKit.Hex(0x5BE0C4) };
        MeshRenderer gleam;

        static Mood Studio(int land, float k)
        {
            Mood m = lights[land];
            float dim = 1 - 0.46f * k;
            return new Mood
            {
                Sun = m.Sun, Power = m.Power * (1 + 0.04f * k), Back = Color.Lerp(m.Back, shades[land], 0.8f * k),
                Sky = Dim(m.Sky, dim), Side = Dim(m.Side, dim), Low = Dim(m.Low, dim * (1 + 0.8f * k)) // снизу подсвечен помостом: под шляпой и подбородком не черно
            };
        }
        static Color Dim(Color c, float k) { return new Color(c.r * k, c.g * k, c.b * k, 1); }

        /// <summary>Мягкая тень между героем и далью: за плечами светлее, к краям кадра темно. Самого героя и помост она не закрывает.</summary>
        void Veil(Vector3 eye)
        {
            if (veil == null)
            {
                var k = new MeshKit();
                const int sides = 40;
                float[] far = { 0, 1.1f, 2.2f, 3.6f, 30 }, dense = { 0, 0.08f, 0.30f, 0.50f, 0.58f };
                for (int j = 0; j + 1 < far.Length; j++)
                    for (int i = 0; i < sides; i++)
                    {
                        Vector3 a = Spoke(i * Mathf.PI * 2 / sides), b = Spoke((i + 1) * Mathf.PI * 2 / sides);
                        Color c0 = new Color(1, 1, 1, dense[j]), c1 = new Color(1, 1, 1, dense[j + 1]);
                        k.Tri(a * far[j], b * far[j + 1], a * far[j + 1], c0, c1, c1);
                        if (j > 0) k.Tri(a * far[j], b * far[j], b * far[j + 1], c0, c0, c1);
                    }
                veil = Hang("veil", k.Build("podium veil"), Gfx.Flat, 0, 0, root, 1);
                gleam = Hang("gleam", Blob("podium gleam", new[] { 0, 0.2f, 0.42f, 0.7f, 1 }, new[] { 1, 0.84f, 0.46f, 0.13f, 0 }), Gfx.Flat, 0, 0, root, 1);
            }
            veil.gameObject.SetActive(hush > 0);
            gleam.gameObject.SetActive(hush > 0 && Facing < 1);
            // Земля и цветы перед тенью темнеют сами: иначе снег и трава у ног светлее героя
            Glade g = glades[land];
            if (g != null && g.Shaded != hush)
            {
                g.Shaded = hush;
                Color low = shades[land];
                for (int i = 0; i < g.Near.Count; i++) Gfx.Color(g.Near[i], Color.white, new Color(low.r, low.g, low.b, (i > 1 ? 0.15f : land == 2 ? 0.5f : 0.4f) * hush));
            }
            if (hush <= 0) return;
            veil.transform.localPosition = new Vector3(0, shine + 0.35f, Curtain);
            Color c = shades[land];
            Gfx.Color(veil, new Color(c.r, c.g, c.b, hush), Color.clear);
            gleam.transform.localPosition = new Vector3(0, shine + 0.25f, Curtain - 0.05f);
            gleam.transform.localScale = squadOn || petsOn ? new Vector3(8.4f, 4.6f, 1) : new Vector3(4.6f, 4.4f, 1);
            Color g1 = glows[land];
            Gfx.Color(gleam, new Color(g1.r, g1.g, g1.b, 0.46f * (1 - Facing)), Color.clear);
        }

        /// <summary>
        /// Что стоит на поляне: имя, место x и z от середины помоста, поворот и размер. Волна перед именем значит, что вещь
        /// качается на ветру. Герой на телефоне видит узкую полосу за спиной, отряд широкую, планшет ещё шире, поэтому приметы
        /// земли стоят в два ряда: у самых плеч и по краям. Тропу, траву и тени под вещами по этому же списку делает art/glades.py.
        /// </summary>
        static readonly string[] things =
        {
            "~pine0 -3.6 4.6 0 .85,~pine1 -5.2 3.2 77 .9,~pine1 3.7 4.9 154 1,~pine0 5.4 3.4 231 .9,~pine1 -7.4 6.2 308 1,~pine0 7.6 6.4 25 1,~pine0 -1.5 9.8 100 .9,~pine1 3.6 9.6 179 1.1," +
            "house0 -3.1 8.6 24 .8,well0 2.45 6.4 -20 .8,signpost0 1.62 3.5 -14 .62,log -1.75 3.4 62 .85,rock0 -3.3 2.3 40 .8,rock1 3.5 2.4 200 .8," +
            "~fern -1.9 -.9 10 1,~fern 2.3 -.5 130 1,mushrooms 1.75 -1.1 0 1,~bush0 -2.8 1.5 0 .7,~bush1 3 1.4 90 .7,mushrooms -1.25 2.75 80 .9",
            "~tree0 -3.9 5.2 80 .95,~tree0 5.6 3.8 20 .9,~tree0 -6.6 3.6 200 1,~tree0 7.8 6.6 130 1.1,crane0 -2.5 7 150 .9,minecart0 1.95 4.9 -28 .66,house1 3.4 9.8 -24 .85,~tree0 -1.35 10.2 60 .8,blocks0 -1.9 4.1 40 .46," +
            "blocks0 -5 7.8 60 1.2,blocks0 3.5 2.3 -30 .75,block0 -3.1 2.1 25 .8,dolmen0 -6 9.4 10 .8,menhir0 4.7 6.6 20 .8,crystal -2.2 -.4 0 1.1,crystal 2.55 .5 90 .8,crystal 1.35 3.1 40 .8,pebbles1 2 -.9 60 1,pebbles1 -1.5 -1.5 200 .9",
            "~snowpine0 -3.6 4.8 0 .9,~snowpine1 3.8 5.2 90 1,~snowpine1 5.7 3.6 200 1,~snowpine0 -7.6 6.2 60 1.1,~snowpine0 1.2 10.4 140 .9,house2 -3 9 26 .85,lamp1 -1.5 3.9 20 .72,~waypole0 1.75 3.7 30 .72,cairn0 2.3 7 0 .72," +
            "ice0 -5.3 3 40 1,icefan0 7.8 5.6 -20 1.3,snowrock0 -3.3 2.2 30 .75,ice1 3.3 2.4 100 .7,drift -2.1 -.8 20 .7,drift 2.2 -.9 170 .8,icecrystal 2.5 .5 0 .9,icecrystal -1.7 2.8 60 .7,snowman0 -1.9 6.3 170 .8",
            "~palm1 -3.7 4.8 0 .95,~palm0 4 5 120 1,~palm1 8 6.4 80 1.1,~palm0 -1.3 9.8 200 .9,sandrock1 -5.6 3.2 40 1.1,column0 5.6 3.8 0 1,cactus0 -7.4 5.6 60 1.2,tent1 2.9 9 200 .85,stela0 1.7 4.3 20 .66,obelisk0 -2.4 7 -24 .8," +
            "column1 2.1 6.6 30 .8,cactus1 -3 2 20 .8,jars0 3 1.9 -40 .9,~drygrass -2 -.9 0 1,~drygrass 2.4 -.4 100 1.1,pebbles3 1.6 -1.4 30 1,pots -2.6 .6 200 .8,cactus1 -1.6 3.6 90 .7,pots 1.3 2.8 60 .6",
            "charred0 -3.6 4.6 10 1,charred1 5.7 3.6 140 .95,basaltwall0 3.9 5.4 60 1,basaltwall1 -2.6 8 20 1,basalt0 -5.5 3.2 30 1,basalt1 -7.6 6 0 1.2,lavarock0 -1.95 4.6 30 .62,lavarock1 2.1 6.8 200 .8,obsidian0 7.6 5.8 90 1.6,dskull0 2.6 9.8 200 1.1," +
            "obsidian0 -3 2 40 .7,obsidian1 3.1 2.1 200 .9,obsidian1 1.6 3.6 60 .7,fireflower -2.1 -.7 0 1.2,fireflower -1.4 3 90 1,burntbush 2.4 -.5 60 .9,pebbles4 1.6 -1.4 0 1,pebbles4 -1.6 -1.5 120 1",
            "~deadtree1 -3.8 5 30 1.05,~yew0 -5.4 3.2 0 1.1,~deadtree0 5.7 3.6 100 1.1,~yew0 7.8 5.8 80 1.2,~yew0 1.3 10.4 0 1,statue0 3.7 5 200 .95,crypt0 -3 8.4 28 .8,lamp2 1.5 3.6 160 .72,bonefence0 1.5 7.2 -8 .8,bonefence1 2.7 7 -4 .8," +
            "grave2 -1.55 3.6 10 .72,grave5 -2.2 5.4 -8 .8,grave3 2.3 4.9 -16 .75,grave0 -3 2 -14 .8,grave1 3 2 12 .8,gravelamp -2.35 .5 180 .7,candles 2.2 -.7 0 1,glowshroom -2.1 -1 40 1.1,glowshroom 1.7 2.7 0 .9,pebbles5 1.5 -1.5 20 1"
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
            // Земля с тропой и всё, что неподвижно, едет одной моделью, трава и цветы второй: им нужен ветер
            g.Near.Add(Put("glade" + of, new Vector3(0, Ground, 0), 0, 1, g.Root).GetComponent<MeshRenderer>());
            g.Near.Add(Put("glade" + of + "_g", new Vector3(0, Ground, 0), 0, 1, g.Root, Gfx.Firm).GetComponent<MeshRenderer>());
            foreach (string thing in things[of].Split(','))
            {
                string[] p = thing.Split(' ');
                bool limber = p[0][0] == '~';
                Transform t = Put(limber ? p[0].Substring(1) : p[0], new Vector3(Num(p[1]), Ground, Num(p[2])), Num(p[3]), Num(p[4]), g.Root, limber ? Gfx.Firm : null);
                if (Num(p[2]) < Curtain) g.Near.Add(t.GetComponent<MeshRenderer>());
            }
            Distance(g, Afar(of));
            return g;
        }

        static float Num(string s) { return float.Parse(s, System.Globalization.CultureInfo.InvariantCulture); }

        /// <summary>Какая картина стоит за этой землёй: у леса своя долина, у остальных та, что видна от хозяина прошлой земли.</summary>
        static int Afar(int land) { return land == 0 ? Vista.Vale : land - 1; }

        /// <summary>Высота горизонта над полом помоста и насколько мельче рисуется даль: на телефоне видно восемь метров в ширину.</summary>
        const float Skyline = 0.55f, FarSize = 0.62f;
        /// <summary>Сдвиг картины вбок: вершина, пирамида или замок выглядывают из-за плеча героя.</summary>
        static readonly float[] shifts = { -3.1f, -1.3f, -0.2f, 1.1f, 0.2f, 0, -1.6f };
        /// <summary>Насколько темнее небо и даль: на светлом небе не видно лучей и надписей.</summary>
        static readonly Color[] dusks = { new Color(0.93f, 0.95f, 1.06f, 1), new Color(0.82f, 0.94f, 1.12f, 1), new Color(1, 0.88f, 0.9f, 1), new Color(1.1f, 1.02f, 1.05f, 1), new Color(1.05f, 1.02f, 1.12f, 1), Color.white, new Color(0.94f, 0.9f, 1, 1) };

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
            Color none = new Color(0.07f, 0.08f, 0.16f, 0), full = new Color(0.07f, 0.08f, 0.16f, 0.5f);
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
            Gfx.Color(g.Clouds, new Color(c.r * 1.3f, c.g * 1.3f, c.b * 1.3f, 1), Color.clear);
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
