using System;
using System.Collections.Generic;

namespace Ember.Core
{
    public enum PropKind { Tree, Pine, SnowPine, Bush, Rock, SnowRock, Stump, Tent, Fence, Wall, IceWall, Cart, Portal, Palm, Cactus, Thorn, SandRock, Pillar, Column, Nomad, SandWall, Oasis, Hoard, Altar, Folk, Basalt, LavaRock, Charred, Obsidian, Ribs, Skull, BasaltWall, Forge, Lava, Bridge, Palisade, Tower, Booty, Standard, Brazier, Yurt, SoulTree, Spire, Pond, Relic, Kiln, Grave, DeadTree, Yew, GraveWall, Crypt, Wayside, Shack }

    /// <summary>Препятствие — «капсула» от A до B с радиусом R. Для дерева A и B совпадают.</summary>
    public class Prop
    {
        public PropKind Kind;
        public V2 A, B;
        public float R, Scale = 1f, Turn;
        /// <summary>Файл модели, если вид предмета его не определяет.</summary>
        public string Model;
    }

    public class HearthDef
    {
        public V2 Pos;
        string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
    }
    public class GateDef { public V2 A, B; public int Index; public V2 Mid { get { return (A + B) * 0.5f; } } }

    /// <summary>Огороженный угол локации. Калитка открывается с уровнем VIP.</summary>
    public class VipZone
    {
        public int Vip;
        string name, whereIs;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public string Where { get { return Lang.T(whereIs); } set { whereIs = value; } }
        public float X0, X1, Y0, Y1;
        /// <summary>Какая граница земель служит северной стеной, см. Map.LineY.</summary>
        public int Line;
        public GateDef Gate;
        public bool Has(float x, float y, float pad = 0) { return x > X0 - pad && y > Y0 - pad && (Line == 0 ? x < X1 + pad && y < Y1 + pad : x < Map.SideX(y, 1) + pad && y < Map.LineY(Line, x) + pad); }
    }

    public class SpawnDef
    {
        public EnemyDef Def;
        public V2 Pos;
        /// <summary>Круг, по которому враг скачет. Есть только у наездников в песках, см. Roamers.cs.</summary>
        public V2[] Round;
    }

    /// <summary>Карта: шесть зон снизу вверх, между ними ворота.</summary>
    public partial class Map
    {
        public const float MinX = -26, MaxX = 26, MinY = -14, MaxY = 262, Zone2 = 36, Zone3 = 80, Zone4 = 123, Zone5 = 168, Zone6 = 212;

        public readonly List<Prop> Props = new List<Prop>();
        public readonly List<HearthDef> Hearths = new List<HearthDef>();
        public readonly List<GateDef> Gates = new List<GateDef>();
        public readonly List<SpawnDef> Spawns = new List<SpawnDef>();
        public readonly List<VipZone> Vips = new List<VipZone>();
        /// <summary>Сундуки с вещами: по два в каждой локации, в стороне от тропы и рядом с опасными зверями.</summary>
        public readonly List<V2> Caches = new List<V2>();
        /// <summary>Места с названиями: чем там бьют враги и что их берёт.</summary>
        public readonly List<Place> Places = new List<Place>();
        /// <summary>Портал в следующий круг: стоит за ареной последнего босса.</summary>
        public readonly V2 Portal = new V2(0, 257.3f);
        /// <summary>Оазис: круглое озеро посреди песков, вброд его не перейти.</summary>
        public static readonly V2 Oasis = new V2(13.5f, 136.5f);
        public const float OasisRadius = 4.2f;
        /// <summary>Тропа, по которой карта ведёт игрока. Вдоль неё не растут деревья.</summary>
        public readonly List<V2> Path = new List<V2>();

        /// <summary>Площадки перед воротами в гору и на погост: на них ничего не растёт.</summary>
        static readonly V2 NorthGate = new V2(0, 166.3f), GraveGate = new V2(0, 210.3f);

        const float Cell = 4f;
        readonly Dictionary<int, List<Prop>> grid = new Dictionary<int, List<Prop>>();
        static readonly List<Prop> none = new List<Prop>();
        readonly Random rng = new Random(20261);

        /// <summary>Середины границ с юга на север: у ворот граница проходит ровно здесь, а дальше изгибается, см. Bounds.cs.</summary>
        public static readonly float[] Edges = { MinY, Zone2, Zone3, Zone4, Zone5, Zone6, MaxY };

        static readonly object building = new object();
        static Map whole;

        /// <summary>
        /// Карта одна на все миры: она строится из одного и того же зерна и потом не меняется, а строить её долго.
        /// Можно позвать заранее из другого потока: кто придёт вторым, дождётся готовой.
        /// </summary>
        public static Map Whole { get { lock (building) return whole ?? (whole = new Map()); } }

        /// <summary>Карта уже построена.</summary>
        public static bool Ready { get { return whole != null; } }

