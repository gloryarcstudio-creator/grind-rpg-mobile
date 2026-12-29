using System;

namespace Ember.Core
{
    /// <summary>Что предлагают за просмотр ролика.</summary>
    public enum OfferKind
    {
        /// <summary>Прибавка навсегда: здоровье, заживление или атака ведущего героя.</summary>
        Stat,
        /// <summary>Удары отряда вдвое сильнее целую минуту.</summary>
        Wrath,
        /// <summary>Следующие победы дают двойную прибавку, как после отдыха.</summary>
        Double,
        Crystals,
        /// <summary>Копия открытого героя, видно какого.</summary>
        Copy
    }

    public static partial class Content
    {
        /// <summary>Через сколько секунд приходит новое предложение и сколько оно ждёт.</summary>
        public const float OfferEvery = 80f, OfferLasts = 20f;
        /// <summary>Ярость: сколько секунд длится и во сколько раз сильнее удары.</summary>
        public const float WrathTime = 60, WrathTimes = 2;
        /// <summary>Сколько побед с двойной прибавкой даёт предложение.</summary>
        public const int OfferDouble = 10;
        /// <summary>Как часто приходит каждый вид, в том же порядке, что OfferKind.</summary>
        static readonly int[] offerWeights = { 50, 18, 14, 10, 8 };

        public static OfferKind PickOffer(double roll)
        {
            int all = 0;
            foreach (int w in offerWeights) all += w;
            roll *= all;
            for (int i = 0; i < offerWeights.Length; i++) { roll -= offerWeights[i]; if (roll < 0) return (OfferKind)i; }
            return OfferKind.Stat;
        }

        /// <summary>Кристаллы за ролик: дальние земли щедрее.</summary>
        public static int OfferCrystals(int land) { return 6 + 2 * land; }
    }

    /// <summary>Предложения с таймером слева на экране. Место для рекламы за награду.</summary>
    public partial class World
    {
        public bool OfferActive;
        public float OfferLeft, OfferIn = 45f, OfferAmount;
        public OfferKind Offer;
        public Stat OfferStat;
        /// <summary>Чью копию предлагают.</summary>
        public string OfferHero;
        /// <summary>Сколько секунд ещё действует ярость.</summary>
        public float Wrath;

        /// <summary>Награда за просмотр. Вызывать, когда ролик досмотрен.</summary>
        public void TakeOffer()
        {
            if (!OfferActive) return;
            OfferActive = false;
            OfferIn = Content.OfferEvery;
            switch (Offer)
            {
                case OfferKind.Wrath: Wrath = Content.WrathTime; break;
                case OfferKind.Double: Rested += (int)OfferAmount; break;
                case OfferKind.Crystals: Crystals += (int)OfferAmount; break;
                case OfferKind.Copy: GainHero(OfferHero, Pos); break;
                default: AddStat(OfferStat, OfferAmount, Pos); break;
            }
            Emit(new GameEvent { Type = Ev.OfferTaken, Unit = (int)Offer, Value = OfferAmount, Id = OfferHero, From = Pos });
        }

        void TickOffer(float dt)
        {
            Wrath = Math.Max(0, Wrath - dt);
            if (OfferActive)
            {
                OfferLeft -= dt;
                if (OfferLeft <= 0) { OfferActive = false; OfferIn = Content.OfferEvery; }
                return;
            }
            OfferIn -= dt;
            if (OfferIn > 0 || Dead) return;
            Suggest(Content.PickOffer(rng.NextDouble()));
        }

        /// <summary>Показывает предложение. Пока действует ярость, вторую не предлагаем.</summary>
        public void Suggest(OfferKind kind)
        {
            if (kind == OfferKind.Wrath && Wrath > 0) kind = OfferKind.Stat;
            OfferActive = true;
            OfferLeft = Content.OfferLasts;
            Offer = kind;
            OfferHero = null;
            if (kind == OfferKind.Wrath) OfferAmount = Content.WrathTimes;
            else if (kind == OfferKind.Double) OfferAmount = Content.OfferDouble;
            else if (kind == OfferKind.Crystals) OfferAmount = Content.OfferCrystals(LandNow);
            else if (kind == OfferKind.Copy) { OfferHero = RollHero().Id; OfferAmount = 1; }
            else
            {
                int stat = rng.Next(3);
                if (stat == 0) { OfferStat = Stat.Hp; OfferAmount = (float)Math.Ceiling(MaxHp * 0.12f); }
                else if (stat == 1) { OfferStat = Stat.Regen; OfferAmount = (float)Math.Ceiling(Regen * 0.2f * 2) / 2; }
                else { OfferStat = (Stat)((int)Stat.Melee + (int)Party[0].Hero.Type); OfferAmount = (float)Math.Ceiling(Punch(Party[0].Hero) * 0.1f); }
            }
        }
    }
}
