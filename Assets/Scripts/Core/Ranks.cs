using System;
using System.Collections.Generic;

namespace Ember.Core
{
    public static partial class Content
    {
        /// <summary>
        /// Размах тела при обычном росте: сколько от середины до морды, до хвоста и вбок. У тех, кто ходит на двух ногах,
        /// длины нет, только ширина. Сняты с моделей.
        /// </summary>
        internal static void Measure(EnemyDef d, out float fore, out float back, out float half)
        {
            fore = back = 0;
            switch (d.Body)
            {
                case Body.Hedgehog: fore = 0.3f; back = 0.3f; half = 0.3f; break;
                case Body.Boar: fore = 0.95f; back = 0.6f; half = 0.32f; break;
                case Body.Wolf: fore = 1f; back = 0.9f; half = 0.28f; break;
                case Body.Hound: fore = 1.05f; back = 1.05f; half = 0.28f; break;
                case Body.Beetle: fore = 0.8f; back = 0.45f; half = 0.55f; break;
                case Body.Turtle: fore = 0.8f; back = 0.65f; half = 0.55f; break;
                case Body.Lizard: fore = 1.05f; back = 1.05f; half = 0.34f; break;
                case Body.Scorpion: fore = 1f; back = 0.75f; half = 0.6f; break;
                case Body.Salamander: fore = 1f; back = 1.3f; half = 0.34f; break;
                case Body.Rider: fore = 0.95f; back = 0.9f; half = 0.4f; break;
                case Body.Owl: half = 0.6f; break;
                case Body.Bear: fore = 1.6f; back = 1.2f; half = 0.65f; break;
                case Body.King: fore = 2.1f; back = 1.9f; half = 1.2f; break;
                case Body.Dragon: fore = 2.4f; back = 3.2f; half = 1.3f; break;
                case Body.Yeti: case Body.Brute: case Body.Stoker: case Body.Butcher: case Body.Smith: half = 0.8f; break;
                case Body.Golem: case Body.FrostLord: half = 1.15f; break;
                default: half = Math.Min(0.52f, Math.Max(0.4f, d.Radius)); break;
            }
            fore *= d.Scale; back *= d.Scale; half *= d.Scale;
        }
    }

    /// <summary>
    /// Боевой порядок. Пока отряд стоит и дерётся, враги окружают его и бьют того, кто ближе, бойцы встают сбоку от ведущего,
    /// а стрелки и маги отходят ему за спину. Никто не стоит внутри другого. На ходу всё как раньше: отряд идёт клином,
    /// а враги гонятся за ведущим.
    /// </summary>
    public partial class World
    {
        /// <summary>Сколько места нужно герою в бою: от врага и от своих.</summary>
        const float Elbow = 0.42f, Abreast = 1.36f;
        /// <summary>Сколько метров между своими на ходу, если они бок о бок, и во сколько раз меньше считается расстояние друг за другом: камера смотрит с юга сверху и видит его сжатым.</summary>
        const float Apart = 1.22f, Deep = 0.52f;
        /// <summary>На сколько стрелки отходят за спину ведущего и сколько секунд отряд стоит как стоял, когда враги кончились.</summary>
        const float Rear = 1.55f, Linger = 2.5f;
        /// <summary>На сколько боец отбегает от ведущего к врагу, который стреляет издали.</summary>
        const float Sally = 5.8f;

        /// <summary>Кто дерётся рядом с отрядом. Собирается раз за шаг.</summary>
        readonly List<Enemy> mob = new List<Enemy>();
        V2 front = new V2(0, 1);
        float ranked = 99;
        bool inRanks;

        /// <summary>Собирает дерущихся и решает, с какой стороны опасность.</summary>
        void FormRanks(float dt)
        {
            mob.Clear();
            foreach (var e in Enemies) if (e.Angry && e.Alive && !e.Def.Rooted && !e.Under && V2.Dist(e.Pos, Pos) < 9) mob.Add(e);
            Unit lead = Party[0];
            Enemy prey = lead.Moving || Dead || IsTitan ? null : Target(lead.Pos, 3.2f);
            bool now = prey != null || !lead.Moving && !Dead && !IsTitan && mob.Exists(e => V2.Dist(e.Pos, Pos) < 6.5f);
            ranked = now ? 0 : ranked + dt;
            if (now)
            {
                V2 sum = prey != null ? (prey.Pos - lead.Pos).Norm : new V2(0, 0);
                foreach (var e in mob) sum = sum + (e.Pos - lead.Pos).Norm * (1 / Math.Max(1, V2.Dist(e.Pos, lead.Pos)));
                // Окружили со всех сторон: порядок не меняем, иначе стрелки бегали бы по кругу
                if (sum.Len > 0.3f)
                {
                    V2 to = sum.Norm;
                    float turn = front.x * to.x + front.y * to.y;
                    if (!inRanks) front = to;
                    else if (turn < 0.5f) front = (front + to * Math.Min(1, dt * 3)).Norm;
                }
            }
            inRanks = now;
        }

