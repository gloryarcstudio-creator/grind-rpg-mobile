using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Просветы: крыша, шатёр, вышка или скала растворяются ровно там, где за ними стоит кто-то из отряда или враг, который с ним дерётся.
    /// Остальное здание целое. Те же бойцы и враги просят уступить место кнопкам по бокам (Yield.cs). Само растворение в шейдере, EmberGap в EmberCommon.cginc.
    /// </summary>
    public class Gaps
    {
        const int Most = 10; // столько же в EmberCommon.cginc
        struct Spot { public Vector3 At; public float Tall, Open, Far; public bool Calm; }
        /// <summary>Ближе этого крона расступается и перед мирным зверем: сквозь листья видно его самого, а не пятно.</summary>
        const float Near = 7;
        readonly List<Spot> spots = new List<Spot>();
        readonly Dictionary<int, float> foes = new Dictionary<int, float>();
        readonly Vector4[] all = new Vector4[Most];
        bool any;

        /// <summary>Свой: просвет для него открыт всегда.</summary>
        public void Ours(Vector3 at, float tall) { spots.Add(new Spot { At = at, Tall = tall, Open = 1, Far = -1 }); }

        /// <summary>Враг: просвет раскрывается, когда он вступает в бой или просто стоит неподалёку, и смыкается, когда он ушёл.</summary>
        public void Foe(Enemy e, Vector3 at, float tall, bool fights, bool mild, float dt, V2 squad)
        {
            float open, far = V2.Dist(e.Pos, squad);
            bool held = foes.TryGetValue(e.Index, out open), near = mild && far < (held ? Near + 1 : Near);
            if (!held && !fights && !near) return;
            open = Mathf.MoveTowards(open, fights || near ? 1 : 0, dt * (fights ? 4 : 2.2f));
            if (open <= 0) { foes.Remove(e.Index); return; }
            foes[e.Index] = open;
            spots.Add(new Spot { At = at, Tall = tall, Open = open, Calm = !fights, Far = far + (fights ? 0 : 30) }); // просветов на всех может не хватить: сначала те, кто дерётся
        }

        /// <summary>Раз в кадр, когда камера уже на месте. shown — нужны ли просветы сейчас.</summary>
        public void Flush(Camera cam, bool shown, Hud hud, Bars bars)
        {
            if (!shown || spots.Count == 0)
            {
                spots.Clear();
                if (!any) return;
                any = false;
                System.Array.Clear(all, 0, Most);
                Gfx.Gaps(all, 0);
                return;
            }
            any = true;
            foreach (var s in spots)
            {
                if (s.Open < 0.5f || s.Calm) continue; // ради мирных кнопки по бокам не уступают
                Vector2 feet = bars.ToUi(s.At), head = bars.ToUi(s.At + new Vector3(0, s.Tall, 0));
                hud.Meet(feet, head.y + (s.Far < 0 ? 0 : 70), (head.y - feet.y) * 0.4f); // над врагом ещё полоска
            }
            float half = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            for (int i = 0; i < Most; i++)
            {
                int best = -1;
                for (int k = 0; k < spots.Count; k++) if (best < 0 || spots[k].Far < spots[best].Far) best = k; // сначала свои, потом враги, кто ближе
                if (best < 0) { all[i] = new Vector4(0, 0, 0, 0); continue; }
                Spot s = spots[best];
                spots.RemoveAt(best);
                Vector3 v = cam.WorldToViewportPoint(s.At + new Vector3(0, s.Tall * 0.5f, 0));
                float radius = (s.Calm ? s.Tall * 0.44f + 0.12f : s.Tall * 0.5f + 0.35f) * Mathf.Max(0.05f, s.Open); // перед мирным просвет тесный, дерево остаётся деревом
                all[i] = v.z < 1 ? new Vector4(0, 0, 0, 0) : new Vector4(v.x, v.y, 2 * v.z * half / radius, v.z);
            }
            spots.Clear();
            Vector3 ahead = cam.transform.forward;
            float flat = Mathf.Max(0.2f, new Vector2(ahead.x, ahead.z).magnitude);
            Gfx.Gaps(all, 2 * half * -ahead.y / flat);
        }
    }
}
