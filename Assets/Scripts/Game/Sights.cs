using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Живое в приметных местах: руны и свет святынь, табличка над ними, лодка на воде. Сами камни, статуи и кости склеены в Scenery.
    /// </summary>
    public class Sights
    {
        const float Sees = 17, Reads = 4.4f;
        static readonly Vector2 C = new Vector2(0.5f, 0.5f);

        class Shrine
        {
            public ShrineDef Def;
            public Color Light;
            public Vector3 At, Front;
            public MeshRenderer Runes, Halo, Mark;
            /// <summary>Насколько святыня светится: полная сила, когда готова, отсвет, пока действует, и потухшие руны до завтра.</summary>
            public float Glow = -1;
            public float Flash;
        }

        readonly World world;
        readonly Fx fx;
        readonly Bars bars;
        readonly Shrine[] all = new Shrine[Content.Shrines.Length];
        readonly Transform boat;
        readonly Vector3 boatAt;
        readonly Quaternion boatTurn;
        readonly RectTransform plate;
        readonly Image icon;
        readonly Text title, line;
        float moteIn, auraIn, plateSize;
        int told = -1, toldSeconds;

        public static Color Tone(ShrineDef d) { return MeshKit.Hex(d.Color); }

        public Sights(World world, Transform parent, Fx fx, Bars bars)
        {
            this.world = world; this.fx = fx; this.bars = bars;
            var glow = new MeshKit();
            glow.Ring(0f, 0.7f, 28, new Color(1, 1, 1, 0.5f), new Color(1, 1, 1, 0.3f));
            glow.Ring(0.7f, 2.3f, 28, new Color(1, 1, 1, 0.3f), new Color(1, 1, 1, 0f));
            Mesh halo = glow.Build("shrine halo");
            var ring = new MeshKit();
            ring.Ring(0f, 0.86f, 36, new Color(1, 1, 1, 0.06f), new Color(1, 1, 1, 0.2f));
            ring.Ring(0.86f, 0.93f, 36, new Color(1, 1, 1, 0.95f), new Color(1, 1, 1, 0.95f));
            ring.Ring(0.93f, 1.06f, 36, new Color(1, 1, 1, 0.4f), new Color(1, 1, 1, 0f));
            Mesh mark = ring.Build("shrine mark");
            for (int i = 0; i < all.Length; i++)
            {
                ShrineDef d = Content.Shrines[i];
                var s = all[i] = new Shrine { Def = d, Light = Tone(d), At = Gfx.W(d.At), Front = Gfx.W(d.Front) };
                s.Runes = Gfx.Make("runes", Models.Env("shrine1").Mesh, Gfx.Lit, parent, false);
                s.Runes.transform.position = s.At;
                s.Runes.transform.rotation = Quaternion.Euler(0, d.Turn, 0);
                s.Halo = Gfx.Make("shrine halo", halo, Gfx.Shine, parent, false);
                s.Halo.transform.position = s.At + Vector3.up * 0.1f;
                s.Mark = Gfx.Make("shrine mark", mark, Gfx.Flat, parent, false);
                s.Mark.transform.position = s.Front + Vector3.up * 0.09f;
            }
            foreach (var s in world.Map.Sights)
                if (s.Model == "boat0")
                {
                    boat = Gfx.Make("boat", Models.Env("boat0").Mesh, Gfx.Lit, parent).transform;
                    boatAt = Gfx.W(s.At, 0.12f);
                    boatTurn = Quaternion.Euler(0, s.Turn, 0);
                    boat.position = boatAt; // пока отряд далеко, лодка просто стоит на воде
                    boat.rotation = boatTurn;
                }

            plate = Ui.Pic("hud_plate", bars.Root.transform, Vector2.zero, Vector2.zero, new Vector2(376, 80), Color.white, 1.8f).rectTransform;
            icon = Ui.Icn("shrine", plate, new Vector2(0, 0.5f), new Vector2(38, 1), 54);
            title = Ui.Label("", plate, C, new Vector2(32, 15), new Vector2(290, 32), 23, Ui.Gold);
            line = Ui.Label("", plate, C, new Vector2(32, -15), new Vector2(296, 28), 18, Ui.Cream);
            plate.gameObject.SetActive(false);
        }

        /// <summary>Святыня отдала силу: столб света от камня и вокруг отряда.</summary>
        public void Bless(int i)
        {
            Shrine s = all[i];
            s.Flash = 1;
            fx.Ring(s.Def.At, s.Light, 4.2f, 0.8f);
            fx.Ring(world.Pos, s.Light, 2.4f, 0.55f);
            fx.Rise(s.At + Vector3.up * 0.3f, s.Light, 34, 0.9f);
            fx.Rise(Gfx.W(world.Pos, 0.1f), s.Light, 30, 0.8f);
        }

        public void Tick(float dt, float time, Vector3 focus, bool scene)
        {
            int near = -1;
            moteIn -= dt;
            bool mote = moteIn <= 0;
            if (mote) moteIn = 0.12f;
            for (int i = 0; i < all.Length; i++)
            {
                Shrine s = all[i];
                bool on = (s.At - focus).sqrMagnitude < Sees * Sees;
                if (s.Runes.gameObject.activeSelf != on) { s.Runes.gameObject.SetActive(on); s.Halo.gameObject.SetActive(on); s.Mark.gameObject.SetActive(on); }
                if (!on) continue;
                bool ready = world.ShrineReady(i);
                float goal = ready ? 1 : world.Blessed[i] > 0 ? 0.45f : 0.08f;
                s.Glow = s.Glow < 0 ? goal : Mathf.MoveTowards(s.Glow, goal, dt * 0.8f);
                s.Flash = Mathf.MoveTowards(s.Flash, 0, dt * 1.1f);
                float beat = 0.86f + Mathf.Sin(time * 2.2f + i) * 0.14f, k = Mathf.Clamp01(s.Glow * beat + s.Flash);
                // Потухшие руны почти сливаются с камнем
                Color rune = Color.Lerp(new Color(0.34f, 0.35f, 0.4f, 1), s.Light, k), over = Color.Lerp(s.Light, Color.white, s.Flash * 0.6f);
                over.a = Mathf.Min(1, k * 0.9f + s.Flash);
                Gfx.Color(s.Runes, rune, over);
                Gfx.Color(s.Halo, new Color(s.Light.r, s.Light.g, s.Light.b, Mathf.Min(1, k * 1.1f)), Color.clear);
                s.Halo.transform.localScale = Vector3.one * (1 + s.Flash * 0.9f);
                Gfx.Color(s.Mark, new Color(s.Light.r, s.Light.g, s.Light.b, ready ? beat : 0), Color.clear);
                s.Mark.transform.localScale = Vector3.one * (1 + Mathf.Sin(time * 2.6f + i) * 0.04f);
                if ((s.Front - Gfx.W(world.Pos)).sqrMagnitude < Reads * Reads) near = i;
                if (mote && (ready || Random.value < s.Glow * 0.5f)) Mote(s.At, s.Light, 0.75f, 0.4f + Random.value * 1.3f);
            }
            Aura(dt);
            Plate(dt, near, scene);
            if (boat != null && (boatAt - focus).sqrMagnitude < Sees * Sees)
            {
                boat.position = boatAt + Vector3.up * (Mathf.Sin(time * 1.3f) * 0.025f);
                boat.rotation = boatTurn * Quaternion.Euler(Mathf.Sin(time * 0.9f) * 1.6f, Mathf.Sin(time * 0.37f) * 5, Mathf.Sin(time * 1.15f + 1) * 3.2f);
            }
        }

        void Mote(Vector3 at, Color c, float wide, float up)
        {
            float a = Random.value * Mathf.PI * 2;
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + new Vector3(Mathf.Cos(a) * wide, up, Mathf.Sin(a) * wide), new Vector3(0, 0.4f + Random.value * 0.5f, 0),
                1.3f, 0.08f, 0.14f, new Color(c.r, c.g, c.b, 0.9f), new Color(c.r, c.g, c.b, 0), true, 0, 0, 0, 0, 0.4f);
        }

        /// <summary>Пока сила святыни с отрядом, вокруг ведущего поднимаются её искры.</summary>
        void Aura(float dt)
        {
            auraIn -= dt;
            if (auraIn > 0 || world.Dead) return;
            auraIn = 0.16f;
            int n = 0;
            for (int i = 0; i < all.Length; i++) if (world.Blessed[i] > 0) n++;
            if (n == 0) return;
            int pick = (int)(Random.value * n * 0.999f);
            for (int i = 0; i < all.Length; i++) if (world.Blessed[i] > 0 && pick-- == 0) Mote(Gfx.W(world.Pos), all[i].Light, 0.5f, 0.05f + Random.value * 0.5f);
        }

        void Plate(float dt, int near, bool scene)
        {
            bool on = near >= 0 && !scene && !world.Dead && !world.InTower;
            plateSize = Mathf.MoveTowards(plateSize, on ? 1 : 0, dt * 5);
            if (plate.gameObject.activeSelf != plateSize > 0) plate.gameObject.SetActive(plateSize > 0);
            if (plateSize <= 0) { told = -1; return; }
            if (near >= 0)
            {
                ShrineDef d = Content.Shrines[near];
                int seconds = world.ShrineReady(near) ? -1 : Mathf.CeilToInt(world.Blessed[near]);
                if (told != near) { icon.sprite = Ui.Icon(d.Icon); title.text = d.Name; }
                if (told != near || toldSeconds != seconds) line.text = seconds < 0 ? d.Text : seconds > 0 ? Lang.T("Действует ещё ") + Ui.Clock(seconds) : Lang.T("Святыня уснула до завтра");
                bool two = line.text.Length * 12.6f > 296; // длинному описанию нужна вторая строка
                plate.sizeDelta = new Vector2(372, two ? 100 : 74);
                title.rectTransform.anchoredPosition = new Vector2(32, two ? 28 : 15);
                line.rectTransform.sizeDelta = new Vector2(296, two ? 54 : 28);
                told = near;
                toldSeconds = seconds;
            }
            if (told >= 0) bars.Place(plate, bars.ToUi(all[told].At + Vector3.up * 2.75f));
            plate.localScale = Vector3.one * plateSize;
        }
    }
}
