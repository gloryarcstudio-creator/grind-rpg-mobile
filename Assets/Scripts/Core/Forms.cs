using System;

namespace Ember.Core
{
    /// <summary>Каким босс возвращается в следующем круге: прозвище и приём, которого раньше не было.</summary>
    public class FormDef
    {
        string name, trick, hint;
        /// <summary>«Лунный», «Багровый». Все боссы мужского рода, поэтому слово одно на всех.</summary>
        public string Name { get { return Lang.T(name); } set { name = value; } }
        public string Trick { get { return Lang.T(trick); } set { trick = value; } }
        /// <summary>Чем этот облик нов, одной строкой: «Новый приём: Осколки луны».</summary>
        public string News { get { return Move == BossMove.None ? Trick : Lang.T("Новый приём: ") + Trick; } }
        /// <summary>Как от приёма уйти.</summary>
        public string Hint { get { return Lang.T(hint); } set { hint = value; } }
        /// <summary>None — владеет приёмами всех прежних кругов и показывает их по очереди.</summary>
        public BossMove Move;
    }

    public static partial class Content
    {
        /// <summary>Облики идут по порядку вместе со светом круга: ночь, закат, сияние, осень. Потом повторяются.</summary>
        public static readonly FormDef[] Forms =
        {
            new FormDef { Name = "Лунный", Move = BossMove.Shards, Trick = "Осколки луны", Hint = "Не стой на месте: выбегай из кругов" },
            new FormDef { Name = "Багровый", Move = BossMove.Brand, Trick = "Багровая метка", Hint = "Метка бежит за отрядом: уводи её и не стой" },
            new FormDef { Name = "Сияющий", Move = BossMove.Beams, Trick = "Лучи сияния", Hint = "Держись ближе и беги вместе с лучами" },
            new FormDef { Name = "Золотой", Trick = "Приёмы всех кругов", Hint = "Осколки, метка и лучи по очереди" }
        };

        /// <summary>Облик боссов в этом круге, null — в первом круге они обычные.</summary>
        public static FormDef Form(int circle) { return circle <= 0 ? null : Forms[(circle - 1) % Forms.Length]; }
        public static FormDef FormOf(BossMove move) { return Array.Find(Forms, f => f.Move == move); }

        /// <summary>Каждый третий большой удар — приём облика, первый показывает сразу.</summary>
        public const int FormEvery = 3;
        /// <summary>Осколки луны: сколько волн, через сколько секунд, радиус круга, как далеко от отряда ложатся боковые и сколько их.</summary>
        public const int ShardWaves = 3, ShardAround = 5;
        public const float ShardEvery = 0.75f, ShardWarn = 1.15f, ShardRadius = 1.15f, ShardFar = 2.75f, ShardShare = 1.2f;
        /// <summary>Багровая метка: сколько бежит за отрядом и как быстро, сколько стоит перед ударом. Вторая выходит, пока первая ещё бежит.</summary>
        public const int BrandCount = 2;
        public const float BrandChase = 1.8f, BrandSpeed = 3f, BrandLock = 0.65f, BrandEvery = 1.5f, BrandRadius = 2.1f, BrandShare = 1.8f, BrandBurn = 3.5f;
        /// <summary>Лучи сияния: замах, сколько кружат и на сколько градусов в секунду, длина, половина ширины, как часто жгут.</summary>
        public const float BeamWarn = 1.2f, BeamTime = 4.2f, BeamTurn = 48, BeamLength = 8f, BeamHalf = 0.5f, BeamEvery = 0.6f, BeamShare = 0.9f;
        public const int BeamCount = 3;
        /// <summary>Во сколько раз больнее большие удары босса в новом облике, для полоски готовности.</summary>
        public const float PainForm = 1.35f;
    }

    /// <summary>Второй и следующие круги: боссы возвращаются с новым приёмом.</summary>
    public partial class World
    {
        /// <summary>В каком облике этот босс. null — обычный: первый круг, башня или вовсе не босс.</summary>
        public FormDef FormOf(Enemy e) { return e != null && e.Def.Boss && !e.Tower ? Content.Form(Circle) : null; }

        /// <summary>Имя вместе с обликом или повадкой: «Лунный Шатун», «Волк луны».</summary>
        public string NameOf(Enemy e) { return e.Def.Boss ? NameOf(e.Def, !e.Tower) : Called(e); }
        public string NameOf(EnemyDef def, bool onMap = true)
        {
            var form = onMap && def.Boss ? Content.Form(Circle) : null;
            return form == null ? def.Name : form.Name + " " + def.Name;
        }

