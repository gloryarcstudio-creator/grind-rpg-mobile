using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Откуда берётся часть характеристики.</summary>
    public enum Origin { Start, Wins, Gear, Set, Pet, Heroes, Souls, Shrine }

    /// <summary>
    /// Одно слагаемое характеристики. Share: это доля, на которую растёт накопленное, а не само число.
    /// Доли одного порядка Row складываются между собой, разных порядков перемножаются.
    /// </summary>
    public struct StatPart
    {
        public Origin From;
        public float Value;
        public bool Share;
        public int Row;
    }

    public static partial class Content
    {
        /// <summary>Быстрее победы отряд не сделают: дальше им было бы трудно управлять.</summary>
        public const float TopSpeed = 7.5f;

        /// <summary>
        /// Характеристика меряется в процентах: скорость, шанс и сила сильного удара. Она не растёт с кругом, не умножается
        /// мудростью и отдыхом и имеет потолок.
        /// </summary>
        public static bool Steady(Stat s) { return s == Stat.Speed || s == Stat.Crit || s == Stat.Edge; }

        /// <summary>Сколько самое большее можно накопить победами. Потолок шанса и силы поднимается с каждым кругом.</summary>
        public static float StatCap(Stat s, int circle)
        {
            switch (s)
            {
                case Stat.Speed: return TopSpeed - StartSpeed;
                case Stat.Crit: return Math.Min(0.5f, 0.35f + 0.05f * circle);
                case Stat.Edge: return 1.5f + 0.5f * circle;
                default: return float.MaxValue;
            }
        }
    }

    public partial class World
    {
        /// <summary>Больше победами не накопить.</summary>
        public bool StatFull(Stat s) { return Content.Steady(s) && Bonus[(int)s] >= Content.StatCap(s, Circle) - 0.0005f; }

        /// <summary>Что враг даст за победу сейчас. Если его характеристика набрана до потолка, он даёт здоровье, чтобы победа не пропадала.</summary>
        void Promise(Enemy e)
        {
            bool spare = StatFull(e.Def.Stat);
            e.Gives = spare ? Stat.Hp : e.Def.Stat;
            float all = Content.CircleAmount(e.Def, spare, Circle);
            e.Amount = Content.Steady(e.Gives) ? all : all * (e.Haunted ? Content.HauntReward : e.Habit != Habit.None ? Content.HabitReward : 1) * (Fast ? Pace.FastGain : 1);
        }

        void AddStat(Stat s, float amount, V2 from)
        {
            bool full = StatFull(s);
            if (Content.Steady(s)) amount = Math.Max(0, Math.Min(amount, Content.StatCap(s, Circle) - Bonus[(int)s]));
            Bonus[(int)s] += amount;
            if (s == Stat.Hp) Hp += amount;
            Emit(new GameEvent { Type = Ev.Reward, Stat = s, Value = amount, From = from });
            if (full || !StatFull(s)) return;
            foreach (var e in Enemies) if (!e.Tower && e.Def.Stat == s) Promise(e);
            Emit(new GameEvent { Type = Ev.StatFilled, Stat = s, From = from });
        }

        /// <summary>Подтягивает накопленное к новым числам. Проценты остаются как были.</summary>
        void Lift(float k) { for (int i = 0; i < Bonus.Length; i++) if (!Content.Steady((Stat)i)) Bonus[i] *= k; }

        // ---------- Где это взять ----------
        /// <summary>
        /// Кого победить ради этой характеристики: из тех, кто по силам, даёт больше всех, при равенстве ближайший.
        /// Если сейчас никого, wait говорит, через сколько секунд первый вернётся (0: сегодня уже нет), а land, за какими воротами
        /// они живут (-1: не за воротами). hard: живые есть, но отряду пока не по силам.
        /// </summary>
        public Enemy GiverOf(Stat s, out float wait, out int land, out bool hard)
        {
            Enemy best = null;
            wait = 0; land = -1; hard = false;
            bool known = false;
            foreach (var e in Enemies)
            {
                if (e.Tower || e.Def.Hero != null || e.Gives != s || e.Def.Amount <= 0 || e.Def.Vip > Vip) continue;
                int zone = Map.ZoneOf(e.Home);
                if (zone > OpenGates) { if (land < 0 || zone < land) land = zone; continue; }
                known = true;
                if (!e.Alive) { if (e.RevivesLeft > 0 && (wait == 0 || e.RespawnLeft < wait)) wait = Math.Max(1, e.RespawnLeft); continue; }
                if (Closed(e)) continue;
                if (!Fair(e)) { hard = true; continue; }
                if (best == null || e.Amount > best.Amount || e.Amount == best.Amount && V2.Dist(e.Home, Pos) < V2.Dist(best.Home, Pos)) best = e;
            }
            if (known) land = -1;
            return best;
        }

        /// <summary>Отряд победит этого врага и не потеряет больше двух третей здоровья. Люди в лагере дерутся вместе, поэтому там запас втрое.</summary>
        bool Fair(Enemy e)
        {
            float dps = 0;
            foreach (var u in Party) dps += HeroDamage(u.Hero) * e.Def.Versus(u.Hero.Type) / Reload(u.Hero);
            float time = e.MaxHp / Math.Max(1, dps) * (e.Den >= 0 ? 3 : 1);
            if (e.Den < 0 && !e.Bare)
            {
                // Соседи вступятся: одного волка из четырёх не победить
                int n;
                float odds = PackOdds(e, out n);
                if (n > 1) return time < 40 && odds > Content.PackFair;
            }
            float hurt = e.Damage <= 0 ? 0 : Math.Max(e.Damage * Content.MinHit, e.Damage - Armor(e.Def.Hits)) / (e.Def.Cooldown + 0.35f) * (e.Den >= 0 ? 2 : 1.3f);
            return time < 40 && (hurt - Regen) * time < MaxHp * 0.67f;
        }

        // ---------- Сильный удар ----------
        /// <summary>Шанс, что удар окажется сильным, доля.</summary>
        public float CritChance { get { return Math.Min(1, Total(Stat.Crit)); } }
        /// <summary>Во сколько раз сильный удар больше обычного.</summary>
        public float CritTimes { get { return Total(Stat.Edge); } }
        bool Crits() { return rng.NextDouble() < CritChance; }

        // ---------- Из чего сложилась характеристика ----------
        readonly List<StatPart> parts = new List<StatPart>();

        bool withEmpty;

        void Part(Origin from, float value, int row = 0) { if (value != 0 || withEmpty) parts.Add(new StatPart { From = from, Value = value, Share = row > 0, Row = row }); }
        /// <summary>Накопленное победами показываем и при нуле, если к нему есть доли или у него есть потолок.</summary>
        void Earned(float value) { parts.Add(new StatPart { From = Origin.Wins, Value = value }); }

        /// <summary>
        /// Слагаемые характеристики. Для атак это сила, которую получает каждый герой этого вида, без его собственного урона.
        /// Список общий: до следующего вызова его нужно прочитать. empty: назвать и источники, которые пока ничего не дают.
        /// </summary>
        public List<StatPart> PartsOf(Stat s, bool empty = false)
        {
            parts.Clear();
            withEmpty = empty;
            float won = Bonus[(int)s];
            switch (s)
            {
                case Stat.Hp:
                    Part(Origin.Start, Content.StartHp); Part(Origin.Wins, won);
                    Part(Origin.Gear, GearPower(GearSlot.Helmet), 1); Part(Origin.Pet, PetPower(PetSkill.Health), 1); Part(Origin.Heroes, TalentPower(Talent.Heart), 1); Part(Origin.Souls, BoonPower(Boon.Vigor), 1);
                    break;
                case Stat.Regen:
                    Part(Origin.Start, Content.StartRegen); Part(Origin.Wins, won);
                    Part(Origin.Gear, GearTraitPower(GearTrait.Regen), 1); Part(Origin.Heroes, TalentPower(Talent.Grove), 1); Part(Origin.Shrine, BlessPower(Bless.Rest), 2);
                    break;
                case Stat.Melee:
                case Stat.Ranged:
                case Stat.Magic:
                    Earned(won);
                    Part(Origin.Gear, GearPower(GearSlot.Weapon), 1); Part(Origin.Pet, PetPower(PetSkill.Power) + PetPower(PetSkill.Phoenix), 1); Part(Origin.Souls, BoonPower(Boon.Might), 1); Part(Origin.Shrine, BlessPower(Bless.Might), 1);
                    break;
                case Stat.Speed:
                    Part(Origin.Start, Content.StartSpeed); Earned(Math.Min(won, Content.TopSpeed - Content.StartSpeed));
                    Part(Origin.Heroes, TalentPower(Talent.Wind), 1); Part(Origin.Shrine, BlessPower(Bless.Swift), 1); Part(Origin.Set, Has(Rarity.Common) ? Content.SetRun : 0, 1);
                    break;
                case Stat.Crit:
                    Part(Origin.Start, Content.CritChance); Earned(won);
                    Part(Origin.Gear, GearTraitPower(GearTrait.Keen)); Part(Origin.Heroes, TalentPower(Talent.Eye)); Part(Origin.Souls, BoonPower(Boon.Sight)); Part(Origin.Shrine, BlessPower(Bless.Eye));
                    break;
                case Stat.Edge:
                    Part(Origin.Start, Content.CritMul); Earned(won); Part(Origin.Souls, BoonPower(Boon.Edge));
                    break;
                default:
                    Part(Origin.Wins, won);
                    break;
            }
            return parts;
        }

        /// <summary>Характеристика целиком, со всеми прибавками.</summary>
        public float Total(Stat s)
        {
            float flat = 0, first = 1, second = 1;
            foreach (var p in PartsOf(s)) if (!p.Share) flat += p.Value; else if (p.Row == 1) first += p.Value; else second += p.Value;
            return flat * first * second;
        }
    }
}
