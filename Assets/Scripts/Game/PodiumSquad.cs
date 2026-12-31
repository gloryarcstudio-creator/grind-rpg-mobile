using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Отряд на поляне, как на плакате: впереди ведущий и двое рядом, ещё двое на втором ярусе за ними. Кого взяли в отряд, прибегает и вскакивает на свою тумбу,
    /// кого убрали, убегает в лес. Закрытые места стоят тёмными и ждут.
    /// </summary>
    public partial class Podium
    {
        /// <summary>Герой на поляне. Spot — его тумба, -1 — уходит.</summary>
        class Mate { public string Id; public Actor Look; public V2 Place, Goal; public int Spot; public bool There; public float Whim; }

        const float SquadRoom = 3.36f, SquadWide = 3.42f, Tier = 0.64f, TightRoom = 2.75f, TightWide = 3.35f, SquadLow = -0.95f, MatePace = 5.2f, Ground = -0.6f;
        /// <summary>Места: ведущий, двое по бокам и двое на ярусе позади, в просветах между передними. Заднее правое даёт VIP.</summary>
        static readonly V2[] spots = { new V2(0, 0), new V2(-1.06f, 0.45f), new V2(1.06f, 0.45f), new V2(-0.56f, 1.9f), new V2(0.56f, 1.9f) };
        static readonly float[] blocks = { 0.6f, 0.46f, 0.46f, 0.44f, 0.44f }, lifts = { 0, 0, 0, Tier, Tier };
        static readonly V2 petSpot = new V2(-0.60f, -0.68f), tierSpot = new V2(0, 1.95f);
        Transform tier;

        readonly List<Mate> mates = new List<Mate>();
        readonly string[] seated = new string[spots.Length];
        Transform[] plinths;
        MeshRenderer[] plinthLook, rings;
        readonly bool[] openSpot = new bool[spots.Length];
        Beast fellow;
        bool squadOn;
        int pointed = -1;
        string leads;

        public bool SquadShown { get { return squadOn; } }
        /// <summary>Крайние тумбы ещё закрыты: камера подходит ближе, и новичок видит своего героя крупно.</summary>
        public bool Tight { get { return squadOn && !openSpot[3] && !openSpot[4]; } }
        public static int SpotCount { get { return spots.Length; } }

        /// <summary>Где на поляне пол тумбы.</summary>
        public Vector3 SpotAt(int i) { return root.position + new Vector3(spots[i].x, Ground + lifts[i] + 0.6f * blocks[i], spots[i].y); }
        /// <summary>Подножие тумбы со стороны камеры: под ним подпись.</summary>
        public Vector3 SpotFoot(int i) { return root.position + new Vector3(spots[i].x, Ground + lifts[i], spots[i].y - StandFoot * blocks[i]); }
        /// <summary>Линия под всем строем: там стоят таблички с именами.</summary>
        public Vector3 SquadFoot { get { return SpotFoot(0); } }

        void BuildSquad()
        {
            plinths = new Transform[spots.Length];
            plinthLook = new MeshRenderer[spots.Length];
            rings = new MeshRenderer[spots.Length];
            tier = Put("stand", new Vector3(tierSpot.x, Ground + Tier, tierSpot.y), 25, Tier / 0.6f);
            var k = new MeshKit();
            Color full = new Color(1, 1, 1, 0.9f), none = new Color(1, 1, 1, 0);
            k.Ring(1.02f, 1.12f, 40, none, full);
            k.Ring(1.12f, 1.75f, 40, full, none);
            Mesh ring = k.Build("podium ring");
            for (int i = 0; i < spots.Length; i++)
            {
                plinths[i] = Put("stand", new Vector3(spots[i].x, Ground + lifts[i] + 0.6f * blocks[i], spots[i].y), i * 50, blocks[i]);
                plinthLook[i] = plinths[i].GetComponent<MeshRenderer>();
                rings[i] = Gfx.Make("ring", ring, Gfx.Shine, root, false);
                rings[i].transform.localPosition = new Vector3(spots[i].x, Ground + lifts[i] + 0.6f * blocks[i] + 0.02f, spots[i].y);
                rings[i].transform.localScale = new Vector3(blocks[i], 1, blocks[i]);
            }
        }

        /// <summary>Выводит отряд. who — кто на какой тумбе, null — пусто, open — открыто ли место, pet — кто идёт рядом, -1 — никто.</summary>
        public void ShowSquad(string[] who, bool[] open, int pet, float petSize)
        {
            Vacate();
            if (casket != null) { casket.Hide(); casket = null; }
            now = null;
            Demo.Clear();
            fx.Clear(at);
            Dwell(Here);
            root.gameObject.SetActive(true);
            foreach (var kv in actors) kv.Value.Go.SetActive(false);
            if (plinths == null) BuildSquad();
            Clear(true);
            mates.Clear();
            for (int i = 0; i < seated.Length; i++) seated[i] = null;
            leads = null;
            pointed = -1;
            glow = MeshKit.Hex(0xE8B06A);
            Backlight(1.5f);
            Muster(who, open);
            foreach (var m in mates) { m.Place = m.Goal; m.There = true; }
            fellow = pet < 0 ? null : BeastOf(pet);
            if (fellow == null) return;
            fellow.Look.Go.SetActive(true);
            fellow.Look.Grown = petSize * 0.5f;
            fellow.Look.Gild(Color.white, Color.clear);
            fellow.Look.Face(new V2(0.2f, -1));
            fellow.Look.Reborn(false);
            fellow.Whim = 2;
        }

        /// <summary>Большой помост уходит, на его месте тумбы, а чаши с огнём отступают за строй. И обратно.</summary>
        void Clear(bool on)
        {
            squadOn = on;
            stand.gameObject.SetActive(!on);
            for (int i = 0; i < plinths.Length; i++) { plinths[i].gameObject.SetActive(on); rings[i].gameObject.SetActive(on); }
            tier.gameObject.SetActive(on);
            for (int i = 0; i < 2; i++) braziers[i].localPosition = new Vector3((i * 2 - 1) * (on ? 0.8f : 2.15f), Ground, on ? 4.6f : 0.9f);
        }

        void SquadAway()
        {
            Clear(false);
            foreach (var m in mates) m.Look.Go.SetActive(false);
            mates.Clear();
            if (fellow != null) fellow.Look.Go.SetActive(false);
            fellow = null;
        }

        Mate MateOf(string id) { foreach (var m in mates) if (m.Id == id) return m; return null; }

        /// <summary>Состав изменился: новые прибегают, лишние убегают, остальные переходят на свои тумбы.</summary>
        public void Muster(string[] who, bool[] open)
        {
            for (int i = 0; i < spots.Length; i++)
            {
                if (open[i] && !openSpot[i] && mates.Count > 0) Sparks(SpotAt(i), glow, 14);
                openSpot[i] = open[i];
                Gfx.Color(plinthLook[i], open[i] ? Color.white : new Color(0.42f, 0.46f, 0.6f, 1), Color.clear);
            }
            // Пока оба задних места закрыты, яруса нет: новичок видит только тех, кто с ним
            tier.gameObject.SetActive(!Tight);
            for (int i = 3; i < spots.Length; i++) plinths[i].gameObject.SetActive(!Tight);
            foreach (var m in mates)
            {
                if (m.Spot < 0 || System.Array.IndexOf(who, m.Id) >= 0) continue;
                m.Spot = -1;
                m.There = false;
                m.Goal = new V2(m.Place.x < 0 || m.Place.x == 0 && Random.value < 0.5f ? -4.6f : 4.6f, 2.6f);
            }
            for (int i = 0; i < who.Length; i++)
            {
                string id = seated[i] = who[i];
                if (id == null) continue;
                Mate m = MateOf(id);
                if (m == null)
                {
                    Actor a;
                    if (!actors.TryGetValue(id, out a)) actors[id] = a = new Actor(Models.Hero(id), Models.HeroScale, root, id, true);
                    m = new Mate { Id = id, Look = a, Spot = -2, Place = new V2(spots[i].x < 0 || i == 0 && Random.value < 0.5f ? -4.6f : 4.6f, 1.9f), Whim = 2 + Random.value * 5 };
                    a.Go.SetActive(true);
                    a.Gild(Color.white, Color.clear);
                    if (OnShow != null) OnShow(id, a, -1);
                    a.Face(new V2(0, -1));
                    a.Reborn(false);
                    mates.Add(m);
                }
                else if (OnShow != null && leads != who[0] && (id == who[0] || id == leads)) OnShow(id, m.Look, -1); // вещи носит ведущий
                if (m.Spot != i) m.There = false;
                m.Spot = i;
                m.Goal = spots[i];
            }
            leads = who[0];
        }

        /// <summary>Показать на героя: вокруг его тумбы загорается кольцо, а сам он отзывается. null — ни на кого.</summary>
        public void Point(string id, bool answer)
        {
            pointed = id == null ? -1 : System.Array.IndexOf(seated, id);
            if (!answer || pointed < 0) return;
            Mate m = MateOf(id);
            if (m == null || !m.There) return;
            m.Look.Attack(0.35f, Random.value < 0.4f);
            m.Whim = 4 + Random.value * 3;
        }

        /// <summary>Герой рад: его только что поставили во главе или взяли в отряд.</summary>
        void Welcome(Mate m)
        {
            m.Look.Cheer();
            m.Whim = 5 + Random.value * 4;
            Sparks(SpotAt(m.Spot), Color.Lerp(glow, Color.white, 0.3f), 18);
        }

        void Sparks(Vector3 mid, Color c, int count)
        {
            for (int i = 0; i < count; i++)
            {
                float a = Random.value * Mathf.PI * 2, r = 0.3f + Random.value * 0.35f;
                fx.Bits.Emit(i % 3 == 0 ? Particles.Star : Particles.Glow, Particles.Pose.Camera, mid + new Vector3(Mathf.Cos(a) * r, 0.1f, Mathf.Sin(a) * r - 0.3f), new Vector3(Mathf.Cos(a) * 0.5f, 1.1f + Random.value * 1.5f, 0), 0.5f + Random.value * 0.4f, i % 3 == 0 ? 0.24f : 0.12f, 0.02f, new Color(c.r, c.g, c.b, 1), new Color(c.r, c.g, c.b, 0), true, 0.8f, 1);
            }
        }

        static float Rise(V2 p, V2 mid, float block) { return 0.6f * block * Mathf.Clamp01((StandFoot - V2.Dist(p, mid) / block) / (StandFoot - StandTop)); }

        /// <summary>Высота пола под ногами: трава, ярус или тумба, на которую взбегают.</summary>
        static float Floor(V2 p)
        {
            float best = Rise(p, tierSpot, Tier / 0.6f);
            for (int i = 0; i < spots.Length; i++) best = Mathf.Max(best, lifts[i] > 0 && best < lifts[i] - 0.05f ? 0 : lifts[i] + Rise(p, spots[i], blocks[i]));
            return Ground + best;
        }

        void TickSquad(float dt, float time)
        {
            for (int i = mates.Count - 1; i >= 0; i--)
            {
                Mate m = mates[i];
                float far = V2.Dist(m.Goal, m.Place), step = MatePace * dt;
                bool moving = far > 0.02f;
                // Со своей тумбы смотрят в камеру, чуть развернувшись к середине
                V2 dir = moving ? (m.Goal - m.Place).Norm : new V2(-m.Place.x * 0.14f, -1).Norm;
                if (moving) m.Place = far <= step ? m.Goal : m.Place + dir * step;
                else if (m.Spot < 0) { m.Look.Go.SetActive(false); mates.RemoveAt(i); continue; }
                else if (!m.There) { m.There = true; Welcome(m); }
                m.Look.Tick(dt, at + m.Place, dir, moving, MatePace, time, false, moving ? null : m.Look.Stand);
                m.Look.Go.transform.localPosition += new Vector3(0, Floor(m.Place), 0);
                if (moving) continue;
                m.Whim -= dt;
                if (m.Whim > 0) continue;
                m.Whim = 5 + Random.value * 8;
                if (Random.value < 0.4f) m.Look.Attack(0.35f, Random.value < 0.3f); else m.Look.Fidget();
            }
            for (int i = 0; i < rings.Length; i++)
            {
                bool on = i == pointed;
                float beat = 0.75f + Mathf.Sin(time * 4.5f) * 0.25f;
                rings[i].gameObject.SetActive(on || openSpot[i] && seated[i] == null);
                if (on) Gfx.Color(rings[i], new Color(1f, 0.82f, 0.36f, beat), Color.clear);
                else Gfx.Color(rings[i], new Color(0.35f, 1f, 0.45f, beat * 0.6f), Color.clear);
            }
            if (fellow == null) return;
            fellow.Look.Tick(dt, at + petSpot, new V2(0.2f, -1).Norm, false, 0, time, false, fellow.Look.Stand);
            fellow.Look.Go.transform.localPosition += new Vector3(0, Ground, 0);
            fellow.Whim -= dt;
            if (fellow.Whim > 0) return;
            fellow.Whim = 4 + Random.value * 5;
            if (fellow.Flies) fellow.Look.Twirl(1.1f, 1);
            else if (fellow.Look.Clip("Own") != null && Random.value < 0.4f) fellow.Look.Act("Own", 0.5f);
            else if (fellow.Look.Clip("Eat") != null && Random.value < 0.5f) fellow.Look.Act("Eat", 0.5f);
            else fellow.Look.Hop(0.4f, 0.24f);
        }
    }
}
