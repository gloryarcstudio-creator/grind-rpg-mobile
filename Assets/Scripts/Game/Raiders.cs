using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Набег на посёлок глазами игрока: удары в стены, щепки, огонь там, куда бросили факел, и пыль под ногами ватаги.
    /// Кто идёт и чем всё кончится, решает Core/Raids.cs.
    /// </summary>
    public class Raiders
    {
        const float Swing = 0.34f, Smoulder = 5;
        const int Most = 6;

        class Rap { public V2 At, From; public float In; public bool Stone; }
        class Blaze { public V2 At; public float Up, Grown, Dies, Next; public Transform Fire; }

        readonly World world;
        readonly Transform stage;
        readonly Fx fx;
        readonly Sfx sfx;
        readonly List<Rap> raps = new List<Rap>();
        readonly List<Blaze> fires = new List<Blaze>();
        float dustIn, bellIn;
        int bells;

        public Raiders(World world, Transform stage, Fx fx, Sfx sfx) { this.world = world; this.stage = stage; this.fx = fx; this.sfx = sfx; }

        static float R { get { return Random.value; } }

        /// <summary>Тревога: в посёлке бьют в колокол, из глуши отвечает рог.</summary>
        public void Alarm() { bells = 3; bellIn = 0; }

        /// <summary>Замахнулся на стену. Щепки полетят, когда оружие дойдёт.</summary>
        public void Blow(GameEvent e, Actor a)
        {
            if (a == null || !a.Go.activeSelf) return;
            a.Attack(Swing, false);
            raps.Add(new Rap { At = e.To, From = e.From, In = Swing, Stone = e.Enemy.Def.Land == 1 || e.Enemy.Def.Land == 4 || e.Enemy.Def.Land == 5 });
        }

        public void Tick(float dt, float time, V2 eye)
        {
            if (bells > 0 && (bellIn -= dt) <= 0)
            {
                bells--;
                bellIn = 0.62f;
                sfx.Play("bell", bells == 1 ? 1.06f : 1, bells == 2 ? 0.9f : 0.7f);
                if (bells == 0) sfx.Play("horn", 0.8f, 0.45f);
            }
            for (int i = raps.Count - 1; i >= 0; i--)
            {
                Rap r = raps[i];
                if ((r.In -= dt) > 0) continue;
                raps.RemoveAt(i);
                Land(r);
            }
            bool on = world.RaidLand >= 0;
            for (int i = fires.Count - 1; i >= 0; i--)
            {
                Blaze f = fires[i];
                f.Grown = Mathf.MoveTowards(f.Grown, 1, dt * 0.35f);
                if (!on) f.Dies += dt;
                if (f.Dies > Smoulder) { if (f.Fire != null) Object.Destroy(f.Fire.gameObject); fires.RemoveAt(i); continue; }
                if (f.Fire == null) f.Fire = Flame.Bowl(stage, Gfx.W(f.At, f.Up), 0.62f, 1.5f, Flame.Warm, i * 0.27f);
                float k = f.Grown * Mathf.Clamp01(1 - f.Dies * 1.4f);
                f.Fire.localScale = Vector3.one * Mathf.Max(0.01f, k);
                if (V2.Dist(f.At, eye) < 15) Burn(f, k, dt);
            }
            March(dt, eye);
        }

        void Land(Rap r)
        {
            float loud = Mathf.Clamp01(1.2f - V2.Dist(r.At, world.Pos) / 15f);
            if (loud > 0.05f) sfx.Play(r.Stone ? "tink" : "chop", r.At, (r.Stone ? 0.7f : 0.85f) + R * 0.2f, loud * 0.6f);
            V2 back = (r.From - r.At).Norm;
            Vector3 at = Gfx.W(r.At + back * 0.45f, 0.75f);
            Color chip = r.Stone ? MeshKit.Hex(0xB9B0A6) : MeshKit.Hex(0xD9A868);
            for (int n = 0; n < 5; n++)
                fx.Bits.Emit(Particles.Chip, Particles.Pose.Camera, at, new Vector3(back.x * (1 + R * 1.6f) + (R - 0.5f) * 1.6f, 1.2f + R * 1.8f, back.y * (1 + R * 1.6f) + (R - 0.5f) * 1.6f), 0.4f + R * 0.25f, 0.08f, 0.03f, chip, chip, false, 7, 0, R * 6);
            fx.Dust(at, new Color(0.8f, 0.76f, 0.7f, 1), 2, 0.8f, 0.45f);
            // Чем хуже дела у посёлка, тем больше огней
            int want = Mathf.Min(Most, 1 + Mathf.FloorToInt((1 - world.RaidHouse) * 9));
            if (world.RaidLand < 0 || fires.Count >= want) return;
            // Второй огонь перекидывается на крышу, к трубе
            Hamlet home = world.Village(world.RaidLand);
            if (fires.Count == 1 && home.FlueUp > 0) { fires.Add(new Blaze { At = home.Flue + new V2(0, -0.5f), Up = home.FlueUp - 0.9f }); return; }
            foreach (var f in fires) if (V2.Dist(f.At, r.At) < 1.1f && f.Up <= 0) return;
            fires.Add(new Blaze { At = r.At + back * 0.35f });
        }

        /// <summary>Язычок пламени у стены и дым над ним. После победы пламя опадает, дым ещё тянется.</summary>
        void Burn(Blaze f, float k, float dt)
        {
            f.Next -= dt;
            if (f.Next > 0) return;
            f.Next = 0.045f;
            Vector3 at = Gfx.W(f.At, f.Up + 0.15f + R * R * 0.7f) + new Vector3((R - 0.5f) * 0.8f, 0, (R - 0.5f) * 0.3f);
            if (k > 0.05f)
            {
                if (R < 0.25f) fx.Bits.Emit(Particles.Flame, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.3f, 1.4f + R * 1.1f, 0), 0.5f + R * 0.25f, (0.40f + R * 0.3f) * k, 0.1f, new Color(1f, 0.62f, 0.18f, 0.9f), new Color(1f, 0.2f, 0.05f, 0), true);
                if (R < 0.1f) fx.Bits.Emit(Particles.Spark, Particles.Pose.Along, at, new Vector3((R - 0.5f) * 1.2f, 1.8f + R * 1.6f, (R - 0.5f) * 0.8f), 0.7f, 0.12f, 0.03f, new Color(1f, 0.85f, 0.5f, 1), new Color(1f, 0.35f, 0.1f, 0), true);
            }
            if (R > 0.35f) return;
            float thin = Mathf.Clamp01(1 - f.Dies / Smoulder);
            fx.Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + new Vector3(0.1f, 1.15f, 0.45f), new Vector3(0.25f + R * 0.3f, 1.2f + R * 0.5f, 0.05f), 2.2f, 0.35f, 1.5f, new Color(0.2f, 0.18f, 0.2f, 0.42f * f.Grown * thin), new Color(0.3f, 0.28f, 0.3f, 0), false, 0, 0, R * 6, 0.4f);
        }

        /// <summary>Пыль из-под ног, пока ватага топает к посёлку.</summary>
        void March(float dt, V2 eye)
        {
            if (world.RaidLand < 0 || (dustIn -= dt) > 0) return;
            dustIn = 0.09f;
            Enemy e = world.Raider((int)(R * 63));
            if (e == null || !e.Alive || !e.Moving || V2.Dist(e.Pos, eye) > 13) return;
            Color c = GameRoot.DustColor(e.Pos);
            fx.Bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(e.Pos, 0.12f), new Vector3((R - 0.5f) * 0.5f, 0.35f + R * 0.3f, (R - 0.5f) * 0.4f), 0.6f, 0.2f, 0.6f, new Color(c.r, c.g, c.b, 0.4f), new Color(c.r, c.g, c.b, 0), false, 0, 0, R * 6);
        }
    }
}
