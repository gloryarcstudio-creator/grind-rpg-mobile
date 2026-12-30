using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Чем живёт логово босса: янтарные искры из каменного круга, изморозь надо льдом, песок по мозаике, угольки из трещин,
    /// зелёные огоньки над кругом некроманта, пчёлы у разорённой колоды, пламя в чашах, блеск на золоте.
    /// Во время боя с хозяином всего этого втрое больше.
    /// </summary>
    public class Lairs
    {
        const float Near = 15f;

        readonly World world;
        readonly Particles bits;
        /// <summary>Предметы каждого логова, над которыми что-то происходит.</summary>
        readonly List<Prop>[] things = new List<Prop>[6];
        static readonly string[] busy = { "hive0", "dolmen0", "icethrone0", "clutch0", "trove0", "nest0", "bonethrone0" };
        /// <summary>Чаши с огнём: горят все сразу, поэтому лежат отдельно.</summary>
        readonly List<Prop> bowls = new List<Prop>();
        float floorIn, thingIn, fireIn, heat;

        static float R { get { return Random.value; } }

        public Lairs(World world, Transform stage, Particles bits)
        {
            this.world = world;
            this.bits = bits;
            for (int i = 0; i < things.Length; i++) things[i] = new List<Prop>();
            foreach (var p in world.Map.Props)
                if (p.Kind == PropKind.Wayside && System.Array.IndexOf(busy, p.Model) >= 0) things[Map.ZoneOf(p.A)].Add(p);
                else if (p.Model == "stela0" || p.Model == "pyre0")
                {
                    bool stela = p.Model == "stela0";
                    Flame.Bowl(stage, Gfx.W(p.A, stela ? 2.02f : 1.12f), stela ? 0.27f : 0.33f, stela ? 0.78f : 0.98f, stela ? Flame.Warm : Flame.Dead, bowls.Count * 0.29f);
                    bowls.Add(p);
                }
        }

        public void Tick(float dt, float time, Vector3 focus)
        {
            Map.Court here = null;
            var eye = new V2(focus.x, focus.z);
            foreach (var c in world.Map.Courts) if (V2.Dist(c.At, eye) < Near) here = c;
            bool fight = here != null && world.Duel != null && world.Duel.Def.Boss && V2.Dist(world.Duel.Pos, here.At) < Near;
            heat = Mathf.MoveTowards(heat, fight ? 1 : 0, dt * 0.8f);
            if (here == null) return;
            floorIn -= dt;
            if (floorIn <= 0)
            {
                floorIn = Mathf.Lerp(0.1f, 0.04f, heat);
                float a = R * Mathf.PI * 2, far = Mathf.Sqrt(R) * here.R;
                Floor(here.Land, Gfx.W(here.At + new V2(Mathf.Cos(a), Mathf.Sin(a)) * far, 0.05f));
            }
            fireIn -= dt;
            if (fireIn <= 0)
            {
                fireIn = 0.075f;
                foreach (var b in bowls)
                {
                    if (V2.Dist(b.A, here.At) > Near) continue;
                    if (b.Model == "stela0") Fire(bits, Gfx.W(b.A, 2.05f), new Color(1f, 0.62f, 0.14f, 0.95f), new Color(0.95f, 0.16f, 0.04f, 0.1f));
                    else Fire(bits, Gfx.W(b.A, 1.4f), new Color(0.3f, 1f, 0.55f, 0.9f), new Color(0.04f, 0.6f, 0.42f, 0.1f));
                }
            }
            thingIn -= dt;
            if (thingIn > 0 || things[here.Land].Count == 0) return;
            thingIn = 0.05f;
            Prop p = things[here.Land][(int)(R * 0.999f * things[here.Land].Count)];
            Thing(p, Gfx.W((p.A + p.B) * 0.5f), time);
        }

        static void Glow(Particles bits, Vector3 at, Vector3 speed, float life, float size, Color c)
        {
            bits.Emit(Particles.Glow, Particles.Pose.Camera, at, speed, life, size, size * 0.3f, c, new Color(c.r, c.g * 0.7f, c.b * 0.7f, 0), true, 0, 0, 0, 0, 0.8f);
        }

        void Floor(int land, Vector3 at)
        {
            if (land == 1) bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3(0, 0.5f + R * 0.6f, 0), 1.7f + R, 0.16f + R * 0.1f, 0.05f, new Color(1f, 0.66f, 0.08f, 1f), new Color(1f, 0.6f, 0.1f, 0), false, 0, 0, 0, 0, 0.8f); // камень светлый: складываясь с ним, искра пропала бы
            else if (land == 2) bits.Emit(R < 0.35f ? Particles.Star : Particles.Puff, Particles.Pose.Camera, at + Vector3.up * 0.15f, new Vector3((R - 0.5f) * 0.6f, 0.06f + R * 0.1f, (R - 0.5f) * 0.4f), 2.4f, 0.3f + R * 0.3f, 1.1f, new Color(0.9f, 0.98f, 1f, 0.32f), new Color(0.86f, 0.96f, 1f, 0), false, 0, 0, R * 6, 0.3f, 0.3f);
            else if (land == 3) bits.Emit(Particles.Puff, Particles.Pose.Camera, at + Vector3.up * 0.1f, new Vector3(0.9f + R * 0.8f, 0.05f, 0.25f), 1.7f, 0.35f, 1.1f, new Color(0.94f, 0.79f, 0.52f, 0.3f), new Color(0.94f, 0.79f, 0.52f, 0), false, 0, 0, R * 6, 0.4f, 0.4f);
            else if (land == 4) Glow(bits, at, new Vector3((R - 0.5f) * 0.5f, 0.8f + R * 1.1f, (R - 0.5f) * 0.4f), 1.3f + R * 0.9f, 0.11f + R * 0.08f, new Color(1f, 0.52f, 0.16f, 1f));
            else if (land == 5) Glow(bits, at, new Vector3((R - 0.5f) * 0.3f, 0.35f + R * 0.5f, 0), 2f + R, 0.14f + R * 0.1f, new Color(0.42f, 1f, 0.62f, 1f));
            else if (heat > 0.3f) bits.Emit(Particles.Puff, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.5f, 0.25f, 0), 1.1f, 0.25f, 0.8f, new Color(0.62f, 0.47f, 0.33f, 0.25f), new Color(0.62f, 0.47f, 0.33f, 0), false, 0, 0, R * 6, 0.5f);
        }

        void Thing(Prop p, Vector3 at, float time)
        {
            switch (p.Model)
            {
                case "hive0":
                    // Пчела: тёмная точка, которая быстро рыскает у разлома
                    bits.Emit(Particles.Chip, Particles.Pose.Camera, at + new Vector3((R - 0.5f) * 1.3f, 0.6f + R * 0.6f, (R - 0.5f) * 1.1f), new Vector3((R - 0.5f) * 2.4f, (R - 0.5f) * 0.8f, (R - 0.5f) * 2f), 0.7f, 0.06f, 0.05f, R < 0.5f ? new Color(0.16f, 0.12f, 0.1f, 1) : new Color(1f, 0.76f, 0.2f, 1), new Color(0.3f, 0.2f, 0.1f, 0.6f), false, 0, 0, 0, 0, 3f);
                    break;
                case "dolmen0": if (R < 0.35f) Glow(bits, at + new Vector3((R - 0.5f) * 0.4f, 1.85f, 0), new Vector3(0, 0.5f + R * 0.4f, 0), 1.6f, 0.11f, new Color(1f, 0.72f, 0.26f, 0.95f)); break;
                case "icethrone0": if (R < 0.5f) bits.Emit(Particles.Puff, Particles.Pose.Camera, at + new Vector3((R - 0.5f) * 1.8f, 0.2f + R * 0.5f, (R - 0.5f) * 1.2f), new Vector3((R - 0.5f) * 0.4f, 0.05f, -0.15f), 2.4f, 0.4f, 1.1f, new Color(0.86f, 0.96f, 1f, 0.2f), new Color(0.86f, 0.96f, 1f, 0), false, 0, 0, R * 6, 0.3f, 0.2f); break;
                case "clutch0": if (R < 0.4f) Glow(bits, at + new Vector3((R - 0.5f) * 0.9f, 0.45f, (R - 0.5f) * 0.8f), new Vector3(0, 0.3f + R * 0.3f, 0), 1.7f, 0.09f, new Color(0.6f, 1f, 0.36f, 0.9f)); break;
                case "nest0": Glow(bits, at + new Vector3((R - 0.5f) * 1.1f, 0.4f, (R - 0.5f) * 1.1f), new Vector3((R - 0.5f) * 0.4f, 0.8f + R * 0.8f, 0), 1.2f + R * 0.6f, 0.09f, new Color(1f, 0.55f, 0.18f, 1f)); break;
                case "trove0": if (R < 0.3f) bits.Emit(Particles.Star, Particles.Pose.Camera, at + new Vector3((R - 0.5f) * 1.9f, 0.45f + R * 0.5f, (R - 0.5f) * 1.2f), Vector3.zero, 0.55f, 0.05f, 0.34f, new Color(1f, 0.95f, 0.7f, 1), new Color(1f, 0.85f, 0.4f, 0), true, 0, 0, R * 3, 1.5f); break;
                default: if (R < 0.5f) Glow(bits, at + new Vector3((R - 0.5f) * 1.2f, 0.5f + R * 1.4f, 0.2f), new Vector3(0, 0.3f + R * 0.4f, 0), 1.6f, 0.1f, new Color(0.42f, 1f, 0.62f, 0.85f)); break;
            }
        }

        /// <summary>Искры и оторвавшиеся язычки над чашей, само пламя рисуют листы (Flame.cs).</summary>
        public static void Fire(Particles bits, Vector3 at, Color hot, Color cold)
        {
            if (R < 0.3f) bits.Emit(Particles.Flame, Particles.Pose.Camera, at + new Vector3((R - 0.5f) * 0.26f, 0.45f, -0.1f), new Vector3((R - 0.5f) * 0.3f, 1f + R * 0.7f, 0), 0.36f + R * 0.2f, 0.26f, 0.06f, new Color(hot.r, hot.g, hot.b, hot.a * 0.7f), cold, false, 0, 0, (R - 0.5f) * 0.7f, (R - 0.5f) * 2);
            if (R < 0.16f) Glow(bits, at + Vector3.up * 0.3f, new Vector3((R - 0.5f) * 0.6f, 1.2f + R, 0), 1.1f, 0.1f, hot);
        }
    }
}
