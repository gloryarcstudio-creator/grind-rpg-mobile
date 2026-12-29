using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Светлые уголки на земле, которые бегут от отряда к цели. Один меш на всю дорожку.</summary>
    public class Trail
    {
        const int Max = 15, Corners = 6;
        const float Gap = 0.85f, Skip = 1.3f; // шаг между уголками и пустое место у ног отряда
        const int Budget = 500; // клеток поля за кадр

        readonly World world;
        readonly Route route;
        readonly Mesh mesh;
        readonly GameObject look;
        readonly V2[] way = new V2[Max + 4];
        readonly Vector3[] points = new Vector3[Max * Corners];
        readonly Vector2[] uv = new Vector2[Max * Corners];
        readonly Color32[] colors = new Color32[Max * Corners];
        float shown, aimIn, flow, traceIn;
        /// <summary>Откуда считали дорожку в последний раз и сколько в ней точек.</summary>
        V2 traced;
        int found;

        /// <summary>Поле этой дорожки: у карты мира с ним общие проверенные клетки.</summary>
        public Route Route { get { return route; } }

        public Trail(World world, Transform root)
        {
            this.world = world;
            route = new Route(world.Map);
            var tris = new int[Max * 12];
            for (int i = 0; i < Max; i++)
            {
                // Уголок: левое крыло 0-1-2-3, правое 2-3-4-5, острие посередине
                int v = i * Corners, t = i * 12;
                int[] q = { 0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4 };
                for (int k = 0; k < 12; k++) tris[t + k] = v + q[k];
            }
            mesh = new Mesh { name = "trail" };
            mesh.MarkDynamic();
            mesh.vertices = points;
            mesh.uv = uv;
            mesh.colors32 = colors;
            mesh.triangles = tris;
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 2000);
            look = Gfx.Make("trail", mesh, Gfx.Flat, root, false).gameObject;
            look.SetActive(false);
        }

        /// <summary>on — дорожка нужна, goal — куда она ведёт.</summary>
        public void Tick(float dt, bool on, V2 goal, Color color)
        {
            V2 me = world.Pos;
            shown = Mathf.MoveTowards(shown, on && V2.Dist(me, goal) > 3f ? 1 : 0, dt * 2.5f);
            if (shown <= 0) { if (look.activeSelf) look.SetActive(false); aimIn = traceIn = 0; return; }
            aimIn -= dt;
            if (aimIn <= 0 && world.Aim(route, goal, Budget)) aimIn = 0.3f;
            // Путь считается раз в несколько кадров, а между ними уголки сдвигаются по нему вслед за отрядом
            if ((traceIn -= dt) <= 0) { traceIn = 0.07f; traced = me; found = route.Trace(me, way, Gap); }
            float gone = 0;
            if (found > 1) { V2 ahead = (way[1] - way[0]).Norm, moved = me - traced; gone = Mathf.Clamp(moved.x * ahead.x + moved.y * ahead.y, -Gap, Gap); }
            Paint(dt * 1.7f, found, gone, color);
        }

        /// <summary>Прямая дорожка из-под удара: появляется сразу и бежит быстрее обычной.</summary>
        public void Flee(float dt, V2 to, Color color)
        {
            V2 me = world.Pos, go = to - me;
            shown = Mathf.MoveTowards(shown, 1, dt * 9);
            int n = Mathf.Clamp(Mathf.CeilToInt((go.Len + Skip) / Gap) + 2, 5, way.Length);
            for (int i = 0; i < n; i++) way[i] = me + go.Norm * (i * Gap);
            aimIn = traceIn = 0;
            found = 0;
            Paint(dt * 3.4f, n, 0, color);
        }

        void Paint(float run, int n, float gone, Color color)
        {
            if (!look.activeSelf) look.SetActive(true);
            flow = (flow + run) % 1f;
            for (int i = 0; i < Max; i++)
            {
                int o = i * Corners;
                float along = (i + flow) * Gap + Skip + gone, k = along / Gap - 1;
                int at = (int)k;
                if (at + 1 >= n) { for (int c = 0; c < Corners; c++) points[o + c] = Vector3.zero; continue; }
                V2 a = way[at], b = way[at + 1], p = a + (b - a) * (k - at), d = (b - a).Norm, s = new V2(d.y, -d.x);
                float left = (n - 1 - k) * Gap, fade = Mathf.Clamp01((i + flow) * 0.7f) * Mathf.Clamp01((Max - i - flow) * 0.28f) * Mathf.Clamp01((left - 0.6f) * 1.2f);
                float w = 0.36f, h = 0.27f, back = 0.26f;
                Put(o, p - s * w - d * back, p - s * w + d * (h - back), p, p + d * h, p + s * w - d * back, p + s * w + d * (h - back));
                Color tone = color;
                tone.a = color.a * fade * shown;
                Color32 q = tone;
                for (int c = 0; c < Corners; c++) colors[o + c] = q;
            }
            mesh.vertices = points;
            mesh.uv = uv;
            mesh.colors32 = colors;
        }

        void Put(int o, V2 a, V2 b, V2 c, V2 d, V2 e, V2 f)
        {
            const float y = 0.34f; // чуть выше травы, иначе она закрывает дорожку
            points[o] = Gfx.W(a, y); points[o + 1] = Gfx.W(b, y); points[o + 2] = Gfx.W(c, y);
            points[o + 3] = Gfx.W(d, y); points[o + 4] = Gfx.W(e, y); points[o + 5] = Gfx.W(f, y);
        }
    }
}
