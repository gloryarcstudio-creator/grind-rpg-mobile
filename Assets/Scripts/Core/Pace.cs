using System;

namespace Ember.Core
{
    /// <summary>
    /// Темп игры. В таблице врагов записано, кто кого сильнее, а здесь — сколько времени уходит на каждую землю.
    /// По одному числу на землю: лес, карьер, перевал, пески, гора, погост. Больше число — дольше путь.
    /// </summary>
    public static class Pace
    {
        /// <summary>Во сколько раз здоровья у врагов земли больше, чем в таблице: от этого зависит, сколько длится бой.</summary>
        public static readonly float[] Tough = { 1.2f, 3.2f, 6.4f, 9.8f, 12.5f, 22.5f };
        /// <summary>То же для боссов: чем они крепче, тем больше побед нужно, чтобы открыть следующую землю.</summary>
        public static readonly float[] Boss = { 3.4f, 6.6f, 9.4f, 18f, 21f, 30f };
        /// <summary>Во сколько раз больнее бьют враги.</summary>
        public static readonly float[] Fierce = { 1.1f, 1.9f, 2.8f, 4.1f, 5.3f, 6.6f };
        /// <summary>То же для боссов.</summary>
        public static readonly float[] BossFierce = { 0.95f, 2.2f, 3.6f, 4.7f, 5.7f, 8f };
        /// <summary>При каких шансах (World.Odds) отряд готов к боссу этой земли. Снято с примерочных боёв, см. Tests ready.</summary>
        public static readonly float[] BossNeed = { 0.93f, 0.75f, 0.42f, 0.35f, 0.25f, 0.22f };
        /// <summary>То же для стаи: силы всех соседей в шансах уже посчитаны. Большому отряду хватает меньшего, стая не успевает его окружить. См. Tests packs.</summary>
        public static readonly float[] PackNeed = { 3.2f, 3.2f, 2f, 1.5f, 1.5f, 1.5f };
        /// <summary>Во сколько раз дольше они возвращаются.</summary>
        public static readonly float[] Rest = { 2.5f, 3f, 3.5f, 4f, 4f, 4f };

        /// <summary>Быстрый темп из настроек, только для проверки: во сколько раз больше награда и какую долю времени ждать возвращения.</summary>
        public const float FastGain = 10f, FastRest = 0.2f;

        // ---------- Второй и следующие круги ----------
        // Отряд входит в лес уже сильным, поэтому таблица первого круга не годится: там от кролика до некроманта пропасть.
        // Здесь у каждой земли свой обычный зверь, а остальные сильнее или слабее его почти так же, как в таблице.

        /// <summary>По кому меряем: обычный драчун каждой земли.</summary>
        static readonly string[] usual = { "wolf", "imp", "snowwolf", "varan", "hound", "skeleton" };
        /// <summary>Его здоровье и удар во втором круге. Дальше растёт по CircleStep.</summary>
        public static readonly float[] CircleTough = { 6.5e6f, 15e6f, 31e6f, 60e6f, 97e6f, 170e6f };
        public static readonly float[] CircleFierce = { 16e3f, 36e3f, 70e3f, 140e3f, 260e3f, 450e3f };
        /// <summary>Во сколько раз с каждым кругом после второго растут здоровье и урон врагов.</summary>
        public static readonly float[] CircleStep = { 39f, 16f };
        /// <summary>Во сколько раз награда каждой земли больше, чем просто умноженная на круг.</summary>
        public static readonly float[] CircleLift = { 14f, 8f, 4.5f, 2.5f, 1.5f, 1f };

        /// <summary>Во сколько раз поднять силу отряда из старого сохранения. Место в ряду — сколько земель открыто, последнее — победа над некромантом.</summary>
        internal static readonly float[] CatchUp = { 1f, 1.3f, 2.4f, 4f, 4.5f, 5f, 6f }, CatchUpCircle = { 5f, 6f, 8f, 9f, 10f, 11f, 12f };

        internal static float CircleHp(EnemyDef e, int circle)
        {
            return CircleTough[e.Land] * (float)(Math.Pow(e.Hp / Content.Enemy(usual[e.Land]).Hp, 0.8) * Math.Pow(CircleStep[0], circle - 1));
        }

        internal static float CircleDamage(float damage, int land, int circle)
        {
            return CircleFierce[land] * (float)(Math.Pow(damage / Content.Enemy(usual[land]).Damage, 0.8) * Math.Pow(CircleStep[1], circle - 1));
        }

        /// <summary>
        /// Во сколько раз слабее (или сильнее) таблицы звери у входа в землю и у её дальнего края. Между ними сила растёт ровно.
        /// Без этого новая земля встречала стеной: первые же враги убивали отряд за десять секунд, а под конец той же земли были пустяком.
        /// </summary>
        public static readonly float[] Near = { 1f, 0.5f, 0.7f, 0.7f, 0.65f, 0.55f }, Far = { 1f, 1.2f, 1.2f, 1.2f, 1.2f, 1.2f };

        /// <summary>Насколько силён зверь на своём месте. Боссов, стражей самоцветов, меченых, людей в лагерях и клетки глубина не меняет.</summary>
        internal static float Depth(Enemy e)
        {
            EnemyDef d = e.Def;
            if (e.Bare || d.Boss || d.Static || d.Gem > 0 || d.Kin != null || d.Vip > 0 || e.Den >= 0) return 1;
            float from = Map.Edges[d.Land], to = Map.Edges[d.Land + 1];
            return Near[d.Land] + (Far[d.Land] - Near[d.Land]) * Math.Max(0, Math.Min(1, (e.Home.y - from) / (to - from)));
        }

        /// <summary>Применяет темп к таблице. Делается один раз, когда таблица создаётся.</summary>
        internal static EnemyDef[] Apply(EnemyDef[] table)
        {
            foreach (var e in table) Apply(e);
            return table;
        }

        internal static EnemyDef Apply(EnemyDef e)
        {
            e.Hp = Content.Neat(e.Hp * (e.Boss ? Boss : Tough)[e.Land]);
            if (e.Damage > 0) e.Damage = Content.Neat(e.Damage * (e.Boss ? BossFierce : Fierce)[e.Land]);
            e.Respawn = (float)Math.Round(e.Respawn * Rest[e.Land] / 5) * 5;
            return e;
        }
    }
}
