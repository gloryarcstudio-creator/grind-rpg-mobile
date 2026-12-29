using UnityEngine;
using Ember.Core;

namespace Ember.Game
{
    /// <summary>
    /// Шаг по настоящей скорости. Ноги знают не то, с какой скоростью герой должен идти, а то, сколько он прошёл на самом деле:
    /// медленно подходит — шагает, догоняет — бежит, упёрся — стоит. Поэтому стопы не скользят по земле, а короткая заминка
    /// не сбивает бег в стойку и обратно.
    /// </summary>
    public partial class Actor
    {
        V2 stepAt, stoodAt;
        /// <summary>Сглаженная настоящая скорость, метров в секунду.</summary>
        float pace;
        /// <summary>Сколько секунд он уже идёт этим шагом: чаще трёх раз в секунду шаг на бег и обратно не меняется.</summary>
        float strode;
        /// <summary>Сколько секунд ему уже подошёл бы другой шаг.</summary>
        float wavers;
        bool treads, runs;

        /// <summary>Идёт ли он сейчас. moving — собирается идти, speed — его обычная скорость.</summary>
        bool Treads(float dt, V2 pos, bool moving, float speed)
        {
            if (dt <= 0) return treads;
            float v = V2.Dist(pos, stepAt) / dt;
            stepAt = pos;
            if (v > 26) { stoodAt = pos; return treads; } // его переставили, а не он прошёл
            // Сам решил встать и встал — ноги не доигрывают бег на месте
            pace = Mathf.Lerp(pace, v, 1 - Mathf.Exp(-dt * (!moving && v < 0.2f ? 30 : 13)));
            strode += dt;
            if (treads)
            {
                if (pace < (moving ? 0.2f : 0.3f)) { treads = false; stoodAt = pos; }
            }
            // Сдвинулся на ладонь — ещё не шаг. Прыжок и бросок тоже не шаг: ноги бегут, когда он идёт сам или его теснят свои
            else if (V2.Dist(pos, stoodAt) > 0.12f && (moving ? pace > 0.35f : pace > 0.7f && pace < Mathf.Max(speed, 1) * 1.5f))
            {
                treads = true;
                // С места сразу тот шаг, которым он собирается идти
                runs = Trots(moving ? Mathf.Max(pace, speed) : pace, 1);
                strode = 0;
            }
            else if (!moving) stoodAt = V2.Dist(pos, stoodAt) > 0.12f ? pos : stoodAt;
            // Перед самой остановкой на шаг не переходит, а сразу встаёт
            wavers = treads && Trots(pace, runs ? 0.85f : 1.1f) != runs ? wavers + dt : 0;
            if (wavers > 0.16f && strode > 0.35f) { runs = !runs; strode = 0; wavers = 0; }
            return treads;
        }

        /// <summary>Пора ли бежать: граница посередине между шагом и бегом, во сколько раз один быстрее другого. Иначе короткие лапы мельтешили бы на шаге.</summary>
        bool Trots(float speed, float edge) { return speed / Mathf.Max(0.1f, size * model.RootScale) > Mathf.Sqrt(Mathf.Max(walk.Stride, 0.05f) * Mathf.Max(run.Stride, 0.05f)) * edge; }
    }
}
