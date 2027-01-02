using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Камера в драке. Экран телефона узкий: стрелок бьёт за пять с половиной метров, а от ведущего до края всего три с половиной.
    /// Поэтому, пока идёт бой, камера сдвигается в сторону врагов и отходит, чтобы все, кто бьёт отряд, были на виду.
    /// </summary>
    public partial class GameRoot
    {
        /// <summary>Дальше по ширине камера в обычной драке не показывает и дальше вбок от ведущего не уходит.</summary>
        const float ViewFight = 8.8f, LeanMost = 1.6f;
        /// <summary>С какого расстояния враг попадает в кадр и с какого выпадает, сколько места оставить за его спиной.</summary>
        const float FoeIn = 7, FoeOut = 8.5f, FoeRoom = 0.65f, LeanStep = 0.55f;
        /// <summary>Сколько секунд камера ещё ждёт на месте после драки: следующий враг часто уже рядом.</summary>
        const float FightRest = 0.9f;

        /// <summary>
        /// В драке с несколькими врагами камера смотрит круче и чуть дальше: бойцы на экране становятся ниже, а ряды расходятся,
        /// и спина ведущего меньше закрывает тех, кого он бьёт. ViewMany — ширина такой драки.
        /// </summary>
        const float FightTilt = 6, ViewMany = 8.2f;
        float fightTilt;

        Beyond beyond;
        readonly System.Collections.Generic.HashSet<Enemy> framed = new System.Collections.Generic.HashSet<Enemy>();
        /// <summary>
        /// Верх экрана занимают карта, задание и кошелёк, а низ пустует. Враг дальше RiseFrom метров вверх уже прячется под ними,
        /// поэтому камера поднимается, и отряд с дракой съезжают ниже. RiseMost — самый большой подъём.
        /// </summary>
        const float RiseFrom = 3.2f, RiseShare = 0.6f, RiseMost = 1.7f, RiseStep = 0.4f;
        float fightUp, fightRise, fightRiseTo;
        float fightLeft, fightRight, fightRest, fightLean, fightLeanTo, fightWide;

        /// <summary>Насколько сдвинуться вбок и какую ширину показать, чтобы бой был в кадре. room — ширина без боя.</summary>
        void FrameFight(float dt, ref float room)
        {
            float left = 0, right = 0, up = 0;
            bool any = false;
            int many = 0;
            if (!world.Dead && world.Duel == null && hud.TalkFolk < 0)
                foreach (var e in world.Enemies)
                {
                    float away = V2.Dist(e.Pos, world.Pos);
                    if (!e.Alive || !e.Angry || e.Damage <= 0 || away > (framed.Contains(e) ? FoeOut : FoeIn)) { framed.Remove(e); continue; }
                    framed.Add(e);
                    any = true;
                    many++;
                    float side = e.Pos.x - world.Pos.x, half = e.Def.Radius * e.Def.Scale + FoeRoom;
                    left = Mathf.Max(left, half - side);
                    right = Mathf.Max(right, half + side);
                    up = Mathf.Max(up, e.Pos.y - world.Pos.y);
                }
            else framed.Clear();
            fightRest = any ? FightRest : Mathf.Max(0, fightRest - dt);
            if (any) { fightLeft = left; fightRight = right; fightUp = up; }
            float wide = room;
            fightTilt = Mathf.MoveTowards(fightTilt, many > 1 || fightRest > 0 && fightTilt > 0 && many > 0 || world.Duel != null ? 1 : fightRest > 0 ? fightTilt : 0, dt * 0.9f);
            if (many > 1) wide = Mathf.Max(room, Mathf.Lerp(room, ViewMany, Mathf.Min(1, (many - 1) / 2f)));
            if (fightRest > 0)
            {
                // Помещаются и так: камера стоит на ведущем. Нет: сперва сдвигается, потом отходит
                float over = Mathf.Max(fightLeft, fightRight) - room * 0.5f;
                float lean = over <= 0 ? 0 : Mathf.Min(LeanMost, Mathf.Min(over, Mathf.Abs(fightRight - fightLeft) * 0.5f));
                float to = fightRight > fightLeft ? lean : -lean;
                wide = Mathf.Clamp(2 * (Mathf.Max(fightLeft, fightRight) - lean), wide, Mathf.Max(room, ViewFight));
                if (world.Party[0].Moving) to *= 0.6f; // на бегу важнее видеть, куда бежишь
                // Мелкие шаги врагов камеру не трогают, иначе она качалась бы вслед за каждым
                if (Mathf.Abs(to - fightLeanTo) > LeanStep || fightRest < FightRest * 0.5f) fightLeanTo = to;
            }
            else fightLeanTo = 0;
            float high = fightRest <= 0 ? 0 : Mathf.Clamp((fightUp - RiseFrom) * RiseShare, 0, RiseMost) * (world.Party[0].Moving ? 0.6f : 1);
            if (Mathf.Abs(high - fightRiseTo) > RiseStep || fightRest < FightRest * 0.5f) fightRiseTo = high;
            fightRise += (fightRiseTo - fightRise) * (1 - Mathf.Exp(-dt * 2.6f));
            fightLean += (fightLeanTo - fightLean) * (1 - Mathf.Exp(-dt * 3.2f));
            // Ширина тоже меняется ступенями, но назад камера подходит только после драки
            if (fightRest <= 0) fightWide = 0;
            else if (wide > fightWide + 0.25f) fightWide = wide;
            room = Mathf.Max(room, fightWide);
        }
    }
}
