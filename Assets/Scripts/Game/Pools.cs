using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// То, что разлилось или раскрылось на земле: лужи яда, тлеющая земля, могилы. Картину рисует EmberPool.shader,
    /// здесь место, размер и то, что над лужей поднимается.
    /// </summary>
    public partial class Fx
    {
        const int Poison = 0, Coals = 1, Grave = 2;
        const float PuddlePad = 0.4f; // запас под тёмную кромку и отвал земли, то же число в шейдере
        static readonly Color PoisonVein = new Color(0.74f, 1f, 0.3f, 1), CoalLight = new Color(1f, 0.6f, 0.2f, 1);
        readonly List<MeshRenderer> pools = new List<MeshRenderer>();
        readonly List<Venom> venoms = new List<Venom>();
        float bubbleIn;

        /// <summary>heat — жар углей или то, насколько могила готова, flat — во сколько раз сплющена по глубине, seen — насколько видна.</summary>
        static void Puddle(MeshRenderer look, int kind, V2 at, float size, float high, float heat, float seen, float flat = 1)
        {
            look.transform.position = Gfx.W(at, high);
            look.transform.localScale = new Vector3(size + PuddlePad, 1, (size + PuddlePad) * flat);
            Color light = kind == Poison ? PoisonVein : kind == Coals ? CoalLight : SoulGreen;
            light.a = seen;
            Gfx.Color(look, light, new Color(heat, size, kind, flat));
        }

        MeshRenderer NewPuddle(string name)
        {
            MeshRenderer p = Gfx.Make(name, Tile(), Gfx.Pool, root, false);
            p.gameObject.SetActive(false);
            return p;
        }

        /// <summary>Рисует ядовитые лужи и пузыри на них.</summary>
        public void Venoms(float dt, float time, List<Venom> all)
        {
            CampFires(dt, time, all);
            var list = venoms;
            list.Clear();
            foreach (var v in all) if (!v.Burns) list.Add(v);
            while (pools.Count < list.Count) pools.Add(NewPuddle("venom"));
            bubbleIn -= dt;
            bool bubble = bubbleIn <= 0;
            if (bubble) bubbleIn = 0.07f;
            for (int i = 0; i < pools.Count; i++)
            {
                bool on = i < list.Count;
                if (pools[i].gameObject.activeSelf != on) pools[i].gameObject.SetActive(on);
                if (!on) continue;
                Venom v = list[i];
                float grow = Mathf.Clamp01((v.Life - v.Left) * 4f), left = Mathf.Clamp01(v.Left / 1.2f);
                float r = Content.VenomRadius * Mathf.Sqrt(grow) * (0.75f + 0.25f * left) * (1 + Mathf.Sin(time * 3.1f + i) * 0.015f);
                Puddle(pools[i], Poison, v.Pos, r, 0.05f + i * 0.004f, 1, left);
                if (!bubble) continue;
                Vector3 at = Gfx.W(v.Pos, 0.1f) + Around(Mathf.Sqrt(R) * r * 0.85f, 0);
                // Пузырь лопнул: брызги, а над лужей стоит едкий пар
                if (R < 0.4f) for (int k = 0; k < 3; k++) Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, Around(0.5f + R * 0.5f, 1.3f + R), 0.4f, 0.13f + R * 0.08f, 0.04f, new Color(0.66f, 1f, 0.32f, 1f), new Color(0.3f, 0.8f, 0.14f, 0.6f), false, 6);
                if (R < 0.5f) Bits.Emit(Particles.Haze, Particles.Pose.Camera, at + Vector3.up * 0.2f, new Vector3(0.12f, 0.45f + R * 0.3f, 0), 1.3f, 0.5f, 1.5f, new Color(0.45f, 0.85f, 0.25f, 0.20f * left), new Color(0.4f, 0.8f, 0.2f, 0f), false, 0, 0, R * 6, R - 0.5f);
            }
        }
    }
}
