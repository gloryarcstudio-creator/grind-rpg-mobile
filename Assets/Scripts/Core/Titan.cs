using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>
    /// Мощь Титана. Семь хранителей носят самоцветы, отряд относит их к алтарю в лесу, и ведущий учится
    /// ненадолго становиться каменным исполином. Сила копится победами. В каждом круге самоцветы
    /// собирают заново, и мощь растёт на уровень.
    /// </summary>
    public partial class World
    {
        /// <summary>Какие самоцветы найдены в этом круге и какие уже стоят в алтаре.</summary>
        public readonly bool[] Gems = new bool[Content.GemCount], Placed = new bool[Content.GemCount];
        /// <summary>Уровень мощи Титана, 0 — алтарь ещё ни разу не пробуждали.</summary>
        public int TitanLevel;
        /// <summary>Накопленная сила, от 0 до 1. С единицей можно превращаться.</summary>
        public float Rage;
        /// <summary>Сколько секунд превращения осталось.</summary>
        public float TitanLeft;
        /// <summary>В этом круге алтарь уже пробуждён.</summary>
        public bool AltarLit;
        float altarIn;
        int titanBlows;

        public bool IsTitan { get { return TitanLeft > 0; } }
        public bool TitanReady { get { return TitanLevel > 0 && Rage >= 1 && !IsTitan && !Dead; } }
        public int GemsFound { get { return Count(Gems); } }
        public int GemsPlaced { get { return Count(Placed); } }
        /// <summary>Все самоцветы найдены, осталось принести их к алтарю.</summary>
        public bool GemsReady { get { return !AltarLit && GemsFound == Content.GemCount; } }
        public bool AtAltar { get { return !Dead && V2.Dist(Pos, Map.Altar) < Content.AltarRadius; } }
        /// <summary>У этого врага ещё не забрали самоцвет.</summary>
        public bool HoldsGem(Enemy e) { return e.Def.Gem > 0 && !Gems[e.Def.Gem - 1]; }
        static int Count(bool[] list) { int n = 0; foreach (bool b in list) if (b) n++; return n; }

        public float TitanLasts { get { return Content.TitanTime + Content.TitanTimeStep * (Math.Max(1, TitanLevel) - 1); } }
        /// <summary>Во сколько раз удар Титана сильнее удара лучшего героя.</summary>
        public float TitanBlow { get { return Content.TitanBlow + Content.TitanBlowStep * (Math.Max(1, TitanLevel) - 1); } }

        /// <summary>Следующий удар Титан нанесёт обеими руками.</summary>
        public bool TitanSlamNext { get { return (titanBlows + 1) % Content.TitanSlamEvery == 0; } }
        /// <summary>С какого расстояния бьёт этот боец сейчас.</summary>
        public float RangeOf(Unit u) { return IsTitan && u == Party[0] ? Content.TitanRange : u.Hero.Range; }

        // ---------- Самоцветы и алтарь ----------
        void TitanWins(Enemy e)
        {
            int gem = e.Def.Gem - 1;
            if (gem >= 0 && !Gems[gem])
            {
                Gems[gem] = true;
                Emit(new GameEvent { Type = Ev.GemFound, Unit = gem, Value = GemsFound, From = e.Pos });
            }
            if (TitanLevel == 0 || IsTitan || Rage >= 1) return;
            Rage = Math.Min(1, Rage + (e.Def.Boss ? Content.RageBoss : 1f / Content.RageWins));
            if (Rage > 0.999f) { Rage = 1; Emit(new GameEvent { Type = Ev.TitanCharged, From = Pos }); }
        }

        void TickTitan(float dt)
        {
            if (IsTitan)
            {
                TitanLeft -= dt;
                if (TitanLeft <= 0) EndTitan();
            }
            // Самоцветы встают в камни по одному, пока отряд стоит в круге и никто ему не мешает
            if (!AtAltar || InCombat || IsTitan || AltarLit) { altarIn = 0.5f; return; }
            altarIn -= dt;
            if (altarIn > 0) return;
            for (int i = 0; i < Gems.Length; i++)
            {
                if (!Gems[i] || Placed[i]) continue;
                Placed[i] = true;
                altarIn = GemsPlaced == Content.GemCount ? Content.AltarWake : Content.AltarStep;
                Emit(new GameEvent { Type = Ev.GemPlaced, Unit = i, Value = GemsPlaced, From = Pos, To = Map.AltarStone(i) });
                return;
            }
            if (GemsPlaced < Content.GemCount) return;
            AltarLit = true;
            int before = TitanLevel;
            TitanLevel = Math.Min(Content.TitanMaxLevel, TitanLevel + 1);
            Rage = 1;
            Emit(new GameEvent { Type = Ev.TitanWoke, Unit = before, Value = TitanLevel, From = Map.Altar });
        }

        // ---------- Превращение ----------
        public bool BecomeTitan()
        {
            if (!TitanReady) return false;
            Rage = 0;
            TitanLeft = TitanLasts;
            titanBlows = 0;
            Party[0].Cooldown = 0.7f;
            Hp = Math.Min(MaxHp, Hp + MaxHp * Content.TitanHeal);
            Emit(new GameEvent { Type = Ev.TitanOn, From = Pos, Value = TitanLasts });
            // Рождение исполина отбрасывает замахи всех, кто рядом, даже удар босса по площади
            float power = BestHit * TitanBlow * Fury;
            foreach (var e in Enemies)
            {
                if (!e.Alive || e.Def.Static || Closed(e) || V2.Dist(e.Pos, Pos) > Content.TitanBirth + e.Def.Radius) continue;
                e.Drop();
                e.Cooldown = Math.Max(e.Cooldown, 1.2f);
                Hurt(e, power, Weakness(e.Def));
            }
            return true;
        }

        void EndTitan()
        {
            TitanLeft = 0;
            Emit(new GameEvent { Type = Ev.TitanOff, From = Pos });
        }

        /// <summary>Титан бьёт туда, где враг слабее всего.</summary>
        static DamageType Weakness(EnemyDef d) { return d.VsMagic > d.VsMelee && d.VsMagic >= d.VsRanged ? DamageType.Magic : d.VsRanged > d.VsMelee ? DamageType.Ranged : DamageType.Melee; }

        /// <summary>Удар кулаком накрывает всех вокруг цели, каждый третий — обеими руками, шире и сильнее.</summary>
        void TitanStrikes(Unit u, Enemy target)
        {
            bool both = ++titanBlows % Content.TitanSlamEvery == 0;
            u.Cooldown = both ? Content.TitanCooldown * 1.25f : Content.TitanCooldown;
            u.Attacks++;
            u.Dir = (target.Pos - u.Pos).Norm;
            V2 at = both ? u.Pos + u.Dir * 1.4f : u.Pos + u.Dir * Math.Min(Content.TitanRange, V2.Dist(target.Pos, u.Pos));
            float radius = both ? Content.TitanSlamRadius : Content.TitanHitRadius, power = BestHit * TitanBlow * Fury * (both ? 1.5f : 1);
            Emit(new GameEvent { Type = Ev.TitanHit, From = at, To = target.Pos, Value = radius, Crit = both });
            struck = target;
            struckAgo = 0;
            foreach (var e in Enemies) if (e.Alive && (e == target || V2.Dist(e.Pos, at) < radius + e.Def.Radius)) Hurt(e, power, Weakness(e.Def));
        }

        // ---------- Сохранение ----------
        void NewAltar()
        {
            Array.Clear(Gems, 0, Gems.Length);
            Array.Clear(Placed, 0, Placed.Length);
            AltarLit = false;
            TitanLeft = 0;
        }

        void SaveTitan(System.Text.StringBuilder sb)
        {
            // Превращение не продолжается после перезапуска, поэтому прерванное возвращает силу
            float rage = IsTitan ? 1 : Rage;
            sb.Append(";titan=").Append(TitanLevel).Append(',').Append(rage.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture)).Append(',').Append(AltarLit ? 1 : 0).Append(',');
            foreach (bool b in Gems) sb.Append(b ? '1' : '0');
            sb.Append(',');
            foreach (bool b in Placed) sb.Append(b ? '1' : '0');
        }

        void LoadTitan(Dictionary<string, string> map)
        {
            NewAltar();
            TitanLevel = 0;
            Rage = 0;
            string line;
            if (!map.TryGetValue("titan", out line)) return; // сохранение из версии без Титана
            var c = System.Globalization.CultureInfo.InvariantCulture;
            string[] p = line.Split(',');
            TitanLevel = int.Parse(p[0], c);
            Rage = float.Parse(p[1], c);
            AltarLit = p[2] == "1";
            for (int i = 0; i < Gems.Length; i++) { Gems[i] = p[3][i] == '1'; Placed[i] = p[4][i] == '1'; }
        }
    }
}
