using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Свет и погода круга. Карта та же, но каждый следующий круг выглядит иначе.</summary>
    public class Mood
    {
        string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        /// <summary>Солнце, небо, свет с боков и снизу, цвет за краем карты.</summary>
        public Color Sun, Sky, Side, Low, Back;
        public float Power;
        /// <summary>Свет факела, который отряд несёт с собой в темноте.</summary>
        public float Torch;
        /// <summary>Цвет огоньков в воздухе, прозрачный — без них.</summary>
        public Color Spark;
        /// <summary>Каким светом горит портал, ведущий сюда.</summary>
        public Color Gate;

        static readonly Mood[] all =
        {
            new Mood { Name = "Золотая осень", Sun = Hex(0xFFE3B4), Power = 0.9f, Sky = Hex(0x7F90B2), Side = Hex(0x6A6C80), Low = Hex(0x544C58), Back = Hex(0x54713A), Gate = Hex(0xFFC860) },
            new Mood { Name = "Лунная ночь", Sun = Hex(0xB2C6F4), Power = 0.5f, Sky = Hex(0x48588A), Side = Hex(0x3B4470), Low = Hex(0x322F50), Back = Hex(0x1E2A46), Torch = 1f, Spark = Hex(0xC8F07A), Gate = Hex(0x6FA0FF) },
            new Mood { Name = "Багровый закат", Sun = Hex(0xFF9254), Power = 0.95f, Sky = Hex(0x80607E), Side = Hex(0x764A5A), Low = Hex(0x54363F), Back = Hex(0x5A3328), Torch = 0.25f, Spark = Hex(0xFF8A3C), Gate = Hex(0xFF7A4A) },
            new Mood { Name = "Северное сияние", Sun = Hex(0xBFA2FF), Power = 0.62f, Sky = Hex(0x3F9490), Side = Hex(0x465C98), Low = Hex(0x43386E), Back = Hex(0x203A48), Torch = 0.6f, Spark = Hex(0x7CFFD2), Gate = Hex(0x5CF0C0) },
        };

        static Color Hex(int rgb) { return MeshKit.Hex(rgb); }

        /// <summary>Виды круга идут по порядку и повторяются.</summary>
        public static Mood Of(int circle) { return all[circle % all.Length]; }

        static readonly Mood evening = new Mood { Sun = Hex(0xFF9E62), Power = 0.42f, Sky = Hex(0x465088), Side = Hex(0x464270), Low = Hex(0x382E4A), Back = Hex(0x232B45) };

        static readonly Mood ashes = new Mood { Sun = Hex(0x8FA6DC), Power = 0.34f, Sky = Hex(0x3C4A78), Side = Hex(0x333C62), Low = Hex(0x262A46), Back = Hex(0x141B2E) };

        /// <summary>Вечер на заставке: k = 1 — сумерки у костра, 0 — обычный свет этого круга.</summary>
        public Mood Evening(float k) { return Toward(evening, k); }

        /// <summary>Огонь угас: мир остывает, пока отряд лежит.</summary>
        public Mood Ashes(float k) { return Toward(ashes, k); }

        Mood Toward(Mood to, float k)
        {
            return new Mood
            {
                Sun = Color.Lerp(Sun, to.Sun, k), Power = Mathf.Lerp(Power, to.Power, k), Sky = Color.Lerp(Sky, to.Sky, k),
                Side = Color.Lerp(Side, to.Side, k), Low = Color.Lerp(Low, to.Low, k), Back = Color.Lerp(Back, to.Back, k)
            };
        }

        public void Apply(Light sun, Camera cam)
        {
            sun.color = Sun;
            sun.intensity = Power;
            RenderSettings.ambientSkyColor = Sky;
            RenderSettings.ambientEquatorColor = Side;
            RenderSettings.ambientGroundColor = Low;
            cam.backgroundColor = Back;
            Gfx.Own(Color.white, 0);
        }
    }
}
