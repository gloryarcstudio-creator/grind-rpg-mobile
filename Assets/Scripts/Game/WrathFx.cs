using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Ярость из предложения: вспышка вокруг отряда, потом языки пламени у каждого героя, пока она действует.</summary>
    public partial class Fx
    {
        float wrathIn;

        public void WrathOn(V2 at)
        {
            Ring(at, new Color(1f, 0.42f, 0.1f, 1f), 3.4f, 0.55f);
            for (int i = 20; i > 0; i--)
            {
                Vector3 v = Around(3.2f, 1.2f + R * 2);
                Fire(Gfx.W(at, 0.4f) + v * 0.1f, v, 0.4f + R * 0.3f, 0.8f + R * 0.4f);
            }
        }

        public void Wrath(List<Unit> party, float dt)
        {
            wrathIn -= dt;
            if (wrathIn > 0) return;
            wrathIn = 0.06f * Thin;
            foreach (var u in party)
            {
                // Низкие языки кольцом у ног и редкие искры над плечами: героя за огнём видно
                Fire(Gfx.W(u.Pos, 0.12f) + On(R * 6.28f, 0.42f + R * 0.16f, 0), new Vector3(0, 1.5f + R * 0.9f, 0), 0.38f + R * 0.2f, 0.62f + R * 0.3f);
                if (R < 0.35f) Fire(Gfx.W(u.Pos, 1.1f + R * 0.6f) + On(R * 6.28f, 0.28f, 0), new Vector3(0, 1.6f, 0), 0.4f, 0.4f);
            }
        }
    }
}