        public Map()
        {
            Path.AddRange(new[]
            {
                new V2(0, -8), new V2(-2, 0), new V2(4, 8), new V2(-3, 17), new V2(3, 26), new V2(0, 36),
                new V2(-6, 44), new V2(5, 53), new V2(9, 62), new V2(-3, 70), new V2(0, 80),
                new V2(7, 88), new V2(-5, 97), new V2(2, 106), new V2(0, 116), new V2(0, 123),
                new V2(-4, 131), new V2(5, 141), new V2(-5, 149), new V2(0, 157), new V2(0, 163),
                new V2(0, 170), new V2(-4, 177), new V2(2, 182), new V2(-2, 186.5f), new V2(-2, 193.5f), new V2(4, 198), new V2(0, 203), new V2(0, 208),
                new V2(0, 214), new V2(3, 220), new V2(-2, 227), new V2(-4, 234), new V2(3, 240), new V2(0, 246), new V2(0, 250), new V2(0, 255),
            });

            Hearths.Add(new HearthDef { Pos = new V2(0, -4), Name = "Лагерь" });
            Hearths.Add(new HearthDef { Pos = new V2(-7, 19), Name = "Лесной очаг" });
            Hearths.Add(new HearthDef { Pos = new V2(-5, 41), Name = "Очаг карьера" });
            Hearths.Add(new HearthDef { Pos = new V2(4, 85), Name = "Очаг перевала" });
            Hearths.Add(new HearthDef { Pos = new V2(-5.5f, 128), Name = "Очаг в песках" });
            Hearths.Add(new HearthDef { Pos = new V2(4.5f, 175), Name = "Очаг у кузницы" });
            Hearths.Add(new HearthDef { Pos = new V2(-5, 218), Name = "Очаг могильщика" });

            // Всё расставляется между прямыми стенами, а изгибает их в самом конце Bow(): так враги и постройки остаются на своих местах
            Border();
            Divider(Zone2, 1, PropKind.Wall);
            Divider(Zone3, 2, PropKind.IceWall);
            Divider(Zone4, 3, PropKind.SandWall);
            Divider(Zone5, 4, PropKind.BasaltWall);
            Divider(Zone6, 5, PropKind.GraveWall);

            // --- Рыжий лес ---
            Group("rabbit", 5, 3, 2, 6); Group("rabbit", 3, -14, 4, 5);
            Group("sheep", 5, -9, 5, 6); Group("sheep", 4, 13, 1, 6);
            Group("grouse", 5, 11, 9, 6); Group("grouse", 3, -18, 12, 4);
            Group("boar", 4, -12, 13, 5); Group("boar", 3, 19, 14, 5);
            Group("deer", 3, 19, 3, 5); Group("deer", 2, -20, 0, 4);
            Group("wolf", 4, 9, 20, 5); Group("wolf", 4, -17, 25, 6);
            Spawn("cage_iskra", -21, -9); Spawn("cage_iskra", 22, 22);
            Spawn("cage_veresk", 9, 14); Spawn("cage_lisa", -19, 27);
            Spawn("bear", 1, 29.5f);
            Camp(9, 14); Camp(-19, 27);

            // --- Старая каменоломня ---
            Group("goat", 5, 9, 43, 6); Group("goat", 4, -17, 58, 6);
            Group("imp", 5, -14, 48, 6); Group("imp", 5, 17, 55, 6);
            Group("imp_archer", 4, 5, 58, 6); Group("imp_archer", 4, -10, 66, 6);
            Group("beetle", 5, 18, 67, 6); Group("beetle", 3, -20, 71, 4);
            Spawn("cage_grom", 21, 60); Spawn("cage_klyk", -21, 64); Spawn("cage_lisa2", 21, 41);
            Spawn("golem", 0, 73.5f);
            Camp(21, 60); Camp(-21, 64);

            // --- Снежный перевал ---
            Group("snowwolf", 5, -11, 91, 6); Group("snowwolf", 4, 17, 99, 6);
            Group("spirit", 5, 14, 90, 6); Group("spirit", 4, -14, 105, 6);
            Group("ram", 5, -3, 93, 6); Group("ram", 4, 9, 102, 5);
            Group("yeti", 3, -19, 97, 5); Group("yeti", 3, 15, 108, 5);
            Spawn("cage_veresk2", -21, 111); Spawn("cage_sever", 22, 104);
            Spawn("frost", 0, 117);
            Camp(-21, 111); Camp(22, 104);

            Scatter();
            VipCorner("Золотая роща", "в каменоломне", 2, PropKind.Wall, 74.4f, Zone3);
            Spawn("gold_goat", 15.4f, 78f); Spawn("gold_goat", 19.5f, 78.3f); Spawn("gold_goat", 23.6f, 78f);
            Spawn("gold_boar", 17.4f, 76.6f); Spawn("gold_boar", 21.6f, 76.6f);
            Spawn("gold_grouse", 14.8f, 76.2f); Spawn("gold_deer", 24.2f, 76.2f);
            VipCorner("Сокровищница", "на перевале", 6, PropKind.IceWall, 114.4f, Zone4);
            Spawn("gold_ram", 15.2f, 120.4f); Spawn("gold_ram", 19.5f, 121f); Spawn("gold_ram", 23.8f, 120.4f);
            Spawn("gold_yeti", 16.6f, 117.4f); Spawn("gold_yeti", 22.6f, 117.4f); Spawn("gold_spirit", 19.5f, 118.6f);
            Desert();
            Shells();
            // Ноги портала, пройти можно только в середину
            for (int side = -1; side <= 1; side += 2) Props.Add(new Prop { Kind = PropKind.Portal, A = Portal + new V2(side * 1.9f, 0), B = Portal + new V2(side * 1.9f, 0), R = 0.6f });
            Hoards();
            Guards();
            for (int i = 0; i < Story.Folk.Length; i++) Props.Add(new Prop { Kind = PropKind.Folk, A = FolkAt(i), B = FolkAt(i), R = 0.35f });
            Mountain();
            Lairs();
            Props.Add(new Prop { Kind = PropKind.SoulTree, A = SoulTree, B = SoulTree, R = 0.75f });
            Spire();
            Landmarks();
            MarkBeasts();
            HotLairs();
            Graves();
            foreach (var p in Props) Insert(p);
            Resettle();
            foreach (var s in Spawns) if (!s.Def.Static && !s.Def.Boss) s.Pos = Resolve(s.Pos, Math.Min(0.7f, s.Def.Radius), Gates.Count, Content.Vips.Length); // никто не стоит в телеге или в стволе
            foreach (var p in Story.Places) Places.Add(Place.Of(p, Spawns));
            foreach (var d in Dens) Places.Add(Place.Of(new PlaceDef { Name = d.Def.name, At = d.Def.At, R = d.Def.R, Rim = 5 }, Spawns));
            Sprout();
            Hamlets();
            Wayside();
            Blocks();
            Enclose();
            Spawn("cage_voron", -13.5f, 239); // последней: в сохранениях враги записаны по номерам
            Bow();
            Roamers();
        }

