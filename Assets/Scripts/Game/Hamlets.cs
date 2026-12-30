using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Показывает жизнь посёлков: жителей за работой, кур у дома и дым над трубой. Куда кто идёт, решает Hamlet из Core/Dwellers.cs,
    /// здесь только модели, жесты, звуки и слова.
    /// </summary>
    public class Hamlets
    {
        const float Talks = 4.4f, Shout = 2.4f, Blow = 2.3f, Swing = 0.62f;

        class Bird { public Transform Body, Head; public float Phase, Bow, Yaw; }

        class Home
        {
            public int Land;
            public V2 Middle;
            public Hamlet Life;
            public readonly Actor[] Bodies = new Actor[3];
            public readonly float[] Beat = new float[3];
            public readonly bool[] Met = new bool[3], Struck = new bool[3];
            public Bird[] Birds;
            public GameObject Stage;
            public bool Afraid;
            public float PuffIn;
            public int Topic;
            /// <summary>Кто из двух встретившихся сейчас говорит, сколько ещё, когда собеседник кивнёт и какая это по счёту реплика.</summary>
            public int Voice = -1, Lines;
            public float Turn, Nod;
            public Thought[] Thoughts;
        }

        readonly World world;
        readonly Transform stage;
        readonly Bars bars;
        readonly Spots spots;
        readonly Particles bits;
        readonly Sfx sfx;
        readonly Home[] homes;
        Speech speech;
        Home at;
        int who = -1;
        float said, lasts;
        string line;

        public Hamlets(World world, Transform stage, Bars bars, Spots spots, Particles bits, Sfx sfx)
        {
            this.world = world; this.stage = stage; this.bars = bars; this.spots = spots; this.bits = bits; this.sfx = sfx;
            homes = new Home[world.Map.Boards.Count];
            for (int i = 0; i < homes.Length; i++) homes[i] = new Home { Land = i, Middle = world.Map.Boards[i].At, Topic = world.Day + i };
        }

        /// <summary>Кто-то из жителей сейчас говорит вслух.</summary>
        public bool Says { get { return who >= 0; } }

        /// <summary>Кого сейчас не рисовать: стоит у самой камеры в постановочной сцене.</summary>
        public System.Predicate<V2> Aside;

        /// <summary>eye — куда смотрит камера. hush — уже говорит кто-то другой.</summary>
        public void Tick(float dt, float time, V2 eye, bool scene, bool hush)
        {
            foreach (var h in homes)
            {
                bool near = Mathf.Abs(h.Middle.x - eye.x) < 16 && h.Middle.y - eye.y > -15 && h.Middle.y - eye.y < 21;
                if (h.Land > world.OpenGates) continue;
                if (h.Life == null)
                {
                    if (!near) continue;
                    Settle(h);
                }
                if (h.Stage.activeSelf != near) h.Stage.SetActive(near);
                if (!near) { if (at == h) Quiet(); if (h.Thoughts != null) foreach (var t in h.Thoughts) t.Hide(); continue; }
                h.Life.Tick(dt, world);
                People(h, dt, time, scene, hush);
                Birds(h, dt, time);
                Smoke(h, dt);
            }
            Speak(dt, scene);
        }

        void Settle(Home h)
        {
            h.Life = world.Village(h.Land); // тот же посёлок, на который приходит ватага
            h.Middle = h.Life.Middle;
            h.Stage = new GameObject("hamlet");
            h.Stage.transform.SetParent(stage, false);
            Flock(h);
        }

        /// <summary>Всё, что можно сделать до того, как отряд подойдёт к посёлку: где там можно ходить, птицы и жители.</summary>
        public IEnumerable<System.Action> Chores(int land)
        {
            if (land < 0 || land >= homes.Length || land > world.OpenGates + 1) yield break; // посёлок за закрытыми воротами готов к мигу, когда падёт босс
            Home h = homes[land];
            yield return () => world.Village(land);
            yield return () => { if (h.Life == null) { Settle(h); h.Stage.SetActive(false); } };
            for (int k = 0; k < h.Bodies.Length; k++)
            {
                int i = k;
                yield return () => { if (h.Bodies[i] == null && h.Life != null) { Body(h, i); h.Bodies[i].Go.SetActive(false); } };
            }
        }

        // ---------- Люди ----------

        /// <summary>Чем занят житель на своём месте, по ремеслу и делу: метёт, колет, читает доску, греется, хозяйничает, играет. null — обходится жестами.</summary>
        static readonly string[][] Does =
        {
            new[] { null, null, "ReadHewer", "WarmHewer", "TendHewer", null },
            new[] { "SweepWife", null, "ReadWife", "WarmWife", "TendWife", null },
            new string[6],
        };

        Actor Body(Home h, int i)
        {
            Dweller d = h.Life.Folk[i];
            Look look = Models.Dweller(d.Trade, h.Land);
            Actor a = h.Bodies[i] = new Actor(look, Models.HeroScale * look.Scale, h.Stage.transform, "dweller");
            a.Face(d.Dir);
            return a;
        }

        void People(Home h, float dt, float time, bool scene, bool hush)
        {
            bool made = false;
            for (int i = 0; i < h.Bodies.Length; i++)
            {
                Dweller d = h.Life.Folk[i];
                Actor a = h.Bodies[i];
                if (a == null)
                {
                    if (d.Inside || made) continue; // не больше одной новой модели за кадр
                    made = true;
                    a = Body(h, i);
                }
                // Под свесом крыши человек в полный рост протыкал бы её шапкой: из дверей он вырастает, а на пороге его не видно
                float step = Mathf.Clamp01((V2.Dist(d.Pos, h.Life.Door) - 0.28f) / 0.5f);
                bool away = d.Inside || step <= 0 || Aside(d.Pos);
                a.Grown = step * (2 - step);
                if (a.Go.activeSelf == away) { a.Go.SetActive(!away); a.Face(d.Dir); }
                if (d.Inside) { h.Met[i] = false; continue; }

                string does = d.Works ? Does[(int)d.Trade][(int)d.Stop.Errand] : null;
                a.Tick(dt, d.Pos, d.Dir, d.Pace > 0, d.Pace, time, false, does != null ? a.Clip(does) : null);
                spots.Add(d.Pos, 0.62f * a.Look.Scale);
                if (d.Works) Work(h, i, a, d, dt); else { h.Beat[i] = 0.5f; h.Struck[i] = true; }

                if (d.Greets && !h.Met[i])
                {
                    bool saved = d.Thanks > 0;
                    if (saved) a.Cheer(); else a.Gesture(a.Look.Wave);
                    if (saved) { if (who < 0 && !scene && !world.Dead) Say(h, i, Gossip.Thanks(d.Trade), Talks); }
                    else if (who < 0 && !hush && !scene && !world.InCombat && !world.Dead) Say(h, i, Gossip.Line(h.Life, d.Trade, world, h.Topic++), Talks);
                }
                h.Met[i] = d.Greets;
            }

            Chat(h, dt, time, scene);

            bool afraid = h.Life.Scared;
            if (afraid && !h.Afraid && !scene)
                for (int i = 0; i < h.Bodies.Length; i++)
                    if (h.Bodies[i] != null && !h.Life.Folk[i].Inside) { Say(h, i, Gossip.Alarm(h.Life), Shout); break; }
            h.Afraid = afraid;
        }

        /// <summary>О чём болтают: картинки по ремеслу. who и lord — зверь и хозяин этой земли.</summary>
        static readonly string[][] Themes = { new[] { "chop", "who", "fire", "moon" }, new[] { "heart", "lord", "chest", "fire" }, new[] { "lord", "paw", "star", "pet_cub" } };
        static readonly string[] Beasts = { "who_wolf", "who_boar", "who_snowwolf", "who_scorpion", "who_hound", "who_ghost" };

        /// <summary>Двое остановились поболтать: говорят по очереди, рассказчик машет руками, слушатель кивает, над говорящим картинка.</summary>
        void Chat(Home h, float dt, float time, bool scene)
        {
            int a = -1, b = -1;
            for (int i = 0; i < h.Bodies.Length; i++) if (h.Life.Folk[i].With != null && h.Bodies[i] != null) { if (a < 0) a = i; else b = i; }
            if (b < 0)
            {
                if (h.Voice >= 0) { h.Bodies[h.Voice].Says = 0; h.Voice = -1; }
                a = -1;
            }
            else
            {
                h.Turn -= dt;
                if (h.Voice < 0 || h.Turn <= 0)
                {
                    if (h.Voice >= 0) h.Bodies[h.Voice].Says = 0;
                    h.Voice = h.Voice < 0 ? (Random.value < 0.5f ? a : b) : h.Voice == a ? b : a;
                    h.Turn = 2.1f + Random.value * 0.5f;
                    h.Nod = 0.8f + Random.value * 0.5f;
                    Actor who = h.Bodies[h.Voice];
                    who.Gesture(who.Look.Tells[h.Lines++ / 2 % who.Look.Tells.Length]);
                }
                Actor hears = h.Bodies[h.Voice == a ? b : a];
                if (h.Nod > 0 && (h.Nod -= dt) <= 0) hears.Gesture(hears.Look.Hears);
                h.Bodies[h.Voice].Says = h.Turn > 0.5f ? Lips(time) : 0;
            }
            if (h.Thoughts == null) { if (h.Voice < 0) return; h.Thoughts = new[] { new Thought(bars), new Thought(bars), new Thought(bars) }; }
            for (int i = 0; i < h.Thoughts.Length; i++)
            {
                if (h.Bodies[i] == null) continue;
                bool says = i == h.Voice && h.Turn > 0.3f && !scene && !world.InCombat && !world.Dead && !Aside(h.Life.Folk[i].Pos);
                h.Thoughts[i].Tick(says ? Theme(h, i) : null, bars.ToUi(Gfx.W(h.Life.Folk[i].Pos, h.Bodies[i].Tall + 0.05f)), dt);
            }
        }

        string Theme(Home h, int i)
        {
            string[] all = Themes[(int)h.Life.Folk[i].Trade];
            string t = all[(h.Lines + h.Land) % all.Length];
            return t == "who" ? Beasts[h.Land] : t == "lord" ? "lord_" + h.Life.Master.Id : t;
        }

        /// <summary>Насколько открыт рот говорящего в этот миг.</summary>
        static float Lips(float time) { return Mathf.Abs(Mathf.Sin(time * 9.5f) * Mathf.Sin(time * 5.3f)); }

        void Work(Home h, int i, Actor a, Dweller d, float dt)
        {
            h.Beat[i] -= dt;
            Errand e = d.Stop.Errand;
            if (e == Errand.Chop)
            {
                V2 block = d.Stop.Look;
                if (h.Beat[i] <= 0) { h.Beat[i] = Blow; h.Struck[i] = false; a.Act("SplitHewer", Swing); }
                if (h.Struck[i] || h.Beat[i] > Blow - Swing) return;
                h.Struck[i] = true;
                bool stone = h.Land == 1 || h.Land == 4;
                float loud = Mathf.Clamp01(1.15f - V2.Dist(block, world.Pos) / 11f);
                if (loud > 0.05f) sfx.Play(stone ? "tink" : "chop", block, stone ? 0.8f : 1.1f, loud * 0.4f);
                Color chip = stone ? MeshKit.Hex(0xCBBFA8) : MeshKit.Hex(0xE2C08A);
                for (int n = 0; n < 6; n++)
                {
                    float w = Random.value * Mathf.PI * 2, r = 0.6f + Random.value * 1.3f;
                    bits.Emit(Particles.Chip, Particles.Pose.Camera, Gfx.W(block, stone ? 0.55f : 0.75f), new Vector3(Mathf.Cos(w) * r, 1.4f + Random.value * 1.5f, Mathf.Sin(w) * r), 0.45f + Random.value * 0.25f, 0.07f, 0.03f, chip, chip, false, 7, 0, w, 6);
                }
                return;
            }
            if (e == Errand.Play)
            {
                if (h.Beat[i] > 0) return;
                h.Beat[i] = 1.5f + Random.value;
                float mood = Random.value;
                if (mood < 0.2f) a.Cheer(); else a.Gesture(mood < 0.65f ? "FenceKid" : "SpinKid");
                return;
            }
            if (h.Beat[i] > 0) return;
            h.Beat[i] = 5f + Random.value * 4;
            a.Fidget();
        }

        // ---------- Слова ----------

        void Say(Home h, int i, string words, float seconds) { at = h; who = i; line = words; said = 0; lasts = seconds; }

        void Quiet() { if (who >= 0 && at != null && at.Bodies[who] != null) at.Bodies[who].Says = 0; who = -1; at = null; if (speech != null) speech.Show(false); }

        void Speak(float dt, bool scene)
        {
            if (who < 0) return;
            said += dt;
            if (said >= lasts || scene || at.Life.Folk[who].Inside) { Quiet(); return; }
            if (speech == null) speech = new Speech(bars);
            Actor a = at.Bodies[who];
            a.Says = said < lasts * 0.7f ? Lips(said) : 0;
            speech.Show(true);
            V2 stands = at.Life.Folk[who].Pos;
            speech.Say(line, bars.ToUi(Gfx.W(stands, a.Tall + 0.3f)), bars.ToUi(Gfx.W(stands)), said, lasts);
        }

        // ---------- Куры ----------

        /// <summary>Куры трёх мастей на каждую землю.</summary>
        static readonly int[] Coats =
        {
            0xFFFDF6, 0xC97F48, 0xE9B85C, 0xE9E2D6, 0x9AA0AC, 0xB98A5E, 0xFFFFFF, 0xDDE8F4, 0xC9B49C,
            0xE8B45A, 0xFFF3DC, 0xB8683E, 0x5A4A50, 0xC4553A, 0x8A6A5A, 0x4A4452, 0x6E6A78, 0xB9B2C4,
        };

        void Flock(Home h)
        {
            h.Birds = new Bird[h.Life.Hens.Count];
            for (int i = 0; i < h.Birds.Length; i++)
            {
                Color coat = MeshKit.Hex(Coats[(h.Land * 3 + i) % Coats.Length]);
                MeshRenderer body = Gfx.Make("hen", Models.Env("hen_body").Mesh, Gfx.Lit, h.Stage.transform), head = Gfx.Make("head", Models.Env("hen_head").Mesh, Gfx.Lit, body.transform);
                Gfx.Color(body, coat, Color.clear);
                Gfx.Color(head, coat, Color.clear);
                body.transform.localScale = Vector3.one * (i == 0 ? 1.3f : 1.15f);
                head.transform.localPosition = new Vector3(0, 0.27f, 0.11f);
                h.Birds[i] = new Bird { Body = body.transform, Head = head.transform, Phase = i * 1.7f };
            }
        }

        void Birds(Home h, float dt, float time)
        {
            for (int i = 0; i < h.Birds.Length; i++)
            {
                Hen hen = h.Life.Hens[i];
                Bird b = h.Birds[i];
                bool flees = hen.Pace > 2;
                if (flees && b.Phase < 100)
                {
                    b.Phase += 1000; // испугалась только что
                    sfx.Play("cluck", hen.Pos, 1f + i * 0.09f, 0.45f);
                    for (int n = 0; n < 4; n++) bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(hen.Pos, 0.3f), new Vector3(Random.value - 0.5f, 0.8f + Random.value * 0.5f, Random.value - 0.5f), 0.8f, 0.1f, 0.05f, new Color(1, 0.98f, 0.92f, 0.9f), new Color(1, 0.98f, 0.92f, 0), false, 0.6f);
                }
                if (!flees && b.Phase >= 100) b.Phase -= 1000;
                float step = time * (flees ? 26 : 11) + b.Phase, hop = hen.Pace > 0 ? Mathf.Abs(Mathf.Sin(step * 0.5f)) * (flees ? 0.13f : 0.025f) : 0;
                b.Bow = Mathf.MoveTowards(b.Bow, hen.Pecks ? 1 : 0, dt * 4);
                float peck = b.Bow * (0.72f + 0.28f * Mathf.Sin(time * 9 + b.Phase));
                b.Body.position = Gfx.W(hen.Pos, hop);
                b.Yaw = Mathf.LerpAngle(b.Yaw, Mathf.Atan2(hen.Dir.x, hen.Dir.y) * Mathf.Rad2Deg, 1 - Mathf.Exp(-dt * 12));
                b.Body.rotation = Quaternion.Euler(b.Bow * 16, b.Yaw, hen.Pace > 0 ? Mathf.Sin(step * 0.5f) * 6 : 0);
                b.Head.localRotation = Quaternion.Euler(peck * 105 + (hen.Pace > 0 ? Mathf.Sin(step) * 9 : 0), 0, 0);
                spots.Add(hen.Pos, 0.24f);
            }
        }

        // ---------- Дым ----------

        void Smoke(Home h, float dt)
        {
            if (h.Life.FlueUp <= 0 || !world.Lit[h.Life.Hearth]) return;
            h.PuffIn -= dt;
            if (h.PuffIn > 0) return;
            h.PuffIn = 0.24f;
            float r = Random.value, a = r * Mathf.PI * 2;
            Vector3 mouth = Gfx.W(h.Life.Flue, h.Life.FlueUp) + new Vector3(Mathf.Cos(a) * 0.05f, 0, Mathf.Sin(a) * 0.05f);
            Color c = h.Land == 4 ? new Color(0.24f, 0.2f, 0.22f, 0.4f) : h.Land == 5 ? new Color(0.62f, 0.72f, 0.68f, 0.3f) : new Color(0.9f, 0.9f, 0.93f, 0.34f);
            bits.Emit(Particles.Puff, Particles.Pose.Camera, mouth, new Vector3(0.22f + r * 0.16f, 0.62f + r * 0.2f, 0.06f), 2.8f, 0.22f, 1.05f, c, new Color(c.r, c.g, c.b, 0), false, 0, 0, a, 0.3f);
            if (h.Land == 4 && r < 0.4f) bits.Emit(Particles.Spark, Particles.Pose.Along, mouth, new Vector3(Mathf.Cos(a) * 0.4f, 1.6f + r * 2, Mathf.Sin(a) * 0.4f), 0.7f, 0.12f, 0.03f, new Color(1f, 0.85f, 0.5f, 1f), new Color(1f, 0.35f, 0.08f, 0.4f), true, 2);
        }
    }
}
