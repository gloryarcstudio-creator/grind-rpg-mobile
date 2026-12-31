using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Зазор между врагом и тем, кого он бьёт. Правила ставят в круг середину тела, поэтому длинный зверь стоял мордой
    /// прямо в герое, а сверху его накрывала ещё и полоска здоровья отряда. За ней же пропадали целиком невысокие люди:
    /// гоблины, разбойники, бесы. Теперь в бою враг рисуется чуть позади своего места: зверю видно морду, человеку голову и
    /// грудь. На ударе он выбрасывается вперёд и тут же отходит. На сам бой это не влияет.
    /// </summary>
    public partial class Actor
    {
        /// <summary>Просвет до середины героя сбоку, и самый большой отступ.</summary>
        const float SideGap = 0.85f, MostBerth = 1.7f;
        /// <summary>Камера смотрит под 54 градуса: сколько на экране даёт метр по земле и метр вверх.</summary>
        const float AlongScreen = 0.81f, UpScreen = 0.59f, PastBar = 1.95f;
        /// <summary>Что должно быть видно над полоской: у зверя морда, у человека грудь. lookout — высота этого места, prow — как далеко оно впереди.</summary>
        float berth, lookout = -1, prow;

        /// <summary>На сколько тело стоит позади своего места.</summary>
        public Vector3 Berth { get; private set; }

        /// <summary>fight — зверь в драке; reach — с какого расстояния он бьёт.</summary>
        public void KeepOff(float dt, bool fight, float reach)
        {
            if (dying) return;
            if (lookout < 0)
            {
                lookout = 0;
                if (skull >= 0 && Look.Lift <= 0 && Look.Hover <= 0)
                {
                    if (maw >= 0 && Look.Idle == "Guard") { lookout = Mathf.Max(0.1f, Stood(skull).y); prow = model.Snout; }
                    else if (limber) { lookout = Stood(chestBone).y * 0.15f; prow = 0.2f; }
                }
            }
            if (lookout <= 0) return;
            float a = facing * Mathf.Deg2Rad;
            Vector3 way = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a));
            float want = 0;
            if (fight)
            {
                // Кто подошёл с дальней стороны, встаёт так, чтобы морда была выше полоски здоровья
                float clear = Mathf.Lerp(SideGap, Mathf.Max(SideGap, (PastBar - lookout * size * UpScreen) / AlongScreen), Mathf.Clamp01(-way.z * 1.4f));
                want = Mathf.Clamp(prow * size + clear - reach, 0, MostBerth);
            }
            berth = Mathf.Lerp(berth, want, 1 - Mathf.Exp(-dt * 5));
            float leap = 0;
            if (act != null && !actFlinch && !idling && actHit > 0.01f)
                leap = actTime < actHit ? Mathf.SmoothStep(0, 1, (actTime / actHit - 0.55f) / 0.45f) : 1 - Mathf.SmoothStep(0, 1, (actTime - actHit - 0.12f) / Mathf.Max(0.1f, (act.Time - actHit) * 0.7f));
            Berth = way * (-berth * (1 - 0.68f * leap));
        }
    }
}
