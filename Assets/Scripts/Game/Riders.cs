using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Наездники в открытых песках: из-под лап летит пыль, а завидев отряд, гиена хохочет и несётся на него.
    /// Куда они скачут и как налетают, решает Roamers.cs.
    /// </summary>
    public partial class GameRoot
    {
        const float RideHeard = 13f;
        /// <summary>Кто сейчас скачет на отряд: по этому списку крик звучит один раз за погоню.</summary>
        readonly HashSet<int> charging = new HashSet<int>();

        static float RidePace(Enemy e) { return e.Def.Speed * e.Pace * (e.Wheel > 0 ? Content.WheelPace : e.Angry ? 1 : Content.RoamPace); }

        void Ride(Enemy e, Actor a)
        {
            bool comes = e.Alive && e.Angry;
            if (comes != charging.Contains(e.Index))
            {
                if (comes) { charging.Add(e.Index); sfx.Play("cackle", e.Pos, 1.1f, 0.6f); }
                else charging.Remove(e.Index);
            }
            if (!e.Alive || !a.Stepped || !e.Moving) return;
            V2 heels = e.Pos - e.Dir * (a.Tall * 0.32f);
            fx.Dust(Gfx.W(heels, 0.1f), DustColor(heels), e.Wheel > 0 ? 6 : 4, 1.3f, e.Wheel > 0 ? 1.15f : 0.95f);
            float far = V2.Dist(e.Pos, world.Pos);
            if (far < RideHeard) sfx.Play("sand", e.Pos, 0.8f, 0.3f * (1 - far / RideHeard));
        }
    }
}
