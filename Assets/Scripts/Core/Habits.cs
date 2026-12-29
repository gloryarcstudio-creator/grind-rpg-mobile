using System;

namespace Ember.Core
{
    /// <summary>Новая повадка обычного зверя: прыгает на отряд, взрывается после гибели, прячется за щитом.</summary>
    public enum Habit { None, Leap, Burst, Shell }

    /// <summary>Чему звери учатся в новом круге и как от этого уйти.</summary>
    public class HabitDef
    {
        string of, trick, hint, news;
        public Habit Kind;
        /// <summary>Слово после имени: «Волк луны». Оно не зависит от рода.</summary>
        public string Of { get { return Lang.T(of); } set { of = value; } }
        /// <summary>Повадка в двух словах, для карточки на карте.</summary>
        public string Trick { get { return Lang.T(trick); } set { trick = value; } }
        /// <summary>Строка у портала.</summary>
        public string News { get { return Lang.T(news); } set { news = value; } }
        public string Hint { get { return Lang.T(hint); } set { hint = value; } }
        public string Icon;
    }

    public static partial class Content
    {
        /// <summary>Идут по порядку вместе с обликами боссов: луна, багрянец, сияние. В золотом круге встречаются все три.</summary>
        public static readonly HabitDef[] Habits =
        {
            new HabitDef { Kind = Habit.Leap, Of = " луны", Icon = "habit_leap", Trick = "Прыгает издалека", News = "Некоторые звери прыгают на отряд издалека", Hint = "Выбеги из круга до приземления" },
            new HabitDef { Kind = Habit.Burst, Of = " багрянца", Icon = "habit_burst", Trick = "Взрывается после гибели", News = "Некоторые звери взрываются после гибели", Hint = "Отойди от павшего: он взорвётся" },
            new HabitDef { Kind = Habit.Shell, Of = " сияния", Icon = "habit_shell", Trick = "Щит считает удары", News = "Некоторых зверей прячет щит из света", Hint = "Бей в слабое место: щит считает удары" }
        };

        public static HabitDef HabitOf(Habit kind) { return kind == Habit.None ? null : Habits[(int)kind - 1]; }

        /// <summary>Доля зверей с повадкой и во сколько раз больше силы они отдают.</summary>
        public const float HabitChance = 0.34f, HabitReward = 1.5f;
        /// <summary>Прыжок: сколько длится, с какого расстояния, как часто, радиус удара и его сила. Через сколько может прыгнуть следующий зверь.</summary>
        public const float LeapTime = 0.8f, LeapNear = 2.6f, LeapFar = 6.5f, LeapEvery = 5.5f, LeapRadius = 1.35f, LeapShare = 1.5f, LeapGap = 0.45f;
        /// <summary>Взрыв: через сколько после гибели, радиус, сила и какую долю здоровья отнимает у соседних зверей.</summary>
        public const float FlareWarn = 1.15f, FlareRadius = 1.9f, FlareShare = 1.6f, FlareBeasts = 0.35f;
        /// <summary>Щит: сколько ударов держит и сколько снимает удар, к которому зверь слаб. Удар сильнее этой доли здоровья раскалывает его сразу.</summary>
        public const int ShellHits = 9, ShellWeak = 3;
        public const float ShellCrush = 0.5f;
    }

    /// <summary>Второй и следующие круги: часть обычных зверей получает новую повадку.</summary>
    public partial class World
    {
        /// <summary>Сколько ещё никто не прыгает: двое разом не взлетают.</summary>
        float leapPause;

        /// <summary>
        /// Повадка зверя. Как и души, зависит только от дня, круга и числа возрождений, поэтому в сохранение не пишется.
        /// Людей, меченых, стражей самоцветов и зверей из рощ VIP новый круг не меняет.
        /// </summary>
        Habit HabitFor(Enemy e)
        {
            EnemyDef d = e.Def;
            if (Circle <= 0 || e.Haunted || e.Wanted || e.Bare || d.Boss || d.Static || d.Damage <= 0 || d.Hero != null || d.Gem > 0 || d.Vip > 0 || e.Den >= 0) return Habit.None;
            uint h = 2166136261;
            foreach (int k in new[] { e.Index, Day, e.Revived, Circle, 71 }) { h = (h ^ (uint)k) * 16777619; h ^= h >> 13; }
            h *= 2654435761; h ^= h >> 16;
            if (h % 1000 >= Content.HabitChance * 1000) return Habit.None;
            int form = (Circle - 1) % Content.Forms.Length;
            var kind = (Habit)(1 + (form < Content.Habits.Length ? form : (int)(h / 1000 % (uint)Content.Habits.Length)));
            // Стрелку прыгать незачем: он и так достаёт издалека
            return kind == Habit.Leap && (d.Shoots || d.Pots > 0) ? form < Content.Habits.Length ? Habit.None : Habit.Burst : kind;
        }

