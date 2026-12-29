using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Посёлок в земле: имя, место у очага и что в нём стоит. Доска заказов всегда первая.</summary>
    public class HamletDef
    {
        string name;
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public V2 Near;
    }

    /// <summary>Доска заказов на карте: где стоит и где у неё останавливается отряд.</summary>
    public class Board
    {
        public int Land;
        public V2 At, Front;
        public float Turn;
    }

    /// <summary>Листок на доске: кого и сколько победить и что за это дадут.</summary>
    public class Order
    {
        /// <summary>Разыскивается один особый зверь, а не сколько-нибудь обычных.</summary>
        public bool Beast;
        public EnemyDef Prey;
        /// <summary>Кличка разыскиваемого.</summary>
        public string Name;
        public int Need, Crystals;
        public Stat Stat;
        public float Amount;
    }

    public static partial class Content
    {
        public static readonly HamletDef[] Hamlets =
        {
            new HamletDef { Name = "Опушка", Near = new V2(-1, 17) },
            new HamletDef { Name = "Каменный хутор", Near = new V2(0.5f, 46) },
            new HamletDef { Name = "Зимовье", Near = new V2(9, 90) },
            new HamletDef { Name = "Глиняный двор", Near = new V2(-6.5f, 135) },
            new HamletDef { Name = "Кузнечный ряд", Near = new V2(0, 182) },
            new HamletDef { Name = "Сторожка", Near = new V2(-3.5f, 229) },
        };

        /// <summary>Сколько листков на доске. Последний всегда про разыскиваемого зверя.</summary>
        public const int BoardSlots = 3, BeastSlot = 2;
        /// <summary>Насколько близко к доске нужно подойти, чтобы прочитать листки.</summary>
        public const float BoardRadius = 1.1f;
        /// <summary>Какую долю дневного запаса зверей просит заказ, самое меньшее и самое большее.</summary>
        public const float OrderShare = 0.28f;
        public const int OrderLeast = 4, OrderMost = 12;
        /// <summary>Награда за обычный заказ: столько же, сколько дала бы ещё половина этих побед. За разыскиваемого столько побед сразу.</summary>
        public const float OrderPay = 0.5f, BeastPay = 8;
        /// <summary>Насколько разыскиваемый крепче и злее обычного.</summary>
        public const float BeastHp = 3f, BeastDamage = 1.25f;
        /// <summary>Сколько двойных побед дарит посёлок, когда на доске не осталось листков.</summary>
        public const int BoardRest = 5;

        /// <summary>Клички без рода: подходят и волку, и саламандре.</summary>
        static readonly string[] Nicknames =
        {
            "Рваное Ухо", "Красный Глаз", "Старый Шрам", "Чёрная Метка", "Кривой Клык", "Тихий Ужас", "Железный Бок", "Злой Рок", "Белая Беда", "Лихая Тень", "Сломанный Коготь", "Гроза Дорог",
        };

        /// <summary>Кличка. Шаг в пять имён между землями: в один день клички не повторяются.</summary>
        public static string Nickname(uint dice) { return Lang.T(Nicknames[dice % (uint)Nicknames.Length]); }
    }

    public partial class Map
    {
        public readonly List<Board> Boards = new List<Board>();

        static readonly Item[][] Homes =
        {
            new[] { new Item("house0", 4.2f, 15.6f, 1.35f, 0.55f), new Item("board0", 0.4f, 17.6f, 0.28f, 0.62f), new Item("shed0", 3.5f, 20.5f, 0.75f, 0.45f), new Item("barrels0", 2, 15, 0.5f), new Item("garden0", 6.5f, 17, 0.7f, 0.5f) },
            new[] { new Item("house1", 0.8f, 45.4f, 1.35f, 0.55f), new Item("board1", -0.4f, 42.4f, 0.28f, 0.62f), new Item("shed1", 3, 49, 0.75f, 0.45f), new Item("barrels0", 2.5f, 43.5f, 0.5f) },
            new[] { new Item("house2", 10, 89.6f, 1.35f, 0.55f), new Item("board2", 8.8f, 86.8f, 0.28f, 0.62f), new Item("shed2", 8, 93, 0.75f, 0.45f), new Item("barrels0", 11.5f, 87, 0.5f) },
            new[] { new Item("house3", -8.4f, 134.6f, 1.35f, 0.55f), new Item("board3", -5.6f, 133.8f, 0.28f, 0.62f), new Item("shed3", -6, 138, 0.75f, 0.45f), new Item("jars0", -9, 132, 0.5f) },
            new[] { new Item("house4", -4.8f, 183.2f, 1.35f, 0.55f), new Item("board4", -6.4f, 180.4f, 0.28f, 0.62f), new Item("barrels1", -5, 181, 0.5f), new Item("shed4", -5, 187, 0.75f, 0.45f) },
            new[] { new Item("house5", -4.4f, 223.8f, 1.35f, 0.55f), new Item("board5", -1.6f, 222.8f, 0.28f, 0.62f), new Item("shed5", -6, 227, 0.75f, 0.45f), new Item("barrels0", -5.5f, 221.5f, 0.5f) },
        };

        /// <summary>
        /// Посёлки у очагов: дом, доска заказов у самой дороги, сарай и пожитки. Ставятся после всех врагов,
        /// поэтому номера в сохранениях не сдвигаются. Фасады смотрят на юг, к камере.
        /// </summary>
        void Hamlets()
        {
            var dice = new Random(20261);
            for (int land = 0; land < Homes.Length; land++)
                foreach (var item in Homes[land])
                {
                    bool board = item.Model.StartsWith("board");
                    Prop best = null;
                    float score = 1e9f;
                    var around = Neighbours(item.Near, Span(6, item) + 2);
                    var living = Living(item.Near, Span(6, item) + 12);
                    for (int i = 0; i < 1400; i++)
                    {
                        double a = dice.NextDouble() * Math.PI * 2, r = dice.NextDouble();
                        var p = item.Near + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * (float)(r * r * 6);
                        // Дом чуть повёрнут к дороге, но дверь всегда видно
                        float turn = Math.Max(-1, Math.Min(1, (NearPath(p).x - p.x) * 0.3f)) * -14 + ((float)dice.NextDouble() - 0.5f) * 8;
                        double rad = turn * Math.PI / 180;
                        V2 axis = new V2((float)Math.Cos(rad), -(float)Math.Sin(rad)) * item.Half, front = p + new V2(-(float)Math.Sin(rad), -(float)Math.Cos(rad)) * 1.3f;
                        var prop = new Prop { Kind = PropKind.Wayside, Model = item.Model, A = p - axis, B = p + axis, R = item.R, Turn = turn };
                        float way = Math.Min(PathDist(prop.A), Math.Min(PathDist(prop.B), PathDist(p))) - item.R - Pavement;
                        if (way < 0.2f || Strip(p) != land) continue;
                        float bad = V2.Dist(p, item.Near);
                        if (bad > score || !Vacant(prop, around, living, true)) continue;
                        // Перед доской остаётся место, где отряд читает листки: не на дороге, но рядом с ней
                        if (board && (PathDist(front) < Pavement + 0.8f || PathDist(front) > 4.6f || !Vacant(Reading(front), around, living, true))) continue;
                        if (!board && Boards.Count > land && V2.Dist(p, Boards[land].Front) < item.R + item.Half + 1.5f) continue;
                        foreach (var o in around) if (Crowded(prop, o) && Soft(o)) bad += 0.3f;
                        if (board) foreach (var s in living) if (s.Def.Aggro > 0 && Close(s.Pos, front, s.Def.Aggro + 0.6f)) bad += 2; // за чтением никто не нападает
                        if (bad > score) continue;
                        best = prop;
                        score = bad;
                    }
                    if (best == null) continue;
                    if (board)
                    {
                        double rad = best.Turn * Math.PI / 180;
                        V2 at = (best.A + best.B) * 0.5f, face = new V2(-(float)Math.Sin(rad), -(float)Math.Cos(rad));
                        Boards.Add(new Board { Land = land, At = at, Turn = best.Turn, Front = at + face * 1.3f });
                        Yield(Reading(at + face * 1.3f));
                    }
                    Yield(best);
                    Props.Add(best);
                    Insert(best);
                }
        }

        static Prop Reading(V2 at) { return new Prop { Kind = PropKind.Wayside, A = at, B = at, R = 0.5f }; }

        /// <summary>Дому уступают и надгробия, и чёрные камни горы.</summary>
        static bool Soft(Prop p) { return Wild(p) || p.Kind == PropKind.Grave || p.Kind == PropKind.DeadTree || p.Kind == PropKind.Yew; }

        /// <summary>Дерево, куст или камень на этом месте уступает.</summary>
        void Yield(Prop place, bool wild = true)
        {
            for (int i = Props.Count - 1; i >= 0; i--)
            {
                Prop o = Props[i];
                if (!(wild ? Soft(o) : Natural(o)) || !Crowded(place, o)) continue;
                Props.RemoveAt(i);
                Erase(o);
            }
        }
    }

    /// <summary>
    /// Заказы посёлков. Каждый день на каждой доске новые листки: два просят победить сколько-нибудь зверей этой земли,
    /// третий разыскивает одного, крепче и злее прочих. Листки зависят только от дня и круга, поэтому хранится лишь счёт.
    /// </summary>
    public partial class World
    {
        readonly Order[] orders = new Order[Content.Hamlets.Length * Content.BoardSlots];
        readonly int[] orderWon = new int[Content.Hamlets.Length * Content.BoardSlots];
        readonly bool[] orderPaid = new bool[Content.Hamlets.Length * Content.BoardSlots];
        readonly bool[] boardRead = new bool[Content.Hamlets.Length];
        readonly int[] beasts = { -1, -1, -1, -1, -1, -1 };
        int orderDay = -1, orderCircle = -1;

        /// <summary>У какой доски стоит отряд, -1 — ни у какой.</summary>
        public int AtBoard
        {
            get
            {
                if (Dead || InTower || InCombat || IsTitan) return -1;
                foreach (var b in Map.Boards) if (V2.Dist(b.Front, Pos) < Content.BoardRadius) return b.Land;
                return -1;
            }
        }

        /// <summary>Листки этой доски сегодня уже прочитаны: заказы взяты.</summary>
        public bool BoardRead(int land) { return boardRead[land]; }
        public bool OrderPaid(int land, int slot) { return orderPaid[land * Content.BoardSlots + slot]; }
        public int OrderWon(int land, int slot) { return Math.Min(orderWon[land * Content.BoardSlots + slot], OrderAt(land, slot).Need); }

        /// <summary>Сколько листков на доске ещё не выполнено.</summary>
        public int OrdersLeft(int land)
        {
            int n = 0;
            for (int i = 0; i < Content.BoardSlots; i++) if (!OrderPaid(land, i)) n++;
            return n;
        }

        public Order OrderAt(int land, int slot)
        {
            if (orderDay != Day || orderCircle != Circle) WriteOrders();
            Order o = orders[land * Content.BoardSlots + slot];
            // Характеристика могла набраться до потолка, поэтому награда считается каждый раз заново
            bool spare = StatFull(o.Prey.Stat);
            o.Stat = spare ? Stat.Hp : o.Prey.Stat;
            bool steady = Content.Steady(o.Stat);
            float times = o.Beast ? Content.BeastPay * (steady ? 0.5f : 1) : o.Need * Content.OrderPay;
            o.Amount = Content.CircleAmount(o.Prey, spare, Circle) * times * (Fast && !steady ? Pace.FastGain : 1);
            if (!steady && o.Stat != Stat.Regen) o.Amount = Math.Max(1, (float)Math.Round(o.Amount));
            return o;
        }

        static uint Mix(int a, int b, int c, int d)
        {
            uint h = 2166136261;
            foreach (int k in new[] { a, b, c, d }) { h = (h ^ (uint)k) * 16777619; h ^= h >> 13; }
            h *= 2654435761;
            return h ^ h >> 16;
        }

        /// <summary>Такого зверя могут заказать: он живёт на воле и не спрятан ни за замком, ни за калиткой VIP.</summary>
        static bool Orderable(EnemyDef d) { return !d.Boss && !d.Static && !d.Rooted && d.Hero == null && d.Kin == null && d.Vip == 0 && d.Gem == 0 && d.Den == 0; }

        void WriteOrders()
        {
            orderDay = Day;
            orderCircle = Circle;
            for (int land = 0; land < Content.Hamlets.Length; land++)
            {
                var kinds = new List<EnemyDef>();
                var stock = new Dictionary<EnemyDef, int>();
                foreach (var s in Map.Spawns)
                {
                    if (Map.ZoneOf(s.Pos) != land || !Orderable(s.Def)) continue;
                    if (!stock.ContainsKey(s.Def)) { stock[s.Def] = 0; kinds.Add(s.Def); }
                    stock[s.Def] += s.Def.PerDay + 1;
                }
                // Разыскивают того, кто умеет дать сдачи, остальные листки про других зверей
                var fierce = kinds.FindAll(k => k.Damage > 0);
                EnemyDef beast = fierce[(int)(Mix(Day, land, Circle, 7) % (uint)fierce.Count)];
                orders[land * Content.BoardSlots + Content.BeastSlot] = new Order { Beast = true, Prey = beast, Name = Content.Nickname(Mix(Day, 0, Circle, 11) % 1000 + (uint)land * 5), Need = 1, Crystals = 6 + land * 2 };
                kinds.Remove(beast);
                for (int slot = 0; slot < Content.BeastSlot; slot++)
                {
                    int k = (int)(Mix(Day, land, Circle, slot) % (uint)kinds.Count);
                    EnemyDef prey = kinds[k];
                    kinds.RemoveAt(k);
                    int need = Math.Max(Content.OrderLeast, Math.Min(Content.OrderMost, (int)Math.Round(stock[prey] * Content.OrderShare)));
                    orders[land * Content.BoardSlots + slot] = new Order { Prey = prey, Need = need, Crystals = 3 };
                }
            }
        }

        /// <summary>Отряд прочитал доску: заказы взяты, а разыскиваемый зверь выходит на охоту.</summary>
        public void ReadBoard(int land)
        {
            if (boardRead[land]) return;
            OrderAt(land, 0);
            boardRead[land] = true;
            Beast(land);
            Settle(land); // часть могла быть выполнена ещё до доски
        }

        /// <summary>Разыскиваемый зверь этой доски, если он сейчас бродит или ещё вернётся сегодня.</summary>
        public Enemy BeastOf(int land) { return boardRead[land] && !OrderPaid(land, Content.BeastSlot) && beasts[land] >= 0 ? Enemies[beasts[land]] : null; }

        /// <summary>Выбирает, кем станет разыскиваемый: по дню, но сначала среди тех, кто жив и не дерётся.</summary>
        void Beast(int land)
        {
            EnemyDef prey = OrderAt(land, Content.BeastSlot).Prey;
            var all = new List<Enemy>();
            foreach (var e in Enemies) if (e.Def == prey && !e.Bare && Map.ZoneOf(e.Home) == land) all.Add(e);
            int first = (int)(Mix(Day, land, Circle, 13) % (uint)all.Count);
            Enemy best = null;
            for (int pass = 0; pass < 2 && best == null; pass++)
                for (int i = 0; i < all.Count && best == null; i++)
                {
                    Enemy e = all[(first + i) % all.Count];
                    if (pass == 0 ? e.Alive && !e.Angry && V2.Dist(e.Pos, Pos) > 6 : e.Alive || e.RevivesLeft > 0) best = e;
                }
            beasts[land] = best == null ? -1 : best.Index;
            if (best == null || !best.Alive || best.Angry) return; // станет разыскиваемым, когда вернётся
            Size(best);
            best.Hp = best.MaxHp;
        }

        /// <summary>Этого зверя разыскивают прямо сейчас.</summary>
        bool Sought(Enemy e)
        {
            if (e.Bare) return false;
            int land = Map.ZoneOf(e.Home);
            return land >= 0 && land < beasts.Length && beasts[land] == e.Index && boardRead[land] && !OrderPaid(land, Content.BeastSlot);
        }

        void OrderWins(Enemy e)
        {
            int land = Map.ZoneOf(e.Home);
            if (land < 0 || land >= boardRead.Length || e.Def.Boss) return;
            string kin = e.Def.Kin ?? e.Def.Id;
            for (int slot = 0; slot < Content.BoardSlots; slot++)
            {
                Order o = OrderAt(land, slot);
                if (o.Beast ? e.Wanted : o.Prey.Id == kin) orderWon[land * Content.BoardSlots + slot]++;
            }
            e.Wanted = false;
            if (boardRead[land]) Settle(land);
        }

        /// <summary>Платит за всё, что выполнено.</summary>
        void Settle(int land)
        {
            bool paid = false;
            for (int slot = 0; slot < Content.BoardSlots; slot++)
            {
                Order o = OrderAt(land, slot);
                if (OrderPaid(land, slot) || OrderWon(land, slot) < o.Need) continue;
                orderPaid[land * Content.BoardSlots + slot] = paid = true;
                int gems = Loot(o.Crystals);
                Crystals += gems;
                Emit(new GameEvent { Type = Ev.OrderDone, Unit = land, To = new V2(slot, 0), Value = gems, From = Pos });
                AddStat(o.Stat, o.Amount, Pos);
            }
            if (!paid || OrdersLeft(land) > 0) return;
            Rested = Math.Min(Content.RestMost, Rested + Content.BoardRest);
            Emit(new GameEvent { Type = Ev.BoardDone, Unit = land, Value = Content.BoardRest, From = Pos });
        }

        /// <summary>Куда идти за этим заказом: к доске, пока её не читали, потом к ближайшему подходящему зверю.</summary>
        public bool OrderPoint(int land, int slot, out V2 point)
        {
            point = Pos;
            if (!boardRead[land]) { foreach (var b in Map.Boards) if (b.Land == land) { point = b.Front; return true; } return false; }
            Enemy e = OrderPrey(land, slot);
            if (e == null) return false;
            point = e.Alive ? e.Pos : e.Home;
            return true;
        }

        /// <summary>Ближайший зверь для заказа. Живые раньше тех, кто ещё вернётся. null — сегодня больше никого.</summary>
        public Enemy OrderPrey(int land, int slot)
        {
            Order o = OrderAt(land, slot);
            if (OrderPaid(land, slot)) return null;
            if (o.Beast) return BeastOf(land);
            Enemy best = null;
            float near = 1e9f;
            foreach (var e in Enemies)
            {
                if ((e.Def.Kin ?? e.Def.Id) != o.Prey.Id || !Huntable(e) || Map.ZoneOf(e.Home) != land || !e.Alive && e.RevivesLeft == 0) continue;
                float d = V2.Dist(e.Pos, Pos) + (e.Alive ? 0 : 500 + e.RespawnLeft);
                if (d >= near) continue;
                near = d;
                best = e;
            }
            return best;
        }

        /// <summary>Новый день или круг: старые листки сняты, разыскиваемые снова обычные звери.</summary>
        void NewOrders()
        {
            Array.Clear(orderWon, 0, orderWon.Length);
            Array.Clear(orderPaid, 0, orderPaid.Length);
            Array.Clear(boardRead, 0, boardRead.Length);
            for (int i = 0; i < beasts.Length; i++) beasts[i] = -1;
            foreach (var e in Enemies)
            {
                if (!e.Wanted) continue;
                e.Wanted = false;
                if (!e.Alive) continue;
                Size(e);
                e.Hp = Math.Min(e.Hp, e.MaxHp);
            }
        }

        void SaveOrders(System.Text.StringBuilder sb)
        {
            sb.Append(";orders=");
            for (int land = 0; land < boardRead.Length; land++)
            {
                sb.Append(land > 0 ? "," : "").Append(boardRead[land] ? 1 : 0).Append(':').Append(beasts[land]);
                for (int slot = 0; slot < Content.BoardSlots; slot++) sb.Append(':').Append(orderWon[land * Content.BoardSlots + slot]).Append(OrderPaid(land, slot) ? "+" : "");
            }
        }

        /// <summary>Счёт заказов. В сохранениях до версии 47 досок не было, там всё с начала.</summary>
        void LoadOrders(Dictionary<string, string> map)
        {
            NewOrders();
            string s;
            if (!map.TryGetValue("orders", out s)) return;
            var c = System.Globalization.CultureInfo.InvariantCulture;
            string[] all = s.Split(',');
            for (int land = 0; land < boardRead.Length && land < all.Length; land++)
            {
                string[] n = all[land].Split(':');
                boardRead[land] = n[0] == "1";
                beasts[land] = Math.Min(int.Parse(n[1], c), Enemies.Count - 1);
                for (int slot = 0; slot < Content.BoardSlots && slot + 2 < n.Length; slot++)
                {
                    int i = land * Content.BoardSlots + slot;
                    orderPaid[i] = n[slot + 2].EndsWith("+");
                    orderWon[i] = int.Parse(n[slot + 2].TrimEnd('+'), c);
                }
            }
        }
    }
}
