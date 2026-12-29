using System;

namespace Ember.Core
{
    /// <summary>Чем герой помогает всему отряду, пока идёт с ним. Открывает третья звезда.</summary>
    public enum Talent
    {
        /// <summary>Больше здоровья, доля.</summary>
        Heart,
        /// <summary>Чаще сильный удар, прибавка к шансу.</summary>
        Eye,
        /// <summary>Быстрее затягиваются раны, доля.</summary>
        Grove,
        /// <summary>Отряд получает меньше урона, доля.</summary>
        Rock,
        /// <summary>Больше урона по боссам, доля.</summary>
        Hunter,
        /// <summary>Удары отряда замедляют врагов, доля. На боссов действует вполовину.</summary>
        Cold,
        /// <summary>Отряд ходит быстрее, доля.</summary>
        Wind,
        /// <summary>Шанс, что победа даст двойную прибавку.</summary>
        Fortune,
        /// <summary>Удары отряда поджигают врага: за BurnTime секунд он теряет ещё такую долю удара.</summary>
        Burn,
        /// <summary>Больше урона тем, кто уязвим к удару, доля.</summary>
        Breaker,
        /// <summary>Враг, у которого осталась такая доля здоровья, гибнет сразу. На боссов не действует.</summary>
        Reaper,
        /// <summary>Больше урона тем, кто ещё почти цел, доля.</summary>
        Ambush
    }

    /// <summary>Правила звёзд: каждая зажигается, когда собрано нужное число копий героя, и что-то ему открывает.</summary>
    public static partial class Content
    {
        /// <summary>
        /// Чего стоит герой по редкости, при равном числе копий. Урон отряда растёт от побед и у всех один, поэтому без этой прибавки
        /// поздние герои били бы не сильнее стартовых.
        /// </summary>
        public static readonly float[] Grade = { 1f, 1.1f, 1.25f, 1.5f };
        /// <summary>На сколько весь урон героя больше за каждую копию сверх первой. Редкие копии попадаются реже и стоят дороже.</summary>
        public static readonly float[] CopyBoost = { 0.01f, 0.015f, 0.03f, 0.05f };
        /// <summary>Удар раз в столько секунд — мера для всех: кто бьёт реже, бьёт во столько же раз больнее.</summary>
        public const float UsualBlow = 0.8f;
        /// <summary>Засада действует, пока у врага больше такой доли здоровья.</summary>
        public const float AmbushAbove = 0.6f;

        /// <summary>Какую долю накопленной силы отряда герой вкладывает в один удар.</summary>
        public static float Force(HeroDef h) { return h.Cooldown / UsualBlow * Grade[Math.Min((int)h.Rarity, Grade.Length - 1)]; }
        public static float CopyPower(HeroDef h, int copies) { return CopyBoost[Math.Min((int)h.Rarity, CopyBoost.Length - 1)] * Math.Max(0, copies - 1); }
    }

    public partial class World
    {
        /// <summary>Сколько звёзд у героя, от 0 до 5.</summary>
        public int StarsOf(HeroDef h) { return Content.StarsAt(CopiesOf(h.Id)); }

        /// <summary>Вторая звезда открывает приём.</summary>
        public bool Evolved(HeroDef h) { return StarsOf(h) >= Content.StarSpecial; }

        /// <summary>Какой по счёту удар становится приёмом.</summary>
        public int SpecialEvery(HeroDef h) { return StarsOf(h) >= Content.StarMastery ? Content.SpecialEvery - 1 : Content.SpecialEvery; }

        /// <summary>Сколько секунд между ударами героя.</summary>
        public float Reload(HeroDef h) { return StarsOf(h) >= Content.StarSwift ? h.Cooldown * (1 - Content.SwiftBoost) : h.Cooldown; }

        /// <summary>Сила таланта, если герой с ним в отряде и талант открыт, иначе 0.</summary>
        public float TalentPower(Talent t)
        {
            foreach (var u in Party) if (u.Hero.Talent == t && StarsOf(u.Hero) >= Content.StarTalent) return u.Hero.TalentValue;
            return 0;
        }

        void GainHero(string id, V2 from)
        {
            HeroDef h = Content.Hero(id);
            bool isNew = CopiesOf(id) == 0;
            int stars = StarsOf(h);
            bool grown = Ascended(h);
            float part = Hp / MaxHp; // талант может добавить здоровья, доля ран остаётся прежней
            Copies[id] = CopiesOf(id) + 1;
            if (isNew && Team.Count < TeamSize) { Team.Add(id); RebuildParty(Pos); }
            Hp = MaxHp * part;
            Emit(new GameEvent { Type = Ev.HeroGained, Id = id, From = from, Value = Copies[id], Crit = isNew });
            if (StarsOf(h) > stars) Emit(new GameEvent { Type = Ev.StarUp, Id = id, From = from, Value = StarsOf(h) });
            if (!grown && Ascended(h)) Emit(new GameEvent { Type = Ev.Ascended, Id = id, From = from });
        }
    }
}
