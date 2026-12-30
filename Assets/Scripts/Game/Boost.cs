using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Карточка усиления над отрядом: портрет, сколько было и сколько стало.
    /// Идёт вместе с отрядом и сама гаснет. Если усилений несколько, они показываются по очереди.
    /// </summary>
    public class Boost
    {
        class News { public string Icon, Badge, What, Was, Now, Note; public int Frame; }

        const float Life = 2.7f, Hurry = 1.4f, Ahead = 0.16f, In = 0.22f, Out = 0.45f, Patience = 25, High = 142;
        readonly RectTransform root, card;
        readonly CanvasGroup look;
        readonly Image frame, face;
        readonly Image[] arrows = new Image[2];
        readonly Text badge, what, now, note;
        readonly List<News> queue = new List<News>();
        News shown;
        float age, pop, held, ahead;

        public Boost(Transform parent)
        {
            var c = new Vector2(0.5f, 0.5f);
            root = Ui.Node("boost", parent, Vector2.zero, Vector2.zero, new Vector2(420, 210));
            look = root.gameObject.AddComponent<CanvasGroup>();
            card = Ui.Node("card", root, c, new Vector2(0, 46), new Vector2(98, 98));
            frame = Ui.Pic("hud_dusk", card, c, Vector2.zero, new Vector2(106, 106), Color.white, 1.5f);
            face = Ui.Icn("hero_iskra", card, c, Vector2.zero, 84);
            badge = Ui.Label("", card, new Vector2(1, 0), new Vector2(-28, 16), new Vector2(120, 34), 27, Color.white);
            Ui.Label(Lang.T("УСИЛЕНИЕ"), root, c, new Vector2(0, -24), new Vector2(320, 44), 36, Ui.Green);
            for (int i = 0; i < 2; i++) arrows[i] = Ui.Icn("up", root, c, Vector2.zero, 34);
            what = Ui.Label("", root, c, Vector2.zero, new Vector2(400, 36), 25, Ui.Cream, TextAnchor.MiddleRight);
            now = Ui.Label("", root, c, Vector2.zero, new Vector2(200, 36), 25, Ui.Green, TextAnchor.MiddleLeft);
            note = Ui.Label("", root, c, new Vector2(0, -88), new Vector2(400, 30), 19, Ui.Cream);
            root.gameObject.SetActive(false);
        }

        /// <summary>what — что выросло, was и now — числа, badge — уровень на портрете, note — строка помельче.</summary>
        public void Show(string icon, int frame, string badge, string what, string was, string now, string note = "")
        {
            // Та же карточка ещё на экране или ждёт: меняем в ней число, а не показываем вторую
            News same = shown != null && shown.Icon == icon && shown.What == what ? shown : queue.Find(x => x.Icon == icon && x.What == what);
            if (same == null) queue.Add(same = new News { Icon = icon, What = what, Was = was });
            same.Frame = frame; same.Badge = badge; same.Now = now; same.Note = note;
            if (same == shown) { Fill(); age = In; pop = 1; }
        }

        void Fill()
        {
            bool hero = Ui.Portrait(shown.Icon);
            face.sprite = Ui.Icon(shown.Icon);
            face.rectTransform.sizeDelta = Vector2.one * (hero ? 108 : 84); // у портрета рама своя
            // У портретов своя рама, у вещей клетка их редкости, у силы и питомцев кованая
            frame.gameObject.SetActive(!hero);
            frame.sprite = Ui.Icon(shown.Frame < 0 ? "hud_dusk" : Ui.Cell(shown.Frame));
            badge.text = shown.Badge;
            note.text = shown.Note;
            string left = shown.Was.Length == 0 || shown.Was == shown.Now ? shown.What : shown.What + " " + shown.Was + " ›";
            what.text = left;
            now.text = shown.Now;
            // Строка из двух цветов стоит по центру целиком
            float a = Ui.Wide(left, 25), b = Ui.Wide(shown.Now, 25) + 8, middle = (a - b) * 0.5f;
            what.rectTransform.anchoredPosition = new Vector2(middle - 200, -58);
            now.rectTransform.anchoredPosition = new Vector2(middle + 108, -58);
        }

        /// <summary>Карточка на экране или вот-вот появится: чужие надписи успевают погаснуть и под неё не лезут.</summary>
        public void Cover(Taken taken) { if (shown != null ? look.alpha > 0.3f : ahead > 0) taken.Add(root.anchoredPosition.x, root.anchoredPosition.y, 290, 200); }

        /// <summary>at — точка над полоской здоровья отряда, wait — открыто окно, карточка подождёт, fight — идёт драка: новая карточка ждёт её конца, busy — место занято словами: новая подождёт, а нынешняя сразу свернётся.</summary>
        public void Tick(float dt, Vector2 at, bool wait, bool busy, bool fight)
        {
            if (shown == null)
            {
                float was = ahead;
                ahead = 0;
                if (queue.Count == 0 || wait || busy) return;
                if (fight && (held += dt) < Patience) return; // карточка закрыла бы бой: пока он идёт, прибавки складываются в очереди
                root.anchoredPosition = at + new Vector2(0, High);
                ahead = was + dt;
                if (ahead < Ahead) return; // сначала занимает место
                held = ahead = 0;
                shown = queue[0];
                queue.RemoveAt(0);
                age = 0; pop = 0;
                Fill();
                root.gameObject.SetActive(true);
                root.SetAsLastSibling();
            }
            if (!wait) age += dt;
            float life = queue.Count > 0 || fight ? Hurry : Life;
            if (busy) age = Mathf.Max(age, life - Out);
            if (age >= life) { shown = null; root.gameObject.SetActive(false); return; }
            pop = Mathf.Max(0, pop - dt * 4);
            float u = Mathf.Clamp01(age / In), gone = Mathf.Clamp01((age - life + Out) / Out);
            look.alpha = Mathf.Min(1, u * 1.6f) * (1 - gone);
            root.anchoredPosition = at + new Vector2(0, High + gone * 26);
            root.localScale = Vector3.one * (Mathf.Lerp(0.4f, 1, u) * (1 + Mathf.Sin(u * Mathf.PI) * 0.22f + Mathf.Sin(pop * Mathf.PI) * 0.12f));
            card.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(u * Mathf.PI) * 7);
            for (int i = 0; i < 2; i++) arrows[i].rectTransform.anchoredPosition = new Vector2(i == 0 ? -122 : 122, -24 + Mathf.Abs(Mathf.Sin(age * 5.5f)) * 9);
        }
    }
}
