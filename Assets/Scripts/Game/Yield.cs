using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Кнопки по бокам уступают бою. Пока отряд дерётся, они съёживаются до маленьких значков без подписей и прижимаются к краям,
    /// чтобы поле было видно. А если и под такой кнопкой оказался боец или враг, она ещё и становится прозрачной.
    /// Нажать её можно всегда. Бой кончился, и кнопки снова крупные.
    /// </summary>
    public partial class Hud
    {
        class Side
        {
            public RectTransform Rect, Icon;
            public CanvasGroup Look;
            public CanvasGroup[] Words;
            public float Busy, Small = 1;
            public System.Func<bool> Needed;
            public Vector2 Home, IconHome;
        }

        /// <summary>Прозрачность уступившей кнопки. Меньше 0,3, чтобы полоски врагов не считали это место занятым (Cover).</summary>
        const float Ghost = 0.28f;
        /// <summary>В бою: во сколько раз меньше кнопка, крупнее значок внутри неё, сколько от неё до края экрана и насколько кнопки сближаются.</summary>
        const float SmallSide = 0.64f, SmallIcon = 1.16f, SmallGap = 10, SmallStep = 0.66f;
        readonly List<Side> sides = new List<Side>();
        float battle;

        /// <summary>Совет показывает рукой на кнопку сбоку: ей лучше оставаться крупной.</summary>
        public bool Pointed;

        /// <summary>needed — когда кнопка нужна в самом бою и остаётся видимой.</summary>
        Side Yields(Button button, System.Func<bool> needed = null)
        {
            var s = new Side { Rect = (RectTransform)button.transform, Look = button.gameObject.AddComponent<CanvasGroup>(), Needed = needed };
            s.Home = s.Rect.anchoredPosition;
            sides.Add(s);
            return s;
        }

        /// <summary>В бою эта кнопка маленькая: значок icon встаёт посередине, а подписи words гаснут.</summary>
        void Shrinks(Button button, float small, Image icon, params Graphic[] words)
        {
            Side s = Yields(button);
            s.Small = small;
            s.Words = new CanvasGroup[words.Length];
            for (int i = 0; i < words.Length; i++) s.Words[i] = words[i].gameObject.AddComponent<CanvasGroup>();
            if (icon == null) return;
            s.Icon = icon.rectTransform;
            s.IconHome = s.Icon.anchoredPosition;
        }

        /// <summary>Здесь на экране тот, кто дерётся: ноги, верх вместе с полоской и полширины, в единицах интерфейса.</summary>
        public void Meet(Vector2 feet, float top, float half)
        {
            foreach (var s in sides)
            {
                Vector2 at = Middle(s.Rect), size = s.Rect.sizeDelta * (0.5f * s.Rect.localScale.x);
                if (Mathf.Abs(feet.x - at.x) < size.x + half && feet.y < at.y + size.y && top > at.y - size.y) s.Busy = 0.5f;
            }
        }

        /// <summary>Вызывать после того, как кнопки посчитали своё дыхание: здесь к нему добавляется размер.</summary>
        void TickSides(float dt)
        {
            if (!WindowOpen) battle = Mathf.MoveTowards(battle, world.InCombat && !Pointed && !Introducing ? 1 : 0, dt * 4);
            float k = battle * battle * (3 - 2 * battle);
            foreach (var s in sides)
            {
                s.Busy -= dt;
                float to = s.Busy > 0 && (s.Needed == null || !s.Needed()) ? Ghost : 1;
                if (s.Look.alpha != to) s.Look.alpha = Mathf.MoveTowards(s.Look.alpha, to, dt * 4);
                if (s.Small >= 1 || !s.Rect.gameObject.activeSelf) continue;
                float edge = (s.Rect.sizeDelta.x * s.Small * 0.5f + SmallGap) * Mathf.Sign(s.Home.x);
                s.Rect.anchoredPosition = Vector2.Lerp(s.Home, new Vector2(edge, ShopAt + (s.Home.y - ShopAt) * SmallStep), k);
                s.Rect.localScale = s.Rect.localScale * Mathf.Lerp(1, s.Small, k);
                foreach (var w in s.Words) w.alpha = 1 - Mathf.Clamp01(k * 1.6f);
                if (s.Icon == null) continue;
                s.Icon.anchoredPosition = Vector2.Lerp(s.IconHome, Vector2.zero, k);
                s.Icon.localScale = Vector3.one * Mathf.Lerp(1, SmallIcon, k);
            }
        }

        /// <summary>Середина кнопки от левого нижнего угла экрана.</summary>
        Vector2 Middle(RectTransform r)
        {
            float wide = Screen.width / canvas.scaleFactor, high = Screen.height / canvas.scaleFactor;
            return new Vector2((safe.anchorMin.x + (safe.anchorMax.x - safe.anchorMin.x) * r.anchorMin.x) * wide + r.anchoredPosition.x,
                (safe.anchorMin.y + (safe.anchorMax.y - safe.anchorMin.y) * r.anchorMin.y) * high + r.anchoredPosition.y);
        }
    }
}