        /// <summary>Где i-му герою стоять в бою. false — боя нет, идёт по следу ведущего.</summary>
        bool RankPoint(int i, float dt, out V2 goal)
        {
            Unit u = Party[i], lead = Party[0];
            goal = u.Pos;
            if (lead.Moving || Dead || IsTitan) { u.SpotIn = 0; u.Foe = null; return false; }
            if (!inRanks) { u.SpotIn = 0; u.Foe = null; return ranked < Linger && V2.Dist(u.Pos, lead.Pos) < 4; }
            bool melee = u.Hero.Type == DamageType.Melee;
            // Полторы секунды упирается, а к врагу не ближе: отрезан камнем или своими. Пока постоит у ведущего
            if (u.Jam > 1.5f && u.Foe != null) { u.Balk = 4; u.Jam = 0; }
            u.Balk -= dt;
            Enemy foe = melee && u.Balk <= 0 ? FoeFor(i) : null;
            bool other = foe != u.Foe;
            u.Foe = foe;
            u.SpotIn -= dt;
            if (u.SpotIn <= 0 || other) Choose(i, foe);
            goal = SpotAt(u, foe, u.Spot);
            return true;
        }

        /// <summary>Место на круге: у бойца вокруг его врага, у стрелка вокруг ведущего. turn — угол от направления «за спину» или «сбоку от ведущего».</summary>
        V2 SpotAt(Unit u, Enemy foe, float turn)
        {
            V2 from = foe != null ? foe.Pos : Pos, dir = foe != null ? (Pos - foe.Pos).Norm : u.Hero.Type == DamageType.Melee ? new V2(front.y, -front.x) : front * -1;
            return from + Turn(dir, turn) * (foe != null ? foe.Def.Radius + u.Hero.Range * 0.75f : Rear);
        }

        // Боец заходит к врагу сбоку, а не из-за спины ведущего; стрелок держится позади
        static readonly float[] Flanks = { 0.95f, -0.95f, 1.5f, -1.5f, 2.1f, -2.1f, 2.8f }, Behind = { 0.15f, 0.6f, -0.6f, 1.05f, -1.05f, 1.5f, -1.5f, 2.1f, -2.1f }, Beside = { 0.2f, 2.9f, -0.5f, -2.6f };

        /// <summary>Выбирает место, где не тесно: подальше от своих, от туш и от камней, но недалеко идти.</summary>
        void Choose(int i, Enemy foe)
        {
            Unit u = Party[i];
            float[] turns = foe != null ? Flanks : u.Hero.Type == DamageType.Melee ? Beside : Behind;
            float least = 1e9f, was = u.Spot;
            bool kept = u.SpotIn > -1;
            for (int k = 0; k < turns.Length; k++)
            {
                V2 at = SpotAt(u, foe, turns[k]);
                float score = V2.Dist(at, u.Pos) * 0.8f + Math.Abs(turns[k]) * (foe != null ? 0.1f : 0.5f) - (kept && turns[k] == was ? 0.6f : 0);
                score += V2.Dist(Around(Map.Resolve(at, 0.3f, OpenGates, Vip), 0.3f), at) * 5;
                for (int j = 0; j < Party.Count; j++)
                {
                    if (j == i) continue;
                    V2 off = (j < i && j > 0 ? SpotAt(Party[j], Party[j].Foe, Party[j].Spot) : Party[j].Pos) - at;
                    float d = new V2(off.x, off.y * Deep).Len; // чтобы и в кадре один не закрывал другого
                    if (d < Abreast) score += (Abreast - d) * (foe != null ? 3 : j == 0 ? 7 : 6); // стрелок не загораживает ведущего и не встаёт к другому стрелку
                }
                float nearest = 99;
                foreach (var e in mob)
                {
                    if (e != foe || e.Def.Boss) score += Off(e, at, Elbow).Len * 2.5f;
                    nearest = Math.Min(nearest, V2.Dist(e.Pos, at) - e.Def.Radius);
                }
                // Стрелку мало места за спиной, нужно ещё доставать до врага
                if (foe == null && nearest < 90 && nearest > u.Hero.Range - 0.2f) score += 1 + (nearest - u.Hero.Range) * 2;
                if (score < least) { least = score; u.Spot = turns[k]; }
            }
            u.SpotIn = 0.9f;
        }

