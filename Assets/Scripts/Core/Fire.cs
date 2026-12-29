using System;
using System.Collections.Generic;

namespace Ember.Core
{
    public enum HazardShape { Circle, Lane, Ring }

    /// <summary>Опасное место на земле: круг, полоса или кольцо. Когда предупреждение кончится, по нему придётся удар.</summary>
    public class Hazard
    {
        public HazardShape Shape;
        /// <summary>Середина круга и кольца, начало полосы. To — конец полосы.</summary>
        public V2 Pos, To;
        /// <summary>Радиус, у полосы половина ширины. Inner — радиус безопасной середины кольца.</summary>
        public float Radius, Inner;
        /// <summary>Сколько секунд осталось до огня и сколько их было всего.</summary>
        public float Warn, Time;
        public float Damage;
        public DamageType Type = DamageType.Magic;
        /// <summary>Чей это удар. null — гейзер, он обжигает и врагов.</summary>
        public Enemy Owner;
        /// <summary>Какой приём босса это рисует, None — огонь.</summary>
        public BossMove Of;
        public HazardLook Look;
        /// <summary>Откуда брошен горшок.</summary>
        public V2 From;
        /// <summary>Только отметка: ранит не она, а сам босс, который здесь пробежит.</summary>
        public bool Mark;
        /// <summary>Отряд побывал под этим ударом, пока он готовился: если уйдёт, значит увернулся.</summary>
        internal bool Near;

        public bool Covers(V2 p)
        {
            if (Shape == HazardShape.Lane) return V2.Dist(Map.OnSegment(Pos, To, p), p) < Radius;
            float d = V2.Dist(Pos, p);
            return d < Radius && (Shape != HazardShape.Ring || d > Inner);
        }
    }

    /// <summary>Как выглядит опасный круг: огонь с неба или из-под земли, брошенный горшок, удар молота, могила, из которой встаёт мертвец, руки из-под земли, место, куда прыгает зверь, и огонь под павшим.</summary>
    public enum HazardLook { Fire, Pot, Quake, Grave, Hands, Leap, Flare }

    /// <summary>Огонь: дыхание и огненный дождь дракона, гейзеры горы, взрывы заклинаний и горение врагов.</summary>
    public partial class World
    {
        public readonly List<Hazard> Hazards = new List<Hazard>();
        float ventIn = 3;
        int lastVent = -1;

        // ---------- Дракон ----------
        /// <summary>Чередует удар по площади с дыханием, а раненый взлетает и поливает землю огнём. false — сейчас очередь обычного удара.</summary>
        bool FireMove(Enemy e)
        {
            int move = e.Moves++ % 4;
            if (move == 0 || move == 2) return false;
            e.Slam = e.Enraged ? Content.FurySlam : 6f;
            if (move == 3 && e.Def.Rain > 0 && e.Enraged)
            {
                e.Rain = Content.RainStep * e.Def.Rain + 1.4f;
                e.Drops = 0;
                e.FireIn = 0.9f; // сначала набирает высоту
                Emit(new GameEvent { Type = Ev.RainStart, Enemy = e, From = e.Pos, Value = e.Rain });
                return true;
            }
            e.Breath = Content.BreathWarn + Content.BreathTime;
            e.FireIn = 0;
            e.Aim = e.Dir = (Pos - e.Pos).Norm;
            Emit(new GameEvent { Type = Ev.BreathWarn, Enemy = e, From = e.Pos, To = Pos });
            return true;
        }

        /// <summary>Достаёт ли огонь этого врага до точки.</summary>
        public static bool InBreath(Enemy e, V2 p)
        {
            V2 to = p - e.Pos;
            float far = to.Len;
            if (far > e.Def.Breath + 0.3f) return false;
            return far < e.Def.Radius || V2.Dot(to, e.Aim) > far * (float)Math.Cos(Content.BreathHalf * Math.PI / 180);
        }

