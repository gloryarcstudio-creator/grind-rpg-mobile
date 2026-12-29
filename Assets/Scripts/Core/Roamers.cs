using System;

namespace Ember.Core
{
    public static partial class Content
    {
        /// <summary>Скачка: доля полной скорости, на сколько метров вперёд смотрит всадник, сколько места оставляет тем, кого объезжает, за сколько метров его слышат, как часто и надолго ли останавливается.</summary>
        public const float RoamPace = 0.82f, RoamAhead = 1.9f, RoamRoom = 0.7f, RoamHeard = 5f, RoamEvery = 34f, RoamHalt = 4.2f;
        /// <summary>Наскок: после скольких ударов отскакивает, сколько секунд скачет вокруг отряда, на каком расстоянии и во сколько раз быстрее.</summary>
        public const int WheelAfter = 2;
        public const float WheelTime = 1.7f, WheelFar = 3.5f, WheelPace = 1.3f;
    }

    /// <summary>
    /// Наездники, которые не сидят в лагере, а носятся по открытым пескам. У каждого свой круг. Заметив отряд, наездник
    /// сворачивает с круга и налетает, бьёт и отскакивает, скачет вокруг и налетает снова, уже с другой стороны.
    /// </summary>
    public partial class Map
    {
        /// <summary>
        /// Точки каждого круга по порядку: x, y, x, y… Круги проведены по готовой карте между камней, в стороне от костра, станов и босса.
        /// Если что-то на карте передвинуто, набор проверок roam скажет, где дорогу загородило.
        /// </summary>
        static readonly float[][] Tracks =
        {
            // Через дорогу посреди песков
            new[] { 5.6f, 141.9f, 4.8f, 140.2f, 3.7f, 138.7f, 2, 137.9f, 0.4f, 138.7f, -0.9f, 140.1f, -2.6f, 140.9f, -3.9f, 142.2f, -4.9f, 143.8f, -5, 145.6f, -3.6f, 146.9f, -1.8f, 147.1f, 0.1f, 146.7f, 1.9f, 146, 3.4f, 144.9f, 4.8f, 143.6f },
            // К западу от дороги
            new[] { -16, 138.9f, -14.9f, 137.1f, -13, 136.8f, -10.9f, 137.3f, -8.9f, 137.9f, -7.6f, 139.5f, -5.6f, 140.3f, -4.2f, 141.8f, -5, 143.6f, -6.6f, 145, -8.4f, 146.2f, -10.4f, 146.3f, -12.2f, 145.1f, -14, 144, -15.7f, 142.7f, -16.7f, 140.9f },
            // К востоку, над оазисом
            new[] { 12.6f, 149.3f, 11.4f, 147.7f, 9.8f, 146.5f, 7.9f, 146, 6.3f, 147.2f, 5.1f, 148.9f, 4.3f, 150.7f, 5, 152.5f, 6.6f, 153.8f, 8, 155.2f, 9.8f, 156, 11.8f, 155.7f, 13.7f, 155.3f, 15.3f, 154.3f, 15.2f, 152.3f, 13.7f, 150.9f },
            // У северной гряды
            new[] { -4.9f, 152.7f, -6.4f, 153.5f, -7.7f, 154.5f, -9.3f, 155.1f, -11, 155.2f, -12.6f, 155.3f, -13.3f, 153.8f, -13.6f, 152.2f, -13.8f, 150.5f, -13.3f, 149.1f, -11.8f, 148.4f, -10.1f, 148.7f, -8.5f, 149.2f, -6.8f, 149.2f, -5.3f, 150, -4.2f, 151.2f },
        };

        /// <summary>Встают в самый конец списка врагов, когда на карте уже всё расставлено: номера в сохранениях не сдвигаются.</summary>
        void Roamers()
        {
            var def = Content.Enemy("courser");
            foreach (var t in Tracks)
            {
                var round = new V2[t.Length / 2];
                for (int i = 0; i < round.Length; i++) round[i] = new V2(t[i * 2], t[i * 2 + 1]);
                Spawns.Add(new SpawnDef { Def = def, Pos = round[0], Round = round });
            }
        }
    }

    public partial class World
    {
        /// <summary>Откуда всадник сорвался в погоню. Остальные враги возвращаются к своему дому.</summary>
        static V2 Post(Enemy e) { return e.Round != null ? e.Post : e.Home; }

        /// <summary>Точка круга: целая часть — номер, дробная — путь до следующей. Углы сглажены.</summary>
        static V2 Along(V2[] round, float at)
        {
            int n = round.Length, i = (int)Math.Floor(at);
            float t = at - i, t2 = t * t, t3 = t2 * t;
            V2 a = round[(i - 1 + n * 2) % n], b = round[(i + n) % n], c = round[(i + 1) % n], d = round[(i + 2) % n];
            return b * (1.5f * t3 - 2.5f * t2 + 1) + c * (-1.5f * t3 + 2 * t2 + 0.5f * t) + a * (-0.5f * t3 + t2 - 0.5f * t) + d * (0.5f * t3 - 0.5f * t2);
        }

