using System.Collections.Generic;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Лук и арбалет живут: тетива идёт за рукой, плечи гнутся, стрела лежит на тетиве, а после выстрела её достают из колчана.
    /// Насколько натянут лук, видно по самим рукам, поэтому годится любой клип. Кости LimbU, LimbD и Nock добавляет strung() в art/hero_defs.py,
    /// игра только поворачивает их: Nock висит далеко сбоку, и малый поворот на длинном рычаге двигает середину тетивы по прямой.
    /// </summary>
    public partial class Actor
    {
        class Cord
        {
            public int Limb0, Limb1, Nock, Bow, Hand;
            public bool Cross;
            /// <summary>В покое, в осях модели: середина тетивы, куда её тянут, вдоль плеч, поперёк, место щепоти от запястья.</summary>
            public Vector3 Mid, Back, Along, Side, Pinch;
            public float Far, Half, Reach, High, Draw, Shake, Loaded = 1;
            public Quaternion FromBow, FromHand;
            public Transform Dart;
            public bool Seen;
        }

        /// <summary>Когда рука берёт новую стрелу и когда та уже на тетиве, в долях клипа. У арбалета: когда тетиву начинают взводить и когда болт на месте.</summary>
        static readonly Dictionary<string, Vector2> loads = new Dictionary<string, Vector2>
        {
            { "Bow", new Vector2(0.80f, 0.98f) }, { "Bow2", new Vector2(0.80f, 0.98f) },
            { "Loose", new Vector2(0.69f, 0.82f) }, { "Snipe", new Vector2(0.69f, 0.82f) }, { "Vault", new Vector2(0.69f, 0.82f) }, { "Fan", new Vector2(0.72f, 0.84f) },
            { "Nick", new Vector2(0.69f, 0.82f) }, { "Arch", new Vector2(0.69f, 0.82f) },
            { "Bolt", new Vector2(0.62f, 0.86f) }, { "Bolt2", new Vector2(0.62f, 0.86f) },
            { "Quarrel", new Vector2(0.58f, 0.82f) }, { "Hipshot", new Vector2(0.60f, 0.80f) }, { "Burst", new Vector2(0.60f, 0.815f) },
        };

        Cord cord;

        void ReadyCord()
        {
            int a = model.Find("LimbU"), b = model.Find("LimbD"), n = model.Find("Nock");
            if (a < 0 || b < 0 || n < 0) return;
            int bow = model.Bones[a].Parent, hand = model.Find(model.Bones[bow].Name == "Wrist.L" ? "Wrist.R" : "Wrist.L");
            var c = new Cord { Limb0 = a, Limb1 = b, Nock = n, Bow = bow, Hand = hand };
            float outward = model.At[bow].x > 0 ? 1 : -1;
            c.Cross = model.Bones[bow].Name == "Wrist.R";
            c.Along = (model.At[a] - model.At[b]).normalized;
            c.Back = new Vector3(-outward, 0, 0);
            // Поперёк того и другого: туда и вынесена кость тетивы
            Vector3 mid = (model.At[a] + model.At[b]) * 0.5f, off = model.At[n] - mid;
            c.Side = Mathf.Abs(off.y) > Mathf.Abs(off.z) ? new Vector3(0, Mathf.Sign(off.y), 0) : new Vector3(0, 0, Mathf.Sign(off.z));
            c.Far = 8;
            c.Mid = model.At[n] - c.Side * c.Far;
            // Конец плеча, к которому привязана тетива, от его корня: вдоль и назад
            c.Reach = c.Cross ? 0.29f : 0.5f;
            c.High = c.Cross ? 0.085f : 0.1f;
            Vector3 root = model.At[a] - c.Mid;
            float along = Vector3.Dot(root, c.Along) + c.Reach, back = Vector3.Dot(root, c.Back) + c.High;
            c.Half = Mathf.Sqrt(along * along + back * back);
            c.FromBow = Quaternion.Inverse(model.Turn[bow]);
            c.FromHand = Quaternion.Inverse(model.Turn[hand]);
            c.Pinch = new Vector3(outward * -0.115f, 0, 0.02f * (c.Cross ? 0 : 1));
            c.Dart = Gfx.Make("dart", Models.Shot(c.Cross ? "klyk" : Look.File.StartsWith("hero", System.StringComparison.Ordinal) ? "lisa" : Look.File), Gfx.Lit, Go.transform).transform;
            c.Dart.localScale = Vector3.one * (DartSize * big[c.Bow]);
            c.Dart.gameObject.SetActive(false);
            cord = c;
        }

        /// <summary>Гнёт лук под ту позу, в которую только что встали руки.</summary>
        void Tauten(float dt)
        {
            Cord c = cord;
            if (c == null) return;
            Quaternion bow = bones[c.Bow].rotation * c.FromBow;
            float size = this.size * big[c.Bow];
            Vector3 mid = bones[c.Bow].position + bow * (c.Mid - model.At[c.Bow]) * size, back = bow * c.Back;
            // Что происходит со стрелой: 1 лежит на тетиве, 0 улетела, между ними её несут или взводят
            float ready = 1;
            Vector2 load;
            bool shooting = act != null && !actFlinch && loads.TryGetValue(act.Name, out load);
            if (shooting && actTime >= actHit)
            {
                loads.TryGetValue(act.Name, out load);
                ready = Mathf.Clamp01((actTime / act.Time - load.x) / Mathf.Max(0.01f, load.y - load.x));
            }
            bool idles = act == null && gait != idle && !c.Cross || act != null && !shooting && !actFlinch || dying;
            Vector3 at, way;
            bool shown;
            if (c.Cross)
            {
                // Тетива щёлкает вперёд, потом её тянут обратно
                c.Loaded = ready >= 1 ? Mathf.MoveTowards(c.Loaded, 1, dt * 6) : ready > 0 ? Mathf.Min(1, ready * 1.9f) : Mathf.MoveTowards(c.Loaded, 0, dt * 22);
                float k = c.Loaded * c.Loaded * (3 - 2 * c.Loaded);
                Bend(c, -0.36f * (1 - k), -16f * (1 - k));
                shown = !dying && ready > 0.95f && c.Loaded > 0.97f;
                at = mid + bow * (c.Side * 0.012f) * size;
                way = back * -1;
            }
            else
            {
                Vector3 pinch = bones[c.Hand].position + bones[c.Hand].rotation * c.FromHand * c.Pinch * size, to = (pinch - mid) * (1 / size);
                float draw = Vector3.Dot(to, back), aside = (to - back * draw).magnitude;
                float near = Mathf.Clamp01((0.30f - aside) / 0.16f) * (draw > -0.12f && draw < 0.75f ? 1 : 0);
                bool holds = !idles && ready > 0;
                if (holds && near > 0) { c.Draw = Mathf.Lerp(c.Draw, Mathf.Clamp(draw, 0, 0.56f) * near, 1 - Mathf.Exp(-dt * 40)); c.Shake = 0; }
                else
                {
                    if (c.Draw > 0.12f) c.Shake = 1;
                    c.Draw = Mathf.MoveTowards(c.Draw, 0, dt * 14);
                    c.Shake = Mathf.MoveTowards(c.Shake, 0, dt * 3.2f);
                }
                float s = c.Draw + Mathf.Sin(c.Shake * 46) * 0.05f * c.Shake * c.Shake;
                Bend(c, s, Lean(c, s));
                float k = near * near * (3 - 2 * near);
                at = Vector3.Lerp(pinch, mid + back * (s * size), k);
                way = Vector3.Lerp((mid - back * (0.35f * size) - pinch).normalized, back * -1, k).normalized;
                shown = holds && c.Hand >= 0;
            }
            if (c.Seen != shown) { c.Seen = shown; c.Dart.gameObject.SetActive(shown); }
            if (!shown) return;
            // Снаряд собран вокруг своей середины и смотрит вдоль z
            c.Dart.position = at + way * (Tail(c) * size);
            c.Dart.rotation = Quaternion.FromToRotation(new Vector3(0, 0, 1), way);
        }

        static float Tail(Cord c) { return (c.Cross ? 0.46f : 0.62f) * DartSize; }
        const float DartSize = 0.62f;

        /// <summary>Насколько согнуть плечи, чтобы тетива прежней длины достала до руки. Обычный треугольник: корень плеча, его конец, рука.</summary>
        float Lean(Cord c, float s)
        {
            Vector3 root = model.At[c.Limb0] - c.Mid;
            float x = -Vector3.Dot(root, c.Along), y = s - Vector3.Dot(root, c.Back), d = Mathf.Sqrt(x * x + y * y), r = Mathf.Sqrt(c.Reach * c.Reach + c.High * c.High);
            float cos = Mathf.Clamp((r * r + d * d - c.Half * c.Half) / Mathf.Max(0.001f, 2 * r * d), -1, 1);
            return (Mathf.Atan2(y, x) - Mathf.Acos(cos) - Mathf.Atan2(c.High, c.Reach)) * Mathf.Rad2Deg;
        }

        /// <summary>Поворот вокруг одной из осей модели.</summary>
        static Quaternion Turned(Vector3 axis, float deg) { return Quaternion.Euler(axis.x * deg, axis.y * deg, axis.z * deg); }

        /// <summary>draw — на сколько отведена середина тетивы, lean — на сколько градусов согнуты плечи.</summary>
        void Bend(Cord c, float draw, float lean)
        {
            float pull = Mathf.Sign(Vector3.Dot(Vector3.Cross(c.Along, c.Side * -1), c.Back)) * draw / c.Far * Mathf.Rad2Deg;
            float fold = Mathf.Sign(Vector3.Dot(Vector3.Cross(c.Side, c.Along), c.Back)) * lean;
            bones[c.Nock].localRotation = model.Bones[c.Nock].Rest * Turned(c.Along, pull);
            bones[c.Limb0].localRotation = model.Bones[c.Limb0].Rest * Turned(c.Side, fold);
            bones[c.Limb1].localRotation = model.Bones[c.Limb1].Rest * Turned(c.Side, -fold);
        }
    }
}
