using System.Collections.Generic;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Крупный план героя снят как его нарисованный портрет: поляна за спиной уходит в тень, за плечами стоит цветная дымка,
    /// и тем же цветом обведён край фигуры. У каждого героя свои цвета, взяты они с портрета.
    /// </summary>
    public partial class Podium
    {
        sealed class Air
        {
            /// <summary>Тень позади, дымка у плеч и свет по краю.</summary>
            public readonly Color Dark, Mist, Rim;
            /// <summary>Куда повёрнут герой на своём портрете в градусах, сколько в кадре ниже макушки (без шляпы и широких плеч лицо ближе) и сила света: белое легко пересветить.</summary>
            public readonly float Turn, Near, Lamp;
            public Air(int dark, int mist, int rim, float turn, float near = 0.84f, float lamp = 0.84f) { Turn = turn; Near = near; Lamp = lamp; Dark = MeshKit.Hex(dark); Mist = MeshKit.Hex(mist); Rim = MeshKit.Hex(rim); }
        }

        static readonly Dictionary<string, Air> airs = new Dictionary<string, Air>
        {
            { "iskra", new Air(0x100E16, 0xB8481A, 0xFF8A3C, 22, 0.72f) }, { "lisa", new Air(0x0A150D, 0x3C7E34, 0xF0C486, 20, 0.76f) }, { "veresk", new Air(0x150B24, 0x2C8E5C, 0x689E84, 20) },
            { "grom", new Air(0x0C1322, 0x9C5422, 0x6CA8FF, 26) }, { "klyk", new Air(0x180609, 0x92161E, 0xFF3A30, 14) }, { "sever", new Air(0x08152B, 0x2A70AC, 0x84D8FF, -10, 0.98f, 0.7f) },
            { "yara", new Air(0x0A1E20, 0xB88830, 0xFFC860, 22, 0.74f) }, { "vikhr", new Air(0x0A1128, 0xA47C4C, 0xFFDCA0, 14, 0.8f, 0.72f) }, { "zola", new Air(0x1A0709, 0xBC3C14, 0xFF7A26, 20, 0.76f) },
            { "bulat", new Air(0x180907, 0xD86418, 0xFF8A28, 26, 1.02f, 0.72f) }, { "mara", new Air(0x160F2E, 0x2A9C8E, 0x4CF0D2, 24, 0.7f, 0.98f) }, { "voron", new Air(0x0A0F1E, 0xA4822E, 0xC8BCA0, 28) }
        };

        /// <summary>Насколько камера сейчас в портрете: 0 — герой целиком на помосте, 1 — одно лицо.</summary>
        float Facing { get { return now != null && !TitanShown && !LordShown && gaze > 0 ? Mathf.SmoothStep(0, 1, gaze) : 0; } }

        /// <summary>Как снимать показанного героя крупно.</summary>
        Air Shot { get { Air air; return shown != null && airs.TryGetValue(shown, out air) ? air : plain; } }
        static readonly Air plain = new Air(0x101018, 0x806040, 0xFFC080, 16);
        /// <summary>Поворот для крупного плана: тот же, что на портрете.</summary>
        float Pose { get { return Shot.Turn; } }

        MeshRenderer gloom, warmth, chill;
        float lit, wispIn;

        static Mesh Blob(string name, float[] far, float[] dense)
        {
            var k = new MeshKit();
            const int sides = 36;
            for (int j = 0; j + 1 < far.Length; j++)
                for (int i = 0; i < sides; i++)
                {
                    Vector3 a = Spoke(i * Mathf.PI * 2 / sides), b = Spoke((i + 1) * Mathf.PI * 2 / sides);
                    Color c0 = new Color(1, 1, 1, dense[j]), c1 = new Color(1, 1, 1, dense[j + 1]);
                    k.Tri(a * far[j], b * far[j + 1], a * far[j + 1], c0, c1, c1);
                    if (j > 0) k.Tri(a * far[j], b * far[j], b * far[j + 1], c0, c0, c1);
                }
            return k.Build(name);
        }

        /// <summary>Тень и дымка за плечами. Зовёт её камера, потому что силу задаёт приближение.</summary>
        void Portray(float face)
        {
            Air air = null;
            bool on = face > 0.01f && shown != null && airs.TryGetValue(shown, out air);
            if (gloom == null)
            {
                if (!on) return;
                float[] far = { 0, 0.25f, 0.5f, 0.75f, 1 }, soft = { 1, 0.80f, 0.42f, 0.13f, 0 };
                gloom = Hang("portrait gloom", Blob("portrait gloom", new[] { 0, 0.7f, 1.5f, 2.6f, 30 }, new[] { 0.82f, 0.86f, 0.94f, 0.97f, 0.97f }), Gfx.Flat, 0, 2, root, 1);
                Mesh cloud = Blob("portrait mist", far, soft);
                warmth = Hang("portrait mist", cloud, Gfx.Shine, 0, 3, root, 1);
                chill = Hang("portrait mist", cloud, Gfx.Shine, 0, 3, root, 1);
            }
            gloom.gameObject.SetActive(on);
            warmth.gameObject.SetActive(on);
            chill.gameObject.SetActive(on);
            if (!on) return;
            float neck = now.Tall - 0.42f;
            gloom.transform.localPosition = new Vector3(0, neck + 0.2f, Curtain - 0.12f);
            Gfx.Color(gloom, new Color(air.Dark.r, air.Dark.g, air.Dark.b, face), Color.clear);
            warmth.transform.localPosition = new Vector3(0.78f, neck - 0.18f, Curtain - 0.3f);
            warmth.transform.localScale = new Vector3(1.5f, 1.05f, 1);
            Gfx.Color(warmth, new Color(air.Mist.r, air.Mist.g, air.Mist.b, 0.62f * face), Color.clear);
            chill.transform.localPosition = new Vector3(-0.95f, neck - 0.42f, Curtain - 0.3f);
            chill.transform.localScale = new Vector3(1.6f, 1.0f, 1);
            Gfx.Color(chill, new Color(air.Mist.r, air.Mist.g, air.Mist.b, 0.44f * face), Color.clear);
        }

        /// <summary>Клочья дымки плывут за плечами, свет помоста темнеет, пока камера идёт к лицу.</summary>
        void TickPortrait(float dt)
        {
            float face = Facing;
            if (Mathf.Abs(face - lit) > 0.004f && lamp != null) { lit = face; Light(lamp, lens); }
            Air air;
            if (face < 0.3f || shown == null || !airs.TryGetValue(shown, out air)) { wispIn = 0; return; }
            wispIn -= dt;
            if (wispIn > 0) return;
            wispIn = 0.34f;
            float side = Random.value < 0.5f ? -1 : 1;
            Color c = air.Mist;
            fx.Bits.Emit(Particles.Haze, Particles.Pose.Camera, root.position + new Vector3(side * (0.35f + Random.value * 0.7f), now.Tall - 0.95f + Random.value * 0.55f, 1.3f + Random.value * 0.6f),
                new Vector3(side * 0.07f, 0.06f + Random.value * 0.06f, 0), 2.6f + Random.value, 0.7f, 1.5f, new Color(c.r, c.g, c.b, 0.30f * face), new Color(c.r, c.g, c.b, 0), true);
        }

        /// <summary>Свет по краю сзади справа, напротив солнца: у отряда цвета земли, у героя на карточке его собственный, как на портрете.</summary>
        void Outline()
        {
            Color c = Color.Lerp(Color.Lerp(glow, contours[land], 0.65f), glows[land], hush);
            float power = Mathf.Lerp(0.62f, 3.2f, hush), face = Facing;
            Air air;
            if (now != null && shown != null && airs.TryGetValue(shown, out air)) { c = Color.Lerp(c, air.Rim, 1); power += 0.4f * face; }
            Gfx.Edge(c, power, -hush); // меньше нуля: свет сбоку, см. EmberEdge
        }
    }
}
