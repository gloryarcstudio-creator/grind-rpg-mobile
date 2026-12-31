using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Вид добычи: щепки и осколки от ударов, отбитые ветви и глыбы, падение дерева с пылью, пенёк на его месте
    /// и то, что нарубили: брёвна, самородки и кристаллы подпрыгивают и летят к отряду.
    /// Сами модели стоят в одном списке с врагами, правила описаны в Core/Growths.cs.
    /// Клетки пленников ломаются здесь же: сначала отлетают решётки, последний удар сносит всё, на месте остаются обломки.
    /// Кто сидит внутри, см. Captives.cs.
    /// </summary>
    public class Thicket
    {
        public class Kind
        {
            /// <summary>Звуки удара и падения и их высота.</summary>
            public string Hit, Fall;
            public float Pitch = 1;
            /// <summary>Цвет щепок и цвет того, что сыплется сверху.</summary>
            public Color Chip, Leaf;
            /// <summary>Падает целиком в сторону от отряда. Руда и лёд разваливаются на месте.</summary>
            public bool Topples;
            /// <summary>Через сколько секунд после последнего удара верхушка касается земли.</summary>
            public float Lands;
            /// <summary>Кости, которые отбивают по одной, пока здоровье убывает. Последний удар сносит всё, что осталось.</summary>
            public string[] Parts;
            /// <summary>Сколько последних кусков из Parts держится до последнего удара.</summary>
            public int Holds;
            /// <summary>Очертания щепок.</summary>
            public Crumb Cut = Crumb.Splinter;
            /// <summary>Размер того, что нарубили: модель env/loot_ИМЯ.</summary>
            public float Loot = 1;
            /// <summary>На сколько градусов клонится перед падением.</summary>
            public float Bends;
        }

        static readonly Dictionary<string, Kind> kinds = new Dictionary<string, Kind>
        {
            { "fir", new Kind { Hit = "chop", Fall = "timber", Chip = MeshKit.Hex(0xE8B878), Leaf = MeshKit.Hex(0x6FBF55), Topples = true, Lands = 0.74f, Parts = new[] { "L0", "L3", "L2", "L1" }, Bends = 9, Loot = 1.1f } },
            { "copper", new Kind { Hit = "clink", Fall = "rubble", Chip = MeshKit.Hex(0xF08A3C), Leaf = MeshKit.Hex(0x74869A), Lands = 0.55f, Parts = new[] { "Dd", "Cc", "Ee", "Bb" }, Cut = Crumb.Rock, Loot = 0.85f } },
            { "rime", new Kind { Hit = "tink", Fall = "shatter", Chip = MeshKit.Hex(0xBFEFFF), Leaf = MeshKit.Hex(0xB9A2FF), Lands = 0.55f, Parts = new[] { "Dd", "Cc", "Bb" }, Cut = Crumb.Shard } },
            { "bloom", new Kind { Hit = "squish", Fall = "timber", Pitch = 1.25f, Chip = MeshKit.Hex(0xA8D872), Leaf = MeshKit.Hex(0xFF5C9A), Topples = true, Lands = 0.74f, Parts = new[] { "ArmR", "ArmL" }, Cut = Crumb.Rock, Bends = 6 } },
            { "glass", new Kind { Hit = "clink", Fall = "shatter", Pitch = 0.78f, Chip = MeshKit.Hex(0x6A41C0), Leaf = MeshKit.Hex(0xFF7A2E), Lands = 0.55f, Parts = new[] { "Dd", "Cc", "Bb" }, Cut = Crumb.Shard } },
            { "shroom", new Kind { Hit = "squish", Fall = "fall", Pitch = 0.8f, Chip = MeshKit.Hex(0xD8E4DC), Leaf = MeshKit.Hex(0x7FFFE0), Topples = true, Lands = 0.65f, Parts = new[] { "S2", "S1" }, Cut = Crumb.Rag, Bends = 7, Loot = 0.9f } },
        };

        static readonly string[] walls = { "A1", "C1", "Top", "F1", "F2", "A2", "C2", "Back" };

        /// <summary>Клетка каждой земли: дерево, железо, лёд, бамбук, кованые прутья и кости.</summary>
        static readonly Kind[] cages =
        {
            new Kind { Hit = "chop", Fall = "snap", Chip = MeshKit.Hex(0xE8B878), Leaf = MeshKit.Hex(0xC99A5E), Parts = walls, Holds = 4 },
            new Kind { Hit = "clink", Fall = "rattle", Pitch = 0.9f, Chip = MeshKit.Hex(0x9AA6B8), Leaf = MeshKit.Hex(0xA8663A), Parts = walls, Holds = 4, Cut = Crumb.Plate },
            new Kind { Hit = "tink", Fall = "shatter", Chip = MeshKit.Hex(0xBFEFFF), Leaf = MeshKit.Hex(0xF4FAFF), Parts = walls, Holds = 4, Cut = Crumb.Shard },
            new Kind { Hit = "chop", Fall = "snap", Pitch = 1.3f, Chip = MeshKit.Hex(0xE6CC7E), Leaf = MeshKit.Hex(0xF0DCA0), Parts = walls, Holds = 4 },
            new Kind { Hit = "clink", Fall = "rattle", Pitch = 0.7f, Chip = MeshKit.Hex(0x4A4C5C), Leaf = MeshKit.Hex(0xC25A2C), Parts = walls, Holds = 4, Cut = Crumb.Plate },
            new Kind { Hit = "bone", Fall = "bones", Pitch = 0.85f, Chip = MeshKit.Hex(0xE4D8BE), Leaf = MeshKit.Hex(0xB8AC92), Parts = walls, Holds = 4, Cut = Crumb.Bone },
        };

        class Fall { public Enemy Who; public V2 Way; public float In; }

        readonly World world;
        readonly Fx fx;
        readonly Sfx sfx;
        readonly Transform stage;
        readonly Dictionary<int, V2> lean = new Dictionary<int, V2>();
        readonly Dictionary<int, GameObject> stumps = new Dictionary<int, GameObject>();
        readonly List<Fall> falls = new List<Fall>();
        /// <summary>Всё, что можно разобрать по частям.</summary>
        List<Enemy> whole;
        /// <summary>Сколько трясти камеру: дерево только что ударилось о землю.</summary>
        public float Shake;

        public Thicket(World world, Fx fx, Sfx sfx, Transform stage) { this.world = world; this.fx = fx; this.sfx = sfx; this.stage = stage;
            for (int i = 0; i < chunks.Length; i++) { var r = Gfx.Make("hewn", null, Gfx.Lit, stage); r.gameObject.SetActive(false); chunks[i] = new Chunk { Look = r, T = r.transform }; }
            for (int i = 0; i < goods.Length; i++) { var r = Gfx.Make("good", null, Gfx.Lit, stage); r.gameObject.SetActive(false); goods[i] = new Good { Look = r, T = r.transform }; }
        }

        /// <summary>Разбирается ли по частям: добыча и клетки.</summary>
        public static bool Takes(EnemyDef d) { return d.Rooted || d.Body == Body.Cage; }
        public static Kind Of(EnemyDef d) { return d.Rooted ? kinds[d.Id] : cages[d.Land]; }
        static StaticModel Left(EnemyDef d) { return Models.Env(d.Rooted ? "left_" + d.Id : "left_cage" + d.Land); }

        /// <summary>Куда добыча повёрнута: сначала лицом к камере, каждая чуть по-своему, а после удара от того, кто рубит.</summary>
        public V2 Lean(Enemy e)
        {
            V2 way;
            if (lean.TryGetValue(e.Index, out way)) return way;
            float a = (e.Index * 47 % 100 / 100f - 0.5f) * 1.7f;
            return lean[e.Index] = new V2(Mathf.Sin(a), -Mathf.Cos(a));
        }

        /// <summary>Сколько кусков уже должно быть отбито: они уходят поровну, пока убывает здоровье.</summary>
        static int Gone(Enemy e, Kind k) { int early = k.Parts.Length - k.Holds; return e.Hp <= 0 ? k.Parts.Length : Mathf.Clamp((int)((1 - e.Hp / e.MaxHp) * (early + 1)), 0, early); }

        /// <summary>Приводит тело к тому, сколько у добычи здоровья: недорубленная постояла, и ветви отросли.</summary>
        public void Trim(Enemy e, Actor body)
        {
            Kind k = Of(e.Def);
            int want = Gone(e, k), now;
            body.Stoop = k.Bends * (1 - e.Hp / e.MaxHp);
            if (!broken.TryGetValue(e.Index, out now)) now = 0;
            if (now == want && ReferenceEquals(Dressed(e), body)) return;
            if (now > want && e.Hp < e.MaxHp) return; // ещё отрастает
            broken[e.Index] = want;
            bodies[e.Index] = body;
            body.Chip(k.Parts, want);
        }

        Actor Dressed(Enemy e) { Actor a; return bodies.TryGetValue(e.Index, out a) ? a : null; }

        /// <summary>Возвращает, сколько кусков отлетело от этого удара.</summary>
        public int Strike(Enemy e, Actor body, V2 push, bool crit)
        {
            int off = 0;
            Kind k = Of(e.Def);
            if (k.Topples) lean[e.Index] = push;
            Vector3 at = Gfx.W(e.Pos - push * (e.Def.Radius * 0.7f), 0.75f);
            fx.Chips(at, push, k.Chip, k.Cut, crit ? 9 : 5);
            Scatter(Gfx.W(e.Pos, Models.Enemy(e.Def).Height * 0.62f), k.Leaf, (crit ? 7 : 4) - (k.Holds > 0 ? 2 : 0), 0.5f, 0.5f);
            if (body != null)
            {
                int now, want = Gone(e, k);
                if (!broken.TryGetValue(e.Index, out now)) now = 0;
                for (int i = now; i < want; i++) Knock(e, k, i, body, push, crit);
                off = want - now;
                if (off > 0) { broken[e.Index] = want; bodies[e.Index] = body; if (e.Hp > 0 || k.Holds == 0) body.Chip(k.Parts, want); }
                body.Stoop = k.Bends * (1 - Mathf.Max(0, e.Hp) / e.MaxHp);
            }
            sfx.Play(k.Hit, e.Pos, k.Pitch);
            return off;
        }

        /// <summary>Клетка разлетелась: куски уже в воздухе, вместо неё сразу стоят обломки.</summary>
        public void Smash(Enemy e, Actor body)
        {
            Kind k = Of(e.Def);
            V2 push = (e.Pos - world.Pos).Norm;
            int now;
            if (!broken.TryGetValue(e.Index, out now)) now = 0;
            broken[e.Index] = k.Parts.Length;
            if (body != null)
            {
                for (int i = now; i < k.Parts.Length; i++) Knock(e, k, i, body, push, true); // сломали не ударом: ядом или огнём
                body.Die();
                body.Go.SetActive(false);
            }
            fx.Chips(Gfx.W(e.Pos, 0.9f), push, k.Chip, k.Cut, 14);
            if (k.Holds <= 0) Scatter(Gfx.W(e.Pos, 1.2f), k.Leaf, 6, 0.7f, 0.9f);
            fx.Dust(Gfx.W(e.Pos, 0.2f), GameRoot.DustColor(e.Pos), 9, 2.2f, 1f);
            Shake = Mathf.Max(Shake, 0.32f);
            sfx.Play(k.Fall, e.Pos, k.Pitch);
            sfx.Play("thud", e.Pos, 1.1f, 0.7f);
        }

        public void Fell(Enemy e, Actor body)
        {
            Kind k = Of(e.Def);
            if (body != null) body.Topple();
            V2 way = Lean(e);
            falls.Add(new Fall { Who = e, Way = way, In = k.Lands });
            fx.Chips(Gfx.W(e.Pos, 0.6f), way, k.Chip, k.Cut, 12);
            sfx.Play(k.Fall, e.Pos, k.Pitch);
        }

        /// <summary>Листья, иней или искры медленно сыплются вниз.</summary>
        void Scatter(Vector3 at, Color c, int count, float wide, float up)
        {
            if (Quality.Level == Quality.Fast) count = (count + 1) / 2;
            for (int i = 0; i < count; i++)
            {
                float a = Random.value * 6.28f, r = wide * (0.4f + Random.value * 0.6f), size = 0.1f + Random.value * 0.09f;
                Color tint = MeshKit.Shade(c, 0.85f + Random.value * 0.4f);
                fx.Bits.Emit(Particles.Chip, Particles.Pose.Camera, at + new Vector3(Mathf.Cos(a) * r, Random.value * up, Mathf.Sin(a) * r), new Vector3(Mathf.Cos(a) * 0.7f, 0.5f + Random.value * 0.6f, Mathf.Sin(a) * 0.7f),
                    0.7f + Random.value * 0.5f, size, size * 0.3f, tint, new Color(tint.r, tint.g, tint.b, 0), false, 2.6f, 0.4f, Random.value * 6);
            }
        }

        /// <summary>to — куда летит нарубленное: середина отряда.</summary>
        public void Tick(float dt, float time, V2 eye, Vector3 to)
        {
            foreach (var c in chunks) if (c.Life > 0) Tumble(c, dt);
            foreach (var g in goods) if (g.Way != Way.Hidden) Carry(g, dt, time, to);
            for (int i = falls.Count - 1; i >= 0; i--)
            {
                Fall f = falls[i];
                f.In -= dt;
                if (f.In > 0) continue;
                falls.RemoveAt(i);
                Land(f);
            }
            if (whole == null) whole = world.Enemies.FindAll(e => Takes(e.Def));
            foreach (var e in whole)
            {
                bool shown = !e.Alive && Mathf.Abs(e.Home.x - eye.x) < 10 && e.Home.y - eye.y > -11 && e.Home.y - eye.y < 17;
                GameObject stump;
                if (!stumps.TryGetValue(e.Index, out stump))
                {
                    if (!shown) continue;
                    stump = Gfx.Make("stump", Left(e.Def).Mesh, Gfx.Solid, stage).gameObject;
                    stump.transform.position = Gfx.W(e.Home);
                    V2 way = e.Def.Rooted ? Lean(e) : e.Dir;
                    stump.transform.rotation = Quaternion.Euler(0, Mathf.Atan2(way.x, way.y) * Mathf.Rad2Deg, 0);
                    stumps[e.Index] = stump;
                }
                if (stump.activeSelf != shown) stump.SetActive(shown);
            }
        }

        /// <summary>Верхушка ударилась о землю: пыль вдоль ствола и то, что с неё осыпалось.</summary>
        void Land(Fall f)
        {
            Kind k = Of(f.Who.Def);
            float tall = Models.Enemy(f.Who.Def).Height;
            for (int i = 0; i < 3; i++)
            {
                V2 at = k.Topples ? f.Who.Pos + f.Way * (tall * (0.3f + i * 0.28f)) : f.Who.Pos + new V2(Mathf.Sin(i * 2.1f), Mathf.Cos(i * 2.1f)) * 0.6f;
                fx.Dust(Gfx.W(at, 0.15f), GameRoot.DustColor(at), 4, 1.7f, 0.85f);
                Scatter(Gfx.W(at, 0.3f), k.Leaf, 6, 0.45f, 0.5f);
            }
            if (k.Topples) sfx.Play("thud", f.Who.Pos, 0.8f, 0.8f);
            Shake = Mathf.Max(Shake, 0.18f);
            Yield(f, k, tall);
        }

        // ---------- Отбитые куски ----------

        class Piece { public Mesh Mesh; public Vector3 At; public float Wide; }
        class Chunk { public Transform T; public MeshRenderer Look; public Vector3 At, V, Spin; public Quaternion Turn; public float Life, Floor, Size; public bool Down, Leafy; public Color Leaf; }

        const float Gravity = 13, Shrink = 0.4f;
        readonly Chunk[] chunks = new Chunk[20];
        int nextChunk, nextGood;
        static readonly Dictionary<string, Piece> pieces = new Dictionary<string, Piece>();
        readonly Dictionary<int, int> broken = new Dictionary<int, int>();
        readonly Dictionary<int, Actor> bodies = new Dictionary<int, Actor>();

        static Piece PieceOf(Look look, string bone)
        {
            Piece p;
            string key = look.File + bone;
            if (pieces.TryGetValue(key, out p)) return p;
            p = new Piece();
            p.Mesh = ModelFiles.Piece(look.Model, look.Model.Find(bone), out p.At, out p.Wide);
            return pieces[key] = p;
        }

        /// <summary>Всё, что понадобится от первого удара до последнего: облики без ветвей, сами ветви, добыча и пенёк. Готовится заранее по одному.</summary>
        public static IEnumerable<System.Action> Prepare(EnemyDef d)
        {
            Kind k = Of(d);
            Look look = Models.Enemy(d);
            for (int i = 1; i <= k.Parts.Length; i++)
            {
                int gone = i;
                if (gone <= k.Parts.Length - k.Holds || k.Holds == 0)
                {
                    yield return () => look.Chipped(k.Parts, gone).Get(look.Fit);
                    yield return () => look.Chipped(k.Parts, gone).Get(Part.Shade);
                }
                yield return () => PieceOf(look, k.Parts[gone - 1]);
            }
            if (d.Rooted) yield return () => Models.Env("loot_" + d.Id);
            yield return () => Left(d);
        }

        /// <summary>Кусок отрывается там, где рос, и летит прочь от удара и от ствола.</summary>
        void Knock(Enemy e, Kind k, int part, Actor body, V2 push, bool crit)
        {
            Piece p = PieceOf(body.Look, k.Parts[part]);
            Chunk c = chunks[nextChunk = (nextChunk + 1) % chunks.Length];
            Transform bone = body.Joint(k.Parts[part]);
            c.Turn = bone.rotation;
            c.Size = e.Def.Scale;
            c.At = bone.position + c.Turn * p.At * c.Size;
            Vector3 away = c.At - Gfx.W(e.Pos);
            away.y = 0;
            away = away.normalized;
            float hard = (crit ? 1.35f : 1) * (0.85f + Random.value * 0.4f);
            c.V = (away * 2.1f + new Vector3(push.x, 0, push.y) * 0.9f) * hard + new Vector3(0, (k.Topples ? 1.8f : 3.4f) * hard, 0);
            c.Spin = new Vector3(away.z, (Random.value - 0.5f) * 1.2f, -away.x) * ((170 + Random.value * 190) * (k.Topples ? 0.4f : 1)); // ветвь тяжёлая: ложится светлой стороной вверх
            c.Floor = Mathf.Max(0.05f, p.Wide * 0.8f) * c.Size;
            c.Life = (k.Holds > 0 ? 1.5f : 2.3f) + Random.value * 0.9f;
            c.Down = false;
            c.Leafy = k.Topples;
            c.Leaf = k.Leaf;
            c.Look.GetComponent<MeshFilter>().sharedMesh = p.Mesh;
            c.Look.sharedMaterial = body.Look.Model.Inked ? Gfx.Painted(body.Look.Model.Name, false) : Gfx.Lit;
            c.Look.gameObject.SetActive(true);
            Pose(c);
            if (k.Holds > 0) fx.Chips(c.At, push, k.Leaf, k.Cut, 3); // клетка колется на щепки, крошка тут похожа на камни
            else Scatter(c.At, k.Leaf, crit ? 8 : 5, 0.35f, 0.4f);
        }

        void Tumble(Chunk c, float dt)
        {
            c.Life -= dt;
            if (c.Life <= 0) { c.Look.gameObject.SetActive(false); return; }
            if (!c.Down)
            {
                c.V.y -= Gravity * dt;
                c.At += c.V * dt;
                c.Turn = Quaternion.Euler(c.Spin * dt) * c.Turn;
                if (c.At.y < c.Floor && c.V.y < 0)
                {
                    c.At.y = c.Floor;
                    float fell = -c.V.y;
                    if (fell > 2) fx.Dust(new Vector3(c.At.x, 0.1f, c.At.z), GameRoot.DustColor(new V2(c.At.x, c.At.z)), 2, 0.9f, 0.5f);
                    if (fell > 2 && c.Leafy) Scatter(c.At, c.Leaf, 3, 0.3f, 0.2f);
                    c.V = new Vector3(c.V.x * 0.5f, fell > 1.5f ? fell * 0.34f : 0, c.V.z * 0.5f);
                    c.Spin = c.Spin * 0.4f;
                    c.Down = fell <= 1.5f;
                }
            }
            Pose(c);
        }

        static void Pose(Chunk c)
        {
            float left = Mathf.Clamp01(c.Life / Shrink);
            c.T.position = new Vector3(c.At.x, c.At.y - (1 - left) * c.Floor, c.At.z);
            c.T.rotation = c.Turn;
            c.T.localScale = Vector3.one * Mathf.Max(0.001f, c.Size * left);
        }

        // ---------- Нарубленное ----------

        enum Way { Hidden, Air, Ground, Home }
        class Good { public Transform T; public MeshRenderer Look; public Vector3 At, V, From, Spin; public Quaternion Turn; public float Size, Wait, Fly, Born; public Color Tone; public Way Way; }

        readonly Good[] goods = new Good[15];
        const float FlyTime = 0.46f;

        /// <summary>Ствол распадается на брёвна вдоль того, как лежал, руда выбрасывает самородки вверх.</summary>
        void Yield(Fall f, Kind k, float tall)
        {
            Mesh mesh = Models.Env("loot_" + f.Who.Def.Id).Mesh;
            int count = Quality.Level == Quality.Fast ? 2 : 3;
            for (int i = 0; i < count; i++)
            {
                Good g = goods[nextGood = (nextGood + 1) % goods.Length];
                float a = (i + Random.value * 0.5f) * Mathf.PI * 2 / count;
                V2 side = new V2(Mathf.Cos(a), Mathf.Sin(a)), at = k.Topples ? f.Who.Pos + f.Way * (tall * (0.24f + 0.24f * i)) : f.Who.Pos + side * 0.25f;
                float cross = i % 2 == 0 ? 0.7f : -0.7f;
                g.At = Gfx.W(at, k.Topples ? 0.3f : 0.6f);
                g.V = k.Topples ? new Vector3(f.Way.y * cross, 3.9f + Random.value * 0.8f, -f.Way.x * cross) : new Vector3(side.x * 1.5f, 4.6f + Random.value, side.y * 1.5f);
                g.Turn = Quaternion.Euler(0, Mathf.Atan2(f.Way.x, f.Way.y) * Mathf.Rad2Deg + 90 + (Random.value - 0.5f) * 40, 0);
                g.Spin = new Vector3((Random.value - 0.5f) * 500, 200 + Random.value * 260, (Random.value - 0.5f) * 300);
                g.Size = k.Loot * (0.92f + Random.value * 0.16f);
                g.Wait = 0.62f + i * 0.13f;
                g.Fly = g.Born = 0;
                g.Tone = Color.Lerp(k.Chip, Color.white, 0.25f);
                g.Way = Way.Air;
                g.Look.GetComponent<MeshFilter>().sharedMesh = mesh;
                g.Look.gameObject.SetActive(true);
            }
        }

        void Carry(Good g, float dt, float time, Vector3 to)
        {
            g.Born += dt;
            if (g.Way != Way.Home && (g.Wait -= dt) <= 0) { g.Way = Way.Home; g.From = g.At; }
            if (g.Way == Way.Air)
            {
                g.V.y -= Gravity * dt;
                g.At += g.V * dt;
                g.Turn = Quaternion.Euler(g.Spin * dt) * g.Turn;
                float floor = 0.16f * g.Size;
                if (g.At.y < floor && g.V.y < 0)
                {
                    g.At.y = floor;
                    if (g.V.y > -2) g.Way = Way.Ground;
                    g.V = new Vector3(g.V.x * 0.5f, -g.V.y * 0.38f, g.V.z * 0.5f);
                    g.Spin = g.Spin * 0.4f;
                }
            }
            else if (g.Way == Way.Home)
            {
                g.Fly += dt / FlyTime;
                float k = Mathf.Clamp01(g.Fly);
                g.At = Vector3.Lerp(g.From, to, k * k) + new Vector3(0, Mathf.Sin(k * Mathf.PI) * 1.1f, 0);
                g.Turn = Quaternion.Euler(0, 540 * dt, 0) * g.Turn;
                if (Random.value < dt * 36) fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, g.At, Vector3.zero, 0.3f, 0.26f, 0.04f, new Color(g.Tone.r, g.Tone.g, g.Tone.b, 0.7f), new Color(g.Tone.r, g.Tone.g, g.Tone.b, 0), true);
                if (k >= 1 || (to - g.From).magnitude > 20)
                {
                    g.Way = Way.Hidden;
                    g.Look.gameObject.SetActive(false);
                    fx.Bits.Emit(Particles.Star, Particles.Pose.Camera, to, Vector3.zero, 0.22f, 0.3f, 0.7f, new Color(1, 1, 1, 1), new Color(g.Tone.r, g.Tone.g, g.Tone.b, 0), true, 0, 0, Random.value * 6);
                    sfx.Play("pick", 0.75f + Random.value * 0.1f, 0.35f);
                    return;
                }
            }
            float pop = Mathf.Clamp01(g.Born / 0.12f), size = g.Size * pop * (g.Way == Way.Home ? 1 - 0.55f * Mathf.Clamp01(g.Fly) : 1);
            g.T.position = g.At;
            g.T.rotation = g.Turn;
            g.T.localScale = Vector3.one * Mathf.Max(0.001f, size);
        }
    }
}
