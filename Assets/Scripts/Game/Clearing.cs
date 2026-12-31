using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Где поставить низкую камеру и отряд, чтобы дома, стога, камни и враги никого не закрыли. Этим пользуются сцены победы
    /// над боссом и облика исполина: бой мог закончиться и посреди деревни, и у самой стены.
    /// </summary>
    public partial class GameRoot
    {
        /// <summary>Откуда исполина не заслонят враги, камни и дома. sign — какую сторону пробовать первой.</summary>
        float OpenSide(V2 at, float sign)
        {
            float best = 13 * sign, least = 99;
            Gather(at, 0);
            for (int i = 0; i < 24; i++)
            {
                float s = (13 + i / 2 * 9) * (i % 2 == 0 ? sign : -sign), crowd = Mathf.Abs(s) * 0.012f; // при равных прямой взгляд лучше бокового
                crowd += Crowd(at, s, 0, least - crowd);
                if (crowd < least) { least = crowd; best = s; }
            }
            return best;
        }

        /// <summary>Что стоит рядом с местом, которое сейчас примеряют: предметы, звери и ворота.</summary>
        readonly List<Prop> around = new List<Prop>();
        readonly List<Enemy> beasts = new List<Enemy>();
        readonly List<GateDef> doors = new List<GateDef>();

        /// <summary>
        /// Собирает всё, что может попасть в кадр, если место сдвинется не дальше чем на step метров. Дальше луча камеры
        /// (13 метров) никто не мешает, поэтому примерка не перебирает весь мир: иначе кадр, в котором пал босс, застревал.
        /// </summary>
        void Gather(V2 at, float step)
        {
            around.Clear();
            beasts.Clear();
            doors.Clear();
            foreach (var p in world.Map.Props) if (V2.Dist(Map.Closest(p, at), at) < 16 + step) around.Add(p);
            foreach (var e in world.Enemies) if (e.Alive && !e.Under && V2.Dist(e.Pos, at) < 16 + step + e.Def.Radius) beasts.Add(e);
            foreach (var g in world.Map.Gates) if (V2.Dist(g.Mid, at) <= 16 + step) doors.Add(g);
        }

        /// <summary>
        /// Сколько всего стоит между местом at и камерой, которая смотрит на него с поворотом side. Перед этим нужен Gather.
        /// spare — на сколько метров луч шире обычного. Как только набралось limit, считать дальше незачем: место хуже найденного.
        /// </summary>
        float Crowd(V2 at, float side, float spare, float limit)
        {
            float a = side * Mathf.Deg2Rad, crowd = 0;
            V2 to = new V2(-Mathf.Sin(a), -Mathf.Cos(a)); // от исполина к камере
            foreach (var g in doors)
            {
                if (V2.Dist(g.Mid, at) > 16) continue;
                float most = 0;
                for (int i = 0; i <= 6; i++) most = Mathf.Max(most, Blocks(g.A + (g.B - g.A) * (i / 6f) - at, to, GateBody + spare));
                crowd += most * 6; // створки и перекладина не растворяются
            }
            if (V2.Dist(at, world.Map.Altar) < 12) crowd += Blocks(world.Map.Altar + new V2(0, 3.4f) - at, to, 1.4f) * 6;
            foreach (var p in around)
            {
                if (crowd >= limit) return crowd;
                crowd += Hides(p, at, to, spare);
            }
            foreach (var e in beasts) crowd += Blocks(e.Pos - at, to, e.Def.Radius + spare) * (e.Def.Boss ? 4 : 1);
            return crowd;
        }

        /// <summary>Сколько предмет портит кадр: кроны растворяются, а камни и дома нет.</summary>
        static float Hides(Prop p, V2 at, V2 to, float spare)
        {
            switch (p.Kind)
            {
                case PropKind.Bush: case PropKind.Stump: case PropKind.Lava: case PropKind.Pond: case PropKind.Oasis: case PropKind.Folk: case PropKind.Bridge: return 0;
            }
            V2 way = p.B - p.A;
            float along = way.Len;
            if (V2.Dist((p.A + p.B) * 0.5f, at) > 14 + along * 0.5f) return 0;
            int parts = 1 + Mathf.CeilToInt(along);
            float most = 0, girth = Girth(p) + spare;
            for (int i = 0; i <= parts; i++) most = Mathf.Max(most, Blocks(p.A + way * (i / (float)parts) - at, to, girth));
            return most * (p.Kind == PropKind.Tree || p.Kind == PropKind.Pine || p.Kind == PropKind.SnowPine || p.Kind == PropKind.Palm ? 3 : 4);
        }

        /// <summary>Насколько предмет влез в луч от камеры к исполину, 0…1. Камера чуть обходит исполина, поэтому у неё луч шире.</summary>
        static float Blocks(V2 off, V2 to, float girth)
        {
            float ahead = off.x * to.x + off.y * to.y, aside = Mathf.Abs(off.x * to.y - off.y * to.x);
            return ahead < 0.4f || ahead > 13 ? 0 : Mathf.Clamp01((Mathf.Lerp(1.4f, 2.1f, ahead / 12) + girth - aside) / 0.9f);
        }

        /// <summary>Сколько места предмет занимает на самом деле: крыша шире стен.</summary>
        static float Girth(Prop p)
        {
            return p.R + (p.Kind == PropKind.Wayside || p.Kind == PropKind.Nomad || p.Kind == PropKind.Tent || p.Kind == PropKind.Shack ? 0.7f : 0);
        }

        /// <summary>Сколько метров вокруг середины занимает отряд, построенный лицом к камере.</summary>
        const float Muster = 1.7f;
        const int Rings = 6, Rays = 14;

        /// <summary>
        /// Свободное место для строя победы не дальше четырёх метров от want и сторона, с которой на него смотрит камера.
        /// Чем дальше место, тем хуже: бойцы туда бегут на глазах у игрока.
        /// </summary>
        V2 OpenSpot(V2 want, float sign, out float yaw)
        {
            float room = Muster + 0.6f * giant.Grown, least = float.MaxValue;
            Gather(want, Rings * 0.7f);
            V2 best = want;
            yaw = 13 * sign;
            for (int i = 0; i <= Rings * Rays; i++)
            {
                // Сначала само место, потом круги всё шире
                float far = i == 0 ? 0 : (1 + (i - 1) / Rays) * 0.7f, a = i * Mathf.PI * 2 / Rays;
                V2 at = want + new V2(Mathf.Sin(a), Mathf.Cos(a)) * far;
                float cost = far * 0.12f;
                if (cost >= least || !Map.Inside(at)) continue;
                cost += Cramped(at, room);
                for (int k = 0; k < 24 && cost < least; k++)
                {
                    float s = (13 + k / 2 * 9) * (k % 2 == 0 ? sign : -sign), all = cost + Mathf.Abs(s) * 0.012f;
                    if (all < least) all += Crowd(at, s, 0.25f, least - all);
                    if (all >= least) continue;
                    least = all;
                    best = at;
                    yaw = s;
                }
            }
            return best;
        }

        /// <summary>Ворота с распахнутой створкой и столбами занимают столько в обе стороны от своей линии.</summary>
        const float GateBody = 0.9f;

        /// <summary>Насколько отряду тесно на месте at и чисто ли до него добежать, 0 — стоит свободно.</summary>
        float Cramped(V2 at, float room)
        {
            float cost = Mathf.Clamp01(1.6f - V2.Dist(at, winFell)); // не на том, что осталось от босса
            foreach (var hearth in world.Map.Hearths) cost += Mathf.Clamp01((room + 1 - V2.Dist(hearth.Pos, at)) / 0.6f) * 8;
            // Под перекладиной ворот трофей режется пополам, а створка встаёт прямо перед отрядом
            foreach (var g in world.Map.Gates) cost += Mathf.Clamp01((GateBody + room - V2.Dist(Map.OnSegment(g.A, g.B, at), at)) / 0.6f) * 8;
            V2 way = at - world.Pos;
            foreach (var p in around)
            {
                bool low = p.Kind == PropKind.Bush || p.Kind == PropKind.Stump, wall = p.B.x != p.A.x || p.B.y != p.A.y;
                float gap = V2.Dist(Map.Closest(p, at), at) - Girth(p) - room;
                if (gap < 0) cost += Mathf.Clamp01(-gap / 0.6f) * (low ? 1.2f : 6);
                if (low || gap > way.Len) continue;
                for (float t = 0.2f; t < 1; t += 0.2f)
                {
                    V2 step = world.Pos + way * t;
                    if (V2.Dist(Map.Closest(p, step), step) > p.R + 0.1f) continue;
                    cost += wall ? 8 : 1.5f; // сквозь стену не бегают, а камень можно и обогнуть
                    break;
                }
            }
            return cost;
        }

        /// <summary>
        /// С какой стороны смотреть на павшего босса: за спиной отряда, но сбоку, чтобы вожак его не закрывал, а голова павшего легла к камере.
        /// was — куда босс смотрел в миг удара, lies — куда он повернётся, падая: чем меньше ему крутиться, тем лучше.
        /// </summary>
        float FallSide(V2 fell, float behind, float squad, Body body, float was, out float lies)
        {
            Vector4 rest = Rest(body);
            float wide = rest.z;
            lies = was;
            Gather(fell, 0);
            float best = behind, least = float.MaxValue;
            for (int i = 0; i < 10; i++)
            {
                // Сторону, откуда потом видно отряд, пробуем первой: камере меньше поворачиваться
                float turn = WinAside + i / 2 * 14, s = behind + (i % 2 == 0 == squad >= behind ? turn : -turn), cost = i / 2 * 0.25f + i % 2 * 0.3f;
                float one = Mathf.DeltaAngle(was, s + 180 + rest.x), two = rest.y > 0 ? Mathf.DeltaAngle(was, s + 180 - rest.x) : one;
                // Отряд отходит к своему краю кадра: голове лучше лечь к другому
                float a = s * Mathf.Deg2Rad, lean = rest.x < 90 ? -1 : 1;
                bool right = (world.Pos.x - fell.x) * Mathf.Cos(a) - (world.Pos.y - fell.y) * Mathf.Sin(a) > 0;
                float first = Mathf.Abs(one) / 90 + (lean > 0 == right ? 0.6f : 0), second = Mathf.Abs(two) / 90 + (lean < 0 == right ? 0.6f : 0);
                float spin = first <= second || rest.y <= 0 ? one : two;
                cost += Mathf.Min(first, rest.y > 0 ? second : first);
                cost += Crowd(fell, s, Mathf.Max(0, wide * 0.5f - 1.6f), least - cost);
                if (cost < least) { least = cost; best = s; lies = was + spin; }
            }
            return best;
        }
    }
}
