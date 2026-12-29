using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Когда показать новость: сразу и полностью, при случае или после драки.</summary>
    public enum Urge
    {
        /// <summary>Награда или дело сделано. В драке это одна короткая строка под верхними кнопками.</summary>
        Soon,
        /// <summary>Предупреждение об опасности: вне очереди и целиком, иначе оно опоздает.</summary>
        Now,
        /// <summary>Новость, с которой сейчас ничего не сделать: ждёт, пока отряд отобьётся.</summary>
        Later
    }

    /// <summary>
    /// Тишина в драке. Пока отряд бьётся с кем-то опасным, над боем остаются только полоски, числа и предупреждения:
    /// большие таблички сжимаются в строку, названия мест и новости ждут конца драки.
    /// </summary>
    public partial class Hud
    {
        /// <summary>Как близко враг считается участником драки и сколько секунд после неё ещё тихо.</summary>
        const float BrawlNear = 10, BrawlRest = 1.2f;
        /// <summary>Дольше этого новости не ждут: в набеге или в большом лагере драка может не кончаться минутами.</summary>
        const float NewsPatience = 25;
        const float ToastLife = 2.6f, StripLife = 1.8f;

        float brawl, newsHeld;
        bool strip;

        /// <summary>Идёт настоящая драка: рядом хотя бы один злой враг, который умеет бить.</summary>
        public bool Brawl { get { return brawl > 0; } }

        void TickBrawl(float dt)
        {
            bool now = false;
            if (world.InCombat)
                foreach (var e in world.Enemies)
                    if (e.Alive && e.Angry && e.Damage > 0 && V2.Dist(e.Pos, world.Pos) < BrawlNear) { now = true; break; }
            brawl = now ? BrawlRest : world.Dead ? 0 : Mathf.Max(0, brawl - dt);
        }

        /// <summary>Какую новость показать сейчас. Пока идёт драка, те, что могут подождать, остаются в очереди.</summary>
        int NextToast(float dt)
        {
            if (toasts.Count == 0) return -1;
            for (int i = 0; i < toasts.Count; i++) if (toasts[i].When == Urge.Now) return i;
            if (!Brawl || WindowOpen) { newsHeld = 0; return 0; }
            for (int i = 0; i < toasts.Count; i++) if (toasts[i].When == Urge.Soon) return i;
            newsHeld += dt;
            return newsHeld > NewsPatience ? 0 : -1;
        }

        /// <summary>Большая табличка с пояснением или строка с одним названием.</summary>
        void Shape(News t, bool small)
        {
            strip = small;
            toastLeft = small ? StripLife : ToastLife;
            toastIcon.sprite = Ui.Icon(t.Icon); toastText.text = t.Title; toastSub.text = t.Text;
            toastSub.gameObject.SetActive(!small);
            var inner = (RectTransform)toastIcon.rectTransform.parent;
            float wide = 620;
            if (small)
            {
                toastText.fontSize = 24;
                float words = Mathf.Min(Ui.Wide(t.Title, 24), 560);
                wide = words + 92;
                toastText.rectTransform.anchoredPosition = new Vector2(24, 0);
                toastText.rectTransform.sizeDelta = new Vector2(words + 24, 44);
            }
            else
            {
                toastText.fontSize = Mathf.Min(32, Mathf.FloorToInt(480 / (t.Title.Length * 0.64f))); // длинное название мельче, чтобы не залезло на вторую строку
                toastText.rectTransform.anchoredPosition = new Vector2(52, 23);
                toastText.rectTransform.sizeDelta = new Vector2(480, 44);
            }
            toast.sizeDelta = new Vector2(wide, small ? 58 : 128);
            inner.sizeDelta = new Vector2(wide - (small ? 7 : 10), small ? 51 : 118);
            toastIcon.rectTransform.sizeDelta = Vector2.one * (small ? 46 : 92);
            toastIcon.rectTransform.anchoredPosition = new Vector2(small ? 34 : 62, 0);
            // Под окном табличка не закрывает кнопки, строка в драке прижата к верхним кнопкам
            toast.anchorMin = toast.anchorMax = new Vector2(0.5f, window != null ? 0 : 1);
            float notch = Screen.height * (1 - safe.anchorMax.y) / canvas.scaleFactor;
            toast.anchoredPosition = new Vector2(0, window != null ? 160 : small ? -284 - notch : -330);
        }
    }
}