        /// <summary>Где стоит житель: у своего очага, в круге света.</summary>
        public V2 FolkAt(int i) { return Hearths[Story.Folk[i].Hearth].Pos + Story.Folk[i].Off; }

        /// <summary>Древо душ растёт в первом лагере, напротив костра.</summary>
        public readonly V2 SoulTree = new V2(-4.4f, -1.2f);
        /// <summary>Отряд у Древа, если подошёл ближе.</summary>
        public const float TreeRadius = 2.6f;

        /// <summary>Алтарь Титана стоит у тропы рядом с лагерем: его видно с первой минуты. За ним наполовину ушедший в землю исполин.</summary>
        public readonly V2 Altar = new V2(-2, 8);
        const float AltarRing = 2.9f;

        /// <summary>Где стоит самоцвет: шесть камней кольцом, вход с юга, седьмой во лбу исполина.</summary>
        public V2 AltarStone(int gem)
        {
            if (gem == Content.GemCount - 1) return Altar + new V2(0, 3.1f);
            double a = (gem < 3 ? 126 - gem * 41 : gem * 41 - 79) * Math.PI / 180;
            return Altar + new V2((float)Math.Sin(a) * (gem < 3 ? -1 : 1), (float)Math.Cos(a)) * AltarRing;
        }

        /// <summary>Ставит алтарь и хранителей самоцветов. Хранители добавлены в самый конец списка, чтобы номера врагов в сохранениях не сдвинулись.</summary>
        void Guards()
        {
            // Поляна: деревья и камни уступают место
            Props.RemoveAll(p => p.A.x == p.B.x && p.A.y == p.B.y && (V2.Dist(p.A, Altar) < 4.4f + p.R || V2.Dist(p.A, Altar + new V2(0, 3.4f)) < 2.6f + p.R));
            for (int i = 0; i < Content.GemCount - 1; i++) Props.Add(new Prop { Kind = PropKind.Altar, A = AltarStone(i), B = AltarStone(i), R = 0.42f });
            Props.Add(new Prop { Kind = PropKind.Altar, A = Altar + new V2(-0.9f, 3.6f), B = Altar + new V2(0.9f, 3.6f), R = 0.95f });

            var dice = new Random(20266);
            Guard("guard_deer", -18, 4, 5, dice); Guard("guard_boar", 19, 12, 5, dice);
            Guard("guard_hedgehog", 14, -6, 5, dice); Guard("guard_wolf", -15, 24, 5, dice);
            Guard("guard_imp", -14, 49, 5, dice); Guard("guard_imp_archer", 12, 60, 5, dice); Guard("guard_beetle", 17, 68, 5, dice);
        }

