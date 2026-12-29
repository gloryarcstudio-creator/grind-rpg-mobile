using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>
    /// Огненная гора: река лавы поперёк локации, два моста через неё, лавовые озёра, гейзеры и всё живое.
    /// Враги добавлены в самый конец списка: сохранения помнят их по номеру.
    /// </summary>
    public partial class Map
    {
        /// <summary>Огненное озеро: капсула от A до B с радиусом R.</summary>
        public class Pool { public V2 A, B; public float R; }

        /// <summary>Половина ширины реки и мостов.</summary>
        public const float RiverHalf = 1.7f, BridgeHalf = 1.6f;
        /// <summary>Середины мостов. Под ними русло прямое.</summary>
        public static readonly V2[] Bridges = { new V2(-2, 190), new V2(17.5f, 190) };
        public static readonly Pool[] Pools =
        {
            new Pool { A = new V2(-16.5f, 178.5f), B = new V2(-14.5f, 179.5f), R = 1.7f },
            new Pool { A = new V2(20.5f, 181), B = new V2(21.5f, 182.5f), R = 1.6f },
            new Pool { A = new V2(-10.5f, 199.5f), B = new V2(-9.5f, 201), R = 1.5f },
            new Pool { A = new V2(11.5f, 203), B = new V2(12.5f, 204), R = 1.7f },
            new Pool { A = new V2(-22.5f, 201), B = new V2(-22.5f, 202), R = 1.3f },
        };
        /// <summary>Гейзеры: когда отряд рядом, из них по очереди бьёт огонь.</summary>
        public readonly List<V2> Vents = new List<V2>();

        static readonly V2[] river = { new V2(-36, 186), new V2(-26, 187), new V2(-17.5f, 188.5f), new V2(-11, 187.5f), new V2(-6, 190), new V2(2, 190), new V2(8, 187.8f), new V2(13.5f, 190), new V2(21.5f, 190), new V2(27, 188.3f), new V2(36, 187) };

        /// <summary>Середина русла: плавная линия через опорные точки.</summary>
        public static float RiverY(float x)
        {
            int i = 1;
            while (i < river.Length - 1 && river[i].x < x) i++;
            float t = Math.Max(0, Math.Min(1, (x - river[i - 1].x) / (river[i].x - river[i - 1].x)));
            return river[i - 1].y + (river[i].y - river[i - 1].y) * t * t * (3 - 2 * t);
        }

        /// <summary>Расстояние до края лавы, внутри оно меньше нуля. at — ближайшая точка в глубине.</summary>
        public static float LavaDist(V2 p, out V2 at)
        {
            at = new V2(p.x, RiverY(p.x));
            float best = 1e9f;
            for (float dx = -2; dx <= 2; dx += 0.5f)
            {
                var q = new V2(p.x + dx, RiverY(p.x + dx));
                float d = V2.Dist(q, p) - RiverHalf;
                if (d < best) { best = d; at = q; }
            }
            foreach (var o in Pools)
            {
                V2 q = OnSegment(o.A, o.B, p);
                float d = V2.Dist(q, p) - o.R;
                if (d < best) { best = d; at = q; }
            }
            return best;
        }

        void Mountain()
        {
            // Русло перекрыто везде, кроме мостов. По краям моста перила, чтобы с него нельзя было шагнуть в лаву
            for (float x = MinX - Swell; x < MaxX + Swell; x += 1.5f)
            {
                float to = x + 1.5f, from = x;
                foreach (var b in Bridges)
                {
                    float cut = BridgeHalf + RiverHalf;
                    if (to > b.x - cut && to < b.x + cut) to = b.x - cut;
                    if (from > b.x - cut && from < b.x + cut) from = b.x + cut;
                }
                if (to <= from) continue;
                Props.Add(new Prop { Kind = PropKind.Lava, A = new V2(from, RiverY(from)), B = new V2(to, RiverY(to)), R = RiverHalf });
            }
            foreach (var b in Bridges)
                for (int side = -1; side <= 1; side += 2)
                {
                    float x = b.x + side * (BridgeHalf + 0.15f);
                    Props.Add(new Prop { Kind = PropKind.Bridge, A = new V2(x, b.y - 2.3f), B = new V2(x, b.y + 2.3f), R = 0.25f });
                }
            foreach (var o in Pools) Props.Add(new Prop { Kind = PropKind.Lava, A = o.A, B = o.B, R = o.R });
            Props.Add(new Prop { Kind = PropKind.Forge, A = new V2(10.2f, 175.6f), B = new V2(10.2f, 175.6f), R = 1.5f, Turn = 35 });
            foreach (var v in new[] { new V2(-9, 183.5f), new V2(8, 183), new V2(-12.5f, 194.5f), new V2(9.5f, 194), new V2(-5.5f, 197.5f), new V2(20, 195.5f), new V2(-20, 182.5f), new V2(17, 175.5f), new V2(-16, 205.5f), new V2(16.5f, 207.5f) }) Vents.Add(v);

            // Босс и клетки первыми, чтобы стая расступилась вокруг них
            Spawn("dragon", 0, 203.5f);
            Spawn("cage_zola", -21.5f, 174.5f); Spawn("cage_yara2", 22.5f, 173);
            Spawn("cage_vikhr2", -22, 194.5f); Spawn("cage_bulat", 22.5f, 200.5f);
            Camp(-21.5f, 174.5f, PropKind.Nomad); Camp(22.5f, 200.5f, PropKind.Nomad);

            Late("ashgoat", 5, -11, 173.5f, 5); Late("ashgoat", 4, 15, 179, 5);
            Late("hound", 5, -14, 183.5f, 6); Late("hound", 4, 13, 197, 5);
            Late("salamander", 5, 13, 184, 6); Late("salamander", 4, -15, 196, 5);
            Late("lavabeetle", 5, 21, 186, 6); Late("lavabeetle", 3, -4, 196, 5);
            Late("cinder", 5, -8, 195.5f, 6); Late("cinder", 4, 20, 193.5f, 5);
            Late("lavaturtle", 3, 6, 185, 6); Late("lavaturtle", 2, -17, 202, 5);
            Late("ashowl", 3, -20, 181, 6); Late("ashowl", 2, 8, 200, 5);
            Late("stoker", 3, -20, 207, 4); Late("stoker", 3, 20, 207, 4);

            var dice = new Random(20267);
            foreach (var near in new[] { new V2(-22.5f, 184), new V2(22.5f, 209) }) Hoard(near, dice);
            int most = Props.Count + 78;
            for (int i = 0; i < 3000 && Props.Count < most; i++)
            {
                var p = new V2(MinX + 1.5f + (float)dice.NextDouble() * (MaxX - MinX - 3), Zone5 + 2 + (float)dice.NextDouble() * (Zone6 - Zone5 - 3));
                double roll = dice.NextDouble();
                float scale = 0.8f + (float)dice.NextDouble() * 0.5f;
                bool vent = false;
                foreach (var v in Vents) if (V2.Dist(v, p) < 2.4f) vent = true;
                if (vent || NearSpawn(p, 2.05f)) continue;
                if (roll < 0.26) Plant(PropKind.Charred, p, 0.42f, scale, dice);
                else if (roll < 0.50) Plant(PropKind.Basalt, p, 0.95f * scale, scale, dice);
                else if (roll < 0.72) Plant(PropKind.LavaRock, p, 0.9f * scale, scale, dice);
                else if (roll < 0.86) Plant(PropKind.Obsidian, p, 0.75f * scale, scale, dice);
                else if (roll < 0.94) Plant(PropKind.Ribs, p, 1.1f * scale, scale, dice);
                else Plant(PropKind.Skull, p, 0.9f * scale, scale, dice);
            }
        }
    }
}
