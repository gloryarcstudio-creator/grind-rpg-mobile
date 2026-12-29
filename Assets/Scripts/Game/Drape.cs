using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Попона меченого зверя. Ткань не лежит готовой моделью: она обтягивает спину любого четвероногого по его же точкам,
    /// поэтому для нового зверя хватает одной строки в таблице Cuts.
    /// </summary>
    public static class Drape
    {
        /// <summary>Где лежит ткань: от крупа до холки, на какой высоте проходит ось спины и докуда свисает край.</summary>
        struct Cut
        {
            public float Back, Front, Axis, Low;
            public Cut(float back, float front, float axis, float low) { Back = back; Front = front; Axis = axis; Low = low; }
        }

        static readonly Dictionary<string, Cut> Cuts = new Dictionary<string, Cut>
        {
            { "wolf", new Cut(-0.32f, 0.42f, 0.8f, 0.5f) },
            { "snowwolf", new Cut(-0.34f, 0.45f, 0.86f, 0.54f) },
            { "hound", new Cut(-0.35f, 0.46f, 0.88f, 0.56f) },
            { "boar", new Cut(-0.58f, 0.32f, 0.74f, 0.42f) },
            { "deer", new Cut(-0.78f, 0.02f, 1.06f, 0.76f) },
            { "goat", new Cut(-0.5f, 0.28f, 0.93f, 0.6f) },
            { "ram", new Cut(-0.5f, 0.28f, 0.93f, 0.56f) },
            { "ashgoat", new Cut(-0.5f, 0.28f, 0.93f, 0.56f) },
            { "camel", new Cut(-0.6f, 0.34f, 1.15f, 0.78f) },
            { "turtle", new Cut(-0.42f, 0.3f, 0.42f, 0.3f) },
            { "sandturtle", new Cut(-0.5f, 0.35f, 0.5f, 0.36f) },
            { "lavaturtle", new Cut(-0.5f, 0.35f, 0.5f, 0.36f) },
            { "beetle", new Cut(-0.42f, 0.32f, 0.46f, 0.34f) },
            { "varan", new Cut(-0.46f, 0.32f, 0.4f, 0.22f) },
            { "salamander", new Cut(-0.48f, 0.36f, 0.46f, 0.24f) },
        };

        /// <summary>Клеток вдоль спины, поперёк неё и в свисающем крае.</summary>
        const int Along = 14, Across = 16, Hang = 3;
        const float Edge = 82 * Mathf.Deg2Rad, Lift = 0.022f;

        public static bool Fits(string file) { return Cuts.ContainsKey(file); }

        static bool IsBody(string bone) { return bone == "Body" || bone == "Back" || bone.StartsWith("Torso") || bone.StartsWith("Shell"); }
        static bool IsHead(string bone) { return bone.StartsWith("Head") || bone.StartsWith("Neck") || bone.StartsWith("Tail") || bone == "Jaw" || bone == "Top"; }

        /// <summary>Кости, на которые ткань не ложится: голова с рогами, ушами и глазами, хвост и то, что выросло на панцире (Top).</summary>
        static bool[] Heads(Bone[] bones)
        {
            var head = new bool[bones.Length];
            for (int i = 0; i < bones.Length; i++) head[i] = IsHead(bones[i].Name) || bones[i].Parent >= 0 && head[bones[i].Parent];
            return head;
        }

        /// <summary>points и skin — тело зверя, по которому ложится ткань; on — сетка, куда она вшивается.</summary>
        public static void Put(string file, Color cloth, Color trim, Bone[] bones, Vector3[] points, BoneWeight[] skin, Hide on)
        {
            Cut cut;
            if (!Cuts.TryGetValue(file, out cut)) return;
            bool[] head = Heads(bones);
            int rows = Along + 1, arc = Across + 1, wide = arc + Hang * 2;
            float stepZ = (cut.Front - cut.Back) / Along, stepA = Edge * 2 / Across;

            // Насколько тело выступает от оси в каждую сторону и насколько широко у края ткани
            var reach = new float[rows, arc];
            var side = new float[rows, 2];
            int total = points.Length;
            for (int i = 0; i < total; i++)
            {
                Vector3 p = points[i];
                if (p.z < cut.Back - stepZ || p.z > cut.Front + stepZ || p.y < cut.Low || head[skin[i].boneIndex0]) continue;
                float x = p.x, y = p.y - cut.Axis, r = Mathf.Sqrt(x * x + y * y), a = Mathf.Atan2(x, y);
                float row = (p.z - cut.Back) / stepZ, col = (a + Edge) / stepA;
                for (int u = Mathf.Max(0, Mathf.CeilToInt(row - 1)); u <= Along && u <= row + 1; u++)
                {
                    int s = x > 0 ? 1 : 0;
                    if (y < 0.12f) side[u, s] = Mathf.Max(side[u, s], Mathf.Abs(x));
                    for (int v = Mathf.Max(0, Mathf.CeilToInt(col - 1)); v <= Across && v <= col + 1; v++) reach[u, v] = Mathf.Max(reach[u, v], r);
                }
            }
            // Дыры закрывают соседи, потом ткань разглаживается: она ложится по выступам, а не по впадинам
            for (int pass = 0; pass < 5; pass++)
            {
                var next = new float[rows, arc];
                for (int u = 0; u < rows; u++)
                    for (int v = 0; v < arc; v++)
                    {
                        float sum = 0; int n = 0;
                        for (int k = 0; k < 4; k++)
                        {
                            int a = u + (k == 0 ? 1 : k == 1 ? -1 : 0), b = v + (k == 2 ? 1 : k == 3 ? -1 : 0);
                            if (a < 0 || b < 0 || a >= rows || b >= arc || reach[a, b] <= 0) continue;
                            sum += reach[a, b]; n++;
                        }
                        float mean = n > 0 ? sum / n : reach[u, v];
                        next[u, v] = reach[u, v] <= 0 ? mean : Mathf.Max(reach[u, v], mean);
                    }
                reach = next;
            }

            // Узлы ткани и точка тела, за которой каждый движется
            var node = new Vector3[rows, wide];
            var host = new BoneWeight[rows, wide];
            var near = new List<int>();
            for (int i = 0; i < total; i += 3)
                if (IsBody(bones[skin[i].boneIndex0].Name) && points[i].y > cut.Low && points[i].z > cut.Back - 0.12f && points[i].z < cut.Front + 0.12f) near.Add(i);
            for (int u = 0; u < rows; u++)
            {
                float z = cut.Back + stepZ * u, tip = u % 2 == 0 ? 0.05f : -0.035f; // край ткани зубцами
                for (int v = 0; v < arc; v++)
                {
                    float a = -Edge + stepA * v, r = reach[u, v] + Lift;
                    node[u, Hang + v] = new Vector3(Mathf.Sin(a) * r, cut.Axis + Mathf.Cos(a) * r, z);
                    host[u, Hang + v] = Nearest(node[u, Hang + v], near, points, skin);
                }
                for (int s = 0; s < 2; s++)
                {
                    Vector3 top = node[u, s == 0 ? Hang : Hang + Across];
                    float x = Mathf.Max(Mathf.Abs(top.x), side[u, s] + Lift);
                    for (int k = 1; k <= Hang; k++)
                    {
                        float t = k / (float)Hang;
                        int at = s == 0 ? Hang - k : Hang + Across + k;
                        node[u, at] = new Vector3((s == 0 ? -1 : 1) * (Mathf.Lerp(Mathf.Abs(top.x), x, Mathf.Min(1, t * 2)) + t * 0.02f), Mathf.Lerp(top.y, cut.Low + (k == Hang ? tip : 0), t), z);
                        host[u, at] = host[u, s == 0 ? Hang : Hang + Across];
                    }
                }
            }

            int cells = Along * (wide - 1), nv = on.Points.Length, nt = on.Triangles.Length;
            bool painted = on.Normals != null;
            Array.Resize(ref on.Points, nv + cells * 4);
            Array.Resize(ref on.Skin, nv + cells * 4);
            Array.Resize(ref on.Triangles, nt + cells * 6);
            if (painted) { Array.Resize(ref on.Normals, nv + cells * 4); Array.Resize(ref on.Colors, nv + cells * 4); }
            for (int u = 0; u < Along; u++)
                for (int v = 0; v < wide - 1; v++)
                {
                    Color c = Paint(u, v, wide - 1, cloth, trim);
                    for (int k = 0; k < 4; k++)
                    {
                        int a = u + (k == 1 || k == 2 ? 1 : 0), b = v + (k >= 2 ? 1 : 0);
                        on.Points[nv + k] = node[a, b];
                        on.Skin[nv + k] = host[a, b];
                        if (!painted) continue;
                        Vector3 along = node[Mathf.Min(rows - 1, a + 1), b] - node[Mathf.Max(0, a - 1), b], across = node[a, Mathf.Min(wide - 1, b + 1)] - node[a, Mathf.Max(0, b - 1)];
                        on.Normals[nv + k] = Vector3.Cross(along, across).normalized;
                        on.Colors[nv + k] = c;
                    }
                    on.Triangles[nt] = nv; on.Triangles[nt + 1] = nv + 1; on.Triangles[nt + 2] = nv + 2;
                    on.Triangles[nt + 3] = nv; on.Triangles[nt + 4] = nv + 2; on.Triangles[nt + 5] = nv + 3;
                    nv += 4; nt += 6;
                }
        }

        /// <summary>Кайма по краю, ромб на спине и лёгкая рябь полотна.</summary>
        static Color Paint(int u, int v, int wide, Color cloth, Color trim)
        {
            bool hem = u == 0 || u == Along - 1 || v == 0 || v == wide - 1;
            float spot = Mathf.Abs(u + 0.5f - Along * 0.5f) + Mathf.Abs(v + 0.5f - wide * 0.5f) * 0.9f;
            Color c = hem || spot < 2.6f && spot > 1.2f ? trim : u == 1 || u == Along - 2 || v == 1 || v == wide - 2 ? MeshKit.Shade(cloth, 0.7f) : MeshKit.Shade(cloth, (u + v) % 2 == 0 ? 1f : 0.93f);
            c.a = 1;
            return c;
        }

        static BoneWeight Nearest(Vector3 at, List<int> near, Vector3[] points, BoneWeight[] skin)
        {
            float best = 1e9f;
            int who = 0;
            foreach (int i in near)
            {
                float x = points[i].x - at.x, y = points[i].y - at.y, z = points[i].z - at.z, d = x * x + y * y + z * z;
                if (d < best) { best = d; who = i; }
            }
            return skin[who];
        }
    }
}
