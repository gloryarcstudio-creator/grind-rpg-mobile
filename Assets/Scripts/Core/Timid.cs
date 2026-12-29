using System;

namespace Ember.Core
{
    public partial class Enemy
    {
        /// <summary>Сколько секунд ещё мирный зверь не спускает глаз с отряда: не пасётся и готов сорваться с места.</summary>
        public float Scared;
        /// <summary>Сколько секунд ещё бежит с перепугу (0 — стоит).</summary>
        public float Dash;
        internal float Nerve, Herd;
        internal V2 DashTo;
        /// <summary>Успокоился сразу: пал, вернулся или остался далеко.</summary>
        internal void Calm() { Scared = Dash = Nerve = Herd = 0; }
    }

    /// <summary>Почему мирный зверь сорвался с места: ударили, испугался за соседа или всё ещё бегает от отряда.</summary>
    public enum Fright { Struck, Herd, Chased }

    /// <summary>
    /// Мирные звери. Дать сдачи им нечем, но и столбом под ударами они не стоят: раненый мечется вокруг отряда, не уходя
    /// из-под удара, а стадо шарахается от чужой беды, оглядывается и потом возвращается к траве.
    /// </summary>
    public partial class World
    {
        /// <summary>За сколько метров стадо пугается чужой беды и как далеко от дома убегает.</summary>
        const float HerdEars = 4.6f, HerdStray = 3.4f;
        /// <summary>Сколько секунд смотрит на отряд после испуга и с какого расстояния просто настораживается.</summary>
        const float Watches = 4f, Notices = 2.8f;

        public static bool Shy(EnemyDef d) { return d.Damage <= 0 && !d.Static && !d.Rooted && !d.Boss && d.Hero == null; }
        /// <summary>С какой скоростью он бежит с перепугу.</summary>
        public static float DashSpeed(Enemy e) { return Math.Max(3.6f, e.Def.Speed * 1.9f); }

        /// <summary>Зверя ударили или убили. first — первый удар за эту встречу: его пугается и стадо.</summary>
        void Frighten(Enemy e, bool first)
        {
            if (e.Tower || e.Raid) return;
            if (e.Alive && Shy(e.Def))
            {
                e.Scared = Watches;
                if (e.Dash <= 0 && e.Nerve <= 0) Bolt(e, Fright.Struck);
            }
            if (!first || e.Def.Static) return;
            foreach (var o in Enemies)
            {
                if (o == e || !o.Alive || !Shy(o.Def) || o.Dash > 0 || o.Herd > 0 || Closed(o) || V2.Dist(o.Pos, e.Pos) > HerdEars) continue;
                o.Herd = 7;
                o.Scared = Watches;
                Bolt(o, Fright.Herd);
            }
        }

        static readonly float[] Arcs = { 1f, -1f, 0.6f, -0.6f }, Flights = { 0f, 0.5f, -0.5f, 1f, -1f, 1.6f, -1.6f };

        /// <summary>Срывается с места. Раненый бежит по дуге вокруг отряда, остальные прочь от него; в стену и в толпу не бежит никто.</summary>
        void Bolt(Enemy e, Fright why)
        {
            bool hurt = why != Fright.Herd;
            V2 off = e.Pos - Pos, dir = off.Len > 0.05f ? off.Norm : new V2(0, 1);
            float step = (hurt ? 1.6f : 1.2f) + (float)rng.NextDouble() * 0.9f, far = off.Len, least = 1e9f;
            if (hurt)
            {
                float reach = (RangeOf(Party[0]) + e.Def.Radius) * 0.9f;
                far = Math.Min(Math.Max(far + 0.2f, e.Def.Radius + 0.9f), Math.Max(reach, Math.Min(far, 4.6f)));
            }
            V2 best = e.Pos;
            foreach (float k in hurt ? Arcs : Flights)
            {
                V2 at = hurt ? Pos + Turn(dir, k * Math.Min(1.5f, step / far)) * far : e.Pos + Turn(dir, k) * step;
                float score = V2.Dist(Around(Map.Resolve(at, e.Def.Radius, OpenGates, Vip), e.Def.Radius), at) * 5 + Math.Max(0, V2.Dist(at, e.Home) - HerdStray) * 1.5f + (float)rng.NextDouble() * 0.5f;
                foreach (var u in Party) score += Math.Max(0, 1.1f - V2.Dist(u.Pos, at)) * 1.5f;
                if (score < least) { least = score; best = at; }
            }
            if (least > 5) return; // загнан в угол: остаётся на месте и только смотрит
            e.DashTo = best;
            e.Dash = Math.Min(0.9f, V2.Dist(e.Pos, best) / DashSpeed(e) + 0.12f);
            Emit(new GameEvent { Type = Ev.Startled, Enemy = e, From = e.Pos, To = best, Unit = (int)why });
        }

        /// <summary>Напуганный зверь бежит или не спускает глаз с отряда. false — спокоен и занят своим делом.</summary>
        bool Startled(Enemy e, float dt, float dist)
        {
            e.Nerve -= dt;
            e.Herd -= dt;
            if (e.Dash > 0)
            {
                e.Dash -= dt;
                Walk(e, e.DashTo, DashSpeed(e), dt);
                if (e.Dash > 0 && e.Lost < 0.2f && V2.Dist(e.Pos, e.DashTo) > 0.15f) return true;
                e.Dash = e.Lost = 0;
                e.Nerve = 0.25f + (float)rng.NextDouble() * 0.45f; // оглянулся и снова бежать
                return true;
            }
            if (Dead) e.Scared = 0;
            else if (dist < Notices && !AtFire) e.Scared = Math.Max(e.Scared, 0.7f);
            if (e.Scared <= 0) return false;
            e.Scared -= dt;
            if (e.SinceHurt < 1.6f && e.Nerve <= 0 && dist < 4)
            {
                Bolt(e, Fright.Chased);
                if (e.Dash <= 0) e.Nerve = 0.6f; // некуда
                return true;
            }
            if (dist > 0.1f) e.Dir = (Pos - e.Pos).Norm;
            if (e.Scared <= 0) { e.WanderTo = e.Home; e.WanderIn = 3; } // отлегло: назад, к траве
            return true;
        }
    }
}
