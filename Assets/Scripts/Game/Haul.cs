using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Добыча с босса на земле. Из павшего вылетают кристаллы и души, рассыпаются и звенят, а над ними встаёт трофей в лучах.
    /// Когда отряд собирается вместе, камни слетаются к нему, а трофей повисает над вожаком.
    /// </summary>
    public class Haul
    {
        const int Most = 18;
        const float Gravity = 12, FlyTime = 0.42f, Rays = 2.1f;

        enum Way { Hidden, Air, Ground, Home }
        class Gem { public Transform T; public MeshRenderer Look, Fire; public Vector3 At, V, From; public float Size, Turn, Spin, Wait, Fly; public Way Way; public bool Soul; }

        static readonly Color Ice = new Color(0.2f, 0.82f, 1f, 1), Ghost = new Color(0.72f, 1f, 0.98f, 1), Gold = new Color(1f, 0.8f, 0.34f, 1);

        readonly Fx fx;
        readonly Gem[] gems = new Gem[Most];
        readonly Transform prize, turn;
        readonly MeshRenderer look, rays;
        Vector3 born, middle;
        Color glow;
        float age, sparkIn, glintIn;
        bool open;

        /// <summary>Камень долетел до отряда.</summary>
        public System.Action OnCaught;
        /// <summary>Над добычей висит вещь.</summary>
        public bool HasPrize { get; private set; }

        public Haul(Transform parent, Fx fx)
        {
            this.fx = fx;
            Mesh stone = Cut();
            for (int i = 0; i < Most; i++)
            {
                var look = Gfx.Make("loot gem", stone, Gfx.Lit, parent, false);
                var fire = Gfx.Make("loot soul", Models.Env("soul_wisp").Mesh, Gfx.Blaze, parent, false);
                gems[i] = new Gem { Look = look, Fire = fire, T = look.transform };
                look.gameObject.SetActive(false);
                fire.gameObject.SetActive(false);
            }
            prize = new GameObject("trophy").transform;
            prize.SetParent(parent, false);
            turn = new GameObject("turn").transform;
            turn.SetParent(prize, false);
            look = Gfx.Make("thing", stone, Gfx.Lit, turn, false);
            rays = Gfx.Make("rays", Fan(), Gfx.Flat, parent, false);
            Clear();
        }

        /// <summary>Огранённый кристалл: восьмиугольная площадка, два ряда граней короны, пояс и острый низ. Соседние грани разного тона, иначе на ярком свету они сливаются.</summary>
        static Mesh Cut()
        {
            var k = new MeshKit();
            const int n = 8;
            Vector3 tip = new Vector3(0, -0.40f, 0), top = new Vector3(0, 0.23f, 0);
            for (int i = 0; i < n; i++)
            {
                Vector3 p = Rim(i, n, 0.38f, 0.03f), q = Rim(i + 1, n, 0.38f, 0.03f), m = Rim(i + 0.5f, n, 0.33f, 0.12f), s = Rim(i, n, 0.21f, 0.23f), t = Rim(i + 1, n, 0.21f, 0.23f);
                float odd = i % 2 == 0 ? 1 : 0;
                Color low = Color.Lerp(Deep, Ice, 0.25f * odd), deep = Color.Lerp(Deep, Ice, 0.62f - 0.4f * odd), mid = Color.Lerp(Deep, Ice, 0.55f + 0.45f * odd), side = Color.Lerp(Ice, Shine, 0.62f - 0.55f * odd), high = Color.Lerp(Ice, Shine, 0.92f), core = Color.Lerp(Ice, Shine, 0.35f + 0.25f * odd);
                Vector3 belly = Rim(i + 0.5f, n, 0.2f, -0.17f);
                k.Tri(belly, p, q, deep, deep, deep);
                k.Tri(tip, belly, q, low, low, low);
                k.Tri(tip, p, belly, deep, low, low);
                k.Tri(p, m, q, mid, mid, mid);
                k.Tri(p, s, m, side, side, side);
                k.Tri(m, t, q, mid, side, mid);
                k.Tri(m, s, t, high, high, high);
                k.Tri(top, t, s, core, high, high);
            }
            return k.Build("loot crystal");
        }

        static Vector3 Rim(float i, int n, float r, float y) { float a = i * Mathf.PI * 2 / n; return new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r); }

        static readonly Color Deep = new Color(0.03f, 0.33f, 0.66f, 1), Shine = new Color(0.88f, 1f, 1f, 1);

        /// <summary>Лучи веером, лицом к камере: у середины яркие, к концам тают.</summary>
        static Mesh Fan()
        {
            var k = new MeshKit();
            const int n = 11;
            Color low = new Color(1, 1, 1, 0.8f), none = new Color(1, 1, 1, 0);
            for (int i = 0; i < n; i++)
            {
                float mid = i * Mathf.PI * 2 / n, half = Mathf.PI / n * (i % 2 == 0 ? 0.62f : 0.4f), far = i % 2 == 0 ? 1 : 0.78f;
                k.Tri(Vector3.zero, Ray(mid + half) * far, Ray(mid - half) * far, low, none, none);
            }
            for (int i = 0; i < 16; i++) k.Tri(Vector3.zero, Ray((i + 1) * Mathf.PI / 8) * 0.55f, Ray(i * Mathf.PI / 8) * 0.55f, low, none, none);
            return k.Build("trophy rays");
        }

        static Vector3 Ray(float a) { return new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); }

        public void Clear()
        {
            open = HasPrize = false;
            foreach (var g in gems) Hide(g);
            prize.gameObject.SetActive(false);
            rays.gameObject.SetActive(false);
        }

        /// <summary>from — где лежит босс, toward — где отряд: туда камней летит больше. gear — вещь или null.</summary>
        public void Burst(V2 from, V2 toward, int stones, int souls, string gear, Color tone)
        {
            Clear();
            open = true;
            age = 0;
            glow = tone;
            born = Gfx.W(from, 0.9f);
            Vector3 lean = new Vector3(toward.x - from.x, 0, toward.y - from.y).normalized;
            int all = Mathf.Min(Most, stones + souls);
            for (int i = 0; i < all; i++)
            {
                Gem g = gems[i];
                g.Soul = i >= all - souls;
                float a = (i + Random.value * 0.6f) * Mathf.PI * 2 / all, v = 1f + Random.value * 1.7f;
                g.At = born + new Vector3(Mathf.Cos(a) * 0.3f, 0, Mathf.Sin(a) * 0.3f);
                g.V = new Vector3(Mathf.Cos(a) * v, 4.4f + Random.value * 2.8f, Mathf.Sin(a) * v) + lean * (0.5f + Random.value * 1.1f);
                g.Size = g.Soul ? 0.6f : 0.42f + Random.value * 0.28f;
                g.Turn = Random.value * 360;
                g.Spin = 260 + Random.value * 420;
                g.Fly = 0;
                g.Way = Way.Air;
                g.T = g.Soul ? g.Fire.transform : g.Look.transform;
                g.T.gameObject.SetActive(true);
                if (g.Soul) Gfx.Color(g.Fire, Color.white, new Color(0.10f, 0.22f, 0.85f, 0));
                else Gfx.Color(g.Look, Color.white, new Color(Ice.r, Ice.g, Ice.b, 0.04f));
            }
            HasPrize = gear != null;
            if (HasPrize) Hang(Models.Env("gear_" + gear));
        }

        /// <summary>Ставит вещь серединой в точку и поворачивает длинную стороной вверх.</summary>
        void Hang(StaticModel m)
        {
            look.GetComponent<MeshFilter>().sharedMesh = m.Mesh;
            look.sharedMaterial = m.Paint != null && Quality.Level != Quality.Fast ? Gfx.Painted("kit", false) : Gfx.Lit;
            Vector3 low = m.Points[0], high = m.Points[0];
            foreach (var p in m.Points)
            {
                low = new Vector3(Mathf.Min(low.x, p.x), Mathf.Min(low.y, p.y), Mathf.Min(low.z, p.z));
                high = new Vector3(Mathf.Max(high.x, p.x), Mathf.Max(high.y, p.y), Mathf.Max(high.z, p.z));
            }
            Vector3 size = high - low;
            middle = (low + high) * 0.5f;
            float most = Mathf.Max(size.x, Mathf.Max(size.y, size.z));
            Quaternion stand = Quaternion.identity;
            if (size.z >= most && size.z > size.y * 1.5f) stand = Quaternion.Euler(middle.z >= 0 ? -90 : 90, 0, 0); // остриём вверх
            else if (size.x >= most && size.x > size.y * 1.5f) stand = Quaternion.Euler(0, 0, middle.x >= 0 ? 90 : -90);
            else if (middle.y < -size.y * 0.3f) stand = Quaternion.Euler(180, 0, 0);
            Vector3 deep = stand * size; // тонкой стороной к камере вещь почти не видна, поэтому её разворачивает плашмя
            if (Mathf.Abs(deep.x) < Mathf.Abs(deep.z) * 0.8f) stand = Quaternion.Euler(0, 90, 0) * stand;
            float fit = (Mathf.Abs(deep.y) >= most * 0.98f && most > Mathf.Max(Mathf.Abs(deep.x), Mathf.Abs(deep.z)) * 1.4f ? 1.6f : 1.05f) / Mathf.Max(0.1f, most);
            look.transform.localScale = Vector3.one * fit;
            look.transform.localRotation = stand;
            look.transform.localPosition = stand * (middle * -fit);
            prize.gameObject.SetActive(true);
            rays.gameObject.SetActive(true);
        }

        /// <summary>Камни поднимаются с земли и по одному летят к отряду.</summary>
        public void Gather(float wait)
        {
            int n = 0;
            foreach (var g in gems) if (g.Way != Way.Hidden) { g.Wait = wait + 0.045f * n++; g.Fly = 0; }
        }

        /// <summary>to — середина отряда, above — место трофея над вожаком, carry — насколько трофей уже там, gone — вожак его забрал, 0…1.</summary>
        public void Tick(float dt, float time, Camera cam, Vector3 to, Vector3 above, float carry, float gone)
        {
            if (!open) return;
            age += dt;
            foreach (var g in gems) if (g.Way != Way.Hidden) Move(g, dt, time, to);
            Glints(dt);
            if (!HasPrize) return;
            // Трофей вылетает рывком, замирает над добычей, потом плывёт к вожаку
            float up = Mathf.Clamp01(age / 0.55f), spring = 1 - (1 - up) * (1 - up) * (1 - up);
            Vector3 hover = born + new Vector3(0, 1.55f * spring, 0), at = Vector3.Lerp(hover, above, carry);
            at.y += Mathf.Sin(carry * Mathf.PI) * 0.5f + Mathf.Sin(time * 2.1f) * 0.06f - gone * gone * 1.3f;
            float size = Mathf.Clamp01(age / 0.3f) * (1 - gone) * (1 + 0.35f * Mathf.Sin(up * Mathf.PI));
            prize.position = at;
            prize.localScale = Vector3.one * Mathf.Max(0.001f, size);
            turn.localRotation = Quaternion.Euler(0, Mathf.Sin(time * 1.3f) * 42 + (1 - spring) * 540, 0);
            prize.rotation = cam.transform.rotation * Quaternion.Euler(0, 180, 13);
            rays.transform.position = at + cam.transform.forward * 0.6f;
            rays.transform.rotation = cam.transform.rotation * Quaternion.Euler(0, 0, -time * 14);
            rays.transform.localScale = Vector3.one * Mathf.Max(0.001f, Rays * size);
            Gfx.Color(rays, new Color(glow.r, glow.g, glow.b, 0.75f + 0.12f * Mathf.Sin(time * 3)), Color.clear);
            sparkIn -= dt;
            if (sparkIn > 0 || gone > 0) return;
            sparkIn = 0.07f;
            float a = Random.value * Mathf.PI * 2, r = 0.3f + Random.value * 0.5f;
            fx.Bits.Emit(Random.value < 0.4f ? Particles.Star : Particles.Glow, Particles.Pose.Camera, at + cam.transform.rotation * new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, -0.3f), new Vector3(0, 0.25f + Random.value * 0.4f, 0), 0.6f + Random.value * 0.5f, 0.17f, 0.02f, new Color(1, 0.96f, 0.8f, 1), new Color(glow.r, glow.g, glow.b, 0), true, 0, 0.4f, Random.value * 3, Random.value * 2 - 1);
        }

        void Move(Gem g, float dt, float time, Vector3 to)
        {
            g.Turn += g.Spin * dt;
            if (g.Wait > 0 && (g.Wait -= dt) <= 0) { g.Way = Way.Home; g.From = g.At; }
            if (g.Way == Way.Air)
            {
                g.V.y -= Gravity * dt;
                g.At += g.V * dt;
                float floor = 0.2f * g.Size;
                if (g.At.y < floor && g.V.y < 0)
                {
                    g.At.y = floor;
                    if (g.V.y > -1.6f) { g.Way = Way.Ground; g.Spin = 40; }
                    g.V = new Vector3(g.V.x * 0.55f, -g.V.y * 0.42f, g.V.z * 0.55f);
                }
                if (g.Soul && Random.value < dt * 22) Trace(g);
            }
            else if (g.Way == Way.Home)
            {
                g.Fly += dt / FlyTime;
                float k = Mathf.Clamp01(g.Fly);
                g.At = Vector3.Lerp(g.From, to, k * k) + new Vector3(0, Mathf.Sin(k * Mathf.PI) * 0.9f, 0);
                if (Random.value < dt * 40) Trace(g);
                if (k >= 1)
                {
                    Hide(g);
                    Color c = g.Soul ? Ghost : Ice;
                    fx.Bits.Emit(Particles.Star, Particles.Pose.Camera, to, Vector3.zero, 0.22f, 0.3f, 0.75f, new Color(1, 1, 1, 1), new Color(c.r, c.g, c.b, 0), true, 0, 0, Random.value * 6);
                    if (OnCaught != null) OnCaught();
                    return;
                }
            }
            float bob = g.Way == Way.Ground ? 0.03f + 0.03f * Mathf.Sin(time * 3 + g.Size * 40) : 0;
            g.T.position = g.At + new Vector3(0, bob, 0);
            g.T.rotation = Quaternion.Euler(g.Soul || g.Way == Way.Ground ? 0 : g.Turn * 0.7f, g.Turn, 0); // огонёк души не кувыркается
            g.T.localScale = Vector3.one * (g.Size * (g.Way == Way.Home ? 1 - 0.45f * Mathf.Clamp01(g.Fly) : 1));
        }

        static void Hide(Gem g)
        {
            g.Way = Way.Hidden;
            if (g.T.gameObject.activeSelf) g.T.gameObject.SetActive(false);
        }

        /// <summary>На гранях лежащего кристалла то и дело вспыхивает блик.</summary>
        void Glints(float dt)
        {
            glintIn -= dt;
            if (glintIn > 0) return;
            glintIn = 0.09f;
            Gem g = gems[(int)(Random.value * (Most - 0.01f))];
            if (g.Way != Way.Ground || g.Soul) return;
            Vector3 at = g.At + new Vector3((Random.value - 0.5f) * 0.5f, 0.22f + Random.value * 0.1f, (Random.value - 0.5f) * 0.3f) * g.Size;
            fx.Bits.Emit(Particles.Star, Particles.Pose.Camera, at, Vector3.zero, 0.32f, 0.12f, 0.5f, new Color(1, 1, 1, 1), new Color(0.5f, 0.9f, 1f, 0), true, 0, 0, Random.value * 3, 1.5f);
        }

        void Trace(Gem g)
        {
            Color c = g.Soul ? Ghost : Ice;
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, g.At, Vector3.zero, 0.3f, 0.22f, 0.04f, new Color(c.r, c.g, c.b, 0.8f), new Color(c.r, c.g, c.b, 0), true);
        }
    }
}