        /// <summary>Переселяет тех, кто стоял стеной на пути новичка. Делается, когда все уже расставлены: остальная карта остаётся какой была.</summary>
        void Resettle()
        {
            // Жуки у дороги, стрелки в глубине: карьер начинается с медленных жуков, а не с обстрела на первом повороте
            Trade("imp_archer", "beetle", new V2(5, 58), new V2(18, 67));
            Move("guard_imp_archer", 18.9f, 71.8f); Move("guard_beetle", 11, 75.5f); // хранители втрое сильнее своих, у дороги им не место
            Move("mark_2", 18, 23.2f); // меченый волк ждёт за холмом, а не посреди стаи: первые волки в игре и без него опасны
            // Первое поле кабанов лежит у второго костра: волк посреди него и меченый кабан рядом добивали новичков у самого огня. Меченый теперь ждёт у восточного поля
            Move("wolf", new V2(-12.3f, 14), new V2(-21.1f, 13.6f));
            Move("mark_0", 23, 16);
            // Задание на мясников вело через весь погост, и отряд гибнул по дороге или готовился к ним полчаса. Теперь бойня у самого входа, а жуки за кругом некроманта
            Trade("butcher", "gravebeetle", new V2(19.5f, 253.5f), new V2(21, 218));
        }

        void Move(string id, float x, float y) { Spawns.Find(s => s.Def.Id == id).Pos = new V2(x, y); }
        void Move(string id, V2 from, V2 to) { Spawns.Find(s => s.Def.Id == id && V2.Dist(s.Pos, from) < 1).Pos = to; }

        /// <summary>Меняет местами двух соседних жильцов: кто стоял у from, уходит к to, и наоборот.</summary>
        void Trade(string id, string other, V2 from, V2 to)
        {
            var here = Spawns.FindAll(s => s.Def.Id == id && V2.Dist(s.Pos, from) < 7);
            var there = Spawns.FindAll(s => s.Def.Id == other && V2.Dist(s.Pos, to) < 7);
            for (int i = 0; i < here.Count && i < there.Count; i++) { V2 p = here[i].Pos; here[i].Pos = there[i].Pos; there[i].Pos = p; }
        }

        void Guard(string id, float x, float y, float radius, Random dice)
        {
            var def = Content.Enemy(id);
            V2 best = new V2(x, y);
            float score = -1;
            var around = Neighbours(best, radius + 4 + def.Radius + 1);
            for (int i = 0; i < 300; i++)
            {
                double a = dice.NextDouble() * Math.PI * 2, r = Math.Sqrt(dice.NextDouble()) * radius;
                var p = new V2(x + (float)(Math.Cos(a) * r), y + (float)(Math.Sin(a) * r));
                if (Math.Abs(p.x) > MaxX - 3 || NearHearth(p, 7) || PathDist(p) < 4) continue;
                // Самое просторное место: и до деревьев, и до соседей
                float room = 4;
                foreach (var o in around) if (Apart(o, p) - o.R - def.Radius < room) room = Math.Min(room, V2.Dist(Closest(o, p), p) - o.R - def.Radius);
                foreach (var s in Spawns) if (Math.Abs(s.Pos.y - p.y) < room + 1.41f) room = Math.Min(room, V2.Dist(s.Pos, p) - 1.4f);
                foreach (var z in Vips) if (z.Has(p.x, p.y, 2)) room = -1;
                if (room > score) { score = room; best = p; }
            }
            Spawns.Add(new SpawnDef { Def = def, Pos = best });
        }

        void Hoards()
        {
            var dice = new Random(20265);
            foreach (var near in new[] { new V2(21, 9), new V2(-21, 21), new V2(22, 51), new V2(-22, 52), new V2(22, 93), new V2(-22, 101), new V2(-22, 142), new V2(21, 155) }) Hoard(near, dice);
        }

        /// <summary>Ставит сундук на ближайшее свободное место у точки. Он твёрдый, как камень.</summary>
        void Hoard(V2 near, Random dice)
        {
            V2 best = near;
            float score = 1e9f;
            var around = Neighbours(near, 6 + 1.7f + 1);
            for (int i = 0; i < 400; i++)
            {
                double a = dice.NextDouble() * Math.PI * 2, r = Math.Sqrt(dice.NextDouble()) * 6;
                var p = near + new V2((float)(Math.Cos(a) * r), (float)(Math.Sin(a) * r));
                if (Math.Abs(p.x) > MaxX - 2.4f || p.y < MinY + 2 || NearSpawn(p, 2.3f) || NearHearth(p, 8) || PathDist(p) < 6 || V2.Dist(p, near) > score) continue;
                bool free = true;
                foreach (var o in around) if (Close(o, p, o.R + 1.7f)) { free = false; break; }
                foreach (var z in Vips) if (z.Has(p.x, p.y, 1.5f)) free = false;
                if (!free) continue;
                best = p;
                score = V2.Dist(p, near);
            }
            Caches.Add(best);
            Props.Add(new Prop { Kind = PropKind.Hoard, A = best, B = best, R = 0.55f });
        }

