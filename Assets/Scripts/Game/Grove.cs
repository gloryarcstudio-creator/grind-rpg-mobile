using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Древо душ в первом лагере и сами души: огонёк над одержимым врагом, полёт к отряду, щит вокруг ведущего.
    /// Пока Древо спит, на его месте серый росток.
    /// </summary>
    public class Grove
    {
        class Flight { public Vector3 From, Side; public float Time; }

        public static readonly Color Light = new Color(0.36f, 0.93f, 1f, 1), Violet = new Color(0.74f, 0.6f, 1f, 1);
        /// <summary>Плотный цвет души: светлые огоньки теряются на траве и снегу.</summary>
        static readonly Color deep = new Color(0.05f, 0.66f, 0.95f, 1);
        /// <summary>Одержимый враг: холодный оттенок и свечение поверх.</summary>
        public static readonly Color HauntTint = new Color(0.55f, 0.84f, 1f, 1), Haunt = new Color(0.1f, 0.72f, 1f, 0.3f);

        const float Sees = 17, Reads = 6.5f, FlyTime = 0.95f;
        static readonly Vector2 C = new Vector2(0.5f, 0.5f);

        readonly World world;
        readonly Fx fx;
        readonly Bars bars;
        readonly Transform root;
        readonly Renderer[] wood = new Renderer[Content.TreeStages.Length], crown = new Renderer[Content.TreeStages.Length];
        readonly MeshRenderer halo;
        /// <summary>Холодные круги под одержимыми: их на экране немного, лишние спрятаны.</summary>
        readonly MeshRenderer[] auras = new MeshRenderer[8];
        readonly List<Flight> flights = new List<Flight>();
        readonly RectTransform plate, awake, asleep;
        readonly Text purse;
        int stage = -1, told = -1;
        float swell = 1, color, moteIn, wispIn, plateSize;

        /// <summary>Душа долетела до отряда.</summary>
        public System.Action OnSoul;

        public Grove(World world, Transform parent, Fx fx, Bars bars)
        {
            this.world = world; this.fx = fx; this.bars = bars;
            root = new GameObject("Soul tree").transform;
            root.SetParent(parent, false);
            root.position = Gfx.W(world.Map.SoulTree);
            root.rotation = Quaternion.Euler(0, 200, 0);
            for (int i = 0; i < wood.Length; i++)
            {
                wood[i] = Gfx.Make("soul wood", Models.Env("soultree" + i).Mesh, Gfx.Embers, root);
                crown[i] = Gfx.Make("soul crown", Models.Env("soultree" + i + "_l").Mesh, Gfx.Leaves, root);
            }
            var k = new MeshKit();
            k.Ring(0f, 1f, 32, new Color(0.3f, 0.85f, 1f, 0.42f), new Color(0.3f, 0.8f, 1f, 0.26f));
            k.Ring(1f, 2.7f, 32, new Color(0.3f, 0.8f, 1f, 0.26f), new Color(0.35f, 0.6f, 1f, 0f));
            halo = Gfx.Make("soul halo", k.Build("soul halo"), Gfx.Shine, parent, false);
            halo.transform.position = Gfx.W(world.Map.SoulTree, 0.06f);
            color = world.TreeAwake ? 1 : 0;
            var ring = new MeshKit();
            ring.Ring(0f, 0.8f, 26, new Color(1, 1, 1, 0.5f), new Color(1, 1, 1, 0.22f));
            ring.Ring(0.8f, 0.95f, 26, new Color(1, 1, 1, 0.22f), new Color(1, 1, 1, 1f));
            ring.Ring(0.95f, 1.15f, 26, new Color(1, 1, 1, 0.75f), new Color(1, 1, 1, 0f));
            Mesh aura = ring.Build("haunt ring");
            for (int i = 0; i < auras.Length; i++) { auras[i] = Gfx.Make("haunt ring", aura, Gfx.Flat, parent, false); auras[i].gameObject.SetActive(false); }

            plate = Ui.Pic("hud_pill", bars.Root.transform, Vector2.zero, Vector2.zero, new Vector2(150, 50), Color.white, 96f / 50).rectTransform;
            awake = Ui.Node("awake", plate, C, Vector2.zero, new Vector2(150, 50));
            Ui.Icn("soul", awake, C, new Vector2(-38, 1), 40);
            purse = Ui.Label("", awake, C, new Vector2(22, 0), new Vector2(90, 40), 28, MeshKit.Hex(0x9CF6FF));
            asleep = Ui.Node("asleep", plate, C, Vector2.zero, new Vector2(300, 50));
            Ui.Icn("lock", asleep, C, new Vector2(-128, 2), 38);
            Ui.Label(Lang.T("Спит. Победи ") + Content.Enemy(Content.TreeBoss).Of, asleep, C, new Vector2(18, 0), new Vector2(250, 40), 19, Ui.Cream);
            plate.gameObject.SetActive(false);
        }

        // ---------- События ----------
        /// <summary>Души вылетают из побеждённого и догоняют отряд.</summary>
        public void Fly(V2 from, int count)
        {
            for (int i = 0; i < Mathf.Min(count, 9); i++)
            {
                float a = i * 2.4f + Random.value;
                flights.Add(new Flight { From = Gfx.W(from, 0.7f), Side = new Vector3(Mathf.Cos(a), 0.35f + Random.value * 0.5f, Mathf.Sin(a)) * (count == 1 ? 0.8f : 1.5f), Time = -i * 0.11f });
            }
        }

        public void Wake()
        {
            swell = 0.4f;
            Shine(40, 1.2f);
        }

        /// <summary>Дар куплен: Древо вздрагивает, от корней поднимается свет.</summary>
        public void Feed(bool grew)
        {
            swell = grew ? 0.45f : Mathf.Min(swell, 0.86f);
            Shine(grew ? 60 : 18, grew ? 2f : 0.9f);
            fx.Ring(world.Map.SoulTree, Light, grew ? 6.5f : 2.8f, grew ? 0.9f : 0.5f);
        }

        void Shine(int count, float wide)
        {
            Vector3 at = Gfx.W(world.Map.SoulTree, 0.2f);
            fx.Rise(at, Light, count, wide);
            fx.Rise(at + Vector3.up * 1.2f, Violet, count / 2, wide * 0.8f);
        }

        // ---------- Каждый кадр ----------
        public void Tick(float dt, float time, Vector3 focus, bool scene)
        {
            Vector3 at = root.position;
            bool near = (at - focus).sqrMagnitude < Sees * Sees;
            if (root.gameObject.activeSelf != near) { root.gameObject.SetActive(near); halo.gameObject.SetActive(near); }
            if (near) Tree(dt, time, at);
            Plate(dt, (at - focus).sqrMagnitude < Reads * Reads && !scene && !world.Dead);
            Wisps(dt, time, focus);
            Flights(dt);
        }

        void Tree(float dt, float time, Vector3 at)
        {
            if (stage != world.TreeStage)
            {
                stage = world.TreeStage;
                for (int i = 0; i < wood.Length; i++) { wood[i].gameObject.SetActive(i == stage); crown[i].gameObject.SetActive(i == stage && world.TreeAwake); }
            }
            float goal = world.TreeAwake ? 1 : 0;
            if (color != goal || told < 0)
            {
                color = Mathf.MoveTowards(color, goal, dt * 0.7f);
                float g = Mathf.Lerp(0.42f, 1, color);
                Gfx.Color(wood[stage], new Color(g, g, g, 1), Color.clear);
                crown[stage].gameObject.SetActive(goal > 0);
            }
            if (swell < 1)
            {
                // Вырастает рывком, чуть больше нужного, и успокаивается
                swell = Mathf.Min(1, swell + dt * 0.8f);
                float k = 1 + Mathf.Sin(swell * Mathf.PI * 3) * (1 - swell) * 0.35f;
                root.localScale = Vector3.one * (Mathf.Lerp(0.72f, 1, Mathf.Clamp01((swell - 0.4f) * 3)) * k);
            }
            float beat = 0.85f + Mathf.Sin(time * 1.7f) * 0.15f;
            Gfx.Color(halo, new Color(1, 1, 1, color * beat * (0.55f + stage * 0.15f)), Color.clear);
            halo.transform.localScale = Vector3.one * (0.7f + stage * 0.32f);
            if (color <= 0.5f) return;
            moteIn -= dt;
            if (moteIn > 0) return;
            moteIn = 0.34f - stage * 0.07f;
            float a = Random.value * Mathf.PI * 2, r = (0.4f + Random.value) * (0.7f + stage * 0.35f);
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + new Vector3(Mathf.Cos(a) * r, 0.2f + Random.value * (0.5f + stage * 0.7f), Mathf.Sin(a) * r), new Vector3(0, 0.35f + Random.value * 0.4f, 0),
                1.6f, 0.07f, 0.16f, Fade(Random.value < 0.3f ? Violet : Light, 0.9f), Fade(Light, 0), true, 0, 0, 0, 0, 0.5f);
        }

        void Plate(float dt, bool on)
        {
            plateSize = Mathf.MoveTowards(plateSize, on ? 1 : 0, dt * 5);
            if (plate.gameObject.activeSelf != plateSize > 0) plate.gameObject.SetActive(plateSize > 0);
            if (plateSize <= 0) return;
            bool up = world.TreeAwake;
            int now = up ? world.Souls : -2;
            if (told != now)
            {
                told = now;
                awake.gameObject.SetActive(up);
                asleep.gameObject.SetActive(!up);
                plate.sizeDelta = new Vector2(up ? 150 : 300, 50);
                if (up) purse.text = Ui.Num(world.Souls);
            }
            bars.Place(plate, bars.ToUi(root.position + Vector3.up * (stage <= 0 ? 1.5f : stage == 1 ? 2.7f : stage == 2 ? 3.6f : 4.7f)));
            plate.localScale = Vector3.one * plateSize;
        }

        /// <summary>Вокруг одержимого кружит огонёк с хвостом, под ним холодный круг. Щит душ — такие же огоньки вокруг ведущего.</summary>
        void Wisps(float dt, float time, Vector3 focus)
        {
            wispIn -= dt;
            bool puff = wispIn <= 0;
            if (puff) wispIn = 0.03f;
            int n = 0;
            foreach (var e in world.Enemies)
            {
                if (!e.Haunted || !e.Alive || Mathf.Abs(e.Pos.x - focus.x) > 8 || Mathf.Abs(e.Pos.y - focus.z) > 12) continue;
                float body = e.Def.Radius * e.Def.Scale, wide = 0.3f + body * 0.85f, a = time * 3.4f + e.Index;
                if (n < auras.Length)
                {
                    MeshRenderer ring = auras[n++];
                    if (!ring.gameObject.activeSelf) ring.gameObject.SetActive(true);
                    ring.transform.position = Gfx.W(e.Pos, 0.07f);
                    ring.transform.localScale = Vector3.one * ((0.55f + body * 0.9f) * (1 + Mathf.Sin(time * 3 + e.Index) * 0.06f));
                    Gfx.Color(ring, new Color(deep.r, deep.g, deep.b, 0.65f), Color.clear);
                }
                if (!puff) continue;
                float tall = Models.Enemy(e.Def).Height * e.Def.Scale;
                var spot = Gfx.W(e.Pos, Mathf.Max(0.35f, tall * (0.62f + Mathf.Sin(time * 2.1f + e.Index) * 0.22f))) + new Vector3(Mathf.Cos(a) * wide, 0, Mathf.Sin(a) * wide);
                Spark(spot, 0.4f, 0.34f);
                if (Random.value > 0.25f) continue;
                float b = Random.value * Mathf.PI * 2;
                fx.Bits.Emit(Particles.Flame, Particles.Pose.Camera, Gfx.W(e.Pos, 0.15f) + new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)) * wide, new Vector3(0, 1.1f, 0), 0.7f, 0.34f, 0.08f, Fade(deep, 0.85f), Fade(Violet, 0), false);
            }
            for (; n < auras.Length; n++) if (auras[n].gameObject.activeSelf) auras[n].gameObject.SetActive(false);
            if (!puff) return;
            if (!world.VeilUp || world.Dead || world.IsTitan) return;
            for (int i = 0; i < 3; i++)
            {
                float a = time * 2.2f + i * Mathf.PI * 2 / 3;
                Spark(Gfx.W(world.Pos, 0.85f + Mathf.Sin(a * 1.6f) * 0.2f) + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * 0.78f, 0.3f, 0.26f);
            }
        }

        void Flights(float dt)
        {
            for (int i = flights.Count - 1; i >= 0; i--)
            {
                Flight f = flights[i];
                f.Time += dt;
                if (f.Time < 0) continue;
                float t = f.Time / FlyTime;
                Vector3 to = Gfx.W(world.Pos, 1.1f);
                if (t >= 1)
                {
                    flights.RemoveAt(i);
                    fx.Rise(to, Light, 8, 0.3f);
                    if (OnSoul != null) OnSoul();
                    continue;
                }
                // Сначала душа вырывается вверх и в сторону, потом разгоняется к отряду
                float pull = t * t * (3 - 2 * t);
                Vector3 at = Vector3.Lerp(f.From + new Vector3(0, Mathf.Sin(Mathf.Min(1, t * 1.6f) * Mathf.PI * 0.5f) * 1.5f, 0) + f.Side * Mathf.Sin(Mathf.Min(1, t * 2) * Mathf.PI * 0.5f), to, pull * pull);
                Spark(at, 0.42f, 0.62f);
            }
        }

        /// <summary>Огонёк души: плотный голубой хвост и белое сердце.</summary>
        void Spark(Vector3 at, float life, float size)
        {
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, Vector3.zero, life, size, size * 0.2f, Fade(deep, 0.9f), Fade(Violet, 0), false);
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, Vector3.zero, 0.07f, size * 0.55f, size * 0.45f, Color.white, new Color(1, 1, 1, 0.6f), true);
        }

        static Color Fade(Color c, float a) { return new Color(c.r, c.g, c.b, a); }
    }
}
