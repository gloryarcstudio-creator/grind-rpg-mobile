using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Сундук на помосте: падает сверху, трясётся всё сильнее, распахивается и светит цветом того, что внутри.
    /// Что и когда из него вылетает, решает Hud, здесь только сам предмет и его свет.
    /// </summary>
    public class Casket
    {
        const float Hinge = 0.41f, Back = -0.36f, Wide = 116, Size = 1.3f, Sky = 6.5f, Fall = 0.4f;

        readonly Transform root, lid, loot, light;
        readonly MeshRenderer beam, crack;
        readonly Fx fx;
        Color glow;
        float age, swing, speed, squash, squashSpeed, flash, sparkIn;
        bool open, landed;

        public bool Landed { get { return landed; } }
        /// <summary>Насколько сильно сундук трясётся перед открытием, от 0 до 1.</summary>
        public float Tremble;

        public Casket(Transform parent, Fx fx, bool rich)
        {
            this.fx = fx;
            string name = rich ? "elite" : "hoard";
            root = new GameObject("casket " + name).transform;
            root.SetParent(parent, false);
            root.localRotation = Quaternion.Euler(0, 180 - 14, 0); // замком к камере, чуть вполоборота
            Gfx.Make("box", Models.Env(name).Mesh, Gfx.Lit, root);
            loot = Gfx.Make("loot", Models.Env("hoard_loot").Mesh, Gfx.Lit, root, false).transform;
            lid = Gfx.Make("lid", Models.Env(name + "_lid").Mesh, Gfx.Lit, root).transform;
            lid.localPosition = new Vector3(0, Hinge, Back);

            // Столб света из сундука: книзу узкий и яркий, кверху расходится и тает
            var k = new MeshKit();
            const int n = 10;
            for (int i = 0; i < n; i++)
            {
                float a = i / (float)n * 2 - 1, b = (i + 1) / (float)n * 2 - 1;
                Color la = new Color(1, 1, 1, 0.75f * (1 - a * a)), lb = new Color(1, 1, 1, 0.75f * (1 - b * b)), none = new Color(1, 1, 1, 0);
                Vector3 p = new Vector3(a * 0.62f, 0, 0), q = new Vector3(b * 0.62f, 0, 0), r = new Vector3(b * 1.7f, 1, 0), s = new Vector3(a * 1.7f, 1, 0);
                k.Tri(p, s, r, la, none, none);
                k.Tri(p, r, q, la, none, lb);
            }
            light = new GameObject("light").transform;
            light.SetParent(parent, false);
            beam = Gfx.Make("beam", k.Build("casket beam"), Gfx.Shine, light, false);
            // Полоска света в щели под крышкой, видна до открытия
            var c = new MeshKit();
            for (int i = 0; i < n; i++)
            {
                float a = i / (float)n * 2 - 1, b = (i + 1) / (float)n * 2 - 1;
                Color la = new Color(1, 1, 1, 0.95f * (1 - a * a)), lb = new Color(1, 1, 1, 0.95f * (1 - b * b)), none = new Color(1, 1, 1, 0);
                foreach (float edge in new[] { -0.17f, 0.22f })
                {
                    c.Tri(new Vector3(a * 0.72f, 0, 0), new Vector3(a * 0.72f, edge, 0), new Vector3(b * 0.72f, 0, 0), la, none, lb);
                    c.Tri(new Vector3(b * 0.72f, 0, 0), new Vector3(a * 0.72f, edge, 0), new Vector3(b * 0.72f, edge, 0), lb, none, none);
                }
            }
            crack = Gfx.Make("crack", c.Build("casket crack"), Gfx.Shine, light, false);
            Hide();
        }

        public void Hide() { root.gameObject.SetActive(false); light.gameObject.SetActive(false); }

        /// <summary>Сундук снова наверху и закрыт. glow — намёк на лучшее, что в нём лежит.</summary>
        public void Drop(Color glow)
        {
            this.glow = glow;
            age = swing = speed = squash = squashSpeed = flash = Tremble = 0;
            open = landed = false;
            root.gameObject.SetActive(true);
            light.gameObject.SetActive(true);
            root.localPosition = Vector3.up * Sky;
        }

        public void Open() { open = true; flash = 1; squashSpeed = 5; }

        /// <summary>Из сундука вылетела находка: он подпрыгивает, свет меняет цвет.</summary>
        public void Pop(Color color) { glow = color; flash = 1; squashSpeed = 3.6f; }

        public void Tick(float dt, float time, Vector3 at)
        {
            age += dt;
            float t = Mathf.Clamp01(age / Fall), y = Sky * (1 - t * t);
            if (t >= 1 && !landed)
            {
                landed = true;
                squashSpeed = 6.5f;
                for (int i = 0; i < 26; i++)
                {
                    float a = i * Mathf.PI * 2 / 26 + Random.value * 0.2f, v = 1.6f + Random.value * 1.4f;
                    var dust = new Color(0.62f, 0.55f, 0.46f, 0.55f);
                    fx.Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + new Vector3(Mathf.Cos(a) * 0.7f, 0.08f, Mathf.Sin(a) * 0.5f), new Vector3(Mathf.Cos(a) * v, 0.3f + Random.value * 0.5f, Mathf.Sin(a) * v * 0.7f), 0.5f + Random.value * 0.4f, 0.3f, 0.8f, dust, new Color(dust.r, dust.g, dust.b, 0), false, -0.2f, 3f, Random.value * 6, Random.value - 0.5f);
                }
            }

            // Сундук пружинит от удара и от каждой находки
            for (int i = 0; i < 2; i++)
            {
                squashSpeed = (squashSpeed - squash * 420 * dt * 0.5f) * Mathf.Exp(-11 * dt * 0.5f);
                squash += squashSpeed * dt * 0.5f;
            }
            float shake = open ? 0 : Tremble;
            root.localPosition = new Vector3(0, y + Mathf.Abs(Mathf.Sin(time * 15)) * 0.09f * shake, 0);
            root.localScale = new Vector3(Size * (1 + squash * 0.45f), Size * (1 - squash), Size * (1 + squash * 0.45f));
            root.localRotation = Quaternion.Euler(0, 166 + Mathf.Sin(time * 23) * 3f * shake, Mathf.Sin(time * 41) * 4f * shake);

            if (open)
                for (int i = 0; i < 2; i++)
                {
                    speed = (speed + (1 - swing) * 130 * dt * 0.5f) * Mathf.Exp(-9 * dt * 0.5f);
                    swing += speed * dt * 0.5f;
                }
            lid.localRotation = Quaternion.Euler(-swing * Wide - (shake * 7 + Mathf.Max(0, Mathf.Sin(time * 30)) * 6 * shake), 0, 0);
            bool full = open || shake > 0;
            if (loot.gameObject.activeSelf != full) loot.gameObject.SetActive(full);

            flash = Mathf.MoveTowards(flash, 0, dt * 1.8f);
            float high = open ? Mathf.Clamp01(swing) : 0;
            light.localPosition = new Vector3(0, y + Hinge * Size, -0.1f);
            beam.transform.localScale = new Vector3(0.9f + flash * 0.35f, 0.001f + high * (3f + flash * 1.2f), 1);
            Gfx.Color(beam, new Color(glow.r, glow.g, glow.b, high * (0.4f + Mathf.Sin(time * 3.1f) * 0.06f + flash * 0.4f)), Color.clear);
            crack.transform.localPosition = new Vector3(0, 0.02f, -0.62f);
            Gfx.Color(crack, new Color(glow.r, glow.g, glow.b, open ? 0 : shake * (0.75f + Mathf.Sin(time * 30) * 0.25f)), Color.clear);

            sparkIn -= dt;
            if (!landed || sparkIn > 0 || !open && shake <= 0) return;
            sparkIn = open ? 0.035f : 0.06f;
            float side = Random.value * 2 - 1;
            var warm = Color.Lerp(glow, new Color(1f, 0.88f, 0.5f, 1), Random.value);
            fx.Bits.Emit(Random.value < 0.25f ? Particles.Star : Particles.Glow, Particles.Pose.Camera, at + new Vector3(side * 0.62f, Hinge * Size + 0.1f, -0.2f - Random.value * 0.3f), new Vector3(side * 0.7f, (open ? 1.5f : 0.7f) + Random.value * 1.6f, 0), 0.7f + Random.value * 0.6f, 0.15f, 0.03f, new Color(warm.r, warm.g, warm.b, 1), new Color(glow.r, glow.g, glow.b, 0), true, 0.2f, 0.5f, Random.value * 3, Random.value * 3 - 1.5f);
        }
    }
}