        /// <summary>
        /// Знойные пески. Враги добавлены в самый конец списка: сохранения помнят врагов по номеру,
        /// поэтому новую локацию нельзя вставлять в середину.
        /// </summary>
        void Desert()
        {
            Props.Add(new Prop { Kind = PropKind.Oasis, A = Oasis, B = Oasis, R = OasisRadius });
            Group("camel", 5, 9, 129, 5); Group("camel", 4, 16, 146, 5);
            Group("varan", 5, -14, 135, 6); Group("varan", 4, 20, 151, 5);
            Group("scorpion", 4, 3, 143, 5); Group("scorpion", 5, -17, 146, 6);
            Group("cactusman", 5, 6, 151, 6); Group("cactusman", 4, -21, 137, 5);
            Group("djinn", 5, 13, 157, 6); Group("djinn", 4, -10, 155, 5);
            Group("tomb", 3, -20, 159, 4); Group("tomb", 3, 21, 161, 4);
            Spawn("cage_yara", -21.5f, 129.5f); Spawn("cage_klyk2", 22, 143.5f);
            Spawn("cage_sever2", -21, 164.5f); Spawn("cage_vikhr", 22, 128);
            Spawn("king", 0, 160.5f);
            Camp(-21.5f, 129.5f, PropKind.Nomad); Camp(22, 128, PropKind.Nomad); Camp(22, 143.5f, PropKind.Nomad);
            ScatterSand(new Random(20264));
        }

        /// <summary>Звери, которые дают три вида брони. Расставлены последними, на свободные места между деревьями и камнями: номера остальных врагов в сохранениях не сдвигаются.</summary>
        void Shells()
        {
            Late("hedgehog", 2, 16, -5, 5); Late("hedgehog", 2, -8, 23, 5);
            Late("turtle", 3, 15, 48, 6); Late("turtle", 2, -12, 57, 5);
            Late("snowowl", 3, 7, 97, 6); Late("snowowl", 2, -8, 109, 5);
            Late("sandturtle", 2, 15, 137, 7); Late("sandturtle", 3, -7, 150, 7);
            Late("sandowl", 3, 10, 147, 6); Late("sandowl", 2, -15, 153, 5);
        }

        void Late(string id, int count, float x, float y, float radius)
        {
            var def = Content.Enemy(id);
            for (int i = 0; i < count; i++)
                for (int attempt = 0; attempt < 200; attempt++)
                {
                    double a = rng.NextDouble() * Math.PI * 2, r = Math.Sqrt(rng.NextDouble()) * radius;
                    var p = new V2(x + (float)(Math.Cos(a) * r), y + (float)(Math.Sin(a) * r));
                    if (Math.Abs(p.x) > MaxX - 3 || NearSpawn(p, 1.9f) || NearHearth(p, 5.5f) || PathDist(p) < 1.6f || OnBridge(p)) continue;
                    bool free = true;
                    foreach (var o in Props) if (Close(o, p, o.R + def.Radius + 0.5f)) { free = false; break; }
                    if (!free) continue;
                    Spawns.Add(new SpawnDef { Def = def, Pos = p });
                    break;
                }
        }

        void Spawn(string id, float x, float y) { Spawns.Add(new SpawnDef { Def = Content.Enemy(id), Pos = new V2(x, y) }); }

        void Group(string id, int count, float x, float y, float radius)
        {
            for (int i = 0; i < count; i++)
                for (int attempt = 0; attempt < 40; attempt++)
                {
                    double a = rng.NextDouble() * Math.PI * 2, r = Math.Sqrt(rng.NextDouble()) * radius;
                    var p = new V2(x + (float)(Math.Cos(a) * r), y + (float)(Math.Sin(a) * r));
                    if (Math.Abs(p.x) > MaxX - 3 || NearSpawn(p, 1.9f) || NearHearth(p, 5.5f) || V2.Dist(p, Oasis) < OasisRadius + 1.4f) continue;
                    Spawns.Add(new SpawnDef { Def = Content.Enemy(id), Pos = p });
                    break;
                }
        }

        void Camp(float x, float y, PropKind tent = PropKind.Tent)
        {
            float side = x > 0 ? 1 : -1;
            Props.Add(new Prop { Kind = tent, A = new V2(x + side * 2.2f, y + 2f), B = new V2(x + side * 2.2f, y + 2f), R = 1.1f, Turn = side * 35 });
            if (tent == PropKind.Tent) Props.Add(new Prop { Kind = PropKind.Cart, A = new V2(x - side * 1.5f, y + 2.8f), B = new V2(x - side * 1.5f, y + 2.8f), R = 0.9f, Turn = side * -20 });
        }