        /// <summary>Имя вместе с повадкой: «Волк луны».</summary>
        public static string Called(Enemy e) { return e.Habit == Habit.None ? e.Def.Name : e.Def.Name + Content.HabitOf(e.Habit).Of; }

        // ---------- Прыжок ----------
        /// <summary>Пора ли прыгать. Место приземления отмечено кругом с первого мига.</summary>
        bool Springs(Enemy e, float near, float dt)
        {
            if (e.Habit != Habit.Leap) return false;
            e.LeapIn -= dt;
            if (e.LeapIn > 0 || leapPause > 0 || Dead || near < Content.LeapNear || near > Content.LeapFar) return false;
            V2 to = Pos + (e.Pos - Pos).Norm * 0.6f;
            if (!Open(e, to)) { e.LeapIn = 0.6f; return false; } // между ними стена
            leapPause = Content.LeapGap;
            e.LeapIn = Content.LeapEvery;
            e.Air = Content.LeapTime;
            e.LeapFrom = e.Pos;
            e.LeapTo = to;
            e.Dir = (to - e.Pos).Norm;
            AddHazard(new Hazard { Look = HazardLook.Leap, From = e.Pos, Pos = to, Radius = Content.LeapRadius, Warn = Content.LeapTime, Owner = e, Mark = true });
            return true;
        }

        bool Open(Enemy e, V2 to)
        {
            float girth = Math.Min(0.7f, e.Def.Radius), far = V2.Dist(e.Pos, to);
            int steps = Math.Max(1, (int)(far / 0.6f));
            for (int i = 1; i <= steps; i++)
            {
                V2 p = e.Pos + (to - e.Pos) * (i / (float)steps);
                if (V2.Dist(Map.Resolve(p, girth, OpenGates, Vip), p) > 0.12f) return false;
            }
            return true;
        }

        void Fly(Enemy e, float dt)
        {
            e.Air -= dt;
            e.Moving = false;
            float k = 1 - Math.Max(0, e.Air) / Content.LeapTime;
            e.Pos = e.LeapFrom + (e.LeapTo - e.LeapFrom) * k;
            if (e.Air > 0) return;
            e.Air = 0;
            e.Lost = e.Hunt = 0;
            e.Cooldown = Math.Max(e.Cooldown, 0.5f);
            Emit(new GameEvent { Type = Ev.HazardHit, Enemy = e, From = e.Pos, To = e.Pos, Value = Content.LeapRadius, Id = HazardLook.Leap.ToString() });
            if (!Dead && V2.Dist(e.Pos, Pos) < Content.LeapRadius) HurtPlayer(e.Damage * Content.LeapShare, e, e.Def.Hits, true);
        }

        // ---------- Взрыв ----------
        /// <summary>Зверь пал, но под ним загорается круг.</summary>
        void Kindle(Enemy e)
        {
            if (e.Habit != Habit.Burst) return;
            AddHazard(new Hazard { Look = HazardLook.Flare, From = e.Pos, Pos = e.Pos, Radius = Content.FlareRadius, Warn = Content.FlareWarn, Damage = e.Damage * Content.FlareShare, Type = e.Def.Hits, Owner = e });
        }

        /// <summary>Взрыв ранит соседних зверей. Если и они багровые, вспыхнет цепочка.</summary>
        void Spread(Hazard h)
        {
            foreach (var e in Enemies)
                if (e.Alive && !e.Def.Boss && !e.Def.Static && e.Def.Damage > 0 && !Closed(e) && V2.Dist(e.Pos, h.Pos) < h.Radius + e.Def.Radius * 0.5f)
                {
                    e.Angry = true;
                    Scorch(e, e.MaxHp * Content.FlareBeasts);
                }
        }

        // ---------- Щит ----------
        /// <summary>Удар пришёлся в щит. false — щита нет.</summary>
        bool Shelled(Enemy e, float damage, DamageType type)
        {
            if (e.Shell <= 0) return false;
            bool weak = e.Def.Versus(type) > 1;
            e.Shell = damage >= e.MaxHp * Content.ShellCrush ? 0 : Math.Max(0, e.Shell - (weak ? Content.ShellWeak : 1));
            e.SinceHurt = 0;
            e.Angry = true;
            e.Lost = e.Hunt = 0;
            Emit(new GameEvent { Type = Ev.ShellHit, Enemy = e, Value = e.Shell, Crit = weak, Damage = type, To = e.Pos });
            return true;
        }
    }
}
