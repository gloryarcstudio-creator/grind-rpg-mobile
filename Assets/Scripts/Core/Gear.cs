using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Сундук с вещью, спрятанный в стороне от тропы. Открывается один раз за круг.</summary>
    public class Hoard
    {
        public V2 Pos;
        public bool Open;
    }

    /// <summary>Правила снаряжения: откуда вещи берутся, как растут и чем помогают. Вещь носит ведущий, а сила достаётся всему отряду.</summary>
    public partial class World
    {
        /// <summary>Найденные вещи и сколько копий каждой собрано. Копия поднимает уровень.</summary>
        public readonly Dictionary<string, int> Gear = new Dictionary<string, int>();
        /// <summary>Что надето: по одной вещи на место, null — место пустое.</summary>
        public readonly GearDef[] Worn = new GearDef[Enum.GetValues(typeof(GearSlot)).Length];
        public readonly List<Hoard> Caches = new List<Hoard>();
        /// <summary>У какого сундука стоит отряд, -1 — ни у какого, и насколько он уже открыт.</summary>
        public int AtCache = -1;
        public float CacheProgress;
        int gearHits;
        float roarIn, flareIn;
        /// <summary>Сколько секунд ещё действует набор песков.</summary>
        public float Haste;

        public int GearLevel(string id) { int n; return Gear.TryGetValue(id, out n) ? n : 0; }

        /// <summary>Главная прибавка надетой вещи, доля.</summary>
        public float GearPower(GearSlot slot) { GearDef g = Worn[(int)slot]; return g == null ? 0 : g.Power(GearLevel(g.Id)); }

        /// <summary>Сила особого свойства, если надета вещь с ним, иначе 0.</summary>
        public float GearTraitPower(GearTrait trait)
        {
            foreach (var g in Worn) if (g != null && g.Trait == trait) return g.TraitPower(GearLevel(g.Id));
            return 0;
        }

        /// <summary>Сколько надето вещей этой редкости.</summary>
        public int SetCount(Rarity r) { int n = 0; foreach (var g in Worn) if (g != null && g.Rarity == r) n++; return n; }

        /// <summary>Номер собранного набора или -1.</summary>
        public int SetOn { get { return Worn[0] != null && SetCount(Worn[0].Rarity) == Worn.Length ? (int)Worn[0].Rarity : -1; } }

        bool Has(Rarity r) { return SetOn == (int)r; }

        /// <summary>Как и новые герои, вещи открываются первой победой над боссом.</summary>
        public bool GearOpen(GearDef g) { return g.Boss == null || TimesBeaten(g.Boss) > 0; }

        float BestHit { get { float best = 0; foreach (var u in Party) best = Math.Max(best, Punch(u.Hero)); return best; } }

        /// <summary>Корона песков: раненый отряд бьёт сильнее. Ярость из предложения удваивает удары.</summary>
        float Fury { get { return (Hp < MaxHp * 0.5f ? 1 + GearTraitPower(GearTrait.Fury) : 1) * (Wrath > 0 ? Content.WrathTimes : 1); } }

        // ---------- Получение ----------
        void GainGear(string id, V2 from)
        {
            GearDef g = Content.GearItem(id);
            int level = GearLevel(id);
            if (level >= Content.GearMaxLevel)
            {
                Crystals += Content.GearSpare;
                Emit(new GameEvent { Type = Ev.Crystals, Value = Content.GearSpare, From = from });
                return;
            }
            float part = Hp / MaxHp;
            Gear[id] = level + 1;
            // Пустое место и заметно более сильная вещь надеваются сами, остальное игрок выбирает в окне. Собранный набор сам не распадается, кроме самого простого
            GearDef now = Worn[(int)g.Slot];
            if (now == null || level == 0 && SetOn <= (int)Rarity.Common && g.Power(1) > now.Power(GearLevel(now.Id))) Worn[(int)g.Slot] = g;
            Hp = MaxHp * part;
            Emit(new GameEvent { Type = Ev.GearGained, Id = id, From = from, Value = level + 1, Crit = level == 0 });
        }

        public bool Wear(string id)
        {
            GearDef g = Content.GearItem(id);
            if (GearLevel(id) == 0 || Worn[(int)g.Slot] == g) return false;
            float part = Hp / MaxHp;
            Worn[(int)g.Slot] = g;
            Hp = MaxHp * part;
            return true;
        }

        /// <summary>Надевает набор целиком, если все три вещи уже есть.</summary>
        public bool WearSet(Rarity r)
        {
            foreach (var g in Content.Gear) if (g.Rarity == r && GearLevel(g.Id) == 0) return false;
            bool changed = false;
            foreach (var g in Content.Gear) if (g.Rarity == r) changed |= Wear(g.Id);
            return changed;
        }

        /// <summary>Шанс вещи в сундуке мастера, от 0 до 1. Как и у героев, игрок видит его до покупки.</summary>
        public float GearChance(GearDef g)
        {
            float total = 0;
            foreach (var o in Content.Gear) if (GearOpen(o)) total += Content.GearWeight[(int)o.Rarity];
            return GearOpen(g) ? Content.GearWeight[(int)g.Rarity] / total : 0;
        }

        GearDef RollGear()
        {
            double roll = rng.NextDouble();
            foreach (var g in Content.Gear) { roll -= GearChance(g); if (roll < 0) return g; }
            return Content.Gear[0];
        }

        public bool BuyGear()
        {
            if (Crystals < Content.GearPrice) return false;
            Crystals -= Content.GearPrice;
            GainGear(RollGear().Id, Pos);
            return true;
        }

        /// <summary>Босс всегда оставляет вещь: в первый раз свою, потом любую из открытых.</summary>
        void GearFromBoss(Enemy e)
        {
            if (TimesBeaten(e.Def.Id) == 1)
                foreach (var g in Content.Gear) if (g.Boss == e.Def.Id && g.Trophy) { GainGear(g.Id, e.Pos); return; }
            GainGear(RollGear().Id, e.Pos);
        }

        // ---------- Сундуки на карте ----------
        void PlaceCaches() { foreach (var p in Map.Caches) Caches.Add(new Hoard { Pos = p }); }

        void TickCaches(float dt)
        {
            int near = -1;
            if (!Dead && !InCombat)
                for (int i = 0; i < Caches.Count; i++) if (!Caches[i].Open && V2.Dist(Caches[i].Pos, Pos) < Content.CacheRadius) near = i;
            if (near < 0 || near != AtCache) CacheProgress = 0;
            AtCache = near;
            if (near < 0) return;
            CacheProgress += dt / Content.CacheTime;
            if (CacheProgress < 1) return;
            Hoard c = Caches[near];
            c.Open = true;
            AtCache = -1;
            CacheProgress = 0;
            Emit(new GameEvent { Type = Ev.CacheOpened, Value = near, From = c.Pos });
            int loot = Loot(Content.CacheCrystals);
            Crystals += loot;
            Emit(new GameEvent { Type = Ev.Crystals, Value = loot, From = c.Pos });
            // Первые два сундука леса дают по вещи на пустые места, чтобы снаряжение началось с самого начала игры
            string first = near < Content.CacheFirst.Length ? Content.CacheFirst[near] : null;
            GainGear(first != null && GearLevel(first) == 0 ? first : RollGear().Id, c.Pos);
        }

        // ---------- Свойства в бою ----------
        /// <summary>Каменный щит целиком принимает каждый N-й удар.</summary>
        bool GearBlocks()
        {
            float every = GearTraitPower(GearTrait.Block);
            if (every <= 0 || ++gearHits < (int)Math.Round(every)) return false;
            gearHits = 0;
            SinceFight = 0;
            Emit(new GameEvent { Type = Ev.GearBlocked, From = Pos });
            return true;
        }

        /// <summary>Шипы на панцире ранят того, кто ударил вплотную.</summary>
        void GearPricks(Enemy by)
        {
            float share = GearTraitPower(GearTrait.Thorns);
            if (share > 0 && !Dead) Hurt(by, BestHit * share, DamageType.Melee);
        }

        /// <summary>Зеркальный щит возвращает стрелу или заклинание хозяину.</summary>
        bool GearMirrors(Shot s)
        {
            float chance = GearTraitPower(GearTrait.Mirror);
            if (chance <= 0 || Dead || !s.Owner.Alive || rng.NextDouble() >= chance) return false;
            SinceFight = 0;
            Shots.Add(new Shot { Pet = true, Pos = Pos, Dir = (s.Owner.Pos - Pos).Norm, Speed = 11, Life = 1.6f, Damage = BestHit, Type = s.Owner.Def.Hits, Target = s.Owner, Look = s.Look });
            Emit(new GameEvent { Type = Ev.GearMirrored, From = Pos, To = s.Owner.Pos });
            return true;
        }

        void GearStrikes(Enemy e, bool crit)
        {
            if (crit && Has(Rarity.Rare)) Freeze(e, Content.SetFreeze, true);
            float cold = GearTraitPower(GearTrait.Frost) + TalentPower(Talent.Cold);
            if (cold <= 0 || e.Def.Static) return;
            e.Chill = 2;
            e.ChillBy = e.Def.Boss ? cold * 0.5f : cold;
        }

        /// <summary>Останавливает врага и сбивает его удар: льдом или рёвом. На боссов, клетки и мешки не действует.</summary>
        void Freeze(Enemy e, float time, bool ice)
        {
            if (e.Def.Boss || e.Def.Static || e.Hp <= 0) return;
            if (e.Frozen <= 0) Emit(new GameEvent { Type = Ev.Frozen, Enemy = e, From = e.Pos, Value = time, Crit = ice });
            e.Frozen = Math.Max(e.Frozen, time);
            e.Windup = 0;
        }

        /// <summary>Рёв шлема, огонь драконьего набора и азарт набора песков.</summary>
        void TickGear(float dt)
        {
            Haste = Math.Max(0, Haste - dt);
            roarIn -= dt;
            flareIn -= dt;
            if (!InCombat) return;
            float stun = GearTraitPower(GearTrait.Roar);
            if (stun > 0 && roarIn <= 0 && Hp < MaxHp * Content.RoarBelow)
            {
                roarIn = Content.RoarEvery;
                Emit(new GameEvent { Type = Ev.GearRoared, From = Pos, Value = Content.RoarRadius });
                foreach (var e in Enemies)
                {
                    if (!e.Alive || Closed(e) || V2.Dist(e.Pos, Pos) > Content.RoarRadius + e.Def.Radius) continue;
                    Freeze(e, stun, false);
                    if (e.Def.Boss) { e.Chill = stun; e.ChillBy = Content.RoarSlow; }
                }
            }
            if (!Has(Rarity.Mythic) || flareIn > 0) return;
            bool any = false;
            foreach (var e in Enemies) any |= InFlare(e);
            if (!any) return;
            flareIn = Content.SetWaveEvery;
            Emit(new GameEvent { Type = Ev.SetFlared, From = Pos, Value = Content.SetWaveRadius });
            float hit = BestHit * Content.SetWaveHit;
            foreach (var e in Enemies) if (InFlare(e)) { SinceFight = 0; Scorch(e, hit); }
        }

        /// <summary>Огонь достаёт только тех, кто дерётся, и не будит остальных.</summary>
        bool InFlare(Enemy e) { return e.Alive && e.Angry && !Closed(e) && V2.Dist(e.Pos, Pos) < Content.SetWaveRadius + e.Def.Radius; }

        void GearWins(Enemy e)
        {
            Avenge(e);
            RaiseServant(e);
            if (Has(Rarity.Epic)) Haste = Content.SetHasteTime;
            float heal = Math.Min(MaxHp - Hp, MaxHp * GearTraitPower(GearTrait.Thirst));
            if (heal < 1 || Dead) return;
            Hp += heal;
            Emit(new GameEvent { Type = Ev.Healed, Value = heal, From = Pos, Id = "gear" });
        }

        // ---------- Сохранение ----------
        void SaveGear(System.Text.StringBuilder sb)
        {
            sb.Append(";gear=");
            bool first = true;
            foreach (var kv in Gear) { sb.Append(first ? "" : ",").Append(kv.Key).Append(':').Append(kv.Value); first = false; }
            sb.Append(";worn=");
            for (int i = 0; i < Worn.Length; i++) sb.Append(i > 0 ? "," : "").Append(Worn[i] == null ? "" : Worn[i].Id);
            sb.Append(";loot=");
            foreach (var c in Caches) sb.Append(c.Open ? '1' : '0');
        }

        void LoadGear(Dictionary<string, string> map)
        {
            Gear.Clear();
            Array.Clear(Worn, 0, Worn.Length);
            Servants.Clear();
            foreach (var c in Caches) c.Open = false;
            string list;
            if (!map.TryGetValue("gear", out list))
            {
                // Сохранение из версии без снаряжения: выдаём клинок и трофеи уже побеждённых боссов
                foreach (var g in Content.Gear)
                    if (g.Start || g.Trophy && GearOpen(g)) { Gear[g.Id] = 1; Worn[(int)g.Slot] = g; }
                return;
            }
            var ci = System.Globalization.CultureInfo.InvariantCulture;
            foreach (string s in list.Split(',')) if (s.Length > 0) { string[] kv = s.Split(':'); Content.GearItem(kv[0]); Gear[kv[0]] = int.Parse(kv[1], ci); }
            // Дракон из старого сохранения уже побеждён, а его вещей тогда ещё не было: отдаём трофей сейчас
            foreach (var g in Content.Gear) if (g.Trophy && GearOpen(g) && !Gear.ContainsKey(g.Id)) Gear[g.Id] = 1;
            string[] worn = map["worn"].Split(',');
            for (int i = 0; i < Worn.Length && i < worn.Length; i++) Worn[i] = worn[i].Length > 0 ? Content.GearItem(worn[i]) : null;
            string loot = map["loot"];
            for (int i = 0; i < Caches.Count && i < loot.Length; i++) Caches[i].Open = loot[i] == '1';
        }
    }
}