        void Breathe(Enemy e, float dt)
        {
            bool warned = e.Breath > Content.BreathTime;
            e.Breath -= dt;
            if (e.Breath <= 0) { e.Breath = 0; e.Cooldown = 0.9f; return; }
            if (e.Breath > Content.BreathTime) return;
            if (warned) Emit(new GameEvent { Type = Ev.Breath, Enemy = e, From = e.Pos, To = e.Pos + e.Aim * e.Def.Breath });
            e.FireIn -= dt;
            if (e.FireIn > 0) return;
            e.FireIn = Content.BreathEvery;
            if (InBreath(e, Pos)) HurtPlayer(e.Damage * Content.BreathShare, e, DamageType.Magic, true);
        }

        void Pour(Enemy e, float dt)
        {
            e.Dir = (Pos - e.Pos).Norm;
            e.Rain -= dt;
            if (e.Rain <= 0) { e.Rain = 0; e.Cooldown = 1f; return; }
            e.FireIn -= dt;
            if (e.FireIn > 0 || e.Drops >= e.Def.Rain) return;
            e.FireIn += Content.RainStep;
            // Каждый второй снаряд летит прямо в отряд, остальные рядом: стоять на месте нельзя, бежать наугад тоже
            V2 at = Pos;
            if (e.Drops++ % 2 == 0)
            {
                double a = rng.NextDouble() * Math.PI * 2, far = 2 + rng.NextDouble() * 3;
                at = Pos + new V2((float)(Math.Cos(a) * far), (float)(Math.Sin(a) * far));
            }
            AddHazard(at, Content.RainRadius, Content.RainWarn, e.Damage * Content.RainShare, e);
        }

        void AddHazard(V2 at, float radius, float warn, float damage, Enemy owner)
        {
            AddHazard(new Hazard { Pos = at, Radius = radius, Warn = warn, Damage = damage, Owner = owner });
        }

        void AddHazard(Hazard h)
        {
            h.Time = h.Warn;
            Hazards.Add(h);
            Emit(new GameEvent { Type = Ev.HazardWarn, Enemy = h.Owner, From = h.Pos, Value = h.Radius, Id = h.Look != HazardLook.Fire ? h.Look.ToString() : null });
        }

        void TickHazards(float dt)
        {
            for (int i = Hazards.Count - 1; i >= 0; i--)
            {
                Hazard h = Hazards[i];
                // Со смертью дракона дождь стихает, а приём, который сбили, никого не ранит
                if (h.Owner != null && h.Look != HazardLook.Flare && (!h.Owner.Alive || h.Of != BossMove.None && h.Owner.Act != h.Of || h.Look == HazardLook.Leap && h.Owner.Air <= 0)) { Hazards.RemoveAt(i); continue; }
                h.Warn -= dt;
                h.Near |= h.Covers(Pos);
                if (h.Warn > 0) continue;
                Hazards.RemoveAt(i);
                if (h.Mark) continue;
                Emit(new GameEvent { Type = Ev.HazardHit, Enemy = h.Owner, From = h.Pos, To = h.To, Value = h.Radius, Unit = (int)h.Shape, Id = h.Of != BossMove.None ? h.Of.ToString() : h.Look != HazardLook.Fire ? h.Look.ToString() : null });
                if (h.Of == BossMove.Brand) Venoms.Add(new Venom { Pos = h.Pos, Left = Content.BrandBurn, Life = Content.BrandBurn, Bite = 0.8f, Radius = Content.FlameRadius, Burns = true, Owner = h.Owner });
                if (h.Look == HazardLook.Pot) Venoms.Add(new Venom { Pos = h.Pos, Left = h.Owner.Def.Pots, Life = h.Owner.Def.Pots, Bite = 0.6f, Radius = Content.FlameRadius, Burns = true, Owner = h.Owner });
                if (h.Look == HazardLook.Flare) Spread(h);
                if (h.Owner == null)
                    foreach (var e in Enemies)
                        if (e.Alive && e.Angry && !e.Def.Boss && V2.Dist(e.Pos, h.Pos) < h.Radius + e.Def.Radius * 0.5f) Scorch(e, e.MaxHp * Content.VentShare);
                if (!Dead && h.Covers(Pos))
                {
                    if (h.Of == BossMove.Ring) Slowed = Content.ChillTime;
                    if (h.Look == HazardLook.Hands) Slowed = Content.GraspHold;
                    if (h.Owner != null && h.Owner.Def.Boss) blows++;
                    HurtPlayer(h.Damage, h.Owner, h.Type, true);
                }
                else if (h.Near && h.Owner != null && h.Owner.Def.Boss) Slipped(h.Owner);
                if (Hazards.Count == 0) return; // гибель отряда очищает список
            }
        }

