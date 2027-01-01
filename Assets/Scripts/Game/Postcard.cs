using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Вид земли в окне «Сегодня»: посёлок с высоты путника, костёр, жители и то, что стоит на горизонте. Картины Loading/card0..5 снимает
    /// игра (tools/postcards.js, дальше art/postcards.py), поэтому они всегда похожи на то, куда зовут. Картина живая: чуть отъезжает,
    /// огонь дышит, в лесу летят листья, на перевале снег, над погостом бродят огоньки. Другая земля проступает поверх прежней.
    /// </summary>
    sealed class Postcard
    {
        /// <summary>Ширина картины в окне и её высота, когда видна вся.</summary>
        public const float Wide = 614, Whole = Wide * 1000 / 960;
        const int Most = 18;
        const float FadeTime = 0.3f, Skyline = 0.10f; // сколько неба можно срезать сверху, когда места мало

        readonly RawImage now, past;
        readonly Image ember, sun;
        readonly Image[] motes = new Image[Most];
        static readonly Texture2D[] held = new Texture2D[6];
        readonly float high;
        int land = -1;
        bool open;
        float age, fade = 1;

        struct Drift { public Color Tint; public int Count; public float Fall, Side, Sway, Size, Thin; }
        // Лист, пыль, снег, песок, искры, огоньки. Fall: доли картины в секунду, меньше нуля летит вверх
        static readonly Drift[] drifts =
        {
            new Drift { Tint = new Color(1, 0.62f, 0.20f, 0.95f), Count = 11, Fall = 0.075f, Side = 0.030f, Sway = 0.045f, Size = 15, Thin = 0.5f },
            new Drift { Tint = new Color(1, 0.94f, 0.72f, 0.55f), Count = 14, Fall = -0.020f, Side = 0.018f, Sway = 0.020f, Size = 9, Thin = 1 },
            new Drift { Tint = new Color(1, 1, 1, 0.95f), Count = 18, Fall = 0.110f, Side = 0.020f, Sway = 0.022f, Size = 11, Thin = 1 },
            new Drift { Tint = new Color(1, 0.90f, 0.66f, 0.55f), Count = 14, Fall = 0.012f, Side = 0.260f, Sway = 0.012f, Size = 34, Thin = 0.12f },
            new Drift { Tint = new Color(1, 0.55f, 0.16f, 1), Count = 16, Fall = -0.120f, Side = 0.024f, Sway = 0.030f, Size = 10, Thin = 1 },
            new Drift { Tint = new Color(0.46f, 1, 0.78f, 0.80f), Count = 9, Fall = -0.022f, Side = 0.012f, Sway = 0.050f, Size = 20, Thin = 1 },
        };
        /// <summary>Где на картине костёр и где солнце, луна или жерло: доли ширины и высоты от левого верхнего угла.</summary>
        static readonly Vector2[] fires = { new Vector2(0.53f, 0.93f), new Vector2(0.53f, 0.93f), new Vector2(0.17f, 0.90f), new Vector2(0.40f, 0.90f), new Vector2(0.53f, 0.89f), new Vector2(0.37f, 0.92f) };
        static readonly Vector2[] suns = { new Vector2(0.38f, 0.17f), new Vector2(0.375f, 0.18f), new Vector2(0.375f, 0.18f), new Vector2(0.375f, 0.18f), new Vector2(0.57f, 0.19f), new Vector2(0.395f, 0.165f) };
        static readonly Color[] rays = { new Color(1, 0.72f, 0.45f), new Color(1, 0.96f, 0.80f), new Color(1, 0.97f, 0.84f), new Color(1, 0.94f, 0.72f), new Color(1, 0.50f, 0.20f), new Color(0.84f, 0.92f, 1) };

        public Postcard(Transform frame, float height)
        {
            high = height;
            var size = new Vector2(Wide, height);
            past = Minimap.Layer(frame, null, size);
            now = Minimap.Layer(frame, null, size);
            sun = Ui.Pic("glow", frame, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(230, 230), Color.clear);
            ember = Ui.Pic("glow", frame, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(250, 210), Color.clear);
            for (int i = 0; i < Most; i++) motes[i] = Ui.Pic("glow", frame, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(10, 10), Color.clear);
            past.gameObject.SetActive(false);
        }

        public void Show(int of, bool isOpen)
        {
            if (of == land && isOpen == open) return;
            Photo(of);
            if (land >= 0)
            {
                past.texture = now.texture;
                past.color = open ? Color.white : Shut;
                past.uvRect = now.uvRect;
                past.gameObject.SetActive(true);
                fade = 0;
            }
            land = of;
            open = isOpen;
            now.texture = held[of];
            age = 0;
            Pose(0);
        }

        /// <summary>Сама картина земли, без движения: её полосу берут и другие окна. Shape: ширина к высоте.</summary>
        public static Texture2D Photo(int of)
        {
            if (held[of] == null) held[of] = Resources.Load<Texture2D>("Loading/card" + of);
            return held[of];
        }

        public const float Shape = 960f / 1000;

        static readonly Color Shut = new Color(0.30f, 0.34f, 0.46f, 1);

        public void Tick(float dt)
        {
            if (land < 0) return;
            age += dt;
            if (fade < 1 && (fade = Mathf.Min(1, fade + dt / FadeTime)) >= 1) past.gameObject.SetActive(false);
            Pose(age);
        }

        /// <summary>Видимая часть картины: при нехватке высоты срезается немного неба, остальное снизу, где стоят надписи.</summary>
        Rect View(float zoom)
        {
            float tall = high / Whole, top = Mathf.Min(1 - tall, Skyline), w = 1 / zoom, h = tall / zoom;
            return new Rect((1 - w) * 0.5f, 1 - top - tall + (tall - h) * 0.55f, w, h);
        }

        void Pose(float t)
        {
            float zoom = 1.005f + 0.075f * Mathf.Exp(-t * 0.5f);
            Rect see = View(zoom);
            now.uvRect = see;
            Color c = open ? Color.white : Shut;
            c.a = fade;
            now.color = c;
            Glow(ember, fires[land], see, new Color(1, 0.55f, 0.18f), open ? 0.30f + 0.10f * Mathf.Sin(t * 7.3f) + 0.06f * Mathf.Sin(t * 12.7f + 1) : 0);
            Glow(sun, suns[land], see, rays[land], open ? (land == 4 ? 0.34f : 0.26f) + 0.09f * Mathf.Sin(t * 1.3f) : 0);
            Drift d = drifts[land];
            for (int i = 0; i < Most; i++)
            {
                bool on = open && i < d.Count;
                if (motes[i].gameObject.activeSelf != on) motes[i].gameObject.SetActive(on);
                if (!on) continue;
                float a = MeshKit.Hash(i * 5 + 1), b = MeshKit.Hash(i * 5 + 2), s = MeshKit.Hash(i * 5 + 3), pace = 0.7f + 0.6f * s;
                float x = Wrap(a + t * d.Side * pace + Mathf.Sin(t * (0.7f + s) + i * 2) * d.Sway), y = Wrap(b - t * d.Fall * pace);
                float rim = Mathf.Clamp01(Mathf.Min(Mathf.Min(x, 1 - x), Mathf.Min(y, 1 - y)) * 9), size = d.Size * (0.6f + 0.8f * s);
                float blink = land == 5 ? 0.55f + 0.45f * Mathf.Sin(t * (1.1f + s) + i * 3) : land == 4 ? 0.7f + 0.3f * Mathf.Sin(t * 9 * pace + i) : 1;
                Image m = motes[i];
                m.rectTransform.anchoredPosition = new Vector2((x - 0.5f) * (Wide - 12), (y - 0.5f) * (high - 12));
                m.rectTransform.sizeDelta = new Vector2(size, size * d.Thin);
                m.rectTransform.localRotation = Quaternion.Euler(0, 0, land == 0 ? t * 70 * (s - 0.5f) + i * 50 : land == 3 ? 6 : 0);
                Color tint = land == 0 && i % 3 == 0 ? new Color(0.95f, 0.34f, 0.16f, 0.95f) : d.Tint;
                tint.a *= rim * blink * Mathf.Clamp01(t * 2);
                m.color = tint;
            }
        }

        void Glow(Image g, Vector2 at, Rect see, Color c, float k)
        {
            float x = (at.x - see.x) / see.width, y = (1 - at.y - see.y) / see.height;
            float room = Mathf.Min(Mathf.Min(x, 1 - x) * Wide, Mathf.Min(y, 1 - y) * high), size = Mathf.Min(240, room * 2.5f); // свет не выходит за раму
            c.a = size > 40 ? k * fade : 0;
            g.color = c;
            g.rectTransform.sizeDelta = new Vector2(size, size);
            g.rectTransform.anchoredPosition = new Vector2((x - 0.5f) * Wide, (y - 0.5f) * high);
        }

        static float Wrap(float v) { return v - Mathf.Floor(v); }

        /// <summary>Окно закрыто: картины больше не нужны в памяти.</summary>
        public static void Drop()
        {
            for (int i = 0; i < held.Length; i++) if (held[i] != null) { Resources.UnloadAsset(held[i]); held[i] = null; }
        }
    }
}
