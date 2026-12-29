using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Лесное озеро и оазис: сетка воды с глубиной, круги на ней и рыба. Цвет, волны, пену и дождь рисует EmberWater.shader.</summary>
    public partial class Scenery
    {
        static readonly Pond[] waters = { Map.Spring, Map.Lake };
        static Material sea;
        static readonly int RainId = Shader.PropertyToID("_Rain");

        /// <summary>Насколько вода заходит на сушу: там мокрый песок и набегающая волна.</summary>
        const float Wash = 0.6f, Depth = 5f;
        /// <summary>Кольца сетки: доля пути от середины до берега, последнее уже на суше. У берега чаще, там вся красота.</summary>
        static readonly float[] Shelves = { 0, 0.2f, 0.4f, 0.56f, 0.68f, 0.78f, 0.86f, 0.93f, 1 };

        /// <summary>В красном цвете точки лежит расстояние до берега, остальное вода решает сама.</summary>
        void Water(Pond p)
        {
            if (sea == null) { sea = Gfx.Load("EmberWater"); sea.renderQueue = 2021; sea.SetTexture("_Lava", Resources.Load<Texture2D>("Models/env/lava")); }
            var m = new MeshKit();
            const int sides = 72;
            var was = new Vector3[Shelves.Length + 1];
            var now = new Vector3[Shelves.Length + 1];
            for (int i = 0; i <= sides; i++)
            {
                float a = i * Mathf.PI * 2 / sides, rim = p.Rim(a);
                for (int k = 0; k < now.Length; k++)
                {
                    float far = k < Shelves.Length ? rim * Shelves[k] : rim + Wash;
                    now[k] = new Vector3(Mathf.Cos(a) * far, 0, Mathf.Sin(a) * far);
                    if (i == 0) continue;
                    if (k == 0) continue;
                    m.Tri(was[k - 1], now[k], was[k], Sound(p, was[k - 1]), Sound(p, now[k]), Sound(p, was[k]));
                    if (k > 1) m.Tri(was[k - 1], now[k - 1], now[k], Sound(p, was[k - 1]), Sound(p, now[k - 1]), Sound(p, now[k]));
                }
                now.CopyTo(was, 0);
            }
            MeshRenderer sheet = Gfx.Make("water", m.Build("water"), sea, root, false);
            sheet.transform.position = Gfx.W(p.Mid, 0.04f);
            sheet.receiveShadows = true;
        }

        /// <summary>Промер глубины: сколько метров от этой точки до берега.</summary>
        static Color Sound(Pond p, Vector3 at) { return new Color(Mathf.Clamp01((Wash - p.Dist(p.Mid + new V2(at.x, at.z))) / Depth), 0, 0, 1); }
    }
}
