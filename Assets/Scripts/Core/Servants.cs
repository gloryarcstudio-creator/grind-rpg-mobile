using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Павший враг, который дерётся за отряд. Ударить его нельзя, он сам рассыпается, когда выйдет срок.</summary>
    public class Servant
    {
        /// <summary>Номер, по которому сцена узнаёт его из кадра в кадр.</summary>
        public int Id;
        public V2 Pos, Dir = new V2(0, 1);
        public float Life, Cooldown, Windup;
        public bool Moving;
        public Enemy Foe;
    }

    /// <summary>Вещи некроманта: череп-мститель, проклятие, руки из-под земли и мертвецы на стороне отряда.</summary>
    public partial class World
    {
        /// <summary>Мертвецы, поднятые набором погоста. В сохранение не попадают.</summary>
        public readonly List<Servant> Servants = new List<Servant>();
        int fallen, servantId, graspHits;
        float hexIn;

        /// <summary>Враг, который уже дерётся с отрядом и которого можно достать. Остальных вещи некроманта не будят.</summary>
        bool Foe(Enemy e) { return e.Alive && e.Angry && !e.Def.Static && !Closed(e); }

        /// <summary>Серп: из павшего вылетает череп и летит в ближайшего из его товарищей.</summary>
        void Avenge(Enemy e)
        {
            float share = GearTraitPower(GearTrait.Avenge);
            if (share <= 0 || Dead || e.Def.Static) return;
            Enemy next = null;
            float best = Content.AvengeReach;
            foreach (var o in Enemies)
            {
                float d = V2.Dist(o.Pos, e.Pos);
                if (o == e || !Foe(o) || d > best) continue;
                best = d;
                next = o;
            }
            if (next == null) return;
            Shots.Add(new Shot { Pet = true, Pos = e.Pos, Dir = (next.Pos - e.Pos).Norm, Speed = 8, Life = 1.8f, Damage = BestHit * share, Type = DamageType.Magic, Target = next, Look = "skull" });
            Emit(new GameEvent { Type = Ev.Avenged, Enemy = next, From = e.Pos, To = next.Pos });
        }

        /// <summary>Череп Морока: в бою метит самого крепкого врага, и тот получает больше урона.</summary>
        void CastHex(float dt)
        {
            hexIn -= dt;
            float power = GearTraitPower(GearTrait.Hex);
            if (power <= 0 || hexIn > 0 || !InCombat) return;
            Enemy worst = null;
            foreach (var e in Enemies) if (Foe(e) && V2.Dist(e.Pos, Pos) < Content.HexReach && (worst == null || e.Hp > worst.Hp)) worst = e;
            if (worst == null) return;
            hexIn = Content.HexEvery;
            worst.Hex = Content.HexTime;
            worst.HexBy = power;
            Emit(new GameEvent { Type = Ev.Hexed, Enemy = worst, From = worst.Pos, Value = Content.HexTime });
        }

        /// <summary>Надгробный щит: каждый N-й удар по отряду поднимает из земли руки, они держат и ранят всех, кто рядом.</summary>
        void GearGrasps()
        {
            float every = GearTraitPower(GearTrait.Grasp);
            if (every <= 0 || ++graspHits < (int)Math.Round(every)) return;
            graspHits = 0;
            Emit(new GameEvent { Type = Ev.Grasped, From = Pos, Value = Content.GraspReach });
            float hit = BestHit * Content.GraspHit;
            foreach (var e in Enemies)
            {
                if (!Foe(e) || V2.Dist(e.Pos, Pos) > Content.GraspReach + e.Def.Radius) continue;
                Emit(new GameEvent { Type = Ev.Grasped, Enemy = e, From = e.Pos, Value = e.Def.Radius });
                Freeze(e, Content.GraspStun, false);
                if (e.Def.Boss && e.Chill < Content.GraspStun) { e.Chill = Content.GraspStun; e.ChillBy = Content.GraspSlow; }
                Hurt(e, hit, DamageType.Magic);
            }
        }

        // ---------- Набор погоста ----------
        void RaiseServant(Enemy e)
        {
            if (!Has(Rarity.Cursed) || Dead || e.Def.Static || e.Def.Boss || ++fallen < Content.ServantEvery) return;
            fallen = 0;
            if (Servants.Count == Content.ServantMost) Fall(0); // самый старый уступает место
            var s = new Servant { Id = ++servantId, Pos = e.Pos, Dir = (Pos - e.Pos).Norm, Life = Content.ServantTime, Cooldown = 0.9f };
            Servants.Add(s);
            Emit(new GameEvent { Type = Ev.ServantRose, Unit = s.Id, From = s.Pos });
        }

        void Fall(int i)
        {
            Emit(new GameEvent { Type = Ev.ServantFell, Unit = Servants[i].Id, From = Servants[i].Pos });
            Servants.RemoveAt(i);
        }

        void TickServants(float dt)
        {
            for (int i = Servants.Count - 1; i >= 0; i--)
            {
                Servant s = Servants[i];
                s.Life -= dt;
                if (Dead || s.Life <= 0 || !Has(Rarity.Cursed)) Fall(i); else TickServant(s, i, dt);
            }
        }

        void TickServant(Servant s, int place, float dt)
        {
            s.Moving = false;
            s.Cooldown -= dt;
            if (s.Life > Content.ServantTime - 0.8f) return; // ещё выбирается из земли
            if (s.Windup > 0)
            {
                s.Windup -= dt;
                s.Dir = (s.Foe.Pos - s.Pos).Norm;
                if (s.Windup <= 0 && s.Foe.Alive && V2.Dist(s.Foe.Pos, s.Pos) < s.Foe.Def.Radius + 1.8f) Hurt(s.Foe, BestHit * Content.ServantHit, DamageType.Melee);
                return;
            }

            // Каждый берёт ближайшего к себе из тех, кто дерётся с отрядом
            s.Foe = null;
            float near = 1e9f;
            foreach (var e in Enemies)
            {
                float far = V2.Dist(e.Pos, s.Pos);
                if (!Foe(e) || V2.Dist(e.Pos, Pos) > 8 || far > near) continue;
                near = far;
                s.Foe = e;
            }

            // Без драки идут позади отряда вразбивку
            V2 back = Party[0].Dir * -1, side = new V2(back.y, -back.x);
            V2 goal = Pos + back * (2.3f + place / 2 * 0.9f) + side * (place % 2 == 0 ? 0.9f : -0.9f);
            float stop = 0.4f;
            if (s.Foe != null)
            {
                float reach = s.Foe.Def.Radius + 1.1f;
                if (near <= reach && s.Cooldown <= 0)
                {
                    s.Cooldown = Content.ServantCooldown;
                    s.Windup = PetWindup;
                    Emit(new GameEvent { Type = Ev.ServantHit, Unit = s.Id, From = s.Pos, To = s.Foe.Pos });
                    return;
                }
                goal = s.Foe.Pos + (s.Pos - s.Foe.Pos).Norm * (reach * 0.8f);
                stop = reach * 0.2f;
            }
            float d = V2.Dist(goal, s.Pos);
            if (d > 14) { s.Pos = goal; return; }
            if (d <= stop) { if (s.Foe != null) s.Dir = (s.Foe.Pos - s.Pos).Norm; return; }
            s.Moving = true;
            s.Dir = (goal - s.Pos).Norm;
            s.Pos = Map.Resolve(s.Pos + s.Dir * Math.Min(d, Speed * (s.Foe != null || d > 2 ? 1.25f : 1f) * dt), 0.3f, OpenGates, Vip);
        }
    }
}
