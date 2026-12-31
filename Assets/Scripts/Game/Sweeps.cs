using System.Collections.Generic;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Росчерк за клинком, как в роликах: у лезвия сплошной и белый, а к хвосту рвётся на пряди цвета героя, как мазок сухой кистью (EmberTrail.shader).
    /// Каждый кадр взмаха запоминаются основание и остриё оружия, между кадрами дуга сглаживается. Цвет говорит, кто бил. Все росчерки лежат в одном меше.
    /// </summary>
    public partial class Fx
    {
        class Ribbon
        {
            public Actor By;
            public int Hand, Count;
            public Color Tint;
            /// <summary>Насколько след широк: 0 тонкий серп у острия, 1 белое полотно во весь клинок.</summary>
            public float Wide;
            /// <summary>Сколько метров прошло остриё: по этой мерке пряди стоят на месте, а не едут за клинком.</summary>
            public float Way;
            public readonly float[] Along = new float[Keep], Left = new float[Keep];
            public readonly Vector3[] Root = new Vector3[Keep], Tip = new Vector3[Keep];
            public readonly float[] Age = new float[Keep], Power = new float[Keep];
        }

        const int MaxRibbons = 14, Keep = 40, Fine = 3, Across = 2, Columns = (Keep - 1) * Fine + 1;
        const float RibbonLife = 0.27f, SlowTip = 2.5f, FastTip = 7f, Longer = 1.3f, Rising = 1.1f;
        /// <summary>Ширина следа: у ведущего, у остальных героев и у врагов. Главный удар в кадре один, его и видно лучше всех.</summary>
        public const float LeadCut = 1, MateCut = 0.45f, FoeCut = 0.2f;
        // Где у ленты ближний и дальний край, в долях клинка: у самого лезвия и в хвосте. Тонкий серп прижат к острию, широкий накрывает клинок целиком
        const float ThinAt = 0.4f, ThinEnd = 0.82f, WideAt = 0.04f, WideEnd = 0.5f, FarAt = 1.06f, FarEnd = 1.02f;

        readonly Ribbon[] ribbons = new Ribbon[MaxRibbons];
        readonly Vector3[] ribbonPoints = new Vector3[MaxRibbons * Columns * Across];
        readonly Vector2[] ribbonSpots = new Vector2[MaxRibbons * Columns * Across];
        readonly Color32[] ribbonColors = new Color32[MaxRibbons * Columns * Across];
        Mesh ribbonMesh;
        GameObject ribbonLook;

        void ReadyRibbons()
        {
            var tris = new int[MaxRibbons * (Columns - 1) * (Across - 1) * 6];
            int t = 0;
            for (int r = 0; r < MaxRibbons; r++)
            {
                ribbons[r] = new Ribbon();
                for (int c = 0; c < Columns - 1; c++)
                    for (int a = 0; a < Across - 1; a++)
                    {
                        int v = (r * Columns + c) * Across + a;
                        tris[t++] = v; tris[t++] = v + 1; tris[t++] = v + Across + 1; tris[t++] = v; tris[t++] = v + Across + 1; tris[t++] = v + Across;
                    }
            }
            ribbonMesh = new Mesh { name = "ribbons" };
            ribbonMesh.MarkDynamic();
            ribbonMesh.vertices = ribbonPoints;
            ribbonMesh.uv = ribbonSpots;
            ribbonMesh.colors32 = ribbonColors;
            ribbonMesh.triangles = tris;
            ribbonMesh.bounds = new Bounds(Vector3.zero, Vector3.one * 2000);
            ribbonLook = Gfx.Make("ribbons", ribbonMesh, Gfx.Trail, root, false).gameObject;
            ribbonLook.SetActive(false);
        }

        /// <summary>Зовётся каждый кадр для каждого, кто сейчас машет оружием.</summary>
        public void Cut(Actor by, Color tint, float wide, float dt)
        {
            if (dt <= 0 || !by.Cutting) return;
            for (int hand = 0; hand < 2; hand++)
            {
                Vector3 root, tip;
                if (!by.Blade(hand, out root, out tip)) continue;
                Ribbon r = null;
                foreach (var x in ribbons) if (x.By == by && x.Hand == hand) { r = x; break; }
                if (r == null) foreach (var x in ribbons) if (x.By == null) { r = x; break; }
                if (r == null) return;
                if (r.By == null) { r.By = by; r.Hand = hand; r.Count = 0; r.Way = R * 60; }
                r.Tint = tint;
                r.Wide = hand == 0 ? wide : wide * 0.3f; // второй клинок рисует тонкий серп, иначе два полотна перекрывают друг друга
                // На быстрых экранах кадры чаще, чем нужно ленте, а на сильном ударе клинок замирает: последний отсчёт просто переезжает, иначе дуга ломается
                bool move = r.Count > 1 && (r.Age[1] < 0.014f || (r.Tip[0] - r.Tip[1]).magnitude < 0.16f);
                tip = root + (tip - root) * Longer;
                float step = r.Count == 0 ? 0 : (tip - r.Tip[0]).magnitude, power = Mathf.Clamp01((step / Mathf.Max(0.001f, dt) - SlowTip) / (FastTip - SlowTip));
                if (move || r.Count == 0 || !Arc(r, by, hand, root, tip, power, dt))
                {
                    r.Way += step;
                    if (!move) Push(r);
                }
                r.Root[0] = root; r.Tip[0] = tip; r.Age[0] = 0; r.Power[0] = power; r.Along[0] = r.Way;
            }
        }

        static void Push(Ribbon r)
        {
            r.Count = Mathf.Min(Keep, r.Count + 1);
            for (int i = r.Count - 1; i > 0; i--) { r.Root[i] = r.Root[i - 1]; r.Tip[i] = r.Tip[i - 1]; r.Age[i] = r.Age[i - 1]; r.Power[i] = r.Power[i - 1]; r.Along[i] = r.Along[i - 1]; }
        }

        /// <summary>
        /// На сильном ударе клинок за один кадр пролетает полкруга, и по двум отсчётам дуга выходит гранёной. Тогда путь внутри кадра
        /// берём из самого клипа, а чтобы концы сошлись с отсчётами, поправку на них раскладываем вдоль пути.
        /// </summary>
        bool Arc(Ribbon r, Actor by, int hand, Vector3 root, Vector3 tip, float power, float dt)
        {
            if (r.Age[0] > dt * 1.5f) return false;
            Vector3 fromRoot, fromTip, midRoot, midTip, toRoot, toTip;
            if (!by.Swept(hand, 1, out fromRoot, out fromTip) || !by.Swept(hand, 0.5f, out midRoot, out midTip) || !by.Swept(hand, 0, out toRoot, out toTip)) return false;
            Vector3 middle = midTip - midRoot;
            int parts = Mathf.Min(Keep / 2, Mathf.CeilToInt((Apart(fromTip - fromRoot, middle) + Apart(middle, toTip - toRoot)) / Facet));
            if (parts < 2) return false;
            Vector3 offRoot = r.Root[0] - fromRoot, offTip = r.Tip[0] - (fromRoot + (fromTip - fromRoot) * Longer);
            Vector3 endRoot = root - toRoot, endTip = tip - (toRoot + (toTip - toRoot) * Longer);
            float was = r.Power[0], age = r.Age[0];
            for (int n = 1; n <= parts; n++)
            {
                float k = n / (float)parts;
                by.Swept(hand, 1 - k, out midRoot, out midTip);
                midTip = midRoot + (midTip - midRoot) * Longer + Vector3.Lerp(offTip, endTip, k);
                midRoot = midRoot + Vector3.Lerp(offRoot, endRoot, k);
                r.Way += (midTip - r.Tip[0]).magnitude;
                Push(r);
                r.Root[0] = midRoot; r.Tip[0] = midTip; r.Age[0] = age * (1 - k); r.Power[0] = Mathf.Lerp(was, power, k); r.Along[0] = r.Way;
            }
            return true;
        }
        /// <summary>На каком пути от клинка серп набирает ширину, метров.</summary>
        const float Point = 1.1f;
        /// <summary>Насколько клинок может повернуться между отсчётами, градусов.</summary>
        const float Facet = 11;
        static float Apart(Vector3 a, Vector3 b) { return Mathf.Acos(Mathf.Clamp(Vector3.Dot(a.normalized, b.normalized), -1, 1)) * Mathf.Rad2Deg; }

        public void Cut(Actor by, Ember.Core.EnemyDef of, float dt) { if (by.Cutting) Cut(by, Wrath(of), FoeCut, dt); }

        void Ribbons(float dt)
        {
            bool any = false;
            for (int n = 0; n < MaxRibbons; n++)
            {
                Ribbon r = ribbons[n];
                if (r.By == null) continue;
                for (int i = 0; i < r.Count; i++) r.Age[i] += dt;
                // Последний отсчёт живёт, пока не погаснет предыдущий: от него след разгорается плавно
                while (r.Count > 1 && r.Age[r.Count - 2] > RibbonLife) r.Count--;
                if (r.Count == 1 && r.Age[0] > RibbonLife) r.Count = 0;
                // Пока время стоит на сильном ударе, клинок почти не движется: не даём плотности прыгнуть на пустом месте
                for (int i = r.Count - 1; i >= 0; i--)
                {
                    r.Left[i] = r.Power[i] * Mathf.Clamp01(1 - r.Age[i] / RibbonLife);
                    if (Turned(r, i)) r.Left[i] = 0;
                    if (i < r.Count - 1) r.Left[i] = Mathf.Min(r.Left[i], r.Left[i + 1] + Rising * (r.Along[i] - r.Along[i + 1]));
                }
                float cap = 1;
                for (int i = 1; i < r.Count - 1; i++)
                {
                    cap = Turned(r, i) ? 0 : cap + Rising * 1.6f * (r.Along[i - 1] - r.Along[i]);
                    r.Left[i] = Mathf.Min(r.Left[i], cap);
                }
                if (r.Count == 0) r.By = null; else any = true;
                Lay(n, r);
            }
            if (!any && !ribbonLook.activeSelf) return;
            if (ribbonLook.activeSelf != any) ribbonLook.SetActive(any);
            ribbonMesh.vertices = ribbonPoints;
            ribbonMesh.uv = ribbonSpots;
            ribbonMesh.colors32 = ribbonColors;
        }

        /// <summary>Здесь клинок пошёл назад: замах кончился, начался удар. След в этом месте рвётся надвое, иначе выходит ломаная с углами.</summary>
        static bool Turned(Ribbon r, int i)
        {
            if (i < 1 || i > r.Count - 2) return false;
            int a = i - 1, b = i + 1;
            while (a > 0 && r.Along[a] - r.Along[i] < Corner) a--;
            while (b < r.Count - 1 && r.Along[i] - r.Along[b] < Corner) b++;
            Vector3 next = r.Tip[a] - r.Tip[i], was = r.Tip[i] - r.Tip[b];
            return Vector3.Dot(next, was) < 0.5f * next.magnitude * was.magnitude;
        }
        /// <summary>На каком пути остриё должно круто повернуть, чтобы след порвался, метров. Ровный круг за столько поворачивает втрое меньше.</summary>
        const float Corner = 0.32f;

        void Lay(int n, Ribbon r)
        {
            int o = n * Columns * Across;
            Round(r.Root, softRoot, r.Count);
            Round(r.Tip, softTip, r.Count);
            for (int c = 0; c < Columns; c++)
            {
                if (r.Count < 2) { for (int a = 0; a < Across; a++) ribbonPoints[o++] = Vector3.zero; continue; }
                float at = Mathf.Min(r.Count - 1.001f, c / (float)Fine);
                int i = (int)at;
                float k = at - i;
                Vector3 root = Bend(softRoot, i, k, r.Count), tip = Bend(softTip, i, k, r.Count), blade = tip - root;
                // Сглаженная дуга не должна укорачивать клинок
                float length = Mathf.Lerp((r.Tip[i] - r.Root[i]).magnitude, (r.Tip[i + 1] - r.Root[i + 1]).magnitude, k), left = Mathf.Lerp(r.Left[i], r.Left[i + 1], k);
                blade = blade.normalized * length;
                Color tone = r.Tint;
                tone.a = left;
                float inner = Mathf.Lerp(Mathf.Lerp(ThinEnd, WideEnd, r.Wide), Mathf.Lerp(ThinAt, WideAt, r.Wide), left), way = Mathf.Lerp(r.Along[i], r.Along[i + 1], k);
                // Серп острый с обоих концов: у самого клинка он сходится к острию, а не обрублен по прямой
                float point = Mathf.Clamp01((r.Along[0] - way) / Mathf.Min(Point, (r.Along[0] - r.Along[r.Count - 1]) * 0.35f + 0.01f));
                inner = Mathf.Lerp(FarAt - 0.06f, inner, point * (2 - point));
                for (int a = 0; a < Across; a++)
                {
                    ribbonPoints[o] = root + blade * (a == 0 ? inner : Mathf.Lerp(FarEnd, FarAt, left));
                    ribbonSpots[o] = new Vector2(way, a);
                    ribbonColors[o++] = tone;
                }
            }
        }

        readonly Vector3[] softRoot = new Vector3[Keep], softTip = new Vector3[Keep];

        /// <summary>Скругляет путь: там, где клинок свернул углом, след идёт плавной дугой. У самого лезвия точка остаётся на месте.</summary>
        static void Round(Vector3[] from, Vector3[] to, int count)
        {
            for (int i = 0; i < count; i++) to[i] = from[i];
            for (int pass = 0; pass < 4; pass++)
            {
                Vector3 before = to[0];
                for (int i = 1; i < count - 1; i++)
                {
                    Vector3 own = to[i];
                    to[i] = (before + own * 2 + to[i + 1]) * 0.25f;
                    before = own;
                }
            }
        }

        /// <summary>Кривая через отсчёты i и i + 1, соседние задают наклон.</summary>
        static Vector3 Bend(Vector3[] p, int i, float k, int count)
        {
            Vector3 a = p[Mathf.Max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Mathf.Min(count - 1, i + 2)];
            float k2 = k * k, k3 = k2 * k;
            return (b * 2 + (c - a) * k + (a * 2 - b * 5 + c * 4 - d) * k2 + (b * 3 - a - c * 3 + d) * k3) * 0.5f;
        }
    }
}
