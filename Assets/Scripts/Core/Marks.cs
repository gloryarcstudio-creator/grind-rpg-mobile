using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Меченый зверь: чьей он породы, какого героя носит цвета и насколько силён.</summary>
    public class MarkDef
    {
        public string Kin, Hero;
        /// <summary>Имя, как оно записано в коде: его берут, когда из одного описания делают другое.</summary>
        internal string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        /// <summary>Чьи цвета зверь носит, пока главного героя ещё нет в отряде.</summary>
        public string Spare = "iskra";
        public float Hp, Damage, Respawn = 150;
        public int PerDay = 2;
        /// <summary>Возле какого места ходит.</summary>
        public V2 At;
    }

    public static partial class Content
    {
        // ---------- Меченые звери ----------
        /// <summary>
        /// Победа над меченым даёт не силу, а копию героя, чей портрет висит над зверем. Новых героев они не приводят:
        /// этим заняты клетки. Порядок записан в сохранениях, новые добавляются в конец.
        /// </summary>
        public static readonly MarkDef[] Marks =
        {
            new MarkDef { Name = "Меченый кабан", Kin = "boar", Hero = "iskra", At = new V2(-12, 13), Hp = 240, Damage = 8, PerDay = 3, Respawn = 90 },
            new MarkDef { Name = "Меченый олень", Kin = "deer", Hero = "veresk", At = new V2(19, 4), Hp = 360, PerDay = 2, Respawn = 120 },
            new MarkDef { Name = "Меченый волк", Kin = "wolf", Hero = "lisa", At = new V2(9, 20), Hp = 460, Damage = 14, PerDay = 2, Respawn = 120 },

            new MarkDef { Name = "Меченый козёл", Kin = "goat", Hero = "lisa", At = new V2(9, 43), Hp = 1300, PerDay = 2 },
            new MarkDef { Name = "Меченая черепаха", Kin = "turtle", Hero = "veresk", At = new V2(14, 49), Hp = 2000, Damage = 22, PerDay = 2 },
            new MarkDef { Name = "Меченый жук", Kin = "beetle", Hero = "grom", Spare = "lisa", At = new V2(-12, 71), Hp = 2500, Damage = 34, PerDay = 2 },

            new MarkDef { Name = "Меченый баран", Kin = "ram", Hero = "grom", Spare = "veresk", At = new V2(-4, 93), Hp = 5200, PerDay = 2, Respawn = 180 },
            new MarkDef { Name = "Меченый снежный волк", Kin = "snowwolf", Hero = "klyk", Spare = "lisa", At = new V2(-12, 90), Hp = 5800, Damage = 58, PerDay = 2, Respawn = 180 },
            new MarkDef { Name = "Меченый белый волк", Kin = "snowwolf", Hero = "sever", Spare = "grom", At = new V2(13, 97), Hp = 8000, Damage = 70, PerDay = 1, Respawn = 210 },

            new MarkDef { Name = "Меченый верблюд", Kin = "camel", Hero = "sever", Spare = "klyk", At = new V2(9, 130), Hp = 15000, PerDay = 2, Respawn = 210 },
            new MarkDef { Name = "Меченый варан", Kin = "varan", Hero = "yara", Spare = "grom", At = new V2(-13, 137), Hp = 17000, Damage = 180, PerDay = 2, Respawn = 210 },
            new MarkDef { Name = "Меченый панцирник", Kin = "sandturtle", Hero = "klyk", Spare = "lisa", At = new V2(-7, 150), Hp = 19000, Damage = 165, PerDay = 2, Respawn = 210 },

            new MarkDef { Name = "Меченый тур", Kin = "ashgoat", Hero = "yara", Spare = "grom", At = new V2(-11, 174), Hp = 40000, PerDay = 2, Respawn = 240 },
            new MarkDef { Name = "Меченый угольный пёс", Kin = "hound", Hero = "vikhr", Spare = "klyk", At = new V2(-14, 184), Hp = 46000, Damage = 430, PerDay = 1, Respawn = 240 },
            new MarkDef { Name = "Меченая саламандра", Kin = "salamander", Hero = "zola", Spare = "sever", At = new V2(13, 184), Hp = 44000, Damage = 370, PerDay = 1, Respawn = 240 },
            new MarkDef { Name = "Меченый лавовый панцирник", Kin = "lavaturtle", Hero = "bulat", Spare = "yara", At = new V2(5, 187), Hp = 80000, Damage = 420, PerDay = 1, Respawn = 300 },

            new MarkDef { Name = "Меченый бледный олень", Kin = "paledeer", Hero = "voron", Spare = "vikhr", At = new V2(6, 226.5f), Hp = 110000, PerDay = 2, Respawn = 240 },
            new MarkDef { Name = "Меченый могильный жук", Kin = "gravebeetle", Hero = "bulat", Spare = "yara", At = new V2(-21, 228), Hp = 130000, Damage = 1050, PerDay = 1, Respawn = 300 },
            new MarkDef { Name = "Меченая костяная черепаха", Kin = "boneturtle", Hero = "mara", Spare = "zola", At = new V2(14, 250), Hp = 190000, Damage = 980, PerDay = 1, Respawn = 300 },
        };

        /// <summary>Во сколько раз меченый крупнее своей породы.</summary>
        public const float MarkScale = 1.28f;

        static EnemyDef[] marked;

        /// <summary>Те же звери в виде обычных врагов: повадки, слабости и вид берутся у породы.</summary>
        public static EnemyDef[] Marked
        {
            get
            {
                if (marked != null) return marked;
                marked = new EnemyDef[Marks.Length];
                for (int i = 0; i < Marks.Length; i++)
                {
                    MarkDef m = Marks[i];
                    EnemyDef k = Enemy(m.Kin);
                    marked[i] = Pace.Apply(new EnemyDef
                    {
                        Id = "mark_" + i, Name = m.name, Kin = m.Kin, Hero = m.Hero, Spare = m.Spare, Body = k.Body,
                        Hp = m.Hp, Damage = m.Damage, Cooldown = k.Cooldown, Range = k.Range, Speed = k.Speed, Aggro = m.Damage > 0 ? k.Aggro : 0,
                        Radius = Math.Min(0.9f, k.Radius * 1.2f), Scale = k.Scale * MarkScale, Shoots = k.Shoots, Volley = k.Volley,
                        Hits = k.Hits, SlamHits = k.SlamHits, VsMelee = k.VsMelee, VsRanged = k.VsRanged, VsMagic = k.VsMagic,
                        PerDay = m.PerDay, Respawn = m.Respawn, Land = Map.ZoneOf(m.At),
                    });
                }
                return marked;
            }
        }
    }

    public partial class Map
    {
        /// <summary>
        /// Меченые ходят рядом со своей породой, но не в толпе и не у самой тропы. Они добавлены в самый конец списка,
        /// чтобы номера остальных врагов в сохранениях не сдвинулись.
        /// </summary>
        void MarkBeasts()
        {
            var dice = new Random(20269);
            for (int i = 0; i < Content.Marks.Length; i++) if (Content.Marks[i].At.y < Zone6) MarkBeast(i, dice);
        }

        void MarkBeast(int i, Random dice)
        {
            EnemyDef def = Content.Marked[i];
            V2 near = Content.Marks[i].At, best = near;
            float score = -99;
            var around = Neighbours(near, 7 + 3 + def.Radius + 1);
            var living = Living(near, 7 + 3 + 9 + 1);
            for (int n = 0; n < 500; n++)
            {
                double a = dice.NextDouble() * Math.PI * 2, r = Math.Sqrt(dice.NextDouble()) * 7;
                var p = near + new V2((float)(Math.Cos(a) * r), (float)(Math.Sin(a) * r));
                if (Math.Abs(p.x) > MaxX - 3 || Strip(p) != Strip(near) || NearHearth(p, 8) || PathDist(p) < 3.6f || OnBridge(p) || V2.Dist(p, Oasis) < OasisRadius + 2 || Lake.Dist(p) < 1.6f || Sights.Exists(s => V2.Dist(s.At, p) < (s.Model == "wyrm0" ? 5 : 1.6f))) continue;
                float room = 3;
                foreach (var o in around) if (Apart(o, p) - o.R - def.Radius < room) room = Math.Min(room, V2.Dist(Closest(o, p), p) - o.R - def.Radius);
                foreach (var s in living) if (Math.Abs(s.Pos.y - p.y) < room + 9.01f) room = Math.Min(room, V2.Dist(s.Pos, p) - (s.Def.Boss ? 9 : s.Def.Static ? 4 : 1.5f));
                foreach (var d in Dens) if (d.Has(p, 5)) room = -1; else if (d.Has(p, 9)) room -= 1.5f;
                foreach (var z in Vips) if (z.Has(p.x, p.y, 2)) room = -1;
                room -= V2.Dist(p, near) * 0.08f; // из равно просторных мест лучше то, что ближе к стае
                if (room > score) { score = room; best = p; }
            }
            Spawns.Add(new SpawnDef { Def = def, Pos = best });
        }
    }

    /// <summary>Место, где можно добыть копию героя: клетка или меченый зверь.</summary>
    public class HeroSource
    {
        public Enemy Enemy;
        /// <summary>Локация ещё закрыта, или зверь пока носит цвета другого героя.</summary>
        public bool Shut;
        /// <summary>Можно идти прямо сейчас.</summary>
        public bool Ready { get { return !Shut && Enemy.Alive; } }
    }

    public partial class World
    {
        /// <summary>Чью копию даёт победа над этим врагом, null — ничью. Меченый носит цвета только того, кто уже в отряде.</summary>
        public string HeroOf(Enemy e)
        {
            EnemyDef d = e.Def;
            return d.Kin == null || CopiesOf(d.Hero) > 0 ? d.Hero : CopiesOf(d.Spare) > 0 ? d.Spare : "iskra";
        }

        /// <summary>Где искать копии героя: сначала те, до кого ближе и можно дойти, потом те, кто скоро вернётся.</summary>
        public List<HeroSource> Sources(string hero)
        {
            var all = new List<HeroSource>();
            foreach (var e in Enemies)
            {
                if (e.Tower || e.Def.Hero == null || HeroOf(e) != hero && e.Def.Hero != hero) continue;
                all.Add(new HeroSource { Enemy = e, Shut = HeroOf(e) != hero || Locked(e) || Map.ZoneOf(e.Home) > OpenGates });
            }
            var far = new Dictionary<HeroSource, float>();
            foreach (var s in all) far[s] = (s.Shut ? 1e6f : s.Enemy.Alive ? 0 : s.Enemy.RevivesLeft > 0 ? 1e4f + s.Enemy.RespawnLeft * 10 : 1e5f) + V2.Dist(s.Enemy.Home, Pos);
            all.Sort((a, b) => far[a].CompareTo(far[b]));
            return all;
        }
    }
}