        /// <summary>Кого берёт на себя боец: ближнего, но лучше того, кем ещё не занят другой.</summary>
        Enemy FoeFor(int i)
        {
            Unit u = Party[i];
            Enemy best = null;
            float least = 1e9f;
            foreach (var e in mob)
            {
                float far = V2.Dist(e.Pos, Pos) - e.Def.Radius;
                if (far > Sally) continue;
                // Рядом никого — выбегает к вражеским стрелкам, далеко от ведущего не уходит
                float score = V2.Dist(e.Pos, u.Pos) - (u.Foe == e ? 0.6f : 0) + (far > 3.4f ? 10 : 0);
                for (int k = 1; k < i; k++) if (Party[k].Foe == e) score += 1.4f;
                if (score < least) { least = score; best = e; }
            }
            return best ?? Target(Pos, 3.2f);
        }

        // ---------- Разворот на бегу ----------

        /// <summary>Куда отряд шёл в последние мгновения и поменялись ли стороны клина: после разворота назад правый боец
        /// остаётся там, где стоял, а не перебегает ведущему дорогу.</summary>
        V2 course = new V2(0, 1);
        bool crossed;

        void Steer(float dt)
        {
            V2 dir = Party[0].Dir;
            if (course.x * dir.x + course.y * dir.y < -0.25f) { crossed = !crossed; course = dir; }
            else course = (course + dir * Math.Min(1, dt * 7)).Norm;
        }

        /// <summary>
        /// Ведущий развернулся и бежит сквозь строй: бойцы не несутся ему навстречу за своим местом на следе, а поворачиваются вместе с ним,
        /// ждут, пока он пройдёт, и пристраиваются сзади.
        /// </summary>
        V2 Await(int i, V2 goal)
        {
            Unit u = Party[i], lead = Party[0];
            V2 to = goal - u.Pos, dir = lead.Dir;
            float along = to.x * dir.x + to.y * dir.y;
            if (!lead.Moving || along >= 0 || V2.Dist(u.Pos, lead.Pos) > i * 0.75f + 0.5f) return goal;
            u.Dir = dir;
            return goal - dir * along;
        }

        /// <summary>Сколько места вбок нужно бегущему ведущему.</summary>
        const float Berth = 0.95f;

        /// <summary>Кто оказался у ведущего на пути, отступает вбок.</summary>
        void GiveWay(int i, float dt)
        {
            Unit u = Party[i], lead = Party[0];
            if (!lead.Moving) return;
            V2 off = u.Pos - lead.Pos, dir = lead.Dir, right = new V2(dir.y, -dir.x);
            float ahead = off.x * dir.x + off.y * dir.y, side = off.x * right.x + off.y * right.y;
            if (ahead < -0.3f || ahead > 2.3f || Math.Abs(side) >= Berth) return;
            float way = side > 0.05f ? 1 : side < -0.05f ? -1 : i % 2 == 0 ? 1 : -1;
            V2 to = u.Pos + right * (way * (Berth - Math.Abs(side)) * Math.Min(1, dt * 10));
            if (V2.Dist(Map.Resolve(to, 0.3f, OpenGates, Vip), to) < 0.01f) u.Pos = to;
        }

        /// <summary>Герой отходит от своих и от туши врага. В походе хватает прежнего расстояния.</summary>
        void MakeRoom(int i, float dt)
        {
            Unit u = Party[i];
            for (int j = 0; j < i; j++)
            {
                V2 away = u.Pos - Party[j].Pos;
                if (!inRanks)
                {
                    // На ходу важно, чтобы один не закрывал другого в кадре: камера смотрит с юга сверху, поэтому стоящие друг за другом
                    // сливаются раньше, чем стоящие бок о бок, и расходятся в основном вбок
                    float seen = new V2(away.x, away.y * Deep).Len;
                    if (seen >= Apart || u.Trek.Blocked && V2.Dist(u.Pos, Party[j].Pos) > 0.5f) continue; // выбирается из-за стены: не до порядка
                    float side = away.x > 0.02f ? 1 : away.x < -0.02f ? -1 : i % 2 == 0 ? 1 : -1;
                    V2 step = new V2(side * Math.Max(0.35f, Math.Abs(away.x)), away.y * 0.4f).Norm;
                    V2 to = u.Pos + step * ((Apart - seen) * Math.Min(1, dt * 7));
                    if (V2.Dist(Map.Resolve(to, 0.3f, OpenGates, Vip), to) < 0.01f) u.Pos = to; // к перилам и скалам не прижимает
                    continue;
                }
                float l = away.Len;
                if (l < Abreast) u.Pos = u.Pos + (l < 0.01f ? new V2(0.7f, -0.7f) : away * (1 / l)) * ((Abreast - l) * Math.Min(1, dt * 6));
            }
            if (!inRanks) return;
            foreach (var e in mob)
            {
                V2 push = Off(e, u.Pos, Elbow);
                if (push.SqrLen > 0) u.Pos = u.Pos + push * Math.Min(1, dt * (e.Def.Boss ? 6 : 2.5f));
            }
        }

