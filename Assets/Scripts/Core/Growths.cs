using System;
using System.Collections.Generic;

namespace Ember.Core
{
    // Добыча: молодые деревья, руда и лёд у тропы. Их рубят тем же ударом, что и врагов, и каждое даёт прибавку навсегда.
    // Они не дерутся, поэтому рубка не считается боем: костёр лечит, погоня не начинается, умения вещей не тратятся.
    public static partial class Content
    {
        /// <summary>Рубят только то, к чему отряд подошёл вплотную: стрелы не летят в дальние деревья.</summary>
        public const float ChopReach = 1.9f;
        /// <summary>Что Титан задел плечом на ходу, то он валит.</summary>
        public const float TitanTrample = 1.1f;
    }

    public partial class Map
    {
        /// <summary>
        /// Рощицы вдоль тропы, по две и по три штуки. Ставятся последними и своим кубиком,
        /// чтобы номера врагов в сохранениях и расстановка остальной карты не сдвинулись.
        /// </summary>
        void Sprout()
        {
            var dice = new Random(20230);
            Grove("fir", 3, new V2(7, -4), 4, dice);
            Groves("fir", MinY + 3, Zone2 - 3, dice, 3, 2, 2);
            Groves("copper", Zone2 + 3, Zone3 - 3, dice, 3, 3, 2);
            Groves("rime", Zone3 + 3, Zone4 - 3, dice, 3, 3, 2);
            Groves("bloom", Zone4 + 3, Zone5 - 3, dice, 3, 3, 2);
            Groves("glass", Zone5 + 3, Zone6 - 3, dice, 3, 3, 2);
            Groves("shroom", Zone6 + 3, MaxY - 12, dice, 3, 3, 2);
        }

        /// <summary>Делит локацию на равные полосы и в каждой ставит одну рощицу у тропы. Где тесно, рощица рассыпается поодиночке.</summary>
        void Groves(string id, float from, float to, Random dice, params int[] sizes)
        {
            float step = (to - from) / sizes.Length;
            for (int i = 0; i < sizes.Length; i++)
                for (int attempt = 0, left = sizes[i]; attempt < 1500 && left > 0; attempt++)
                {
                    var at = new V2(MinX + 4 + (float)dice.NextDouble() * (MaxX - MinX - 8), from + step * (i + (float)dice.NextDouble()));
                    float far = PathDist(at);
                    int count = attempt < 700 ? left : 1;
                    if (far > 3 && far < 9 && Roomy(at, Content.Enemy(id).Radius, Spawns.Count) && Grove(id, count, at, 2.8f, dice)) left -= count;
                }
        }

        /// <summary>Ставит рощицу целиком или не ставит совсем.</summary>
        bool Grove(string id, int count, V2 at, float radius, Random dice)
        {
            var def = Content.Enemy(id);
            int start = Spawns.Count;
            for (int attempt = 0; attempt < 120 && Spawns.Count < start + count; attempt++)
            {
                double a = dice.NextDouble() * Math.PI * 2, r = Math.Sqrt(dice.NextDouble()) * radius;
                var p = at + new V2((float)(Math.Cos(a) * r), (float)(Math.Sin(a) * r));
                if (Roomy(p, def.Radius, start)) Spawns.Add(new SpawnDef { Def = def, Pos = p });
            }
            if (Spawns.Count == start + count) return true;
            Spawns.RemoveRange(start, Spawns.Count - start);
            return false;
        }

        /// <summary>Добыча не загораживает тропу, лагеря, арены и калитки, и вокруг неё можно обойти.</summary>
        bool Roomy(V2 p, float r, int own)
        {
            if (Math.Abs(p.x) > MaxX - 2.5f || PathDist(p) < 2.2f || NearHearth(p, 5.5f) || OnBridge(p) || V2.Dist(p, Altar) < 6 || V2.Dist(p, SoulTree) < 4 || V2.Dist(p, Tower) < TowerRadius + 3) return false;
            for (int i = 0; i < Spawns.Count; i++)
            {
                var s = Spawns[i];
                if (V2.Dist(s.Pos, p) < (i >= own ? r * 2 + 0.85f : s.Def.Boss ? 9 : s.Def.Static || s.Def.Gem > 0 ? 4 : 1.8f)) return false;
            }
            foreach (var o in Props) if (Close(o, p, o.R + r + 0.95f)) return false;
            foreach (var z in Vips) if (z.Has(p.x, p.y, 2)) return false;
            foreach (var g in Gates) if (V2.Dist(OnSegment(g.A, g.B, p), p) < 4) return false;
            foreach (var d in Dens) if (V2.Dist(d.Def.At, p) < d.Def.R + 2) return false;
            return true;
        }
    }

    public partial class World
    {
        /// <summary>Вся добыча на карте, и стоячая, и срубленная.</summary>
        public readonly List<Enemy> Growths = new List<Enemy>();

        /// <summary>До этой добычи отряд дотянется прямо сейчас. Пока кто-то гонится, не до рубки.</summary>
        bool Choppable(Enemy e) { return !chased && V2.Dist(e.Pos, Pos) < Content.ChopReach + e.Def.Radius; }

        /// <summary>Удар по добыче: криты и слабости работают, а бой не начинается.</summary>
        void Chop(Enemy e, float damage, DamageType type, string by = null, V2 way = default(V2))
        {
            bool crit = Crits();
            float d = Math.Max(1, (float)Math.Round(damage * Versus(e, type) * (crit ? CritTimes : 1)));
            e.Hp -= d;
            e.SinceHurt = 0;
            Emit(new GameEvent { Type = Ev.EnemyHit, Enemy = e, Value = d, Crit = crit, Damage = type, To = e.Pos, From = e.Pos - way, Id = by });
            if (e.Hp > 0) return;
            e.Alive = false;
            e.Hp = 0;
            e.RespawnLeft = RespawnTime(e);
            Emit(new GameEvent { Type = Ev.EnemyDied, Enemy = e, From = Pos });
            Pay(e);
        }

        /// <summary>Стоящее дерево не пройти насквозь. Титан на ходу валит его.</summary>
        V2 Around(V2 p, float r, bool titan = false)
        {
            foreach (var e in Growths)
            {
                if (!e.Alive) continue;
                V2 d = p - e.Pos;
                float l = d.Len, min = r + e.Def.Radius * 0.8f;
                if (titan && l < min + Content.TitanTrample) { Chop(e, e.MaxHp * 9, Weakness(e.Def)); continue; }
                if (l < min) p = l < 0.01f ? e.Pos + new V2(0, -min) : e.Pos + d * (min / l);
            }
            return p;
        }
    }
}
