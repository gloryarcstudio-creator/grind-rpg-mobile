using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Опасное место на земле: круг, кольцо, полоса или сектор. Вся картина в EmberPeril.shader, здесь только плитка под ней и числа.
    /// Край у всех красный, а жар в трещинах говорит, чей это удар: огонь, лёд, песок или мертвецы.
    /// </summary>
    public partial class Fx
    {
        const float ZonePad = 0.4f; // запас вокруг отметки под тёмную кромку, то же число в шейдере
        const int Disc = 0, Hoop = 1, Strip = 2, Sector = 3, Dash = 4;
        static readonly Color FireHeart = new Color(1f, 0.62f, 0.18f, 1), StoneHeart = new Color(1f, 0.74f, 0.32f, 1), IceHeart = new Color(0.5f, 0.9f, 1f, 1), SandHeart = new Color(1f, 0.85f, 0.45f, 1), GraveHeart = new Color(0.6f, 1f, 0.72f, 1);
        Mesh zoneMesh;

        /// <summary>Плитка на земле, от -1 до 1: на ней рисуют шейдеры отметок и луж.</summary>
        Mesh Tile()
        {
            if (zoneMesh != null) return zoneMesh;
            zoneMesh = new Mesh { name = "zone" };
            zoneMesh.vertices = new[] { new Vector3(-1, 0, -1), new Vector3(-1, 0, 1), new Vector3(1, 0, 1), new Vector3(1, 0, -1) };
            zoneMesh.uv = new[] { new Vector2(-1, -1), new Vector2(-1, 1), new Vector2(1, 1), new Vector2(1, -1) };
            zoneMesh.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            zoneMesh.RecalculateBounds();
            return zoneMesh;
        }

        MeshRenderer NewZone(string name)
        {
            MeshRenderer z = Gfx.Make(name, Tile(), Gfx.Peril, root, false);
            z.gameObject.SetActive(false);
            return z;
        }

        /// <summary>size — радиус или полуширина, more — внутренний радиус кольца, длина полосы или половина угла сектора в радианах.
        /// ready идёт от нуля до единицы к мигу удара, меньше нуля — безопасное место.</summary>
        static void Zone(MeshRenderer z, int kind, V2 at, V2 way, float size, float more, float high, float ready, Color heart, float seen = 1)
        {
            bool lane = kind == Strip || kind == Dash;
            if (lane) at += way * (more * 0.5f);
            z.transform.position = Gfx.W(at, high);
            z.transform.rotation = kind == Disc || kind == Hoop ? Quaternion.identity : Yaw(way);
            z.transform.localScale = new Vector3(size + ZonePad, 1, (lane ? more * 0.5f : size) + ZonePad);
            heart.a = seen;
            Gfx.Color(z, heart, new Color(ready, size, more, kind));
        }
    }
}
