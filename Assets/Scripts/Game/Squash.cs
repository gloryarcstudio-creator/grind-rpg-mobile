using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;

namespace Ember.Game
{
    /// <summary>Кнопка под пальцем уходит в свою подставку, а отпущенная выпрыгивает обратно.</summary>
    public class Squash : MonoBehaviour, IPointerDownHandler, IPointerUpHandler
    {
        const float Deep = 5, Small = 0.07f, Down = 0.05f, Up = 0.2f;
        static readonly List<Squash> live = new List<Squash>();

        /// <summary>Крышка кнопки: ездит она, подставка стоит.</summary>
        public RectTransform Face;
        /// <summary>Kit — кнопка из набора цветных картинок, Main — может быть главной, с золотой рамой и бликом: ими ведает Ui.Suit.</summary>
        public bool Kit, Main;
        public Glint Shine;
        Vector2 home;
        bool held, moving;
        float push, back;

        public void OnPointerDown(PointerEventData e)
        {
            held = true;
            if (moving) return;
            moving = true;
            home = Face.anchoredPosition;
            push = 0;
            live.Add(this);
        }

        public void OnPointerUp(PointerEventData e) { held = false; back = 0; if (Shine != null) Shine.Now(); }

        public static void Step(float dt)
        {
            for (int i = live.Count - 1; i >= 0; i--)
                if (live[i] == null || !live[i].Move(dt)) live.RemoveAt(i);
        }

        bool Move(float dt)
        {
            // Короткое касание тоже видно: крышка сперва доходит до дна
            if (held || back == 0 && push < 1) push = Mathf.Min(1, push + dt / Down);
            else
            {
                back = Mathf.Min(1, back + dt / Up);
                push = (1 - back) * Mathf.Cos(back * Mathf.PI * 1.5f);
            }
            moving = back < 1;
            Face.anchoredPosition = home + new Vector2(0, moving ? -Deep * push : 0);
            Face.localScale = Vector3.one * (moving ? 1 - Small * push : 1);
            return moving;
        }
    }
}
