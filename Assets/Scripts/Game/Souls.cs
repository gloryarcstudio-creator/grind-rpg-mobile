using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Из чего соткан дух: пламя, снег, песок или полупрозрачный саван.</summary>
    public enum Essence { None, Flame, Snow, Sand, Veil }

    /// <summary>
    /// Духи из своей стихии. Голова, руки и торс у них обычные, а вместо ног вторая сетка на том же скелете: языки пламени, вихрь
    /// или саван. Сетки soul_ИМЯ собирает art/souls.py, движение внутри них ведёт EmberGhost.shader, хвост отстаёт на бегу, потому
    /// что висит на пружинных костях. Гибнет дух с конца: сначала гаснет стихия, потом рассыпается тело.
    /// </summary>
    public partial class Actor
    {
        SkinnedMeshRenderer soul;
        MeshRenderer halo;
        Color soulTint, soulEdge = new Color(-1, 0, 0, 0);

        static readonly Color[] SoulTints = { Color.white, Color.white, new Color(0.92f, 0.98f, 1f, 1), new Color(1f, 0.90f, 0.62f, 1), Color.white };
        static readonly Color[] SoulEdges = { Color.white, new Color(0.93f, 0.20f, 0.04f, 0), new Color(0.25f, 0.50f, 0.88f, 0), new Color(0.76f, 0.48f, 0.21f, 0), new Color(0.72f, 1f, 0.95f, 0) };
        /// <summary>Отсвет на земле под огневиком и призраком. Снег и песок не светят.</summary>
        static readonly Color[] SoulLights = { Color.clear, new Color(1f, 0.42f, 0.10f, 0.42f), Color.clear, Color.clear, new Color(0.36f, 0.95f, 0.85f, 0.20f) };
        static Mesh pond;

        /// <summary>Дух живёт, пока цела его стихия: 1 — весь, 0 — погасла.</summary>
        public float Spirited { get { return soul == null || dying ? 0 : 1; } }

        void Ensoul()
        {
            if (Look.Soul == Essence.None) return;
            var go = new GameObject("soul");
            go.transform.SetParent(Go.transform, false);
            soul = Skin(go, UnityEngine.Rendering.ShadowCastingMode.Off);
            soul.receiveShadows = false;
            soul.sharedMaterial = Look.Soul == Essence.Flame ? Gfx.Blaze : Look.Soul == Essence.Veil ? Gfx.Shroud : Gfx.Whirl;
            soul.sharedMesh = Look.SoulMesh;
            if (SoulLights[(int)Look.Soul].a <= 0) return;
            if (pond == null)
            {
                var disc = new MeshKit();
                Color mid = new Color(1, 1, 1, 0.42f);
                disc.Ring(0, 0.45f, 18, Color.white, mid);
                disc.Ring(0.45f, 1, 18, mid, new Color(1, 1, 1, 0));
                pond = disc.Build("soul light");
            }
            halo = Gfx.Make("soul light", pond, Gfx.Shine, Go.transform, false);
        }

        static Color Dyed(Color a, Color b, float k) { return new Color(Mathf.Lerp(a.r, b.r, k), Mathf.Lerp(a.g, b.g, k), Mathf.Lerp(a.b, b.b, k), a.a); }

        static bool Same(Color a, Color b) { return a.r == b.r && a.g == b.g && a.b == b.b && a.a == b.a; }

        /// <summary>Красит стихию вместе с телом: золото, иней, вспышка от удара. В прозрачности края — сколько её уже растаяло.</summary>
        void Stir(float time)
        {
            if (soul == null) return;
            int kind = (int)Look.Soul;
            float gone = melts ? Mathf.Clamp01((deadFor - MeltFrom * 0.4f) / (MeltTime * 0.85f)) : dying ? Mathf.Clamp01(deadFor / 0.5f) : 0;
            Color c = SoulTints[kind], e = SoulEdges[kind];
            if (gildTint.b > 1.5f) { c = Coin[1]; e = Coin[0]; }
            else { c = new Color(c.r * gildTint.r, c.g * gildTint.g, c.b * gildTint.b, 1); c = Dyed(c, gild, gild.a); e = Dyed(e, gild, gild.a); }
            if (frost > 0.01f) { c = Dyed(c, new Color(0.62f, 0.88f, 1.1f, 1), frost * 0.75f); e = Dyed(e, new Color(0.30f, 0.62f, 1f, 1), frost * 0.75f); }
            if (flash > 0) { c = Dyed(c, flashColor, flash * 0.7f); e = Dyed(e, flashColor, flash * 0.5f); }
            c.a = 1;
            e.a = gone;
            if (halo != null)
            {
                Transform t = halo.transform;
                Color l = SoulLights[kind];
                float beat = Look.Soul == Essence.Flame ? 0.86f + 0.09f * Mathf.Sin(time * 11) + 0.05f * Mathf.Sin(time * 17.3f) : 1;
                l.a *= beat * (1 - gone) * (1 - 0.6f * frost);
                t.localPosition = new Vector3(0, (0.035f - Go.transform.localPosition.y) / size, 0);
                t.localScale = Vector3.one * (Look.Soul == Essence.Flame ? 1.25f : 0.95f);
                Gfx.Color(halo, l, Color.clear);
            }
            if (Same(c, soulTint) && Same(e, soulEdge)) return;
            soulTint = c;
            soulEdge = e;
            Gfx.Color(soul, c, e);
        }
    }

    public partial class Fx
    {
        static readonly Color HotSpark = new Color(1f, 0.78f, 0.34f, 1), DimSpark = new Color(1f, 0.26f, 0.05f, 0), Fumes = new Color(0.16f, 0.12f, 0.13f, 0.30f),
            Flake = new Color(0.97f, 1f, 1f, 0.95f), Rimy = new Color(0.72f, 0.88f, 1f, 0.32f), Grain = new Color(0.98f, 0.82f, 0.50f, 0.95f), Dusty = new Color(0.86f, 0.66f, 0.38f, 0.34f), Pale = new Color(0.62f, 1f, 0.94f, 0.55f);

        /// <summary>Что летит от духа: искры и копоть, снежинки, песчинки, клочья света. Кружится в ту же сторону, что и вихрь.</summary>
        public void Essences(Actor a, float dt)
        {
            Essence kind = a.Look.Soul;
            if (kind == Essence.None || a.Spirited <= 0 || a.Frozen) return;
            float rate = (kind == Essence.Flame ? 15 : kind == Essence.Veil ? 6 : 17) * (Quality.Level == Quality.Fast ? 0.45f : 1);
            if (R > dt * rate) return;
            float turn = R * Mathf.PI * 2, tall = a.Tall, wide = tall * 0.17f;
            Vector3 at = a.Go.transform.position, side = new Vector3(Mathf.Cos(turn), 0, Mathf.Sin(turn)), along = new Vector3(-side.z, 0, side.x);
            switch (kind)
            {
                case Essence.Flame:
                    if (R < 0.16f) { Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + side * (wide * 0.4f) + Vector3.up * (tall * (0.75f + 0.3f * R)), new Vector3(0, 1.1f, 0) + side * 0.2f, 0.9f, 0.22f, 0.75f, Fumes, Fade(Fumes, 0), false, 0, 0.4f, turn, 0.8f); return; }
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + side * (wide * (0.5f + R)) + Vector3.up * (tall * (0.1f + 0.75f * R)), new Vector3(0, 1.3f + 1.5f * R, 0) + side * 0.35f, 0.45f + 0.4f * R, 0.13f + 0.07f * R, 0.02f, HotSpark, DimSpark, true, 0, 0.6f, 0, 0, 0.5f);
                    return;
                case Essence.Snow:
                case Essence.Sand:
                    bool cold = kind == Essence.Snow;
                    if (R < 0.22f) { Bits.Emit(Particles.Puff, Particles.Pose.Camera, at + side * (wide * 0.9f) + Vector3.up * 0.1f, along * 1.1f + side * 0.5f + Vector3.up * 0.15f, 0.7f, 0.25f, 0.8f, cold ? Rimy : Dusty, Fade(cold ? Rimy : Dusty, 0), false, 0, 1.2f, turn, 0.8f); return; }
                    // Летит по касательной и чуть внутрь: за свою короткую жизнь успевает описать дугу вокруг вихря
                    float high = R;
                    Vector3 from = at + side * (wide * (0.75f + 0.7f * high)) + Vector3.up * (tall * (0.04f + 0.44f * high));
                    Bits.Emit(cold ? Particles.Snow : Particles.Chip, Particles.Pose.Camera, from, along * (1.5f + R) + Vector3.up * (0.35f + 0.5f * R) - side * 0.3f, 0.45f + 0.35f * R, cold ? 0.11f + 0.08f * R : 0.05f + 0.04f * R, 0.03f, cold ? Flake : Grain, Fade(cold ? Flake : Grain, 0), false, 0, 0, turn, 4);
                    return;
                default:
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + side * (wide * (0.6f + 0.6f * R)) + Vector3.up * (tall * (0.08f + 0.3f * R)), new Vector3(0, 0.25f + 0.4f * R, 0) + along * 0.25f, 0.9f + 0.5f * R, 0.16f + 0.1f * R, 0.03f, Pale, Fade(Pale, 0), true, 0, 0.4f, 0, 0, 0.4f);
                    return;
            }
        }
    }
}
