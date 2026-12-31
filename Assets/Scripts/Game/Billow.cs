using UnityEngine;

namespace Ember.Game
{
    /// <summary>Место на спине или на ноге, сквозь которое плащ не проходит. At — в осях кости, Room — сколько ткани оставить до него.</summary>
    public struct Pad
    {
        public int Bone;
        public Vector3 At;
        public float Room;
    }

    /// <summary>
    /// Плащ как ткань: ложится на спину, пояс, голени и землю, а на бегу по нему идёт волна от плеч к подолу.
    /// Подушки под плащом снимаются с самой модели, когда она читается, поэтому рукой их никто не расставляет.
    /// </summary>
    public partial class Actor
    {
        /// <summary>Размах волны у трёх костей плаща, в градусах.</summary>
        static readonly float[] waves = { 4, 11, 19 };
        /// <summary>С какой стороны плащ ничто не держит: дальше этого угла от отвесной линии ткань не поднимется.</summary>
        const float Highest = 1.9f;

        /// <summary>Номер первой кости плаща, -1 — плаща нет. Хвосты призраков зовутся так же, но висят не на груди.</summary>
        int cloak = -1, bust;
        float gust, ripple;

        void ReadyCloak()
        {
            int first = model.Find("Cape1");
            bust = model.Find("Chest");
            if (first >= 0 && bust >= 0 && model.Bones[first].Parent == bust && model.Pads.Length > 0) cloak = first;
            ripple = Random.value * 6;
        }

        /// <summary>Ветер под плащом: чем быстрее бежит хозяин, тем чаще и шире волна. В стойке ткань едва дышит.</summary>
        void Breeze(float dt, bool moving)
        {
            if (cloak < 0) return;
            float want = moving ? Mathf.Clamp01(pace / 3.2f) : 0;
            gust = Mathf.Lerp(gust, want, 1 - Mathf.Exp(-dt * (want > gust ? 5 : 2.4f)));
            ripple = Mathf.Repeat(ripple + dt * Mathf.Lerp(1.7f, 13.5f, gust), Mathf.PI * 4);
        }

        /// <summary>
        /// Направление кости плаща: calm — куда он лёг на препятствия, waved — то же вместе с волной.
        /// Считается в плоскости поперёк плеч: угол от отвесной линии назад.
        /// Возвращает поворот самой ткани вокруг её длинной стороны.
        /// </summary>
        float Billow(int bone, Vector3 dir, float length, float ground, out Vector3 calm, out Vector3 waved)
        {
            int link = Mathf.Min(bone - cloak, waves.Length - 1);
            Vector3 side = world[bust] * (Quaternion.Inverse(model.Turn[bust]) * new Vector3(1, 0, 0));
            Vector3 down = new Vector3(0, -1, 0) + side * side.y;
            float fall = down.magnitude;
            calm = waved = dir;
            if (fall < 0.35f) return 0; // хозяин лежит на боку
            down = down * (1 / fall);
            Vector3 back = Vector3.Cross(side, down);

            float across = Vector3.Dot(dir, side), flat = Mathf.Sqrt(Mathf.Max(0.0001f, 1 - across * across));
            float angle = Mathf.Atan2(Vector3.Dot(dir, back), Vector3.Dot(dir, down));
            float beat = ripple - link * 1.25f, sway = Mathf.Lerp(0.22f, 1, gust);
            float least = -Mathf.PI;
            foreach (var pad in model.Pads)
            {
                Vector3 to = at[pad.Bone] + world[pad.Bone] * (pad.At * (size * big[pad.Bone])) - at[bone];
                if (Mathf.Abs(Vector3.Dot(to, side)) > 0.36f * size) continue;
                float x = Vector3.Dot(to, back), y = Vector3.Dot(to, down), far = Mathf.Sqrt(x * x + y * y), room = pad.Room * size * big[pad.Bone];
                if (far < room * 1.3f || far < 0.07f * size || y < -0.3f * far) continue;
                // То, что ниже подола этой кости, начинает её отодвигать заранее, чтобы следующей не пришлось переламываться
                float near = Mathf.Clamp01((length * 1.7f - far) / (length * 0.6f));
                if (near <= 0) continue;
                float need = Mathf.Atan2(x, y) + room / far;
                least = Mathf.Max(least, need > angle ? angle + (need - angle) * near : need);
            }
            // Подол ложится на землю, а не уходит под неё. Кто сидит у костра, у того под плащом ещё коврик или камни мостовой
            float sat = Mathf.Clamp01((0.95f - (at[bust].y - ground) / size) / 0.2f), high = at[bone].y - ground - Mathf.Lerp(0.03f, 0.14f, sat) * size;
            if (high < length * flat * fall) least = Mathf.Max(least, Mathf.PI * 0.5f - Mathf.Atan2(Mathf.Max(0, high), length * flat * fall));
            least = Mathf.Min(least, Highest);
            float lies = Mathf.Max(angle, least), wave = Mathf.Max(angle + Mathf.Sin(beat) * waves[link] * sway * Mathf.Deg2Rad, least);
            calm = side * across + (down * Mathf.Cos(lies) + back * Mathf.Sin(lies)) * flat;
            waved = side * across + (down * Mathf.Cos(wave) + back * Mathf.Sin(wave)) * flat;
            return Mathf.Sin(beat * 0.5f + bone) * waves[link] * 0.7f * sway;
        }
    }
}
