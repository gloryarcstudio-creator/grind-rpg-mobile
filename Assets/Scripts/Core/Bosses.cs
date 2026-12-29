using System;

namespace Ember.Core
{
    /// <summary>Свой приём босса. Раненый босс приходит в ярость и чередует его с ударом по площади.</summary>
    public enum BossMove
    {
        None,
        /// <summary>Шатун: разбег по прямой. Если на пути дерево или камень, врезается и остаётся оглушённым.</summary>
        Rush,
        /// <summary>Голем: трещины веером, потом ещё раз между ними.</summary>
        Cracks,
        /// <summary>Хозяин Стужи: ледяное кольцо, безопасно только вплотную к нему, а следом лёд под ногами.</summary>
        Ring,
        /// <summary>Царь-скорпион: уходит под песок и бьёт снизу.</summary>
        Burrow,
        /// <summary>Некромант: исчезает, появляется поодаль и поднимает мертвецов вокруг отряда.</summary>
        Raise,
        /// <summary>Некромант: из-под земли дорожкой лезут руки.</summary>
        Grasp,
        /// <summary>Второй круг: осколки луны падают волнами вокруг отряда. Здесь и ниже см. Forms.cs.</summary>
        Shards,
        /// <summary>Третий круг: метка бежит за отрядом, замирает и вспыхивает.</summary>
        Brand,
        /// <summary>Четвёртый круг: лучи кружат вокруг босса.</summary>
        Beams
    }

    /// <summary>Бои с боссами: встреча, ярость и особые приёмы.</summary>
    public partial class World
    {
        /// <summary>Босс, с которым сейчас идёт бой, или null.</summary>
        public Enemy Duel { get; private set; }

        /// <summary>Сколько секунд отряд ещё скован холодом.</summary>
        public float Slowed;

        /// <summary>true — этим тактом босс занят и обычный бой не ведёт.</summary>
        bool BossActs(Enemy e, float dt)
        {
            if (!e.Met)
            {
                e.Met = true;
                Emit(new GameEvent { Type = Ev.BossMet, Enemy = e, From = e.Pos });
            }
            if (e.Stun > 0) { e.Stun = Math.Max(0, e.Stun - dt); return true; }
            if (e.Roar > 0)
            {
                e.Roar -= dt;
                e.Dir = (Pos - e.Pos).Norm;
                if (e.Roar > 0) return true;
                e.Roar = 0;
                e.Slam = 0;
                e.Moves = e.Def.Rain > 0 ? 3 : e.Def.Thralls > 0 ? 1 : 0; // после рыка сразу показывает новый приём
                return true;
            }
            if (e.Act != BossMove.None) { Perform(e, dt); return true; }
            if (e.Enraged || e.Hp >= e.MaxHp * e.Def.FuryAt || e.SlamWarn > 0 || e.Windup > 0 || e.Breath > 0 || e.Rain > 0) return false;
            e.Enraged = true;
            e.Roar = Content.RoarTime;
            Emit(new GameEvent { Type = Ev.BossFury, Enemy = e, From = e.Pos });
            return true;
        }

        float slipIn;

        /// <summary>Удар босса пришёлся в пустое место: отряд был под ним и успел уйти. Разом бьют и три полосы, а похвала одна.</summary>
        void Slipped(Enemy e)
        {
            if (Dead || slipIn > 0 || V2.Dist(e.Pos, Pos) > 12) return;
            slipIn = 0.5f;
            Emit(new GameEvent { Type = Ev.Dodged, Enemy = e, From = Pos });
        }

        /// <summary>Куда уходить из красного круга: ближайший свободный край, а если отряд стоит в самой середине — прочь от босса.</summary>
        public V2 WayOut(Enemy e)
        {
            V2 off = Pos - e.SlamAt, best = Pos;
            V2 dir = (off.Len > 0.4f ? off : Pos - e.Pos).Norm;
            if (dir.Len < 0.5f) dir = new V2(0, -1);
            float far = SlamRadius + PlayerRadius + 0.4f;
            for (int k = 0; k < 12; k++)
            {
                // Прямо, затем всё круче в обе стороны, последним назад
                V2 way = Turn(dir, (k + 1) / 2 * (k % 2 == 0 ? 1 : -1) * (float)Math.PI / 6), to = e.SlamAt + way * far;
                if (k == 0) best = to;
                bool free = true;
                for (int i = 1; i <= 4 && free; i++) { V2 at = Pos + (to - Pos) * (i / 4f); free = V2.Dist(Map.Resolve(at, PlayerRadius, OpenGates, Vip), at) < 0.1f; }
                if (free) return to;
            }
            return best;
        }

        /// <summary>В ярости каждый второй большой удар — свой приём босса. false — сейчас очередь обычного удара.</summary>
        bool BeginMove(Enemy e)
        {
            if (!e.Enraged || e.Def.Move == BossMove.None || e.Moves++ % 2 != 0) return false;
            e.Act = e.Def.Move;
            e.ActTime = 0;
            e.Step = 0;
            e.Slam = Content.FurySlam;
            e.Aim = e.Dir = (Pos - e.Pos).Norm;
            Emit(new GameEvent { Type = Ev.BossMove, Enemy = e, From = e.Pos, To = Pos });
            if (e.Act == BossMove.Rush)
            {
                // Разбег идёт до первой преграды: её видно заранее, туда босса и заманивают
                const float step = 0.25f;
                V2 at = e.Pos;
                e.Crash = false;
                for (float far = 0; far < Content.RushLength && !e.Crash; far += step)
                {
                    V2 next = at + e.Aim * step;
                    if (V2.Dist(Map.Resolve(next, 0.7f, OpenGates, Vip), next) > 0.12f) e.Crash = true; else at = next;
                }
                e.AimTo = at;
                AddHazard(new Hazard { Shape = HazardShape.Lane, Pos = e.Pos, To = at, Radius = Content.RushHalf, Warn = Content.RushWarn, Owner = e, Of = e.Act, Mark = true });
            }
            else if (e.Act == BossMove.Cracks) Crack(e, new[] { -45f, 0, 45 }, Content.CrackWarn);
            else if (e.Act == BossMove.Ring) AddHazard(new Hazard { Shape = HazardShape.Ring, Pos = e.Pos, Radius = Content.RingOuter, Inner = Content.RingInner, Warn = Content.RingWarn, Damage = e.Damage * Content.RingShare, Owner = e, Of = e.Act });
            return true;
        }

