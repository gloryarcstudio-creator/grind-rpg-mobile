using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Тёмные пятна под бойцами: замена теней на слабых телефонах. Один меш на всех.</summary>
    public class Spots
    {
        const int Max = 48, Sides = 10, Corners = Sides + 1;
        static readonly Color32 dark = new Color32(12, 18, 30, 165), none = new Color32(12, 18, 30, 0);
        readonly Vector3[] points = new Vector3[Max * Corners];
        readonly Vector2[] uv = new Vector2[Max * Corners];
        readonly Color32[] colors = new Color32[Max * Corners];
        readonly Mesh mesh;
        readonly GameObject look;
        int count, drawn;

        public Spots(Transform root)
        {
            var tris = new int[Max * Sides * 3];
            for (int i = 0; i < Max; i++)
                for (int k = 0; k < Sides; k++)
                {
                    int v = i * Corners, t = (i * Sides + k) * 3;
                    tris[t] = v; tris[t + 1] = v + 1 + (k + 1) % Sides; tris[t + 2] = v + 1 + k;
                    colors[v] = dark; colors[v + 1 + k] = none;
                }
            mesh = new Mesh { name = "spots" };
            mesh.MarkDynamic();
            mesh.vertices = points;
            mesh.uv = uv;
            mesh.colors32 = colors;
            mesh.triangles = tris;
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 2000);
            look = Gfx.Make("spots", mesh, Gfx.Flat, root, false).gameObject;
        }

        public void Add(V2 at, float radius)
        {
            if (!Quality.Spots || count >= Max) return;
            int v = count++ * Corners;
            const float y = 0.05f;
            points[v] = Gfx.W(at, y);
            for (int k = 0; k < Sides; k++)
            {
                float a = k * Mathf.PI * 2 / Sides;
                points[v + 1 + k] = Gfx.W(at + new V2(Mathf.Cos(a), Mathf.Sin(a)) * radius, y);
            }
        }

        /// <summary>Вызывается в конце кадра, когда все бойцы отметились.</summary>
        public void Flush()
        {
            if (look.activeSelf != count > 0) look.SetActive(count > 0);
            for (int i = count * Corners; i < drawn * Corners; i++) points[i] = Vector3.zero;
            if (count > 0) { mesh.vertices = points; mesh.uv = uv; mesh.colors32 = colors; }
            drawn = count;
            count = 0;
        }

        /// <summary>Пятно под неподвижным предметом, в общий меш участка. Намёт у камня его закрыл бы, поэтому там оно лежит выше.</summary>
        public static void Still(MeshKit m, V2 at, float radius)
        {
            Vector3 c = Gfx.W(at, Crust.Heaped(at) ? 0.2f : 0.04f);
            for (int k = 0; k < Sides; k++)
            {
                float a = k * Mathf.PI * 2 / Sides, b = (k + 1) * Mathf.PI * 2 / Sides;
                m.Tri(c, c + new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)) * radius, c + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * radius, dark, none, none);
            }
        }
    }
}
