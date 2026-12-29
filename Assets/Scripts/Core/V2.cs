using System;

namespace Ember.Core
{
    /// <summary>Точка на земле. x — вправо, y — вглубь карты (в Unity это ось Z).</summary>
    public struct V2
    {
        public float x, y;
        public V2(float x, float y) { this.x = x; this.y = y; }

        public float SqrLen { get { return x * x + y * y; } }
        public float Len { get { return (float)Math.Sqrt(x * x + y * y); } }
        public V2 Norm { get { float l = Len; return l > 1e-5f ? new V2(x / l, y / l) : new V2(0, 0); } }

        public static V2 operator +(V2 a, V2 b) { return new V2(a.x + b.x, a.y + b.y); }
        public static V2 operator -(V2 a, V2 b) { return new V2(a.x - b.x, a.y - b.y); }
        public static V2 operator *(V2 a, float k) { return new V2(a.x * k, a.y * k); }
        public static float Dot(V2 a, V2 b) { return a.x * b.x + a.y * b.y; }
        public static float Dist(V2 a, V2 b) { return (a - b).Len; }
    }
}
