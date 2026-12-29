using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Что вокруг отряда примято и истоптано. Это квадратная картинка 25,6 на 25,6 метра, которая едет вместе с отрядом:
    /// чем светлее точка, тем глубже след. По ней трава ложится, а снег, песок и пепел продавливаются (EmberGrass и EmberGround).
    /// Картинка повторяется, поэтому при ходьбе сдвигать её не надо: стираются только строки, которые вошли с другого края.
    /// </summary>
    public class Tread
    {
        /// <summary>Клеток по стороне и размер клетки. Span повторён в шейдерах числом 25.6.</summary>
        const int Side = 384, Rows = 16;
        const float Cell = 25.6f / Side;

        readonly byte[] deep = new byte[Side * Side];
        readonly float[] owed = new float[Side];
        readonly Texture2D map;
        int left, low, next, frames;
        bool placed, touched;

        /// <summary>Во сколько раз быстрее следы заносит: метель и песчаная буря их стирают.</summary>
        public float Sweep = 1;

        public Tread()
        {
            map = new Texture2D(Side, Side, TextureFormat.R8, false, true) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear };
            map.LoadRawTextureData(deep);
            map.Apply(false);
            Gfx.Ground.SetTexture("_Tread", map);
            Gfx.Grass.SetTexture("_Tread", map);
        }

        static int Wrap(int i) { i %= Side; return i < 0 ? i + Side : i; }

        /// <summary>Сколько секунд след живёт на земле каждой локации.</summary>
        static float Life(float y)
        {
            int z = Map.ZoneOf(new V2(0, y));
            return z == 2 ? 40 : z == 3 ? 22 : z == 4 ? 26 : z == 1 ? 9 : 6.5f;
        }

        /// <summary>В снегу, песке и пепле остаются отдельные следы, на остальной земле просто дорожка.</summary>
        static bool Loose(V2 at) { int z = Map.ZoneOf(at); return z >= 2 && z <= 4; }

        /// <summary>Один шаг. size — ширина тела в метрах, foot — левая или правая нога, меняется сама.</summary>
        public void Step(V2 at, V2 dir, float size, ref bool foot)
        {
            foot = !foot;
            if (dir.SqrLen < 0.01f) dir = new V2(0, 1);
            if (Loose(at))
            {
                V2 side = new V2(dir.y, -dir.x) * (size * (foot ? 0.19f : -0.19f));
                Stamp(at + side, dir, 0.13f + size * 0.2f, 0.09f + size * 0.13f, 1);
                Stamp(at, dir, size * 0.75f, size * 0.42f, 0.3f); // снег осыпается и между следами
            }
            else Stamp(at, dir, size * 0.95f, size * 0.62f, 1);
        }

        /// <summary>
        /// Шаг четвероногого: передняя лапа одной стороны и задняя другой, в следующий раз наоборот. Если ставить ему такие же
        /// следы, как человеку, от крупного зверя остаются ямы шириной в метр.
        /// </summary>
        public void Paws(V2 at, V2 dir, float size, ref bool foot)
        {
            if (!Loose(at)) { Step(at, dir, size, ref foot); return; }
            foot = !foot;
            if (dir.SqrLen < 0.01f) dir = new V2(0, 1);
            V2 side = new V2(dir.y, -dir.x) * (size * (foot ? 0.22f : -0.22f)), reach = dir * (size * 0.5f);
            float paw = 0.09f + size * 0.05f;
            Stamp(at + reach + side, dir, paw * 1.25f, paw, 1);
            Stamp(at - reach - side, dir, paw * 1.25f, paw, 1);
            Stamp(at, dir, size * 0.8f, size * 0.24f, 0.16f);
        }

        /// <summary>Борозды от подошв: боец затормозил юзом.</summary>
        public void Scuff(V2 at, V2 way, float size)
        {
            V2 side = new V2(way.y, -way.x) * (size * 0.22f);
            for (int k = -1; k <= 1; k += 2) Stamp(at + way * (size * 0.4f) + side * k, way, size * 0.75f, size * 0.17f, 1);
        }

        /// <summary>Вмятина от тяжёлого удара.</summary>
        public void Press(V2 at, float radius, float depth) { Stamp(at, new V2(0, 1), radius, radius, depth); }

        /// <summary>Один тяжёлый отпечаток ровно там, куда встала ступня.</summary>
        public void Sole(V2 at, V2 dir, float along, float across) { if (dir.SqrLen < 0.01f) dir = new V2(0, 1); Stamp(at, dir, along, across, 1); }

        void Stamp(V2 at, V2 dir, float along, float across, float depth)
        {
            if (!placed || Map.OnArena(at)) return;
            float far = Mathf.Max(along, across);
            int x0 = Mathf.FloorToInt((at.x - far) / Cell), x1 = Mathf.CeilToInt((at.x + far) / Cell), y0 = Mathf.FloorToInt((at.y - far) / Cell), y1 = Mathf.CeilToInt((at.y + far) / Cell);
            x0 = Mathf.Max(x0, left); x1 = Mathf.Min(x1, left + Side - 1); y0 = Mathf.Max(y0, low); y1 = Mathf.Min(y1, low + Side - 1);
            for (int y = y0; y <= y1; y++)
                for (int x = x0; x <= x1; x++)
                {
                    float dx = (x + 0.5f) * Cell - at.x, dy = (y + 0.5f) * Cell - at.y;
                    float a = (dx * dir.x + dy * dir.y) / along, b = (dx * dir.y - dy * dir.x) / across, d = a * a + b * b;
                    if (d >= 1) continue;
                    int i = Wrap(y) * Side + Wrap(x);
                    byte v = (byte)(Mathf.Min(1, (1 - d) * 1.9f) * depth * 255);
                    if (v <= deep[i]) continue;
                    deep[i] = v;
                    touched = true;
                }
        }

        public void Tick(float dt, V2 at)
        {
            int x = Mathf.FloorToInt(at.x / Cell) - Side / 2, y = Mathf.FloorToInt(at.y / Cell) - Side / 2;
            if (!placed || Mathf.Abs(x - left) >= Side || Mathf.Abs(y - low) >= Side) { System.Array.Clear(deep, 0, deep.Length); placed = touched = true; }
            else
            {
                for (int c = Mathf.Min(x, left); c < Mathf.Max(x, left); c++) for (int r = 0; r < Side; r++) deep[r * Side + Wrap(c)] = 0;
                for (int r = Mathf.Min(y, low); r < Mathf.Max(y, low); r++) System.Array.Clear(deep, Wrap(r) * Side, Side);
            }
            left = x; low = y;
            // За кадр светлеет лишь часть строк, копейки меньше одной ступени копятся в owed
            for (int r = 0; r < Side; r++) owed[r] += dt;
            for (int k = 0; k < Rows; k++, next = Wrap(next + 1))
            {
                int line = low + Wrap(next - low);
                float life = Life((line + 0.5f) * Cell) / Mathf.Max(1, Sweep);
                int fade = (int)(owed[next] / life * 255);
                if (fade <= 0) continue;
                owed[next] -= fade * life / 255;
                for (int i = next * Side, end = i + Side; i < end; i++)
                {
                    int v = deep[i];
                    if (v == 0) continue;
                    deep[i] = (byte)(v > fade ? v - fade : 0);
                    touched = true;
                }
            }
            if (!touched || (++frames & 1) != 0) return;
            touched = false;
            map.LoadRawTextureData(deep);
            map.Apply(false);
        }
    }
}