        void Border()
        {
            for (float y = MinY; y < MaxY; y += 6)
            {
                var kind = y < Zone2 ? PropKind.Fence : y < Zone3 ? PropKind.Wall : y < Zone4 ? PropKind.IceWall : y < Zone5 ? PropKind.SandWall : y < Zone6 ? PropKind.BasaltWall : PropKind.GraveWall;
                Wall(kind, MinX, y, MinX, y + 6); Wall(kind, MaxX, y, MaxX, y + 6);
            }
            for (float x = MinX; x < MaxX - 1; x += 6.5f)
            {
                Wall(PropKind.Fence, x, MinY, x + 6.5f, MinY); Wall(PropKind.GraveWall, x, MaxY - 3, x + 6.5f, MaxY - 3);
            }
        }

        void Divider(float y, int index, PropKind kind)
        {
            for (float x = 2.6f; x < MaxX; x += 5.85f)
            {
                float to = Math.Min(MaxX, x + 5.85f);
                Wall(kind, x, y, to, y); Wall(kind, -x, y, -to, y);
            }
            Gates.Add(new GateDef { A = new V2(-2.6f, y), B = new V2(2.6f, y), Index = index });
        }

        /// <summary>Правый верхний угол локации за оградой: стена слева, калитка снизу. Деревья и камни оттуда убираются.</summary>
        void VipCorner(string name, string where, int vip, PropKind wall, float y0, float y1)
        {
            const float x0 = 13f, x1 = MaxX, gate = 19.5f, half = 2.6f;
            var z = new VipZone { Name = name, Where = where, Vip = vip, X0 = x0, X1 = x1, Y0 = y0, Y1 = y1 };
            z.Gate = new GateDef { A = new V2(gate - half, y0), B = new V2(gate + half, y0) };
            Props.RemoveAll(p => p.A.x == p.B.x && p.A.y == p.B.y && (z.Has(p.A.x, p.A.y, p.R + 1.2f) || V2.Dist(p.A, z.Gate.Mid) < p.R + 3.6f));
            Wall(wall, x0, y0, x0, y1);
            Wall(wall, x0, y0, gate - half, y0); Wall(wall, gate + half, y0, x1, y0);
            Vips.Add(z);
        }

        void Wall(PropKind k, float x1, float y1, float x2, float y2) { Props.Add(new Prop { Kind = k, A = new V2(x1, y1), B = new V2(x2, y2), R = 0.5f }); }

        /// <summary>Деревья и камни первых трёх локаций.</summary>
        void Scatter()
        {
            int most = Props.Count + 330;
            for (int i = 0; i < 1500 && Props.Count < most; i++)
            {
                var p = new V2(MinX + 1.5f + (float)rng.NextDouble() * (MaxX - MinX - 3), MinY + 1.5f + (float)rng.NextDouble() * (Zone4 - MinY - 3));
                int zone = Strip(p);
                double roll = rng.NextDouble();
                PropKind kind;
                if (zone == 0) kind = roll < 0.5 ? PropKind.Tree : roll < 0.68 ? PropKind.Pine : roll < 0.84 ? PropKind.Bush : roll < 0.93 ? PropKind.Rock : PropKind.Stump;
                else if (zone == 1) kind = roll < 0.5 ? PropKind.Rock : roll < 0.68 ? PropKind.Stump : roll < 0.86 ? PropKind.Pine : PropKind.Bush;
                else kind = roll < 0.62 ? PropKind.SnowPine : PropKind.SnowRock;

                float scale = 0.8f + (float)rng.NextDouble() * 0.5f;
                float r = kind == PropKind.Rock || kind == PropKind.SnowRock ? 0.8f * scale : kind == PropKind.Bush ? 0.45f : kind == PropKind.Stump ? 0.4f : 0.42f;
                if (PathDist(p) < 2.6f || NearSpawn(p, 1.7f) || NearHearth(p, 4.6f) || Math.Abs(p.y - Zone2) < 2 || Math.Abs(p.y - Zone3) < 2) continue;
                bool boss = false;
                foreach (var s in Spawns) if (s.Def.Boss && Close(s.Pos, p, 6.5f)) boss = true;
                if (boss) continue;
                bool close = false;
                foreach (var o in Props) if (Close(o, p, o.R + r + 1.35f)) { close = true; break; }
                if (close) continue;
                Props.Add(new Prop { Kind = kind, A = p, B = p, R = r, Scale = scale, Turn = (float)rng.NextDouble() * 360 });
            }
        }