        /// <summary>Насколько и куда отодвинуть точку, чтобы она вышла из тела врага.</summary>
        static V2 Off(Enemy e, V2 p, float room)
        {
            EnemyDef d = e.Def;
            V2 near = d.Fore > 0 ? Map.OnSegment(e.Pos - e.Dir * (d.Back - d.Half * 0.5f), e.Pos + e.Dir * (d.Fore - d.Half * 0.5f), p) : e.Pos;
            V2 away = p - near;
            float l = away.Len, min = d.Half + room;
            if (l >= min) return new V2(0, 0);
            return l < 0.01f ? new V2(e.Dir.y, -e.Dir.x) * min : away * ((min - l) / l);
        }

        /// <summary>Кого бьёт враг ближнего боя: стоящий отряд — ближнего, но не все одного, идущий — всегда ведущего.</summary>
        int PreyOf(Enemy e)
        {
            if (!inRanks || Party.Count == 1 || e.Def.Boss || e.Def.Shoots || e.Def.Pots > 0) return 0;
            if (e.Windup > 0) return Math.Min(e.Prey, Party.Count - 1);
            int best = 0;
            float least = 1e9f;
            for (int i = 0; i < Party.Count; i++)
            {
                // Ведущий и бойцы принимают удар на себя, до стрелков за их спинами доходят реже
                float score = V2.Dist(e.Pos, Party[i].Pos) - (e.Prey == i ? 0.7f : 0) - (i == 0 ? 0.9f : Party[i].Hero.Type == DamageType.Melee ? 0.3f : -0.6f);
                int busy = 0;
                foreach (var o in mob) if (o != e && o.Prey == i && !o.Def.Shoots && o.Def.Pots == 0) busy++;
                score += busy * 0.45f - (i == 0 && busy == 0 ? 1.6f : 0); // без противника ведущий не остаётся
                if (score < least) { least = score; best = i; }
            }
            return best;
        }

        /// <summary>Идёт к жертве. Кто упёрся в спины своих, стоит и ждёт, а не топчется на месте.</summary>
        void ComeUp(Enemy e, Unit prey, float near, float reach, float dt)
        {
            bool queue = near < reach + 2.2f && SinceFight < 2; // бой идёт рядом: это очередь, а не «застрял» и не «не достаёт»
            if (queue) e.Lost = e.Hunt = 0;
            if (e.Wait > 0) { e.Wait -= dt; if (queue) return; }
            Walk(e, WayTo(e, prey.Pos), e.Def.Speed, dt);
            // Насколько подошёл на самом деле, считая толчки соседей с прошлого шага
            e.Slip = near > e.Far - e.Def.Speed * dt * 0.2f ? e.Slip + dt : Math.Max(0, e.Slip - dt * 2);
            e.Far = near;
            if (!queue || e.Slip < 0.5f) return;
            e.Slip = 0;
            e.Wait = 0.8f;
        }

        /// <summary>Дорога к жертве в обход своих: кто подошёл вторым, заходит сбоку, и отряд оказывается в кольце.</summary>
        V2 WayTo(Enemy e, V2 to)
        {
            V2 way = to - e.Pos;
            float far = way.Len;
            if (far < 0.1f) return to;
            V2 dir = way * (1 / far);
            float side = 0;
            foreach (var o in mob)
            {
                if (o == e) continue;
                V2 r = o.Pos - e.Pos;
                float ahead = r.x * dir.x + r.y * dir.y, off = dir.x * r.y - dir.y * r.x, wide = e.Def.Half + o.Def.Half + 0.3f;
                if (ahead < 0.1f || ahead > Math.Min(far, 3.2f) || Math.Abs(off) > wide) continue;
                side -= (Math.Abs(off) < 0.05f ? (e.Index % 2 == 0 ? 1 : -1) : Math.Sign(off)) * (1 - Math.Abs(off) / wide);
            }
            if (side == 0) return to;
            side = Math.Max(-1, Math.Min(1, side)) * 1.3f;
            return e.Pos + (dir + new V2(-dir.y, dir.x) * side).Norm * Math.Min(far, 2);
        }

