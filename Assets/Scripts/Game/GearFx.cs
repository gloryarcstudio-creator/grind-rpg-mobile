using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Свойства вещей и наборов на сцене: огонь на клинке, сияние набора, лёд, волна пламени.</summary>
    public partial class Fx
    {
        /// <summary>Цвет сияния каждого набора по порядку редкости. У простого набора сияния нет.</summary>
        static readonly Color[] SetGlow = { Color.clear, MeshKit.Hex(0x7BE08A), MeshKit.Hex(0x8FE4FF), MeshKit.Hex(0xFFD35A), MeshKit.Hex(0xFF6A2A), MeshKit.Hex(0x4CFFD0) };

        MeshRenderer aura;
        float edgeIn, glintIn, hasteIn, auraUp, auraTurn;

        /// <summary>Клинок живёт: на драконьем играет пламя, с ледяного сыплется иней, на солнечном вспыхивают блики, за серпом тянется зелёный дым.</summary>
        public void Edge(float dt, string weapon, Vector3 near, Vector3 far)
        {
            edgeIn -= dt;
            if (edgeIn > 0) return;
            float u = R;
            Vector3 at = Vector3.Lerp(near, far, u);
            if (weapon == "fang")
            {
                edgeIn = 0.03f;
                for (int i = 0; i < 2; i++)
                {
                    // Чем ближе к острию, тем меньше язык
                    float along = (i + R) * 0.5f;
                    Bits.Emit(Particles.Flame, Particles.Pose.Camera, Vector3.Lerp(near, far, along) - cam.transform.forward * 0.15f, new Vector3((R - 0.5f) * 0.25f, 0.55f + R * 0.6f, 0), 0.2f + R * 0.12f, 0.56f - 0.2f * along, 0.12f, new Color(1f, 0.66f, 0.2f, 0.85f), new Color(1f, 0.18f, 0.03f, 0.1f), true, 0, 0, R - 0.5f, (R - 0.5f) * 3);
                }
                if (R < 0.14f) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, Around(0.5f, 1.4f + R), 0.5f, 0.12f, 0.03f, new Color(1f, 0.85f, 0.4f, 1f), new Color(1f, 0.3f, 0.05f, 0.4f), true, 3);
            }
            else if (weapon == "icicle")
            {
                edgeIn = 0.13f;
                Bits.Emit(Particles.Snow, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.3f, -0.5f, 0), 0.7f, 0.13f, 0.05f, new Color(0.85f, 0.97f, 1f, 0.9f), new Color(0.5f, 0.85f, 1f, 0f), true, 0, 0, R * 6, 2);
            }
            else if (weapon == "sun")
            {
                edgeIn = 0.22f;
                Bits.Emit(Particles.Star, Particles.Pose.Camera, at, Vector3.zero, 0.28f, 0.08f, 0.34f, new Color(1f, 0.95f, 0.7f, 1f), new Color(1f, 0.8f, 0.3f, 0f), true, 0, 0, R * 6, 2);
            }
            else if (weapon == "sickle")
            {
                edgeIn = 0.05f;
                Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.3f, 0.35f + R * 0.5f, 0), 0.5f + R * 0.25f, 0.24f, 0.04f, Fade(SoulGreen, 0.6f), Fade(SoulGreen, 0), true, 0, 0.5f);
                if (R < 0.12f) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, Around(0.3f, 1.1f + R), 0.5f, 0.1f, 0.03f, Color.white, Fade(SoulGreen, 0.3f), true);
            }
            else edgeIn = 1;
        }

        /// <summary>Сияние собранного набора: узор под ведущим и искры его цвета. set == -1 — набора нет.</summary>
        public void SetAura(float dt, int set, V2 at)
        {
            auraUp = Mathf.MoveTowards(auraUp, set > 0 ? 1 : 0, dt * 3);
            if (aura != null && aura.gameObject.activeSelf != auraUp > 0) aura.gameObject.SetActive(auraUp > 0);
            if (set <= 0) return;
            if (aura == null) aura = Gfx.Make("aura", AuraMark(), Gfx.Flat, root, false);
            Color c = SetGlow[set];
            auraTurn += dt * 24;
            aura.transform.position = Gfx.W(at, 0.06f);
            aura.transform.rotation = Quaternion.Euler(0, auraTurn, 0);
            aura.transform.localScale = Vector3.one * (0.95f * auraUp);
            Gfx.Color(aura, Fade(c, 0.62f + 0.18f * Mathf.Sin(auraTurn * 0.11f)), Color.clear);
            glintIn -= dt;
            if (glintIn > 0) return;
            glintIn = 0.16f;
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.1f) + Around(0.85f, 0), new Vector3(0, 0.9f + R * 0.6f, 0), 0.8f, 0.13f, 0.02f, Fade(c, 0.95f), Fade(c, 0.1f), true, 0, 0.3f, 0, 0, 0.8f);
        }

        /// <summary>Круг с мягким светом внутри и шестью зубцами по краю, радиус 1.</summary>
        static Mesh AuraMark()
        {
            var m = new MeshKit();
            Color full = Color.white, soft = new Color(1, 1, 1, 0.5f), none = new Color(1, 1, 1, 0);
            m.Ring(0.3f, 0.86f, 40, none, new Color(1, 1, 1, 0.38f));
            m.Ring(0.86f, 0.93f, 40, full, full);
            for (int i = 0; i < 6; i++)
            {
                float a = i * Mathf.PI / 3, w = 0.13f;
                Vector3 root = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), side = new Vector3(-root.z, 0, root.x);
                m.Quad(root * 0.97f - side * w, root * 0.97f + side * w, root * 1.2f + side * 0.01f, root * 1.2f - side * 0.01f, full, soft);
            }
            return m.Build("aura");
        }

        /// <summary>За героем с пятью звёздами поднимаются огоньки его цвета.</summary>
        public void Legend(float dt, V2 at, Color c)
        {
            if (dt <= 0 || R > dt * 4) return;
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.5f + R * 0.9f) + Around(0.5f, 0), new Vector3(0, 0.5f + R * 0.5f, 0), 1f, 0.17f, 0.02f, Fade(c, 0.95f), Fade(c, 0.1f), true, 0, 0.3f, 0, 0, 0.8f);
        }

        /// <summary>Азарт набора песков: золотые росчерки вокруг отряда.</summary>
        public void Hasten(float dt, bool on, List<Unit> party)
        {
            hasteIn -= dt;
            if (!on || hasteIn > 0) return;
            hasteIn = 0.05f;
            Bits.Emit(Particles.Spark, Particles.Pose.Along, Gfx.W(party[(int)(R * 0.999f * party.Count)].Pos, 0.2f + R * 0.5f) + Around(0.45f, 0), new Vector3(0, 3f + R * 1.5f, 0), 0.3f, 0.3f, 0.06f, new Color(1f, 0.9f, 0.45f, 0.95f), new Color(1f, 0.65f, 0.15f, 0.2f), true);
        }

        /// <summary>Враг застыл: у ног вырастают кристаллы, вокруг ледяная крошка.</summary>
        public void Iced(V2 at, float radius)
        {
            Sprout("hit_ice", at, Quaternion.Euler(0, R * 360, 0), 0, Mathf.Clamp(radius / 0.5f, 0.85f, 2f) * 0.72f, ThornStand);
            for (int i = 0; i < 9; i++)
                Bits.Emit(Particles.Spark, Particles.Pose.Along, Gfx.W(at, 0.5f), Around(1.2f + R * 1.6f, 1.5f + R * 2f), 0.4f, 0.2f, 0.04f, Color.white, new Color(0.5f, 0.9f, 1f, 0.5f), true, 9);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.6f), Vector3.zero, 0.3f, radius * 3.4f, radius * 1.6f, new Color(0.6f, 0.92f, 1f, 0.6f), new Color(0.4f, 0.8f, 1f, 0f), true);
        }

        /// <summary>Врага оглушил рёв: над ним звёздочки.</summary>
        public void Stunned(Vector3 above, float time)
        {
            for (int i = 0; i < 3; i++)
            {
                float a = i * Mathf.PI * 2 / 3;
                Bits.Emit(Particles.Star, Particles.Pose.Camera, above + new Vector3(Mathf.Cos(a) * 0.34f, 0.06f * i, Mathf.Sin(a) * 0.34f), Vector3.zero, time, 0.34f, 0.26f, new Color(1f, 0.92f, 0.45f, 1f), new Color(1f, 0.8f, 0.3f, 0.7f), true, 0, 0, i, 4, 0.5f);
            }
        }

        MeshRenderer hexFace, hexRing;
        float hexUp, hexTrail;

        /// <summary>Проклятие черепа Морока: над врагом висит зелёный череп, под ногами горит круг. cursed == null — никто не проклят.</summary>
        public void Curse(float dt, float time, Enemy cursed, float high)
        {
            bool on = cursed != null;
            hexUp = on ? Mathf.MoveTowards(hexUp, Mathf.Clamp01(cursed.Hex * 3), dt * 5) : 0;
            if (hexFace == null)
            {
                if (!on) return;
                hexFace = Gfx.Make("hex face", Models.Env("hexskull").Mesh, Gfx.Lit, root, false);
                hexRing = Gfx.Make("hex ring", HexMark(), Gfx.Flat, root, false);
                Gfx.Color(hexFace, Color.white, Fade(SoulGreen, 0.22f));
            }
            if (hexFace.gameObject.activeSelf != on) { hexFace.gameObject.SetActive(on); hexRing.gameObject.SetActive(on); }
            if (!on) return;
            Vector3 over = Gfx.W(cursed.Pos, high + 0.1f * Mathf.Sin(time * 3.2f));
            hexFace.transform.position = over;
            hexFace.transform.rotation = Quaternion.Euler(24, 28 * Mathf.Sin(time * 1.7f), 0); // лицом к камере, чуть поводит из стороны в сторону
            hexFace.transform.localScale = Vector3.one * (1.15f * hexUp);
            hexRing.transform.position = Gfx.W(cursed.Pos, 0.07f);
            hexRing.transform.rotation = Quaternion.Euler(0, -time * 40, 0);
            hexRing.transform.localScale = Vector3.one * ((cursed.Def.Radius * 1.25f + 0.45f) * hexUp);
            Gfx.Color(hexRing, Fade(SoulGreen, 0.7f + 0.2f * Mathf.Sin(time * 5)), Color.clear);
            hexTrail += dt;
            if (hexTrail < 0.05f) return;
            hexTrail = 0;
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, over + Around(0.16f, 0.1f), new Vector3(0, 0.9f + R * 0.6f, 0), 0.45f, 0.42f, 0.06f, Fade(SoulGreen, 0.55f), Fade(SoulGreen, 0), true);
        }

        /// <summary>Круг проклятия радиусом 1: два тонких кольца, между ними косые насечки, внутри тень.</summary>
        static Mesh HexMark()
        {
            var m = new MeshKit();
            Color full = Color.white, none = new Color(1, 1, 1, 0);
            m.Ring(0.35f, 0.7f, 36, none, new Color(1, 1, 1, 0.3f));
            m.Ring(0.7f, 0.75f, 36, full, full);
            m.Ring(0.94f, 1f, 36, full, full);
            for (int i = 0; i < 9; i++)
            {
                float a = i * Mathf.PI * 2 / 9, b = a + 0.3f;
                Vector3 low = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * 0.74f, high = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)) * 0.95f, side = Vector3.Cross(Vector3.up, high - low).normalized * 0.035f;
                m.Quad(low - side, low + side, high + side, high - side, full, full);
            }
            return m.Build("hex");
        }

        /// <summary>Волна огня драконьего набора: разбегается от отряда во все стороны.</summary>
        public void Flare(V2 at, float radius)
        {
            Ring(at, new Color(1f, 0.62f, 0.2f, 1f), radius * 1.05f, 0.42f);
            Ring(at, new Color(1f, 0.3f, 0.08f, 0.9f), radius * 0.8f, 0.55f);
            const int n = 30;
            for (int i = 0; i < n; i++)
            {
                float a = (i + R * 0.6f) * Mathf.PI * 2 / n;
                var way = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, Gfx.W(at, 0.35f) + way * 0.7f, way * (radius * 2.6f) + Vector3.up * (0.5f + R), 0.42f + R * 0.16f, 0.7f, 0.95f + R * 0.5f, new Color(1f, 0.75f, 0.28f, 0.8f), new Color(1f, 0.16f, 0.02f, 0.04f), true, 0, 2.2f, R - 0.5f, (R - 0.5f) * 3);
                if (i % 2 == 0) Bits.Emit(Particles.Spark, Particles.Pose.Along, Gfx.W(at, 0.5f) + way, way * (4 + R * 4) + Vector3.up * (2 + R * 3), 0.6f, 0.22f, 0.04f, new Color(1f, 0.92f, 0.5f, 1f), new Color(1f, 0.3f, 0.05f, 0.5f), true, 8);
            }
            Scar(at, radius * 0.75f);
        }
    }
}
