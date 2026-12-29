using UnityEngine;
using Ember.Core;

namespace Ember.Game
{
    /// <summary>
    /// Вес тела на бегу. С места боец бросается вперёд всем корпусом, останавливаясь — упирается и отклоняется назад,
    /// а при резком развороте тормозит на согнутых ногах, и из-под подошв летит земля. Гнутся те же пружины, что от ударов, см. Recoil.cs.
    /// </summary>
    public partial class Actor
    {
        /// <summary>Поворот круче этого, в градусах, — уже не дуга, а разворот. Чаще, чем раз в Breather секунд, тело не дёргается.</summary>
        const float Sharp = 75, Breather = 0.3f;
        /// <summary>Куда бежал до сих пор, в градусах, и сколько ещё нельзя дёргаться.</summary>
        float headed, settled;
        bool onRun, halts;

        /// <summary>Больше нуля один раз, когда боец затормозил юзом: в этот миг из-под ног летит земля. Единица — развернулся на полном бегу.</summary>
        public float Skidded;
        /// <summary>Куда его ещё несёт.</summary>
        public V2 Drift;

        void Skid(float how)
        {
            Skidded = how;
            Drift = new V2(Mathf.Sin(headed * Mathf.Deg2Rad), Mathf.Cos(headed * Mathf.Deg2Rad));
        }

        /// <summary>wants — собирается бежать, going — бежит на самом деле.</summary>
        void Weigh(float dt, bool wants, bool going)
        {
            Skidded = 0;
            settled -= dt;
            if (dt <= 0) return;
            if (dying || Frozen || Soars) { onRun = going; halts = false; headed = turn; return; }
            float force = runs ? 1 : 0.35f, off = Mathf.DeltaAngle(headed, turn);
            if (going && !onRun) { Bow(turn, 17 * force, 9 * force, 7 * force); halts = false; headed = turn; }
            else if (going && !wants && !halts && pace > 1)
            {
                halts = true;
                Bow(headed, -23 * force, 34 * force, 20 * force);
                if (runs && settled <= 0) Skid(0.62f);
            }
            else if (going && wants)
            {
                halts = false;
                if (settled <= 0 && Mathf.Abs(off) > Sharp)
                {
                    // Ноги ещё едут в прежнюю сторону, а корпус уже падает в новую
                    Bow(turn, 30 * force, 40 * force, 30 * force);
                    if (runs) Skid(1);
                    settled = Breather;
                    headed = turn;
                }
                else headed += off * (1 - Mathf.Exp(-dt * 9));
            }
            onRun = going;
        }

        /// <summary>Корпус клонится в сторону way на back градусов, колени сгибаются на down, руки разлетаются на arms.</summary>
        void Bow(float way, float back, float down, float arms)
        {
            // Великан тяжёл: его клонит слабее
            float give = Mathf.Clamp(Mathf.Pow(1.75f / Mathf.Max(0.9f, Tall), 1.2f), 0.2f, 1.1f), a = (way - facing) * Mathf.Deg2Rad;
            swaySpeed = Shove(swaySpeed, new Vector3(Mathf.Cos(a) * back, 0, -Mathf.Sin(a) * back) * give);
            sinkSpeed = Mathf.Max(sinkSpeed, down * give * (SwayRate / SwayPeak));
            flingSpeed = Mathf.Max(flingSpeed, arms * give * (SwayRate / SwayPeak));
            swaying = true;
        }
    }
}
