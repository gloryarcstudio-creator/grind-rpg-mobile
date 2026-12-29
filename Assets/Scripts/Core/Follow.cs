using System;

namespace Ember.Core
{
    /// <summary>Дорога отставшего: куда он сейчас бежит, когда пора выбрать точку снова и давно ли он застрял.</summary>
    class Trek
    {
        public V2 Way;
        /// <summary>Откуда он не может сдвинуться и сколько секунд топчется на этом месте.</summary>
        public V2 At;
        public float In, Stuck;
        public bool Blocked;

        public void Reset() { In = 0; Stuck = 0; Blocked = false; }
    }

    /// <summary>
    /// Товарищи держатся вместе. Пока место рядом, боец идёт к нему прямо. Отстал или упёрся в стену, тогда бежит быстрее и
    /// по следу ведущего: выбирает самую свежую точку следа, до которой можно дойти прямо. Поэтому никто не остаётся за частоколом.
    /// </summary>
    public partial class World
    {
        /// <summary>Сколько раз отставшего пришлось переставить к отряду. Нужно проверкам.</summary>
        public int Hops;
        /// <summary>С какого расстояния боец считается отставшим и с какого бежит со всех ног.</summary>
        const float Astray = 2.2f, Behindhand = 3.6f;
        /// <summary>Сколько секунд он ищет дорогу сам, прежде чем окажется рядом с отрядом.</summary>
        const float LostFor = 2.5f;

        /// <summary>Куда идти сейчас, чтобы попасть в goal. first — с какой точки следа начинать, haste — во сколько раз прибавить шагу.</summary>
        V2 Toward(Trek trek, V2 from, V2 goal, int first, float dt, out float haste)
        {
            float far = V2.Dist(goal, from);
            haste = far > Behindhand ? 1.6f : 1.25f;
            if (far < 0.6f) { trek.Reset(); return goal; }
            if (V2.Dist(from, trek.At) > 0.8f) { trek.At = from; trek.Stuck = 0; }
            trek.Stuck += dt;
            if (far < Astray && trek.Stuck < 0.3f) return goal; // рядом: просто идёт
            trek.In -= dt;
            if (trek.In > 0 && V2.Dist(trek.Way, from) > 0.3f) return trek.Way;
            trek.In = 0.25f;
            trek.Way = goal;
            trek.Blocked = !Passable(from, goal);
            if (!trek.Blocked) return goal;
            int near = 0;
            for (int k = Math.Min(first, trail.Count - 1); k < trail.Count; k++)
            {
                if (V2.Dist(trail[k], from) < V2.Dist(trail[near], from)) near = k;
                if (V2.Dist(trail[k], from) > 9 || !Passable(from, trail[k])) continue;
                return trek.Way = trail[k];
            }
            // Забился в закуток, откуда след не виден: сначала выбирается из него
            int best = trail.Count;
            trek.Way = trail[near];
            for (int i = 0; i < 24; i++)
            {
                V2 aside = from + Turn(new V2(0, 1), i * 0.5236f) * (i < 12 ? 0.9f : 1.8f);
                if (!Passable(from, aside) || !Stands(aside)) continue;
                for (int k = Math.Min(first, trail.Count - 1); k < best; k += 2)
                    if (V2.Dist(trail[k], aside) < 9 && Passable(aside, trail[k])) { best = k; trek.Way = aside; break; }
            }
            return trek.Way;
        }

        /// <summary>Место рядом со следом. Если между ним и следом стена, перила или скала, боец идёт прямо по следу.</summary>
        V2 Nook(V2 track, V2 at) { return Passable(track, at) && Stands(at) ? at : track; }

        bool Stands(V2 p) { return V2.Dist(Around(Map.Resolve(p, 0.25f, OpenGates, Vip), 0.25f), p) < 0.08f; }

        /// <summary>Совсем потерялся: далеко или давно топчется за стеной. Тогда он уже рядом, на следе ведущего.</summary>
        bool Astrayed(Trek trek, V2 at)
        {
            float far = V2.Dist(at, Pos);
            if (far < 12 && !(far > Behindhand && trek.Blocked && trek.Stuck > LostFor)) return false;
            trek.Reset();
            Hops++;
            return true;
        }

        /// <summary>Можно ли дойти прямо, не упёршись в стену, скалу, дерево для рубки или закрытые ворота.</summary>
        bool Passable(V2 a, V2 b)
        {
            int n = (int)(V2.Dist(a, b) / 0.4f) + 1;
            for (int i = 1; i < n; i++)
            {
                V2 p = a + (b - a) * (i / (float)n);
                if (!Stands(p)) return false;
            }
            return true;
        }
    }
}
