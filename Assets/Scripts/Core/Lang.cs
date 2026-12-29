using System.Collections.Generic;
using System.Text;

namespace Ember.Core
{
    /// <summary>
    /// Язык игры. Все слова в коде написаны по-русски, перевод ищется по самой русской строке в словаре,
    /// который лежит в Resources/Texts. Новый язык — это новый файл словаря и строка в списке All.
    /// </summary>
    public static class Lang
    {
        public const string Russian = "ru", English = "en", Ukrainian = "uk";

        /// <summary>Коды языков и их имена на них самих.</summary>
        public static readonly string[] All = { Russian, English, Ukrainian }, Names = { "Русский", "English", "Українська" };

        public static string Code { get; private set; } = Russian;
        public static bool Native { get { return words == null; } }
        /// <summary>Языки с русскими правилами: три формы слова при числе, запятая в дробях, окончание через дефис.</summary>
        public static bool Slavic { get { return words == null || Code == Ukrainian; } }
        /// <summary>Номер языка в списке All.</summary>
        public static int Index { get { return System.Math.Max(0, System.Array.IndexOf(All, Code)); } }

        /// <summary>Строки, которым не нашлось перевода. Игра показывает их по-русски, проверка требует, чтобы их не было.</summary>
        public static readonly HashSet<string> Missed = new HashSet<string>();

        static Dictionary<string, string> words;
        static readonly Dictionary<string[], string[]> lists = new Dictionary<string[], string[]>();

        /// <summary>Включает язык. Для русского словарь не нужен.</summary>
        public static void Use(string code, string dictionary)
        {
            lists.Clear();
            Missed.Clear();
            words = code == Russian || string.IsNullOrEmpty(dictionary) ? null : Read(dictionary);
            Code = words == null ? Russian : code;
        }

        public static string T(string ru)
        {
            if (words == null || string.IsNullOrEmpty(ru)) return ru;
            string s;
            if (words.TryGetValue(ru, out s)) return s;
            Missed.Add(ru);
            return ru;
        }

        /// <summary>Список переводится целиком и один раз, поэтому его можно спрашивать каждый кадр.</summary>
        public static string[] T(string[] ru)
        {
            if (words == null || ru == null) return ru;
            string[] s;
            if (lists.TryGetValue(ru, out s)) return s;
            s = new string[ru.Length];
            for (int i = 0; i < s.Length; i++) s[i] = T(ru[i]);
            lists[ru] = s;
            return s;
        }

        /// <summary>Порядковое число: «3-й» с нужным окончанием, у русского и украинского они совпадают, по-английски 3rd.</summary>
        public static string Nth(int n, string ending = "-й")
        {
            if (Slavic) return n + ending;
            int tens = n % 100, ones = n % 10;
            return n + (tens > 10 && tens < 14 ? "th" : ones == 1 ? "st" : ones == 2 ? "nd" : ones == 3 ? "rd" : "th");
        }

        /// <summary>Слово при числе: 1 душа, 3 души, 5 душ. Английскому хватает первой и последней формы.</summary>
        public static string Many(int n, string one, string few, string many)
        {
            if (!Slavic) return T(n == 1 ? one : many);
            int tens = n % 100, ones = n % 10;
            return T(tens > 10 && tens < 15 ? many : ones == 1 ? one : ones > 1 && ones < 5 ? few : many);
        }

        /// <summary>Дробь пишется с запятой по-русски и по-украински и с точкой по-английски, что бы ни стояло в настройках телефона.</summary>
        public static string Dot(string number) { return Slavic ? number.Replace('.', ',') : number.Replace(',', '.'); }

        /// <summary>Строки словаря: "по-русски" = "перевод". Пустые строки и строки с решёткой пропускаются.</summary>
        static Dictionary<string, string> Read(string text)
        {
            var d = new Dictionary<string, string>();
            foreach (string raw in text.Split('\n'))
            {
                string line = raw.Trim();
                if (line.Length == 0 || line[0] != '"') continue;
                int at = 0;
                string key = Quoted(line, ref at);
                at = line.IndexOf('"', at);
                if (key.Length > 0 && at > 0) d[key] = Quoted(line, ref at);
            }
            return d;
        }

        /// <summary>Читает строку в кавычках, начиная с открывающей. \n внутри — перенос, \" — кавычка.</summary>
        static string Quoted(string line, ref int at)
        {
            var sb = new StringBuilder();
            for (at++; at < line.Length && line[at] != '"'; at++)
            {
                if (line[at] != '\\' || at + 1 == line.Length) { sb.Append(line[at]); continue; }
                at++;
                sb.Append(line[at] == 'n' ? '\n' : line[at]);
            }
            at++;
            return sb.ToString();
        }
    }
}
