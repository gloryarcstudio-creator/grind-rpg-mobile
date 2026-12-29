using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Колдовство погоста: костяные руки из-под земли, раскрытые могилы, зелёный дым некроманта и души Мары.</summary>
    public partial class Fx
    {
        public static readonly Color SoulGreen = new Color(0.36f, 1f, 0.55f, 1f), SoulPale = new Color(0.8f, 1f, 0.82f, 1f), Reaping = new Color(0.72f, 0.5f, 1f, 1f);
        static readonly Color soil = new Color(0.3f, 0.23f, 0.18f, 1f);
        float leashIn, holdIn;

        /// <summary>Земля шевелится там, откуда полезут руки: комья подпрыгивают, сочится зелёный свет.</summary>
        void HandsMark(Peril p, Hazard h, float ready)
        {
            if (p.Trail < 0.045f) return;
            p.Trail = 0;
            Vector3 at = Gfx.W(h.Pos, 0.08f) + Around(h.Radius * 0.85f * Mathf.Sqrt(R), 0);
            Bits.Emit(Particles.Chip, Particles.Pose.Camera, at, Around(0.25f, 0.9f + 1.8f * ready), 0.42f, 0.09f + R * 0.07f, 0.03f, soil, soil, false, 7, 0, R * 6, R * 6);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3(0, 0.6f + ready, 0), 0.5f, 0.34f, 0.08f, Fade(SoulGreen, 0.55f), Fade(SoulGreen, 0), true);
        }

        /// <summary>Могила раскрывается: тёмная яма растёт, из неё бьёт зелёный свет.</summary>
        void PitMark(Peril p, Hazard h, float high, float ready)
        {
            Shape(p, Mark.Pit);
            float open = Mathf.Sqrt(ready);
            Puddle(p.Fill, Grave, h.Pos, h.Radius * 0.9f * open, high + 0.012f, ready, 1, 0.8f);
            if (p.Trail < 0.03f) return;
            p.Trail = 0;
            Vector3 at = Gfx.W(h.Pos, 0.1f) + Around(h.Radius * 0.6f * open * Mathf.Sqrt(R), 0);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.3f, 1.1f + 2.2f * ready * R, 0), 0.6f + R * 0.3f, 0.3f + R * 0.3f, 0.04f, Fade(SoulGreen, 0.7f), Fade(SoulGreen, 0), true, 0, 0.4f);
            if (R < 0.5f) Bits.Emit(Particles.Chip, Particles.Pose.Camera, at, Around(0.7f, 1.4f + 2f * ready), 0.5f, 0.12f + R * 0.08f, 0.04f, soil, soil, false, 8, 0, R * 6, R * 6);
        }

        /// <summary>Руки вырвались из земли и сомкнулись.</summary>
        public void Grab(V2 at, float radius)
        {
            Sprout(R < 0.5f ? "big_hands0" : "big_hands1", at, Quaternion.Euler(0, R * 360, 0), 0, radius * 0.95f, 0.75f);
            Ring(at, Fade(SoulGreen, 0.9f), radius * 1.15f, 0.35f);
            Clods(at, radius * 0.7f, 9);
            for (int i = 7; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.2f) + Around(radius * 0.7f * Mathf.Sqrt(R), 0), new Vector3(0, 1.4f + R * 2f, 0), 0.4f + R * 0.3f, 0.6f, 0.06f, Fade(SoulGreen, 0.7f), Fade(SoulGreen, 0), true, 2);
        }

        /// <summary>Комья земли и пыль.</summary>
        void Clods(V2 at, float wide, int count)
        {
            for (int i = count; i > 0; i--) Bits.Emit(Particles.Chip, Particles.Pose.Camera, Gfx.W(at, 0.15f) + Around(wide * Mathf.Sqrt(R), 0), Around(1.2f + R * 1.6f, 2.4f + R * 2.8f), 0.6f + R * 0.3f, 0.16f + R * 0.12f, 0.05f, MeshKit.Shade(soil, 0.8f + R * 0.5f), soil, false, 11, 0, R * 6, (R - 0.5f) * 14);
            for (int i = count / 3 + 1; i > 0; i--) Bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(at, 0.2f) + Around(wide * R, 0), Around(1.3f, 0.8f), 0.7f, 0.5f, 1.4f, new Color(0.42f, 0.36f, 0.3f, 0.5f), new Color(0.42f, 0.36f, 0.3f, 0f), false, 0, 1.6f, R * 6);
        }

        /// <summary>Мертвец встал из могилы: столб зелёного света и комья земли.</summary>
        public void Unearth(V2 at)
        {
            Ring(at, SoulGreen, 1.9f, 0.45f);
            Clods(at, 0.7f, 12);
            for (int i = 16; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.1f) + Around(0.5f * Mathf.Sqrt(R), 0), new Vector3(0, 2f + R * 3.4f, 0), 0.45f + R * 0.4f, 0.7f, 0.05f, Fade(SoulGreen, 0.75f), Fade(SoulGreen, 0), true, 0, 0.6f);
        }

        /// <summary>Из павшего вырывается зелёный огонь: так вылетает череп-мститель и так рассыпается свой мертвец.</summary>
        public void Vengeance(V2 at)
        {
            for (int i = 9; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.4f) + Around(0.35f, 0.3f), Around(0.7f, 1.6f + R * 1.8f), 0.4f + R * 0.3f, 0.55f, 0.05f, Fade(SoulGreen, 0.75f), Fade(SoulGreen, 0), true, 0, 0.6f);
        }

        /// <summary>Некромант тает зелёным дымом или выходит из него.</summary>
        public void Vanish(V2 at, float tall, bool back)
        {
            Ring(at, SoulGreen, back ? 3.4f : 2.2f, 0.5f);
            for (int i = 30; i > 0; i--)
            {
                float a = R * Mathf.PI * 2, r = 0.25f + 0.6f * R, y = tall * R;
                var side = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                // Дым закручивается вокруг пустого места
                Vector3 spin = new Vector3(-side.z, 0, side.x) * 2.2f;
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(at, 0.15f + y) + side * r, spin + side * (back ? 1.2f : -0.4f) + Vector3.up * (0.5f + R), 0.6f + R * 0.5f, 0.5f, 1.5f, new Color(0.16f, 0.34f, 0.24f, 0.55f), new Color(0.1f, 0.2f, 0.16f, 0f), false, 0, 1.2f, R * 6, 1);
                if (R < 0.7f) Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, y) + side * r, spin * 0.6f + Vector3.up * (1f + R * 2), 0.5f + R * 0.5f, 0.4f + R * 0.4f, 0.04f, Fade(SoulGreen, 0.8f), Fade(SoulGreen, 0), true, 0, 0.8f);
            }
        }

        /// <summary>Нити душ от поднятых мертвецов к хозяину: пока они тянутся, он прикрыт.</summary>
        public void Leash(float dt, Enemy master, List<Enemy> all, float tall)
        {
            leashIn -= dt;
            if (master == null || leashIn > 0) return;
            leashIn = 0.05f;
            Vector3 heart = Gfx.W(master.Pos, tall * 0.55f);
            foreach (var t in all)
            {
                if (!t.Thrall || !t.Alive) continue;
                Vector3 from = Gfx.W(t.Pos, 1f), way = heart - from;
                float k = R;
                Bits.Emit(Particles.Glow, Particles.Pose.Camera, from + way * k + new Vector3(0, Mathf.Sin(k * Mathf.PI) * 0.7f, 0), way * 0.5f, 0.45f, 0.26f, 0.05f, Fade(SoulGreen, 0.85f), Fade(SoulPale, 0), true);
            }
            float a = R * Mathf.PI * 2, r = master.Def.Radius + 0.35f;
            Bits.Emit(Particles.Spark, Particles.Pose.Along, Gfx.W(master.Pos, tall * (0.15f + 0.7f * R)) + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * r, new Vector3(-Mathf.Sin(a), 0.15f, Mathf.Cos(a)) * 3f, 0.3f, 0.34f, 0.08f, Fade(SoulPale, 0.9f), Fade(SoulGreen, 0.1f), true);
        }

        /// <summary>Руки мертвецов держат отряд за ноги.</summary>
        public void Hold(float dt, bool on, V2 at)
        {
            holdIn -= dt;
            if (!on || holdIn > 0) return;
            holdIn = 0.05f;
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.15f + R * 0.5f) + Around(0.75f * R, 0), Around(0.2f, 0.5f), 0.5f, 0.3f, 0.05f, Fade(SoulGreen, 0.7f), Fade(SoulGreen, 0), true);
        }

        /// <summary>Душа перелетела с врага на врага, а искры жизни ушли к отряду.</summary>
        public void Leap(V2 from, V2 to, V2 home)
        {
            Ring(from, Fade(Reaping, 0.8f), 1.1f, 0.25f);
            Vector3 a = Gfx.W(from, 1f), way = Gfx.W(home, 1f) - a;
            for (int i = 6; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, a + Around(0.3f, 0.2f), way * (1.5f + R * 0.5f) + Around(0.5f, 0.5f), 0.5f, 0.24f, 0.06f, new Color(0.65f, 1f, 0.75f, 0.9f), new Color(0.5f, 1f, 0.6f, 0.2f), true);
            for (int i = 5; i > 0; i--) Bits.Emit(Particles.Spark, Particles.Pose.Along, a, Around(2f, 1f), 0.3f, 0.2f, 0.04f, Color.white, Fade(Reaping, 0.4f), true, 3);
        }

        /// <summary>Коса забрала почти погибшего врага.</summary>
        public void Reap(V2 at, float tall)
        {
            Slash(at, new V2(R - 0.5f, -1), Reaping, 1.25f, R < 0.5f);
            Rise(Gfx.W(at, 0.3f), Reaping, 14, 0.5f);
            Bits.Emit(Particles.Star, Particles.Pose.Camera, Gfx.W(at, tall * 0.7f), Vector3.zero, 0.3f, 0.3f, 1.3f, Fade(Reaping, 0.95f), Fade(Reaping, 0), true, 0, 0, R * 6, 2);
        }
    }
}
