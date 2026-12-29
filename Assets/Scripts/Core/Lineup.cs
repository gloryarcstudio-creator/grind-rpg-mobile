using System;
using System.Collections.Generic;

namespace Ember.Core
{
    public static partial class Content
    {
        public const int Lands = 6;
        /// <summary>Какая доля боёв земли приходится на босса, когда мы сравниваем отряды.</summary>
        public const float BossWeight = 0.25f;
        /// <summary>С какой разницы отряд считается заметно лучше: тогда на кнопке отряда загорается точка.</summary>
        public const float BetterBy = 1.1f;
        /// <summary>Знак «силён» или «слаб» у героя появляется, когда земля меняет его урон хотя бы на столько.</summary>
        public const float SuitsBy = 0.06f;
    }

    /// <summary>Состав отряда: замена героя, сила любого состава против врагов земли и лучший отряд.</summary>
    public partial class World
    {
        /// <summary>Враги одной земли, которых одинаково берёт каждый вид оружия.</summary>
        class Prey { public float[] Versus; public bool Boss; public float Weight; }

        List<Prey>[] prey;

        /// <summary>Земля, где идёт отряд. В башне это та, из которой в неё вошли.</summary>
        public int LandNow { get { return Land >= 0 ? Land : Map.ZoneOf(Pos); } }

        List<Prey> PreyOf(int land)
        {
            if (prey == null)
            {
                prey = new List<Prey>[Content.Lands];
                for (int i = 0; i < prey.Length; i++) prey[i] = new List<Prey>();
                foreach (var e in Enemies)
                {
                    EnemyDef d = e.Def;
                    if (d.Static || d.Damage <= 0 || d.Vip > 0) continue;
                    var all = prey[Map.ZoneOf(e.Home)];
                    Prey p = all.Find(x => x.Boss == d.Boss && x.Versus[0] == d.VsMelee && x.Versus[1] == d.VsRanged && x.Versus[2] == d.VsMagic);
                    if (p == null) all.Add(p = new Prey { Versus = new[] { d.VsMelee, d.VsRanged, d.VsMagic }, Boss = d.Boss });
                    p.Weight++;
                }
                foreach (var all in prey)
                {
                    float mobs = 0, bosses = 0;
                    foreach (var p in all) if (p.Boss) bosses += p.Weight; else mobs += p.Weight;
                    foreach (var p in all) p.Weight *= p.Boss ? Content.BossWeight / bosses : (bosses > 0 ? 1 - Content.BossWeight : 1) / mobs;
                }
            }
            return prey[land];
        }

        /// <summary>Во сколько раз земля усиливает или ослабляет этот вид оружия.</summary>
        public float LandVersus(int land, DamageType type)
        {
            float sum = 0, all = 0;
            foreach (var p in PreyOf(land)) { sum += p.Versus[(int)type] * p.Weight; all += p.Weight; }
            return all > 0 ? sum / all : 1;
        }

        /// <summary>Герой, посчитанный один раз: в переборе составов он встречается сотни раз.</summary>
        class Fighter { public HeroDef Def; public float Hit, Dps, Gift; }

        Fighter Measure(HeroDef h)
        {
            var f = new Fighter { Def = h, Hit = HeroDamage(h), Gift = StarsOf(h) >= Content.StarTalent ? h.TalentValue : 0 };
            f.Dps = f.Hit / Reload(h);
            if (!Ascended(h)) return f;
            CrownDef crown = Content.CrownOf(h.Crown);
            f.Dps *= 1 + crown.Power * crown.Hits / Content.CrownEvery;
            return f;
        }

        List<Fighter> Measure(IEnumerable<string> ids)
        {
            var who = new List<Fighter>();
            foreach (string id in ids) who.Add(Measure(Content.Hero(id)));
            return who;
        }

        static float Gift(List<Fighter> who, Talent t)
        {
            for (int i = 0; i < who.Count; i++) if (who[i].Def.Talent == t) return who[i].Gift;
            return 0;
        }

        /// <summary>Сколько урона в секунду этот состав наносит врагам земли, вместе с талантами и коронными приёмами.</summary>
        float Damage(List<Fighter> who, int land)
        {
            float burn = Gift(who, Talent.Burn), hunter = Gift(who, Talent.Hunter), breaker = Gift(who, Talent.Breaker), ambush = Gift(who, Talent.Ambush);
            float chance = CritChance - TalentPower(Talent.Eye) + Gift(who, Talent.Eye), time = 0;
            foreach (var p in PreyOf(land))
            {
                float dps = 0, top = 0;
                for (int i = 0; i < who.Count; i++)
                {
                    float v = p.Versus[(int)who[i].Def.Type];
                    if (v > 1) v *= 1 + breaker;
                    top = Math.Max(top, who[i].Hit * v);
                    dps += who[i].Dps * v;
                }
                dps += top * burn / Content.BurnTime; // огонь не складывается: горит самый сильный удар
                if (p.Boss) dps *= 1 + hunter;
                dps /= Content.AmbushAbove + (1 - Content.AmbushAbove) / (1 + ambush); // засада помогает только на первой части здоровья
                time += p.Weight / Math.Max(0.001f, dps);
            }
            return time <= 0 ? 0 : (1 + Math.Min(1, chance) * (CritTimes - 1)) / time;
        }

