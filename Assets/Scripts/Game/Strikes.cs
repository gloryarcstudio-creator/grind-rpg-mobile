using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Почерк каждого героя: что вспыхивает там, куда пришёлся его удар. Терновник Вереска выползает из земли и обвивает врага, у Севера одну за другой выбивает
    /// ледяные иглы, у Золы горит столб огня, у Мары проносятся призрачные серпы, Вихрь закручивает ветер, молот Грома ставит землю дыбом, клинки оставляют росчерк,
    /// а стрелы и болты торчат в шкуре. Модели собирает art/strikes.py. За снарядом тянется светлый хвост.
    /// </summary>
    public partial class Fx
    {
        enum Bloom { Thorn, Ice, Flame, Soul, Rock, Swirl, Cut, Claw, Fangs, Horn }
        static readonly string[] bloomModels = { "hit_thorn", "hit_ice", "hit_flame", "hit_soul", "hit_rock", "hit_swirl" };
        /// <summary>Следы на том, по кому попали, рисует EmberSlash.shader на плоском листе: что именно, говорит первое число.</summary>
        static float Drawn(Bloom kind) { return kind == Bloom.Cut ? 0 : kind == Bloom.Claw ? 0.25f : kind == Bloom.Horn ? 0.5f : 0.75f; }
        Mesh page;

        /// <summary>Один расцвет: вырастает с запасом, держится и опадает.</summary>
        class Blow { public MeshFilter Filter; public MeshRenderer Look; public Transform T; public Bloom Kind; public float Life, Max, Wide, Tall, Yaw, Spin, Again; public Color Tone; public Quaternion Tilt; public Vector3 At; }
        /// <summary>Стрела, которая осталась торчать во враге.</summary>
        class Stuck { public MeshFilter Filter; public Transform T; public Actor In; public Enemy Foe; public Vector3 At; public Quaternion Turn; public float Life; public string Look; }

        const int MostStuck = 14;
        /// <summary>Сколько чего бывает сразу: росчерки, то, что растёт, прозрачное, пламя.</summary>
        static readonly int[] mostBlows = { 12, 10, 7, 6 };
        readonly List<Blow>[] blows = new List<Blow>[mostBlows.Length];
        readonly List<Stuck> stuck = new List<Stuck>();
        readonly int[] nextBlow = new int[mostBlows.Length];
        int nextStuck;
        Mesh tailMesh;

        /// <summary>Готовит всё заранее, чтобы первый удар не дёрнул картинку.</summary>
        void ReadyStrikes()
        {
            var tail = new MeshKit();
            Color head = new Color(1, 1, 1, 0.85f), side = new Color(1, 1, 1, 0.30f), none = new Color(1, 1, 1, 0);
            // хвост лежит плашмя и стоймя, поэтому виден с любой стороны; длина 1 назад от снаряда
            tail.Tri(new Vector3(-0.5f, 0, 0), new Vector3(0, 0, 0.12f), new Vector3(0, 0, -1), side, head, none);
            tail.Tri(new Vector3(0, 0, 0.12f), new Vector3(0.5f, 0, 0), new Vector3(0, 0, -1), head, side, none);
            tail.Tri(new Vector3(0, 0.5f, 0), new Vector3(0, 0, 0.12f), new Vector3(0, 0, -1), side, head, none);
            tail.Tri(new Vector3(0, 0, 0.12f), new Vector3(0, -0.5f, 0), new Vector3(0, 0, -1), head, side, none);
            tailMesh = tail.Build("shot tail");
            foreach (string model in bloomModels) Models.Env(model);
            page = new Mesh { name = "strike page" };
            page.vertices = new[] { new Vector3(-1, -1, 0), new Vector3(-1, 1, 0), new Vector3(1, 1, 0), new Vector3(1, -1, 0) };
            page.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            page.bounds = new Bounds(Vector3.zero, new Vector3(2, 2, 0.5f));
            for (int of = 0; of < blows.Length; of++)
            {
                blows[of] = new List<Blow>();
                Bloom first = of == 0 ? Bloom.Cut : of == 1 ? Bloom.Thorn : of == 2 ? Bloom.Soul : Bloom.Flame;
                for (int i = 0; i < mostBlows[of]; i++)
                {
                    MeshRenderer r = Gfx.Make("blow", of == 0 ? page : Models.Env(bloomModels[(int)first]).Mesh, of == 0 ? Gfx.Slash : of == 1 ? Gfx.Bloom : of == 2 ? Gfx.Ghost : Gfx.Blaze, root, of == 1);
                    r.gameObject.SetActive(false);
                    blows[of].Add(new Blow { Look = r, Filter = r.GetComponent<MeshFilter>(), T = r.transform });
                }
            }
            for (int i = 0; i < MostStuck; i++)
            {
                MeshRenderer r = Gfx.Make("stuck arrow", Models.Shot("lisa"), Gfx.Lit, root, false);
                r.gameObject.SetActive(false);
                stuck.Add(new Stuck { Filter = r.GetComponent<MeshFilter>(), T = r.transform });
            }
        }

        /// <summary>Из какого запаса брать: у каждого вида свой материал.</summary>
        static int Stuff(Bloom kind) { return kind >= Bloom.Cut ? 0 : kind == Bloom.Flame ? 3 : kind == Bloom.Soul || kind == Bloom.Swirl ? 2 : 1; }

        MeshRenderer NewTail()
        {
            MeshRenderer r = Gfx.Make("shot tail", tailMesh, Gfx.Shine, root, false);
            r.gameObject.SetActive(false);
            return r;
        }

        /// <summary>Хвост снаряда: у стрелы тонкий и длинный, у заклинания широкий.</summary>
        void Streak(MeshRenderer tail, Shot s, Vector3 at)
        {
            bool spell = s.Type == DamageType.Magic || s.Pet;
            float wide = s.Look == "vikhr" ? 0.62f : s.Look == "voron" ? 0.10f : spell ? 0.42f : 0.13f, length = s.Look == "voron" ? 2.2f : spell ? 1.5f : 1.7f;
            tail.transform.position = at;
            tail.transform.rotation = Quaternion.Euler(0, Mathf.Atan2(s.Dir.x, s.Dir.y) * Mathf.Rad2Deg, 0);
            tail.transform.localScale = new Vector3(wide, wide, length);
            Color c = s.Hostile && !spell ? new Color(1f, 0.55f, 0.4f, 1) : ShotColor(s.Look);
            Gfx.Color(tail, Fade(c, spell ? 0.8f : 0.6f), Color.clear);
        }

        /// <summary>Каким светом вспыхивает раненый: огонь тёплым, лёд голубым.</summary>
        public static Color Spark(string by)
        {
            switch (by)
            {
                case "zola": case "fire": case "drake": return new Color(1f, 0.80f, 0.45f, 1);
                case "sever": return new Color(0.72f, 0.94f, 1f, 1);
                case "veresk": return new Color(0.80f, 1f, 0.72f, 1);
                case "mara": return new Color(0.82f, 0.90f, 1f, 1);
                default: return new Color(1f, 0.98f, 0.94f, 1);
            }
        }

        /// <summary>Маг выпускает заклинание: у посоха вспыхивает его цвет.</summary>
        public void Cast(V2 from, V2 dir, Color c, float high = 1.35f)
        {
            Vector3 at = Gfx.W(from + dir * 0.55f, high), way = new Vector3(dir.x, 0, dir.y);
            Bits.Emit(Particles.Star, Particles.Pose.Camera, at, Vector3.zero, 0.14f, 0.35f, 1.05f, new Color(1, 1, 1, 0.9f), Fade(c, 0.2f), true, 0, 0, R * 6);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, Vector3.zero, 0.24f, 1.1f, 0.4f, Fade(c, 0.6f), Fade(c, 0), true);
            for (int i = 0; i < 5; i++) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, way * (1.5f + R * 2) + Around(1.1f, 0.6f + R), 0.22f + R * 0.14f, 0.2f, 0.04f, Color.white, Fade(c, 0.5f), true, 2);
        }

        /// <param name="by">Герой или вид снаряда из события. Пусто — удар ничей, хватит обычной искры.</param>
        /// <param name="body">Кто получил удар, может быть уже убран со сцены.</param>
        public void Strike(string by, Enemy foe, Actor body, V2 dir, bool strong)
        {
            if (by == null) return;
            float girth = Mathf.Clamp(foe.Def.Radius * 1.45f, 0.65f, 2.1f), tall = body != null ? body.Tall : 1, k = strong ? 1.15f : 1;
            V2 at = Gfx.Stands(foe);
            Vector3 way = new Vector3(dir.x, 0, dir.y), face = Gfx.W(at - dir * (foe.Def.Radius * 0.75f), Mathf.Min(1.35f, tall * 0.55f)) - cam.transform.forward * 0.5f;
            bool rooted = foe.Def.Rooted; // вокруг дерева и руды ничего не растёт, только искры и росчерк
            switch (by)
            {
                case "veresk":
                    if (!rooted) { Grow(Bloom.Thorn, at, girth * k, 1.1f * k, 0.85f, 0); Pool(at, girth * k, new Color(0.25f, 0.55f, 0.12f, 0.35f), 0.6f, true); Dust(Gfx.W(at, 0.05f), GameRoot.DustColor(at), 3, 1.3f, 0.6f); }
                    for (int i = strong ? 7 : 4; i > 0; i--) Bits.Emit(Particles.Leaf, Particles.Pose.Camera, face, Around(1.1f + R * 1.6f, 1.6f + R * 1.8f), 0.6f + R * 0.4f, 0.2f, 0.12f, R < 0.4f ? new Color(0.85f, 0.55f, 1f, 1) : new Color(0.55f, 0.95f, 0.45f, 1), new Color(0.3f, 0.7f, 0.3f, 0.8f), false, 5, 1.2f, R * 6, (R - 0.5f) * 14);
                    break;
                case "sever":
                    if (!rooted) { Grow(Bloom.Ice, at, girth * k, 1.1f * k, 0.85f, 0); Pool(at, girth * k, new Color(0.30f, 0.62f, 0.95f, 0.45f), 0.7f, true); }
                    Dust(Gfx.W(at, 0.15f), new Color(0.85f, 0.95f, 1f, 1), strong ? 7 : 4, 1.4f, 0.7f);
                    Chips(face, way, new Color(0.75f, 0.93f, 1f, 1), strong ? 7 : 4);
                    break;
                case "zola":
                    if (!rooted)
                    {
                        Grow(Bloom.Flame, at, girth * k, 1.2f * k, 0.6f, 40);
                        Pool(at, girth * 1.15f * k, new Color(0.10f, 0.05f, 0.04f, 0.55f), 1.5f, false);
                        Pool(at, girth * 1.3f * k, new Color(1f, 0.45f, 0.12f, 0.55f), 0.5f, true);
                        for (int i = strong ? 3 : 2; i > 0; i--) Bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(at, tall * 0.7f) + Around(girth * 0.5f * R, 0.2f), Around(0.25f, 1.1f + R * 0.6f), 0.8f + R * 0.4f, 0.4f, 1.1f, new Color(0.22f, 0.17f, 0.16f, 0.4f), new Color(0.26f, 0.23f, 0.23f, 0), false, 0, 0.6f, R * 6, R - 0.5f);
                    }
                    for (int i = strong ? 8 : 5; i > 0; i--) Bits.Emit(Particles.Flame, Particles.Pose.Camera, face, Around(0.8f + R * 1.4f, 1.2f + R * 1.6f), 0.3f + R * 0.18f, 0.55f, 0.08f, new Color(1f, 0.66f, 0.2f, 0.8f), new Color(0.9f, 0.18f, 0.03f, 0.1f), true, 0, 1, R * 6, R * 4);
                    break;
                case "mara":
                    Grow(Bloom.Soul, at, girth * 1.05f * k, 1.2f * k, 0.55f, -160);
                    Pool(at, girth * 1.2f * k, new Color(0.42f, 0.20f, 0.95f, 0.45f), 0.55f, true);
                    for (int i = 4; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.4f) + Around(girth * 0.6f, 0), new Vector3(0, 1.4f + R, 0), 0.5f + R * 0.3f, 0.22f, 0.04f, Fade(SoulGreen, 0.9f), Fade(Reaping, 0), true, 0, 0, 0, 0, 1.4f);
                    break;
                case "vikhr":
                    if (!rooted)
                    {
                        Grow(Bloom.Swirl, at, girth * k, 1.15f * k, 0.55f, -300);
                        Whirl(at, girth * k, strong ? 9 : 6);
                    }
                    Cut(face, 0.75f * k, 20 + R * 20, new Color(0.75f, 0.9f, 1f, 1));
                    break;
                case "grom":
                    if (!rooted) Grow(Bloom.Rock, at, girth * 1.1f * k, k, 0.75f, 0);
                    Dust(Gfx.W(at, 0.1f), GameRoot.DustColor(at), strong ? 8 : 5, 1.7f, 0.75f);
                    break;
                // У мечников удар рисует сам клинок, см. Sweeps.cs. Золотой росчерк на враге остался сильному удару
                case "iskra": if (strong) Cut(face, 0.85f * k, (flipCut = !flipCut) ? 38 : -38, new Color(1f, 0.78f, 0.38f, 1)); break;
                case "bulat":
                    if (strong) Cut(face, 1.35f * k, (flipCut = !flipCut) ? 62 : -62, new Color(1f, 0.70f, 0.42f, 1));
                    Dust(Gfx.W(at, 0.1f), new Color(0.75f, 0.66f, 0.55f, 1), 4, 1.4f, 0.6f);
                    break;
                case "yara": Cut(face, 0.8f * k, 90, new Color(0.55f, 1f, 0.92f, 1)); break;
                case "lisa":
                    Stick(by, foe, body, dir);
                    for (int i = 3; i > 0; i--) Bits.Emit(Particles.Leaf, Particles.Pose.Camera, face, Around(0.8f + R, 1.2f + R * 1.2f), 0.5f + R * 0.3f, 0.15f, 0.08f, new Color(0.60f, 0.90f, 0.40f, 1), new Color(0.3f, 0.6f, 0.25f, 0.8f), false, 5, 1.2f, R * 6, (R - 0.5f) * 14);
                    break;
                case "klyk":
                    Stick(by, foe, body, dir);
                    Cut(face, 0.55f * k, R * 180, new Color(1f, 0.62f, 0.5f, 1));
                    Chips(face, way, new Color(0.45f, 0.42f, 0.48f, 1), 3);
                    break;
                // питомцы: у каждого удар помельче, чем у героев
                case "cub": Trace(Bloom.Claw, face, 0.5f * k, R < 0.5f ? 40 : 140, new Color(1f, 0.80f, 0.55f, 1), 0.30f); break;
                case "owl": Trace(Bloom.Claw, face, 0.5f * k, R < 0.5f ? 60 : 120, new Color(0.80f, 0.78f, 1f, 1), 0.30f); break;
                case "pup": Bite(face, 0.5f * k, new Color(0.85f, 0.95f, 1f, 1)); break;
                case "mosol": Bite(face, 0.5f * k, new Color(0.75f, 1f, 0.82f, 1)); break;
                case "stone": if (!rooted) Grow(Bloom.Rock, at, girth * 0.7f, 0.6f, 0.5f, 0); Trace(Bloom.Horn, face, 0.5f * k, R * 90, new Color(1f, 0.92f, 0.75f, 1), 0.26f); break;
                case "fawn": if (!rooted) Grow(Bloom.Swirl, at, girth * 0.7f, 0.8f, 0.42f, -520); break;
                case "drake": case "fire": if (!rooted) Grow(Bloom.Flame, at, girth * 0.7f, 0.85f, 0.42f, 40); break;
                case "voron": Chips(face, way, new Color(0.22f, 0.26f, 0.40f, 1), strong ? 6 : 3); break;
            }
        }

        bool flipCut;

        /// <summary>Пятно света или гари на земле под заклинанием: без него оно висело бы в воздухе.</summary>
        void Pool(V2 at, float radius, Color c, float seconds, bool light)
        {
            Bits.Emit(Particles.Glow, Particles.Pose.Ground, Gfx.W(at, light ? 0.07f : 0.05f), Vector3.zero, seconds, radius * 2.6f, radius * (light ? 3.2f : 2.6f), c, Fade(c, 0), light);
        }

        /// <summary>Вихрь подхватывает пыль и листья и несёт их по кругу.</summary>
        void Whirl(V2 at, float radius, int n)
        {
            Color dust = GameRoot.DustColor(at);
            for (int i = 0; i < n; i++)
            {
                float a = R * Mathf.PI * 2;
                Vector3 side = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), way = new Vector3(side.z, 0, -side.x);
                Vector3 from = Gfx.W(at, 0.1f + R * 0.3f) + side * (radius * (0.8f + R * 0.3f)), speed = way * (2.6f + R * 1.6f) - side * 0.9f + Vector3.up * (0.7f + R);
                if (i % 3 == 0) Bits.Emit(Particles.Leaf, Particles.Pose.Camera, from, speed, 0.5f + R * 0.3f, 0.17f, 0.1f, MeshKit.Shade(dust, 0.9f), Fade(dust, 0.6f), false, 1, 0.8f, R * 6, 12);
                else Bits.Emit(Particles.Puff, Particles.Pose.Camera, from, speed, 0.4f + R * 0.25f, 0.3f, 0.85f, Fade(dust, 0.45f), Fade(dust, 0), false, 0, 1.4f, R * 6, 2);
            }
        }

        /// <summary>Мелкие гранёные осколки летят за удар.</summary>
        void Chips(Vector3 at, Vector3 way, Color c, int n)
        {
            for (int i = 0; i < n; i++) Bits.Emit(Particles.Chip, Particles.Pose.Camera, at, way * (0.6f + R * 1.8f) + Around(0.5f + R * 1.2f, 1.4f + R * 2), 0.5f + R * 0.35f, 0.09f + R * 0.08f, 0.02f, c, c, false, 9, 0.6f, R * 6, (R - 0.5f) * 16);
        }

        Blow Next(Bloom kind, float seconds)
        {
            int of = Stuff(kind);
            Blow b = blows[of][nextBlow[of]++ % blows[of].Count];
            b.Kind = kind;
            b.Filter.sharedMesh = Stuff(kind) == 0 ? page : Models.Env(bloomModels[(int)kind]).Mesh;
            b.Life = b.Max = seconds;
            b.Again = 0;
            b.T.localScale = Vector3.one * 0.01f;
            b.Look.gameObject.SetActive(true);
            return b;
        }

        /// <summary>За какую долю жизни заклинание вырастает и когда начинает вянуть.</summary>
        const float GrownAt = 0.3f, FadesAt = 0.62f;

        /// <summary>Венец вокруг врага. Если такой же ещё стоит на этом месте, он не растёт заново поверх себя, а сжимается ещё раз и держится дальше.</summary>
        void Grow(Bloom kind, V2 at, float wide, float tall, float seconds, float spin)
        {
            Vector3 p = Gfx.W(at);
            Blow b = null;
            foreach (var x in blows[Stuff(kind)]) if (x.Life > 0 && x.Kind == kind && (x.T.position - p).sqrMagnitude < 0.3f) b = x;
            if (b != null && Stuff(kind) == 1 && b.Life < b.Max * (1 - GrownAt) && b.Life > b.Max * 0.12f) { b.Max = seconds; b.Life = seconds * (1 - GrownAt); b.Again = 1; }
            else if (b != null) b.Life = b.Max = seconds;
            else { b = Next(kind, seconds); b.Yaw = R * 360; }
            b.Wide = wide; b.Tall = tall; b.Spin = spin; b.Tilt = Quaternion.identity;
            b.T.position = p;
            b.Tone = kind == Bloom.Rock ? Earth(at) : Color.white;
            Weave(b, 1 - b.Life / b.Max, 0);
        }

        /// <summary>Камни того же цвета, что и земля этой страны: в снегах светлые, на горе бурые.</summary>
        static Color Earth(V2 at) { if (Map.ZoneOf(at) == 2) return new Color(1.22f, 1.68f, 2.3f, 1); Color c = GameRoot.DustColor(at); return new Color(c.r / 0.66f, c.g / 0.57f, c.b / 0.42f, 1); }

        /// <summary>Каким светом горят растущий край и кромка.</summary>
        static Color Edge(Bloom kind)
        {
            switch (kind)
            {
                case Bloom.Thorn: return new Color(0.42f, 0.70f, 0.20f, 1);
                case Bloom.Ice: return new Color(0.36f, 0.72f, 1f, 1);
                case Bloom.Rock: return new Color(0.10f, 0.08f, 0.05f, 1);
                case Bloom.Flame: return new Color(0.80f, 0.12f, 0.02f, 1);
                case Bloom.Soul: return new Color(0.36f, 0.16f, 0.90f, 1);
                default: return new Color(0.42f, 0.70f, 0.95f, 1);
            }
        }

        /// <summary>Росчерк клинка на враге, лицом к камере. lean — наклон в градусах.</summary>
        void Cut(Vector3 at, float size, float lean, Color c) { Trace(Bloom.Cut, at, size, lean, c, 0.27f); }

        /// <summary>Плоский след лицом к камере: росчерк, когти, клыки, вспышка от рогов.</summary>
        void Trace(Bloom kind, Vector3 at, float size, float lean, Color c, float seconds)
        {
            Blow b = Next(kind, seconds);
            b.Wide = size; b.Tall = size; b.Spin = 0; b.Yaw = 0;
            b.Tilt = cam.transform.rotation * Quaternion.Euler(0, 0, lean);
            b.At = b.T.position = at - cam.transform.forward * 0.6f;
            b.Tone = new Color(c.r, c.g, c.b, 1);
            b.Again = R; // свой узор
            Gfx.Color(b.Look, b.Tone, new Color(Drawn(kind), b.Again, 0, 0));
        }

        /// <summary>Стрела остаётся в шкуре и ездит вместе с врагом, пока он жив.</summary>
        void Stick(string look, Enemy foe, Actor body, V2 dir)
        {
            if (body == null || foe.Def.Rooted || !foe.Alive) return;
            Stick(look, foe, Gfx.Stands(foe), foe.Def.Radius, body, dir, 2.4f);
        }

        /// <param name="foe">Враг, в котором торчит стрела. Пусто, если она попала в героя.</param>
        void Stick(string look, Enemy foe, V2 at, float radius, Actor body, V2 dir, float seconds)
        {
            if (body == null || body.Dying) return;
            Stuck s = stuck[nextStuck++ % stuck.Count];
            s.In = body;
            s.Foe = foe;
            s.Life = seconds;
            if (s.Look != look) { s.Look = look; s.Filter.sharedMesh = Models.Shot(look); }
            Quaternion back = Quaternion.Inverse(body.Go.transform.rotation);
            // остриё в спине, древко торчит назад и вверх, иначе стрела тонет в туше
            Quaternion lie = Quaternion.Euler(6 + R * 22, Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg + (R - 0.5f) * 70, 0);
            V2 side = new V2(dir.y, dir.x * -1) * ((R - 0.5f) * radius * 0.8f);
            s.At = back * (Gfx.W(at - dir * (radius * 0.35f) + side, body.Tall * (0.56f + R * 0.12f)) + lie * new Vector3(0, 0, -0.5f) - body.Go.transform.position);
            s.Turn = back * lie;
            s.T.gameObject.SetActive(true);
        }

        /// <summary>Ведёт заклинание: сколько выросло, насколько обвило врага, сколько уже растаяло.</summary>
        void Weave(Blow b, float k, float dt)
        {
            float head, tail, wide = 1, tall = 1;
            b.Again = Mathf.MoveTowards(b.Again, 0, dt * 4.5f);
            switch (b.Kind)
            {
                case Bloom.Soul: // серпы проносятся один раз: хвост догоняет остриё
                    head = Mathf.Clamp01(k / 0.6f); head = head * (2 - head); tail = Mathf.Clamp01((k - 0.2f) / 0.8f); wide = 0.92f + 0.2f * k;
                    break;
                case Bloom.Swirl:
                    head = Mathf.Clamp01(k / 0.5f); tail = Mathf.Clamp01((k - 0.3f) / 0.7f); wide = 0.8f + 0.35f * k;
                    break;
                case Bloom.Flame:
                    head = Mathf.Clamp01(k / 0.22f); tail = Mathf.Clamp01((k - 0.45f) / 0.55f); tall = 0.75f + 0.35f * head + 0.15f * tail; wide = 0.9f + 0.2f * k;
                    break;
                default:
                    head = Mathf.Clamp01(k / GrownAt); tail = Mathf.Clamp01((k - FadesAt) / (1 - FadesAt));
                    // побеги, обвив врага, стягиваются, и каждый новый удар стягивает их ещё раз
                    if (b.Kind == Bloom.Thorn) wide = 1.12f - 0.12f * Mathf.SmoothStep(0, 1, Mathf.Clamp01((k - 0.2f) / 0.18f)) - 0.13f * Mathf.Sin(b.Again * Mathf.PI);
                    else tall = 1 + 0.12f * Mathf.Sin(b.Again * Mathf.PI);
                    break;
            }
            b.T.localScale = new Vector3(b.Wide * wide, b.Tall * tall, b.Wide * wide);
            b.T.rotation = Quaternion.Euler(0, b.Yaw + b.Spin * k * b.Max, 0);
            Gfx.Color(b.Look, Fade(b.Tone, head), Fade(Edge(b.Kind), tail));
        }

        void Strikes(float dt)
        {
            foreach (var pool in blows) foreach (var b in pool)
            {
                if (b.Life <= 0) continue;
                b.Life -= dt;
                if (b.Life <= 0) { b.Look.gameObject.SetActive(false); continue; }
                float k = 1 - b.Life / b.Max;
                if (b.Kind == Bloom.Fangs) { Snap(b, k); continue; }
                if (Stuff(b.Kind) == 0)
                {
                    // как он пробегает, рвётся и тает, решает шейдер: ему нужен только возраст
                    Gfx.Color(b.Look, b.Tone, new Color(Drawn(b.Kind), b.Again, 0, k));
                    b.T.localScale = Vector3.one * b.Wide;
                    b.T.rotation = b.Tilt;
                    continue;
                }
                Weave(b, k, dt);
            }
            foreach (var s in stuck)
            {
                if (s.Life <= 0) continue;
                s.Life -= dt;
                if (s.Life <= 0 || s.Foe != null && !s.Foe.Alive || s.In.Dying || s.In.Go == null || !s.In.Go.activeSelf) { s.Life = 0; s.In = null; s.Foe = null; s.T.gameObject.SetActive(false); continue; }
                Transform t = s.In.Go.transform;
                s.T.position = t.position + t.rotation * s.At;
                s.T.rotation = t.rotation * s.Turn;
                s.T.localScale = Vector3.one * (0.74f * Mathf.Clamp01(s.Life * 4)); // остриё внутри, снаружи короче, чем в полёте
            }
        }
    }
}