        /// <summary>Враг выбирается из чужих тел: из своих и, когда отряд стоит, из героев.</summary>
        void Jostle(Enemy e, float dt)
        {
            var push = new V2(0, 0);
            foreach (var o in mob)
            {
                if (o == e) continue;
                float reach = e.Def.Half + o.Def.Half + 0.1f;
                float far = V2.Dist(e.Pos, o.Pos);
                if (far > reach + e.Def.Fore + o.Def.Back + o.Def.Fore) continue;
                // Длинное тело раздвигают в трёх точках: морда, середина и хвост
                for (int k = 0; k < (e.Def.Fore > 0 ? 3 : 1); k++)
                {
                    V2 mine = k == 0 ? e.Pos : k == 1 ? e.Pos + e.Dir * (e.Def.Fore * 0.7f) : e.Pos - e.Dir * (e.Def.Back * 0.7f);
                    push = push + Off(o, mine, e.Def.Half + 0.1f) * (o.Def.Boss ? 1 : 0.5f);
                }
            }
            for (int i = 0; i < (inRanks ? Party.Count : 1); i++) push = push - Off(e, Party[i].Pos, Elbow);
            float l = push.Len;
            if (l < 0.03f) return;
            float step = Math.Min(l * Math.Min(1, dt * 10), 2.8f * dt) * (e.Windup > 0 ? 0.35f : 1), r = Math.Min(0.7f, e.Def.Radius);
            e.Pos = Around(Map.Resolve(e.Pos + push * (step / l), r, OpenGates, Vip), r);
            if (step > dt * 0.8f) e.Moving = true;
        }

        /// <summary>
        /// Высокий босс между камерой и стоящим отрядом закрыл бы бойцов спиной. Поэтому он обходит отряд сбоку, не отступая.
        /// </summary>
        void GoRound(Enemy e, V2 apart, float dt)
        {
            float beside = e.Def.Half + 0.9f;
            if (!e.Close || stands < 0.4f || apart.y > -0.2f || Math.Abs(apart.x) >= beside || apart.Len > e.Def.Radius + 2.6f) return;
            V2 round = new V2(-apart.y, apart.x).Norm * (apart.x >= 0 ? 1 : -1);
            float r = Math.Min(0.7f, e.Def.Radius);
            e.Pos = Around(Map.Resolve(e.Pos + round * ((e.Windup > 0 ? 0.8f : 2.2f) * dt), r, OpenGates, Vip), r);
            e.Moving = true;
        }

        /// <summary>
        /// Босс не стоит на отряде. Вынырнул из-под земли прямо под ногами или добежал до отряда рывком, тогда он пятится,
        /// пока не окажется перед бойцами: иначе его туша закрывает весь отряд. Во время приёма не двигается.
        /// </summary>
        void StepOff(Enemy e, float dt)
        {
            if (Dead || e.Act != BossMove.None || e.SlamWarn > 0 || e.Breath > 0 || e.Rain > 0 || e.Roar > 0 || e.Stun > 0 || e.Under) return;
            // Ближе этого не нужно: дотягивается он с Radius + 1.3, см. Fight, поэтому шаг назад и шаг вперёд не спорят
            V2 apart = e.Pos - Pos;
            float l = e.Def.Radius + 1.15f - apart.Len;
            if (l <= 0.02f) { GoRound(e, apart, dt); return; }
            // Отряд ровно под брюхом: отходит вглубь экрана, туда, где не закроет его собой
            V2 way = apart.Len < e.Def.Half * 0.6f ? new V2(apart.x * 0.5f, 1).Norm : apart.Norm;
            float r = Math.Min(0.7f, e.Def.Radius), step = Math.Min(l, 3.4f * dt), side = apart.x < 0 ? -1 : 1;
            if ((e.AsideTime -= dt) > 0) way = e.Aside;
            // За спиной ворота или скала: тогда вбок, а если и там тесно, то вперёд
            for (int i = 0; i < 4; i++)
            {
                V2 to = i == 0 ? way : i == 1 ? new V2(side, 0) : i == 2 ? new V2(-side, 0) : new V2(0, -1);
                V2 at = Around(Map.Resolve(e.Pos + to * step, r, OpenGates, Vip), r);
                if ((at - e.Pos).Len < step * 0.6f) continue;
                // Выбранной стороны держится полсекунды, иначе топтался бы на месте
                if (i > 0) { e.Aside = to; e.AsideTime = 0.5f; }
                e.Pos = at;
                break;
            }
            e.Moving = true;
        }
    }
}
