using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Облачко с картинкой над головой: о чём соседи болтают между собой. Слов в нём нет, поэтому переводить нечего.</summary>
    public class Thought
    {
        const float Size = 66, Up = 44;
        readonly Bars bars;
        readonly RectTransform box;
        readonly Image picture;
        string shown;
        float open;

        public Thought(Bars bars)
        {
            this.bars = bars;
            var c = new Vector2(0.5f, 0.5f);
            box = Ui.Node("thought", bars.Words, Vector2.zero, Vector2.zero, new Vector2(Size, Size));
            var ink = new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.92f);
            Ui.Pic("arrow", box, new Vector2(0.5f, 0), new Vector2(0, -4), new Vector2(22, 20), ink).rectTransform.localRotation = Quaternion.Euler(0, 0, 180);
            Ui.Pic("panel", box, c, Vector2.zero, new Vector2(Size, Size), ink, 2f);
            picture = Ui.Icn("heart", box, c, new Vector2(0, 1), 46);
            box.gameObject.SetActive(false);
        }

        /// <summary>Убирает сразу: посёлок остался далеко.</summary>
        public void Hide() { if (!box.gameObject.activeSelf) return; open = 0; shown = null; box.gameObject.SetActive(false); }

        /// <summary>what — имя картинки, null — молчит. head — место над головой на экране.</summary>
        public void Tick(string what, Vector2 head, float dt)
        {
            // Сначала закрывается старое, потом с хлопком появляется новое
            bool same = what != null && what == shown, room = !bars.Hidden(head.x, head.y + Up, Size, Size);
            open = Mathf.MoveTowards(open, same && room ? 1 : 0, dt * 7);
            if (!same && open <= 0) { shown = what; if (what != null) picture.sprite = Ui.Icon(what); }
            bool on = open > 0.01f;
            if (box.gameObject.activeSelf != on) box.gameObject.SetActive(on);
            if (!on) return;
            box.anchoredPosition = new Vector2(head.x, head.y + Up);
            box.localScale = Vector3.one * (open < 1 ? Mathf.Sin(open * 2.1f) * 1.158f : 1);
        }
    }
}
