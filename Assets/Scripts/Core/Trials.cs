using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Прогулка для проверки игры на устройстве. В обычной игре это не вызывается.</summary>
    public partial class World
    {
        static readonly string[] tourists = { "iskra", "lisa", "veresk", "grom" };

        /// <summary>Ставит сильный отряд у очага этой земли, а если boss, то перед её хозяином.</summary>
        public void Tour(int land, bool boss)
        {
            OpenGates = Map.Gates.Count;
            Heard = 99;
            Slots = tourists.Length;
            for (int i = 0; i < Lit.Length; i++) Lit[i] = true;
            foreach (string id in tourists)
            {
                if (CopiesOf(id) == 0) Copies[id] = 1;
                if (!Team.Contains(id)) ToggleHero(id);
            }
            // Сила по меркам земли: обычный враг падает с нескольких ударов
            float hp = 0, blow = 0;
            int n = 0;
            Enemy chief = null;
            foreach (var e in Enemies)
            {
                if (e.Bare || Map.ZoneOf(e.Home) != land) continue;
                if (e.Def.Boss) { chief = e; continue; }
                hp += e.MaxHp; n++;
                blow = Math.Max(blow, e.Def.Damage);
            }
            foreach (Stat s in new[] { Stat.Melee, Stat.Ranged, Stat.Magic }) Bonus[(int)s] = hp / Math.Max(1, n) * 0.12f;
            Bonus[(int)Stat.Hp] = blow * 40;
            LastHearth = Math.Min(land + 1, Lit.Length - 1);
            chieftain = boss ? chief : null;
            Gather(boss && chief != null ? chief.Pos + new V2(0, -6) : Map.Hearths[LastHearth].Pos + new V2(0, -2));
            SinceFight = 99;
            Hp = MaxHp;
        }

        /// <summary>Хозяин земли, к которому ведёт прогулка. null, если сейчас идём к обычным врагам.</summary>
        Enemy chieftain;

        /// <summary>Отряд и хозяин земли на прогулке не гибнут.</summary>
        public void KeepTour()
        {
            Hp = MaxHp;
            foreach (var e in Enemies) if (e.Def.Boss && e.Alive) e.Hp = e.MaxHp;
        }

        /// <summary>Куда идти на прогулке: к хозяину или к ближайшему живому врагу этой земли, а рядом с ним стоять и драться.</summary>
        public V2 TourWay()
        {
            if (chieftain != null) return V2.Dist(chieftain.Pos, Pos) < chieftain.Def.Radius + 1.4f ? new V2(0, 0) : (chieftain.Pos - Pos).Norm;
            Enemy best = null;
            float near = 1e9f;
            foreach (var e in Enemies)
            {
                if (!e.Alive || e.Bare || e.Tower || e.Def.Static || e.Def.Rooted || Map.ZoneOf(e.Pos) != Map.ZoneOf(Pos)) continue;
                float d = V2.Dist(e.Pos, Pos);
                if (d < near) { near = d; best = e; }
            }
            return best == null || near < 1.8f ? new V2(0, 0) : (best.Pos - Pos).Norm;
        }
    }
}