        static float Nearest(V2[] round, V2 to)
        {
            int best = 0;
            for (int i = 1; i < round.Length; i++) if (V2.Dist(round[i], to) < V2.Dist(round[best], to)) best = i;
            return best;
        }

        /// <summary>Скачет по своему кругу. Время от времени осаживает гиену и глядит по сторонам.</summary>
        void Roam(Enemy e, float dt)
        {
            e.Post = e.Pos;
            e.WanderIn -= dt;
            if (e.WanderIn <= 0) e.WanderIn = Content.RoamEvery * (0.7f + (float)rng.NextDouble() * 0.6f);
            if (e.WanderIn < Content.RoamHalt && e.SinceHurt > 3) return;
            if (V2.Dist(Along(e.Round, e.Lap), e.Pos) > Content.RoamAhead * 1.6f) e.Lap = Nearest(e.Round, e.Pos); // вернулся из погони
            for (int i = 0; i < 12 && V2.Dist(Along(e.Round, e.Lap), e.Pos) < Content.RoamAhead; i++) e.Lap = (e.Lap + 0.1f) % e.Round.Length;
            Walk(e, Past(e, Along(e.Round, e.Lap)), e.Def.Speed * Content.RoamPace, dt);
            if (e.Lost < 1.5f) return;
            // Застрял: пробует следующую точку, а если отряд не видит, переносится на неё
            e.Lap = (float)Math.Floor(e.Lap + 1) % e.Round.Length;
            if (V2.Dist(e.Pos, Pos) > 14) e.Pos = e.Round[(int)e.Lap];
            e.Lost = 0;
        }

        /// <summary>Куда править, чтобы не проскакать сквозь того, кто стоит на дороге. Мирные звери и сами отходят в сторону.</summary>
        V2 Past(Enemy e, V2 to)
        {
            V2 way = (to - e.Pos).Norm, side = new V2(-way.y, way.x);
            float far = V2.Dist(to, e.Pos), turn = 0;
            foreach (var o in Enemies)
            {
                if (o == e || !o.Alive) continue;
                V2 off = o.Pos - e.Pos;
                if (off.SqrLen > Content.RoamHeard * Content.RoamHeard) continue;
                float room = e.Def.Radius + o.Def.Radius + Content.RoamRoom;
                float ahead = off.x * way.x + off.y * way.y, across = off.x * side.x + off.y * side.y;
                if (ahead < -0.3f || Math.Abs(across) > room) continue;
                float hand = across > 0 ? 1 : -1;
                if (!o.Angry && !o.Def.Static && !o.Def.Rooted && o.Round == null)
                {
                    V2 clear = o.Pos + side * (hand * (room - Math.Abs(across) + 0.2f));
                    if (V2.Dist(clear, o.Home) < 2.8f) { o.WanderTo = clear; o.WanderIn = Math.Max(o.WanderIn, 3); }
                }
                if (ahead > far * 1.5f) continue;
                float aside = -hand * (room - Math.Abs(across)) * far / Math.Max(ahead, 0.6f);
                if (Math.Abs(aside) > Math.Abs(turn)) turn = aside;
            }
            return to + side * Math.Max(-far * 1.6f, Math.Min(far * 1.6f, turn));
        }

        /// <summary>Ударил столько раз, сколько хотел: отскакивает. Сторону выбирает ту, куда уже смотрит.</summary>
        void Veer(Enemy e)
        {
            if (e.Round == null || ++e.Moves % Content.WheelAfter != 0) return;
            V2 off = e.Pos - Pos;
            e.Wheel = Content.WheelTime;
            e.Side = off.x * e.Dir.y - off.y * e.Dir.x >= 0 ? 1 : -1;
            Emit(new GameEvent { Type = Ev.Wheel, Enemy = e, From = e.Pos });
        }

        /// <summary>
        /// Скачет вокруг отряда, чтобы налететь с другой стороны. Если между ним и отрядом камень, не топчется перед ним,
        /// а объезжает: сперва с одного бока, потом с другого.
        /// </summary>
        bool Wheels(Enemy e, float dt)
        {
            if (e.Round == null) return false;
            if (e.Wheel <= 0)
            {
                if (e.Close || e.Lost < 0.35f) return false;
                e.Wheel = Content.WheelTime * 0.5f;
                e.Lost = 0;
            }
            e.Wheel -= dt;
            e.Close = false;
            V2 off = e.Pos - Pos;
            V2 to = Pos + Turn(off.Len < 0.1f ? new V2(0, 1) : off.Norm, e.Side * 0.8f) * Content.WheelFar;
            Walk(e, to, e.Def.Speed * Content.WheelPace, dt);
            if (e.Lost > 0.3f) { e.Side = -e.Side; e.Lost = 0; }
            return true;
        }
    }
}
