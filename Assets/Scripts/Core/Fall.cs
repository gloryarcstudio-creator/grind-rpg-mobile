using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Чем отряд может стать сильнее прямо сейчас.</summary>
    public enum AdviceKind { Team, Kits, Daily, Soul, Boon, Titan, Gear, Chest, Errand, Today }

    public struct Advice
    {
        public AdviceKind Kind;
        /// <summary>Во сколько раз вырастет урон, если это состав отряда. Иначе 0.</summary>
        public float Gain;
    }

    public static partial class Content
    {
        /// <summary>Через сколько секунд после поражения отряд сам встаёт у очага.</summary>
        public const float FallLasts = 2.6f;
        /// <summary>Раньше этого подняться нельзя: сначала видно, как отряд падает.</summary>
        public const float FallLeast = 0.6f;
    }

    /// <summary>Поражение: кто одолел отряд, сколько ему оставалось и что поможет в следующий раз.</summary>
    public partial class World
    {
        /// <summary>Игра ждёт дольше, чтобы игрок успел прочитать советы. Проверкам хватает короткой паузы.</summary>
        public float FallTime = Content.FallLasts;

        /// <summary>Кто победил в последнем бою. Пусто, если отряд погубила сама земля.</summary>
        public Enemy Slayer { get; private set; }
        /// <summary>Какая доля здоровья у него оставалась.</summary>
        public float SlayerLeft { get; private set; }
        /// <summary>Сколько его ударов по отмеченному месту отряд принял в этом бою: от них можно было уйти.</summary>
        public int SlayerBlows { get; private set; }
        int blows;
        /// <summary>Мощь Титана была готова, но её не пустили в ход.</summary>
        public bool TitanUnused { get; private set; }

        /// <summary>Запоминает исход боя. Зовётся до того, как враги разойдутся.</summary>
        void Fell(Enemy by)
        {
            // В бою с боссом победил босс, даже если последний удар нанёс его слуга
            Slayer = Duel != null && Duel.Alive ? Duel : by;
            SlayerBlows = Slayer != null && Slayer.Def.Boss ? blows : 0;
            blows = 0;
            SlayerLeft = Slayer != null ? Math.Max(0, Math.Min(1, Slayer.Hp / Slayer.MaxHp)) : 0;
            TitanUnused = TitanLevel > 0 && Rage >= 1 && !IsTitan;
        }

        /// <summary>Отряд встаёт сразу, не дожидаясь конца паузы.</summary>
        public bool Rise()
        {
            if (DeadFor < Content.FallLeast) return false;
            Revive();
            return true;
        }

        /// <summary>Не больше most советов, сначала те, что дают больше и сразу.</summary>
        public List<Advice> Advise(int most)
        {
            var list = new List<Advice>();
            List<string> best;
            float better = InTower ? 1 : BetterTeam(LandNow, out best);
            if (better >= Content.BetterBy) list.Add(new Advice { Kind = AdviceKind.Team, Gain = better });
            if (TitanUnused) list.Add(new Advice { Kind = AdviceKind.Titan });
            if (AnyKitFree) list.Add(new Advice { Kind = AdviceKind.Kits });
            if (DailyReady) list.Add(new Advice { Kind = AdviceKind.Daily });
            if (SoulFree) list.Add(new Advice { Kind = AdviceKind.Soul });
            if (TreeAwake && AnyBoon) list.Add(new Advice { Kind = AdviceKind.Boon });
            if (Crystals >= Content.GearPrice) list.Add(new Advice { Kind = AdviceKind.Gear });
            if (Crystals >= Content.ChestPrice) list.Add(new Advice { Kind = AdviceKind.Chest });
            V2 goal;
            if (QuestPoint(out goal)) list.Add(new Advice { Kind = AdviceKind.Errand });
            list.Add(new Advice { Kind = AdviceKind.Today });
            if (list.Count > most) list.RemoveRange(most, list.Count - most);
            return list;
        }
    }
}
