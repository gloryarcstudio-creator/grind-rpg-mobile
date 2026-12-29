using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Ненастье. Раз в несколько минут в земле, где стоит отряд, на минуту портится погода: в лесу дождь, в каменоломне пыльный ветер,
    /// на перевале метель, в песках буря, на горе пеплопад, на погосте гроза. Это только картинка и звук, на правила она не влияет.
    /// Перед боссом, во время набега и в башне небо проясняется, чтобы круги ударов было хорошо видно.
    /// </summary>
    public class Skies
    {
        class Front
        {
            /// <summary>Во что красятся солнце и рассеянный свет, во сколько раз гаснет солнце, как треплет ветер и быстрее ли заносит следы.</summary>
            public Color Sun, Air;
            public float Power, Wind, Sweep;
        }

        /// <summary>Порядок совпадает с Map.ZoneOf.</summary>
        static readonly Front[] fronts =
        {
            new Front { Sun = new Color(0.76f, 0.86f, 1f, 1), Air = new Color(0.86f, 0.96f, 1.08f, 1), Power = 0.62f, Wind = 1.9f, Sweep = 1 },
            new Front { Sun = new Color(1f, 0.9f, 0.76f, 1), Air = new Color(1.04f, 0.96f, 0.86f, 1), Power = 0.84f, Wind = 2f, Sweep = 1.6f },
            new Front { Sun = new Color(0.86f, 0.93f, 1.04f, 1), Air = new Color(0.98f, 1.02f, 1.08f, 1), Power = 0.7f, Wind = 2.4f, Sweep = 5 },
            new Front { Sun = new Color(1.04f, 0.82f, 0.56f, 1), Air = new Color(1.12f, 0.92f, 0.7f, 1), Power = 0.74f, Wind = 2.3f, Sweep = 4 },
            new Front { Sun = new Color(1f, 0.7f, 0.58f, 1), Air = new Color(0.96f, 0.84f, 0.84f, 1), Power = 0.72f, Wind = 1.6f, Sweep = 2 },
            new Front { Sun = new Color(0.78f, 0.9f, 1f, 1), Air = new Color(0.92f, 1.02f, 1.1f, 1), Power = 0.76f, Wind = 2f, Sweep = 1 }
        };

        const float Rise = 1 / 6f, Calm = 1 / 3.5f;

        readonly Particles bits;
        int kind;
        float force, wait, left, drops, splashes, clouds, strikeIn, flash, boomIn;

        public Skies(Particles bits) { this.bits = bits; wait = 70 + R * 60; }

        static float R { get { return Random.value; } }

        /// <summary>Гром: true один раз, когда раскату пора прозвучать.</summary>
        public bool Boom { get; private set; }
        public float Wind { get { return Mathf.Lerp(1, fronts[kind].Wind, force); } }
        public float Sweep { get { return Mathf.Lerp(1, fronts[kind].Sweep, force); } }
        /// <summary>Насколько слышен дождь и насколько ветер.</summary>
        public float Rain { get { return kind == 0 || kind == 5 ? force : 0; } }
        public float Gale { get { return kind == 0 ? force * 0.35f : kind == 5 ? force * 0.6f : force; } }

        /// <summary>Ненастье начинается сейчас же, для проверки.</summary>
        public void Call() { wait = 0; }

        /// <summary>clear — небу пора проясниться и ждать.</summary>
        public void Tick(float dt, int zone, Vector3 focus, bool clear)
        {
            Boom = false;
            bool on = left > 0 && !clear && zone == kind;
            if (left > 0)
            {
                left -= dt;
                if (!on || left <= 0) { left = 0; wait = clear ? 45 + R * 40 : 130 + R * 90; }
            }
            else if (force <= 0 && !clear && (wait -= dt) <= 0) { kind = zone; left = 42 + R * 24; strikeIn = 4 + R * 4; }
            force = Mathf.MoveTowards(force, on ? 1 : 0, dt * (on ? Rise : Calm));
            flash = Mathf.MoveTowards(flash, 0, dt * 3.2f);
            if (boomIn > 0 && (boomIn -= dt) <= 0) Boom = true;
            if (force <= 0) return;
            float share = force * (Quality.Level == Quality.Fast ? 0.45f : 1);
            if (kind == 0) Wet(dt, focus, share, new Color(0.84f, 0.93f, 1f, 0.72f));
            else if (kind == 1) Dust(dt, focus, share);
            else if (kind == 2) Snow(dt, focus, share);
            else if (kind == 3) Sand(dt, focus, share);
            else if (kind == 4) Ash(dt, focus, share);
            else
            {
                Wet(dt, focus, share * 0.8f, new Color(0.74f, 0.96f, 0.96f, 0.66f));
                strikeIn -= dt;
                if (strikeIn > 0 || force < 0.6f) return;
                strikeIn = 9 + R * 9;
                flash = 1;
                boomIn = 0.35f + R * 0.9f;
            }
        }

        /// <summary>Свет: как ненастье красит то, что уже выставил Mood. Ночью и так темно, поэтому soft меньше единицы.</summary>
        public void Shade(Light sun, float soft)
        {
            if (force <= 0 && flash <= 0) return;
            Front f = fronts[kind];
            float k = force * soft, glare = flash * flash * 0.8f;
            sun.color = Dye(sun.color, f.Sun, k);
            sun.intensity = sun.intensity * Mathf.Lerp(1, f.Power, k) * (1 + glare);
            RenderSettings.ambientSkyColor = Flare(Dye(RenderSettings.ambientSkyColor, f.Air, k), glare);
            RenderSettings.ambientEquatorColor = Flare(Dye(RenderSettings.ambientEquatorColor, f.Air, k), glare);
            RenderSettings.ambientGroundColor = Dye(RenderSettings.ambientGroundColor, f.Air, k);
        }

        /// <summary>По этому числу видно, что свет пора выставить заново.</summary>
        public float Tone { get { return force + flash * 10; } }

        static Color Dye(Color c, Color by, float k) { return new Color(c.r * Mathf.Lerp(1, by.r, k), c.g * Mathf.Lerp(1, by.g, k), c.b * Mathf.Lerp(1, by.b, k), 1); }
        static Color Flare(Color c, float k) { return new Color(c.r + 0.3f * k, c.g + 0.36f * k, c.b + 0.44f * k, 1); }

        /// <summary>Сколько частиц родится в этом кадре, если за секунду их rate.</summary>
        static int Due(ref float bank, float rate, float dt)
        {
            bank = Mathf.Min(bank + rate * dt, 24);
            int n = (int)bank;
            bank -= n;
            return n;
        }

        /// <summary>Случайная точка над тем, что видно на экране.</summary>
        static Vector3 Over(Vector3 focus, float y) { return new Vector3(focus.x + (R - 0.5f) * 15, y, focus.z - 8 + R * 21); }

        void Wet(float dt, Vector3 focus, float share, Color drop)
        {
            Color last = new Color(drop.r, drop.g, drop.b, drop.a * 0.7f);
            for (int n = Due(ref drops, 330 * share, dt); n > 0; n--)
                bits.Emit(Particles.Streak, Particles.Pose.Along, Over(focus, 6.5f) + new Vector3(1, 0, 0), new Vector3(-1.9f, -13.5f - R * 2, 0), 0.46f, 0.125f, 0.125f, drop, last, false, 0, 0, 10);
            for (int n = Due(ref clouds, 3 * share, dt); n > 0; n--)
                bits.Emit(Particles.Haze, Particles.Pose.Camera, Over(focus, 0.6f + R), new Vector3(-1.2f - R, 0.06f, 0), 3.2f, 2.4f, 5.2f, new Color(0.74f, 0.84f, 0.94f, 0.2f), new Color(0.74f, 0.84f, 0.94f, 0), false, 0, 0, R * 6, 0.2f);
            for (int n = Due(ref splashes, 140 * share, dt); n > 0; n--)
                bits.Emit(Particles.Ring, Particles.Pose.Ground, Over(focus, 0.06f), Vector3.zero, 0.36f, 0.1f, 0.56f, new Color(0.9f, 0.97f, 1f, 1f), new Color(0.85f, 0.94f, 1f, 0), false);
        }

        void Snow(float dt, Vector3 focus, float share)
        {
            for (int n = Due(ref drops, 170 * share, dt); n > 0; n--)
                bits.Emit(Particles.Streak, Particles.Pose.Along, Over(focus, 1.2f + R * 3.4f) + new Vector3(5, 0, 0), new Vector3(-9 - R * 3, -2.2f - R, -1.4f), 1.1f, 0.15f + R * 0.1f, 0.15f, new Color(1, 1, 1, 0.95f), new Color(1, 1, 1, 0.6f), false, 0, 0, 3.4f, 0, 0.8f);
            for (int n = Due(ref clouds, 7 * share, dt); n > 0; n--)
                bits.Emit(Particles.Haze, Particles.Pose.Camera, Over(focus, 0.5f + R) + new Vector3(4, 0, 0), new Vector3(-5 - R * 2, 0.1f, -0.8f), 2.1f, 2.2f, 5.4f, new Color(0.94f, 0.97f, 1f, 0.36f), new Color(0.94f, 0.97f, 1f, 0), false, 0, 0, R * 6, 0.3f);
        }

        void Sand(float dt, Vector3 focus, float share)
        {
            for (int n = Due(ref drops, 190 * share, dt); n > 0; n--)
                bits.Emit(Particles.Streak, Particles.Pose.Along, Over(focus, 0.1f + R * R * 2.8f) + new Vector3(-5, 0, 0), new Vector3(10 + R * 4, 0.15f, 1.7f), 1f, 0.13f, 0.11f, new Color(1f, 0.94f, 0.76f, 0.95f), new Color(1f, 0.85f, 0.6f, 0.3f), false, 0, 0, 7, 0, 0.7f);
            for (int n = Due(ref clouds, 9 * share, dt); n > 0; n--)
                bits.Emit(Particles.Haze, Particles.Pose.Camera, Over(focus, 0.5f + R * 0.9f) + new Vector3(-4, 0, 0), new Vector3(5.5f + R * 2.4f, 0.1f, 0.9f), 2f, 2.4f, 5.6f, new Color(1f, 0.88f, 0.64f, 0.5f), new Color(1f, 0.88f, 0.64f, 0), false, 0, 0, R * 6, 0.4f);
        }

        void Dust(float dt, Vector3 focus, float share)
        {
            for (int n = Due(ref drops, 80 * share, dt); n > 0; n--)
                bits.Emit(Particles.Streak, Particles.Pose.Along, Over(focus, 0.1f + R * R * 2.2f) + new Vector3(-4, 0, 0), new Vector3(8 + R * 3, 0.2f, 1.2f), 1.1f, 0.08f, 0.07f, new Color(0.98f, 0.9f, 0.76f, 0.85f), new Color(0.98f, 0.88f, 0.74f, 0.2f), false, 0, 0, 7, 0, 0.7f);
            for (int n = Due(ref clouds, 6 * share, dt); n > 0; n--)
            {
                bits.Emit(Particles.Haze, Particles.Pose.Camera, Over(focus, 0.4f + R * 0.8f) + new Vector3(-4, 0, 0), new Vector3(4.4f + R * 2, 0.12f, 0.7f), 2.3f, 2f, 4.8f, new Color(0.84f, 0.72f, 0.58f, 0.36f), new Color(0.84f, 0.72f, 0.58f, 0), false, 0, 0, R * 6, 0.35f);
                Color c = MeshKit.Hex(R < 0.5f ? 0xA8823E : 0x86683A);
                bits.Emit(Particles.Leaf, Particles.Pose.Camera, Over(focus, 0.4f + R * 1.4f) + new Vector3(-5, 0, 0), new Vector3(6.5f + R * 2, 0.5f, 0.8f), 1.8f, 0.2f, 0.18f, c, c, false, 1f, 0, R * 6, 7, 1.4f);
            }
        }

        void Ash(float dt, Vector3 focus, float share)
        {
            for (int n = Due(ref drops, 130 * share, dt); n > 0; n--)
            {
                float grey = R < 0.5f ? 0.16f + R * 0.1f : 0.62f + R * 0.14f; // хлопья тёмные и светлые: видно и на лаве, и на камне
                if (R < 0.7f) bits.Emit(Particles.Glow, Particles.Pose.Camera, Over(focus, 4.6f + R) + new Vector3(-2, 0, 0), new Vector3(1.9f, -2.1f - R, 0.2f), 2.3f, 0.3f + R * 0.2f, 0.26f, new Color(grey, grey * 0.92f, grey * 0.92f, 0.95f), new Color(grey, grey, grey, 0.6f), false, 0, 0, R * 6, 1f, 1.3f);
                else bits.Emit(Particles.Streak, Particles.Pose.Along, Over(focus, 0.2f + R * 1.8f) + new Vector3(-3, 0, 0), new Vector3(4.6f + R * 2, 0.8f + R, 0.3f), 1.2f, 0.17f, 0.07f, new Color(1f, 0.62f, 0.2f, 1f), new Color(1f, 0.25f, 0.05f, 0f), true, 0, 0, 3, 0, 1.6f);
            }
            for (int n = Due(ref clouds, 7 * share, dt); n > 0; n--)
                bits.Emit(Particles.Haze, Particles.Pose.Camera, Over(focus, 0.8f + R) + new Vector3(-3, 0, 0), new Vector3(3 + R, 0.12f, 0.3f), 2.7f, 2.2f, 5f, new Color(0.3f, 0.24f, 0.24f, 0.46f), new Color(0.3f, 0.24f, 0.24f, 0), false, 0, 0, R * 6, 0.3f);
        }
    }
}
