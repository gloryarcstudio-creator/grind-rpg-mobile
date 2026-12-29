using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Заставка: отряд сидит у своего костра, над ним название игры. Касание начинает игру,
    /// и камера поднимается от огня на обычное место. Мир всё это время стоит.
    /// </summary>
    public partial class Hud
    {
        /// <summary>За сколько секунд камера поднимается и сколько перед этим нельзя пропустить заставку случайным касанием.</summary>
        const float RiseLasts = 1.5f, FrontHolds = 0.35f;
        public const float LogoWide = 640, LogoTall = 400, LogoAt = -262;

        GameObject front;
        RectTransform frontLogo, frontTap;
        Button frontGlobe;
        Image frontName;
        CanvasGroup frontLook, tapLook;
        CanvasGroup safeLook;
        float frontAge, rise, uiIn = 1;

        /// <summary>Игрок коснулся заставки.</summary>
        public UnityAction OnBegin;

        /// <summary>1 — камера внизу у костра, 0 — на своём месте.</summary>
        public float Front { get { return front == null ? 0 : 1 - Smooth(Mathf.Clamp01(rise / RiseLasts)); } }
        /// <summary>Сколько вечера осталось в свете: пока отряда не было, у костра рассвело.</summary>
        public float Evenfall { get { return Front * (1 - 0.62f * Smooth(Mathf.Clamp01(homeAge / 2.6f))); } }
        public bool FrontShown { get { return front != null; } }

        public static string Logo { get { return "logo_" + Lang.Code; } }

        public void OpenFront()
        {
            CloseFront();
            frontAge = rise = homeAge = 0;
            RectTransform area = Sheet("front", out front);
            var tap = front.AddComponent<Button>();
            tap.targetGraphic = front.GetComponent<Image>();
            tap.transition = Selectable.Transition.None;
            tap.onClick.AddListener(Begin);
            frontLook = front.AddComponent<CanvasGroup>();

            frontName = Ui.Icn(Logo, area, new Vector2(0.5f, 1), new Vector2(0, LogoAt), LogoWide);
            frontLogo = frontName.rectTransform;
            frontLogo.sizeDelta = new Vector2(LogoWide, LogoTall);

            frontTap = Ui.Node("words", area, new Vector2(0.5f, 0), new Vector2(0, 150), new Vector2(640, 80));
            tapLook = frontTap.gameObject.AddComponent<CanvasGroup>();
            string words = Lang.T("Коснись, чтобы начать");
            Ui.Pic("panel", frontTap, C, Vector2.zero, new Vector2(Ui.Wide(words, 32) + 72, 72), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.72f), 1.8f);
            Ui.Label(words, frontTap, C, Vector2.zero, new Vector2(620, 60), 32, Ui.Cream);

            // Язык можно сменить сразу: новичку незачем искать его в настройках
            frontGlobe = Ui.Btn("frontlang", area, new Vector2(1, 1), new Vector2(-54, -50), new Vector2(76, 76), Ui.Panel, () => { Click(); if (OnLanguage != null) OnLanguage(); });
            Ui.Icn("globe", frontGlobe.targetGraphic.transform, C, Vector2.zero, 52);
            if (safeLook == null) safeLook = safe.gameObject.AddComponent<CanvasGroup>();
            HideWorldUi(true);
        }

        void Begin()
        {
            if (front == null || rise > 0 || home != null || frontAge < FrontHolds) return;
            if (Returning) ComeHome(); else rise = 0.001f;
            if (OnBegin != null) OnBegin();
        }

        public void CloseFront()
        {
            if (front == null) return;
            Object.Destroy(front);
            front = null;
            LeaveHome();
            HideWorldUi(false);
        }

        void TickFront(float dt)
        {
            if (uiIn < 1)
            {
                uiIn = Mathf.Min(1, uiIn + dt * 2.5f); // кнопки проступают, а не выскакивают
                safeLook.alpha = uiIn;
            }
            if (front == null) return;
            frontAge += dt;
            if (rise > 0) rise += dt * (homeNext != null ? 1.7f : 1);
            float gone = Mathf.Clamp01(rise / (RiseLasts * 0.55f));
            frontLook.alpha = 1 - gone;
            if (home != null) TickHome(dt, gone);
            float up = home != null ? Mathf.Clamp01(homeAge / 0.6f) : gone;
            // Название чуть дышит, а после касания улетает вверх
            frontLogo.anchoredPosition = new Vector2(0, LogoAt + Mathf.Sin(frontAge * 1.3f) * 4 + up * up * 220);
            if (home != null) frontName.color = new Color(1, 1, 1, 1 - up);
            frontLogo.localScale = Vector3.one * (1 + Mathf.Sin(frontAge * 1.3f + 0.6f) * 0.008f);
            tapLook.alpha = (0.84f + 0.16f * Mathf.Cos(frontAge * 3.2f)) * (home != null ? 1 - up : 1);
            frontTap.localScale = Vector3.one * (1 + Mathf.Sin(frontAge * 3.2f) * 0.018f);
            if (rise < RiseLasts) return;
            UnityAction next = homeNext;
            CloseFront();
            uiIn = 0;
            if (next != null) next();
        }
    }
}