        /// <summary>Очередь приёма облика. false — босс бьёт как обычно.</summary>
        bool FormMove(Enemy e)
        {
            var form = FormOf(e);
            if (form == null) return false;
            int turn = e.Tricks++;
            if (turn % Content.FormEvery != 0) return false;
            e.Act = form.Move != BossMove.None ? form.Move : Content.Forms[turn / Content.FormEvery % (Content.Forms.Length - 1)].Move;
            e.ActTime = 0;
            e.Step = 0;
            e.FireIn = 0;
            e.Slam = e.Enraged ? Content.FurySlam : 6f;
            e.Aim = e.Dir = (Pos - e.Pos).Norm;
            Emit(new GameEvent { Type = Ev.BossMove, Enemy = e, From = e.Pos, To = Pos });
            if (e.Act != BossMove.Beams) return true;
            // Первые лучи встают по бокам от отряда: миг разглядеть, куда они поползут
            e.Spin = rng.NextDouble() < 0.5 ? -1 : 1;
            for (int i = 0; i < Content.BeamCount; i++)
                AddHazard(new Hazard { Shape = HazardShape.Lane, Radius = Content.BeamHalf, Warn = Content.BeamWarn + Content.BeamTime, Owner = e, Of = e.Act, Mark = true });
            PlaceBeams(e);
            return true;
        }

        /// <summary>Ведёт приём облика, пока он не кончится.</summary>
        void Transform(Enemy e, float dt)
        {
            switch (e.Act)
            {
                case BossMove.Shards:
                    if (e.Step < Content.ShardWaves && e.ActTime >= e.Step * Content.ShardEvery) Shatter(e, e.Step++);
                    if (e.ActTime >= Content.ShardEvery * (Content.ShardWaves - 1) + Content.ShardWarn + 0.35f) EndMove(e, 0.7f);
                    return;

                case BossMove.Brand:
                    if (e.Step < Content.BrandCount && e.ActTime >= e.Step * Content.BrandEvery)
                    {
                        e.Step++;
                        AddHazard(new Hazard { Pos = Pos, Radius = Content.BrandRadius, Warn = Content.BrandChase + Content.BrandLock, Damage = e.Damage * Content.BrandShare, Owner = e, Of = e.Act, Type = e.Def.SlamHits });
                    }
                    foreach (var h in Hazards)
                    {
                        if (h.Owner != e || h.Of != BossMove.Brand || h.Warn <= Content.BrandLock) continue;
                        V2 to = Pos - h.Pos;
                        float far = to.Len;
                        if (far > 0.01f) h.Pos = h.Pos + to * (Math.Min(far, Content.BrandSpeed * dt) / far);
                    }
                    if (e.ActTime >= Content.BrandEvery * (Content.BrandCount - 1) + Content.BrandChase + Content.BrandLock + 0.35f) EndMove(e, 0.7f);
                    return;

                case BossMove.Beams:
                    PlaceBeams(e);
                    if (e.ActTime >= Content.BeamWarn + Content.BeamTime) { EndMove(e, 0.8f); return; }
                    if (e.ActTime < Content.BeamWarn) return;
                    if (e.Step == 0) { e.Step = 1; Emit(new GameEvent { Type = Ev.BeamsLit, Enemy = e, From = e.Pos }); }
                    e.FireIn -= dt;
                    if (e.FireIn > 0 || Dead) return;
                    foreach (var h in Hazards)
                    {
                        if (h.Owner != e || h.Of != BossMove.Beams || !h.Covers(Pos)) continue;
                        e.FireIn = Content.BeamEvery;
                        HurtPlayer(e.Damage * Content.BeamShare, e, e.Def.SlamHits, true);
                        return; // гибель отряда очищает список
                    }
                    return;
            }
        }

        /// <summary>Одна волна осколков: круг под отрядом и пять вокруг. От волны к волне рисунок поворачивается.</summary>
        void Shatter(Enemy e, int wave)
        {
            float share = e.Damage * Content.ShardShare;
            AddHazard(new Hazard { Pos = Pos, Radius = Content.ShardRadius, Warn = Content.ShardWarn, Damage = share, Owner = e, Of = e.Act, Type = e.Def.SlamHits });
            for (int i = 0; i < Content.ShardAround; i++)
            {
                double a = (i + wave * 0.5) * Math.PI * 2 / Content.ShardAround;
                AddHazard(new Hazard { Pos = Pos + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * Content.ShardFar, Radius = Content.ShardRadius, Warn = Content.ShardWarn, Damage = share, Owner = e, Of = e.Act, Type = e.Def.SlamHits });
            }
        }

        /// <summary>Ставит лучи туда, куда они успели повернуться. Пока идёт замах, они стоят.</summary>
        void PlaceBeams(Enemy e)
        {
            float turned = e.Spin * Content.BeamTurn * Math.Max(0, e.ActTime - Content.BeamWarn);
            int n = 0;
            foreach (var h in Hazards)
            {
                if (h.Owner != e || h.Of != BossMove.Beams) continue;
                V2 way = Turn(e.Aim, (turned + (n++ + 0.5f) * 360f / Content.BeamCount) * (float)Math.PI / 180);
                h.Pos = e.Pos + way * (e.Def.Radius * 0.7f);
                h.To = e.Pos + way * Content.BeamLength;
            }
        }
    }
}
