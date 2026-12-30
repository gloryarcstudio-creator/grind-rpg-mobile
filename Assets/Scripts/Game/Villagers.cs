using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Жители у очагов. Пока огонь не горит, сидят в темноте; у горящего встают, машут, когда есть дело,
    /// а если дела нет, вслух дают советы.
    /// </summary>
    public class Villagers
    {
        const float Sees = 6f, Hears = 4.4f, Chatter = 5.5f, Pause = 4f;

        class One
        {
            public FolkDef Def;
            public V2 At, Fire;
            public Actor Body;
            public RectTransform Mark, Name;
            public CanvasGroup NameLook;
            public float NameWide;
            public Image MarkLook;
            public Speech Words;
            public bool Lit;
            public float Wave = 0.6f, Say = 0.5f, Cheer, Own = 2 + Random.value * 5;
            public int Hint, Tell;
            public bool Speaks;
        }

        readonly World world;
        readonly Transform stage;
        readonly Bars bars;
        readonly Spots spots;
        readonly One[] folk = new One[Story.Folk.Length];

        public Villagers(World world, Transform stage, Bars bars, Spots spots)
        {
            this.world = world; this.stage = stage; this.bars = bars; this.spots = spots;
            for (int i = 0; i < folk.Length; i++)
            {
                FolkDef d = Story.Folk[i];
                folk[i] = new One { Def = d, At = world.Map.FolkAt(i), Fire = world.Map.Hearths[d.Hearth].Pos, Lit = world.Lit[d.Hearth] };
            }
        }

        /// <summary>Модель и таблички появляются, когда отряд впервые подходит близко.</summary>
        void Build(One f)
        {
            f.Body = new Actor(Models.Folk(f.Def.Id), Models.HeroScale, stage, f.Def.Name);
            f.Body.Face((f.Fire - f.At).Norm);
            Transform board = bars.Root.transform;
            f.Name = Ui.Label(f.Def.Name, board, Vector2.zero, Vector2.zero, new Vector2(260, 30), 21, Ui.Cream).rectTransform;
            f.NameLook = f.Name.gameObject.AddComponent<CanvasGroup>();
            f.NameWide = Ui.Wide(f.Def.Name, 21);
            f.MarkLook = Ui.Icn("ask", board, Vector2.zero, Vector2.zero, 78);
            f.Mark = f.MarkLook.rectTransform;
            f.Words = new Speech(bars);
        }

        /// <summary>Кто-то из них сейчас говорит вслух: остальным лучше помолчать.</summary>
        public bool Says { get; private set; }

        /// <summary>Кого сейчас не рисовать: стоит у самой камеры в постановочной сцене.</summary>
        public System.Predicate<V2> Aside;

        /// <summary>Чем сопровождается своё занятие жителя: земля из-под заступа, искры с заготовки, пар изо рта.</summary>
        public System.Action<Actor, V2, V2, float> Antics;

        /// <summary>Жест к новой строке разговора.</summary>
        public void Speak(int who, bool glad) { if (glad) { if (folk[who].Body != null) folk[who].Body.Cheer(); } else Tell(folk[who]); }

        /// <summary>Два жеста по очереди: один и тот же на каждую строку быстро надоедает.</summary>
        static void Tell(One f) { if (f.Body != null) f.Body.Gesture(f.Body.Look.Tells[f.Tell++ % f.Body.Look.Tells.Length]); }

        /// <summary>Открывает рот говорящему: слова на экране и губы идут вместе.</summary>
        public void Lips(int who, float open) { if (who >= 0 && folk[who].Body != null) folk[who].Body.Says = open; }

        /// <summary>eye — куда смотрит камера, talker — кто сейчас говорит с отрядом, -1 никто.</summary>
        public void Tick(float dt, float time, V2 eye, int talker, bool scene, bool hush)
        {
            Says = false;
            for (int i = 0; i < folk.Length; i++)
            {
                One f = folk[i];
                bool near = Mathf.Abs(f.At.x - eye.x) < 11 && f.At.y - eye.y > -11 && f.At.y - eye.y < 17;
                bool lit = world.Lit[f.Def.Hearth];
                if (f.Body == null) { if (!near) { f.Lit = lit; continue; } Build(f); }
                bool seen = near && !Aside(f.At);
                if (f.Body.Go.activeSelf != seen) f.Body.Go.SetActive(seen);
                if (!near) { f.Lit = lit; Show(f, false, false, false); continue; }

                float far = V2.Dist(f.At, world.Pos);
                bool calls = world.Calls(i) && !world.Dead;
                if (lit && !f.Lit) f.Cheer = 0.5f; // огонь загорелся: сначала встаёт, потом радуется
                f.Lit = lit;
                if (f.Cheer > 0) { f.Cheer -= dt; if (f.Cheer <= 0) f.Body.Cheer(); }
                if (calls && lit && talker < 0 && !scene && far > 2.6f && far < 13)
                {
                    f.Wave -= dt;
                    if (f.Wave <= 0) { f.Wave = 4.6f; f.Body.Gesture(f.Body.Look.Wave); }
                }
                V2 look = far < Sees && far > 0.3f ? world.Pos - f.At : f.Fire - f.At;
                f.Body.Tick(dt, f.At, look.Norm, false, 0, time, false, lit ? null : f.Body.Rest);
                spots.Add(f.At, 0.62f);

                bool chat = !calls && lit && !scene && !hush && !world.InCombat && !world.Dead && far < Hears;
                f.Say = chat ? f.Say - dt : 0.5f;
                if (f.Say < -Chatter) { f.Say = Pause; f.Hint++; }
                bool says = chat && f.Say <= 0;
                if (says && !f.Speaks) Tell(f);
                if (says || f.Speaks) f.Body.Says = says && f.Say > -Chatter * 0.7f ? Mathf.Abs(Mathf.Sin(time * 9.5f) * Mathf.Sin(time * 5.3f)) : 0;
                f.Speaks = says;
                if (!lit || says || talker == i || scene || calls && far < 13) f.Own = Mathf.Max(f.Own, 1.6f);
                else if ((f.Own -= dt) <= 0) { f.Own = 5.5f + Random.value * 6; f.Body.Fidget(); }
                if (Antics != null) Antics(f.Body, f.At, look.Norm, dt);
                Show(f, calls && !scene, far < 9 && !scene, says);
                if (scene) continue;

                Vector2 head = bars.ToUi(Gfx.W(f.At, (lit ? f.Body.Tall : f.Body.Tall * 0.62f) + 0.2f));
                f.Name.anchoredPosition = head + new Vector2(0, 8);
                Bars.Fade(f.NameLook, bars.Hidden(head.x, head.y + 8, f.NameWide, 24), dt);
                if (calls)
                {
                    bool gift = world.Grateful(i);
                    f.MarkLook.sprite = Ui.Icon(gift ? "crystal" : "ask");
                    float bob = Mathf.Sin(time * 3.6f);
                    f.Mark.anchoredPosition = head + new Vector2(0, 64 + bob * 5);
                    f.Mark.localScale = Vector3.one * (gift ? 0.72f + bob * 0.03f : 1 + bob * 0.05f);
                }
                if (!says) continue;
                Says = true;
                f.Words.Say(f.Def.Hints[f.Hint % f.Def.Hints.Length], head, bars.ToUi(Gfx.W(f.At)), -f.Say, Chatter);
            }
        }

        static void Show(One f, bool mark, bool name, bool words)
        {
            Set(f.Mark, mark);
            if (f.Body != null) f.Body.Ink(mark ? Gfx.InkAsks : Gfx.InkOurs); // кому есть что сказать, того обводит золото
            Set(f.Name, name);
            f.Words.Show(words);
        }

        static void Set(RectTransform r, bool on) { if (r.gameObject.activeSelf != on) r.gameObject.SetActive(on); }
    }
}
