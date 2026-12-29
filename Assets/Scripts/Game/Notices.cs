using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Доски заказов на поле: круг, где отряд читает листки, и значок над доской, пока их не прочитали. Сами доски стоят в Scenery.</summary>
    public class Notices
    {
        const float Sees = 17, Calls = 11;
        static readonly Color Fresh = MeshKit.Hex(0xFFD36A), Quiet = MeshKit.Hex(0xB9C4D6);

        class Post { public Board Def; public MeshRenderer Ring; public float Glow; }

        readonly World world;
        readonly Fx fx;
        readonly Bars bars;
        readonly Post[] all;
        readonly RectTransform mark;
        float size, moteIn;

        public Notices(World world, Transform parent, Fx fx, Bars bars)
        {
            this.world = world; this.fx = fx; this.bars = bars;
            var kit = new MeshKit();
            kit.Ring(0f, 0.8f, 36, new Color(1, 1, 1, 0.05f), new Color(1, 1, 1, 0.2f));
            kit.Ring(0.8f, 0.88f, 36, new Color(1, 1, 1, 0.95f), new Color(1, 1, 1, 0.95f));
            kit.Ring(0.88f, 1f, 36, new Color(1, 1, 1, 0.4f), new Color(1, 1, 1, 0f));
            Mesh ring = kit.Build("board mark");
            all = new Post[world.Map.Boards.Count];
            for (int i = 0; i < all.Length; i++)
            {
                var p = all[i] = new Post { Def = world.Map.Boards[i] };
                p.Ring = Gfx.Make("board mark", ring, Gfx.Flat, parent, false);
                p.Ring.transform.position = Gfx.W(p.Def.Front, 0.08f);
                p.Ring.gameObject.SetActive(false);
            }
            mark = Ui.Icn("board", bars.Root.transform, Vector2.zero, Vector2.zero, 74).rectTransform;
            mark.gameObject.SetActive(false);
        }

        public void Tick(float dt, float time, Vector3 focus, bool scene)
        {
            Post call = null;
            foreach (var p in all)
            {
                Vector3 at = Gfx.W(p.Def.Front);
                bool on = (at - focus).sqrMagnitude < Sees * Sees && p.Def.Land <= world.OpenGates;
                if (p.Ring.gameObject.activeSelf != on) p.Ring.gameObject.SetActive(on);
                if (!on) continue;
                bool fresh = !world.BoardRead(p.Def.Land), left = world.OrdersLeft(p.Def.Land) > 0;
                p.Glow = Mathf.MoveTowards(p.Glow, fresh ? 1 : left ? 0.45f : 0.2f, dt * 1.5f);
                Color c = Color.Lerp(Quiet, Fresh, p.Glow);
                Gfx.Color(p.Ring, new Color(c.r, c.g, c.b, p.Glow * (0.85f + Mathf.Sin(time * 2.4f) * 0.15f)), Color.clear);
                p.Ring.transform.localScale = Vector3.one * (1 + (fresh ? Mathf.Sin(time * 2.4f) * 0.04f : 0));
                if (!fresh) continue;
                if (V2.Dist(p.Def.At, world.Pos) < Calls) call = p;
                moteIn -= dt;
                if (moteIn > 0) continue;
                moteIn = 0.16f;
                float a = Random.value * Mathf.PI * 2;
                fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(p.Def.Front, 0.1f) + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * 0.85f, new Vector3(0, 0.6f + Random.value * 0.5f, 0), 1.1f, 0.14f, 0.04f, new Color(1f, 0.82f, 0.36f, 0.9f), new Color(1f, 0.7f, 0.3f, 0), false);
            }
            size = Mathf.MoveTowards(size, call != null && !scene && !world.Dead && !world.InCombat ? 1 : 0, dt * 5);
            if (mark.gameObject.activeSelf != size > 0) mark.gameObject.SetActive(size > 0);
            if (size <= 0) return;
            if (call != null) mark.anchoredPosition = bars.ToUi(Gfx.W(call.Def.At, 2.5f)) + new Vector2(0, 40 + Mathf.Sin(time * 3.6f) * 5);
            mark.localScale = Vector3.one * (size * (1 + Mathf.Sin(time * 3.6f) * 0.05f));
        }
    }
}
