using System;

namespace Ember.Core
{
    /// <summary>
    /// Привал: пока вожак стоит у зажжённого очага, остальные расходятся вокруг огня, каждый на свою подстилку, а не толпятся у него за спиной.
    /// Сам вожак остаётся там, где его поставил игрок. Стоит ему пойти или врагу подойти, и отряд снова собирается.
    /// Первым на привале никто не нападает: с подстилки стрелок достал бы врага, которого от вожака не видно.
    /// </summary>
    public partial class World
    {
        /// <summary>Через сколько секунд покоя отряд расходится, сколько места нужно вожаку и жителю, с какой доли обычного шага идут к огню, с какого расстояния в кадре двое не закрывают друг друга.</summary>
        const float CampAfter = 0.9f, SeatRoom = 0.95f, FolkRoom = 0.85f, Stroll = 0.62f, Clear = 1.15f;
        /// <summary>Огонь обходят по кругу такого радиуса, такими шагами в радианах.</summary>
        const float RingStep = 0.7f;
        static readonly float[] rings = { 2.35f, 1.9f }; // второй круг, если на первом стоит житель
        /// <summary>Где садятся прямо на землю, если вожак встал на подстилки и на всех их не хватает.</summary>
        static readonly float[] spares = { -40, -76, -112 };
        float camped;
        int campAt = -1;
        readonly int[] seatOf = new int[8];
        readonly float[] turnOf = new float[8]; // по какому кругу идти к месту, знак говорит, в какую сторону

        /// <summary>Отряд на привале.</summary>
        public bool Camping { get { return camped > CampAfter; } }

        /// <summary>Место у огня: k — номер подстилки, после них идут места на земле.</summary>
        V2 Seat(int k)
        {
            double a = (k < seats.Length ? seats[k] : spares[k - seats.Length]) * Math.PI / 180;
            return Map.Resolve(Map.Hearths[LastHearth].Pos + new V2((float)Math.Cos(a) * FolkSide, (float)Math.Sin(a)) * SeatFar, 0.25f, OpenGates, Vip);
        }

        void Camp(float dt)
        {
            bool quiet = AtHearth >= 0 && Lit[AtHearth] && !Party[0].Moving && !InCombat && !IsTitan && !Dead && !Disturbed(Camping ? 4.5f : 6);
            if (!quiet || campAt != AtHearth) { camped = 0; campAt = AtHearth; return; }
            bool was = Camping;
            camped += dt;
            if (Camping && !was) Deal();
        }

        /// <summary>Рядом кто-то живой. Уже сидящих прохожий зверь поднимает, только если подойдёт ближе.</summary>
        bool Disturbed(float near)
        {
            foreach (var e in Enemies) if (e.Alive && !e.Def.Rooted && !Closed(e) && V2.Dist(e.Pos, Pos) - e.Def.Radius < near) return true;
            return false;
        }

        /// <summary>
        /// Раздаёт места: каждому ближнее из свободных, не под боком у вожака и не там, где стоит житель.
        /// Места, которые в кадре закрывают вожака или прячутся за ним, занимают последними.
        /// </summary>
        void Deal()
        {
            for (int i = 0; i < seatOf.Length; i++) seatOf[i] = -1;
            int taken = 0, all = seats.Length + spares.Length;
            for (int k = 0; k < all; k++)
            {
                V2 at = Seat(k);
                if (V2.Dist(at, Pos) < SeatRoom) taken |= 1 << k;
                for (int f = 0; f < Story.Folk.Length; f++) if (V2.Dist(Map.FolkAt(f), at) < FolkRoom) taken |= 1 << k;
            }
            for (int i = 1; i < Party.Count && i < seatOf.Length; i++)
            {
                float best = 100;
                for (int k = 0; k < all; k++)
                {
                    if ((taken & 1 << k) != 0) continue;
                    V2 at = Seat(k), off = at - Pos;
                    float turn;
                    float d = WayTo(Party[i].Pos, at, out turn) + (new V2(off.x, off.y * Deep).Len < Clear ? 20 : 0) + (k < seats.Length ? 0 : 40);
                    if (d < best) { best = d; seatOf[i] = k; turnOf[i] = turn; }
                }
                if (seatOf[i] < 0) continue;
                V2 mine = Seat(seatOf[i]);
                for (int k = 0; k < all; k++) if (k == seatOf[i] || k >= seats.Length && V2.Dist(Seat(k), mine) < SeatRoom) taken |= 1 << k;
            }
        }

        /// <summary>У i-го героя есть своё место у огня.</summary>
        bool CampPoint(int i, out V2 goal)
        {
            goal = Pos;
            if (!Camping || i >= seatOf.Length || seatOf[i] < 0) return false;
            goal = Seat(seatOf[i]);
            V2 at = Party[i].Pos;
            if (Passable(at, goal)) return true;
            if (turnOf[i] == 0) WayTo(at, goal, out turnOf[i]);
            if (turnOf[i] != 0) goal = Ring(Angle(at) + Math.Sign(turnOf[i]) * RingStep / 2, Math.Abs(turnOf[i]));
            return true;
        }

        float Angle(V2 p) { V2 off = p - Map.Hearths[LastHearth].Pos; return (float)Math.Atan2(off.y, off.x); }
        V2 Ring(float a, float far) { return Map.Hearths[LastHearth].Pos + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * far; }

        /// <summary>Длина пути к месту. Если на прямой огонь, обходит его: turn — по какому кругу и в какую сторону. 1000 — не дойти.</summary>
        float WayTo(V2 from, V2 to, out float turn)
        {
            turn = 0;
            if (Passable(from, to)) return V2.Dist(from, to);
            float best = 1000;
            foreach (float far in rings) for (int side = -1; side < 2; side += 2)
            {
                V2 at = from;
                float a = Angle(from), sum = 0;
                for (int n = 0; n < 8; n++)
                {
                    if (n > 0 && Passable(at, to)) { sum += V2.Dist(at, to); if (sum < best) { best = sum; turn = side * far; } break; }
                    V2 next = Ring(a += side * RingStep, far);
                    if (!Passable(at, next) || !Stands(next)) break;
                    sum += V2.Dist(at, next);
                    at = next;
                }
            }
            return best;
        }
    }
}
