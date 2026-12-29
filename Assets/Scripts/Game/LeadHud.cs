using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Кто ведёт отряд. Нажатие на портрет внизу экрана ставит героя вперёд, его место на панели всегда первое,
    /// в золотой рамке и под знаменем.
    /// </summary>
    public partial class Hud
    {
        Image leadRim, leadMark;
        float leadPop = 9;
        int leadFrom;
        const float LeadPopTime = 0.34f;

        /// <summary>Портрет: героя вперёд, ведущий и пустое место открывают окно отряда.</summary>
        void PressSlot(int i)
        {
            bool vip = i == slots.Length - 1;
            int at = SeatOf(i);
            if (at > 0 && at < world.Team.Count) { MakeLeader(world.Team[at]); return; }
            if (vip) OpenVipSlot(); else OpenSquad();
        }

        /// <summary>Ставит героя во главе отряда. Титан сначала должен вернуться в человека.</summary>
        void MakeLeader(string id)
        {
            if (!world.Lead(id))
            {
                if (OnSound != null) OnSound("no");
                if (world.IsTitan) Toast("titan", Lang.T("Сейчас ведёт Титан"), Lang.T("Ведущего можно сменить, когда облик пройдёт"));
                return;
            }
            Click();
            Refresh();
        }

        /// <summary>Портреты поменялись местами: оба подпрыгивают.</summary>
        public void NewLeader(int from) { leadPop = 0; leadFrom = from; }

        void TickLead(float dt)
        {
            if (leadPop > LeadPopTime) return;
            leadPop += dt;
            float u = Mathf.Clamp01(leadPop / LeadPopTime), up = 1 + Mathf.Sin(u * Mathf.PI) * 0.2f;
            for (int i = 0; i < slots.Length; i++)
                if (i == 0 || SeatOf(i) == leadFrom) slots[i].transform.localScale = Vector3.one * (i == 0 ? up : 2 - up);
            leadRim.rectTransform.localScale = Vector3.one * up;
        }
    }
}