        /// <summary>Кактусы, колючие лианы, песчаник и развалины. Пальмы растут кольцом вокруг оазиса.</summary>
        void ScatterSand(Random dice)
        {
            for (int i = 0; i < 12; i++)
            {
                double a = Math.PI * 2 * (i + dice.NextDouble() * 0.5) / 12, far = OasisRadius + 0.9 + dice.NextDouble() * 1.2;
                Plant(PropKind.Palm, Oasis + new V2((float)(Math.Cos(a) * far), (float)(Math.Sin(a) * far)), 0.35f, 0.85f + (float)dice.NextDouble() * 0.35f, dice, 0.7f);
            }
            int most = Props.Count + 92;
            for (int i = 0; i < 1200 && Props.Count < most; i++)
            {
                var p = new V2(MinX + 1.5f + (float)dice.NextDouble() * (MaxX - MinX - 3), Zone4 + 2 + (float)dice.NextDouble() * (Zone5 - Zone4 - 3));
                double roll = dice.NextDouble();
                float scale = 0.8f + (float)dice.NextDouble() * 0.5f;
                if (roll < 0.30) Plant(PropKind.Cactus, p, 0.45f * scale, scale, dice);
                else if (roll < 0.52) Plant(PropKind.SandRock, p, 0.95f * scale, scale, dice);
                else if (roll < 0.70) Plant(PropKind.Thorn, p, 0.95f * scale, scale, dice);
                else if (roll < 0.80) Plant(PropKind.Pillar, p, 0.85f * scale, scale, dice);
                else if (roll < 0.90) Plant(PropKind.Column, p, 0.5f, 0.9f + scale * 0.15f, dice);
                else Plant(PropKind.Palm, p, 0.35f, scale, dice);
            }
        }

        void Plant(PropKind kind, V2 p, float r, float scale, Random dice, float gap = 1.35f)
        {
            if (Math.Abs(p.x) > MaxX - 1.2f || p.y > Zone6 - 1.2f || Math.Abs(p.y - Zone5) < 1.2f || PathDist(p) < 2.7f || NearSpawn(p, 1.7f) || NearHearth(p, 4.6f) || V2.Dist(p, GraveGate) < 5 || V2.Dist(p, NorthGate) < 5) return;
            foreach (var s in Spawns) if (s.Def.Boss && Close(s.Pos, p, 7f)) return;
            foreach (var o in Props) if (Close(o, p, o.R + r + gap)) return;
            Props.Add(new Prop { Kind = kind, A = p, B = p, R = r, Scale = scale, Turn = (float)dice.NextDouble() * 360 });
        }

        /// <summary>Мост и подходы к нему должны быть свободны.</summary>
        static bool OnBridge(V2 p) { foreach (var b in Bridges) if (Math.Abs(p.x - b.x) < 2.6f && Math.Abs(p.y - b.y) < 3.6f) return true; return false; }

        bool NearSpawn(V2 p, float d) { foreach (var s in Spawns) if (Close(s.Pos, p, d)) return true; return false; }
        bool NearHearth(V2 p, float d) { foreach (var h in Hearths) if (Close(h.Pos, p, d)) return true; return false; }

        public float PathDist(V2 p)
        {
            float best = 1e9f, reach = Reach(p);
            for (int i = 1; i < Path.Count; i++)
            {
                V2 a = Path[i - 1], b = Path[i];
                if (Beyond(a, b, p, reach)) continue;
                best = Math.Min(best, V2.Dist(OnSegment(a, b, p), p));
            }
            return best;
        }

        /// <summary>Дальше этого искать тропу незачем: столько до её отрезка на той же широте. Тропа всё время идёт на север.</summary>
        float Reach(V2 p)
        {
            int at = 1;
            while (at < Path.Count - 1 && Path[at].y < p.y) at++;
            return V2.Dist(OnSegment(Path[at - 1], Path[at], p), p) + Spare;
        }

        /// <summary>Отрезок целиком дальше reach по одной широте.</summary>
        static bool Beyond(V2 a, V2 b, V2 p, float reach) { return a.y - p.y > reach && b.y - p.y > reach || p.y - a.y > reach && p.y - b.y > reach; }

        /// <summary>Запас на округление: предмет отбрасывается по одной оси, только если он заведомо дальше.</summary>
        const float Spare = 0.01f;

        /// <summary>
        /// Точки ближе d. Карта вытянута на север, а при расстановке каждое место сверяется со всеми предметами и врагами,
        /// поэтому сначала сравнивается одна широта: почти все соседи отпадают без корня.
        /// </summary>
        static bool Close(V2 a, V2 b, float d)
        {
            float y = a.y - b.y;
            return y < d && y > -d && V2.Dist(a, b) < d;
        }

        /// <summary>
        /// Предметы, которые могут оказаться ближе r к точке. Место ищется перебором сотен точек вокруг одной,
        /// и сверять каждую со всей картой незачем. Порядок тот же, что в общем списке.
        /// </summary>
        List<Prop> Neighbours(V2 at, float r)
        {
            var near = new List<Prop>();
            foreach (var o in Props) if (Apart(o, at) < r + o.R) near.Add(o);
            return near;
        }

