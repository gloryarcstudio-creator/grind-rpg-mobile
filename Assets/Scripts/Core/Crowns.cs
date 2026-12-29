using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Коронный приём героя. Открывается эволюцией, копится ударами и срабатывает сам.</summary>
    public enum Crown
    {
        None,
        /// <summary>Искра: кружится с горящими клинками.</summary>
        Whirl,
        /// <summary>Лиса: стрелы сыплются с неба вокруг цели.</summary>
        Arrows,
        /// <summary>Вереск: корни держат врагов, отряд лечится.</summary>
        Roots,
        /// <summary>Гром: прыжок и удар молотом в землю, враги оглушены.</summary>
        Quake,
        /// <summary>Клык: тяжёлый болт пробивает всех на линии.</summary>
        Bolt,
        /// <summary>Север: буря над врагами, в конце они замерзают.</summary>
        Blizzard,
        /// <summary>Яра: веер копий во все стороны, две волны.</summary>
        Spears,
        /// <summary>Вихрь: чакрамы кружат вокруг него.</summary>
        Orbit,
        /// <summary>Зола: метеор падает на цель и поджигает.</summary>
        Meteor,
        /// <summary>Булат: огненный след меча бежит вперёд.</summary>
        Cleave,
        /// <summary>Мара: вырывает души вокруг, слабые гибнут, отряд лечится.</summary>
        Harvest,
        /// <summary>Ворон: стая падает с неба и клюёт самых крепких врагов.</summary>
        Flock
    }

    /// <summary>Приём, который сейчас идёт.</summary>
    public class Feat
    {
        public Unit By;
        public Crown Kind;
        /// <summary>Середина приёма. Если он идёт вокруг героя, она движется вместе с ним.</summary>
        public V2 At;
        public V2 Dir;
        /// <summary>Сколько секунд прошло, через сколько следующий удар и сколько ударов осталось.</summary>
        public float Age, Next;
        public int Left;
        /// <summary>В кого целились и кого уже задел бегущий след.</summary>
        internal Enemy Mark;
        internal readonly List<Enemy> Passed = new List<Enemy>();
        /// <summary>На кого падает каждая птица стаи. Цель выбрана заранее, чтобы бросок было видно; null — рядом никого.</summary>
        public readonly List<Enemy> Prey = new List<Enemy>();
        public CrownDef Def { get { return Content.CrownOf(Kind); } }
    }

    public class CrownDef
    {
        public Crown Id;
        /// <summary>Замах до первого удара, пауза между ударами, число ударов.</summary>
        public float Delay, Step;
        public int Hits = 1;
        /// <summary>Радиус круга или половина ширины полосы, и длина полосы.</summary>
        public float Radius, Length;
        /// <summary>Сила одного удара: сколько секунд обычных атак героя она стоит.</summary>
        public float Power;
        /// <summary>Приём идёт вокруг героя, а не там, где стояла цель.</summary>
        public bool Around;
        /// <summary>Сколько секунд враги стоят после последнего удара. На боссов не действует.</summary>
        public float Hold;
        /// <summary>Какую долю здоровья отряда лечит: сразу или за каждого задетого.</summary>
        public float Heal;
        /// <summary>Сколько длится целиком.</summary>
        public float Time { get { return Delay + Step * (Hits - 1); } }
    }

    public static partial class Content
    {
        /// <summary>За сколько секунд боя приём копится целиком.</summary>
        public const float CrownEvery = 15;
        /// <summary>Насколько больнее бьёт герой после эволюции.</summary>
        public const float CrownBoost = 0.2f;
        /// <summary>Приём бережём для врага, которого не свалить столькими ударами, или для троих сразу.</summary>
        public const float CrownWorth = 3;
        /// <summary>Жатва добивает тех, у кого осталась такая доля здоровья.</summary>
        public const float HarvestAt = 0.25f;

        /// <summary>Сколько копий нужно герою для эволюции: редкие приходят реже, поэтому им хватает меньшего.</summary>
        static readonly int[] evolveCopies = { 25, 20, 15, 8 };
        public static int EvolveAt(HeroDef h) { return evolveCopies[Math.Min((int)h.Rarity, evolveCopies.Length - 1)]; }

        static readonly CrownDef[] crowns =
        {
            new CrownDef { Id = Crown.None },
            new CrownDef { Id = Crown.Whirl, Around = true, Delay = 0.25f, Step = 0.28f, Hits = 6, Radius = 3f, Power = 1f },
            new CrownDef { Id = Crown.Arrows, Delay = 0.55f, Step = 0.2f, Hits = 7, Radius = 2.7f, Power = 1f },
            new CrownDef { Id = Crown.Roots, Delay = 0.35f, Step = 0.7f, Hits = 4, Radius = 3.2f, Power = 1f, Hold = 0.9f, Heal = 0.2f },
            new CrownDef { Id = Crown.Quake, Around = true, Delay = 0.55f, Radius = 4f, Power = 5.5f, Hold = 1.6f },
            new CrownDef { Id = Crown.Bolt, Delay = 0.4f, Radius = 1f, Length = 10, Power = 7f },
            new CrownDef { Id = Crown.Blizzard, Delay = 0.35f, Step = 0.4f, Hits = 6, Radius = 3.3f, Power = 0.95f, Hold = 1.6f },
            new CrownDef { Id = Crown.Spears, Around = true, Delay = 0.3f, Step = 0.45f, Hits = 2, Radius = 4.8f, Power = 2.8f },
            new CrownDef { Id = Crown.Orbit, Around = true, Delay = 0.3f, Step = 0.4f, Hits = 12, Radius = 3f, Power = 0.38f },
            new CrownDef { Id = Crown.Meteor, Delay = 0.95f, Radius = 3.2f, Power = 7f },
            new CrownDef { Id = Crown.Cleave, Delay = 0.35f, Radius = 1.7f, Length = 9, Power = 6.5f },
            new CrownDef { Id = Crown.Harvest, Around = true, Delay = 0.45f, Radius = 4.6f, Power = 5f, Heal = 0.05f },
            new CrownDef { Id = Crown.Flock, Around = true, Delay = 0.8f, Step = 0.22f, Hits = 10, Radius = 7f, Power = 0.75f },
        };
        public static CrownDef CrownOf(Crown c) { return crowns[(int)c]; }
        /// <summary>С какой скоростью бежит огненный след Булата.</summary>
        public const float CleaveSpeed = 16;
        /// <summary>За сколько секунд до удара птица срывается вниз.</summary>
        public const float FlockDive = 0.42f;
    }

    /// <summary>Эволюция: герой, у которого набралось копий, получает коронный приём.</summary>
    public partial class World
    {
        /// <summary>Приёмы, которые идут прямо сейчас.</summary>
        public readonly List<Feat> Feats = new List<Feat>();

        public bool Ascended(HeroDef h) { return CopiesOf(h.Id) >= Content.EvolveAt(h); }

        /// <summary>Удар копит приём. Быстрые и медленные герои копят его за одно и то же время боя.</summary>
        void Charge(Unit u, Enemy target)
        {
            if (Ascended(u.Hero) && !target.Def.Rooted) u.Charge = Math.Min(1, u.Charge + Reload(u.Hero) / Content.CrownEvery);
        }

        /// <summary>Приём накоплен и цель его стоит: босс, крепкий враг или сразу трое.</summary>
        bool Worthy(Unit u, Enemy target)
        {
            if (target.Def.Rooted || target.Def.Static) return false;
            if (target.Def.Boss || target.Hp > HeroDamage(u.Hero) * Content.CrownWorth) return true;
            int near = 0;
            foreach (var e in Enemies) if (e.Alive && e.Angry && V2.Dist(e.Pos, u.Pos) < 5) near++;
            return near >= 3;
        }

        /// <summary>Следующим ударом по этой цели герой начнёт приём, а не обычную атаку.</summary>
        public bool CrownNext(Unit u, Enemy target) { return u.Charge >= 1 && Ascended(u.Hero) && Worthy(u, target); }

        /// <summary>true: вместо обычного удара герой начал коронный приём.</summary>
        bool Unleash(int i, Unit u, Enemy target)
        {
            if (!CrownNext(u, target)) return false;
            u.Charge = 0;
            CrownDef d = Content.CrownOf(u.Hero.Crown);
            var f = new Feat { By = u, Mark = target, Kind = d.Id, Dir = (target.Pos - u.Pos).Norm, At = d.Around || d.Length > 0 ? u.Pos : target.Pos, Next = d.Delay, Left = d.Hits };
            Feats.Add(f);
            u.Dir = f.Dir;
            u.Cooldown = Math.Max(Reload(u.Hero), d.Around && d.Id != Crown.Orbit && d.Id != Crown.Flock ? d.Time * 0.8f : d.Delay + 0.35f); // пока кружат чакрамы или клюёт стая, герой дерётся дальше
            Emit(new GameEvent { Type = Ev.CrownOn, Unit = i, Id = u.Hero.Id, From = u.Pos, To = f.At, Value = d.Time, Damage = u.Hero.Type });
            if (d.Id == Crown.Roots) Mend(d.Heal);
            return true;
        }

        void Mend(float share)
        {
            float heal = Math.Min(MaxHp - Hp, MaxHp * share);
            if (heal <= 0 || Dead) return;
            Hp += heal;
            Emit(new GameEvent { Type = Ev.Healed, Value = heal, From = Pos });
        }

        void TickCrowns(float dt)
        {
            for (int i = Feats.Count - 1; i >= 0; i--)
            {
                Feat f = Feats[i];
                CrownDef d = f.Def;
                if (!Party.Contains(f.By)) { Feats.RemoveAt(i); continue; }
                f.Age += dt;
                if (d.Around) f.At = f.By.Pos;
                if (d.Id == Crown.Cleave) { if (Sweep(f, d)) Feats.RemoveAt(i); if (Dead) return; continue; }
                if (d.Id == Crown.Flock) while (f.Prey.Count < d.Hits && f.Age >= d.Delay + d.Step * f.Prey.Count - Content.FlockDive) f.Prey.Add(Sturdiest(f, d));
                f.Next -= dt;
                if (f.Next > 0) continue;
                f.Next += d.Step;
                f.Left--;
                if (d.Id == Crown.Flock) Peck(f, d); else Pound(f, d);
                if (Dead || i >= Feats.Count) return;
                if (f.Left <= 0) Feats.RemoveAt(i);
            }
        }

        /// <summary>Один удар приёма по всем, кто в круге или на полосе.</summary>
        void Pound(Feat f, CrownDef d)
        {
            V2 end = f.At + f.Dir * d.Length;
            Emit(new GameEvent { Type = Ev.CrownHit, Id = f.By.Hero.Id, From = f.At, To = end, Value = f.Left });
            float power = Blow(f, d);
            int souls = 0;
            foreach (var e in Enemies)
            {
                if (!Struck(f, e) || V2.Dist(d.Length > 0 ? Map.OnSegment(f.At, end, e.Pos) : f.At, e.Pos) > d.Radius + e.Def.Radius) continue;
                Take(f, d, e, power);
                souls++;
            }
            if (d.Id == Crown.Harvest && souls > 0) Mend(d.Heal * Math.Min(5, souls));
        }

        /// <summary>Кого клевать следующей птице: у кого останется больше здоровья после тех, что уже летят.</summary>
        Enemy Sturdiest(Feat f, CrownDef d)
        {
            Enemy best = null;
            float most = 0, power = Blow(f, d);
            foreach (var e in Enemies)
            {
                if (!Struck(f, e) || V2.Dist(f.At, e.Pos) > d.Radius + e.Def.Radius) continue;
                float left = e.Hp;
                for (int i = d.Hits - f.Left; i < f.Prey.Count; i++) if (f.Prey[i] == e) left -= power * Versus(e, f.By.Hero.Type);
                if (best == null || left > most) { best = e; most = left; }
            }
            return best;
        }

        /// <summary>Птица долетела. Если цель пала раньше, клюёт другую рядом.</summary>
        void Peck(Feat f, CrownDef d)
        {
            int n = d.Hits - f.Left - 1;
            Enemy e = n < f.Prey.Count ? f.Prey[n] : null;
            if (e == null || !e.Alive) e = Sturdiest(f, d);
            if (n < f.Prey.Count) f.Prey[n] = e;
            Emit(new GameEvent { Type = Ev.CrownHit, Id = f.By.Hero.Id, From = e != null ? e.Pos : f.At, To = f.At, Value = f.Left, Crit = e == null });
            if (e != null) Take(f, d, e, Blow(f, d));
        }

        float Blow(Feat f, CrownDef d) { return HeroDamage(f.By.Hero) / Reload(f.By.Hero) * d.Power * Fury; }

        /// <summary>Приём не трогает деревья и не будит тех, кто мирно стоит рядом.</summary>
        bool Struck(Feat f, Enemy e) { return Fair(e, f.Mark); }
        bool Fair(Enemy e, Enemy mark) { return e.Alive && !e.Def.Rooted && !Closed(e) && (e.Angry || e == mark || e.Def.Damage <= 0 || e.Def.Static); }

        void Take(Feat f, CrownDef d, Enemy e, float power)
        {
            Hurt(e, power, f.By.Hero.Type);
            if (!e.Alive) return;
            if (d.Id == Crown.Harvest && !e.Def.Boss && !e.Def.Static && e.Hp < e.MaxHp * Content.HarvestAt)
            {
                e.Hp = 0;
                Emit(new GameEvent { Type = Ev.Reaped, Enemy = e, From = e.Pos });
                Kill(e);
                return;
            }
            if (d.Id == Crown.Meteor && !e.Def.Static)
            {
                if (e.Burn <= 0) { e.BurnHit = 0; e.BurnIn = Content.BurnEvery; }
                e.BurnHit = Math.Max(e.BurnHit, power * 0.4f * Content.BurnEvery / Content.BurnTime);
                e.Burn = Content.BurnTime;
            }
            // Корни держат с первого удара, буря и молот только последним
            if (d.Hold > 0 && (f.Left <= 0 || d.Id == Crown.Roots)) Freeze(e, d.Hold, d.Id == Crown.Blizzard);
        }

        /// <summary>След меча бежит вперёд и задевает каждого один раз. true: добежал.</summary>
        bool Sweep(Feat f, CrownDef d)
        {
            float run = (f.Age - d.Delay) * Content.CleaveSpeed;
            if (run < 0) { f.At = f.By.Pos; return false; }
            if (f.Left > 0) { f.Left = 0; Emit(new GameEvent { Type = Ev.CrownHit, Id = f.By.Hero.Id, From = f.At, To = f.At + f.Dir * d.Length }); }
            V2 front = f.At + f.Dir * Math.Min(run, d.Length);
            float power = Blow(f, d);
            foreach (var e in Enemies)
            {
                if (f.Passed.Contains(e) || !Struck(f, e) || V2.Dist(Map.OnSegment(f.At, front, e.Pos), e.Pos) > d.Radius + e.Def.Radius) continue;
                f.Passed.Add(e);
                Take(f, d, e, power);
            }
            return run >= d.Length;
        }
    }
}
