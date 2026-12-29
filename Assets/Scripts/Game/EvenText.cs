using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Надпись, которая делит слова между строками поровну. Обычная набивает первую строку до отказа, и последнее слово или счётчик
    /// остаётся внизу в одиночестве, а предлог или число отрывается от своего слова. Число строк при этом то же, что и было. Превью делает то же самое само, см. lines в host.js.
    /// </summary>
    public class EvenText : Text
    {
        /// <summary>Длинный рассказ оставляем как есть: ровнять есть что только в двух-четырёх строках.</summary>
        const int MostLines = 4;
        /// <summary>Настоящая ширина букв чуть гуляет от округления, поэтому до края строки оставлен запас.</summary>
        const float Spare = 0.985f;

        string from, even;
        float room;
        int size;

        protected override void OnPopulateMesh(VertexHelper toFill)
        {
            string own = m_Text;
            float wide = rectTransform.sizeDelta.x;
            if (own != null && horizontalOverflow == HorizontalWrapMode.Wrap && own.IndexOf(' ') > 0)
            {
                if (from != own || room != wide || size != fontSize) { from = own; room = wide; size = fontSize; even = Split(own, fontSize, wide); }
                m_Text = even;
            }
            base.OnPopulateMesh(toFill);
            m_Text = own;
        }

        /// <summary>Расставляет переносы. Что влезает в одну строку, не трогает.</summary>
        public static string Split(string text, float size, float wide)
        {
            var b = new StringBuilder();
            foreach (string part in text.Split('\n'))
            {
                if (b.Length > 0) b.Append('\n');
                string[] words = part.Split(' ');
                int lines = Span(part, size) <= wide ? 1 : Lay(words, size, wide * Spare, null);
                if (lines < 2 || lines > MostLines) { b.Append(part); continue; }
                string[] tied = Tie(words);
                if (Lay(tied, size, wide * Spare, null) == lines) words = tied;
                // Самая узкая колонка, в которой строк не прибавится
                float low = 0, high = wide * Spare;
                foreach (string w in words) low = Mathf.Max(low, Span(w, size));
                for (int i = 0; i < 9 && high > low; i++) { float mid = (low + high) * 0.5f; if (Lay(words, size, mid, null) > lines) low = mid; else high = mid; }
                Lay(words, size, high, b);
            }
            return b.ToString();
        }

        /// <summary>Предлог или число не висит в конце строки: оно держится за следующее слово.</summary>
        static string[] Tie(string[] words)
        {
            var tied = new List<string>();
            bool hold = false;
            foreach (string w in words)
            {
                if (hold) tied[tied.Count - 1] += " " + w; else tied.Add(w);
                hold = w.Length > 0 && (char.IsDigit(w[w.Length - 1]) || w.Length < 3 && char.IsLetter(w[w.Length - 1]));
            }
            return tied.ToArray();
        }

        /// <summary>Сколько строк выйдет в такой ширине. into — куда их записать, если пора.</summary>
        static int Lay(string[] words, float size, float wide, StringBuilder into)
        {
            float gap = Span(" ", size), at = 0;
            int lines = 1;
            for (int i = 0; i < words.Length; i++)
            {
                float w = Span(words[i], size);
                bool next = i > 0 && at + gap + w > wide;
                if (next) lines++;
                if (into != null) { if (i > 0) into.Append(next ? '\n' : ' '); into.Append(words[i]); }
                at = i == 0 || next ? w : at + gap + w;
            }
            return lines;
        }

        /// <summary>Ширина слов настоящим шрифтом игры.</summary>
        public static float Span(string s, float size)
        {
            float w = 0;
            byte[] own = size >= Ui.Loud ? Caps : Plain;
            foreach (char c in s) { int i = Letters.IndexOf(c); w += i < 0 ? 62 : own[i]; }
            return w * size * 0.01f;
        }

        // Буквы EmberText и EmberCaps и их ширина в сотых долях кегля
        const string Letters = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюяЁё«»›×–—…•ІіЇїЄєҐґ’₴";
        static readonly byte[] Plain =
        {
            26, 32, 46, 66, 54, 101, 84, 27, 35, 35, 46, 56, 27, 36, 27, 34, 61, 45, 59, 52, 60, 52, 57, 51, 59, 57, 27, 27, 56, 56, 56, 41,
            99, 71, 70, 60, 77, 61, 55, 70, 82, 37, 41, 70, 52, 93, 82, 76, 67, 76, 71, 60, 60, 75, 70, 105, 74, 67, 65, 35, 34, 35, 53, 52,
            46, 57, 62, 45, 62, 56, 40, 59, 63, 32, 35, 60, 32, 94, 63, 58, 61, 61, 42, 46, 41, 62, 53, 83, 56, 54, 51, 35, 36, 35, 56, 72,
            71, 71, 55, 83, 65, 105, 63, 83, 83, 73, 75, 95, 83, 78, 79, 68, 64, 59, 70, 94, 74, 82, 72, 111, 114, 79, 96, 69, 68, 106, 72, 57,
            60, 59, 45, 65, 56, 87, 49, 65, 65, 60, 60, 74, 66, 58, 64, 62, 47, 48, 55, 80, 56, 67, 59, 88, 91, 62, 84, 57, 52, 84, 59, 65,
            56, 52, 52, 30, 56, 53, 101, 76, 34, 37, 32, 37, 32, 68, 52, 57, 45, 27, 68
        }, Caps =
        {
            26, 28, 51, 67, 54, 102, 78, 29, 35, 34, 46, 55, 27, 35, 27, 33, 59, 46, 58, 52, 60, 52, 57, 50, 59, 57, 27, 27, 55, 55, 55, 35,
            99, 72, 72, 59, 76, 62, 55, 68, 81, 38, 42, 72, 52, 92, 81, 75, 68, 76, 72, 61, 60, 75, 71, 104, 76, 68, 66, 35, 33, 35, 53, 51,
            45, 63, 64, 52, 66, 55, 49, 59, 71, 35, 40, 64, 47, 79, 71, 65, 61, 66, 64, 54, 53, 65, 62, 89, 64, 60, 58, 35, 35, 35, 55, 72,
            72, 72, 55, 84, 65, 107, 63, 82, 82, 75, 76, 94, 81, 77, 79, 70, 62, 60, 71, 95, 76, 81, 72, 110, 114, 81, 99, 70, 67, 106, 73, 61,
            63, 63, 47, 73, 57, 92, 56, 71, 71, 65, 65, 81, 70, 65, 68, 61, 53, 51, 61, 81, 65, 70, 63, 94, 97, 71, 89, 62, 57, 91, 64, 65,
            57, 54, 54, 31, 55, 51, 96, 79, 35, 37, 34, 38, 35, 67, 57, 57, 50, 30, 67
        };
    }
}
