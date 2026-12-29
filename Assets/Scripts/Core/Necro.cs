using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>
    /// Некромант и всё, что связано со смертью: поднятые мертвецы, руки из-под земли, заклинание Мары и её талант.
    /// Мертвецы стоят в общем списке врагов после всех врагов карты и башни, поэтому номера в сохранениях не сдвигаются.
    /// </summary>
    public partial class World
    {
        readonly List<Enemy> thralls = new List<Enemy>();
        readonly List<V2> graves = new List<V2>();
        Enemy master;

        void BuildThralls()
        {
            for (int i = 0; i < Content.ThrallMost; i++)
            {
                var e = new Enemy { Def = Content.Enemy(Content.ThrallId), Index = Enemies.Count, Thrall = true, Alive = false };
                Enemies.Add(e);
                thralls.Add(e);
            }
        }

        /// <summary>Сколько поднятых мертвецов сейчас на ногах.</summary>
        public int ThrallsLeft { get { int n = 0; foreach (var t in thralls) if (t.Alive) n++; return n; } }

        /// <summary>Пока слуги стоят, они держат на себе половину ран некроманта.</summary>
        public bool Shielded(Enemy e) { return e == master && e.Alive && ThrallsLeft > 0; }

        /// <summary>Чередует руки из-под земли, подъём мертвецов и обычный удар по площади. false — сейчас очередь обычного удара.</summary>
        bool NecroMove(Enemy e)
        {
            int move = e.Moves++ % 3;
            if (move == 2) return false;
            e.Slam = e.Enraged ? Content.FurySlam : 6f;
            e.ActTime = 0;
            e.Step = 0;
            e.Aim = e.Dir = (Pos - e.Pos).Norm;
            e.Act = move == 1 && ThrallsLeft < 2 ? BossMove.Raise : BossMove.Grasp;
            Emit(new GameEvent { Type = Ev.BossMove, Enemy = e, From = e.Pos, To = Pos });
            if (e.Act == BossMove.Raise) return true;
            foreach (float side in e.Enraged ? new[] { -Content.GraspFan, 0, Content.GraspFan } : new[] { 0f })
            {
                V2 way = Turn(e.Aim, side * (float)Math.PI / 180);
                for (int i = 0; i < Content.GraspCount; i++)
                    AddHazard(new Hazard { Look = HazardLook.Hands, Pos = e.Pos + way * (e.Def.Radius + 0.9f + i * Content.GraspStep), Radius = Content.GraspRadius, Warn = Content.GraspWarn + i * 0.13f, Damage = e.Damage * Content.GraspShare, Owner = e, Type = e.Def.SlamHits });
            }
            return true;
        }

        /// <summary>Подъём: тает, появляется поодаль, вокруг отряда раскрываются могилы, из них встают мертвецы.</summary>
        void Raise(Enemy e)
        {
            if (e.Step == 0)
            {
                if (e.ActTime < Content.FadeTime) return;
                e.Step = 1;
                Emit(new GameEvent { Type = Ev.Faded, Enemy = e, From = e.Pos });
                e.Under = true;
                e.Burn = 0;
                e.Pos = Lurk(e);
            }
            if (e.Step == 1)
            {
                if (e.ActTime < Content.FadeTime + Content.LurkTime) return;
                e.Step = 2;
                e.Under = false;
                e.Dir = (Pos - e.Pos).Norm;
                Emit(new GameEvent { Type = Ev.Emerged, Enemy = e, From = e.Pos });
                graves.Clear();
                int n = e.Def.Thralls + (e.Enraged ? 1 : 0) - ThrallsLeft;
                double turn = rng.NextDouble() * Math.PI * 2;
                for (int i = 0; i < n; i++)
                {
                    double a = turn + Math.PI * 2 * i / n;
                    V2 at = Map.Resolve(Pos + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * Content.GraveFar, 0.5f, OpenGates, Vip);
                    graves.Add(at);
                    AddHazard(new Hazard { Look = HazardLook.Grave, Pos = at, Radius = Content.GraveRadius, Warn = Content.GraveWarn, Damage = e.Damage * Content.GraveShare, Owner = e, Type = e.Def.SlamHits, Of = e.Act });
                }
                return;
            }
            if (e.Step == 2)
            {
                // На миг раньше: иначе круг погаснет и земля останется пустой до следующего такта
                if (e.ActTime < Content.FadeTime + Content.LurkTime + Content.GraveWarn) return;
                e.Step = 3;
                foreach (V2 at in graves) Rise(e, at);
            }
            if (e.ActTime >= Content.FadeTime + Content.LurkTime + Content.GraveWarn + 0.6f) EndMove(e, 0.9f);
        }

        /// <summary>Место на краю арены, самое далёкое от отряда.</summary>
        V2 Lurk(Enemy e)
        {
            V2 best = e.Home;
            float score = -1;
            for (int i = 0; i < 12; i++)
            {
                double a = Math.PI * 2 * i / 12;
                V2 p = Map.Resolve(e.Home + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * Content.LurkFar, 0.7f, OpenGates, Vip);
                float far = Math.Min(V2.Dist(p, Pos), 7.5f) - V2.Dist(p, e.Pos) * 0.05f;
                if (far > score) { score = far; best = p; }
            }
            return best;
        }

        void Rise(Enemy by, V2 at)
        {
            Enemy t = thralls.Find(x => !x.Alive);
            if (t == null) return;
            master = by;
            t.Tower = by.Tower;
            t.Floor = by.Floor;
            t.Alive = t.Angry = true;
            t.Pos = t.Home = at;
            t.Dir = (Pos - at).Norm;
            t.SinceHurt = 99;
            t.Cooldown = 1f;
            t.Moves = 0;
            t.Lost = t.Hunt = t.Frozen = t.Chill = t.Burn = 0;
            t.Drop();
            Size(t);
            t.Hp = t.MaxHp;
            Emit(new GameEvent { Type = Ev.Raised, Enemy = t, From = at });
        }

        /// <summary>Мертвецы рассыпаются. show — показать, как это было.</summary>
        void Crumble(bool show)
        {
            master = null;
            foreach (var t in thralls)
            {
                if (!t.Alive) continue;
                t.Alive = t.Angry = false;
                t.Drop();
                if (show) Emit(new GameEvent { Type = Ev.EnemyDied, Enemy = t, From = t.Pos });
            }
        }

        /// <summary>Без хозяина слуги не держатся: он погиб, успокоился или остался в башне.</summary>
        void TickThralls()
        {
            if (master != null && (!master.Alive || !master.Angry)) Crumble(true);
        }

        // ---------- Мара ----------
        /// <summary>Душа перескакивает на соседа и по пути лечит отряд.</summary>
        void Leap(Shot s)
        {
            if (Dead) return;
            Hp = Math.Min(MaxHp, Hp + MaxHp * Content.LeapHeal);
            if (s.Passed == null) s.Passed = new List<Enemy>();
            s.Passed.Add(s.Target);
            Enemy next = null;
            float best = Content.LeapReach;
            foreach (var e in Enemies)
            {
                if (!e.Alive || e.Def.Static || Closed(e) || s.Passed.Contains(e)) continue;
                float d = V2.Dist(e.Pos, s.Target.Pos) - e.Def.Radius;
                if (d < best) { best = d; next = e; }
            }
            Emit(new GameEvent { Type = Ev.Leapt, From = s.Target.Pos, To = next == null ? Pos : next.Pos, Value = MaxHp * Content.LeapHeal, Unit = s.Leaps });
            if (next == null) return;
            Shots.Add(new Shot { Pos = s.Target.Pos, Dir = (next.Pos - s.Target.Pos).Norm, Speed = 11, Life = 1.2f, Damage = s.Damage * Content.LeapFade, Type = s.Type, Target = next, Look = s.Look, Leaps = s.Leaps - 1, Passed = s.Passed });
        }

        /// <summary>Талант Мары: почти погибший враг гибнет сразу.</summary>
        void Reaper(Enemy e)
        {
            float share = TalentPower(Talent.Reaper);
            if (share <= 0 || e.Def.Boss || e.Def.Static || e.Hp <= 0 || e.Hp >= e.MaxHp * share) return;
            e.Hp = 0;
            Emit(new GameEvent { Type = Ev.Reaped, Enemy = e, From = e.Pos });
        }
    }
}
