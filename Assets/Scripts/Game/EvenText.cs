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
        static float Span(string s, float size)
        {
            float w = 0;
            foreach (char c in s) { int i = Letters.IndexOf(c); w += i < 0 ? 68 : Widths[i]; }
            return w * size * 0.01f;
        }

        // Буквы Rubik ExtraBold и их ширина в сотых долях кегля
        const string Letters = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюяЁё«»›×–—…•ІіЇїЄєҐґ’₴";
        static readonly byte[] Widths =
        {
            20, 31, 48, 68, 69, 83, 76, 25, 40, 40, 44, 60, 29, 47, 30, 56, 70, 53, 68, 68, 71, 67, 67, 60, 69, 66, 31, 31, 53, 56, 53, 62,
            85, 74, 72, 72, 73, 65, 63, 74, 76, 35, 69, 69, 61, 84, 73, 73, 69, 73, 71, 68, 65, 74, 71, 84, 72, 70, 67, 41, 56, 41, 48, 73,
            42, 61, 65, 61, 65, 61, 47, 65, 67, 30, 32, 61, 30, 93, 66, 63, 65, 65, 49, 57, 50, 66, 61, 85, 61, 62, 57, 45, 28, 45, 55, 74,
            66, 72, 58, 81, 65, 110, 69, 79, 79, 73, 79, 84, 76, 73, 76, 69, 72, 65, 68, 96, 72, 80, 72, 100, 104, 79, 100, 68, 71, 107, 72, 61,
            63, 62, 47, 68, 61, 96, 58, 65, 65, 64, 64, 74, 65, 63, 65, 65, 61, 56, 61, 84, 61, 67, 63, 85, 87, 68, 87, 58, 61, 90, 63, 65,
            61, 63, 63, 34, 62, 56, 75, 79, 39, 35, 30, 35, 30, 71, 61, 58, 47, 28, 70
        };
    }
}