        void Crack(Enemy e, float[] angles, float warn)
        {
            foreach (float a in angles)
            {
                V2 way = Turn(e.Aim, a * (float)Math.PI / 180);
                AddHazard(new Hazard { Shape = HazardShape.Lane, Pos = e.Pos + way * e.Def.Radius, To = e.Pos + way * Content.CrackLength, Radius = Content.CrackHalf, Warn = warn, Damage = e.Damage * Content.CrackShare, Owner = e, Of = e.Act, Type = e.Def.SlamHits });
            }
        }

        void Perform(Enemy e, float dt)
        {
            e.ActTime += dt;
            switch (e.Act)
            {
                case BossMove.Rush:
                    if (e.ActTime < Content.RushWarn) return;
                    if (e.Step == 0) { e.Step = 1; Emit(new GameEvent { Type = Ev.Rush, Enemy = e, From = e.Pos, To = e.AimTo }); }
                    float left = V2.Dist(e.Pos, e.AimTo), go = Math.Min(left, Content.RushSpeed * dt);
                    if (left > 0.001f) e.Pos = e.Pos + (e.AimTo - e.Pos) * (go / left);
                    e.Moving = true;
                    if (e.Step == 1 && !Dead && V2.Dist(e.Pos, Pos) < Content.RushHalf + 0.2f)
                    {
                        e.Step = 2;
                        HurtPlayer(e.Damage * Content.RushShare, e, e.Def.Hits, true);
                        if (Dead) return;
                    }
                    if (left > go + 0.01f) return;
                    EndMove(e, 1.1f);
                    if (!e.Crash) return;
                    e.Stun = Content.StunTime;
                    Emit(new GameEvent { Type = Ev.BossStunned, Enemy = e, From = e.Pos + e.Aim * 0.9f, Value = e.Stun });
                    return;

                case BossMove.Cracks:
                    if (e.Step == 0 && e.ActTime >= Content.CrackWarn * 0.72f) { e.Step = 1; Crack(e, new[] { -67.5f, -22.5f, 22.5f, 67.5f }, Content.CrackWarn * 0.9f); }
                    if (e.ActTime >= Content.CrackWarn * 1.62f + 0.35f) EndMove(e, 0.8f);
                    return;

                case BossMove.Ring:
                    if (e.Step == 0 && e.ActTime >= Content.RingWarn * 0.8f)
                    {
                        e.Step = 1;
                        AddHazard(new Hazard { Pos = e.Pos, Radius = Content.RingInner, Warn = Content.RingWarn * 0.8f, Damage = e.Damage * Content.RingShare, Owner = e, Of = e.Act });
                    }
                    if (e.ActTime >= Content.RingWarn * 1.6f + 0.35f) EndMove(e, 0.8f);
                    return;

                case BossMove.Burrow:
                    if (e.Step == 0)
                    {
                        if (e.ActTime < Content.DiveTime) return;
                        e.Step = 1;
                        e.Under = true;
                        e.Burn = 0;
                    }
                    if (e.Step == 1)
                    {
                        // Под песком идёт за отрядом быстрее, чем тот бежит, потом выбирает место
                        V2 to = Pos - e.Pos;
                        float far = to.Len;
                        if (far > 0.05f) { e.Dir = to.Norm; e.Pos = Map.Resolve(e.Pos + e.Dir * Math.Min(far, Content.DigSpeed * dt), 0.7f, OpenGates, Vip); e.Moving = true; }
                        if (e.ActTime < Content.DiveTime + Content.DigTime) return;
                        e.Step = 2;
                        AddHazard(new Hazard { Pos = e.Pos, Radius = Content.EmergeRadius, Warn = Content.EmergeWarn, Damage = e.Damage * Content.EmergeShare, Owner = e, Of = e.Act, Type = e.Def.SlamHits });
                        return;
                    }
                    if (e.Step == 2)
                    {
                        if (e.ActTime < Content.DiveTime + Content.DigTime + Content.EmergeWarn) return;
                        e.Step = 3;
                        e.Under = false;
                        Emit(new GameEvent { Type = Ev.Emerged, Enemy = e, From = e.Pos });
                        Spill(e, e.Pos);
                    }
                    if (e.ActTime >= Content.DiveTime + Content.DigTime + Content.EmergeWarn + 0.7f) EndMove(e, 0.7f);
                    return;

                case BossMove.Raise: Raise(e); return;
                case BossMove.Grasp: if (e.ActTime >= Content.GraspTime) EndMove(e, 0.7f); return;
                default: Transform(e, dt); return;
            }
        }

        static void EndMove(Enemy e, float rest) { e.Act = BossMove.None; e.Cooldown = rest; }

        /// <summary>Выбирает босса для полоски наверху: того, кто гонится за отрядом и ближе всех.</summary>
        void FindDuel()
        {
            Enemy best = null;
            foreach (var e in Enemies)
                if (e.Def.Boss && e.Alive && e.Angry && (best == null || V2.Dist(e.Pos, Pos) < V2.Dist(best.Pos, Pos))) best = e;
            Duel = best;
        }
    }
}