        /// <summary>Те, кто живёт не дальше r по широте.</summary>
        List<SpawnDef> Living(V2 at, float r)
        {
            var near = new List<SpawnDef>();
            foreach (var s in Spawns) if (Math.Abs(s.Pos.y - at.y) < r) near.Add(s);
            return near;
        }

        /// <summary>Предмет ближе d к точке.</summary>
        static bool Close(Prop o, V2 p, float d) { return Apart(o, p) < d && V2.Dist(Closest(o, p), p) < d; }

        /// <summary>Ближе этого предмет к точке точно не стоит: расстояние по одной широте.</summary>
        static float Apart(Prop o, V2 p)
        {
            float a = o.A.y - p.y, b = o.B.y - p.y;
            if (a > 0 && b > 0) return (a < b ? a : b) - Spare;
            if (a < 0 && b < 0) return -(a > b ? a : b) - Spare;
            return -Spare;
        }

        public static V2 OnSegment(V2 a, V2 b, V2 p)
        {
            V2 d = b - a;
            float l = d.SqrLen;
            if (l < 1e-6f) return a;
            float t = Math.Max(0, Math.Min(1, V2.Dot(p - a, d) / l));
            return a + d * t;
        }

        public static V2 Closest(Prop o, V2 p) { return OnSegment(o.A, o.B, p); }

        static int Key(int cx, int cy) { return (cx + 500) * 1000 + cy + 500; }

        void Insert(Prop p)
        {
            const float pad = 1.6f;
            int x0 = (int)Math.Floor((Math.Min(p.A.x, p.B.x) - p.R - pad) / Cell), x1 = (int)Math.Floor((Math.Max(p.A.x, p.B.x) + p.R + pad) / Cell);
            int y0 = (int)Math.Floor((Math.Min(p.A.y, p.B.y) - p.R - pad) / Cell), y1 = (int)Math.Floor((Math.Max(p.A.y, p.B.y) + p.R + pad) / Cell);
            for (int x = x0; x <= x1; x++)
                for (int y = y0; y <= y1; y++)
                {
                    List<Prop> list;
                    if (!grid.TryGetValue(Key(x, y), out list)) grid[Key(x, y)] = list = new List<Prop>();
                    list.Add(p);
                }
        }

        /// <summary>Убирает предмет из сетки, порядок остальных не меняется.</summary>
        void Erase(Prop p)
        {
            const float pad = 1.6f;
            int x0 = (int)Math.Floor((Math.Min(p.A.x, p.B.x) - p.R - pad) / Cell), x1 = (int)Math.Floor((Math.Max(p.A.x, p.B.x) + p.R + pad) / Cell);
            int y0 = (int)Math.Floor((Math.Min(p.A.y, p.B.y) - p.R - pad) / Cell), y1 = (int)Math.Floor((Math.Max(p.A.y, p.B.y) + p.R + pad) / Cell);
            List<Prop> list;
            for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) if (grid.TryGetValue(Key(x, y), out list)) list.Remove(p);
        }

        /// <summary>Каменное кольцо костра: внутрь никто не встаёт и не падает.</summary>
        public const float FireRadius = 0.62f;

        /// <summary>Выталкивает круг радиуса r из всех препятствий и закрытых ворот. vip — уровень, с которым открыты калитки VIP-зон.</summary>
        public V2 Resolve(V2 p, float r, int openGates, int vip = 0)
        {
            if (OnArena(p)) return KeepOnArena(p, r);
            for (int pass = 0; pass < 2; pass++)
            {
                List<Prop> near;
                if (!grid.TryGetValue(Key((int)Math.Floor(p.x / Cell), (int)Math.Floor(p.y / Cell)), out near)) near = none;
                bool pier = OnPier(p);
                foreach (var o in near) if (!pier || o.Kind != PropKind.Pond) p = Push(p, r + o.R, Closest(o, p));
                foreach (var z in Vips) if (z.Vip > vip) p = Push(p, r + 0.5f, OnSegment(z.Gate.A, z.Gate.B, p));
                foreach (var g in Gates) if (g.Index > openGates) p = Push(p, r + 0.5f, OnSegment(g.A, g.B, p));
                foreach (var h in Hearths) p = Push(p, r + FireRadius, h.Pos);
            }
            if (bowed) return Keep(p);
            p.x = Math.Max(MinX + 1, Math.Min(MaxX - 1, p.x));
            p.y = Math.Max(MinY + 1, Math.Min(MaxY - 4, p.y));
            return p;
        }

        static V2 Push(V2 p, float min, V2 c)
        {
            V2 d = p - c;
            float l = d.Len;
            if (l >= min) return p;
            if (l < 1e-4f) return new V2(c.x, c.y - min);
            return c + d * (min / l);
        }
    }
}