        /// <summary>Оценка состава: урон врагам земли и польза талантов, которые урона не добавляют.</summary>
        float Score(List<Fighter> who, int land)
        {
            float help = 1;
            for (int i = 0; i < who.Count; i++)
                switch (who[i].Def.Talent)
                {
                    case Talent.Heart: case Talent.Rock: help += who[i].Gift * 0.6f; break;
                    case Talent.Cold: help += who[i].Gift * 0.3f; break;
                    case Talent.Grove: case Talent.Wind: case Talent.Fortune: help += who[i].Gift * 0.2f; break;
                    case Talent.Reaper: help += who[i].Gift * (1 - Content.BossWeight); break;
                }
            return Damage(who, land) * help;
        }

        public float LineupDamage(IEnumerable<string> ids, int land) { return Damage(Measure(ids), land); }
        public float LineupScore(IEnumerable<string> ids, int land) { return Score(Measure(ids), land); }
        /// <summary>Урон нынешнего отряда врагам земли за секунду.</summary>
        public float TeamDamage(int land) { return LineupDamage(Team, land); }

        /// <summary>Лучший отряд для земли из тех, кто уже пришёл. Перебираем все составы: их не больше нескольких сотен.</summary>
        public List<string> BestTeam(int land)
        {
            var have = new List<Fighter>();
            foreach (var h in Content.Heroes) if (CopiesOf(h.Id) > 0) have.Add(Measure(h));
            int size = Math.Min(TeamSize, have.Count);
            var best = new List<string>(Team);
            float top = Team.Count == size ? LineupScore(Team, land) * 1.0001f : 0;
            Try(have, 0, size, land, new List<Fighter>(), ref best, ref top);
            return Keep(best);
        }

        void Try(List<Fighter> have, int from, int size, int land, List<Fighter> pick, ref List<string> best, ref float top)
        {
            if (pick.Count == size)
            {
                float score = Score(pick, land);
                if (score <= top) return;
                top = score;
                best = new List<string>();
                foreach (var f in pick) best.Add(f.Def.Id);
                return;
            }
            for (int i = from; i <= have.Count - (size - pick.Count); i++)
            {
                pick.Add(have[i]);
                Try(have, i + 1, size, land, pick, ref best, ref top);
                pick.RemoveAt(pick.Count - 1);
            }
        }

        /// <summary>Те, кто остаётся в отряде, сохраняют свои места, новички встают на освободившиеся.</summary>
        List<string> Keep(List<string> next)
        {
            var fresh = new List<string>(); var team = new List<string>();
            foreach (string id in next) if (!Team.Contains(id)) fresh.Add(id);
            foreach (string id in Team)
            {
                if (next.Contains(id)) team.Add(id);
                else if (fresh.Count > 0) { team.Add(fresh[0]); fresh.RemoveAt(0); }
            }
            team.AddRange(fresh);
            return team;
        }

        /// <summary>Во сколько раз лучший отряд сильнее нынешнего. 1 — отряд уже лучший.</summary>
        public float BetterTeam(int land, out List<string> best)
        {
            best = BestTeam(land);
            bool same = best.Count == Team.Count;
            foreach (string id in best) if (!Team.Contains(id)) same = false;
            return same ? 1 : LineupScore(best, land) / Math.Max(0.001f, LineupScore(Team, land));
        }

        /// <summary>Ставит отряд целиком. Чужих, лишних и повторы не берёт.</summary>
        public bool SetTeam(IList<string> next)
        {
            var team = new List<string>();
            foreach (string id in next) if (CopiesOf(id) > 0 && !team.Contains(id) && team.Count < TeamSize) team.Add(id);
            if (team.Count == 0) return false;
            float part = Hp / MaxHp;
            Team.Clear();
            Team.AddRange(team);
            RebuildParty(Pos);
            Hp = MaxHp * part;
            return true;
        }

        /// <summary>Может ли герой повести отряд прямо сейчас: он уже в отряде, но не впереди.</summary>
        public bool CanLead(string id) { return Team.IndexOf(id) > 0 && !Dead && !IsTitan; }

        /// <summary>
        /// Герой становится ведущим и меняется местами с прежним, и в строю, и на земле. Точка, где стоит ведущий,
        /// не сдвигается, поэтому уйти так от удара нельзя, а враги продолжают бить того, кто стоит на этом месте.
        /// </summary>
        public bool Lead(string id)
        {
            if (!CanLead(id)) return false;
            int at = Team.IndexOf(id);
            Unit fresh = Party[at], old = Party[0];
            Team[at] = Team[0]; Team[0] = id;
            Party[at] = old; Party[0] = fresh;
            V2 from = fresh.Pos;
            fresh.Pos = old.Pos; old.Pos = from;
            fresh.Dir = old.Dir;
            fresh.Moving = old.Moving;
            foreach (var u in new[] { fresh, old }) { u.Foe = null; u.SpotIn = u.Jam = 0; }
            Emit(new GameEvent { Type = Ev.LeaderSet, Id = id, Unit = at, From = from, To = Pos });
            return true;
        }

        /// <summary>Герой из запаса встаёт на место другого.</summary>
        public bool SwapHero(string from, string to)
        {
            int at = Team.IndexOf(from);
            if (at < 0 || Team.Contains(to) || CopiesOf(to) == 0) return false;
            var team = new List<string>(Team);
            team[at] = to;
            return SetTeam(team);
        }
    }
}