        // ---------- Люди горы ----------
        /// <summary>Горшок летит туда, где отряд стоял в миг броска: кто не стоит на месте, тот цел.</summary>
        void Hurl(Enemy e)
        {
            AddHazard(new Hazard { Look = HazardLook.Pot, From = e.Pos, Pos = Pos, Radius = Content.PotRadius, Warn = Content.PotFlight, Damage = e.Damage, Type = e.Def.Hits, Owner = e });
        }

        /// <summary>Кузнец заносит молот над головой и бьёт в землю перед собой.</summary>
        void Quake(Enemy e)
        {
            e.Quaking = true;
            e.Windup = Content.QuakeWarn;
            AddHazard(new Hazard { Look = HazardLook.Quake, From = e.Pos, Pos = e.Pos + e.Dir * (e.Def.Radius + 0.9f), Radius = Content.QuakeRadius, Warn = Content.QuakeWarn, Damage = e.Damage * Content.QuakeShare, Type = e.Def.Hits, Owner = e });
        }

        // ---------- Гейзеры ----------
        /// <summary>Рядом с отрядом по очереди просыпаются гейзеры. Спокойный зверь успевает отойти, поэтому огонь задевает только тех, кто дерётся.</summary>
        void TickVents(float dt)
        {
            if (Dead || Map.ZoneOf(Pos) != 4) return;
            ventIn -= dt;
            if (ventIn > 0) return;
            ventIn = 1.2f;
            int best = -1;
            float near = 9;
            for (int i = 0; i < Map.Vents.Count; i++)
            {
                float d = V2.Dist(Map.Vents[i], Pos);
                if (i == lastVent) d += 6; // если рядом два, бьют по очереди
                if (d < near) { near = d; best = i; }
            }
            if (best < 0) return;
            lastVent = best;
            ventIn = Content.VentEvery * (0.45f + 0.2f * (float)rng.NextDouble());
            AddHazard(Map.Vents[best], Content.VentRadius, Content.VentWarn, Content.CircleDamage(Content.VentDamage * Pace.Fierce[4], 4, Circle), null);
        }

        // ---------- Горение и взрывы ----------
        /// <summary>Талант Золы и Клык Огнекрыла: удар оставляет огонь на враге. Сильный огонь не гасится слабым.</summary>
        void Ignite(Enemy e, float hit)
        {
            float share = TalentPower(Talent.Burn) + GearTraitPower(GearTrait.Blaze);
            if (share <= 0 || e.Def.Static || e.Hp <= 0) return;
            float bite = hit * share * Content.BurnEvery / Content.BurnTime;
            if (e.Burn <= 0) { e.BurnHit = 0; e.BurnIn = Content.BurnEvery; }
            e.BurnHit = Math.Max(e.BurnHit, bite);
            e.Burn = Content.BurnTime;
        }

        /// <summary>Огонь на враге. false — враг догорел.</summary>
        bool Smoulder(Enemy e, float dt)
        {
            e.Burn -= dt;
            e.BurnIn -= dt;
            if (e.BurnIn > 0) return true;
            e.BurnIn += Content.BurnEvery;
            Scorch(e, e.BurnHit);
            return e.Alive;
        }

        /// <summary>Урон огнём мимо брони и слабостей, без сильных ударов.</summary>
        void Scorch(Enemy e, float damage)
        {
            float d = Math.Max(1, (float)Math.Round(damage));
            e.Hp -= d;
            e.SinceHurt = 0;
            Emit(new GameEvent { Type = Ev.Burned, Enemy = e, Value = d, To = e.Pos });
            if (e.Hp <= 0) Kill(e);
        }

        void Explode(Shot s)
        {
            Emit(new GameEvent { Type = Ev.Blast, From = s.Target.Pos, Value = s.Blast });
            foreach (var e in Enemies) if (e != s.Target && e.Alive && V2.Dist(e.Pos, s.Target.Pos) < s.Blast + e.Def.Radius) Hurt(e, s.Damage, s.Type);
        }
    }
}
