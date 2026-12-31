using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Питомец, который сейчас идёт с отрядом. Ударить его нельзя: здоровье у отряда общее.</summary>
    public class Companion
    {
        public PetDef Def;
        public V2 Pos, Dir = new V2(0, 1);
        public float Cooldown, Windup;
        public bool Moving;
        /// <summary>Кого питомец сейчас бьёт.</summary>
        public Enemy Foe;
        /// <summary>Стоит у своего места: мелкие шаги ведущего его не трогают.</summary>
        public bool Stood;
    }

    /// <summary>Правила питомцев: как открываются, растут, помогают и ходят за отрядом.</summary>
    public partial class World
    {
        /// <summary>Замах питомца: столько секунд от начала удара до урона.</summary>
        public const float PetWindup = 0.3f;

        /// <summary>Открытые питомцы и их опыт.</summary>
        public readonly Dictionary<string, int> Pets = new Dictionary<string, int>();
        /// <summary>Кто идёт с отрядом. null, если питомца нет.</summary>
        public Companion Buddy;
        /// <summary>Через сколько секунд умение питомца сработает снова (лечение, спасение).</summary>
        public float PetSkillIn;

        Enemy struck;
        float struckAgo = 99;
        int petHits, petWins;

        // ---------- Уровни ----------
        public bool HasPet(string id) { return Pets.ContainsKey(id); }

        /// <summary>Уровень питомца и сколько опыта набрано внутри уровня.</summary>
        public int PetLevel(string id, out int into)
        {
            Pets.TryGetValue(id, out into);
            int level = 1;
            while (level < Content.PetMaxLevel && into >= Content.PetNeed(level)) { into -= Content.PetNeed(level); level++; }
            return level;
        }

        public int PetLevel(string id) { int into; return PetLevel(id, out into); }

        /// <summary>Уровень самого взрослого питомца, 0 — питомцев нет.</summary>
        int BestPet { get { int best = 0; foreach (var kv in Pets) best = Math.Max(best, PetLevel(kv.Key)); return best; } }

        /// <summary>Сила умения идущего с отрядом питомца, 0 — умение другое или питомца нет.</summary>
        public float PetPower(PetSkill skill) { return Buddy != null && Buddy.Def.Skill == skill ? Buddy.Def.Power(PetLevel(Buddy.Def.Id)) : 0; }

        public float PetDamage(PetDef p) { return PetDamage(p, PetLevel(p.Id)); }
        public float PetDamage(PetDef p, int level)
        {
            float best = 0;
            foreach (var u in Party) best = Math.Max(best, Punch(u.Hero));
            return best * p.Share * (1 + Content.PetDamageStep * (level - 1));
        }

        void GrowPet(string id, int xp)
        {
            int before = PetLevel(id);
            if (before == Content.PetMaxLevel) return;
            float full = MaxHp;
            Pets[id] += xp;
            int now = PetLevel(id);
            if (now == before) return;
            Hp += Math.Max(0, MaxHp - full);
            Emit(new GameEvent { Type = Ev.PetLevelUp, Id = id, Value = now, From = Buddy != null ? Buddy.Pos : Pos });
            CheckQuest();
        }

        /// <summary>Угощение за кристаллы: сразу даёт опыт.</summary>
        public bool FeedPet(string id)
        {
            if (!HasPet(id) || Crystals < Content.PetFeedPrice || PetLevel(id) == Content.PetMaxLevel) return false;
            Crystals -= Content.PetFeedPrice;
            GrowPet(id, Content.PetFeedXp * (1 + Circle));
            return true;
        }

        // ---------- Открытие и выбор ----------
        public bool PetOpen(PetDef p)
        {
            if (p.Vip > 0) return Vip >= p.Vip;
            return Circle > p.Circle || Circle == p.Circle && BeatenNow(p.Boss) > 0;
        }

        /// <summary>Выдаёт всех питомцев, условия которых выполнены. tell — рассказать об этом игроку.</summary>
        void OpenPets(V2 from, bool tell)
        {
            foreach (var p in Content.Pets)
            {
                if (HasPet(p.Id) || !PetOpen(p)) continue;
                Pets[p.Id] = 0;
                if (Buddy == null) { SetPet(p.Id); Buddy.Pos = from; }
                if (tell) Emit(new GameEvent { Type = Ev.PetGained, Id = p.Id, From = from });
            }
        }

        /// <summary>Берёт питомца с собой. null отпускает текущего.</summary>
        public bool SetPet(string id)
        {
            if (id != null && !HasPet(id)) return false;
            float part = Hp / MaxHp;
            V2 at = Buddy != null ? Buddy.Pos : Pos + new V2(-1.2f, -0.4f);
            Buddy = id == null ? null : new Companion { Def = Content.Pet(id), Pos = at, Cooldown = 0.6f };
            Hp = MaxHp * part;
            petHits = petWins = 0;
            if (id != null) PetSkillIn = Math.Max(PetSkillIn, Buddy.Def.Skill == PetSkill.Healer ? Buddy.Def.Every : 0);
            return true;
        }

        /// <summary>Возвращает купленный VIP новой игре: он не стирается вместе с прогрессом.</summary>
        public void KeepVip(int points, int dailyDay)
        {
            VipPoints = points;
            DailyDay = dailyDay;
            FillTeam();
            OpenPets(Pos, false);
        }

        // ---------- Умения ----------
        void PetWin(Enemy e)
        {
            if (Buddy == null) return;
            PetDef p = Buddy.Def;
            GrowPet(p.Id, (e.Def.Boss ? Content.PetBossXp : 1) * (1 + Circle));
            if (p.Skill != PetSkill.Finder && p.Skill != PetSkill.Digger || ++petWins < p.Every) return;
            petWins = 0;
            if (p.Skill == PetSkill.Digger) { GainSouls((int)PetPower(PetSkill.Digger), Buddy.Pos); return; }
            int found = Loot((int)PetPower(PetSkill.Finder));
            Crystals += found;
            Emit(new GameEvent { Type = Ev.Crystals, Value = found, From = Buddy.Pos });
        }

        /// <summary>Камушек закрывает собой отряд от каждого N-го удара.</summary>
        bool PetBlocks()
        {
            float every = PetPower(PetSkill.Shield);
            if (every <= 0 || ++petHits < (int)Math.Round(every)) return false;
            petHits = 0;
            SinceFight = 0;
            Emit(new GameEvent { Type = Ev.PetBlocked, From = Pos, To = Buddy.Pos });
            return true;
        }

        /// <summary>Жар-птица не даёт отряду погибнуть, если уже отдохнула.</summary>
        bool PetSaves()
        {
            if (PetPower(PetSkill.Phoenix) <= 0 || PetSkillIn > 0) return false;
            PetSkillIn = Buddy.Def.Every;
            Hp = MaxHp * Content.PhoenixHp;
            Emit(new GameEvent { Type = Ev.PetSaved, Value = Hp, From = Pos });
            return true;
        }

        // ---------- На поле ----------
        /// <summary>Питомец защищает отряд и добивает тех, кого бьют герои. Сам драку не начинает.</summary>
        Enemy PetTarget()
        {
            Enemy foe = Nearest(Pos, 6.5f, true);
            if (foe != null) return foe;
            return struck != null && struck.Alive && struckAgo < 1.6f && V2.Dist(struck.Pos, Pos) < 7.5f ? struck : null;
        }

        void TickPet(float dt)
        {
            struckAgo += dt;
            PetSkillIn = Math.Max(0, PetSkillIn - dt);
            Companion p = Buddy;
            if (p == null) return;
            p.Moving = false;
            p.Cooldown -= dt;
            if (Dead) { p.Foe = null; p.Windup = 0; return; }
            PetRoom(p, dt);

            if (p.Def.Skill == PetSkill.Healer && PetSkillIn <= 0 && Hp < MaxHp * 0.95f)
            {
                PetSkillIn = p.Def.Every;
                float heal = Math.Min(MaxHp - Hp, MaxHp * PetPower(PetSkill.Healer));
                Hp += heal;
                Emit(new GameEvent { Type = Ev.Healed, Value = heal, From = Pos, Id = p.Def.Id });
            }

            if (p.Windup > 0)
            {
                p.Windup -= dt;
                if (p.Foe != null) p.Dir = (p.Foe.Pos - p.Pos).Norm;
                if (p.Windup > 0) return;
                if (p.Foe == null || !p.Foe.Alive) return;
                if (p.Def.Shoots) Shots.Add(new Shot { Pet = true, Pos = p.Pos + p.Dir * 0.4f, Dir = p.Dir, Speed = 10, Life = 1.6f, Damage = PetDamage(p.Def), Type = p.Def.Type, Target = p.Foe, Look = p.Def.Id });
                else if (V2.Dist(p.Foe.Pos, p.Pos) < p.Foe.Def.Radius + p.Def.Range + 0.7f) Hurt(p.Foe, PetDamage(p.Def), p.Def.Type, p.Def.Id);
                return;
            }

            p.Foe = PetTarget();
            V2 goal = PetPlace();
            float stop = 0.35f, reach = 0;
            if (p.Foe != null)
            {
                reach = p.Foe.Def.Radius + p.Def.Range;
                float far = V2.Dist(p.Foe.Pos, p.Pos);
                if (far <= reach && p.Cooldown <= 0)
                {
                    p.Cooldown = p.Def.Cooldown;
                    p.Windup = PetWindup;
                    p.Dir = (p.Foe.Pos - p.Pos).Norm;
                    Emit(new GameEvent { Type = Ev.PetAttack, Id = p.Def.Id, From = p.Pos, To = p.Foe.Pos });
                    return;
                }
                // Стрелок держится у отряда, остальные подбегают к врагу сбоку от героев
                if (!p.Def.Shoots)
                {
                    goal = PetSpot(p, reach * 0.8f);
                    stop = reach * 0.2f;
                }
            }

            float d = V2.Dist(goal, p.Pos);
            if (Astrayed(petTrek, p.Pos)) { p.Pos = PetPlace(); return; }
            // Встал у своего места и не семенит за каждым шагом ведущего: снова идёт, только когда отстал заметно
            if (d <= (p.Stood ? stop + 0.4f : stop * 0.5f)) { p.Stood = true; if (p.Foe != null) p.Dir = (p.Foe.Pos - p.Pos).Norm; return; }
            p.Stood = false;
            p.Moving = true;
            float haste;
            V2 way = p.Def.Flies ? goal : Toward(petTrek, p.Pos, goal, 4, dt, out haste);
            haste = V2.Dist(p.Pos, Pos) > Behindhand + 1 ? 1.65f : p.Foe != null ? 1.35f : Math.Min(1.35f, 0.75f + d * 0.3f);
            p.Dir = (way - p.Pos).Norm;
            p.Pos = p.Pos + p.Dir * Math.Min(V2.Dist(way, p.Pos), Speed * haste * dt);
            if (!p.Def.Flies) p.Pos = Map.Resolve(p.Pos, 0.25f, OpenGates, Vip);
        }

        readonly Trek petTrek = new Trek();

        static readonly float[] petSpots = { 0, 0.6f, -0.6f, 1.2f, -1.2f, 1.9f, -1.9f, 2.7f };

        /// <summary>Откуда питомцу кусать: поближе к нему, но не там, где уже стоит герой.</summary>
        V2 PetSpot(Companion p, float far)
        {
            V2 foe = p.Foe.Pos, side = (p.Pos - foe).Norm, best = p.Pos;
            if (side.SqrLen < 0.01f) side = new V2(-1, 0);
            float least = 1e9f;
            foreach (float turn in petSpots)
            {
                V2 at = foe + Turn(side, turn) * far;
                float score = V2.Dist(at, p.Pos) * 0.5f + V2.Dist(Map.Resolve(at, 0.25f, OpenGates, Vip), at) * 5;
                foreach (var u in Party) score += Math.Max(0, 1.05f - V2.Dist(u.Pos, at)) * 4;
                if (score < least) { least = score; best = at; }
            }
            return best;
        }

        /// <summary>Питомец не стоит под ногами у героев: от каждого отходит в сторону, а в бою ещё и вокруг врага, чтобы не выйти из удара.</summary>
        void PetRoom(Companion p, float dt)
        {
            if (p.Def.Flies || p.Foe == null && Party[0].Moving) return;
            foreach (var u in Party)
            {
                float gap = u == Party[0] ? 1f : 0.8f;
                V2 away = p.Pos - u.Pos;
                float l = away.Len;
                if (l >= gap) continue;
                away = l < 0.01f ? new V2(0.7f, -0.7f) : away * (1 / l);
                if (p.Foe != null)
                {
                    V2 r = (p.Pos - p.Foe.Pos).Norm, side = new V2(-r.y, r.x);
                    if (side.x * away.x + side.y * away.y < 0) side = side * -1f;
                    away = (away + side * 1.4f).Norm;
                }
                p.Pos = Map.Resolve(p.Pos + away * ((gap - l) * Math.Min(1, dt * 9)), 0.25f, OpenGates, Vip);
            }
        }

        /// <summary>Место питомца: сбоку и чуть позади ведущего.</summary>
        V2 PetPlace()
        {
            V2 dir = Party[0].Dir, left = new V2(dir.y, -dir.x) * (crossed ? 1f : -1f); // после разворота остаётся на своей стороне, см. Steer
            V2 at = trail.Count > 2 && V2.Dist(trail[2], Pos) < 3 ? trail[2] : Pos - dir * 0.5f; // впереди бойца, который идёт с той же стороны
            at = Nook(at, at + left * 0.85f);
            return Nook(at, at + left * 1.1f);
        }

        // ---------- Сохранение ----------
        void SavePets(System.Text.StringBuilder sb)
        {
            sb.Append(";pets=");
            bool first = true;
            foreach (var kv in Pets) { sb.Append(first ? "" : ",").Append(kv.Key).Append(':').Append(kv.Value); first = false; }
            sb.Append(";pet=").Append(Buddy == null ? "" : Buddy.Def.Id).Append(',').Append((int)Math.Ceiling(PetSkillIn));
        }

        void LoadPets(Dictionary<string, string> map, V2 at)
        {
            Pets.Clear();
            Buddy = null;
            string list;
            if (!map.TryGetValue("pets", out list))
            {
                // Сохранение из версии без питомцев: выдаём тех, чьи боссы уже побеждены, и сдвигаем номер задания
                if (Circle == 0 && Quest >= Content.PetQuest) Quest++;
                OpenPets(at, false);
                return;
            }
            var c = System.Globalization.CultureInfo.InvariantCulture;
            foreach (string s in list.Split(',')) if (s.Length > 0) { string[] kv = s.Split(':'); Content.Pet(kv[0]); Pets[kv[0]] = int.Parse(kv[1], c); }
            string[] now = map["pet"].Split(',');
            if (now[0].Length > 0) { SetPet(now[0]); Buddy.Pos = at + new V2(-1.4f, -0.6f); }
            PetSkillIn = int.Parse(now[1], c);
            OpenPets(at, false);
        }
    }
}
