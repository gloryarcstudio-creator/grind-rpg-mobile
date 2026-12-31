using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Зазор между зверем и тем, кого он бьёт. Правила ставят в круг середину тела, поэтому длинный зверь стоял мордой
    /// прямо в герое, а сверху её накрывала ещё и полоска здоровья отряда. Теперь в бою низкий зверь рисуется чуть позади
    /// своего места: морду видно целиком. На ударе он выбрасывается вперёд и тут же отходит. На сам бой это не влияет.
    /// </summary>
    public partial class Actor
    {
        /// <summary>Просвет до середины героя сбоку, и самый большой отступ.</summary>
        const float SideGap = 0.85f, MostBerth = 1.7f;
        /// <summary>Камера смотрит под 54 градуса: сколько на экране даёт метр по земле и метр вверх.</summary>
        const float AlongScreen = 0.81f, UpScreen = 0.59f, PastBar = 1.95f;
        float berth, headHigh = -1;

        /// <summary>На сколько тело стоит позади своего места.</summary>
        public Vector3 Berth { get; private set; }

        /// <summary>fight — зверь в драке; reach — с какого расстояния он бьёт.</summary>
        public void KeepOff(float dt, bool fight, float reach)
        {
            if (dying) return;
            if (headHigh < 0) headHigh = maw < 0 || skull < 0 || Look.Idle != "Guard" || Look.Lift > 0 || Look.Hover > 0 ? 0 : Mathf.Max(0.1f, Stood(skull).y);
            if (headHigh <= 0) return;
            float a = facing * Mathf.Deg2Rad;
            Vector3 way = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a));
            float want = 0;
            if (fight)
            {
                // Кто подошёл с дальней стороны, встаёт так, чтобы морда была выше полоски здоровья
                float clear = Mathf.Lerp(SideGap, Mathf.Max(SideGap, (PastBar - headHigh * size * UpScreen) / AlongScreen), Mathf.Clamp01(-way.z * 1.4f));
                want = Mathf.Clamp(model.Snout * size + clear - reach, 0, MostBerth);
            }
            berth = Mathf.Lerp(berth, want, 1 - Mathf.Exp(-dt * 5));
            float leap = 0;
            if (act != null && !actFlinch && !idling && actHit > 0.01f)
                leap = actTime < actHit ? Mathf.SmoothStep(0, 1, (actTime / actHit - 0.55f) / 0.45f) : 1 - Mathf.SmoothStep(0, 1, (actTime - actHit - 0.12f) / Mathf.Max(0.1f, (act.Time - actHit) * 0.7f));
            Berth = way * (-berth * (1 - 0.68f * leap));
        }
    }
}
