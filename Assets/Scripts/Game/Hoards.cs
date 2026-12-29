using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Сундуки с вещами на карте. Закрытый поблёскивает и очерчен кругом: пока отряд стоит внутри, круг заполняется,
    /// потом крышка откидывается, и содержимое исчезает. Открытый остаётся пустым до следующего круга.
    /// </summary>
    public class Hoards
    {
        class Box
        {
            public Transform Root, Lid, Loot;
            public MeshRenderer Glow;
            /// <summary>Насколько откинута крышка, её скорость и сколько прошло с открытия.</summary>
            public float Swing, Speed, Since, SparkIn;
        }

        const float Hinge = 0.41f, Back = -0.36f, Wide = 112;

        readonly World world;
        readonly Particles bits;
        readonly Box[] boxes;
        readonly MeshRenderer circle, load;

        public Hoards(World world, Transform parent, Particles bits)
        {
            this.world = world;
            this.bits = bits;
            var halo = new MeshKit();
            halo.Ring(0, 0.8f, 28, new Color(1f, 0.8f, 0.35f, 0.6f), new Color(1f, 0.7f, 0.25f, 0.3f));
            halo.Ring(0.8f, 1.9f, 28, new Color(1f, 0.7f, 0.25f, 0.3f), new Color(1f, 0.6f, 0.2f, 0f));
            Mesh haloMesh = halo.Build("hoard light");

            boxes = new Box[world.Caches.Count];
            for (int i = 0; i < boxes.Length; i++)
            {
                Hoard c = world.Caches[i];
                var b = boxes[i] = new Box { Root = new GameObject("hoard").transform, Swing = c.Open ? 1 : 0, Since = c.Open ? 9 : 0 };
                b.Root.SetParent(parent, false);
                b.Root.position = Gfx.W(c.Pos);
                // Замком к камере, у каждого свой небольшой доворот
                b.Root.rotation = Quaternion.Euler(0, 180 + (MeshKit.Hash(i * 37 + 3) - 0.5f) * 50, 0);
                Gfx.Make("box", Models.Env("hoard").Mesh, Gfx.Lit, b.Root);
                b.Loot = Gfx.Make("loot", Models.Env("hoard_loot").Mesh, Gfx.Lit, b.Root, false).transform;
                b.Lid = Gfx.Make("lid", Models.Env("hoard_lid").Mesh, Gfx.Lit, b.Root).transform;
                b.Lid.localPosition = new Vector3(0, Hinge, Back);
                b.Glow = Gfx.Make("hoard light", haloMesh, Gfx.Shine, b.Root, false);
                b.Glow.transform.localPosition = Vector3.up * 0.05f;
            }

            var rim = new MeshKit();
            const float r = Content.CacheRadius;
            Color gold = new Color(1f, 0.85f, 0.45f, 0.85f);
            rim.Ring(r - 0.07f, r, 40, gold, gold);
            rim.Ring(r, r + 0.18f, 40, new Color(1f, 0.85f, 0.45f, 0.35f), new Color(1f, 0.85f, 0.45f, 0f));
            circle = Gfx.Make("hoard circle", rim.Build("hoard circle"), Gfx.Flat, parent, false);
            var fill = new MeshKit();
            fill.Ring(0f, r, 40, new Color(1f, 0.8f, 0.3f, 0.2f), new Color(1f, 0.8f, 0.3f, 0.65f));
            load = Gfx.Make("hoard load", fill.Build("hoard load"), Gfx.Flat, parent, false);
            circle.gameObject.SetActive(false);
            load.gameObject.SetActive(false);
        }

        public void Tick(float dt, float time, Vector3 focus)
        {
            int close = -1;
            for (int i = 0; i < boxes.Length; i++)
            {
                Box b = boxes[i];
                bool near = (b.Root.position - focus).sqrMagnitude < 24 * 24, open = world.Caches[i].Open;
                if (b.Root.gameObject.activeSelf != near) b.Root.gameObject.SetActive(near);
                if (!near) continue;
                if (!open) { b.Swing = b.Speed = b.Since = 0; if ((b.Root.position - focus).sqrMagnitude < 9 * 9) close = i; }
                else if (b.Since < 6)
                {
                    // Крышка пружинит: откидывается с размахом и успокаивается
                    b.Since += dt;
                    for (int k = 0; k < 2; k++)
                    {
                        b.Speed = (b.Speed + (1 - b.Swing) * 120 * dt * 0.5f) * Mathf.Exp(-9 * dt * 0.5f);
                        b.Swing += b.Speed * dt * 0.5f;
                    }
                }
                // Перед открытием крышка дрожит
                float shiver = i == world.AtCache ? Mathf.Sin(time * 46) * 2.2f * world.CacheProgress + world.CacheProgress * 5 : 0;
                b.Lid.localRotation = Quaternion.Euler(-b.Swing * Wide - shiver, 0, 0);
                float left = open ? Mathf.Clamp01(1.5f - b.Since * 1.4f) : 1;
                bool full = left > 0 && (open || shiver != 0);
                if (b.Loot.gameObject.activeSelf != full) b.Loot.gameObject.SetActive(full);
                if (full) b.Loot.localScale = new Vector3(1, open ? 0.4f + left * 0.6f : 1, 1);
                b.Glow.gameObject.SetActive(left > 0);
                if (left > 0) Gfx.Color(b.Glow, new Color(1, 1, 1, left * (open ? 1.5f : 0.62f + Mathf.Sin(time * 2.4f + i) * 0.2f)), Color.clear);
                b.SparkIn -= dt;
                if (left <= 0 || b.SparkIn > 0) continue;
                b.SparkIn = open ? 0.03f : 0.22f;
                float a = Random.value * Mathf.PI * 2, r = 0.25f + Random.value * 0.45f;
                Vector3 at = b.Root.position + new Vector3(Mathf.Cos(a) * r, 0.35f + Random.value * 0.4f, Mathf.Sin(a) * r * 0.7f);
                bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3(0, open ? 1.6f + Random.value * 1.8f : 0.35f + Random.value * 0.3f, 0), 0.9f + Random.value * 0.5f, 0.13f, 0.02f, new Color(1f, 0.88f, 0.5f, 1f), new Color(1f, 0.7f, 0.2f, 0f), true, 0, 0.2f, 0, 0, 0.6f);
            }

            bool shown = close >= 0;
            if (circle.gameObject.activeSelf != shown) circle.gameObject.SetActive(shown);
            bool filling = shown && world.AtCache == close;
            if (load.gameObject.activeSelf != filling) load.gameObject.SetActive(filling);
            if (!shown) return;
            Vector3 p = Gfx.W(world.Caches[close].Pos);
            circle.transform.position = p + Vector3.up * 0.06f;
            bool inside = V2.Dist(world.Caches[close].Pos, world.Pos) < Content.CacheRadius;
            float beat = Mathf.Sin(time * 5) * 0.12f;
            Gfx.Color(circle, inside && world.InCombat ? new Color(1f, 0.34f, 0.3f, 0.95f) : new Color(1, 1, 1, 0.8f + beat), Color.clear); // пока идёт бой, сундук не открыть
            if (!filling) return;
            load.transform.position = p + Vector3.up * 0.08f;
            load.transform.localScale = new Vector3(world.CacheProgress, 1, world.CacheProgress);
        }
    }
}
