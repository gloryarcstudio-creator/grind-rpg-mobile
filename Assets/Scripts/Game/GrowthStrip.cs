using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Строка роста: что меняется, сколько сейчас и сколько станет. Числа прижаты вправо, названию достаётся остальное.</summary>
    public class GrowthStrip
    {
        const float Edge = 18;

        readonly Text what, was, will, when;
        readonly Image arrow;
        readonly float wide;

        /// <summary>strip — готовая плашка, строка занимает её целиком.</summary>
        public GrowthStrip(Transform strip)
        {
            wide = ((RectTransform)strip).sizeDelta.x;
            Vector2 left = new Vector2(0, 0.5f), right = new Vector2(1, 0.5f);
            what = Ui.Label("", strip, left, Vector2.zero, new Vector2(280, 40), 23, Ui.Cream, TextAnchor.MiddleLeft, false);
            was = Ui.Label("", strip, right, Vector2.zero, new Vector2(220, 44), 27, Color.white, TextAnchor.MiddleRight);
            arrow = Ui.Icn("arrow", strip, right, Vector2.zero, 28);
            arrow.rectTransform.localRotation = Quaternion.Euler(0, 0, -90);
            will = Ui.Label("", strip, right, Vector2.zero, new Vector2(260, 48), 31, Ui.Green, TextAnchor.MiddleRight);
            when = Ui.Label("", strip, right, Vector2.zero, new Vector2(120, 34), 18, Ui.Cream, TextAnchor.MiddleRight, false);
        }

        /// <summary>old — нынешнее число, пустое, если сравнивать не с чем. full — расти больше некуда. later — когда число вырастет, если не сразу.</summary>
        public void Show(string name, string old, string next, bool full, string later)
        {
            bool both = old.Length > 0, words = next.Length > 7; // «каждый 8-й» и «раз в 16 с» длиннее чисел
            float edge = Edge;
            when.text = later;
            if (later.Length > 0)
            {
                when.rectTransform.anchoredPosition = new Vector2(-edge - 60, 0);
                edge += Ui.Wide(later, 18) + 10;
            }
            will.fontSize = words ? 25 : 31;
            will.text = next;
            will.color = full ? Ui.Gold : Ui.Green;
            will.rectTransform.anchoredPosition = new Vector2(-edge - 130, 0);
            edge += Ui.Wide(next, will.fontSize) + (words ? 24 : 10);
            arrow.gameObject.SetActive(both);
            was.fontSize = words ? 21 : 27;
            was.text = old;
            if (both)
            {
                arrow.rectTransform.anchoredPosition = new Vector2(-edge - 12, 0);
                was.rectTransform.anchoredPosition = new Vector2(-edge - 28 - 110, 0);
                edge += 28 + Ui.Wide(old, was.fontSize) + 8;
            }
            float room = wide - Edge - edge, size = 23;
            while (size > 16 && Ui.Wide(name, size) > room) size--;
            what.text = name;
            what.fontSize = (int)size;
            what.rectTransform.sizeDelta = new Vector2(room + 10, 40);
            what.rectTransform.anchoredPosition = new Vector2(Edge + room * 0.5f + 5, 0);
        }
    }
}
