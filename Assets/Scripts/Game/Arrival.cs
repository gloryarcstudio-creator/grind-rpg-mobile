using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Появление нового героя или питомца. Сначала он стоит у самой камеры тёмным силуэтом, к нему стекаются огоньки,
    /// и видно только, какой он редкости. На удар барабана силуэт вспыхивает, камера отходит, и герой поднимает оружие.
    /// </summary>
    public partial class Podium
    {
        /// <summary>Сколько секунд длится силуэт. Барабан в звуке «hero» бьёт через 0,68 секунды после начала.</summary>
        public const float Veiled = 1.05f, DrumAt = 0.68f;
        /// <summary>Во сколько раз ближе камера, пока герой тёмный.</summary>
        const float CloseUp = 0.6f;
        static readonly Color Shade = new Color(0.05f, 0.05f, 0.09f, 1);
        /// <summary>Пока герой тёмный, меркнет и всё вокруг: свет и небо.</summary>
        const float DimLight = 0.42f, DimSky = 0.5f;

        Actor dawn; // кто сейчас появляется
        float dawnFor, near, sparkIn;

        /// <summary>Герой ещё стоит силуэтом.</summary>
        public bool Dark { get { return dawnFor > 0; } }

        /// <summary>Новый герой выходит на помост силуэтом.</summary>
        public void Arrive(string id, Color glow)
        {
            Actor a = Show(id, false, glow, false);
            a.Reborn(false);
            turn = 62;
            turnWant = 30;
            shows = true;
            Darken(a);
            // Поза набирается заранее, иначе силуэт в первый миг дёргался бы
            for (int i = 0; i < 8; i++) a.Tick(0.08f, at, new V2(Mathf.Sin((180 + turn) * Mathf.Deg2Rad), Mathf.Cos((180 + turn) * Mathf.Deg2Rad)), false, 0, 0, false, a.Stand);
        }

        /// <summary>То же с питомцем: он уже стоит на помосте.</summary>
        public void ArrivePet()
        {
            if (star == null) return;
            petAlone = true;
            foreach (var b in beasts) if (b != null && b != star) b.Look.Go.SetActive(false); // это его праздник
            turn = 50;
            turnWant = 24;
            Darken(star.Look);
        }

        void Darken(Actor a)
        {
            dawn = a;
            dawnFor = Veiled;
            near = 1;
            bright = blow = sparkIn = 0;
            a.Gild(Shade, Color.clear);
            Dim(DimLight);
        }

        void Dim(float k)
        {
            if (lamp == null) return;
            Mood m = Studio(land, hush);
            Color sky = MeshKit.Shade(m.Sky, k), side = MeshKit.Shade(m.Side, k), low = MeshKit.Shade(m.Low, k);
            lamp.intensity = m.Power * k;
            RenderSettings.ambientSkyColor = sky;
            RenderSettings.ambientEquatorColor = side;
            RenderSettings.ambientGroundColor = low;
        }

        /// <summary>Края силуэта светятся цветом редкости, к вспышке всё ярче. Отрицательная прозрачность — свечение по краям.</summary>
        Color Gleam { get { float k = 1 - Mathf.Clamp01(dawnFor / Veiled); return new Color(glow.r, glow.g, glow.b, -0.12f - 0.4f * k * k - 0.05f * Mathf.Sin(k * 22)); } }

        void TickDawn(float dt)
        {
            if (dawn == null) { near = Mathf.Lerp(near, 0, 1 - Mathf.Exp(-dt * 7)); return; }
            dawnFor -= dt;
            float k = 1 - Mathf.Clamp01(dawnFor / Veiled);
            bright = 0.1f + 0.35f * k * k;
            near = 1 + 0.12f * k; // камера ещё чуть-чуть подкрадывается
            dawn.Gild(Shade, Gleam);
            for (sparkIn -= dt; sparkIn <= 0; sparkIn += Mathf.Lerp(0.03f, 0.007f, k))
            {
                // Огоньки летят со всех сторон к груди, и чем ближе вспышка, тем их больше
                float a = Random.value * Mathf.PI * 2, far = 1.5f + Random.value * 1.3f, life = 0.42f + Random.value * 0.2f;
                Vector3 to = root.position + new Vector3(0, dawn.Tall * 0.55f, -0.2f), from = new Vector3(Mathf.Cos(a) * far, Mathf.Sin(a) * far, 0);
                Color c = Color.Lerp(glow, Color.white, Random.value * 0.45f);
                fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, to + from, from * (-0.92f / life), life, 0.14f + 0.2f * Random.value, 0.05f, new Color(c.r, c.g, c.b, 0.2f), c, true);
            }
            if (dawnFor > 0) return;
            Actor who = dawn;
            dawn = null;
            who.Gild(Color.white, Color.clear);
            who.Glint(Color.white, 1);
            if (lamp != null) Light(lamp, lens); // свет портрета возвращается целиком, иначе герой до конца показа стоял бы в лиловых сумерках
            Burst();
            Ripples();
            jolt = 1;
            turnWant = 14;
            strikeIn = 3.2f;
            if (petsOn) PetJoy(); else Cheer();
        }

        /// <summary>По помосту разбегается кольцо света, из-под ног поднимаются огоньки.</summary>
        void Ripples()
        {
            Vector3 floor = root.position + new Vector3(0, 0.04f, 0);
            Color c = Color.Lerp(glow, Color.white, 0.35f);
            for (int i = 0; i < 2; i++) fx.Bits.Emit(Particles.Ring, Particles.Pose.Ground, floor, Vector3.zero, 0.5f + i * 0.18f, 0.6f, 3.4f + i * 1.4f, c, new Color(c.r, c.g, c.b, 0), true);
            for (int i = 0; i < 18; i++)
            {
                float a = i / 18f * Mathf.PI * 2, r = 0.7f + Random.value * 0.6f;
                fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, floor + new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r), new Vector3(0, 1.2f + Random.value * 1.6f, 0), 0.6f + Random.value * 0.5f, 0.16f, 0.02f, c, new Color(c.r, c.g, c.b, 0), true);
            }
        }
    }
}
