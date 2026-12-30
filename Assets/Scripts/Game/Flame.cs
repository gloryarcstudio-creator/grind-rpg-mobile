using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Лист живого пламени (EmberBlaze.shader): сам поворачивается к камере, языки и просветы в нём рисует шум.
    /// Из трёх листов сложен костёр (Bonfire.cs), по одному горят чаши, факелы и свечи.
    /// </summary>
    public static class Flame
    {
        /// <summary>Живое, мёртвое у нежити и ледяное пламя.</summary>
        public const int Warm = 0, Dead = 1, Cold = 2;
        /// <summary>Тело и край пламени: по три листа на каждый огонь, от дальнего тёмного к переднему светлому.</summary>
        static readonly Color[] Body =
        {
            new Color(1f, 0.38f, 0.05f, 1), new Color(1f, 0.52f, 0.08f, 1), new Color(1f, 0.66f, 0.15f, 1),
            new Color(0.08f, 0.60f, 0.38f, 1), new Color(0.14f, 0.78f, 0.46f, 1), new Color(0.32f, 0.92f, 0.56f, 1),
            new Color(0.10f, 0.44f, 0.94f, 1), new Color(0.20f, 0.60f, 1f, 1), new Color(0.44f, 0.80f, 1f, 1)
        };
        static readonly Color[] Edge =
        {
            new Color(0.74f, 0.09f, 0.03f, 0), new Color(0.90f, 0.17f, 0.03f, 0), new Color(0.98f, 0.33f, 0.04f, 0),
            new Color(0.02f, 0.30f, 0.26f, 0), new Color(0.03f, 0.42f, 0.32f, 0), new Color(0.07f, 0.58f, 0.40f, 0),
            new Color(0.05f, 0.16f, 0.62f, 0), new Color(0.07f, 0.26f, 0.80f, 0), new Color(0.12f, 0.42f, 0.94f, 0)
        };
        static Mesh sheet;

        /// <summary>Лист от -1 до 1 по ширине и от 0 до 1 вверх. Рамка с запасом: к камере его поворачивает шейдер, и движок об этом не знает.</summary>
        static Mesh Sheet
        {
            get
            {
                if (sheet != null) return sheet;
                sheet = new Mesh { name = "flame" };
                sheet.vertices = new[] { new Vector3(-1, 0, 0), new Vector3(-1, 1, 0), new Vector3(1, 1, 0), new Vector3(1, 0, 0) };
                sheet.triangles = new[] { 0, 1, 2, 0, 2, 3 };
                sheet.bounds = new Bounds(new Vector3(0, 0.5f, 0), new Vector3(3, 3, 3));
                return sheet;
            }
        }

        public static MeshRenderer Make(Transform parent) { return Gfx.Make("flame", Sheet, Gfx.Fire, parent, false); }

        /// <param name="kind">Warm, Dead или Cold.</param>
        /// <param name="tone">0 дальний тёмный лист, 1 средний, 2 передний светлый.</param>
        /// <param name="phase">Свой сдвиг, чтобы соседние огни горели вразнобой.</param>
        public static void Paint(MeshRenderer r, int kind, int tone, float phase)
        {
            Color edge = Edge[kind * 3 + tone];
            edge.a = phase;
            Gfx.Color(r, Body[kind * 3 + tone], edge);
        }

        /// <summary>Огонь в чаше или на стене: два листа, дальше он горит сам. at — середина низа, wide — от середины до края.</summary>
        public static Transform Bowl(Transform parent, Vector3 at, float wide, float tall, int kind, float phase)
        {
            var go = new GameObject("bowl fire");
            go.transform.SetParent(parent, false);
            go.transform.localPosition = at;
            for (int i = 0; i < 2; i++)
            {
                Transform t = Make(go.transform).transform;
                t.localPosition = new Vector3((i - 0.5f) * wide * 0.2f, 0, (0.5f - i) * wide * 0.7f);
                t.localScale = new Vector3(wide * (i == 0 ? 1.2f : 0.9f), tall * (i == 0 ? 1.25f : 0.72f), 1);
            }
            Dye(go.transform, kind, phase);
            return go.transform;
        }

        /// <summary>Меняет цвет огня в чаше.</summary>
        public static void Dye(Transform bowl, int kind, float phase)
        {
            for (int i = 0; i < 2; i++) Paint(bowl.GetChild(i).GetComponent<MeshRenderer>(), kind, i == 0 ? 0 : 2, phase + i * 0.41f);
        }
    }
}
