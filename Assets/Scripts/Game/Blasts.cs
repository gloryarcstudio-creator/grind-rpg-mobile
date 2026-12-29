using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Взрывы: вспышка, огненные клубы, которые на лету темнеют и рвутся, и дым, который поднимается следом.
    /// Клубы рисует art/motes.py, рвёт и освещает их шейдер EmberParticles.
    /// </summary>
    public partial class Fx
    {
        static readonly Color Hot = new Color(1f, 0.68f, 0.22f, 1f), Ashen = new Color(0.4f, 0.12f, 0.07f, 0.8f), Soot = new Color(0.34f, 0.3f, 0.31f, 1f);

        /// <summary>size — поперечник клуба, balls — сколько их, smoke — густота дыма от 0 до 1. hot и ash — цвет огня в начале и в конце.</summary>
        void Fireball(Vector3 at, float size, int balls, float smoke, Color hot, Color ash)
        {
            // Частицы рисуются по порядку, поэтому дым первым: огонь должен быть поверх него
            for (int i = smoke > 0 ? 2 + balls / 3 : 0; i > 0; i--)
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + Around(size * 0.45f, 0.2f + R * 0.4f), Around(size * 0.7f, 0.9f + R * 0.9f), 0.75f + R * 0.6f, size * 0.7f, size * (1.35f + R * 0.6f), Fade(MeshKit.Shade(Soot, 0.85f + R * 0.5f), smoke), Fade(Soot, 0), false, 0, 1.1f, R * 6, (R - 0.5f) * 1.4f);
            for (int i = balls; i > 0; i--)
            {
                Vector3 push = Around(size * (1.6f + R * 2.4f), 0.4f + R * size * 2f);
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + push * 0.06f, push, 0.3f + R * 0.24f, size * (0.55f + R * 0.3f), size * (1.05f + R * 0.5f), hot, ash, false, 0, 4f, R * 6, (R - 0.5f) * 4);
                if (i % 2 == 0) Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + push * 0.03f, push * 0.55f, 0.2f + R * 0.14f, size * 0.5f, size * 0.95f, Fade(hot, 0.8f), Fade(ash, 0), true, 0, 4f, R * 6);
            }
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at - cam.transform.forward * 0.6f, Vector3.zero, 0.17f, size * 3.6f, size * 1.8f, Fade(hot, 0.85f), Fade(ash, 0), true);
        }
    }
}
