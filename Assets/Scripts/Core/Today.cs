using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Что можно успеть за день, кроме обычной охоты.</summary>
    public enum Chore { Kits, Soul, Chest, Tower, Shrines, Camps, Marks, Growths, Bosses, Orders }

    /// <summary>Как сегодня обстоят дела с одним занятием.</summary>
    public struct ChoreDay
    {
        /// <summary>Занятие уже доступно, и сколько раз ещё можно сегодня из скольких.</summary>
        public bool Open;
        public int Ready, All;
        /// <summary>Куда идти. Пусто, если всё решается в окне или идти пока незачем.</summary>
        public V2? At;
    }

    /// <summary>Сколько врагов сегодня в одной земле.</summary>
    public struct LandDay
    {
        /// <summary>Всего на карте, живы сейчас и ещё вернутся сегодня.</summary>
        public int All, Now, Soon;
        /// <summary>Сколько побед осталось до конца дня и сколько их бывает за полный день.</summary>
        public int Left, Full;
        /// <summary>Через сколько секунд вернётся ближайший.</summary>
        public float Next;
        /// <summary>Живых осталась горстка: делать здесь пока нечего.</summary>
        public bool Quiet { get { return All > 0 && Now <= All * Content.QuietShare; } }
    }

    public static partial class Content
    {
        /// <summary>За сколько секунд без игры отряд запасает одну победу с двойной наградой, и сколько их бывает самое большее.</summary>
        public const float RestEach = 600;
        public const int RestMost = 40, RestTimes = 2;
        /// <summary>После какого перерыва игра рассказывает, что изменилось.</summary>
        public const float AwayLong = 600;
        /// <summary>Какая доля врагов земли остаётся в живых, когда она считается опустевшей.</summary>
        public const float QuietShare = 0.12f;
    }

    /// <summary>Перерывы в игре, отдых отряда и счёт того, что осталось на сегодня.</summary>
    public partial class World
    {
        /// <summary>Сколько ближайших побед дадут двойную награду: отряд отдохнул, пока его не было.</summary>
        public int Rested;
        /// <summary>Сколько из них прибавил последний перерыв. За просмотр рекламы столько же дают ещё раз.</summary>
        public int RestGift { get; private set; }
        /// <summary>Сколько секунд длился последний перерыв и сколько врагов за это время вернулось.</summary>
        public float Away { get; private set; }
        public int Returned { get; private set; }
        /// <summary>За время перерыва наступил новый день.</summary>
        public bool DayTurned { get; private set; }

        /// <summary>Игра была свёрнута: враги возвращались и без отряда, а отряд отдыхал.</summary>
        public void Sleep(float seconds)
        {
            Leave(seconds);
            foreach (var e in Enemies)
            {
                if (e.Alive || e.Bare || e.RevivesLeft == 0) continue;
                if (e.RespawnLeft > 0 && e.RespawnLeft <= seconds) Returned++;
                e.RespawnLeft = Math.Max(0, e.RespawnLeft - seconds);
            }
        }

        void Leave(float seconds)
        {
            Away = seconds;
            Returned = 0;
            DayTurned = false;
            int was = Rested;
            Rested = Math.Max(Rested, Math.Min(Content.RestMost, Rested + (int)(seconds / Content.RestEach)));
            RestGift = Rested - was;
        }

        /// <summary>Удваивает отдых после ролика. Один раз за перерыв.</summary>
        public bool RestMore()
        {
            if (RestGift <= 0) return false;
            Rested += RestGift;
            RestGift = 0;
            return true;
        }

        /// <summary>Тратит отдых на эту победу и говорит, во сколько раз больше награда.</summary>
        int Refreshed(Enemy e)
        {
            if (Rested <= 0 || e.Def.Rooted || Content.Steady(e.Gives)) return 1;
            Rested--;
            return Content.RestTimes;
        }

        /// <summary>С этим врагом сегодня можно драться: он на открытой земле и не под замком.</summary>
        bool Huntable(Enemy e) { return !e.Bare && !e.Def.Rooted && !Locked(e) && e.Def.Vip <= Vip && Map.ZoneOf(e.Home) <= OpenGates; }

        public LandDay DayOf(int land)
        {
            var d = new LandDay { Next = float.MaxValue };
            foreach (var e in Enemies)
            {
                if (Map.ZoneOf(e.Home) != land || !Huntable(e)) continue;
                d.All++;
                d.Full += e.Def.PerDay + 1;
                d.Left += e.RevivesLeft + (e.Alive ? 1 : 0);
                if (e.Alive) d.Now++;
                else if (e.RevivesLeft > 0) { d.Soon++; d.Next = Math.Min(d.Next, e.RespawnLeft); }
            }
            return d;
        }

        /// <summary>Хозяин земли: её босс.</summary>
        public Enemy LordOf(int land) { foreach (var b in Lords) if (Map.ZoneOf(b.Home) == land) return b; return null; }

        /// <summary>Занятие идёт в счёт: оно на открытой земле, а если спросили про одну землю, то именно в ней.</summary>
        bool Counts(V2 at, int land) { int z = Map.ZoneOf(at); return z <= OpenGates && (land < 0 || z == land); }

        /// <summary>Как обстоят дела с занятием. land — только в этой земле, -1 — во всех открытых. У подарков дня земли нет.</summary>
        public ChoreDay DayOf(Chore c, int land = -1)
        {
            var d = new ChoreDay { Open = true, All = 1 };
            switch (c)
            {
                case Chore.Kits:
                    d.All = 0;
                    foreach (var s in Content.KitStats) if (KitOpen(s)) { d.All++; if (KitFree(s, 0)) d.Ready++; }
                    return d;
                case Chore.Soul:
                    d.Open = TreeAwake;
                    d.Ready = SoulFree ? 1 : 0;
                    return d;
                case Chore.Chest:
                    d.Open = Vip >= Content.DailyVip;
                    d.Ready = DailyReady ? 1 : 0;
                    return d;
                case Chore.Tower:
                    d.Open = TowerOpen;
                    d.All = Content.TowerTries;
                    d.Ready = FloorLocked ? 0 : TriesLeft;
                    d.All = Math.Max(d.All, d.Ready);
                    if (d.Ready > 0 || TributeReady) d.At = Map.TowerDoor;
                    return d;
                case Chore.Shrines:
                    d.All = 0;
                    for (int i = 0; i < Content.Shrines.Length; i++) if (ShrineOpen(i) && Counts(Content.Shrines[i].Front, land)) Add(ref d, ShrineReady(i), Content.Shrines[i].Front);
                    break;
                case Chore.Camps:
                    d.All = 0;
                    for (int i = 0; i < Map.Dens.Count; i++)
                    {
                        var den = Map.Dens[i];
                        if (Counts(den.Def.At, land)) Add(ref d, !DenBroken(i) && DenLeft(i) > 0, den.Gate + den.Out);
                    }
                    break;
                case Chore.Orders:
                    d.All = 0;
                    foreach (var b in Map.Boards)
                        for (int i = 0; i < Content.BoardSlots && b.Land <= OpenGates && (land < 0 || b.Land == land); i++)
                        {
                            V2 at;
                            bool can = OrderPoint(b.Land, i, out at) && !OrderPaid(b.Land, i);
                            Add(ref d, can, at);
                        }
                    break;
                default:
                    d.All = 0;
                    foreach (var e in Enemies)
                    {
                        bool mine = c == Chore.Growths ? e.Def.Rooted : c == Chore.Marks ? e.Def.Kin != null : e.Def.Boss;
                        if (mine && !e.Bare && Counts(e.Home, land)) Add(ref d, e.Alive, c == Chore.Bosses ? e.Home + new V2(0, -6) : e.Pos);
                    }
                    break;
            }
            d.Open = d.All > 0;
            return d;
        }

        /// <summary>Считает место и запоминает ближайшее из готовых.</summary>
        void Add(ref ChoreDay d, bool ready, V2 at)
        {
            d.All++;
            if (!ready) return;
            d.Ready++;
            if (!d.At.HasValue || V2.Dist(at, Pos) < V2.Dist(d.At.Value, Pos)) d.At = at;
        }

        /// <summary>Сколько подарков ждёт прямо сейчас: наборы, душа, сундук и дань башни.</summary>
        public int GiftsReady { get { return DayOf(Chore.Kits).Ready + (SoulFree ? 1 : 0) + (DailyReady ? 1 : 0) + (TributeReady ? 1 : 0); } }

        /// <summary>В какой из открытых земель сейчас больше всего врагов, кроме этой.</summary>
        public int BusiestLand(int but)
        {
            int best = -1, most = 0;
            for (int i = 0; i <= OpenGates && i < Map.Gates.Count + 1; i++)
            {
                if (i == but) continue;
                var d = DayOf(i);
                if (!d.Quiet && d.Now >= most) { most = d.Now; best = i; } // при равенстве лучше дальняя: там награды больше
            }
            return best;
        }

        void SaveRest(System.Text.StringBuilder sb) { sb.Append(";rest=").Append(Rested); }

        void LoadRest(Dictionary<string, string> map)
        {
            string s;
            Rested = map.TryGetValue("rest", out s) ? int.Parse(s, System.Globalization.CultureInfo.InvariantCulture) : 0;
        }
    }
}
